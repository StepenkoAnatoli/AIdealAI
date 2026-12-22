"""Tests for the per-language review sheets (review/en.csv, review/he.csv). Standard library only;
the .xlsx tests skip when openpyxl is not installed."""
import csv
import re
import shutil
import tempfile
import unittest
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
        key = next(r["key"] for r in review._rows() if r["he"].strip())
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
        self.assertTrue(review.approved_for_training([key], self.sheet))

    def test_an_english_only_row_needs_only_the_english_review(self):
        key = next(r["key"] for r in review._rows() if not r["he"].strip())
        self.fill("en", key, status="approved", reviewer="E. Reviewer", date="2026-12-30")
        problems, row = self.merged(key)
        self.assertEqual(problems, [])
        self.assertEqual(row["status"], "approved")
        self.assertTrue(review.approved_for_training([key], self.sheet))

    def test_a_hebrew_correction_makes_the_row_need_a_change(self):
        key = next(r["key"] for r in review._rows() if r["he"].strip())
        self.fill("en", key, status="approved", reviewer="E. Reviewer", date="2026-12-30")
        self.fill("he", key, status="needs_change", reviewer="H. Reviewer", date="2026-12-31", corrected="תיקון")
        problems, row = self.merged(key)
        self.assertEqual(problems, [])
        self.assertEqual((row["status"], row["corrected_he"], row["corrected_en"]), ("needs_change", "תיקון", ""))
        self.assertFalse(review.approved_for_training([key], self.sheet))

    def test_bad_language_rows_are_refused_and_change_nothing(self):
        key = next(r["key"] for r in review._rows() if r["he"].strip())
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
        key = next(r["key"] for r in review._rows() if r["he"].strip())
        self.fill("he", key, status="needs_change", reviewer="H. Reviewer", date="2026-12-31", notes="awkward")
        review.split(self.tmp)
        row = {r["key"]: r for r in self.rows("he")}[key]
        self.assertEqual((row["status"], row["notes"]), ("needs_change", "awkward"))

    def test_import_copies_reviews_from_a_returned_csv(self):
        key = next(r["key"] for r in review._rows() if r["he"].strip())
        returned = self.tmp / "returned.csv"
        rows = self.rows("he")
        for r in rows:
            if r["key"] == key:
                r.update(status="approved", reviewer="H. Reviewer", date="2026-12-31")
        write(returned, rows, review.LANG_COLUMNS["he"])
        result = review.import_reviews(returned, "he", self.tmp)
        self.assertEqual(result["copied"], 1)
        self.assertEqual({r["key"]: r for r in self.rows("he")}[key]["status"], "approved")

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
