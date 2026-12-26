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


def _in_git_checkout():
    import subprocess
    try:
        return subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=Path(__file__).resolve().parent,
                              capture_output=True, text=True).stdout.strip() == "true"
    except OSError:
        return False


# These tests check results against the checkout's commit (commit.txt, the clean-tree check), so they need
# Git. A ZIP download has none: download with `git clone` to run them (Fable's owner review of 05cd184).
needs_git = unittest.skipUnless(_in_git_checkout(), "needs a Git checkout: download with git clone, not as a ZIP")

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
            (tmp / "run" / "v3").mkdir()
            cell = {"passed": 0, "total": 1}
            for lang in ("en", "he"):
                (tmp / "run" / "v2" / f"report-{lang}.json").write_text(json.dumps({"strict": {
                    "eval": {"numeric": cell, "decisions": {"pairs": cell}}, "seen": {"numeric": cell}}}))
                (tmp / "run" / "v3" / f"report-{lang}.json").write_text(json.dumps({"numeric": {
                    "pairs": {"passed": 2, "total": 48}, "items": {"passed": 7, "total": 96}}}))
            for name in ("v2", "v3"):  # the second decoding column, English only
                (tmp / "run" / "p1.0" / name).mkdir(parents=True)
            (tmp / "run" / "p1.0" / "v2" / "report-en.json").write_text(json.dumps({"strict": {
                "eval": {"numeric": cell, "decisions": {"pairs": {"passed": 4, "total": 30}}}}}))
            (tmp / "run" / "p1.0" / "v3" / "report-en.json").write_text(json.dumps({"numeric": {
                "pairs": {"passed": 5, "total": 48}, "items": {"passed": 9, "total": 96}}}))
            out = subprocess.run([sys.executable, "-", str(tmp), "run"], input=code, capture_output=True,
                                 text=True, check=True).stdout
            en = next(line for line in out.splitlines() if line.startswith("run") and " en " in line)
            self.assertIn("2/48", en)
            self.assertIn("3/10", en)
            self.assertIn("9/10", en)
            self.assertNotIn("12/20", en)
            self.assertIn("5/48", en)  # v3 pairs at penalty 1.0, beside the frozen 2/48
            self.assertIn("4/30", en)
            he = next(line for line in out.splitlines() if line.startswith("run") and " he " in line)
            self.assertNotIn("5/48", he)  # Hebrew has no second column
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


# ---------------------------------------------------------------------------
# Second independent review (2026-12-22): one test per confirmed finding.
# ---------------------------------------------------------------------------

def _calc(a, b, op):
    return '{"tool": "calculate", "args": {"a": %s, "b": %s, "op": "%s"}}' % (a, b, op)


def _numeric_items(split=None):
    return [x for lang in tasks.LANGS for x in tasks.load(lang)
            if x["kind"] == "numeric" and split in (None, x["split"])]


class CalculateIsAFinalStepTests(unittest.TestCase):
    """Second review, finding 1: a calculate call passes only as a final step of the task."""

    def test_a_constant_call_passes_no_item(self):
        self.assertEqual([x["id"] for x in _numeric_items() if score(x, _calc(100, 0.18, "*"))[0]], [])

    def test_only_listed_final_steps_pass(self):
        from business_tasks import numbers
        consts = {Decimal(c) for c in ("18", "0.18", "1.18", "100")}
        for x in _numeric_items("eval"):
            listed = {(Decimal(a), Decimal(b), op) for a, b, op in x["calculate"]}
            listed |= {(b, a, op) for a, b, op in listed if op in "+*"}
            pool = set(numbers(x["q"])) | {Decimal(s) for s in x["steps"]} | consts
            for a in pool:
                for b in pool:
                    for op in "+-*/":
                        if score(x, _calc(a, b, op))[0]:
                            self.assertIn((a, b, op), listed, f"{x['id']}: {a} {op} {b}")
            for a, b, op in x["calculate"]:
                self.assertTrue(score(x, _calc(a, b, op))[0], f"{x['id']}: listed {a} {op} {b} fails")

    def test_every_item_lists_its_final_steps(self):
        for x in _numeric_items():
            self.assertTrue(x["calculate"], x["id"])

    def test_the_items_own_tool_needs_exactly_its_own_arguments(self):
        x = next(y for y in _numeric_items("eval") if y["family"] == "inventory")
        a = x["tool"]["args"]
        self.assertFalse(score(x, json.dumps({"tool": "order_needed", "args": dict(a, extra=a["have"])}))[0])

    def test_null_check_has_tool_call_nulls(self):
        import benchmark_v2
        names = set(benchmark_v2.null_replies(tasks.load("en")))
        self.assertTrue({"constant calculate call", "calculate on two numbers from the question"} <= names)

    def test_labelled_set_has_wrong_number_calculate_calls(self):
        import bench_v2_labels as labels
        rows = [r for r in labels.strict_rows() if r["variant"].startswith("calculate")]
        self.assertTrue(any(r["label"] == "incorrect" for r in rows))
        self.assertTrue(any(r["label"] == "correct" for r in rows))


class SheetCellEditTests(unittest.TestCase):
    """Second review, finding 2: editing the text in the sheet must not carry an approval."""

    def test_an_edited_text_cell_is_a_problem(self):
        tmp = Path(tempfile.mkdtemp()) / "sheet.csv"
        try:
            review.export(tmp)
            rows = review.read_sheet(tmp)
            row = next(r for r in rows if r["he"])
            row.update(he=row["he"] + " (תוקן)", status="approved", reviewer="A. Reviewer", date="2026-12-30")
            with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=review.COLUMNS)
                w.writeheader()
                w.writerows(rows)
            self.assertTrue(any(row["key"] in p for p in review.check(tmp)[0]))
            self.assertFalse(review.approved_for_training([row["key"]], tmp))
        finally:
            shutil.rmtree(tmp.parent)


class UnblindMatchesTheKeyTests(unittest.TestCase):
    """Second review, finding 3: grades must reach the checkpoint that wrote the reply."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.runs = {}
        for name in ("a", "b"):
            p = self.tmp / f"{name}.jsonl"
            p.write_text("".join(json.dumps({"id": c["id"], "reply": f"{name} reply {c['id']}", "flags": []}) + "\n"
                                 for c in ft.load("en")), encoding="utf-8")
            self.runs[name] = p

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_a_sheet_never_overwrites_a_key(self):
        ft.sheet("en", self.runs, self.tmp / "g")
        with self.assertRaises(SystemExit):
            ft.sheet("en", self.runs, self.tmp / "g")

    def test_a_sheet_from_another_key_is_refused(self):
        ft.sheet("en", self.runs, self.tmp / "one")
        ft.sheet("en", self.runs, self.tmp / "two")
        shutil.copy(self.tmp / "one" / "key.json", self.tmp / "two" / "key.json")  # the wrong key
        with open(self.tmp / "two" / "sheet.csv", newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            for d in ft.DIMENSIONS:
                r[f"{d}_score"], r[f"{d}_evidence"] = "3", "seen in the reply"
        with open(self.tmp / "two" / "sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        with self.assertRaises(SystemExit):
            ft.unblind(self.tmp / "two", "en")


class GoldsFollowFromThePromptTests(unittest.TestCase):
    """Second review, finding 4: the rule behind every gold is in the prompt."""

    def test_duplicate_questions_state_the_bank_check_rule(self):
        for lang in tasks.LANGS:
            for x in tasks.load(lang):
                if x["family"] == "duplicate_payment":
                    self.assertIn(T.DUPLICATE_POLICY[lang], x["q"], x["id"])

    def test_the_format_says_which_unit_counts_visits_and_repairs(self):
        self.assertRegex(T.NUMERIC_FORMAT["en"], r'"jobs" \([^)]*visits[^)]*repairs')
        self.assertRegex(T.NUMERIC_FORMAT["en"], r'null \(')


def _has_torch():
    import importlib.util
    return importlib.util.find_spec("torch") is not None and importlib.util.find_spec("sentencepiece") is not None


class HumanLabelTests(unittest.TestCase):
    """Fable's review of 03fd2de: a v2 label sheet saved by Excel ("CSV UTF-8" adds a byte-order mark)
    crashed measure --human, and its rates were unweighted for the stratified sample."""

    def test_a_sheet_with_a_byte_order_mark_and_the_stratified_rates(self):
        import bench_v2_labels as L
        import bench_v2_tasks
        items = bench_v2_tasks.load("en")[:2]
        tmp = Path(tempfile.mkdtemp())
        try:
            path = tmp / "label-sample-en.csv"
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["item", "question", "reference", "reply", "label", "labeller", "note"])
                w.writerow([items[0]["id"], items[0]["prompt"], items[0]["reference"], items[0]["references"][0],
                            "incorrect", "Dana", ""])
                w.writerow([items[1]["id"], items[1]["prompt"], items[1]["reference"], "no JSON here",
                            "correct", "Dana", ""])
            import human_labels
            with self.assertRaises(KeyError):  # the frozen reader, kept as it is
                L.human_rows(path, "en")
            rows = human_labels.v2_rows(path, "en")
            self.assertEqual([r["item"] for r in rows], [items[0]["id"], items[1]["id"]])
            out = human_labels.v2(path, "en")["human_real"]
            self.assertEqual(out["of_sampled_passes_wrong"]["count"], "1/1")
            self.assertEqual(out["of_sampled_fails_correct"]["count"], "1/1")
            self.assertIn("stratified", out["note"])
        finally:
            shutil.rmtree(tmp)


class RescoreScriptTests(unittest.TestCase):
    """Second review, findings 5 and 8: downloads and results folders."""

    def run_script(self, modal_body, out):
        tmp = Path(tempfile.mkdtemp())
        (tmp / "bin").mkdir()
        (tmp / "bin" / "modal").write_text("#!/bin/sh\n" + modal_body, encoding="utf-8")
        (tmp / "bin" / "modal").chmod(0o755)
        env = dict(__import__("os").environ, PATH=f"{tmp / 'bin'}:" + __import__("os").environ["PATH"],
                   RUNS="aidal-v8-b:v8-b", CKPT=str(tmp / "ckpt"), OUT=str(out or tmp / "out"),
                   RESCORE_ALLOW_DIRTY="1")  # these tests run in a working tree that may have edits
        r = subprocess.run(["bash", str(HERE / "rescore.sh")], env=env, capture_output=True, text=True, timeout=600)
        return tmp, r

    @unittest.skipUnless(_has_torch(), "rescore.sh stops before downloading without torch")
    @needs_git
    def test_an_interrupted_download_leaves_no_file(self):
        tmp, r = self.run_script('echo called >> "$(dirname "$0")/calls"; printf partial > "$5"; exit 1\n', None)
        try:
            self.assertNotEqual(r.returncode, 0)
            self.assertTrue((tmp / "bin" / "calls").exists(), r.stdout + r.stderr)  # the download was tried
            self.assertFalse((tmp / "ckpt" / "v8-b" / "aidal-best.pt").exists())
        finally:
            shutil.rmtree(tmp)

    @needs_git
    def test_it_runs_from_any_folder_and_checks_library_versions(self):
        # Fable's engineering review of afcceff: rescore.sh changed to the caller's Git root, not its own, and
        # accepted any torch and sentencepiece, though the results are compared on the versions the runs used
        import os
        tmp = Path(tempfile.mkdtemp())
        try:
            fake = tmp / "fake"
            for name, version in (("torch", "2.7.0"), ("sentencepiece", "0.2.1")):
                (fake / name).mkdir(parents=True)
                (fake / name / "__init__.py").write_text(f"__version__ = {version!r}\n")
            env = dict(os.environ, OUT=str(tmp / "out"), RESCORE_ALLOW_DIRTY="1", PYTHONPATH=str(fake))
            r = subprocess.run(["bash", str(HERE / "rescore.sh")], cwd=tmp, env=env, capture_output=True, text=True,
                               timeout=120)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("torch 2.8.0", r.stdout + r.stderr)  # it got past the repository checks to the versions
            self.assertNotIn("not a git repository", (r.stdout + r.stderr).lower())
        finally:
            shutil.rmtree(tmp)

    def test_uncommitted_code_is_refused(self):
        # Fable's review of 5c39a94: results made with an uncommitted edit carry the clean commit's hash
        repo = Path(tempfile.mkdtemp())
        try:
            git = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)
            git("init", "-q")
            (repo / "model").mkdir()
            shutil.copy(HERE / "rescore.sh", repo / "model" / "rescore.sh")
            git("add", "-A")
            git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x")
            (repo / "model" / "bench_v2_generate.py").write_text("# an edit\n")
            env = dict(__import__("os").environ, OUT=str(repo / "out"))
            env.pop("RESCORE_ALLOW_DIRTY", None)
            r = subprocess.run(["bash", "model/rescore.sh"], cwd=repo, env=env, capture_output=True, text=True,
                               timeout=60)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("uncommitted", r.stdout + r.stderr)
            self.assertIn("bench_v2_generate.py", r.stdout + r.stderr)
            self.assertFalse((repo / "out").exists())
        finally:
            shutil.rmtree(repo)

    def test_a_folder_with_grading_keys_is_refused(self):
        out = Path(tempfile.mkdtemp())
        (out / "grading-en").mkdir()
        (out / "grading-en" / "key.json").write_text("{}")
        tmp, r = self.run_script('echo called >> "$(dirname "$0")/calls"; exit 1\n', out)
        try:
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("grading keys", r.stdout + r.stderr)
            self.assertFalse((tmp / "bin" / "calls").exists())
            self.assertEqual(sorted(p.name for p in out.iterdir()), ["grading-en"])
        finally:
            shutil.rmtree(tmp)
            shutil.rmtree(out)

    def test_the_commit_command_keeps_grading_keys_and_free_text_replies_out(self):
        line = next(l for l in (HERE / "RESCORE.md").read_text(encoding="utf-8").splitlines()
                    if l.strip().startswith("git add -f"))
        repo = Path(tempfile.mkdtemp())
        try:
            run = lambda *c: subprocess.run(c, cwd=repo, check=True, capture_output=True, text=True)  # noqa: E731
            run("git", "init", "-q")
            (repo / ".gitignore").write_text("model/build/\n")
            base = repo / "model/build/rescore-YYYYMMDD"
            files = ["commit.txt", "v8-b/v1.json", "v8-b/v2/report-en.json", "v8-b/v2/strict-en.replies.jsonl",
                     "v8-b/v2/freetext-en.replies.jsonl", "grading-en/sheet.csv", "grading-en/key.json"]
            for f in files:
                (base / f).parent.mkdir(parents=True, exist_ok=True)
                (base / f).write_text("x")
            run("bash", "-c", line.strip())
            staged = run("git", "diff", "--cached", "--name-only").stdout.split()
            self.assertIn("model/build/rescore-YYYYMMDD/v8-b/v2/report-en.json", staged)
            self.assertIn("model/build/rescore-YYYYMMDD/grading-en/sheet.csv", staged)
            self.assertFalse([s for s in staged if s.endswith("key.json") or "freetext-" in s], staged)
        finally:
            shutil.rmtree(repo)


class ModelCodeIsHashedTests(unittest.TestCase):
    """Second review, finding 7: the model code a score depends on is recorded."""

    def test_v2_reports_hash_the_model_code(self):
        import benchmark_v2
        self.assertIn("train.py", benchmark_v2.CODE_FILES)

    def test_rescoring_records_the_code_v1_does_not_hash(self):
        self.assertIn("model/train.py", (HERE / "rescore.sh").read_text(encoding="utf-8"))


class DistinctCapacityFactsTests(unittest.TestCase):
    """Second review, finding 8: no two regenerated items share their facts."""

    def test_regenerated_items_have_distinct_facts(self):
        for lang in tasks.LANGS:
            for family in tasks.REGENERATED:
                for split in ("eval", "seen"):
                    args = [json.dumps(x["tool"]["args"], sort_keys=True) for x in tasks.load(lang)
                            if x["family"] == family and x["split"] == split]
                    self.assertEqual(len(args), len(set(args)), (lang, family, split))


# ---------------------------------------------------------------------------
# Third check (2026-12-22), of the second-review fixes.
# ---------------------------------------------------------------------------

class ExportKeepsCorrectionsTests(unittest.TestCase):
    """Third check, finding 1: export must not turn an in-cell edit into an approval."""

    def test_export_after_an_in_cell_edit_keeps_the_edit_and_drops_the_approval(self):
        tmp = Path(tempfile.mkdtemp()) / "sheet.csv"
        try:
            review.export(tmp)
            rows = review.read_sheet(tmp)
            row = next(r for r in rows if r["he"])
            edited = row["he"] + " (תוקן)"
            row.update(he=edited, status="approved", reviewer="A. Reviewer", date="2026-12-30")
            with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=review.COLUMNS)
                w.writeheader()
                w.writerows(rows)
            review.export(tmp)
            after = {r["key"]: r for r in review.read_sheet(tmp)}[row["key"]]
            self.assertNotEqual(after["status"], "approved")
            self.assertEqual(after["corrected_he"], edited)
            self.assertFalse(review.approved_for_training([row["key"]], tmp))
        finally:
            shutil.rmtree(tmp.parent)


class SpreadsheetSavedSheetTests(unittest.TestCase):
    """Third check, finding 2: a sheet saved by a spreadsheet still unblinds."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        p = self.tmp / "a.jsonl"
        p.write_text("".join(json.dumps({"id": c["id"], "reply": f"Total 731.60 ILS\nfor {c['id']}", "flags": []}) + "\n"
                             for c in ft.load("he")), encoding="utf-8")
        ft.sheet("he", {"a": p, "b": p}, self.tmp / "g")
        sheet = self.tmp / "g" / "sheet.csv"
        with open(sheet, newline="", encoding="utf-8-sig") as f:
            self.rows = list(csv.DictReader(f))
        for r in self.rows:
            for d in ft.DIMENSIONS:
                r[f"{d}_score"], r[f"{d}_evidence"] = "3", "seen in the reply"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def save(self, rows):
        with open(self.tmp / "g" / "sheet.csv", "w", newline="", encoding="utf-8-sig") as f:  # BOM, CRLF
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    def test_the_sheet_is_written_with_a_bom_for_hebrew(self):
        self.assertTrue((self.tmp / "g" / "sheet.csv").read_bytes().startswith(b"\xef\xbb\xbf"))

    def test_a_bom_and_crlf_sheet_unblinds(self):
        self.save(self.rows)
        self.assertEqual(set(ft.unblind(self.tmp / "g", "he")), {"a", "b"})

    def test_a_rewritten_reply_cell_is_named_and_can_be_accepted(self):
        self.rows[0]["reply"] = self.rows[0]["reply"].replace("731.60", "731.6")
        self.save(self.rows)
        with self.assertRaises(SystemExit) as e:
            ft.unblind(self.tmp / "g", "he")
        self.assertIn(self.rows[0]["response"], str(e.exception.code))
        self.assertIn("reply text", str(e.exception.code))
        self.assertEqual(set(ft.unblind(self.tmp / "g", "he", allow_reply_changes=True)), {"a", "b"})


class OtherFinalStepsTests(unittest.TestCase):
    """Third check, finding 4: other correct final steps pass too."""

    def first(self, family, split="eval"):
        return next(x for x in tasks.load("en") if x["family"] == family and x["split"] == split)

    def test_other_routes_to_the_answer_pass(self):
        q = self.first("quote")
        parts, labour, subtotal = (Decimal(s) for s in q["steps"][:3])
        self.assertTrue(score(q, _calc(subtotal * 118, 100, "/"))[0])
        self.assertTrue(score(q, _calc(parts * Decimal("1.18"), labour * Decimal("1.18"), "+"))[0])
        v = self.first("vat_inclusive")
        self.assertTrue(score(v, _calc(Decimal(str(v["tool"]["args"]["a"])) * 100, 118, "/"))[0])
        for family in ("capacity", "capacity_break"):
            c = self.first(family)
            a = c["tool"]["args"]
            per = Decimal(str(a["hours_each"])) // Decimal(str(a["job_hours"]))
            used = per * Decimal(str(a["job_hours"]))
            self.assertTrue(score(c, _calc(Decimal(a["workers"]) * used, a["job_hours"], "/"))[0], family)

    def test_a_list_argument_to_calculate_is_a_schema_error(self):
        q = self.first("quote")
        self.assertEqual(score(q, '{"tool": "calculate", "args": {"a": [620], "b": 111.6, "op": "+"}}')[1], "schema")

    def test_the_scorer_itself_refuses_extra_arguments(self):
        x = self.first("inventory")
        a = x["tool"]["args"]
        self.assertEqual(score(x, json.dumps({"tool": "order_needed", "args": dict(a, extra=a["have"])}))[1], "wrong")


class RerunTests(unittest.TestCase):
    """Third check, finding 3: a folder without grading keys can be re-run."""

    def test_the_guard_looks_for_grading_keys(self):
        script = (HERE / "rescore.sh").read_text(encoding="utf-8")
        self.assertIn("grading-*/key.json", script)


class ReportsDoNotUnblindTests(unittest.TestCase):
    """Third check, finding 8: committed reports carry no per-checkpoint free-text flag counts."""

    def test_generate_replies_returns_only_a_count(self):
        import inspect
        src = inspect.getsource(ft.generate_replies)
        self.assertNotIn('counts["flags"]', src)
