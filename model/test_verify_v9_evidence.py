"""verify_v9_evidence.py rebuilds the committed v9 evidence from the pinned raw files and compares it with
model/v9-english/ (GPT's review of 7400692: the committed evidence was not tied to a build)."""
import json
import tempfile
import unittest
from pathlib import Path

import verify_v9_evidence as v


def write(folder, files):
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (folder / name).write_text(json.dumps(data), encoding="utf-8")


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, self.tmp, True)
        self.files = {name: {"corpus_sha256": "a" * 64, "n": i} for i, name in enumerate(v.EVIDENCE_FILES)}

    def test_it_reproduces_every_committed_evidence_file(self):
        self.assertEqual(set(v.EVIDENCE_FILES), {"counts.json", "overlap.json", "counts-approved.json",
                                                 "overlap-approved.json", "arms.json"})
        for name in v.EVIDENCE_FILES:
            self.assertTrue((v.EVIDENCE / name).exists(), name)

    def test_identical_evidence_passes(self):
        write(self.tmp / "committed", self.files)
        write(self.tmp / "made", self.files)
        self.assertEqual(v.compare(self.tmp / "committed", self.tmp / "made"), [])

    def test_a_changed_field_or_a_missing_file_is_named(self):
        write(self.tmp / "committed", self.files)
        made = dict(self.files, **{"arms.json": {"corpus_sha256": "b" * 64, "n": 4}})
        made.pop("overlap.json")
        write(self.tmp / "made", made)
        problems = v.compare(self.tmp / "committed", self.tmp / "made")
        self.assertTrue(any("arms.json" in p and "corpus_sha256" in p for p in problems), problems)
        self.assertTrue(any("overlap.json" in p and "not made" in p for p in problems), problems)
        self.assertEqual(len(problems), 2)


if __name__ == "__main__":
    unittest.main()
