"""The spend check every Modal training launcher runs before and after its confirmation prompt.

Fable's engineering review of afcceff: modal_v8.py and modal_v8b.py had their own, weaker check,
which a metered cost of -1 or NaN passed. Standard library only (no modal needed)."""
import ast
import os
from decimal import Decimal
import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace

import modal_guard

HERE = Path(__file__).resolve().parent


TODAY = "2026-12-23"
CHECKED = {"AIDAL_MODAL_DASHBOARD_CHECKED": TODAY}


class ModalGuardTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, CHECKED)
        self.env.start()
        self.day = patch.object(modal_guard, "_today", return_value=TODAY)
        self.day.start()

    def tearDown(self):
        self.env.stop()
        self.day.stop()

    def test_it_fails_closed_until_the_dashboard_check_is_recorded_for_today(self):
        # GPT's review of 31921d5: zero billed so far does not show the spend limit or the grant, which
        # the SDK cannot read; so the guard refuses unless the owner records today's dashboard check
        usage = SimpleNamespace(billed_cost=0, metered_cost=0)
        for value in (None, "", "yes", "2026-12-22", "2026-12-24"):
            env = {k: v for k, v in os.environ.items() if k != "AIDAL_MODAL_DASHBOARD_CHECKED"}
            if value is not None:
                env["AIDAL_MODAL_DASHBOARD_CHECKED"] = value
            with patch.dict(os.environ, env, clear=True), self.assertRaises(SystemExit, msg=value) as e:
                modal_guard.check_usage(usage)
            self.assertIn("spend limit", str(e.exception))
        modal_guard.check_usage(usage)

    def test_only_zero_billed_and_a_sane_metered_cost_pass(self):
        # modal 1.7.1's WorkspaceBillingSummary holds Decimal costs (modal/types.py); the guard refused them all
        for billed, metered in ((0, 0), (0, 12.5), (0, 22), (Decimal(0), Decimal("12.5")), (Decimal("0.00"), Decimal(22))):
            modal_guard.check_usage(SimpleNamespace(billed_cost=billed, metered_cost=metered))
        # GPT's review of d5efa09: True and False are ints to isinstance, so a summary of booleans passed
        for billed, metered in ((0.01, 0), (0, 22.01), (0, -1), (0, float("nan")), (float("nan"), 0),
                                (False, True), (False, 0), (0, False), ("0", 0), (None, 0),
                                (Decimal("NaN"), 0), (0, Decimal("NaN")), (0, Decimal("-1")), (0, Decimal("Infinity")),
                                (Decimal("0.01"), 0), (0, Decimal("22.01"))):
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
