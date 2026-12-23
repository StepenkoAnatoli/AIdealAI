"""Tests for the per-language review sheets (review/en.csv, review/he.csv). Standard library only;
the .xlsx tests skip when openpyxl is not installed."""
import csv
import re
import shutil
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import template_review as review


def write(path, rows, columns):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)


class LanguageSheetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.sheet = self.tmp / "templates.csv"
        review.export(self.sheet)
        review.split(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def rows(self, lang):
        return review.read_sheet(self.tmp / f"{lang}.csv")

    def test_committed_language_sheets_are_current(self):
        problems = review.check_language_sheets()
        self.assertEqual(problems, [], "run: python template_review.py split")

    def test_every_english_text_and_every_hebrew_text_has_one_row(self):
        current = review._rows()
        self.assertEqual([r["key"] for r in self.rows("en")], [r["key"] for r in current])
        self.assertEqual([r["key"] for r in self.rows("he")], [r["key"] for r in current if r["he"].strip()])
        self.assertEqual((len(self.rows("en")), len(self.rows("he"))), (344, 278))
        for lang in ("en", "he"):
            for r in self.rows(lang):
                self.assertEqual(r["status"], "pending")

    def test_each_text_with_placeholders_has_a_real_example(self):
        for lang in ("en", "he"):
            for r in self.rows(lang):
                if re.search(r"\{\w+\}", r["text"]):
                    self.assertTrue(r["example"], (lang, r["key"]))
                    self.assertNotRegex(r["example"], r"\{\w+\}", (lang, r["key"]))
                    for name in re.findall(r"\{(\w+)\}", r["text"]):
                        self.assertIn(name, r["placeholders"], (lang, r["key"]))

    def test_hebrew_sheet_shows_the_english_for_reference(self):
        en = {r["key"]: r["text"] for r in self.rows("en")}
        for r in self.rows("he"):
            self.assertEqual(r["english_for_reference"], en[r["key"]])

    def fill(self, lang, key, **values):
        rows = self.rows(lang)
        for r in rows:
            if r["key"] == key:
                r.update(values)
        write(self.tmp / f"{lang}.csv", rows, review.LANG_COLUMNS[lang])

    def merged(self, key):
        problems = review.merge(self.tmp, self.sheet)
        return problems, {r["key"]: r for r in review.read_sheet(self.sheet)}[key]

    def test_a_row_is_approved_only_when_both_languages_are(self):
        key = self.trainable_key()
        self.fill("en", key, status="approved", reviewer="E. Reviewer", date="2026-12-30")
        problems, row = self.merged(key)
        self.assertEqual(problems, [])
        self.assertEqual(row["status"], "pending")
        self.assertIn("en: approved by E. Reviewer", row["notes"])
        self.assertFalse(review.approved_for_training([key], self.sheet))
        self.fill("he", key, status="approved", reviewer="H. Reviewer", date="2026-12-31")
        problems, row = self.merged(key)
        self.assertEqual(problems, [])
        self.assertEqual(row["status"], "approved")
        self.assertEqual(row["reviewer"], "en: E. Reviewer; he: H. Reviewer")
        self.assertEqual(row["date"], "2026-12-31")
        self.assertEqual(review.check(self.sheet)[0], [])
        # approved in both languages, and still not trainable: a model wrote it (POLICY.md section 5)
        self.assertFalse(review.approved_for_training([key], self.sheet))
        self.assertTrue(any("POLICY.md" in p for p in review.gate_problems([key], self.sheet)))

    def test_an_english_only_row_needs_only_the_english_review(self):
        key = next(r["key"] for r in review._rows() if not r["he"].strip())
        self.fill("en", key, status="approved", reviewer="E. Reviewer", date="2026-12-30")
        problems, row = self.merged(key)
        self.assertEqual(problems, [])
        self.assertEqual(row["status"], "approved")
        # every English-only row is v2 free-text grading text, which is held out: merged, never trainable
        self.assertTrue(review.held_out(key))
        self.assertFalse(review.approved_for_training([key], self.sheet))

    def test_a_hebrew_correction_makes_the_row_need_a_change(self):
        key = self.trainable_key()
        self.fill("en", key, status="approved", reviewer="E. Reviewer", date="2026-12-30")
        self.fill("he", key, status="needs_change", reviewer="H. Reviewer", date="2026-12-31", corrected="תיקון")
        problems, row = self.merged(key)
        self.assertEqual(problems, [])
        self.assertEqual((row["status"], row["corrected_he"], row["corrected_en"]), ("needs_change", "תיקון", ""))
        self.assertFalse(review.approved_for_training([key], self.sheet))

    def test_bad_language_rows_are_refused_and_change_nothing(self):
        key = self.trainable_key()
        before = (self.sheet).read_bytes()
        for values in ({"status": "approved"},  # no reviewer or date
                       {"status": "needs_change", "reviewer": "H", "date": "2026-12-31"},  # no correction or note
                       {"status": "approved", "reviewer": "H", "date": "2026-12-31", "corrected": "x"},
                       {"status": "maybe", "reviewer": "H", "date": "2026-12-31"},
                       {"status": "approved", "reviewer": "H", "date": "2026-12-31", "text_sha256": "0" * 16},
                       {"status": "approved", "reviewer": "H", "date": "2026-12-31", "text": "edited"}):
            review.split(self.tmp)  # fresh, all pending
            self.fill("he", key, **values)
            problems = review.merge(self.tmp, self.sheet)
            self.assertTrue(problems, values)
            self.assertEqual(self.sheet.read_bytes(), before, values)

    def test_split_keeps_reviews_of_unchanged_text(self):
        key = self.trainable_key()
        self.fill("he", key, status="needs_change", reviewer="H. Reviewer", date="2026-12-31", notes="awkward")
        review.split(self.tmp)
        row = {r["key"]: r for r in self.rows("he")}[key]
        self.assertEqual((row["status"], row["notes"]), ("needs_change", "awkward"))

    def test_import_copies_reviews_from_a_returned_csv(self):
        key = self.trainable_key()
        returned = self.tmp / "returned.csv"
        rows = self.rows("he")
        for r in rows:
            if r["key"] == key:
                r.update(status="approved", reviewer="H. Reviewer", date="2026-12-31")
        write(returned, rows, review.LANG_COLUMNS["he"])
        result = review.import_reviews(returned, "he", self.tmp)
        self.assertEqual(result["copied"], 1)
        self.assertEqual({r["key"]: r for r in self.rows("he")}[key]["status"], "approved")

    def test_an_english_change_sends_the_hebrew_back_to_review(self):
        from unittest import mock
        key = self.trainable_key()
        self.fill("en", key, status="approved", reviewer="E", date="2026-12-30")
        self.fill("he", key, status="approved", reviewer="H", date="2026-12-30")
        self.assertEqual(review.merge(self.tmp, self.sheet), [])
        original = review._rows

        def changed():
            out = []
            for r in original():
                if r["key"] == key:
                    r = dict(r, en=r["en"] + " (changed)")
                    r["text_sha256"] = review._text_hash(r)
                out.append(r)
            return out
        with mock.patch.object(review, "_rows", changed):
            review.export(self.sheet)
            review.split(self.tmp)
            he = {r["key"]: r for r in self.rows("he")}[key]
            self.assertEqual(he["status"], "pending")
            self.fill("en", key, status="approved", reviewer="E2", date="2026-12-31")
            self.assertEqual(review.merge(self.tmp, self.sheet), [])
            self.assertFalse(review.approved_for_training([key], self.sheet))

    def test_import_never_turns_a_review_back_to_pending(self):
        keys = [r["key"] for r in self.rows("he")][:2]
        base = self.rows("he")
        a, b = self.tmp / "a.csv", self.tmp / "b.csv"
        write(a, [dict(r, status="approved", reviewer="A", date="2026-12-30") if r["key"] == keys[0] else r
                  for r in base], review.LANG_COLUMNS["he"])
        write(b, [dict(r, status="approved", reviewer="B", date="2026-12-30") if r["key"] == keys[1] else r
                  for r in base], review.LANG_COLUMNS["he"])
        review.import_reviews(a, "he", self.tmp)
        result = review.import_reviews(b, "he", self.tmp)
        rows = {r["key"]: r for r in self.rows("he")}
        self.assertEqual((rows[keys[0]]["reviewer"], rows[keys[1]]["reviewer"]), ("A", "B"))
        self.assertEqual(result["kept_reviews_the_file_left_pending"], 1)

    def test_merge_does_not_overwrite_a_review_made_in_templates_csv(self):
        key = self.trainable_key()
        rows = review.read_sheet(self.sheet)
        for r in rows:
            if r["key"] == key:
                r.update(status="needs_change", reviewer="D", date="2026-12-29", corrected_he="תיקון", notes="direct")
        write(self.sheet, rows, review.COLUMNS)
        before = self.sheet.read_bytes()
        self.fill("en", key, status="approved", reviewer="E", date="2026-12-30")
        problems = review.merge(self.tmp, self.sheet)
        self.assertTrue(any(key in p for p in problems))
        self.assertEqual(self.sheet.read_bytes(), before)

    def test_a_direct_approval_in_templates_csv_does_not_reach_training(self):
        key = "v1.profit.train.0.question"
        rows = review.read_sheet(self.sheet)
        for r in rows:
            if r["key"] == key:
                r.update(status="approved", reviewer="Alice", date="2026-12-22")
        write(self.sheet, rows, review.COLUMNS)
        self.assertFalse(review.approved_for_training([key], self.sheet))
        self.assertTrue(any(key in p for p in review.check(self.sheet)[0]))

    def test_a_hebrew_review_against_other_english_is_not_imported(self):
        key = self.trainable_key()
        returned = self.tmp / "returned.csv"
        rows = self.rows("he")
        for r in rows:
            if r["key"] == key:
                r.update(english_for_reference=r["english_for_reference"] + " (other wording)",
                         status="approved", reviewer="H", date="2026-12-31")
        write(returned, rows, review.LANG_COLUMNS["he"])
        result = review.import_reviews(returned, "he", self.tmp)
        self.assertEqual(result["copied"], 0)
        self.assertIn(key, result["skipped_changed_text"])
        write(self.tmp / "he.csv", rows, review.LANG_COLUMNS["he"])  # edited in place instead
        self.assertTrue(any(key in p for p in review._language_problems(self.tmp)))

    def test_examples_come_from_the_items_the_template_wrote(self):
        import json
        items = [json.loads(l) for l in (review.HERE / "eval/aidal-business-eval-v1.jsonl").read_text(
            encoding="utf-8").splitlines()]
        for lang in ("en", "he"):
            rows = {r["key"]: r for r in self.rows(lang)}
            answer = next(x["answer"] for x in items if x["template"] == f"insufficient_info/train/{lang}/0")
            self.assertEqual(rows["v1.insufficient_info.train.0.answer"]["example"], answer)
            question = next(x["q"] for x in items if x["template"] == f"arithmetic/eval/{lang}/0")
            self.assertEqual(rows["v1.arithmetic.eval.0.question"]["example"], question)
            self.assertRegex(rows["v1.arithmetic.eval.0.question"]["example"], r"\d")

    def test_numeric_placeholders_are_filled_with_numbers(self):
        numeric = review.NUMERIC
        for lang in ("en", "he"):
            for r in self.rows(lang):
                names = re.findall(r"\{(\w+)\}", r["text"])
                if not r["example"] or not set(names) & numeric:
                    continue
                parts = re.split(r"(\{\w+\})", r["text"])
                pattern = "".join(f"(?P<{p[1:-1]}_{i}>.+?)" if re.fullmatch(r"\{\w+\}", p) else re.escape(p)
                                  for i, p in enumerate(parts))
                m = re.search(pattern + ("$" if parts[-1] == "" else ""), r["example"], re.S)
                self.assertTrue(m, (lang, r["key"], r["example"]))
                for g, v in m.groupdict().items():
                    if g.rsplit("_", 1)[0] in numeric:
                        self.assertRegex(v, r"\d", (lang, r["key"], g, v))

    def test_gross_is_the_amount_including_vat(self):
        self.assertIn("including VAT", review.PLACEHOLDERS["gross"])

    def trainable_key(self):
        """A key with Hebrew text that is not held-out benchmark text, so a review can approve it."""
        return next(r["key"] for r in review._rows() if r["he"].strip() and not review.held_out(r["key"]))

    def test_held_out_benchmark_text_is_never_approved_for_training(self):
        # Fable's review of 03fd2de: approving the wording of the v3 templates opened them for training
        held = [r["key"] for r in review._rows() if r["he"].strip() and review.held_out(r["key"])]
        self.assertTrue(any(k.startswith("v3.") for k in held) and any(".eval." in k for k in held))
        for key in held:
            self.approve_both(key, he_date="2026-12-23")
        self.assertEqual(review.merge(self.tmp, self.sheet), [])
        for key in held:
            self.assertFalse(review.approved_for_training([key], self.sheet), key)
            self.assertTrue(any("POLICY.md" in p for p in review.gate_problems([key], self.sheet)), key)

    def test_which_keys_are_held_out(self):
        for key in ("v3.distractor.0", "v3.gold.quote.0", "v2.freetext.x", "v2.safety.oven.0",
                    "v1.quote.eval.0.question", "v1.names.eval.parts.0", "v1.scenario.safety.eval.gas-smell.ask"):
            self.assertTrue(review.held_out(key), key)
        for key in ("v1.quote.train.0.question", "v1.names.train.customers.0", "v1.days.0", "v1.opwords.+",
                    "v1.scenario.safety.train.brake-leak.ask"):
            self.assertFalse(review.held_out(key), key)

    def approve_both(self, key, he_date="2026-12-31"):
        self.fill("en", key, status="approved", reviewer="Alice", date="2026-12-22")
        self.fill("he", key, status="approved", reviewer="Bob", date=he_date)

    def test_a_typed_merged_record_that_merge_would_not_write_is_refused(self):
        key = self.trainable_key()
        self.approve_both(key)
        rows = review.read_sheet(self.sheet)
        for r in rows:
            if r["key"] == key:  # GPT's input: a "merged:" note typed by hand, never produced by merge
                r.update(status="approved", reviewer="Alice", date="2026-12-22",
                         notes="merged: en: approved by Alice on 2026-12-22; he: approved by Bob on 2026-12-22")
        write(self.sheet, rows, review.COLUMNS)
        self.assertFalse(review.approved_for_training([key], self.sheet))
        self.assertTrue(any(key in p for p in review.gate_problems([key], self.sheet)))

    def test_the_gate_checks_the_language_sheets_itself(self):
        key = self.trainable_key()
        self.approve_both(key)
        self.assertEqual(review.merge(self.tmp, self.sheet), [])
        # every key here is model-written and so never trainable; the sheet checks still guard any other row
        with patch.object(review, "model_drafted", return_value=False):
            self.assertTrue(review.approved_for_training([key], self.sheet))
            self.fill("he", key, date="yesterday")  # edited after merge
            self.assertFalse(review.approved_for_training([key], self.sheet))

    def test_a_language_review_needs_a_real_date(self):
        key = self.trainable_key()
        self.approve_both(key, he_date="2026-13-40")
        self.assertTrue(any("date" in p for p in review.merge(self.tmp, self.sheet)))

    def test_parts_is_the_price_of_the_one_part(self):
        self.assertEqual(review.PLACEHOLDERS["parts"], "the price of that one part in ILS")

    def test_an_invisible_reviewer_is_not_a_name(self):
        key = self.trainable_key()
        for name in ("\u200b", "\u200e\u200f", "\ufeff", "\u00a0", "\u2060 \u200b", "--", "\u200bA"[:1],
                     "\u3164", "\u115f", "\u1160", "\uffa0", "\u2800", "\u3164\u200b\u3164"):
            review.split(self.tmp)
            self.fill("en", key, status="approved", reviewer=name, date="2026-12-22")
            self.fill("he", key, status="approved", reviewer=name, date="2026-12-22")
            self.assertTrue(review.merge(self.tmp, self.sheet), repr(name))
            self.assertFalse(review.approved_for_training([key], self.sheet), repr(name))
        rows = review.read_sheet(self.sheet)  # the merged record is held to the same rule
        rows[0].update(status="needs_change", reviewer="en: \u3164; he: \u3164", date="2026-12-22", notes="x")
        write(self.sheet, rows, review.COLUMNS)
        self.assertTrue(any("reviewer" in p for p in review.check(self.sheet)[0]))

    def test_real_names_are_names(self):
        for name in ("Alice", "J. Smith 2", "José Núñez", "אבי כהן", "Ø", "7"):
            self.assertTrue(review._named(name), name)
        for name in ("\u3164", "\u115f\u1160", "\uffa0", "\u2800", "", "  ", "\u3164A"[:1]):
            self.assertFalse(review._named(name), repr(name))

    def test_placeholder_descriptions_follow_their_template(self):
        rows = self.rows("en")

        def legend(prefix, name):
            r = next(r for r in rows if r["key"].startswith(prefix) and "{" + name + "}" in r["text"])
            return r["placeholders"]
        self.assertIn("{per} = complete jobs", legend("v1.capacity.", "per"))
        self.assertIn("{per} = complete jobs", legend("v1.capacity_break.", "per"))
        self.assertIn("{per} = units the booked repairs need in total", legend("v3.inventory.", "per"))
        self.assertIn("{avail} = working hours", legend("v1.capacity_break.", "avail"))
        self.assertIn("{invoice} = an invoice number", legend("v1.duplicate_payment.", "invoice"))
        self.assertIn("{invoice} = an invoice amount", legend("v3.balance.", "invoice"))
        self.assertIn("{inv1} = an invoice number", legend("v2.template.", "inv1"))

    @unittest.skipUnless(review.has_openpyxl(), "openpyxl not installed")
    def test_xlsx_round_trip(self):
        import openpyxl
        out = self.tmp / "xlsx"
        paths = review.write_xlsx(self.tmp, out)
        self.assertEqual(sorted(p.name for p in paths), ["review-en.xlsx", "review-he.xlsx"])
        wb = openpyxl.load_workbook(out / "review-he.xlsx")
        ws = wb["Review"]
        self.assertTrue(ws.sheet_view.rightToLeft)
        header = [c.value for c in ws[1]]
        self.assertEqual(header, review.LANG_COLUMNS["he"])
        self.assertEqual(ws.max_row - 1, 278)
        key = ws.cell(row=2, column=1).value
        ws.cell(row=2, column=header.index("status") + 1, value="approved")
        ws.cell(row=2, column=header.index("reviewer") + 1, value="H. Reviewer")
        ws.cell(row=2, column=header.index("date") + 1, value="2026-12-31")
        wb.save(out / "review-he.xlsx")
        result = review.import_reviews(out / "review-he.xlsx", "he", self.tmp)
        self.assertEqual(result["copied"], 1)
        self.assertEqual({r["key"]: r for r in self.rows("he")}[key]["status"], "approved")


if __name__ == "__main__":
    unittest.main()
