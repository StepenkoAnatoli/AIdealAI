"""The spend check every Modal training launcher runs before and after its confirmation prompt.

Fable's engineering review of afcceff: modal_v8.py and modal_v8b.py had their own, weaker check,
which a metered cost of -1 or NaN passed. Standard library only (no modal needed)."""
import ast
import unittest
from pathlib import Path
from types import SimpleNamespace

import modal_guard

HERE = Path(__file__).resolve().parent


class ModalGuardTests(unittest.TestCase):
    def test_only_zero_billed_and_a_sane_metered_cost_pass(self):
        for billed, metered in ((0, 0), (0, 12.5), (0, 22)):
            modal_guard.check_usage(SimpleNamespace(billed_cost=billed, metered_cost=metered))
        for billed, metered in ((0.01, 0), (0, 22.01), (0, -1), (0, float("nan")), (float("nan"), 0)):
            with self.assertRaises(SystemExit, msg=(billed, metered)):
                modal_guard.check_usage(SimpleNamespace(billed_cost=billed, metered_cost=metered))

    def test_every_launcher_checks_before_and_after_the_prompt(self):
        for name in ("modal_v7.py", "modal_v8.py", "modal_v8b.py"):
            tree = ast.parse((HERE / name).read_text(encoding="utf-8"))
            launch = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "launch")
            calls = [n for n in ast.walk(launch) if isinstance(n, ast.Call)]
            checks = [c for c in calls if getattr(c.func, "attr", getattr(c.func, "id", "")) == "check_usage"]
            prompt = next(c for c in calls if getattr(c.func, "id", "") == "input")
            self.assertEqual(len(checks), 2, name)
            self.assertTrue(checks[0].lineno < prompt.lineno < checks[1].lineno, name)
            self.assertIn("modal_guard", (HERE / name).read_text(encoding="utf-8"), name)


if __name__ == "__main__":
    unittest.main()
