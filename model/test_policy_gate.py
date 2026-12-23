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
