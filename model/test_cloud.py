from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, skipUnless
from unittest.mock import patch
from importlib.util import find_spec
import json
import tempfile

from corpus_split import prepare


class CloudTests(TestCase):
    def test_inherit_dialogues(self):
        rows = [dict(id=str(i), group=str(i), text=f"Unique record {i}",
                     source="oasst2" if i < 100 else "fineweb-edu") for i in range(400)]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            data = root / "data.jsonl"
            parent = root / "base/split-manifest.json"

            def write(records):
                data.write_text("".join(json.dumps(r) + "\n" for r in records))

            write(rows)
            _, _, base = prepare(data, root / "base")
            subset = [dict(r, repeat=3) for r in rows[:100]]
            write(subset)
            _, _, child = prepare(data, root / "child", parent)
            expected = {a["id"]: a["split"] for a in base["assignments"] if a["source"] == "oasst2"}
            self.assertEqual({a["id"]: a["split"] for a in child["assignments"]}, expected)
            self.assertEqual(child["parent_validation_sha256"], base["validation_sha256"])
            self.assertEqual(prepare(data, root / "child", parent)[2], child)
            subset[0]["text"] = "changed"
            write(subset)
            with self.assertRaisesRegex(ValueError, "differs"):
                prepare(data, root / "changed", parent)

    @skipUnless(find_spec("modal"), "optional Modal SDK")
    def test_no_remote_launch_without_checks(self):
        # Fable's review of #29 (H1): check_usage moved into modal_guard, so this test failed once modal was
        # installed (RESCORE.md step 4), and its second half stopped at the approval before what it tested
        import os
        import modal_guard
        import modal_v7 as runner
        import policy_gate
        with patch.dict(os.environ, {"AIDAL_MODAL_DASHBOARD_CHECKED": policy_gate.today()}):
            for billed, used in [(1, 1), (0, 23), (0, -1)]:
                with self.assertRaises(SystemExit):
                    modal_guard.check_usage(SimpleNamespace(billed_cost=billed, metered_cost=used))
            modal_guard.check_usage(SimpleNamespace(billed_cost=0, metered_cost=1))
        # with every check that used to stop it passed, the v7 launcher still refuses: its data is barred
        env = {"AIDAL_TRAINING_APPROVED": "owner: test", "AIDAL_MODAL_DASHBOARD_CHECKED": policy_gate.today()}
        with patch.dict(os.environ, env), patch.object(runner.modal.Workspace, "from_context") as ctx, \
                patch("builtins.input", return_value="FREE"), patch.object(runner.app, "run") as run:
            ctx.return_value.billing.summary.return_value = SimpleNamespace(billed_cost=0, metered_cost=1)
            with self.assertRaises(SystemExit) as e:
                runner.launch()
            self.assertIn("no longer trains", str(e.exception))
            run.assert_not_called()
            ctx.assert_not_called()

class LauncherFilesTests(TestCase):
    def test_a_launcher_that_ships_train_py_ships_the_data_notice_it_reads(self):
        # train.py reads model/DATA_NOTICE.md to put the data credits in every checkpoint (GPT's review of 783475b)
        import ast
        for name in ("modal_v7.py", "modal_v8.py", "modal_v8b.py"):
            with self.subTest(launcher=name):
                tree = ast.parse((Path(__file__).parent / name).read_text(encoding="utf-8"))
                files = next(ast.literal_eval(n.value) for n in tree.body
                             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "FILES")
                self.assertIn("model/train.py", files)
                self.assertIn("model/DATA_NOTICE.md", files)

