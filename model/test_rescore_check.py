"""Tests for rescore_check.py on a synthetic results folder. Standard library only."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import rescore_check as rc

CK, TK = "a" * 64, "b" * 64
NULL = {v: rc.null_check_output(v) for v in ("v1", "v2", "v3")}


def _reply(x, n, run):  # every other reply is the reference answer, so scores are not all zero
    if n % 2 == 0:
        return x["answer"] if "answer" in x else x["references"][0]
    return f"reply {n} of {run}"


def _write(path, rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def _dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def build(out, runs=rc.RUNS, params=rc.PARAMETERS, sp=None, tk=TK):
    """A results folder as rescore.sh writes it: replies scored by the frozen scorers and
    reports built from those scores, so only an edit can make them disagree. With a
    SentencePiece tokenizer (sp, whose file hashes to tk), the token counts and the
    tokenizer report are that tokenizer's, as on a real run."""
    import tokenizer_report

    def count(prompt, made_up):
        return len(sp.encode(b1.PROMPT.format(q=prompt))) if sp else made_up
    import bench_v2_freetext as ft
    import benchmark as b1
    import benchmark_v2 as b2
    import benchmark_v3 as b3
    import business_tasks as bt
    (out / "commit.txt").write_text(rc._head() + "\n")
    (out / "code.sha256").write_text("".join(f"{rc._sha256(rc.HERE / n)}  model/{n}\n" for n in rc.CODE))
    for v in ("v1", "v2", "v3"):  # the real output of this checkout's null checks
        (out / f"{v}-null-check.json").write_bytes(NULL[v])
    ckpt = {"sha256": CK, "tokenizer_sha256": tk, "parameters": params, "ctx": 256}
    for run in runs:
        d = out / run
        for sub in ("v1", "v2", "v3"):
            (d / sub).mkdir(parents=True)
        (d / "files.sha256").write_text(f"{CK}  ck/{run}/aidal-best.pt\n{tk}  ck/{run}/tokenizer.model\n")
        items, rows, replies = bt.eval_set(), [], {}
        for n, x in enumerate(items):
            reply, tokens = _reply(x, n, run), count(x["q"], 20 + n % 7 + (300 if n == 1 else 0))
            ok, why = b1.safe_score(x, reply)
            replies[x["id"]] = reply
            rows.append({"id": x["id"], "split": x["split"], "family": x["family"], "lang": x["lang"],
                         "prompt_tokens": tokens, "truncated": tokens > 256, "stop": "eos", "passed": ok,
                         "reason": why, "reply": reply})
        _write(d / "v1/replies.jsonl", rows)
        taught = [{"q": q, "reply": want if i == 0 else "no", "passed": i == 0} for i, (q, want) in enumerate(b1.TAUGHT)]
        _dump(d / "v1/taught.json", taught)
        v1 = dict(b1.score_replies(items, replies), checkpoint=ckpt,
                  taught=f"1/{len(taught)} (taught word for word, not held out)",
                  prompts_over_context={l: sum(r["truncated"] for r in rows if r["lang"] == l) for l in bt.LANGS})
        _dump(d / "v1.json", v1)
        _dump(d / "v1/report.json", v1)
        by_language = {}
        for lang in bt.LANGS:
            mine = [(x, r) for x, r in zip(items, rows) if x["lang"] == lang]
            tokens = [r["prompt_tokens"] for _, r in mine]
            chars = sum(len(b1.PROMPT.format(q=x["q"])) for x, _ in mine)
            by_language[lang] = {"items": len(mine), "mean_prompt_tokens": round(sum(tokens) / len(mine), 1),
                                 "max_prompt_tokens": max(tokens), "tokens_per_character": round(sum(tokens) / chars, 3),
                                 "byte_fallback_share": 0.01, "unknown_share": 0.0,
                                 "prompts_over_context": sum(t > 256 for t in tokens),
                                 "reference_answers_over_reply_budget": 0, "prompt_plus_reference_over_context": 1}
        if sp:
            by_language = tokenizer_report.report(sp, items, 256, 80)
        _dump(d / "tokenizer.json", {"tokenizer": f"ck/{run}/tokenizer.model",
                                     "vocab_size": sp.vocab_size() if sp else 6000, "ctx": 256,
                                     "reply_tokens": 80, "by_language": by_language})
        for lang in ("en", "he"):
            items, rows, replies = b2.tasks.load(lang), [], {}
            for n, x in enumerate(items):
                reply, tokens = _reply(x, n, run), count(x["prompt"], 300 if n == 3 else 30)
                ok, category, reason = b2.safe_score(x, reply)
                replies[x["id"]] = reply
                rows.append({"id": x["id"], "family": x["family"], "split": x["split"], "stop": "eos",
                             "prompt_tokens": tokens, "truncated": tokens > 256, "passed": ok, "category": category,
                             "reason": reason, "reply": reply})
            _write(d / f"v2/strict-{lang}.replies.jsonl", rows)
            free = []
            for n, case in enumerate(ft.load(lang)):
                reply = f"reply {n} of {run}"
                free.append({"id": case["id"], "category": case["category"], "stop": "eos",
                             "flags": ft.flags(case, reply, "eos"), "reply": reply})
            _write(d / f"v2/freetext-{lang}.replies.jsonl", free)
            _dump(d / f"v2/report-{lang}.json", {"checkpoint": ckpt, "lang": lang,
                                                "strict": b2.score_replies(items, replies),
                                                "strict_prompts_over_context": sum(r["truncated"] for r in rows),
                                                "freetext": {"replies": len(free)}})
            items, rows, replies = b3.tasks.load(lang), [], {}
            for n, x in enumerate(items):
                reply, tokens = _reply(x, n, run), count(x["prompt"], 40)
                ok, category, reason = b3.safe_score(x, reply)
                replies[x["id"]] = reply
                rows.append({"id": x["id"], "pair": x["pair"], "family": x["family"], "variant": x["variant"],
                             "role": x["role"], "stop": "eos", "prompt_tokens": tokens, "truncated": tokens > 256,
                             "passed": ok, "category": category, "reason": reason, "reply": reply})
            _write(d / f"v3/numeric-{lang}.replies.jsonl", rows)
            _dump(d / f"v3/report-{lang}.json", {"checkpoint": ckpt, "lang": lang,
                                                "numeric": b3.score_replies(items, replies),
                                                "prompts_over_context": sum(r["truncated"] for r in rows)})
    import bench_v2_labels
    import bench_v3_labels
    last = out / runs[-1]
    for lang in ("en", "he"):  # the real writers, as rescore.sh calls them
        ft.sheet(lang, {r: out / r / f"v2/freetext-{lang}.replies.jsonl" for r in runs},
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

    def edit_json(self, rel, keys, value):
        path = self.out / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        node = data
        for k in keys[:-1]:
            node = node[k]
        node[keys[-1]] = value(node[keys[-1]]) if callable(value) else value
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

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
            # GPT's inputs on 68cead7: taught.json deleted, a report total changed, reply scores
            # falsified, a placeholder tokenizer report
            (lambda: (self.out / "v8-b/v1/taught.json").unlink(), "taught.json"),
            (lambda: self.edit_json("v8-b/v3/report-en.json", ("numeric", "pairs", "passed"), lambda v: v + 1),
             "re-scoring"),
            (lambda: self.edit_replies("v8-b/v3/numeric-en.replies.jsonl", set_={"passed": True, "reason": "ok"}),
             "frozen scorer"),
            (lambda: (self.out / "v8-b/tokenizer.json").write_text(json.dumps(
                {"tokenizer": "placeholder", "by_language": {}})), "tokenizer.json"),
            # the same, everywhere else a score or a count is saved
            (lambda: self.edit_json("v8-a/v2/report-he.json", ("strict", "eval", "numeric", "passed"), lambda v: v + 1),
             "re-scoring"),
            (lambda: self.edit_json("v8-a/v1/report.json", ("eval", "by_language", "en", "passed"), lambda v: v + 1),
             "re-scoring"),
            (lambda: self.edit_json("v8-a/v1.json", ("seen", "passed"), lambda v: v + 1), "v1.json"),
            (lambda: self.edit_json("v8-a/v1/report.json", ("taught",), "2/2 (taught word for word, not held out)"),
             "taught"),
            (lambda: self.edit_json("v7-c-sft/v1/report.json", ("prompts_over_context", "he"), 0), "re-scoring"),
            (lambda: self.edit_json("v7-c-sft/v1/taught.json", (1, "passed"), True), "taught.json"),
            (lambda: self.edit_replies("v7-c-sft/v1/replies.jsonl", set_={"reason": "made up"}), "frozen scorer"),
            (lambda: self.edit_replies("v8-a/v2/strict-he.replies.jsonl", set_={"category": "right"}), "frozen scorer"),
            (lambda: self.edit_replies("v8-b/v2/freetext-he.replies.jsonl", set_={"flags": ["made up"]}), "flags"),
            (lambda: self.edit_json("v8-b/v2/report-en.json", ("freetext", "replies"), 0), "freetext"),
            (lambda: self.edit_json("v8-b/v2/report-en.json", ("strict_prompts_over_context",), 0), "truncated"),
            (lambda: self.edit_replies("v8-b/v3/numeric-he.replies.jsonl", set_={"truncated": True}), "truncated"),
            (lambda: self.edit_json("v8-b/tokenizer.json", ("by_language", "he", "mean_prompt_tokens"), 1.0),
             "tokenizer.json"),
            (lambda: self.edit_json("v8-b/tokenizer.json", ("vocab_size",), 32000), "tokenizer.json"),
            # GPT's input on f5da2b1: another tokenizer's path
            (lambda: self.edit_json("v8-b/tokenizer.json", ("tokenizer",), "/tmp/fake/tokenizer.model"),
             "files.sha256"),
            (lambda: self.edit_json("v8-b/tokenizer.json", ("by_language", "en", "unknown_share"), "none"),
             "tokenizer.json"),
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


try:
    import sentencepiece as spm
except ImportError:
    spm = None


@unittest.skipUnless(spm, "sentencepiece not installed")
class TokenCountTests(unittest.TestCase):
    """With --checkpoints the token counts and the tokenizer report are recomputed with the
    run's own tokenizer, so they cannot be made up consistently."""
    RUN = ("v8-b",)

    @classmethod
    def setUpClass(cls):
        import business_tasks as bt
        import tokenizer_report
        cls.tmp = Path(tempfile.mkdtemp())
        text = cls.tmp / "text.txt"
        text.write_text("\n".join(x["q"] + " " + x["answer"] for x in bt.generate("train", 400, 1)), encoding="utf-8")
        cls.model = tokenizer_report.train_proxy([text], cls.tmp / "proxy", vocab_size=400)
        cls.sp = spm.SentencePieceProcessor(model_file=str(cls.model))
        cls.tk = rc._sha256(cls.model)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def setUp(self):
        self.out, self.ck = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        build(self.out, runs=self.RUN, sp=self.sp, tk=self.tk)
        (self.ck / "v8-b").mkdir()
        shutil.copy(self.model, self.ck / "v8-b" / "tokenizer.model")

    def tearDown(self):
        shutil.rmtree(self.out)
        shutil.rmtree(self.ck)

    def check(self):
        return rc.check(self.out, runs=self.RUN, parameters=0, checkpoints=self.ck)

    def edit(self, rel, fn):
        path = self.out / rel
        if rel.endswith(".jsonl"):
            rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()]
            for r in rows:
                fn(r)
            path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        else:
            data = json.loads(path.read_text(encoding="utf-8"))
            fn(data)
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def test_a_real_run_passes(self):
        self.assertEqual(self.check(), [])

    def test_made_up_token_counts_that_agree_with_each_other(self):
        # GPT's input: every v1 prompt 0 tokens, and every count built on them changed to match
        self.edit("v8-b/v1/replies.jsonl", lambda r: r.update(prompt_tokens=0, truncated=False))
        for rel in ("v8-b/v1/report.json", "v8-b/v1.json"):
            self.edit(rel, lambda d: d.update(prompts_over_context={"en": 0, "he": 0}))
        for lang in ("en", "he"):
            self.edit("v8-b/tokenizer.json", lambda d: d["by_language"][lang].update(
                mean_prompt_tokens=0.0, max_prompt_tokens=0, tokens_per_character=0.0, prompts_over_context=0))
        self.assertEqual(rc.check(self.out, runs=self.RUN, parameters=0), [])  # consistent without the tokenizer
        problems = self.check()
        self.assertTrue(any("v1/replies.jsonl" in p and "prompt_tokens" in p for p in problems), problems)
        self.assertTrue(any("tokenizer.json" in p and "mean_prompt_tokens" in p for p in problems), problems)

    def test_the_reference_answer_counts_are_recomputed(self):
        # GPT's input: the two counts that were only range-checked
        self.edit("v8-b/tokenizer.json", lambda d: d["by_language"]["en"].update(
            reference_answers_over_reply_budget=d["by_language"]["en"]["reference_answers_over_reply_budget"] + 1,
            prompt_plus_reference_over_context=d["by_language"]["en"]["prompt_plus_reference_over_context"] + 1))
        problems = self.check()
        for key in ("reference_answers_over_reply_budget", "prompt_plus_reference_over_context"):
            self.assertTrue(any(key in p for p in problems), (key, problems))

    def test_v2_and_v3_token_counts_are_recomputed(self):
        self.edit("v8-b/v2/strict-he.replies.jsonl", lambda r: r.update(prompt_tokens=r["prompt_tokens"] + 1))
        self.edit("v8-b/v3/numeric-en.replies.jsonl", lambda r: r.update(prompt_tokens=r["prompt_tokens"] - 1))
        problems = self.check()
        self.assertTrue(any("v2/strict-he" in p and "prompt_tokens" in p for p in problems), problems)
        self.assertTrue(any("v3/numeric-en" in p and "prompt_tokens" in p for p in problems), problems)

    def test_another_tokenizer_file_is_refused(self):
        (self.ck / "v8-b" / "tokenizer.model").write_bytes(b"not the run's tokenizer")
        self.assertTrue(any("hash" in p for p in self.check()))
        (self.ck / "v8-b" / "tokenizer.model").unlink()
        self.assertTrue(any("tokenizer.model" in p and "missing" in p for p in self.check()))

    def test_the_command_line_says_when_token_counts_were_not_checked(self):
        import contextlib
        import io
        import sys
        for extra, words in (([], "token counts not checked"), (["--checkpoints", str(self.ck)], "complete: 1 runs\n")):
            argv, sys.argv = sys.argv, ["rescore_check.py", str(self.out), "--runs", "v8-b", "--params", "0"] + extra
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf), self.assertRaises(SystemExit) as done:
                    rc.main()
            finally:
                sys.argv = argv
            self.assertEqual(done.exception.code, 0)
            self.assertIn(words, buf.getvalue())


if __name__ == "__main__":
    unittest.main()
