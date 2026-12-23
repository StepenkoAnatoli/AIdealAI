"""Regression tests for strict tool execution (PR #19 repair, 2026-12-22).

At 2907ede quote_total filled in a missing VAT rate, order_needed truncated
fractions, unknown keys were ignored and an unknown operator raised KeyError.
A call that does not match the schema must be rejected, not repaired.
"""
import unittest

from tools import execute


def run(tool, **args):
    return execute({"tool": tool, "args": args})


class ToolTests(unittest.TestCase):
    def test_known_results(self):
        self.assertEqual(run("calculate", a=7, b=3, op="-"), {"result": "4"})
        self.assertEqual(run("calculate", a=10, b=4, op="/"), {"result": "2.50"})
        self.assertEqual(run("quote_total", parts=[100, 50], labour_hours=2, labour_rate=200,
                             vat_rate=0.18)["total"], "649.00")
        self.assertEqual(run("gross_profit", price=1200, cost=450), {"result": "750.00"})
        self.assertEqual(run("order_needed", need=9, have=4), {"result": "5"})

    def test_jobs_capacity_counts_whole_jobs_per_worker(self):
        self.assertEqual(run("jobs_capacity", workers=3, hours_each=8, job_hours=3), {"result": "6"})
        self.assertEqual(run("jobs_capacity", workers=2, hours_each=8, job_hours=3), {"result": "4"})
        self.assertEqual(run("jobs_capacity", workers=4, hours_each=8, job_hours=3), {"result": "8"})
        self.assertEqual(run("jobs_capacity", workers=2, hours_each=7.5, job_hours=2.5), {"result": "6"})

    def test_missing_vat_is_rejected_not_defaulted(self):
        with self.assertRaises(ValueError):
            run("quote_total", parts=[100], labour_hours=1, labour_rate=200)

    def test_unknown_or_missing_arguments_are_rejected(self):
        bad = [
            ("calculate", dict(a=1, b=2)),
            ("calculate", dict(a=1, b=2, op="+", c=3)),
            ("calculate", dict(a=1, b=2, op="^")),
            ("calculate", dict(a=1, b=0, op="/")),
            ("calculate", dict(a="1", b=2, op="+")),
            ("calculate", dict(a=True, b=2, op="+")),
            ("quote_total", dict(parts=[], labour_hours=1, labour_rate=1, vat_rate=0.18)),
            ("quote_total", dict(parts=100, labour_hours=1, labour_rate=1, vat_rate=0.18)),
            ("quote_total", dict(parts=[100], labour_hours=1, labour_rate=1, vat_rate=18)),
            ("order_needed", dict(need=9.7, have=4)),
            ("order_needed", dict(need=9, have=-1)),
            ("jobs_capacity", dict(workers=2.5, hours_each=8, job_hours=3)),
            ("jobs_capacity", dict(workers=2, hours_each=8, job_hours=0)),
            ("jobs_capacity", dict(workers=2, hours=8, job_hours=3)),
        ]
        for tool, args in bad:
            with self.assertRaises(ValueError, msg=(tool, args)):
                run(tool, **args)

    def test_malformed_calls_are_rejected(self):
        for call in [None, [], {}, {"tool": "calc", "args": {"a": 1, "b": 2, "op": "+"}},
                     {"tool": "calculate", "a": 1, "b": 2, "op": "+"},
                     {"tool": "calculate", "args": {"a": 1, "b": 2, "op": "+"}, "extra": 1},
                     {"tool": "calculate", "args": [1, 2, "+"]}]:
            with self.assertRaises(ValueError, msg=call):
                execute(call)


if __name__ == "__main__":
    unittest.main()
