"""Regression tests for the checkpoint benchmark (PR #19 repair, 2026-12-22).

At 2907ede benchmark.py built its business questions from training
templates, scored by substring and reported one mixed total. These tests run
without torch: they score saved replies.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import benchmark
import business_tasks as bt

HERE = Path(__file__).resolve().parent


class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = bt.eval_set()

    def test_frozen_eval_file_hash_is_recorded(self):
        data = (HERE / bt.EVAL_PATH).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), benchmark.EVAL_SHA256)

    def test_report_records_the_scoring_code(self):
        report = benchmark.score_replies(self.items, {})
        self.assertEqual(set(report["scorer_sha256"]), set(benchmark.SCORER_FILES))
        for name, digest in report["scorer_sha256"].items():
            self.assertEqual(digest, hashlib.sha256((HERE / name).read_bytes()).hexdigest())

    def test_null_check_command_passes(self):
        subprocess.run([sys.executable, str(HERE / "benchmark.py"), "--null-check"], capture_output=True, check=True)

    def test_reference_replies_score_full_marks(self):
        report = benchmark.score_replies(self.items, {x["id"]: x["answer"] for x in self.items})
        for split in ("eval", "seen"):
            self.assertEqual(report[split]["passed"], report[split]["total"], split)

    def test_null_replies_score_zero(self):
        for name, replies in benchmark.null_replies(self.items).items():
            report = benchmark.score_replies(self.items, replies)
            self.assertEqual(report["eval"]["passed"], 0, name)
            self.assertEqual(report["seen"]["passed"], 0, name)

    def test_held_out_total_excludes_seen_templates_and_taught_prompts(self):
        replies = {x["id"]: x["answer"] for x in self.items if x["split"] == "seen"}
        report = benchmark.score_replies(self.items, replies)
        self.assertEqual(report["eval"]["passed"], 0)
        self.assertGreater(report["seen"]["passed"], 0)
        self.assertNotIn("taught", report)

    def test_report_breaks_results_down_by_family_and_language(self):
        report = benchmark.score_replies(self.items, {})
        for x in self.items:
            key = f"{x['family']}/{x['lang']}"
            self.assertIn(key, report[x["split"]]["groups"])

    def test_missing_replies_count_as_failures(self):
        report = benchmark.score_replies(self.items, {})
        self.assertEqual(report["eval"]["total"], sum(x["split"] == "eval" for x in self.items))
        self.assertEqual(report["eval"]["passed"], 0)

    def test_scores_saved_replies_from_the_command_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "replies.jsonl"
            path.write_text("".join(json.dumps({"id": x["id"], "reply": x["answer"]}) + "\n"
                                    for x in self.items), encoding="utf-8")
            out = subprocess.run([sys.executable, str(HERE / "benchmark.py"), "--replies", str(path)],
                                 capture_output=True, text=True, check=True)
            report = json.loads(out.stdout)
            self.assertEqual(report["eval_sha256"], benchmark.EVAL_SHA256)
            self.assertEqual(report["eval"]["passed"], report["eval"]["total"])


if __name__ == "__main__":
    unittest.main()
