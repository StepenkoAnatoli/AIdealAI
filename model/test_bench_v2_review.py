"""Regression tests for the first independent review of benchmark v2 (2026-12-22).

One test per confirmed finding. Standard library only.
"""
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from decimal import Decimal
from pathlib import Path

import bench_v2_freetext as ft
import bench_v2_protocol as P
import bench_v2_tasks as tasks
import bench_v2_templates as T
import template_review as review
from bench_v2_score import score

HERE = Path(__file__).resolve().parent


class GoldFieldsAreDefinedTests(unittest.TestCase):
    """Finding 1: a gold answer may only depend on what the prompt defines."""

    def test_verify_and_amount_are_explained_in_the_format(self):
        for lang in ("en", "he"):
            self.assertRegex(T.DECISION_FORMAT["duplicate_payment"][lang], r'"verify": <[^>]+>')
            self.assertRegex(T.DECISION_FORMAT["overdue_reminder"][lang], r'"amount": <[^>]+>')
            self.assertRegex(T.DECISION_FORMAT["overdue_reminder"][lang], r'"days_overdue": <[^>]+>')

    def test_reminder_questions_say_no_reminder_was_sent_and_name_an_overdue_reminder(self):
        for x in tasks.load("en"):
            if x["family"] == "overdue_reminder":
                self.assertIn("no reminder has been sent", x["q"].lower())
                self.assertIn("overdue-payment reminder", x["q"])
        for x in tasks.load("he"):
            if x["family"] == "overdue_reminder":
                self.assertIn("לא נשלחה תזכורת", x["q"])
                self.assertIn("איחור בתשלום", x["q"])


class CapacityTests(unittest.TestCase):
    """Finding 2: pooling hours or ignoring the break must not give the answer."""

    def test_wrong_methods_give_wrong_answers(self):
        for lang in tasks.LANGS:
            items = [x for x in tasks.load(lang) if x["family"] in tasks.REGENERATED]
            self.assertEqual(len(items), 24)
            for x in items:
                self.assertNotIn(Decimal(x["gold"]["value"]),
                                 tasks.wrong_methods(x["family"], x["tool"]["args"], x["facts"]), x["id"])

    def test_ignoring_the_break_fails_in_every_form(self):
        for x in (y for y in tasks.load("en") if y["family"] == "capacity_break"):
            a = x["tool"]["args"]
            guess = Decimal(a["workers"]) * (Decimal(x["facts"]["shift"]) // Decimal(str(a["job_hours"])))
            self.assertFalse(score(x, '{"answer": {"value": %s, "unit": "jobs"}}' % guess)[0], x["id"])
            self.assertFalse(score(x, json.dumps({"tool": "calculate", "args": {
                "a": a["workers"], "b": int(Decimal(x["facts"]["shift"]) // Decimal(str(a["job_hours"]))),
                "op": "*"}}))[0], x["id"])


class RegeneratedItemsAreHeldOutTests(unittest.TestCase):
    """The regenerated capacity items get the same leakage checks as v1's held-out items."""

    @classmethod
    def setUpClass(cls):
        import business_tasks as bt
        cls.bt = bt
        cls.train = [x for seed in (1, 2, 3, 20261222) for x in bt.generate("train", 3000, seed)]
        cls.items = [x for lang in tasks.LANGS for x in tasks.load(lang)
                     if x["family"] in tasks.REGENERATED and x["split"] == "eval"]

    def test_templates_questions_numbers_and_names_are_not_in_training(self):
        from test_business_tasks import signature, words
        train_sig = {signature(x, x["q"]) for x in self.train}
        train_words = {words(x, x["q"]) for x in self.train}
        train_facts = {(x["family"], tuple(sorted(self.bt.numbers(x["q"])))) for x in self.train}
        names = {x[f] for x in self.train for f in ("shop", "customer")} - {""}
        for x in self.items:
            self.assertNotIn(signature(x, x["q"]), train_sig, x["id"])
            self.assertNotIn(words(x, x["q"]), train_words, x["id"])
            self.assertNotIn((x["family"], tuple(sorted(self.bt.numbers(x["q"])))), train_facts, x["id"])
            self.assertNotIn(x["shop"], names, x["id"])


class SummaryTests(unittest.TestCase):
    """Finding 3: the re-scoring summary must not mix v1's phrase screen into its numeric score."""

    def test_summary_reports_v1_numeric_and_written_apart(self):
        script = (HERE / "rescore.sh").read_text(encoding="utf-8")
        code = script.split("<<'EOF'\n", 1)[1].split("\nEOF\n", 1)[0]
        tmp = Path(tempfile.mkdtemp())
        try:
            groups = {"quote/en": {"passed": 3, "total": 10}, "safety/en": {"passed": 9, "total": 10},
                      "quote/he": {"passed": 0, "total": 10}, "safety/he": {"passed": 1, "total": 10}}
            (tmp / "run").mkdir()
            (tmp / "run" / "v1.json").write_text(json.dumps({"eval": {"groups": groups,
                                                                       "by_language": {"en": {"passed": 12, "total": 20}}}}))
            (tmp / "run" / "v2").mkdir()
            cell = {"passed": 0, "total": 1}
            for lang in ("en", "he"):
                (tmp / "run" / "v2" / f"report-{lang}.json").write_text(json.dumps({"strict": {
                    "eval": {"numeric": cell, "decisions": {"pairs": cell}}, "seen": {"numeric": cell}}}))
            out = subprocess.run([sys.executable, "-", str(tmp), "run"], input=code, capture_output=True,
                                 text=True, check=True).stdout
            en = next(line for line in out.splitlines() if line.startswith("run") and " en " in line)
            self.assertIn("3/10", en)
            self.assertIn("9/10", en)
            self.assertNotIn("12/20", en)
        finally:
            shutil.rmtree(tmp)


class BlindingTests(unittest.TestCase):
    """Finding 4: the sheet order must not be replayable from the code."""

    def test_each_sheet_has_its_own_recorded_seed(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            replies = tmp / "a.jsonl"
            replies.write_text("".join(json.dumps({"id": c["id"], "reply": "x", "flags": []}) + "\n"
                                       for c in ft.load("en")), encoding="utf-8")
            seeds, orders = [], []
            for name in ("one", "two"):
                ft.sheet("en", {"a": replies, "b": replies}, tmp / name)
                key = json.loads((tmp / name / "key.json").read_text())
                seeds.append(key["seed"])
                orders.append([v["checkpoint"] + v["case"] for v in key["responses"].values()])
            self.assertNotEqual(seeds[0], seeds[1])
            self.assertNotEqual(orders[0], orders[1])
            import inspect
            self.assertIsNone(inspect.signature(ft.sheet).parameters["seed"].default)
        finally:
            shutil.rmtree(tmp)


class HugeNumberTests(unittest.TestCase):
    """Finding 5: absurd numbers are refused at once instead of stalling the scorer."""

    def test_huge_exponents_and_long_integers_are_refused_quickly(self):
        x = next(y for y in tasks.load("en") if y["family"] == "overdue_reminder")
        for value in ("1e999999999", "1e-999999999", "9" * 5000, "1E+99999999"):
            reply = x["reference"].replace('"days_overdue": ', f'"days_overdue": {value}, "_": ', 1)
            reply = re.sub(r'"_": \d+', '"_": 0', reply)
            start = time.time()
            for r in (reply, '{"answer": {"value": %s, "unit": "ILS"}}' % value):
                with self.assertRaises(P.ReplyError):
                    P.parse(r)
            self.assertLess(time.time() - start, 1.0, value)

    def test_whole_numbers_written_with_a_decimal_point_are_accepted(self):
        x = next(y for y in tasks.load("en") if y["family"] == "inventory")
        args = {k: float(v) for k, v in x["tool"]["args"].items()}
        self.assertTrue(score(x, json.dumps({"tool": x["tool"]["tool"], "args": args}))[0])


class GateTests(unittest.TestCase):
    """Finding 6: the gate must not approve nothing, or text with a pending correction."""

    def test_empty_key_list_approves_nothing(self):
        self.assertFalse(review.approved_for_training([]))

    def test_an_approved_row_with_a_correction_does_not_count(self):
        tmp = Path(tempfile.mkdtemp()) / "sheet.csv"
        try:
            review.export(tmp)
            rows = review.read_sheet(tmp)
            rows[0].update(status="approved", reviewer="A. Reviewer", date="2026-12-30", corrected_he="תיקון")
            with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=review.COLUMNS)
                w.writeheader()
                w.writerows(rows)
            self.assertTrue(review.check(tmp)[0])
            self.assertFalse(review.approved_for_training([rows[0]["key"]], tmp))
        finally:
            shutil.rmtree(tmp.parent)


class ReviewSheetTests(unittest.TestCase):
    """Finding 8: reviewers must see the answers that decide pass or fail."""

    def test_golds_and_grading_guidance_are_in_the_sheet(self):
        keys = {r["key"] for r in review._rows()}
        for s in T.SAFETY_PAIRS:
            self.assertIn(f"v2.gold.safety.{s['id']}.hazard", keys)
        self.assertIn("v2.gold.duplicate_payment.not_duplicate", keys)
        self.assertIn(f"v2.freetext.{ft.C.CASES[0]['id']}.grading", keys)


class CorpusPinInCITests(unittest.TestCase):
    """Finding 7: CI must run the byte-for-byte corpus pin."""

    def test_ci_runs_the_corpus_pin(self):
        ci = (HERE.parent / ".github/workflows/offline.yml").read_text(encoding="utf-8")
        self.assertIn("test_build_corpus.cjs", ci)


if __name__ == "__main__":
    unittest.main()
