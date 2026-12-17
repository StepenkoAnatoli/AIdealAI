import contextlib
import io
import json
import unittest

import numpy as np

import context_data
import hunger
import replay
from forecast import load, ROOT


class HungerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names, _ = load()
        cls.saved = replay.releases()
        cls.context = {y: context_data.read(y, names) for y in range(2015, 2024)}
        cls.results = json.loads((ROOT / "hunger.json").read_text())

    def test_reproduce(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(hunger.run(), self.results)
        count = sum(np.isfinite(a).sum() for a in self.context.values())
        self.assertEqual(count, 223670)

    def test_selection_works_without_any_post_2020_release(self):
        old = {y: a for y, a in self.saved.items() if y <= 2020}
        context = {y: a for y, a in self.context.items() if y < 2020}
        m = hunger.metrics(hunger.collect(old, context, range(2016, 2019), release=2020))
        self.assertEqual(m, self.results["selection"])
        self.assertEqual(hunger.pick(m), self.results["chosen"])

    def test_no_target_year_features(self):
        rng = np.random.default_rng(517)
        for year in range(2016, 2025):
            food, context = self.saved[year-1], self.context[year-1]
            a = hunger.scores(food, context, year)
            changed = [v.copy() for v in (food, context)]
            for v in changed:
                v[:,year-2000:] = rng.uniform(0,100, v[:,year-2000:].shape)
            b = hunger.scores(*changed, year)
            for real, altered in zip(a, b):
                np.testing.assert_array_equal(real, altered)
            self.assertTrue((a[2] < year-2000).all())
            self.assertEqual(a[2][5], a[2][6])

    def test_baseline_parity_and_budgets(self):
        old = json.loads((ROOT / "audit.json").read_text())[0]["scenarios"][0]
        d, main = self.results["development"], self.results["later"][0]
        self.assertEqual(d["events"] + main["events"], old["events"])
        for new_i, old_i in [(0,0), (1,2), (2,1)]:
            for field in ("caught","flagged","unknown","missed","false"):
                combined = d["methods"][new_i][field] + main["methods"][new_i][field]
                self.assertAlmostEqual(combined, old["methods"][old_i][field], delta=.002)
        for s in [*self.results["later"], self.results["geographic"]]:
            expected = sum(y["slots"] for y in s["years"])
            for m in s["methods"]:
                self.assertEqual(m["flagged"], expected)
                self.assertAlmostEqual(m["caught"]+m["false"]+m["unknown"],expected,delta=.002)
                self.assertAlmostEqual(m["caught"]+m["missed"],s["events"],delta=.002)

    def test_no_history_alternative(self):
        seen = self.results["coverage"]
        for m in seen["plans"]:
            self.assertEqual(m["flagged"], 131)
            self.assertEqual(m["regular"]+m["extra"]+m["missed"], seen["events"])
        for year in hunger.LATE:
            f, c = self.saved[year-1], self.context[year-1]
            ids, extras, w = hunger.screen_gaps(f, c, year, 31, 5)
            self.assertFalse(np.intersect1d(ids, extras).size)
            self.assertEqual(w[0, extras].sum(), 0)
            np.testing.assert_allclose(w.sum(axis=1), 31)
            np.testing.assert_allclose(w[:, extras].sum(axis=1), [0,3,6])
            # If every external indicator is missing, spare slots stay in the main pool.
            missing = np.full_like(c, np.nan)
            _, pool, w = hunger.screen_gaps(f, missing, year, 31, 5)
            self.assertFalse(len(pool))
            np.testing.assert_array_equal(w[0], w[2])

    def test_zero_denominators_and_missing_inputs(self):
        h = np.zeros((2,4,8))
        h[1,:,1:] = np.nan
        with np.errstate(all="raise"):
            values = hunger.design(h)
        self.assertTrue(np.isfinite(values).all())
        self.assertTrue(np.isnan(hunger.stress(h)[0, 2:]).all())

    def test_permutation_does_not_change_scores(self):
        a,b = self.saved[2022], self.context[2022]
        ids, x, _ = hunger.scores(a, b, 2023)
        p = np.random.default_rng(7).permutation(len(a))
        other, y, _ = hunger.scores(a[p], b[p], 2023)
        np.testing.assert_array_equal(np.sort(p[other]),ids)
        np.testing.assert_allclose(y[:,np.argsort(p[other])],x,atol=1e-8)


if __name__ == "__main__":
    unittest.main()
