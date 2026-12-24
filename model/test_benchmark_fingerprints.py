"""The benchmark fingerprint check (model/BENCHMARK_FINGERPRINTS.md): a training corpus that holds any
8-word run of Aidal-Benchmark's text, or its canary, is refused. Fixtures are synthetic: no benchmark text
is in this repository. Standard library only."""
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

import benchmark_fingerprints as bf

HERE = Path(__file__).resolve().parent

# the shared vector, the same in Aidal-Benchmark's tests/test_fingerprints.py
VECTOR_TEXT = "The Straße café’s ﬁle opens 10–12 on ＭＯＮＤＡＹ, £5 entry: שָׁלוֹם."
VECTOR_WORDS = ["the", "strasse", "café", "s", "file", "opens", "10", "12", "on", "monday", "5", "entry",
                "שָׁלוֹם"]
VECTOR_RUNS = [
    "04b49c960b7d3a9984c0f65cd251e8bb631ee9fa3009358f65aea692cfeb5010",
    "bbd2f60a0a6a167d4ce6582fc7a8a0bc9c3765e3af510e0115d7e90754f40263",
    "3b8c7e85beaadf0732be5d6a460039a6027fd40e9f7d8cd94233e0fda25c6203",
    "6e15bf9e39c7f6c59ee7d337a56194fa01a53c7fb9e44743892b957cd1a0b139",
    "28aa0dd3d5dc50a3bb9adaa671a0155ddd3a8de8264100278e33a1e8bb2281fd",
    "a2e7f0013cef7829f5df3ce315cb180e53a0588c7badbf837445dcd4cea97409",
]
CANARY = "SYNTHETIC-CANARY 0000aaaa: fixture only"
BENCH_TEXT = "the quayside clinic will call you back about the refund before friday noon"


def _digest(words):
    return hashlib.sha256(" ".join(words).encode("utf-8")).hexdigest()


def fingerprint_file(folder, texts=(BENCH_TEXT,), canary_text=CANARY, **changes):
    """A fingerprint file as Aidal-Benchmark writes one, built from synthetic texts."""
    runs = sorted({d for t in texts for d in bf.runs(bf.words(t))})
    cw = bf.words(canary_text)
    data = {"format": "aidal-benchmark-fingerprints/1", "n": 8, "unicode_version": unicodedata.unidata_version,
            "runs": runs,
            "canary": {"words": len(cw), "sha256": _digest(cw)},
            "self_check": {"text": VECTOR_TEXT, "runs": VECTOR_RUNS},
            "sources": {"files": 1, "texts": len(texts), "texts_under_n_words": 0, "splits": ["dev"]},
            "bank_sha256": "0" * 64}
    data.update(changes)
    path = Path(folder) / "fingerprints.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def corpus(folder, texts):
    path = Path(folder) / "corpus.records.jsonl"
    path.write_text("".join(json.dumps({"id": f"test:{i}", "source": "test:toy", "text": t}) + "\n"
                            for i, t in enumerate(texts)), encoding="utf-8")
    return path


class Words(unittest.TestCase):
    def test_words_and_runs_follow_the_shared_vector(self):
        self.assertEqual(bf.words(VECTOR_TEXT), VECTOR_WORDS)
        self.assertEqual(bf.runs(bf.words(VECTOR_TEXT)), VECTOR_RUNS)

    def test_the_fast_word_split_is_the_rule_as_written(self):
        # words() uses a precomputed pattern; it must equal the per-character rule of the format
        def slow(text):
            t = unicodedata.normalize("NFKC", text).casefold()
            return "".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in t).split()
        rng = random.Random(20261224)
        pool = [chr(c) for c in list(range(32, 0x250)) + list(range(0x590, 0x600)) + list(range(0x2000, 0x2070))
                + list(range(0xFB00, 0xFB50)) + list(range(0xFF00, 0xFF60)) + [0x1F600, 0x10400, 0xE0041]]
        for _ in range(2000):
            text = "".join(rng.choice(pool) for _ in range(rng.randrange(1, 40)))
            self.assertEqual(bf.words(text), slow(text), repr(text))


    def test_the_format_document_states_the_vector(self):
        doc = (HERE / "BENCHMARK_FINGERPRINTS.md").read_text(encoding="utf-8")
        self.assertIn(VECTOR_TEXT, doc)
        self.assertIn(" ".join(VECTOR_WORDS), doc)
        for d in VECTOR_RUNS:
            self.assertIn(d, doc)
        self.assertEqual(list(bf.VECTOR_RUNS), VECTOR_RUNS)
        self.assertEqual(bf.VECTOR_TEXT, VECTOR_TEXT)


class Load(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_a_good_file_loads(self):
        fp = bf.load(fingerprint_file(self.tmp))
        self.assertEqual(fp["runs"], set(bf.runs(bf.words(BENCH_TEXT))))

    def test_a_file_that_breaks_the_format_is_refused(self):
        cases = {"format": {"format": "aidal-benchmark-fingerprints/2"}, "n": {"n": 10},
                 "empty": {"runs": []}, "not hex": {"runs": ["xyz"]},
                 "self check": {"self_check": {"text": VECTOR_TEXT, "runs": VECTOR_RUNS[:-1]}},
                 "other vector": {"self_check": {"text": "eight words of some other text right here now",
                                                 "runs": bf.runs(bf.words("eight words of some other text right here now"))}},
                 "canary": {"canary": {"words": 0, "sha256": "0" * 64}}}
        for name, change in cases.items():
            with self.subTest(name):
                with self.assertRaises(SystemExit):
                    bf.load(fingerprint_file(self.tmp, **change))

    def test_a_file_inside_this_repository_is_refused(self):
        # the repository is public; the fingerprints are private like the benchmark items
        inside = Path(tempfile.mkdtemp(dir=HERE))
        try:
            with self.assertRaises(SystemExit) as e:
                bf.load(fingerprint_file(inside))
            self.assertIn("outside", str(e.exception))
        finally:
            for p in inside.iterdir():
                p.unlink()
            inside.rmdir()


class Scan(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.fp = bf.load(fingerprint_file(self.tmp))

    def test_a_record_holding_a_run_is_found_and_reported_without_its_text(self):
        hidden = "Hello. The Quayside clinic will call you back about the refund, before Friday."
        c = corpus(self.tmp, ["nothing of the benchmark is in this record at all, none of it", hidden])
        got = bf.scan(c, self.fp)
        self.assertEqual([m["line"] for m in got["matches"]], [2])
        self.assertEqual(got["matches"][0]["runs"], 5)  # its 12 shared words
        self.assertEqual(got["records"], 2)
        dumped = json.dumps(got)
        self.assertNotIn("quayside", dumped.casefold())
        self.assertTrue(all(len(d) == 12 for d in got["matches"][0]["digests"]))

    def test_the_canary_is_found_inside_a_record(self):
        c = corpus(self.tmp, ["some scraped page text then synthetic canary 0000aaaa fixture only and more"])
        got = bf.scan(c, self.fp)
        self.assertEqual(got["matches"], [{"line": 1, "id_sha256": bf.id_sha256("test:0"), "runs": 0, "digests": [],
                                           "canary": True}])

    def test_a_changed_word_in_every_window_is_not_found(self):
        # the format's stated limit: exact runs only ("later" is in every 8-word window)
        c = corpus(self.tmp, ["the quayside clinic will call you later about the refund before friday noon"])
        self.assertEqual(bf.scan(c, self.fp)["matches"], [])

    def test_a_plain_text_corpus_is_scanned_line_by_line(self):
        # a legacy text corpus (no JSON records) is still checked; train.py refuses it for its own reason
        c = self.tmp / "corpus.txt"
        c.write_text("Example one.\n\n" + BENCH_TEXT + "\n", encoding="utf-8")
        self.assertEqual([m["line"] for m in bf.scan(c, self.fp)["matches"]], [3])

    def test_the_command_exits_1_on_a_match_and_prints_no_text(self):
        clean = corpus(self.tmp, ["an ordinary record about fruit"])
        cmd = [sys.executable, str(HERE / "benchmark_fingerprints.py"), "--fingerprints",
               str(fingerprint_file(self.tmp))]
        got = subprocess.run(cmd + [str(clean)], capture_output=True, text=True)
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertIn("0 of the 1 corpus records", got.stdout)
        dirty = corpus(self.tmp, [BENCH_TEXT])
        got = subprocess.run(cmd + [str(dirty)], capture_output=True, text=True)
        self.assertEqual(got.returncode, 1)
        self.assertIn('"line": 1', got.stdout)  # the line and an ID hash, never the ID (GPT's review of f21b613)
        self.assertIn(bf.id_sha256("test:0"), got.stdout)
        self.assertNotIn("quayside", (got.stdout + got.stderr).casefold())


class GptReviewOfPr32(unittest.TestCase):
    """GPT's review of f21b613."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.fp = fingerprint_file(self.tmp)

    def test_a_record_id_holding_benchmark_text_never_leaves_the_scan(self):
        # (1, blocking): the ID came verbatim from the corpus, and the refusal and the CLI printed it
        c = Path(self.tmp) / "corpus.records.jsonl"
        for rid in (BENCH_TEXT, {"note": BENCH_TEXT}, [BENCH_TEXT]):
            with self.subTest(id=type(rid).__name__):
                c.write_text(json.dumps({"id": rid, "source": "test:toy", "text": BENCH_TEXT}) + "\n", encoding="utf-8")
                with self.assertRaises(SystemExit) as e:
                    bf.require_clean(c, self.fp)
                self.assertIn("line 1", str(e.exception))
                self.assertNotIn("quayside", str(e.exception).casefold())
                out = subprocess.run([sys.executable, str(Path(bf.__file__)), "--fingerprints", str(self.fp), str(c)],
                                     capture_output=True, text=True)
                self.assertEqual(out.returncode, 1)
                self.assertIn('"line": 1', out.stdout)
                self.assertNotIn("quayside", (out.stdout + out.stderr).casefold())

    def test_a_file_made_on_another_unicode_version_is_refused(self):
        # (2): the vector covers only its own characters; a changed category elsewhere splits words differently
        for version in ("0.0.0", None):
            with self.subTest(version=version), self.assertRaises(SystemExit) as e:
                bf.load(fingerprint_file(self.tmp, unicode_version=version))
            self.assertIn("Unicode", str(e.exception))
        bf.load(fingerprint_file(self.tmp))  # the control

    def test_a_malformed_file_is_refused_not_crashed_on(self):
        # (3): self_check or canary of the wrong type raised AttributeError
        for key, value in (("self_check", []), ("canary", []), ("self_check", "x"), ("canary", 7), ("runs", {})):
            with self.subTest(key=key, value=value), self.assertRaises(SystemExit):
                bf.load(fingerprint_file(self.tmp, **{key: value}))
        path = Path(self.tmp) / "list.json"
        path.write_text("[]", encoding="utf-8")
        with self.assertRaises(SystemExit):
            bf.load(path)


class FableReviewOfDbc6821(unittest.TestCase):
    """Fable's reviews of dbc6821."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_a_file_that_names_no_bank_or_splits_is_refused(self):
        # security (2): a file made from the public vector alone, with no bank hash or sources, passed
        for changes in ({"bank_sha256": None}, {"bank_sha256": "x"}, {"sources": None}, {"sources": {}},
                        {"sources": {"splits": []}}, {"sources": {"splits": "dev"}}):
            with self.subTest(changes=changes), self.assertRaises(SystemExit):
                bf.load(fingerprint_file(self.tmp, **changes))
        bf.load(fingerprint_file(self.tmp))  # the control

    def test_the_record_names_the_splits_checked(self):
        # security (2): an export without the final test looked the same as a full one
        c = corpus(self.tmp, ["nothing from the benchmark here"])
        got = bf.require_clean(c, fingerprint_file(self.tmp))
        self.assertEqual(got["splits"], ["dev"])

    def test_a_hard_link_or_a_file_in_any_git_checkout_is_refused(self):
        # security (5): a hard link to a file in this repository, or a file in another checkout of it, passed
        fp = fingerprint_file(self.tmp)
        link = Path(self.tmp) / "linked.json"
        try:
            os.link(fp, link)
        except OSError as e:
            self.skipTest(f"no hard link here: {e}")
        with self.assertRaises(SystemExit) as e:
            bf.load(link)
        self.assertIn("link", str(e.exception))
        os.unlink(link)
        checkout = Path(self.tmp) / "other-checkout"
        (checkout / ".git").mkdir(parents=True)
        inside = checkout / "fp.json"
        inside.write_bytes(fp.read_bytes())
        with self.assertRaises(SystemExit) as e:
            bf.load(inside)
        self.assertIn("git", str(e.exception))
        bf.load(fp)  # the control

    def test_benchmark_text_under_any_key_of_a_record_is_found(self):
        # benchmark review (7): prompts under a "prompt" or "messages" key were not scanned
        fp = bf.load(fingerprint_file(self.tmp))
        c = Path(self.tmp) / "corpus.records.jsonl"
        rows = [{"id": "a", "text": "fine", "prompt": BENCH_TEXT},
                {"id": "b", "text": "fine", "messages": [{"role": "user", "content": BENCH_TEXT}]},
                {"id": "c", "text": "fine"}]
        c.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        self.assertEqual([m["line"] for m in bf.scan(c, fp)["matches"]], [1, 2])

    def test_the_recorded_corpus_hash_is_of_the_bytes_scanned(self):
        # Fable's correctness review of dbc6821 (7): the scan and the hash were two reads of the corpus
        from unittest.mock import patch
        fp = fingerprint_file(self.tmp)
        c = corpus(self.tmp, ["nothing from the benchmark here"])
        real = bf.sha256_file

        def no_second_read(path):
            if Path(path) == Path(c):
                raise AssertionError("the corpus was read a second time to hash it")
            return real(path)

        with patch.object(bf, "sha256_file", no_second_read):
            got = bf.require_clean(c, fp)
        self.assertEqual(got["corpus_sha256"], real(c))


if __name__ == "__main__":
    unittest.main()
