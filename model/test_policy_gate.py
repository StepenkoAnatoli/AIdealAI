"""POLICY.md stops training until the owner approves a run in writing. Fable's reviews of 05cd184 found the
rule held only by banners: train.py, the launchers, the notebooks and the corpus builder would all train.
Standard library only, so it runs in CI's step without torch."""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import policy_gate
from test_benchmark_fingerprints import BENCH_TEXT, fingerprint_file, under_test_pin

HERE = Path(__file__).resolve().parent
LAUNCHERS = ("modal_v7.py", "modal_v8.py", "modal_v8b.py")


def _calls(node, name):
    return [n for n in ast.walk(node) if isinstance(n, ast.Call)
            and (getattr(n.func, "attr", None) == name or getattr(n.func, "id", None) == name)]


def write_records(path, source="test:toy", n=100,
                  text="Example {i} explains how to count apples and oranges in a basket of fruit."):
    """A structured corpus of n toy records from one source, as the builders write them."""
    path = Path(path)
    path.write_text("".join(json.dumps(dict(id=f"{source}:{i}", source=source, group=f"{source}:{i}",
                                            text=text.format(i=i), repeat=1, source_refs=["test"])) + "\n"
                            for i in range(n)), encoding="utf-8")
    return path


def toy_config(**changes):
    """The training configuration the toy training tests run train.py with (--ctx 8, its defaults otherwise);
    `steps` is the schedule's length: --schedule-steps, or --steps on a fresh run."""
    return policy_gate.training_config(**{**dict(seed=7, sequence_length=8, optimiser="adamw", lr=1.5e-3, batch=16,
                                                  steps=1500, mix=None, patience=10, min_delta=0.0, device="cpu"), **changes})


class approved_toy_run:
    """For the training tests: a lock that approves only the source `test:toy`, and a run file that binds
    the approval, that lock, the corpus and any tokenizer or parent to their hashes, as the owner's would."""

    def __init__(self, tmp, corpus, approval="test only: toy model", tokenizer_from=None, finetune_from=None,
                 statuses=None, run="test", config=None, token_cap=10 ** 9, parent_split=None, arm=None,
                 benchmark_fingerprints=None):
        self.tmp, self.corpus, self.approval, self.run, self.arm = Path(tmp), corpus, approval, run, arm
        self.benchmark_fingerprints = benchmark_fingerprints
        self.tokenizer_from, self.finetune_from, self.parent_split = tokenizer_from, finetune_from, parent_split
        self.statuses = statuses or {"test:toy": "approved"}
        self.config, self.token_cap = toy_config(**(config or {})), token_cap

    def __enter__(self):
        lock = self.tmp / "datasets.lock.json"
        lock.write_text(json.dumps({"datasets": {k: {"status": v} for k, v in self.statuses.items()}}), encoding="utf-8")
        self.lock_patch = patch.object(policy_gate, "LOCK_PATH", lock)
        self.lock_patch.start()
        try:
            return self._made()
        except BaseException:  # a refused run file: undo the patch, which __exit__ would not
            self.lock_patch.stop()
            raise

    def _made(self):
        fingerprints = self.benchmark_fingerprints or fingerprint_file(self.tmp)  # synthetic benchmark text
        plan = policy_gate.run_plan(self.run, self.corpus, self.tokenizer_from, self.finetune_from,
                                    config=self.config, token_cap=self.token_cap, parent_split=self.parent_split,
                                    arm=self.arm, benchmark_fingerprints=fingerprints)
        self.approval = f"{self.approval}, plan_sha256 {policy_gate.plan_sha256(plan)}"  # the owner quotes the plan
        run = policy_gate.run_file(self.run, self.approval, self.corpus, self.tokenizer_from, self.finetune_from,
                                   config=self.config, token_cap=self.token_cap, parent_split=self.parent_split,
                                   arm=self.arm, benchmark_fingerprints=fingerprints)
        self.run_path = self.tmp / "approved-run.json"
        self.run_path.write_text(json.dumps(run), encoding="utf-8")
        self.env = patch.dict(os.environ, {"AIDAL_TRAINING_APPROVED": self.approval,
                                           "AIDAL_APPROVED_RUN": str(self.run_path)})
        self.env.start()
        return self

    def __exit__(self, *exc):
        self.env.stop()
        self.lock_patch.stop()


class GateTests(unittest.TestCase):
    def test_training_needs_a_written_approval(self):
        for env in ({}, {"AIDAL_TRAINING_APPROVED": ""}, {"AIDAL_TRAINING_APPROVED": "   "}):
            with patch.dict(os.environ, env, clear=True), self.assertRaises(SystemExit) as e:
                policy_gate.require_training_approval()
            self.assertIn("POLICY.md", str(e.exception))
        with patch.dict(os.environ, {"AIDAL_TRAINING_APPROVED": "owner, 2027-01-05: v9-T, POLICY.md section 7"}):
            self.assertEqual(policy_gate.require_training_approval(), "owner, 2027-01-05: v9-T, POLICY.md section 7")

    def test_the_remote_job_refuses_without_what_launch_checked(self):
        today = policy_gate.today()
        for dashboard, approval in (("", "ok"), ("2000-01-01", "ok"), (today, ""), (None, None)):
            with patch.dict(os.environ, {}, clear=True), self.assertRaises(SystemExit):
                policy_gate.check_remote(dashboard, approval)
        with patch.dict(os.environ, {}, clear=True):
            policy_gate.check_remote(today, "ok")
            self.assertEqual(os.environ["AIDAL_TRAINING_APPROVED"], "ok")  # train.py in the container reads it

    def test_train_py_checks_first(self):
        tree = ast.parse((HERE / "train.py").read_text(encoding="utf-8"))
        main = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "main")
        first = main.body[0]
        self.assertTrue(_calls(first, "require_training_approval"), "main() must check the approval before anything")

    def test_every_modal_launcher_checks_locally_and_remotely(self):
        for name in LAUNCHERS:
            text = (HERE / name).read_text(encoding="utf-8")
            tree = ast.parse(text)
            # Fable's security review: modal mounts only the entry script, so a module-level import of a sibling
            # file fails in the container; and `modal run` calls the function directly, skipping launch()
            for node in tree.body:
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    names = {a.name for a in node.names} | {getattr(node, "module", None)}
                    self.assertFalse(names & {"modal_guard", "policy_gate"}, f"{name}: top-level import")
            self.assertIn('"model/policy_gate.py"', text, name)
            # Fable's security review of dbc6821 (9): policy_gate imports benchmark_fingerprints, which no
            # launcher mounted, so the remote check would fail on import
            self.assertIn('"model/benchmark_fingerprints.py"', text, name)
            launch = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "launch")
            approve = _calls(launch, "require_training_approval")
            usage = _calls(launch, "check_usage")
            self.assertTrue(approve and usage and approve[0].lineno < usage[0].lineno, name)
            spawn = _calls(launch, "spawn")
            self.assertEqual(len(spawn), 1, name)
            self.assertEqual(len(spawn[0].args) + len(spawn[0].keywords), 2, f"{name}: spawn passes both checks")
            remote = next(f for f in tree.body if isinstance(f, ast.FunctionDef)
                          and any(getattr(getattr(d, "func", None), "attr", None) == "function" for d in f.decorator_list))
            self.assertEqual([a.arg for a in remote.args.args], ["dashboard_checked", "training_approved"], name)
            checks = _calls(remote, "check_remote")
            runs = _calls(remote, "run")
            self.assertTrue(checks and runs and checks[0].lineno < runs[0].lineno, f"{name}: check before the job")

    def test_the_notebooks_and_the_vast_script_refuse_without_approval(self):
        for name in ("Modal.ipynb", "Aidal.ipynb"):
            cells = [c for c in json.loads((HERE / name).read_text(encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
            first = "".join(cells[0]["source"])
            self.assertIn("AIDAL_TRAINING_APPROVED", first, name)
            self.assertIn("raise SystemExit", first, name)
            # the pinned commit is the record of the old run; it must not run without the current guards
            self.assertIn("policy_gate.py", "".join("".join(c["source"]) for c in cells), name)
        self.assertRegex((HERE / "vast_v7.sh").read_text(encoding="utf-8"), r'AIDAL_TRAINING_APPROVED:\?')


class DataGateTests(unittest.TestCase):
    """Fable's review of #29 (M2): once AIDAL_TRAINING_APPROVED was set, build-corpus.cjs wrote the quarantined
    dialogues and v7.py, v8.py and v8b.py trained on data the policy bars, because the gate accepted any
    non-empty text. train.py now trains only on a corpus the owner's run file names, from approved sources."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, self.tmp, True)
        self.corpus = write_records(self.tmp / "corpus.records.jsonl")

    def refused(self, *args, **kwargs):
        kwargs.setdefault("run", "test")
        with self.assertRaises(SystemExit) as e:
            policy_gate.require_approved_data(*args, **kwargs)
        return str(e.exception)

    def test_an_approved_run_passes(self):
        with approved_toy_run(self.tmp, self.corpus) as run:
            got = policy_gate.require_approved_data(run.approval, self.corpus, run="test")
        self.assertEqual(got["corpus_sha256"], policy_gate.sha256_file(self.corpus))

    def test_no_run_file_is_refused(self):
        with approved_toy_run(self.tmp, self.corpus) as run, patch.dict(os.environ, {"AIDAL_APPROVED_RUN": ""}):
            self.assertIn("AIDAL_APPROVED_RUN", self.refused(run.approval, self.corpus))

    def test_an_approval_of_yes_is_not_this_run_s(self):
        with approved_toy_run(self.tmp, self.corpus):
            self.assertIn("approval", self.refused("yes", self.corpus))

    def test_one_changed_byte_in_the_corpus_is_refused(self):
        with approved_toy_run(self.tmp, self.corpus) as run:
            data = self.corpus.read_bytes()
            self.corpus.write_bytes(data.replace(b"Example 7 ", b"Example 8 ", 1))
            self.assertIn("corpus", self.refused(run.approval, self.corpus))

    def test_another_corpus_is_refused(self):
        other = write_records(self.tmp / "other.jsonl", n=99)
        with approved_toy_run(self.tmp, self.corpus) as run:
            self.assertIn("corpus", self.refused(run.approval, other))

    def test_a_changed_lock_is_refused(self):
        with approved_toy_run(self.tmp, self.corpus) as run:
            policy_gate.LOCK_PATH.write_text(json.dumps({"datasets": {"test:toy": {"status": "approved"},
                                                                      "fineweb-edu": {"status": "approved"}}}))
            self.assertIn("datasets.lock.json", self.refused(run.approval, self.corpus))

    def test_unapproved_and_unknown_sources_are_refused(self):
        for source, statuses in (("project:handwritten-dialogue", {"project:handwritten-dialogue": "barred"}),
                                 ("knowledge/library", {})):
            corpus = write_records(self.tmp / f"{source.replace('/', '_')}.jsonl", source=source)
            with self.subTest(source=source), approved_toy_run(self.tmp, corpus, statuses=statuses) as run:
                # a source the lock names is named; an unknown one by its hash (Fable review of dbc6821)
                self.assertIn(source if statuses else "not in datasets.lock.json", self.refused(run.approval, corpus))
        for source in ("oasst2-v9", "gutenberg-v9"):  # a v9 source, pending: refused at run-file, which wants an arm
            corpus = write_records(self.tmp / f"{source}.jsonl", source=source)
            with self.subTest(source=source), self.assertRaises(SystemExit):
                with approved_toy_run(self.tmp, corpus, statuses={source: "pending"}):
                    pass

    def test_another_run_s_name_is_refused(self):
        # GPT's review of 27eb5a4: the run file named its run, but nothing checked it, so an approval for v9-C
        # could start another experiment on the same corpus
        with approved_toy_run(self.tmp, self.corpus) as run:
            self.assertIn("run", self.refused(run.approval, self.corpus, run="v9-T"))
            self.assertIn("run", self.refused(run.approval, self.corpus, run=None))

    def test_the_run_file_hash_is_what_checkpoints_record(self):
        with approved_toy_run(self.tmp, self.corpus) as run:
            got = policy_gate.require_approved_data(run.approval, self.corpus, run="test")
            self.assertEqual(policy_gate.run_sha256(got), policy_gate.sha256_file(run.run_path))

    def test_legacy_text_has_no_provenance(self):
        text = self.tmp / "corpus.txt"
        text.write_text("Example one.\n\nExample two.\n", encoding="utf-8")
        with approved_toy_run(self.tmp, text) as run:
            self.assertIn("JSONL", self.refused(run.approval, text))

    def test_a_parent_split_the_run_does_not_name_is_refused(self):
        # GPT's review of 3cf52de: --parent-split decides which records train and which validate
        split = self.tmp / "parent-split.json"
        split.write_text('{"assignments": []}', encoding="utf-8")
        other = self.tmp / "other-split.json"
        other.write_text('{"assignments": [{"id": "x"}]}', encoding="utf-8")
        with approved_toy_run(self.tmp, self.corpus) as run:  # approved: no parent split
            self.assertIn("parent split", self.refused(run.approval, self.corpus, parent_split=split, run="test"))
        with approved_toy_run(self.tmp, self.corpus, parent_split=split) as run:
            got = policy_gate.require_approved_data(run.approval, self.corpus, run="test", parent_split=split)
            self.assertEqual(got["parent_split_sha256"], policy_gate.sha256_file(split))
            self.assertIn("parent split", self.refused(run.approval, self.corpus, run="test"))
            self.assertIn("parent split", self.refused(run.approval, self.corpus, parent_split=other, run="test"))

    def test_a_tokenizer_or_parent_the_run_does_not_name_is_refused(self):
        tok = self.tmp / "tok"
        tok.mkdir()
        (tok / "tokenizer.model").write_bytes(b"a tokenizer")
        parent = self.tmp / "parent.pt"
        parent.write_bytes(b"a checkpoint")
        with approved_toy_run(self.tmp, self.corpus) as run:  # approved: a new tokenizer, from scratch
            self.assertIn("tokenizer", self.refused(run.approval, self.corpus, tokenizer_from=tok))
            self.assertIn("parent", self.refused(run.approval, self.corpus, finetune_from=parent))
        with approved_toy_run(self.tmp, self.corpus, tokenizer_from=tok, finetune_from=parent) as run:
            policy_gate.require_approved_data(run.approval, self.corpus, tokenizer_from=tok, finetune_from=parent, run="test")
            self.assertIn("tokenizer", self.refused(run.approval, self.corpus, finetune_from=parent))
            (tok / "tokenizer.model").write_bytes(b"another tokenizer")
            self.assertIn("tokenizer", self.refused(run.approval, self.corpus, tokenizer_from=tok,
                                                    finetune_from=parent))

    def test_a_run_file_without_a_training_config_or_token_cap_is_refused(self):
        # the v9-C decision on the gate (24 December 2026): a run file binds the training configuration and a
        # token cap too; one made before that binds neither, so it is refused, not read as "any"
        for key in ("training_config", "training_config_sha256", "token_cap", "parent_split_sha256"):
            with self.subTest(key=key), approved_toy_run(self.tmp, self.corpus) as run:
                data = json.loads(run.run_path.read_text(encoding="utf-8"))
                del data[key]
                run.run_path.write_text(json.dumps(data), encoding="utf-8")
                self.assertIn(key, self.refused(run.approval, self.corpus))

    def test_train_py_checks_the_data_before_reading_it(self):
        tree = ast.parse((HERE / "train.py").read_text(encoding="utf-8"))
        main = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "main")
        gate = _calls(main, "require_approved_data")
        reads = _calls(main, "prepare") + _calls(main, "load")
        self.assertEqual(len(gate), 1)
        self.assertTrue(reads and gate[0].lineno < min(c.lineno for c in reads))

    def test_the_repository_lock_approves_only_the_v9_c_decisions_and_bars_the_quarantined_sources(self):
        # the owner's v9-C decisions (24 December 2026): Gutenberg and Taskmaster-1 approved; ABCD and both
        # MultiWOZ versions pending; OASST2 approved only once its privacy review passed
        lock = json.loads((HERE / "datasets.lock.json").read_text(encoding="utf-8"))["datasets"]
        approved = {k for k, v in lock.items() if v["status"] == "approved"}
        self.assertLessEqual({"gutenberg-v9", "taskmaster1-v9"}, approved)
        self.assertLessEqual(approved, {"gutenberg-v9", "taskmaster1-v9", "oasst2-v9"})
        for source in approved:
            self.assertTrue(lock[source]["files"], f"{source}: approved without pinned files")
            self.assertIn("2026-12-24", lock[source]["why"], source)
        for source in ("project:handwritten-dialogue", "knowledge/library", "fineweb-edu", "smol-magpie-ultra",
                       "oasst2", "project:business-simulator", "project:verified-arithmetic", "project:tool-calls"):
            self.assertEqual(lock[source]["status"], "barred", source)
        for source in ("abcd-v9", "multiwoz22-v9", "multiwoz21-v9"):
            self.assertEqual(lock[source]["status"], "pending", source)
        # the privacy review (24 December 2026) found an online username the filter does not catch, so OASST2
        # stays pending, and says why
        self.assertEqual(lock["oasst2-v9"]["status"], "pending")
        self.assertIn("v9-english/oasst2-privacy-review.md", lock["oasst2-v9"]["why"])
        self.assertTrue((HERE / "v9-english/oasst2-privacy-review.md").exists())

    def test_multiwoz_2_1_is_a_pending_entry_only_and_never_approved_beside_2_2(self):
        lock = json.loads((HERE / "datasets.lock.json").read_text(encoding="utf-8"))["datasets"]
        m = lock["multiwoz21-v9"]
        self.assertIn("10.17863/CAM.41572", m["upstream"])
        self.assertIn("Apollo", m["upstream"])
        self.assertEqual(m["licence"].split(" (")[0], "CC BY 4.0")
        self.assertFalse(m.get("files"))
        self.assertFalse(m.get("revision"))
        self.assertIn("overlap", m["why"])
        self.assertIn("multiwoz22-v9", m["why"])
        both = {lock["multiwoz21-v9"]["status"], lock["multiwoz22-v9"]["status"]}
        self.assertNotEqual(both, {"approved"}, "MultiWOZ 2.1 and 2.2 share dialogues: check their overlap first")
        import build_v9_english
        self.assertNotIn("multiwoz21-v9", build_v9_english.SOURCES)  # no parser yet

    def test_the_old_launchers_refuse_to_train(self):
        import importlib
        for name in ("v7.py", "v8.py", "v8b.py", *LAUNCHERS):
            tree = ast.parse((HERE / name).read_text(encoding="utf-8"))
            entry = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in ("run", "launch")]
            main = [n for n in tree.body if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test)]
            first = next(n for n in (entry or main)[0].body if not isinstance(n, (ast.Import, ast.ImportFrom)))
            self.assertTrue(_calls(first, "refuse_historical"), f"{name}: refuse first")
        with self.assertRaises(SystemExit) as e:
            policy_gate.refuse_historical("v7.py")
        self.assertIn("datasets.lock.json", str(e.exception))

    def test_the_notebooks_need_a_pin_with_the_data_gate(self):
        # GPT's review of 27eb5a4: a mention of the file name (it is also in the error message) is not a guard;
        # the guard is the loop that stops when the pinned commit lacks a file
        for name in ("Modal.ipynb", "Aidal.ipynb"):
            cells = [c for c in json.loads((HERE / name).read_text(encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
            code = "".join(cells[0]["source"])
            loop = re.search(r"for guard in \(([^)]*)\):\n\s+if not \(repo / guard\)\.exists\(\):[^\n]*\n\s+raise SystemExit", code)
            self.assertTrue(loop, name)
            guarded = set(re.findall(r"'([^']+)'", loop.group(1)))
            self.assertLessEqual({"model/policy_gate.py", "model/datasets.lock.json"}, guarded, name)
            # the loop is in the first code cell, so it runs before the cells that install, launch or train


class TrainingConfigTests(unittest.TestCase):
    """The v9-C decision on the gate (24 December 2026): the run file also binds a hash of the training
    configuration (seed, sequence length, optimiser, LR, batch, steps, mix) and a token cap train.py enforces."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, self.tmp, True)
        self.corpus = write_records(self.tmp / "corpus.records.jsonl")

    def approved(self, **kw):
        with approved_toy_run(self.tmp, self.corpus, **kw) as run:
            return policy_gate.require_approved_data(run.approval, self.corpus, run="test")

    def refused(self, approval):
        with self.assertRaises(SystemExit) as e:
            policy_gate.require_approved_data(approval, self.corpus, run="test")
        return str(e.exception)

    def test_an_edited_token_cap_is_refused_whatever_else_is_edited_with_it(self):
        # GPT's review of 631436b and break-test F10 of d7ba0a9: a cap raised in the run file passed. Every field
        # of the run file is under plan_sha256, and the owner's approval quotes that hash.
        with approved_toy_run(self.tmp, self.corpus, token_cap=20480000) as run:
            original = json.loads(run.run_path.read_text(encoding="utf-8"))
            data = {**original, "token_cap": 2048000000}
            run.run_path.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("plan_sha256", self.refused(run.approval))  # the cap alone
            data["plan_sha256"] = policy_gate.plan_sha256(data)
            run.run_path.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("approval", self.refused(run.approval))  # with a new plan hash: the approval quotes the old one
            data["approval"] = run.approval.replace(original["plan_sha256"], data["plan_sha256"])
            run.run_path.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("approval", self.refused(run.approval))  # the run file's approval is not the owner's text
            run.run_path.write_text(json.dumps(original), encoding="utf-8")
            policy_gate.require_approved_data(run.approval, self.corpus, run="test")  # the control: unedited, it passes

    def test_every_field_of_the_run_file_is_under_the_plan_hash(self):
        with approved_toy_run(self.tmp, self.corpus) as run:
            original = json.loads(run.run_path.read_text(encoding="utf-8"))
            for key in sorted(set(original) - {"approval", "plan_sha256"}):
                with self.subTest(key=key):
                    changed = dict(original)
                    changed[key] = "edited"
                    self.assertNotEqual(policy_gate.plan_sha256(changed), original["plan_sha256"])
            self.assertEqual(policy_gate.plan_sha256(original), original["plan_sha256"])
            self.assertEqual(policy_gate.plan_sha256({**original, "approval": "other"}), original["plan_sha256"])

    def test_no_run_file_without_an_approval_that_quotes_its_plan(self):
        fp = fingerprint_file(self.tmp)
        plan = policy_gate.run_plan("test", self.corpus, config=toy_config(), token_cap=1000, benchmark_fingerprints=fp)
        with self.assertRaises(SystemExit) as e:
            policy_gate.run_file("test", "owner, 2027-01-05: approve run test", self.corpus, config=toy_config(),
                                 token_cap=1000, benchmark_fingerprints=fp)
        self.assertIn(policy_gate.plan_sha256(plan), str(e.exception))
        with self.assertRaises(SystemExit):  # the plan of another cap
            policy_gate.run_file("test", f"owner: plan_sha256 {policy_gate.plan_sha256(plan)}", self.corpus,
                                 config=toy_config(), token_cap=1001, benchmark_fingerprints=fp)
        run = policy_gate.run_file("test", f"owner: plan_sha256 {policy_gate.plan_sha256(plan)}", self.corpus,
                                   config=toy_config(), token_cap=1000, benchmark_fingerprints=fp)
        self.assertEqual(run["plan_sha256"], policy_gate.plan_sha256(plan))

    def test_a_mix_that_is_not_books_slash_dialogue_or_an_infinite_number_is_refused(self):
        # Fable's correctness review of 1678f36 (6): mix="banana", lr=inf and min_delta=nan were accepted
        for bad in (dict(mix="banana"), dict(mix="80/30"), dict(mix="80-20"), dict(lr=float("inf")),
                    dict(lr=float("nan")), dict(min_delta=float("nan")), dict(min_delta=float("inf"))):
            with self.subTest(bad=bad), self.assertRaises(SystemExit):
                toy_config(**bad)
        for good in (dict(mix="80/20"), dict(mix="60/40"), dict(mix="100/0"), dict(mix=None)):
            toy_config(**good)

    def test_the_config_has_exactly_the_decided_fields_and_a_stable_hash(self):
        c = toy_config()
        self.assertEqual(set(c), {"seed", "sequence_length", "optimiser", "lr", "batch", "steps", "mix", "patience",
                                  "min_delta", "device"})  # early stopping (a2419a6) and device (3cf52de): GPT's reviews
        self.assertEqual(policy_gate.config_sha256(c), policy_gate.config_sha256(dict(reversed(list(c.items())))))
        self.assertEqual(len(policy_gate.config_sha256(c)), 64)
        self.assertNotEqual(policy_gate.config_sha256(c), policy_gate.config_sha256(toy_config(seed=42)))

    def test_a_malformed_config_is_refused(self):
        for bad in (dict(seed="7"), dict(sequence_length=0), dict(optimiser="sgd"), dict(lr=0), dict(lr="0.1"),
                    dict(batch=-1), dict(steps=0), dict(mix=80), dict(seed=True), dict(steps=1.5),
                    dict(patience=-1), dict(patience=1.5), dict(patience=True), dict(min_delta=-0.1),
                    dict(min_delta=0), dict(min_delta="0.1"), dict(device="tpu"), dict(device=None)):
            with self.subTest(**bad), self.assertRaises(SystemExit):
                toy_config(**bad)
        with self.assertRaises(TypeError):
            policy_gate.training_config(seed=1)  # every field is required

    def test_the_run_file_records_the_config_its_hash_and_the_cap(self):
        run = self.approved(config=dict(seed=42, mix="80/20"), token_cap=5000)
        self.assertEqual(run["training_config"], toy_config(seed=42, mix="80/20"))
        self.assertEqual(run["training_config_sha256"], policy_gate.config_sha256(run["training_config"]))
        self.assertEqual(run["token_cap"], 5000)

    def test_the_same_config_under_the_cap_passes(self):
        run = self.approved(token_cap=16 * 8 * 10)
        policy_gate.require_approved_config(run, toy_config(), tokens=16 * 8 * 10)

    def test_any_other_config_value_is_refused_and_named(self):
        run = self.approved()
        for field, value in (("seed", 42), ("sequence_length", 256), ("optimiser", "muon+adamw"), ("lr", 3e-4),
                             ("batch", 32), ("steps", 1501), ("mix", "80/20"), ("patience", 3),
                             ("min_delta", 0.01), ("device", "cuda")):
            with self.subTest(field=field), self.assertRaises(SystemExit) as e:
                policy_gate.require_approved_config(run, toy_config(**{field: value}), tokens=1)
            self.assertIn(field, str(e.exception))

    def test_more_tokens_than_the_cap_are_refused(self):
        run = self.approved(token_cap=1000)
        with self.assertRaises(SystemExit) as e:
            policy_gate.require_approved_config(run, toy_config(), tokens=1001)
        self.assertIn("token cap", str(e.exception))

    def test_a_config_edited_in_the_run_file_without_its_hash_is_refused(self):
        with approved_toy_run(self.tmp, self.corpus) as run:
            data = json.loads(run.run_path.read_text(encoding="utf-8"))
            data["training_config"]["lr"] = 3e-4  # the readable copy no longer matches the hash
            run.run_path.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("plan_sha256", self.refused(run.approval))
        got = self.approved()
        got["training_config"]["lr"] = 3e-4  # require_approved_config checks the copy against its hash too
        with self.assertRaises(SystemExit) as e:
            policy_gate.require_approved_config(got, toy_config(lr=3e-4), tokens=1)
        self.assertIn("hash", str(e.exception))
        for cap in (0, -1, "1000", True, None):
            with self.subTest(cap=cap), self.assertRaises(SystemExit):
                policy_gate.require_approved_config({**got, "token_cap": cap}, toy_config(), tokens=1)

    def test_a_config_whose_hash_differs_is_refused_even_when_its_values_compare_equal(self):
        # break-test of 5198113: lr 1 against 1.0, or a seed of True against 1, compare equal but hash apart
        for edit, config in ((dict(lr=1), toy_config(lr=1.0)), (dict(seed=True), toy_config(seed=1))):
            with self.subTest(edit=edit):
                got = self.approved()
                got["training_config"].update(edit)
                got["training_config_sha256"] = policy_gate.config_sha256(got["training_config"])
                with self.assertRaises(SystemExit) as e:
                    policy_gate.require_approved_config(got, config, tokens=1)
                self.assertIn("training_config_sha256", str(e.exception))

    def test_the_run_file_command_needs_every_config_field_and_the_cap(self):
        args = ["--run", "v9-C-80-20-s42", "--corpus", str(self.corpus), "--seed", "42", "--ctx", "256",
                "--optimiser", "adamw", "--lr", "0.0015", "--batch", "16", "--steps", "5000", "--mix", "80/20",
                "--patience", "10", "--min-delta", "0.0", "--device", "cuda", "--token-cap", "20480000",
                "--benchmark-fingerprints", str(fingerprint_file(self.tmp))]
        out = subprocess.run([*under_test_pin(HERE / "policy_gate.py"), "run-file", *args], capture_output=True,
                             text=True, env={**os.environ, "AIDAL_TRAINING_APPROVED": "test only"})
        self.assertNotEqual(out.returncode, 0)
        plan = re.search(r"plan_sha256 ([0-9a-f]{64})", out.stderr)
        self.assertTrue(plan, out.stderr)
        approval = f"test only, plan_sha256 {plan[1]}"
        out = subprocess.run([*under_test_pin(HERE / "policy_gate.py"), "run-file", *args], capture_output=True,
                             text=True, env={**os.environ, "AIDAL_TRAINING_APPROVED": approval})
        self.assertEqual(out.returncode, 0, out.stderr)
        run = json.loads(out.stdout)
        self.assertEqual(run["training_config"], policy_gate.training_config(
            seed=42, sequence_length=256, optimiser="adamw", lr=0.0015, batch=16, steps=5000, mix="80/20",
            patience=10, min_delta=0.0, device="cuda"))
        self.assertIsNone(run["parent_split_sha256"])
        self.assertEqual(run["token_cap"], 20480000)
        self.assertEqual(run["benchmark_fingerprints"]["matches"], 0)
        for i in range(4, len(args), 2):  # leave out one option at a time
            short = args[:i] + args[i + 2:]
            with self.subTest(missing=args[i]):
                out = subprocess.run([*under_test_pin(HERE / "policy_gate.py"), "run-file", *short],
                                     capture_output=True, text=True,
                                     env={**os.environ, "AIDAL_TRAINING_APPROVED": "test only"})
                self.assertNotEqual(out.returncode, 0)

    def test_train_py_checks_the_config_and_cap_before_its_first_step(self):
        tree = ast.parse((HERE / "train.py").read_text(encoding="utf-8"))
        main = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "main")
        checks = _calls(main, "require_approved_config")
        self.assertEqual(len(checks), 1)
        loop = next(n for n in ast.walk(main) if isinstance(n, ast.For) and "range" in ast.unparse(n.iter)
                    and "start_step" in ast.unparse(n.iter))
        horizon = [n.lineno for n in ast.walk(main) if isinstance(n, ast.Assign)
                   and any(getattr(t, "id", None) == "horizon" for t in n.targets)]
        self.assertTrue(max(horizon) < checks[0].lineno < loop.lineno)
        text = ast.unparse(checks[0])
        for name in ("seed", "ctx", "args.lr", "batch", "horizon", "args.mix", "args.muon", "start_step", "args.steps",
                     "args.patience", "args.min_delta", "device"):
            self.assertIn(name, text)


class BenchmarkFingerprintGateTests(unittest.TestCase):
    """No run file for a corpus holding Aidal-Benchmark text (benchmark_fingerprints.py; the owner's request of
    24 December 2026), and train.py refuses a run file that does not record the check for its corpus."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, self.tmp, True)
        self.fp = fingerprint_file(self.tmp)

    def run_file(self, corpus):
        plan = policy_gate.run_plan("test", corpus, config=toy_config(), token_cap=10 ** 9, benchmark_fingerprints=self.fp)
        return policy_gate.run_file("test", f"test only, plan_sha256 {policy_gate.plan_sha256(plan)}", corpus,
                                    config=toy_config(), token_cap=10 ** 9, benchmark_fingerprints=self.fp)

    def test_a_corpus_holding_benchmark_text_gets_no_run_file(self):
        corpus = write_records(self.tmp / "corpus.records.jsonl", n=3)
        lines = corpus.read_text(encoding="utf-8").splitlines()
        r = json.loads(lines[1])
        r["text"] += " Then: " + BENCH_TEXT.upper()
        lines[1] = json.dumps(r)
        corpus.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with self.assertRaises(SystemExit) as e:
            self.run_file(corpus)
        self.assertIn("line 2", str(e.exception))
        self.assertNotIn(BENCH_TEXT.casefold(), str(e.exception).casefold())

    def test_the_run_file_records_the_check_for_its_corpus(self):
        corpus = write_records(self.tmp / "corpus.records.jsonl")
        run = self.run_file(corpus)
        got = run["benchmark_fingerprints"]
        self.assertEqual(got["matches"], 0)
        self.assertEqual(got["corpus_sha256"], run["corpus_sha256"])
        self.assertEqual(got["file_sha256"], policy_gate.sha256_file(self.fp))
        self.assertEqual((got["records"], got["format"]), (100, "aidal-benchmark-fingerprints/1"))
        self.assertGreater(got["runs"], 0)

    def test_training_stops_if_the_export_s_pin_is_no_longer_approved(self):
        # GPT's review of 7c8041e: the pin approves an export; one the owner revokes after the run file was made
        # must stop the training too
        import benchmark_fingerprints as bf
        from test_benchmark_fingerprints import pin
        corpus = write_records(self.tmp / "corpus.records.jsonl")
        with approved_toy_run(self.tmp, corpus, benchmark_fingerprints=self.fp) as run:
            policy_gate.require_approved_data(run.approval, corpus, run="test")
            pin(self.fp, "revoked")
            with self.assertRaises(SystemExit) as e:
                policy_gate.require_approved_data(run.approval, corpus, run="test")
            self.assertIn(bf.PIN_PATH.name, str(e.exception))

    def test_training_stops_if_the_approved_pin_no_longer_describes_the_export(self):
        # GPT's review of 2fcfc0c (B1): train.py checked the pin's status only, so an entry edited after the run file
        # was made, still approved, passed with another bank, run count, commit, sources or Unicode version
        from test_benchmark_fingerprints import pin
        corpus = write_records(self.tmp / "corpus.records.jsonl")
        data = json.loads(self.fp.read_text(encoding="utf-8"))
        for key, value in (("bank_sha256", "1" * 64), ("runs", len(data["runs"]) + 1), ("benchmark_commit", "f" * 40),
                           ("sources", dict(data["sources"], prompts=7)), ("unicode_version", "0.0.0")):
            pin(self.fp)  # the entry as the owner approved it
            with self.subTest(key), approved_toy_run(self.tmp, corpus, benchmark_fingerprints=self.fp) as run:
                policy_gate.require_approved_data(run.approval, corpus, run="test")
                pin(self.fp, **{key: value})  # still approved, no longer this export
                with self.assertRaises(SystemExit) as e:
                    policy_gate.require_approved_data(run.approval, corpus, run="test")
                self.assertIn(key, str(e.exception))
        pin(self.fp)

    def test_the_command_requires_the_fingerprint_file(self):
        out = subprocess.run([*under_test_pin(HERE / "policy_gate.py"), "run-file", "--help"],
                             capture_output=True, text=True)
        self.assertIn("--benchmark-fingerprints", out.stdout)

    def test_train_py_refuses_a_run_file_without_the_check_or_for_another_corpus(self):
        corpus = write_records(self.tmp / "corpus.records.jsonl")
        for name, change in (("missing", lambda r: r.pop("benchmark_fingerprints")),
                             ("other corpus", lambda r: r["benchmark_fingerprints"].update(corpus_sha256="0" * 64)),
                             ("a match", lambda r: r["benchmark_fingerprints"].update(matches=1)),
                             ("no runs", lambda r: r["benchmark_fingerprints"].update(runs=0)),
                             ("no splits", lambda r: r["benchmark_fingerprints"].pop("splits")),
                             ("not a record", lambda r: r.update(benchmark_fingerprints="checked"))):
            with self.subTest(name), approved_toy_run(self.tmp, corpus) as run:
                data = json.loads(run.run_path.read_text(encoding="utf-8"))
                change(data)
                run.run_path.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaises(SystemExit) as e:
                    policy_gate.require_approved_data(run.approval, corpus, run="test")
                self.assertIn("benchmark", str(e.exception))
        with approved_toy_run(self.tmp, corpus) as run:  # the control: unchanged, it passes
            policy_gate.require_approved_data(run.approval, corpus, run="test")


class ArmBindingTests(unittest.TestCase):
    """GPT's review of 7de46fe (B1, B2): the gate checked a corpus's sources, not that it is the arm the
    experiment drew, so the shared holdout or the unsampled corpus could be approved and trained on, and
    --mix was a label nothing compared with the corpus. A corpus with v9 dialogue must be an arm of the
    committed arms.json, at that arm's mix."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, self.tmp, True)
        dia = "taskmaster1-v9"
        self.files = {"arm-80-20.records.jsonl": write_records(self.tmp / "a8020.jsonl", dia, n=40),
                      "arm-60-40.records.jsonl": write_records(self.tmp / "a6040.jsonl", dia, n=60),
                      "holdout.records.jsonl": write_records(self.tmp / "held.jsonl", dia, n=20, text="Held {i} out.")}
        self.unsampled = write_records(self.tmp / "corpus.jsonl", dia, n=120, text="All {i} of it.")
        arms = self.tmp / "arms.json"
        arms.write_text(json.dumps({"arms": {"80-20": {"mix": {"books": 0.8, "dialogue": 0.2}},
                                             "60-40": {"mix": {"books": 0.6, "dialogue": 0.4}}},
                                    "files": {k: policy_gate.sha256_file(v) for k, v in self.files.items()}}),
                        encoding="utf-8")
        self.arms_patch = patch.object(policy_gate, "ARMS_PATH", arms)
        self.arms_patch.start()
        self.addCleanup(self.arms_patch.stop)
        self.statuses = {dia: "approved"}

    def run_for(self, corpus, arm, mix):
        return approved_toy_run(self.tmp, corpus, statuses=self.statuses, arm=arm, config=dict(mix=mix))

    def test_the_holdout_or_the_unsampled_corpus_gets_no_run_file(self):
        for name, corpus in (("holdout", self.files["holdout.records.jsonl"]), ("unsampled", self.unsampled)):
            for arm in ("80-20", None):
                with self.subTest(name, arm=arm), self.assertRaises(SystemExit) as e:
                    with self.run_for(corpus, arm, "80/20"):
                        pass
                self.assertIn("arm", str(e.exception))

    def test_an_arm_at_another_mix_gets_no_run_file(self):
        with self.assertRaises(SystemExit) as e:
            with self.run_for(self.files["arm-60-40.records.jsonl"], "60-40", "80/20"):
                pass
        self.assertIn("60/40", str(e.exception))
        with self.assertRaises(SystemExit):
            with self.run_for(self.files["arm-60-40.records.jsonl"], "80-20", "80/20"):
                pass

    def test_the_arm_at_its_mix_is_approved_and_train_py_checks_it_again(self):
        corpus = self.files["arm-80-20.records.jsonl"]
        with self.run_for(corpus, "80-20", "80/20") as run:
            got = policy_gate.require_approved_data(run.approval, corpus, run="test")
            self.assertEqual((got["arm"]["name"], got["arm"]["mix"]), ("80-20", "80/20"))
            self.assertEqual(got["arm"]["arms_sha256"], policy_gate.sha256_file(policy_gate.ARMS_PATH))
            policy_gate.ARMS_PATH.write_text(policy_gate.ARMS_PATH.read_text(encoding="utf-8") + " ", encoding="utf-8")
            with self.assertRaises(SystemExit) as e:  # the manifest changed after the owner approved the plan
                policy_gate.require_approved_data(run.approval, corpus, run="test")
            self.assertIn("arms.json", str(e.exception))

    def test_train_py_refuses_a_dialogue_corpus_whose_run_file_names_no_arm(self):
        corpus = self.files["arm-80-20.records.jsonl"]
        with self.run_for(corpus, "80-20", "80/20") as run:
            data = json.loads(run.run_path.read_text(encoding="utf-8"))
            data["arm"] = None
            data["plan_sha256"] = policy_gate.plan_sha256(data)
            approval = f"{run.approval} plan_sha256 {data['plan_sha256']}"
            data["approval"] = approval
            run.run_path.write_text(json.dumps(data), encoding="utf-8")
            with patch.dict(os.environ, {"AIDAL_TRAINING_APPROVED": approval}), self.assertRaises(SystemExit) as e:
                policy_gate.require_approved_data(approval, corpus, run="test")
            self.assertIn("arm", str(e.exception))

    def test_dialogue_labelled_as_books_gets_no_run_file_without_an_arm(self):
        # GPT's review of b11aa03 (B1): the gate took a record's own `source` as its provenance and let the books
        # source train with no arm, so dialogue relabelled gutenberg-v9 (and empty source_refs) was approved
        corpus = self.tmp / "relabelled.jsonl"
        corpus.write_text("".join(json.dumps(dict(id=f"gutenberg:1342:{i}", source="gutenberg-v9", group="gutenberg:1342",
                                                  repeat=1, source_refs=[], text=f"Customer: I need assistance {i}.\n"
                                                  "Agent: Certainly.")) + "\n" for i in range(30)), encoding="utf-8")
        with self.assertRaises(SystemExit) as e:
            with approved_toy_run(self.tmp, corpus, statuses={"gutenberg-v9": "approved"}):
                pass
        self.assertIn("arm", str(e.exception))

    def test_a_books_only_corpus_must_be_an_arm_too(self):
        corpus = write_records(self.tmp / "books.jsonl", "gutenberg-v9", n=30)
        with self.assertRaises(SystemExit) as e:
            with approved_toy_run(self.tmp, corpus, statuses={"gutenberg-v9": "approved"}):
                pass
        self.assertIn("arm", str(e.exception))

    def test_train_py_refuses_a_books_corpus_whose_run_file_names_no_arm(self):
        # a run file made by the gate before b11aa03's review, or by hand: train.py checks the corpus's sources again
        self.statuses = {"taskmaster1-v9": "approved", "gutenberg-v9": "approved"}
        books = write_records(self.tmp / "books.jsonl", "gutenberg-v9", n=30)
        with self.run_for(self.files["arm-80-20.records.jsonl"], "80-20", "80/20") as run:
            data = json.loads(run.run_path.read_text(encoding="utf-8"))
            data.update(arm=None, corpus_sha256=policy_gate.sha256_file(books))
            data["plan_sha256"] = policy_gate.plan_sha256(data)
            approval = data["approval"] = f"{run.approval} plan_sha256 {data['plan_sha256']}"
            run.run_path.write_text(json.dumps(data), encoding="utf-8")
            with patch.dict(os.environ, {"AIDAL_TRAINING_APPROVED": approval}), self.assertRaises(SystemExit) as e:
                policy_gate.require_approved_data(approval, books, run="test")
            self.assertIn("arm", str(e.exception))

    def test_a_corpus_with_no_v9_record_needs_no_arm(self):
        corpus = write_records(self.tmp / "toy.jsonl", n=30)
        with approved_toy_run(self.tmp, corpus) as run:
            self.assertIsNone(policy_gate.require_approved_data(run.approval, corpus, run="test")["arm"])

    def test_every_source_the_lock_approves_needs_an_arm(self):
        # the arm check covers every source ending -v9, so a relabelled record needs an arm whatever approved source
        # it claims; a source approved without that suffix would need its own provenance check first
        import build_v9_english
        lock = json.loads(policy_gate.LOCK_PATH.read_text(encoding="utf-8"))["datasets"]
        approved = [s for s, e in lock.items() if e.get("status") == "approved"]
        self.assertTrue(approved)
        self.assertTrue(all(s.endswith("-v9") for s in approved), approved)
        self.assertTrue(all(s.endswith("-v9") for s in build_v9_english.SOURCES))


class LockReadOnceTests(unittest.TestCase):
    def test_the_lock_is_hashed_and_parsed_from_one_read(self):
        # GPT's review of 7de46fe (S2): a lock swapped between the hash and the parse was the one whose statuses
        # counted, though another was approved
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, tmp, True)
        corpus = write_records(tmp / "corpus.records.jsonl")
        with approved_toy_run(tmp, corpus) as run:
            real = Path.read_text

            def swapped(path, *a, **k):
                if Path(path) == Path(policy_gate.LOCK_PATH):
                    return json.dumps({"datasets": {"test:toy": {"status": "pending"}}})
                return real(path, *a, **k)

            with patch.object(Path, "read_text", swapped):
                policy_gate.require_approved_data(run.approval, corpus, run="test")  # the approved lock's bytes count


class RunFileEncodingTests(unittest.TestCase):
    """Fable's correctness review of 1678f36 (4): `run-file ... > approved-run.json` in Windows PowerShell writes
    a byte-order mark (5.1: UTF-16), and the gate stopped with a traceback."""

    def test_a_run_file_with_a_bom_is_read_and_utf16_stops_with_a_message(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, tmp, True)
        corpus = write_records(tmp / "corpus.records.jsonl")
        with approved_toy_run(tmp, corpus) as run:
            text = run.run_path.read_text(encoding="utf-8")
            run.run_path.write_bytes("\ufeff".encode("utf-8") + text.encode("utf-8"))
            policy_gate.require_approved_data(run.approval, corpus, run="test")  # UTF-8 with a BOM: read
            for data in (text.encode("utf-16"), b"not json"):
                run.run_path.write_bytes(data)
                with self.assertRaises(SystemExit) as e:
                    policy_gate.require_approved_data(run.approval, corpus, run="test")
                self.assertIn("UTF-8 JSON", str(e.exception))

    def test_the_command_can_write_the_run_file_itself(self):
        self.assertIn("--out", subprocess.run([*under_test_pin(HERE / "policy_gate.py"), "run-file", "--help"],
                                              capture_output=True, text=True).stdout)


class CorpusFieldsAreNotEchoedTests(unittest.TestCase):
    """Fable review of dbc6821 (security, 6): a refusal printed a record's source or ID verbatim, and both come
    from the corpus, so they can hold the benchmark's text or personal data."""
    SECRET = "stand in sentence that must never be printed by a refusal"

    def test_an_unknown_source_is_named_by_hash_not_by_its_text(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, tmp, True)
        corpus = write_records(tmp / "corpus.records.jsonl", source=self.SECRET)
        with approved_toy_run(tmp, corpus) as run:
            with self.assertRaises(SystemExit) as e:
                policy_gate.require_approved_data(run.approval, corpus, run="test")
        self.assertNotIn(self.SECRET, str(e.exception))
        self.assertIn("not in datasets.lock.json", str(e.exception))

    def test_a_duplicate_or_bad_record_is_named_by_line_not_by_its_id(self):
        import corpus_split
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, tmp, True)
        row = {"id": self.SECRET, "source": "test:toy", "group": "g", "text": "x"}
        for name, rows in (("duplicate", [row, row]), ("repeat", [{**row, "repeat": 0}]),
                           ("split", [{**row, "split": "val"}]), ("refs", [{**row, "source_refs": [1]}])):
            with self.subTest(name):
                with self.assertRaises(ValueError) as e:
                    corpus_split.validate_records(rows)
                self.assertNotIn(self.SECRET, str(e.exception))
                self.assertIn("record", str(e.exception))


class PlanApprovalDocsTests(unittest.TestCase):
    def test_the_docs_say_the_approval_quotes_the_plan_hash(self):
        for path in (HERE.parent / "POLICY.md", HERE / "README.md", HERE.parent / "HANDOFF.md"):
            with self.subTest(path=path.name):
                self.assertIn("plan_sha256", path.read_text(encoding="utf-8"))
        self.assertIn("plan_sha256", policy_gate.__doc__)


class ModelSizeTests(unittest.TestCase):
    def test_the_docs_say_the_model_size_is_not_bound(self):
        # break test of d7ba0a9 (H10): --dim, --layers and --vocab-size are not in the bound configuration (the
        # v9-C decision lists seed, sequence length, optimiser, LR, batch, steps and mix), but README and the gate
        # said train.py refuses "another" / "any other" configuration
        tree = ast.parse((HERE / "train.py").read_text(encoding="utf-8"))
        main = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "main")
        text = ast.unparse(_calls(main, "require_approved_config")[0])
        for name in ("args.dim", "args.layers", "args.vocab_size"):
            self.assertNotIn(name, text)
        readme = " ".join((HERE / "README.md").read_text(encoding="utf-8").split())
        gate = " ".join((policy_gate.__doc__ or "").split())
        for text in (readme, gate):
            self.assertIn("The model's size (--dim, --layers, --vocab-size) is not bound", text)


class TemplateGateTests(unittest.TestCase):
    def test_model_drafted_templates_are_never_trainable(self):
        # Fable's ML review: the gate refused v2, v3 and v1 eval keys only, so an approved v1 train template,
        # Claude-written like all of them, became trainable; one is the frame v3's profit items reuse
        import template_review as review
        for key in ("v1.profit.train.0.question", "v2.decision.0.q", "v3.quote.base.0"):
            self.assertTrue(review.model_drafted(key), key)
        self.assertTrue(any("POLICY.md" in p for p in review.gate_problems(["v1.profit.train.0.question"])))


class ResumeFlagTests(unittest.TestCase):
    def test_v8_resumes_with_the_parent_and_tokenizer_flags(self):
        # Fable's ML review: v8.py and v8b.py resumed with --resume alone, which train.py refuses
        # ("tokenizer provenance/configuration mismatch"); v7.py keeps both flags, as test_v7 shows works
        for name in ("v8.py", "v8b.py"):
            text = (HERE / name).read_text(encoding="utf-8")
            self.assertNotIn('flags = (["--resume"] if step else', text, name)
            self.assertIn('*(["--resume"] if step else [])', text, name)


class Oasst2FilterTests(unittest.TestCase):
    def test_deleted_and_failed_review_replies_are_dropped(self):
        # Fable's ML and licence reviews: the filter ignored `deleted` and `review_result`
        import gzip
        import importlib.util
        spec = importlib.util.spec_from_file_location("bid", HERE / "build-instruction-data.py")
        bid = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bid)
        q = "How do I keep my bread from going stale so quickly?"
        a = "Keep it in a cloth bag at room temperature, and freeze slices you will not eat within two days."
        rows = [{"message_id": "p", "parent_id": None, "role": "prompter", "lang": "en", "text": q}]
        for i, extra in enumerate(({}, {"deleted": True}, {"review_result": False}, {"review_result": None})):
            rows.append({"message_id": f"a{i}", "parent_id": "p", "role": "assistant", "lang": "en",
                         "rank": 0, "text": a + f" ({i})", **extra})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "oasst2.jsonl.gz"
            with gzip.open(path, "wt", encoding="utf-8") as f:
                f.write("\n".join(json.dumps(r) for r in rows))
            kept = [x for _, x in bid.from_oasst2(path)]
        # not yet reviewed (None) is kept: only a failed review or a deletion is a reason to drop a reply
        self.assertEqual([x[-3:] for x in kept], ["(0)", "(3)"])


if __name__ == "__main__":
    unittest.main()
