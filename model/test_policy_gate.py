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


class approved_toy_run:
    """For the training tests: a lock that approves only the source `test:toy`, and a run file that binds
    the approval, that lock, the corpus and any tokenizer or parent to their hashes, as the owner's would."""

    def __init__(self, tmp, corpus, approval="test only: toy model", tokenizer_from=None, finetune_from=None,
                 statuses=None, run="test"):
        self.tmp, self.corpus, self.approval, self.run = Path(tmp), corpus, approval, run
        self.tokenizer_from, self.finetune_from = tokenizer_from, finetune_from
        self.statuses = statuses or {"test:toy": "approved"}

    def __enter__(self):
        lock = self.tmp / "datasets.lock.json"
        lock.write_text(json.dumps({"datasets": {k: {"status": v} for k, v in self.statuses.items()}}), encoding="utf-8")
        self.lock_patch = patch.object(policy_gate, "LOCK_PATH", lock)
        self.lock_patch.start()
        run = policy_gate.run_file(self.run, self.approval, self.corpus, self.tokenizer_from, self.finetune_from)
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
                                 ("oasst2-v9", {"oasst2-v9": "pending"}),
                                 ("knowledge/library", {})):
            corpus = write_records(self.tmp / f"{source.replace('/', '_')}.jsonl", source=source)
            with self.subTest(source=source), approved_toy_run(self.tmp, corpus, statuses=statuses) as run:
                self.assertIn(source, self.refused(run.approval, corpus))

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

    def test_train_py_checks_the_data_before_reading_it(self):
        tree = ast.parse((HERE / "train.py").read_text(encoding="utf-8"))
        main = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "main")
        gate = _calls(main, "require_approved_data")
        reads = _calls(main, "prepare") + _calls(main, "load")
        self.assertEqual(len(gate), 1)
        self.assertTrue(reads and gate[0].lineno < min(c.lineno for c in reads))

    def test_the_repository_lock_approves_nothing_yet_and_bars_the_quarantined_sources(self):
        lock = json.loads((HERE / "datasets.lock.json").read_text(encoding="utf-8"))["datasets"]
        self.assertFalse([k for k, v in lock.items() if v["status"] == "approved"])
        for source in ("project:handwritten-dialogue", "knowledge/library", "fineweb-edu", "smol-magpie-ultra",
                       "oasst2", "project:business-simulator", "project:verified-arithmetic", "project:tool-calls"):
            self.assertEqual(lock[source]["status"], "barred", source)
        for source in ("oasst2-v9", "abcd-v9", "gutenberg-v9"):
            self.assertEqual(lock[source]["status"], "pending", source)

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
