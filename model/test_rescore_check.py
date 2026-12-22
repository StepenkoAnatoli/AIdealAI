"""Tests for rescore_check.py on a synthetic results folder. Standard library only."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import rescore_check as rc

CK, TK = "a" * 64, "b" * 64
NULL = {v: rc.null_check_output(v) for v in ("v1", "v2", "v3")}


def build(out, runs=rc.RUNS, params=rc.PARAMETERS):
    (out / "commit.txt").write_text(rc._head() + "\n")
    (out / "code.sha256").write_text("".join(f"{rc._sha256(rc.HERE / n)}  model/{n}\n" for n in rc.CODE))
    for v in ("v1", "v2", "v3"):  # the real output of this checkout's null checks
        (out / f"{v}-null-check.json").write_bytes(NULL[v])
    ckpt = {"sha256": CK, "tokenizer_sha256": TK, "parameters": params, "ctx": 256}
    for run in runs:
        d = out / run
        for sub in ("v1", "v2", "v3"):
            (d / sub).mkdir(parents=True)
        (d / "files.sha256").write_text(f"{CK}  ck/{run}/aidal-best.pt\n{TK}  ck/{run}/tokenizer.model\n")
        v1 = {"checkpoint": ckpt, "eval": {"passed": 0, "total": 240}, "seen": {"passed": 0, "total": 72}}
        (d / "v1.json").write_text(json.dumps(v1))
        (d / "v1/report.json").write_text(json.dumps(v1))
        (d / "tokenizer.json").write_text(json.dumps({"tokenizer": TK, "by_language": {}}))
        for lang in ("en", "he"):
            (d / f"v2/report-{lang}.json").write_text(json.dumps({"checkpoint": ckpt, "strict": {"eval": {
                "decisions": {"pairs": {"passed": 0, "total": 40}}, "numeric": {"passed": 0, "total": 80}}}}))
            (d / f"v3/report-{lang}.json").write_text(json.dumps({"checkpoint": ckpt, "numeric": {
                "pairs": {"passed": 0, "total": 48}, "items": {"passed": 0, "total": 96}}}))
        for rel in rc.LINES:
            frozen = {x["id"]: x for x in rc._frozen(rel)}
            rows = []
            for n, i in enumerate(rc.expected_ids(rel)):
                row = {"id": i, "reply": f"reply {n} of {run}", "stop": "eos"}
                if "freetext" in rel:
                    row.update(category=frozen[i]["category"], flags=["flag"] if n % 3 == 0 else [])
                else:
                    row.update(passed=n % 2 == 0, reason="r", family=frozen[i].get("family"), split="eval",
                               prompt_tokens=10, truncated=False)
                    if "v1/" not in rel:
                        row["category"] = "right" if n % 2 == 0 else "wrong"
                    if "v3/" in rel:
                        row.update(role=frozen[i]["role"], pair=frozen[i]["pair"], variant=frozen[i]["variant"])
                rows.append(row)
            (d / rel).write_text("".join(json.dumps(r) + "\n" for r in rows))
    import bench_v2_freetext
    import bench_v2_labels
    import bench_v3_labels
    last = out / runs[-1]
    for lang in ("en", "he"):  # the real writers, as rescore.sh calls them
        bench_v2_freetext.sheet(lang, {r: out / r / f"v2/freetext-{lang}.replies.jsonl" for r in runs},
                                out / f"grading-{lang}")
    bench_v2_labels.sample(last / "v2/strict-en.replies.jsonl", "en", 60, out / "label-sample-en.csv")
    bench_v3_labels.sample(last / "v3/numeric-en.replies.jsonl", 60, out / "label-sample-v3-en.csv")


class RescoreCheckTests(unittest.TestCase):
    def setUp(self):
        self.out = Path(tempfile.mkdtemp())
        build(self.out)

    def tearDown(self):
        shutil.rmtree(self.out)

    def edit_sheet(self, lang, **values):
        import csv
        path = self.out / f"grading-{lang}" / "sheet.csv"
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        header = list(rows[0])
        rows[0].update(values)
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=header)
            w.writeheader()
            w.writerows(rows)

    def edit_replies(self, rel, drop=(), set_=None):
        path = self.out / rel
        rows = [json.loads(l) for l in path.read_text().splitlines()]
        for r in rows:
            for k in drop:
                r.pop(k, None)
            r.update(set_ or {})
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))

    def test_a_complete_folder_passes(self):
        self.assertEqual(rc.check(self.out), [])

    def test_the_expected_size_is_the_trained_model(self):
        self.assertEqual(rc.PARAMETERS, 12_575_680)

    def test_each_kind_of_problem_is_reported(self):
        cases = [
            (lambda: (self.out / "v8-b/v3/numeric-he.replies.jsonl").write_text("{}\n" * 95), "95 replies"),
            (lambda: (self.out / "v8-b/v3/report-en.json").write_text("{}"), "v3/report-en.json"),
            (lambda: (self.out / "v8-a/v1/report.json").write_text("{}"), "v1/report.json"),
            (lambda: (self.out / "v8-a/tokenizer.json").write_text("{}"), "tokenizer.json"),
            (lambda: (self.out / "v8-b/v2/strict-en.replies.jsonl").write_text(
                (self.out / "v8-b/v2/strict-en.replies.jsonl").read_text().replace('"id": "', '"id": "x', 1)), "ids"),
            (lambda: (self.out / "v8-b/v2/strict-he.replies.jsonl").write_text(
                "not json\n" + "".join((self.out / "v8-b/v2/strict-he.replies.jsonl").read_text().splitlines(True)[1:])),
             "not valid JSON"),
            (lambda: (self.out / "v8-b/v3/numeric-en.replies.jsonl").write_text(
                "".join([(self.out / "v8-b/v3/numeric-en.replies.jsonl").read_text().splitlines(True)[0]] * 96)), "ids"),
            (lambda: (self.out / "code.sha256").write_text(f"{'0' * 64}  model/train.py\n{'0' * 64}  model/generate.py\n"),
             "model/train.py"),
            (lambda: (self.out / "commit.txt").write_text("c" * 40 + "\n"), "commit"),
            (lambda: (self.out / "v2-null-check.json").write_text(json.dumps({"en: reference replies": {},
                                                                              "he: reference replies": {}})), "v2-null"),
            (lambda: (self.out / "v1-null-check.json").write_text(json.dumps(
                {"reference answers (must be full marks)": {"eval": "1/1"}})), "v1-null"),
            # GPT's input: reference answers only, no null baselines at all
            (lambda: (self.out / "v3-null-check.json").write_text(json.dumps(
                {"en: reference answers": "96/96", "he: reference answers": "96/96"})), "v3-null-check.json"),
            (lambda: (self.out / "v2-null-check.json").write_bytes(
                NULL["v2"].replace(b'"decision_items": "13/80"', b'"decision_items": "12/80"', 1)), "v2-null-check.json"),
            (lambda: (self.out / "v8-a/v2/report-en.json").unlink(), "missing"),
            (lambda: (self.out / "v7-c-sft/files.sha256").write_text(f"{'f' * 64}  x/aidal-best.pt\n{TK}  x/tokenizer.model\n"),
             "hash differs"),
            (lambda: (self.out / "v8-b" / "aidal-best.pt").write_text("w"), "weights"),
            (lambda: (self.out / "grading-he" / "key.json").unlink(), "key.json"),
            # GPT's inputs: an empty key, a sheet of placeholder rows, a label sample of placeholder rows
            (lambda: (self.out / "grading-en" / "key.json").write_text("{}"), "grading-en"),
            (lambda: (self.out / "grading-he" / "sheet.csv").write_text("row\n" + "x\n" * 90, encoding="utf-8-sig"),
             "grading-he"),
            (lambda: (self.out / "label-sample-en.csv").write_text("id\n" + "x\n" * 60, encoding="utf-8-sig"),
             "label-sample-en.csv"),
            (lambda: (self.out / "label-sample-v3-en.csv").write_text(
                (self.out / "label-sample-v3-en.csv").read_text(encoding="utf-8-sig").replace("reply ", "edited ", 1),
                encoding="utf-8-sig"), "label-sample-v3-en.csv"),
            (lambda: self.edit_sheet("en", task_fit_evidence="Placeholder evidence"), "already graded"),
            (lambda: self.edit_sheet("he", flags="REVIEW REQUIRED"), "flags"),
            (lambda: self.edit_sheet("en", checks="No checks required"), "case text"),
            (lambda: self.edit_sheet("he", red_flags=""), "case text"),
            (lambda: self.edit_replies("v8-b/v2/strict-en.replies.jsonl", drop=("passed", "reason")), "passed"),
            (lambda: self.edit_replies("v8-a/v3/numeric-he.replies.jsonl", drop=("category",)), "category"),
            (lambda: self.edit_replies("v7-c-sft/v1/replies.jsonl", set_={"passed": "yes"}), "passed"),
            (lambda: self.edit_replies("v8-b/v2/freetext-en.replies.jsonl", drop=("flags",)), "flags"),
            (lambda: (self.out / "grading-en" / "sheet.csv").write_text(
                (self.out / "grading-en" / "sheet.csv").read_text(encoding="utf-8-sig").replace("reply ", "edited ", 1),
                encoding="utf-8-sig"), "grading-en"),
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
