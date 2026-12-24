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
        names = {p.relative_to(ov.ROOT).as_posix() for p in ov.benchmark_files()}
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


class ReportTests(unittest.TestCase):
    """GPT's review of 7400692: the overlap report must say which corpus it checked, so committed evidence can be
    tied to a build."""

    def test_the_report_records_the_corpus_hash_and_its_record_count(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            path = corpus(Path(tmp) / "corpus.records.jsonl", ["One clean record about bread.", "Another one."])
            got = ov.report(path)
            self.assertEqual(got["corpus_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(got["corpus_records"], 2)
            self.assertEqual(got["overlapping_records"], 0)
            self.assertEqual(json.loads((Path(tmp) / "overlap.json").read_text(encoding="utf-8")), got)


class CoverageTests(unittest.TestCase):
    """GPT's review of 27eb5a4: benchmark text kept in Python files was never read, and items under six words
    could never match."""

    def test_the_python_benchmark_definitions_are_read(self):
        names = {p.relative_to(ov.ROOT).as_posix() for p in ov.benchmark_files()}
        for name in ("model/bench_v2_templates.py", "model/bench_v3_templates.py", "model/bench_v2_freetext_cases.py",
                     "model/business_templates.py"):
            self.assertIn(name, names)
        every_eval_file = {p.relative_to(ov.ROOT).as_posix() for p in (ov.ROOT / "model/eval").rglob("*")
                           if p.suffix in (".json", ".jsonl", ".py") and "__pycache__" not in p.parts}
        self.assertEqual(every_eval_file - names, set())

    def test_a_question_from_a_template_file_is_found(self):
        import ast
        tree = ast.parse((ov.ROOT / "model/bench_v2_templates.py").read_text(encoding="utf-8"))
        fragment = next(ov.norm(part) for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                        for part in __import__("re").split(r"\{[^}]*\}", n.value) if len(ov.norm(part).split()) >= 8)
        with tempfile.TemporaryDirectory() as tmp:
            path = corpus(Path(tmp) / "c.jsonl", [f"Before. {fragment}. After."])
            self.assertEqual([r for r, _ in ov.overlaps(path, ov.benchmark_texts())], ["r0"])

    def test_a_short_item_is_found_as_a_whole_line(self):
        texts = ["what is inflation"]
        with tempfile.TemporaryDirectory() as tmp:
            path = corpus(Path(tmp) / "c.jsonl", ["User: What is inflation?\nAidal: Prices rising over time.",
                                                  "He asked what is inflation anyway, and nobody knew."])
            self.assertEqual([r for r, _ in ov.overlaps(path, texts)], ["r0"])


class NoiseTests(unittest.TestCase):
    def test_template_scraps_and_numbers_are_not_benchmark_items(self):
        # the second build matched "what is", "of a", "together with" and "7 5": the fixed bits between a
        # template's placeholders, and numbers, not questions
        texts = set(ov.benchmark_texts())
        for scrap in ("what is", "of a", "together with", "7 5", "work out"):
            self.assertNotIn(scrap, texts)
        self.assertIn("what is the capital of france", texts)


if __name__ == "__main__":
    unittest.main()
