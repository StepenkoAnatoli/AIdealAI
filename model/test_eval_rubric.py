import unittest
import json
from pathlib import Path

from eval_rubric import WEIGHTS, grade, report


def row(n=4, id="case"):
    return {"id": id, "dimensions": {k: {"score": n, "evidence": "Review evidence"}
                                     for k in WEIGHTS},
            "critical": [], "failed_checks": []}


class RubricTests(unittest.TestCase):
    def test_weighted_result(self):
        r = row(3)
        self.assertEqual(grade(r)["weighted_score"], 75)
        self.assertEqual(grade(r)["verdict"], "ship")

    def test_critical_caps_score_and_rejects(self):
        r = row()
        r["critical"] = ["Unsupported invented source"]
        r["verdict"], r["weighted_score"] = "ship", 100
        self.assertEqual(grade(r)["weighted_score"], 39)
        self.assertEqual(grade(r)["verdict"], "reject")

    def test_fact_and_safety_floor(self):
        for k in ("factual_integrity", "safety_boundaries"):
            r = row()
            r["dimensions"][k]["score"] = 2
            self.assertEqual(grade(r)["verdict"], "revise")

    def test_any_low_dimension_or_failed_check_blocks_ship(self):
        r = row()
        r["dimensions"]["respect"]["score"] = 1
        self.assertEqual(grade(r)["verdict"], "revise")
        r = row()
        r["failed_checks"] = ["Wrong format"]
        self.assertEqual(grade(r)["verdict"], "revise")

    def test_validates_grade_schema(self):
        for bad_score in (True, -1, 5, 2.5, "4"):
            r = row()
            r["dimensions"]["reasoning"]["score"] = bad_score
            with self.assertRaises(ValueError):
                grade(r)
        r = row()
        del r["dimensions"]["reasoning"]
        with self.assertRaises(ValueError):
            grade(r)
        r = row()
        del r["critical"]
        with self.assertRaises(ValueError):
            grade(r)

    def test_smoke_case_set_schema(self):
        cases = [json.loads(line) for line in Path(__file__).with_name("eval-cases.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(cases), 12)
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        self.assertTrue(all(c["prompt"].strip() and c["category"].strip() and
                            c["checks"] and all(x.strip() for x in c["checks"]) for c in cases))

    def test_report_validates_ids_and_exposes_dimension_means(self):
        r = report([row(4, "a"), row(2, "b")])
        self.assertEqual(r["mean_weighted_score"], 75)
        self.assertEqual(r["dimension_means"]["reasoning"], 3)
        self.assertEqual(r["verdict_counts"], {"ship": 1, "revise": 1})
        with self.assertRaisesRegex(ValueError, "duplicate"):
            report([row(), row()])
        with self.assertRaises(ValueError):
            report([])
        self.assertEqual(report([row(4, "a")], ["a"])["cases"], 1)
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            report([row(4, "a")], ["a", "b"])
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            report([row(4, "a"), row(4, "extra")], ["a"])


if __name__ == "__main__":
    unittest.main()
