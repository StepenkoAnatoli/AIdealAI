"""Checks on the full archived experiment, beyond the single-release tests."""
import json
import unittest

import numpy as np

import replay as rp
from forecast import ROOT


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = rp.releases()
        cls.audit = json.loads((ROOT / 'audit.json').read_text())

    def test_archive_boundaries(self):
        for y, a in self.saved.items():
            self.assertEqual(a.shape, (217, 25, 4))
            self.assertFalse(np.isfinite(a[:, y-1999:]).any())
        self.assertTrue(np.isnan(self.saved[2016][:,:,2]).all())

    def test_hindsight_cannot_change_a_decision(self):
        rng = np.random.default_rng(182)
        for y in range(2016, 2025):
            real = self.saved[y-1]
            altered = real.copy()
            # Fill even the missing future outcomes. The ranking cannot use them.
            altered[:,y-2000:] = rng.uniform(0, 100, size=altered[:,y-2000:].shape)
            for k in range(4):
                a, b = rp.rank(real, y, k), rp.rank(altered, y, k)
                if a is None:
                    self.assertIsNone(b)
                    continue
                np.testing.assert_array_equal(a[0], b[0])
                np.testing.assert_allclose(a[1], b[1], rtol=0, atol=1e-10)
                self.assertLess(a[2], y)

    def test_missing_outcomes_do_not_become_false_alarms(self):
        # Hand-check a small panel. Ties receive their expected fractional slots.
        r = dict(ids=np.arange(5), size=5, year=2024, cutoff=2021, n=140, train_events=10,
                 scores=np.tile([9., 5., 5., 2., 1.], (6, 1)),
                 actual=np.array([np.nan, 1, 0, 1, -1]), early=np.array([1,1,0,1,0]))
        s = rp.summarize([r], .4, 1)
        m = s["methods"][0]
        self.assertEqual([m[a] for a in ("unknown", "caught", "false", "missed")], [1,.5,.5,1.5])
        self.assertEqual(m["precision"], .5)
        self.assertEqual(m["recall"], .25)

    def test_no_signal_from_a_single_class(self):
        x = np.column_stack((np.arange(40), np.ones(40)))
        for truth in [True, False]:
            scores = x @ rp.fit(x, np.full(40, truth))
            np.testing.assert_allclose(rp.allocate(scores[None, :], .2), .2)

    def test_tie_order_and_budget(self):
        rng = np.random.default_rng(163)
        for n in [1,2,3,9,10,77,150,217]:
            scores = rng.integers(-1, 2, (6, n))
            for b in [.1,.2,.3,1]:
                w = rp.allocate(scores, b)
                np.testing.assert_allclose(w.sum(axis=1), np.ceil(n*b-1e-9))
                np.testing.assert_allclose(w[:,::-1], rp.allocate(scores[:,::-1], b))
                self.assertTrue(((w >= 0) & (w <= 1)).all())
        with self.assertRaises(ValueError):
            rp.allocate(np.array([[1, np.nan]]), .2)

    def test_single_series_independent_of_auxiliary_data(self):
        panel = self.saved[2023]
        subset = panel.copy()
        subset[:, :, 1:] = np.nan
        a, b = rp.rank(panel, 2024, 0), rp.rank(subset, 2024, 0)
        np.testing.assert_array_equal(a[0], b[0])
        np.testing.assert_allclose(a[1][1:4], b[1][1:4])

    def test_unseen_partition_excludes_own_history(self):
        panel = self.saved[2023]
        fold = np.random.default_rng(428).permutation(len(panel)) % 5
        changed = panel.copy()
        changed[fold == 2, :12] = 50
        ids, a, *_ = rp.rank(panel, 2024, 0)
        ids_again, b, *_ = rp.rank(changed, 2024, 0)
        np.testing.assert_array_equal(ids, ids_again)
        np.testing.assert_allclose(a[4,fold[ids] == 2], b[4,fold[ids] == 2])

    def test_no_hidden_release_dependency(self):
        # Outcomes for the most recent revision comparison may disappear without
        # changing results in the main scorecard.
        altered = dict(self.saved)
        altered[2025] = np.full_like(altered[2025], np.nan)
        alternative = rp.audit(altered)
        self.assertLess(alternative[0]["scenarios"][0]["matchedReleases"],
                        self.audit[0]["scenarios"][0]["matchedReleases"])
        for item, old in zip(alternative, self.audit):
            for s, before in zip(item["scenarios"], old["scenarios"]):
                self.assertEqual(s["methods"], before["methods"])

    def test_reproduce_all_results(self):
        self.assertEqual(rp.audit(self.saved), self.audit)
        for item in self.audit:
            self.assertEqual(len(item["scenarios"]), 9)
            for s in item["scenarios"]:
                self.assertEqual(len(set(m["flagged"] for m in s["methods"])), 1)
                for m in s["methods"]:
                    self.assertAlmostEqual(m["caught"]+m["false"]+m["unknown"], m["flagged"], delta=.002)
                    self.assertAlmostEqual(m["caught"]+m["missed"], s["events"], delta=.002)
                    self.assertLessEqual(m["caught"], s["events"])


if __name__ == "__main__":
    unittest.main()
