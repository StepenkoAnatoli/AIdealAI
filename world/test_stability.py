"""The core project stays usable without optional PyTorch or a GPU."""
import contextlib
import io
import json
import unittest
from unittest.mock import patch

import numpy as np

import gpu_notebook
from forecast import ROOT

try:
    import torch
except ModuleNotFoundError as exc:
    if exc.name != "torch":
        raise
    torch = None
else:
    import next_release
    import replay
    import stability


class ReportTests(unittest.TestCase):
    def test_notebook_matches_training_code(self):
        self.assertEqual(gpu_notebook.build(), json.loads((ROOT / "HungerGPU.ipynb").read_text()))
        for cell in gpu_notebook.build()["cells"]:
            if cell["cell_type"] == "code":
                compile("".join(cell["source"]), cell["id"], "exec")

    def test_scenarios_match_published_baseline_and_dashboard(self):
        data = json.loads((ROOT / "stability.json").read_text())
        base = json.loads((ROOT / "hunger.json").read_text())
        self.assertEqual(len(data["scenarios"]), 9)
        for new, old in zip(data["scenarios"], base["later"], strict=True):
            original = old["methods"][base["chosen"]]
            for key in ("budget", "threshold"):
                self.assertEqual(new[key], old[key])
            for key in ("caught", "unknown", "false"):
                self.assertAlmostEqual(new["original"][key], original[key], delta=.001)
            for model in ("original", "ensemble", "steady"):
                r = new[model]
                self.assertAlmostEqual(r["caught"]+r["unknown"]+r["false"], r["flags"], delta=.001)
                self.assertLessEqual(r["flags"], original["flagged"])
            self.assertEqual(new["ensemble"]["flags"], original["flagged"])
            for y in new["revisions"]:
                self.assertEqual(y["events"][0] + y["added"] - y["removed"], y["events"][1])
                self.assertLess(y["release"], 2026)
        path = ROOT.parent / "world.html"
        if path.exists():
            raw = path.read_text(encoding="utf-8").split("const dataset=")[1].split(";\nconst byId")[0]
            self.assertEqual(json.loads(raw)["stability"], data)


@unittest.skipUnless(torch, "Optional PyTorch")
class TrainerTests(unittest.TestCase):
    def test_device_is_explicit(self):
        with patch.object(torch.cuda, "is_available", return_value=False):
            self.assertEqual(stability.device_for("auto").type, "cpu")
            with self.assertRaisesRegex(RuntimeError, "CUDA"):
                stability.device_for("gpu")
        with self.assertRaises(ValueError):
            stability.device_for("other")

    def test_whole_histories_and_determinism(self):
        groups = np.array([8, 2, 14, 2, 8, 8])
        a = stability.resample(groups, 24, 5)
        np.testing.assert_array_equal(a[0], 1)
        np.testing.assert_array_equal(a[:, 0], a[:, 4])
        np.testing.assert_array_equal(a[:, 1], a[:, 3])
        np.testing.assert_array_equal(a[:, :3].sum(axis=1), 3)
        np.testing.assert_array_equal(a, stability.resample(groups, 24, 5))
        with self.assertRaises(ValueError):
            stability.resample(groups, 0, 5)

    def test_batched_one_class_and_mixed_samples(self):
        x = np.array([[-1., 1.], [0., 1.], [1., 1.]])
        y = np.array([False, True, True])
        weights = np.array([[3,0,0], [0,2,1], [1,1,1], [1,0,2]])
        for device in (["cpu", "gpu"] if torch.cuda.is_available() else ["cpu"]):
            b = stability.fit_batch(x, y, weights, stability.device_for(device))
            for row, count in zip(b, weights):
                expected = replay.fit(np.repeat(x, count, axis=0), np.repeat(y, count))
                np.testing.assert_allclose(row, expected, atol=1e-9)

    def test_ties_and_unverified_flags(self):
        base, freq, bag, moved = stability.decisions(np.ones((8, 5)), .4)
        for flags in (base, freq, bag):
            np.testing.assert_allclose(flags, .4)
        self.assertEqual(moved, 0.)
        actual = np.array([1, .5, 0, np.nan, np.nan])
        np.testing.assert_allclose(stability.counts(base, actual, 1), [2, .4, .8, .8])

    def test_revisions_only_use_paired_records(self):
        saved = {v: np.full((102, 25, 4), np.nan) for v in range(2021, 2027)}
        for year in (2023, 2026):
            saved[year][:, 20:22, 0] = 1
        saved[2023][:4, 21, 0] = [2, 1, np.nan, 2]
        saved[2026][:4, 21, 0] = [1, 2, 2, np.nan]
        a, b = np.array([1,0,1,0]), np.array([0,1,0,1])
        r = stability.revisions(saved, 2021, np.arange(4), 1, a, b)
        self.assertEqual((r["release"],r["matched"],r["removed"],r["added"]), (2023,2,1,1))
        self.assertEqual(r["original"], [1,0])
        self.assertEqual(r["ensemble"], [0,1])
        self.assertIsNone(stability.revisions(saved, 2024, np.arange(4), 1, a, b))

    def test_small_run_matches_across_batch_sizes(self):
        torch.set_num_threads(1)
        with contextlib.redirect_stdout(io.StringIO()), patch.object(stability.hunger, "LATE", [2021]):
            a = stability.run(torch.device("cpu"), 5, 1, verify_all=True)
            b = stability.run(stability.device_for("auto"), 5, 4, verify_all=True)
        self.assertEqual(a, b)


@unittest.skipUnless(torch, "Optional PyTorch")
class NextReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.places, cls.flags = next_release.predict()

    def fixture(self, n):
        rows = [dict(countryiso3code=iso, indicator=dict(id=next_release.CODE), date=str(y),
                     value=10 if y == 2024 else (11 if i < n else None))
                for i, iso in enumerate(self.places) for y in (2024, 2025)]
        meta = dict(page=1, pages=1, total=len(rows), sourceid="2", lastupdated="2027-06-01")
        return [meta, rows]

    def score(self, payload):
        return next_release.evaluate(json.dumps(payload).encode(), self.places, self.flags)

    def test_fixed_assignments_and_tamper_check(self):
        self.assertEqual(next_release.verify(self.places, self.flags)["flags"], 34)
        np.testing.assert_allclose(self.flags.sum(axis=1), 34)
        with self.assertRaises(ValueError):
            next_release.verify(self.places, self.flags[:, ::-1])

    def test_wait_and_keep_unknown_outcomes(self):
        pending = self.score(self.fixture(99))
        self.assertEqual(pending["status"], "pending")
        self.assertNotIn("methods", pending)
        scored = self.score(self.fixture(100))
        self.assertEqual((scored["status"], scored["events"]), ("scored", 100))
        for method in scored["methods"].values():
            self.assertEqual(method["false"], 0)
            self.assertAlmostEqual(method["caught"] + method["unknown"], 34, delta=.001)

    def test_reject_bad_responses(self):
        for key, value in (("indicator", {"id":"wrong"}), ("value", -1), ("value", True),
                           ("value", float("nan")), ("date", "2025")):
            data = self.fixture(170)
            data[1][0][key] = value
            with self.assertRaises(ValueError):
                self.score(data)
        data = self.fixture(170)
        data[0]["pages"] = 2
        with self.assertRaises(ValueError):
            self.score(data)


if __name__ == "__main__":
    unittest.main()
