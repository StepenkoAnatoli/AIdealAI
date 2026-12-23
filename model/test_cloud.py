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
        import modal_v7 as runner
        for billed, used in [(1, 1), (0, 23), (0, -1)]:
            with self.assertRaises(SystemExit):
                runner.check_usage(SimpleNamespace(billed_cost=billed, metered_cost=used))
        with patch.object(runner.modal.Workspace, "from_context") as ctx, \
                patch("builtins.input", return_value="no"), patch.object(runner.app, "run") as run:
            ctx.return_value.billing.summary.return_value = SimpleNamespace(billed_cost=0, metered_cost=1)
            with self.assertRaises(SystemExit):
                runner.launch()
            run.assert_not_called()
