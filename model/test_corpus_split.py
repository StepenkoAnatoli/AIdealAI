import json
from pathlib import Path
import tempfile
import unittest

from corpus_split import (file_sha256, normal, prepare, read_records, split_records,
                          tokenizer_metadata, verify_tokenizer)


def row(id, text, group=None, repeat=1, source="test"):
    return {"id": id, "text": text, "group": group or id, "source": source,
            "source_refs": ["fixture"], "repeat": repeat}


class SplitTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            row("d1", "User: Question?\nAidal: First.", repeat=40),
            row("d2", "User:  QUESTION?\nAidal:  Second."),
            row("d3", " user: question?\nAidal: first. "),  # normalized identical
            row("a", "First lesson section", group="lesson"),
            row("b", "Second lesson section", group="lesson"),
            row("c", "A separate lesson"),
            row("e", "Unrelated example"),
        ]

    def test_grouping_is_transitive_and_disjoint(self):
        train, val, m = split_records(self.rows, val_fraction=0.5)
        a = {x["id"]: x for x in m["assignments"]}
        self.assertEqual(a["d1"]["split"], a["d2"]["split"])
        self.assertEqual(a["d1"]["split"], a["d3"]["split"])
        self.assertEqual(a["a"]["split"], a["b"]["split"])
        self.assertFalse({normal(x) for x in train.split("\n\n")} &
                         {normal(x) for x in val.split("\n\n")})
        self.assertEqual(m["groups"], {"train": 2, "validation": 2})

    def test_repetition_only_in_train_and_val_deduplicated(self):
        for fraction in (0.25, 0.5, 0.75):
            train, val, m = split_records(self.rows, val_fraction=fraction)
            a = {x["id"]: x for x in m["assignments"]}
            text = self.rows[0]["text"]
            if a["d1"]["split"] == "train":
                self.assertEqual(train.split("\n\n").count(text), 40)
                self.assertNotIn(text, val)
            else:
                self.assertEqual(sum(normal(x) == normal(text) for x in val.split("\n\n")), 1)
                self.assertNotIn(text, train)

    def test_deterministic_for_same_records_in_any_order(self):
        self.assertEqual(split_records(self.rows), split_records(list(reversed(self.rows))))

    def test_invalid_records_fail(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            split_records([self.rows[0], self.rows[0], self.rows[-1]])
        for bad in ({**self.rows[0], "repeat": True}, {**self.rows[0], "source": ""},
                    {**self.rows[0], "source_refs": [None]}):
            with self.assertRaises(ValueError):
                split_records([bad, self.rows[-1]])

    def test_single_group_rejected(self):
        with self.assertRaisesRegex(ValueError, "independent corpus groups"):
            split_records([row("a", "same", group="x"), row("b", "same", group="y")])

    def test_legacy_duplicate_blocks_stay_together(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "corpus.txt"
            path.write_text("Same text\n\nSame text\n\nOther text\n\nThird text", encoding="utf-8")
            rows, source = read_records(path)
            _, _, m = split_records(rows)
            a = m["assignments"]
            self.assertEqual(a[0]["split"], a[1]["split"])
            self.assertEqual(source["format"], "legacy-text")

    def test_prepare_writes_and_locks_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            path, out = Path(d) / "data.jsonl", Path(d) / "out"
            path.write_text("\n".join(map(json.dumps, self.rows)), encoding="utf-8")
            train, val, m = prepare(path, out)
            self.assertEqual(m["train_sha256"], file_sha256(out / "train-split.txt"))
            self.assertEqual(m["validation_sha256"], file_sha256(out / "val-split.txt"))
            self.assertEqual(m["input"]["sha256"], file_sha256(path))
            self.assertEqual((train, val, m), prepare(path, out))
            with path.open("a", encoding="utf-8") as f:
                f.write("\n" + json.dumps(row("another", "New example")))
            with self.assertRaisesRegex(ValueError, "new --out"):
                prepare(path, out)
            self.assertEqual(m, json.loads((out / "split-manifest.json").read_text()))

    def test_tokenizer_identity_and_legacy_artifact_gate(self):
        with tempfile.TemporaryDirectory() as d:
            path, out = Path(d) / "data.jsonl", Path(d) / "out"
            path.write_text("\n".join(map(json.dumps, self.rows)), encoding="utf-8")
            out.mkdir()
            tok = out / "tokenizer.model"
            tok.write_bytes(b"old tokenizer")
            with self.assertRaisesRegex(ValueError, "legacy tokenizer"):
                prepare(path, out)
            tok.unlink()
            _, _, m = prepare(path, out)
            tok.write_bytes(b"new tokenizer")
            meta = out / "tokenizer-meta.json"
            info = tokenizer_metadata(tok, m["train_sha256"], 6000)
            meta.write_text(json.dumps(info), encoding="utf-8")
            self.assertEqual(info, verify_tokenizer(tok, meta, m["train_sha256"], 6000))
            with self.assertRaises(ValueError):
                verify_tokenizer(tok, meta, m["train_sha256"], 4000)
            tok.write_bytes(b"changed tokenizer")
            with self.assertRaises(ValueError):
                verify_tokenizer(tok, meta, m["train_sha256"], 6000)


if __name__ == "__main__":
    unittest.main()
