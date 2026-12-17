import json
import unittest

import numpy as np

from forecast import evaluate, load, report, samples, screen, render, ROOT


class WorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.names, cls.data = load()
        cls.results = report()

    def test_snapshot(self):
        self.assertEqual(len(self.names), 217)
        self.assertNotIn("WLD", self.names)
        self.assertEqual(int(np.isfinite(self.data).sum()), 19181)
        self.assertTrue(np.isnan(self.data[:, -1, 1]).all())
        self.assertEqual(self.results["release"], "2026-12-16")

    def test_no_target_or_future_features(self):
        altered = self.data.copy()
        altered[:, 23:, :] = np.where(np.isnan(altered[:, 23:]), np.nan, 83)
        for target in range(4):
            ids, years, x, bases, _ = samples(self.data, target)
            _, _, changed, new_bases, _ = samples(altered, target)
            mask = years <= 2023
            np.testing.assert_array_equal(x[mask], changed[mask])
            np.testing.assert_array_equal(bases[mask], new_bases[mask])
            predictions = evaluate(altered, target)[1]
            expected = evaluate(self.data, target)[1]
            for (i, y, _, p), (j, year, _, q) in zip(predictions, expected):
                if y <= 2023:
                    self.assertEqual((i, y, p), (j, year, q))

    def test_missing_history(self):
        d = np.ones((1, 5, 4))
        d[0, 1, 1] = np.nan
        self.assertEqual(len(samples(d, 1)[0]), 0)
        features = samples(d, 0)[2]
        self.assertTrue(np.isfinite(features).all())
        self.assertTrue(features[0, 16:].any())

    def test_screen_budget_and_ties(self):
        # Equal previous changes give a uniform baseline over five test rows.
        args = (np.zeros((10, 3)), np.array([1,0,0,0,0]*2),
                np.array([2020]*5 + [2021]*5), np.zeros(10))
        s = screen(*args, 1, np)
        self.assertEqual(s["reviewed"], 1)
        self.assertEqual(s["momentumExpected"], .2)
        self.assertEqual(screen(*args, -1, np)["caught"], 0)

    def test_scores(self):
        metrics = self.results["metrics"]
        self.assertEqual([m["n"] for m in metrics], [660,579,812,860])
        for m in metrics:
            self.assertEqual(m["chosen"], int(np.argmin(m["validation"])))
            s = m["screen"]
            self.assertLessEqual(s["caught"], min(s["reviewed"], m["adverse"]))
            self.assertGreaterEqual(s["reviewed"], m["n"]/5)
            self.assertLess(s["reviewed"], m["n"]/5 + 4)

    def test_page_matches_report(self):
        page = render(self.results)
        self.assertNotIn("/*DATA*/", page)
        self.assertNotIn("NaN", page)
        snapshot = ROOT.parent / "world.html"
        if snapshot.exists():
            archived = snapshot.read_text(encoding="utf-8")
            parsed = json.loads(archived.split("const dataset=")[1].split(";\nconst byId")[0])
            self.assertEqual(parsed["metrics"], self.results["metrics"])


if __name__ == "__main__":
    unittest.main()
