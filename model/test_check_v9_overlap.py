"""check_v9_overlap.py finds benchmark text inside a training corpus (GPT's review of the v9 plan)."""
import json
import tempfile
import unittest
from pathlib import Path

import check_v9_overlap as ov


def corpus(path, texts):
    path.write_text("".join(json.dumps(dict(id=f"r{i}", source="test", text=t)) + "\n" for i, t in enumerate(texts)),
                    encoding="utf-8")
    return path


class OverlapTests(unittest.TestCase):
    def test_every_benchmark_file_is_read(self):
        names = {str(p.relative_to(ov.ROOT)) for p in ov.benchmark_files()}
        for name in ("model/eval/aidal-business-eval-v1.jsonl", "model/eval/v2/strict-en.jsonl",
                     "model/eval/v3/numeric-en.jsonl", "model/eval-cases.jsonl", "general/golden.json",
                     "search/questions.json"):
            self.assertIn(name, names)
        self.assertGreater(len(ov.benchmark_texts()), 500)

    def test_a_record_holding_a_benchmark_question_is_found_and_a_clean_one_is_not(self):
        texts = ov.benchmark_texts()
        question = next(t for t in texts if len(t.split()) >= 12)
        with tempfile.TemporaryDirectory() as tmp:
            path = corpus(Path(tmp) / "c.jsonl", ["The market opened early and the farmers sold apples by the basket.",
                                                  "Some preface. " + question.upper() + " And more text after it."])
            self.assertEqual([r for r, _ in ov.overlaps(path, texts)], ["r1"])
            clean = corpus(Path(tmp) / "d.jsonl", ["The market opened early and the farmers sold apples by the basket."])
            self.assertEqual(ov.overlaps(clean, texts), [])


if __name__ == "__main__":
    unittest.main()
