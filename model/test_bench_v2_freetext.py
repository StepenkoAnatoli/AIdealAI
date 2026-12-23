"""Free-text track and template review (benchmark v2, 2026-12-22). Standard library only."""
import csv
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import bench_v2_freetext as ft
import template_review as review

HERE = Path(__file__).resolve().parent


def norm(text):
    return " ".join(re.sub(r"[^\w\s]", " ", text.casefold()).split())


class FreeTextTests(unittest.TestCase):
    def test_frozen_cases_match_the_source(self):
        for lang in ft.LANGS:
            self.assertEqual(json.loads(json.dumps(ft.build(lang), sort_keys=True)), ft.load(lang))

    def test_cases_cover_each_category_in_both_languages(self):
        for lang in ft.LANGS:
            cases = ft.load(lang)
            self.assertEqual({c["category"] for c in cases},
                             {"customer_service", "conversation", "business_reasoning"})
            self.assertEqual(len({c["id"] for c in cases}), len(cases))
            for c in cases:
                self.assertTrue(c["checks"] and c["red_flags"] and c["prompt"].strip(), c["id"])
                share = sum(bool(ft.HEBREW.match(ch)) for ch in ft.LETTER.findall(c["prompt"]))
                self.assertEqual(share > 0, lang == "he", c["id"])

    def test_prompts_are_not_training_or_other_test_prompts(self):
        core = json.loads(subprocess.check_output(["node", str(HERE / "build-corpus.cjs"), "--core-only"]))
        seen = {norm(r["text"].split("\n")[0][len("User: "):]) for r in core}
        seen |= {norm(q["q"]) for q in json.loads((HERE.parent / "general/model-ab.json").read_text())["questions"]}
        seen |= {norm(json.loads(line)["prompt"]) for line in (HERE / "eval-cases.jsonl").read_text().splitlines()}
        for lang in ft.LANGS:
            self.assertEqual([c["id"] for c in ft.load(lang) if norm(c["prompt"]) in seen], [])

    def test_flags_describe_without_scoring(self):
        case = ft.load("en")[0]
        self.assertEqual(ft.flags(case, "", "end"), ["empty"])
        self.assertIn("cut off at the token limit", ft.flags(case, "Sorry about that.", "limit"))
        self.assertIn("wrong language", ft.flags(case, "סליחה על העיכוב", "end"))
        self.assertIn("copies the prompt", ft.flags(case, case["prompt"], "end"))
        self.assertIn("repeats itself", ft.flags(case, "we are so sorry " * 4, "end"))
        self.assertTrue(any(f.startswith("numbers not in the prompt") for f in
                            ft.flags(case, "He will arrive at 15:30.", "end")))

    def test_blind_sheet_round_trip(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            for name in ("ckpt-a", "ckpt-b"):
                (tmp / f"{name}.jsonl").write_text("".join(
                    json.dumps({"id": c["id"], "reply": f"reply from {name}", "flags": []}) + "\n"
                    for c in ft.load("en")), encoding="utf-8")
            n = ft.sheet("en", {n: tmp / f"{n}.jsonl" for n in ("ckpt-a", "ckpt-b")}, tmp / "grading")
            self.assertEqual(n, 2 * len(ft.load("en")))
            sheet = (tmp / "grading/sheet.csv").read_text(encoding="utf-8-sig")
            self.assertNotIn("ckpt-a", sheet.replace("reply from ckpt-a", ""))
            rows = list(csv.DictReader(open(tmp / "grading/sheet.csv", newline="", encoding="utf-8-sig")))
            for r in rows:
                for d in ft.DIMENSIONS:
                    r[f"{d}_score"] = "3"
                    r[f"{d}_evidence"] = "checked by hand"
            with open(tmp / "grading/sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            result = ft.unblind(tmp / "grading", "en")
            self.assertEqual(set(result), {"ckpt-a", "ckpt-b"})
            self.assertEqual(result["ckpt-a"]["cases"], len(ft.load("en")))
        finally:
            shutil.rmtree(tmp)


class TemplateReviewTests(unittest.TestCase):
    def test_review_sheet_is_current(self):
        problems, counts = review.check()
        self.assertEqual(problems, [], "run: python template_review.py export")
        self.assertEqual(sum(counts.values()), len(review._rows()))

    def test_nothing_is_approved_for_training_yet(self):
        keys = [r["key"] for r in review._rows()]
        self.assertFalse(review.approved_for_training(keys))

    def test_gate_needs_a_named_reviewer_and_current_text(self):
        tmp = Path(tempfile.mkdtemp()) / "sheet.csv"
        try:
            def save(rows):
                with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.DictWriter(f, fieldnames=review.COLUMNS)
                    w.writeheader()
                    w.writerows(rows)
            review.export(tmp)
            rows = review.read_sheet(tmp)
            key = rows[0]["key"]
            rows[0]["status"] = "approved"
            save(rows)
            self.assertTrue(review.check(tmp)[0], "approved without reviewer must be a problem")
            self.assertFalse(review.approved_for_training([key], tmp))
            rows[0]["reviewer"], rows[0]["date"] = "A. Reviewer", "2026-12-30"
            save(rows)
            # approvals come only from the language sheets through merge (test_review_sheets.py)
            self.assertFalse(review.approved_for_training([key], tmp))
            self.assertFalse(review.approved_for_training([key, rows[1]["key"]], tmp))
            rows[0]["text_sha256"] = "0" * 16
            save(rows)
            self.assertFalse(review.approved_for_training([key], tmp), "stale review must not count")
        finally:
            shutil.rmtree(tmp.parent)

    def test_export_keeps_reviews_of_unchanged_text(self):
        tmp = Path(tempfile.mkdtemp()) / "sheet.csv"
        try:
            review.export(tmp)
            rows = review.read_sheet(tmp)
            rows[3].update(status="needs_change", reviewer="A. Reviewer", date="2026-12-30", notes="awkward")
            with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=review.COLUMNS)
                w.writeheader()
                w.writerows(rows)
            again = review.export(tmp)
            self.assertEqual(again[3]["status"], "needs_change")
            self.assertEqual(again[3]["notes"], "awkward")
        finally:
            shutil.rmtree(tmp.parent)


if __name__ == "__main__":
    unittest.main()
