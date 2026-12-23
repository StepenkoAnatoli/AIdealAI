"""Audit fixed review budgets, missing outcomes and the optional model fits."""
from importlib.util import find_spec
from itertools import product
import json
import unittest

import numpy as np

import context_data
from forecast import ROOT, load
import hunger
import next_release
import questions
import reach
import replay


class CoverageTests(unittest.TestCase):
    def test_same_population_and_budgets(self):
        results = json.loads((ROOT / "reach.json").read_text())
        previous = json.loads((ROOT / "hunger.json").read_text())
        for new, old in zip(results["later"], previous["later"], strict=True):
            self.assertEqual((new["threshold"], new["budget"]), (old["threshold"], old["budget"]))
            self.assertEqual(new["events"], old["events"] + old["excludedEvents"])
            self.assertEqual(new["outside"], old["excludedEvents"])
            self.assertEqual(new["methods"][0]["caught"], old["methods"][5]["caught"])
            self.assertEqual(new["flags"], sum(y["flags"] for y in new["years"]))
            for i, model in enumerate(new["methods"]):
                self.assertEqual(model["name"], reach.NAMES[i])
                self.assertAlmostEqual(sum(model[k] for k in ("caught","unknown","false")),
                                       new["flags"], delta=.002)
                self.assertAlmostEqual(sum(y["caught"][i] for y in new["years"]),
                                       model["caught"], delta=.002)
                difference = model["caught"] - new["methods"][0]["caught"]
                self.assertAlmostEqual(model["gained"] - model["lost"], difference, delta=.002)
                self.assertLessEqual(model["bounds"][0], difference + .002)
                self.assertGreaterEqual(model["bounds"][1], difference - .002)
                self.assertLessEqual(model["additional"], new["outside"] - new["unreachable"])
        for i, old in enumerate(previous["coverage"]["plans"]):
            new = results["later"][0]["methods"][i]
            self.assertEqual(new["additional"], old["extra"])
            self.assertEqual(new["moved"], old["reserve"])
            self.assertEqual(new["caught"], old["extra"] + old["regular"])
            self.assertEqual(new["unknown"], old["unknown"])

    def test_unknown_bounds_match_every_possible_completion(self):
        w = np.array([[1, .5, .5, 1, 0], [0, 1, 0, 1, 1], [1, 0, 1, .5, .5]])
        y = np.array([1, np.nan, np.nan, np.nan, 0])
        low, high = reach.compare(w, y, 1)[:, 4:].T
        possible = np.stack([(w - w[0]) @ [1, *fill, 0] for fill in product((0, 1), repeat=3)])
        np.testing.assert_allclose(low, possible.min(axis=0))
        np.testing.assert_allclose(high, possible.max(axis=0))

    def test_ties_and_returning_unused_slots(self):
        for n in (0, 1, 5):
            r = reach.Rankings(np.arange(50), np.arange(50,50+n), np.ones(50),
                               np.ones((5,n)), np.ones((2,50+n)))
            w = reach.assignments(r, 60, .2)
            np.testing.assert_allclose(w.sum(axis=1), 10)
            np.testing.assert_allclose(w[:7,50:].sum(axis=1), [0,min(1,n)] + [min(2,n)]*5)
            np.testing.assert_allclose(w[7:,:50+n], 10/(50+n))
            np.testing.assert_array_equal(w[:,50+n:], 0)

    def test_fallback_has_no_hunger_features(self):
        h = np.ones((10, 4, 11))
        altered = h.copy()
        altered[:,:,0] = np.nan
        np.testing.assert_array_equal(reach.services(h), reach.services(altered))
        np.testing.assert_array_equal(reach.features(h[:,:,:8], False),
                                      reach.features(altered[:,:,:8], False))
        constant = reach.predict(h[:,0], np.zeros(len(h), dtype=bool), h[:3,0])
        np.testing.assert_allclose(constant, .5/11)

    def test_no_future_service_data(self):
        names, _ = load()
        food = replay.archive(2021, names)
        context = context_data.read(2021, names)
        a = hunger.inputs(food, context, 2022, include_services=True)
        food[:,22:,:] = 100
        context[:,22:,:] = 50
        b = hunger.inputs(food, context, 2022, include_services=True)
        for before, after in zip(a,b):
            np.testing.assert_array_equal(before, after)
        self.assertTrue((a[-1] < 22).all())

    def test_viewer_contains_current_data(self):
        path = ROOT.parent / "world.html"
        if path.exists():
            text = path.read_text(encoding="utf-8")
            self.assertIn((ROOT / "questions.js").read_text(encoding="utf-8"), text)
            data = json.loads(text.split("const dataset=")[1].split(";\nconst byId")[0])
            for key in ("questions","reach"):
                self.assertEqual(data[key], json.loads((ROOT / (key + ".json")).read_text()))


def _pinned():
    """The saved reports were fitted with NumPy 2.3.5 and scikit-learn 1.8.0 (REACH.md); other versions
    can refit to slightly different numbers, so exact reproduction is only checked on those."""
    import sklearn
    return np.__version__ == "2.3.5" and sklearn.__version__ == "1.8.0"


@unittest.skipUnless(find_spec("sklearn"), "Optional scikit-learn")
class RefitTests(unittest.TestCase):
    @unittest.skipUnless(find_spec("sklearn") and _pinned(), "exact refit needs numpy 2.3.5 and scikit-learn 1.8.0")
    def test_reproduce_all_reports(self):
        self.assertEqual(reach.run(), json.loads((ROOT / "reach.json").read_text()))
        actual = questions.train()
        ref = json.loads((ROOT / "questions.json").read_text())
        for k in ("labels", "words"):
            self.assertEqual(actual[k], ref[k])
        for k in ("weights", "bias"):
            np.testing.assert_allclose(actual[k], ref[k], atol=.0001)

    def test_extended_comparison_is_separate_and_fixed(self):
        places, flags, main = next_release.predict_reach()
        self.assertEqual(next_release.verify(places, flags, main)["originalPool"], main)
        lock = json.loads(next_release.LOCK.read_text())
        digest = next_release.digests(places[:main], flags[:1,:main], ["original"])
        self.assertEqual(digest["original"], lock["sha256"]["original"])
        with self.assertRaises(ValueError):
            next_release.verify(places, flags[::-1], main)
        rows = [dict(countryiso3code=iso, indicator=dict(id=next_release.CODE), date=str(y),
                     value=5 if y == 2024 else (6 if i < main else None))
                for i,iso in enumerate(places) for y in [2024,2025]]
        meta = dict(page=1, pages=1, total=len(rows), sourceid="2", lastupdated="2027-01-01")

        def score():
            return next_release.evaluate(json.dumps([meta, rows]).encode(), places, flags, main)

        self.assertEqual(score()["status"], "pending")
        for row in rows[2*main+1::2]:
            row["value"] = 6
        result = score()
        self.assertEqual(result["status"], "scored")
        self.assertEqual(result["extraPairs"], len(places)-main)
        for model in result["methods"].values():
            self.assertEqual(model["caught"], 34)
            self.assertEqual(model["unknown"], 0)
            self.assertEqual(model["bounds"], [0,0])


if __name__ == "__main__":
    unittest.main()
