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


def settings(folder):
    """What the evidence in `folder` was made with, whatever the data: the sampler's seed, holdout fraction, budget
    rule, holdout unit rule and arm mixes, and the counting tokenizer's file name and settings (but its vocabulary
    size, which ReproduceTests makes small for its small corpus)."""
    arms = json.loads((Path(folder) / "arms.json").read_text(encoding="utf-8"))
    tokenizer = json.loads((Path(folder) / "counts-approved.json").read_text(encoding="utf-8"))["tokens"]["tokenizer"]
    return {"seed": arms["seed"], "holdout_fraction": arms["holdout_fraction"], "budget_rule": arms["budget_rule"],
            "unit_rule": arms["holdout"]["unit_rule"], "mixes": {k: a["mix"] for k, a in arms["arms"].items()},
            "count_tokenizer": arms["count_tokenizer"]["model"],
            "tokenizer_settings": {k: x for k, x in tokenizer["settings"].items() if k != "vocab_size"}}


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, self.tmp, True)
        self.files = {name: {"corpus_sha256": "a" * 64, "n": i} for i, name in enumerate(v.EVIDENCE_FILES)}

    def test_every_committed_evidence_file_is_there(self):  # ReproduceTests runs the pipeline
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



class ReproduceTests(unittest.TestCase):
    """GPT's review of 7de46fe (S3): no test ran reproduce(); the tests only compared made-up JSON. This one runs
    the whole pipeline (build of every source and of the approved ones, the overlap check, the counting
    tokenizer, the sampler) on small synthetic raw files, twice, and on a changed raw file."""

    def setUp(self):
        try:
            import sentencepiece  # noqa: F401
        except ImportError:
            self.skipTest("sentencepiece is not installed (CI's model-with-torch job has it)")
        import random
        from unittest.mock import patch
        import build_v9_english as b
        import policy_gate
        from test_build_v9_english import BOOK, BuildTests
        t = BuildTests("test_the_corpus_has_only_the_pinned_sources_and_no_duplicates")
        t.setUp()
        self.addCleanup(__import__("shutil").rmtree, t.tmp, True)
        self.t, rng = t, random.Random(0)
        words = [f"{a}{c}" for a in ("ba", "ko", "mi", "su", "te", "ra", "lo", "ne") for c in "aeiou"]
        line = lambda n: " ".join(rng.choice(words) for _ in range(n)).capitalize() + "."  # noqa: E731
        tm = t.raw / "taskmaster1/TM-1-2019/self-dialogs.json"
        tm.write_text(json.dumps([{"conversation_id": f"dlg-{i}", "utterances": [
            {"speaker": "USER", "text": line(12)}, {"speaker": "ASSISTANT", "text": line(12)}]} for i in range(200)]))
        book = BOOK.replace("CHAPTER I.\n\n", "CHAPTER I.\n\n" + "\n\n".join(line(60) for _ in range(400)) + "\n\n")
        (t.raw / "gutenberg/1342.txt").write_text(book, encoding="utf-8")
        for source, name, path in (("taskmaster1-v9", "TM-1-2019/self-dialogs.json", tm),
                                   ("gutenberg-v9", "1342.txt", t.raw / "gutenberg/1342.txt")):
            t.lock["datasets"][source]["files"][name] = policy_gate.sha256_file(path)
            t.lock["datasets"][source]["status"] = "approved"
        t.lock_path.write_text(json.dumps(t.lock), encoding="utf-8")
        tokens = b.tokens
        for p in (patch.object(policy_gate, "LOCK_PATH", t.lock_path),
                  patch.object(b, "tokens", lambda out: tokens(out, vocab=400))):  # a small corpus, a small vocabulary
            p.start()
            self.addCleanup(p.stop)

    def test_the_pipeline_makes_every_file_and_makes_it_again_identically(self):
        first = v.reproduce(self.t.raw, self.t.tmp / "w1")
        second = v.reproduce(self.t.raw, self.t.tmp / "w2")
        self.assertEqual(sorted(p.name for p in first.iterdir()), sorted(v.EVIDENCE_FILES))
        self.assertEqual(v.compare(first, second), [])
        counts = json.loads((first / "counts-approved.json").read_text(encoding="utf-8"))
        arms = json.loads((first / "arms.json").read_text(encoding="utf-8"))
        self.assertEqual(counts["sources"], ["gutenberg-v9", "taskmaster1-v9"])
        self.assertEqual(arms["corpus_sha256"], counts["corpus_sha256"])
        self.assertEqual(set(arms["arms"]), {"80-20", "60-40"})

    def test_the_pipeline_samples_and_counts_with_the_committed_evidence_s_settings(self):
        # GPT's review of b11aa03 (S2): the tests compared two new runs with each other, so reproduce() sampling with
        # another seed than the committed arms.json's would pass them; its data-free settings must be the committed ones
        made = v.reproduce(self.t.raw, self.t.tmp / "w1")
        self.assertEqual(settings(made), settings(v.EVIDENCE))

    def test_a_changed_sampling_seed_is_a_difference_from_the_committed_settings(self):
        from unittest.mock import patch
        import build_v9_english as b
        write_sample = b.write_sample
        with patch.object(b, "write_sample", lambda *a, **k: write_sample(*a, **{**k, "seed": 10})):
            made = v.reproduce(self.t.raw, self.t.tmp / "w1")
        got, want = settings(made), settings(v.EVIDENCE)
        self.assertEqual((got["seed"], want["seed"]), (10, 9))
        self.assertEqual({k for k in want if got[k] != want[k]}, {"seed"})

    def test_a_changed_raw_file_is_a_difference(self):
        first = v.reproduce(self.t.raw, self.t.tmp / "w1")
        tm = self.t.raw / "taskmaster1/TM-1-2019/self-dialogs.json"
        rows = json.loads(tm.read_text(encoding="utf-8"))[:-1]  # one dialogue fewer
        tm.write_text(json.dumps(rows), encoding="utf-8")
        import policy_gate
        self.t.lock["datasets"]["taskmaster1-v9"]["files"]["TM-1-2019/self-dialogs.json"] = policy_gate.sha256_file(tm)
        self.t.lock_path.write_text(json.dumps(self.t.lock), encoding="utf-8")
        problems = v.compare(first, v.reproduce(self.t.raw, self.t.tmp / "w2"))
        for name in v.EVIDENCE_FILES:
            self.assertTrue(any(p.startswith(name + ":") for p in problems), name)


if __name__ == "__main__":
    unittest.main()
