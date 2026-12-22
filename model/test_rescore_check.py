"""Tests for rescore_check.py on a synthetic results folder. Standard library only."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import rescore_check as rc

CK, TK = "a" * 64, "b" * 64


def build(out, runs=rc.RUNS, params=rc.PARAMETERS):
    (out / "commit.txt").write_text("c" * 40 + "\n")
    (out / "code.sha256").write_text("d  model/train.py\ne  model/generate.py\n")
    (out / "v1-null-check.json").write_text(json.dumps({"reference answers (must be full marks)":
                                                        {"eval": "240/240", "seen": "72/72"}}))
    (out / "v2-null-check.json").write_text(json.dumps({f"{l}: reference replies": {"eval": "160/160", "seen": "20/20"}
                                                        for l in ("en", "he")}))
    v3 = {f"{l}: reference answers": "96/96" for l in ("en", "he")}
    v3.update({f"{l}: null: empty": {"pairs": "0/48", "items": "0/96"} for l in ("en", "he")})
    (out / "v3-null-check.json").write_text(json.dumps(v3))
    ckpt = {"sha256": CK, "tokenizer_sha256": TK, "parameters": params, "ctx": 256}
    for run in runs:
        d = out / run
        for sub in ("v1", "v2", "v3"):
            (d / sub).mkdir(parents=True)
        (d / "files.sha256").write_text(f"{CK}  ck/{run}/aidal-best.pt\n{TK}  ck/{run}/tokenizer.model\n")
        for name in ("v1.json", "tokenizer.json", "v1/report.json"):
            (d / name).write_text("{}")
        for lang in ("en", "he"):
            (d / f"v2/report-{lang}.json").write_text(json.dumps({"checkpoint": ckpt, "strict": {"eval": {
                "decisions": {"pairs": {"passed": 0, "total": 40}}, "numeric": {"passed": 0, "total": 80}}}}))
            (d / f"v3/report-{lang}.json").write_text(json.dumps({"checkpoint": ckpt, "numeric": {
                "pairs": {"passed": 0, "total": 48}, "items": {"passed": 0, "total": 96}}}))
        for rel, n in rc.LINES.items():
            (d / rel).write_text("{}\n" * n)
    for lang in ("en", "he"):
        (out / f"grading-{lang}").mkdir()
        (out / f"grading-{lang}" / "key.json").write_text("{}")
        (out / f"grading-{lang}" / "sheet.csv").write_text("row\n" + "x\n" * (30 * len(runs)), encoding="utf-8-sig")
    for name in ("label-sample-en.csv", "label-sample-v3-en.csv"):
        (out / name).write_text("id\n" + "x\n" * 60, encoding="utf-8-sig")


class RescoreCheckTests(unittest.TestCase):
    def setUp(self):
        self.out = Path(tempfile.mkdtemp())
        build(self.out)

    def tearDown(self):
        shutil.rmtree(self.out)

    def test_a_complete_folder_passes(self):
        self.assertEqual(rc.check(self.out), [])

    def test_the_expected_size_is_the_trained_model(self):
        self.assertEqual(rc.PARAMETERS, 12_575_680)

    def test_each_kind_of_problem_is_reported(self):
        cases = [
            (lambda: (self.out / "v8-b/v3/numeric-he.replies.jsonl").write_text("{}\n" * 95), "95 replies"),
            (lambda: (self.out / "v8-a/v2/report-en.json").unlink(), "missing"),
            (lambda: (self.out / "v7-c-sft/files.sha256").write_text(f"{'f' * 64}  x/aidal-best.pt\n{TK}  x/tokenizer.model\n"),
             "hash differs"),
            (lambda: (self.out / "v8-b" / "aidal-best.pt").write_text("w"), "weights"),
            (lambda: (self.out / "grading-he" / "key.json").unlink(), "key.json"),
            (lambda: (self.out / "commit.txt").write_text("main\n"), "commit"),
            (lambda: (self.out / "v3-null-check.json").write_text(json.dumps({"en: reference answers": "95/96"})),
             "96/96"),
        ]
        for change, words in cases:
            shutil.rmtree(self.out)
            self.out.mkdir()
            build(self.out)
            change()
            problems = rc.check(self.out)
            self.assertTrue(any(words in p for p in problems), (words, problems))

    def test_a_different_model_size_is_reported_not_hidden(self):
        shutil.rmtree(self.out)
        self.out.mkdir()
        build(self.out, params=99380)
        self.assertTrue(any("expected 12575680" in p for p in rc.check(self.out)))
        self.assertEqual(rc.check(self.out, parameters=0), [])

    def test_a_partial_run(self):
        shutil.rmtree(self.out)
        self.out.mkdir()
        build(self.out, runs=("v8-b",))
        self.assertEqual(rc.check(self.out, runs=("v8-b",)), [])
        self.assertTrue(rc.check(self.out))  # all three runs are expected by default


if __name__ == "__main__":
    unittest.main()
