"""Benchmark v2 tests that need PyTorch and SentencePiece (skipped without them)."""
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import sentencepiece as spm
    import torch
except ImportError:
    spm = torch = None

HERE = Path(__file__).resolve().parent


def english_lessons():
    files = sorted(p for p in (HERE.parent / "knowledge").rglob("*.md")
                   if not re.search("[\u0590-\u05FF]", p.read_text(encoding="utf-8")))
    return "\n".join(p.read_text(encoding="utf-8") for p in files)


@unittest.skipUnless(torch and spm, "needs torch and sentencepiece")
class TorchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        (cls.tmp / "en.txt").write_text(english_lessons(), encoding="utf-8")
        spm.SentencePieceTrainer.train(input=str(cls.tmp / "en.txt"), model_prefix=str(cls.tmp / "tokenizer"),
                                       vocab_size=6000, model_type="bpe", character_coverage=0.9995,
                                       byte_fallback=True, user_defined_symbols=["<|end|>"], minloglevel=2)
        cls.sp = spm.SentencePieceProcessor(model_file=str(cls.tmp / "tokenizer.model"))

    def test_english_prompts_and_reference_replies_fit_the_context(self):
        """With a stand-in for the English-only tokenizer (train.py's recipe on the lessons)."""
        import bench_v2_freetext as ft
        import bench_v2_tasks as tasks
        prompt = "User: {q}\nAidal:"
        over = [x["id"] for x in tasks.load("en")
                if len(self.sp.encode(prompt.format(q=x["prompt"]))) + len(self.sp.encode(x["reference"])) > 256]
        self.assertEqual(over, [])
        over = [c["id"] for c in ft.load("en") if len(self.sp.encode(prompt.format(q=c["prompt"]))) + 160 > 256]
        self.assertEqual(over, [])

    def tiny_checkpoint(self):
        import train
        from corpus_split import file_sha256
        torch.manual_seed(0)
        model = train.TinyLM(self.sp.vocab_size(), d=16, layers=1, ctx=256)
        path = self.tmp / "aidal-best.pt"
        torch.save({"state": model.state_dict(), "vocab": [self.sp.id_to_piece(i) for i in range(self.sp.vocab_size())],
                    "ctx": 256, "dim": 16, "layers": 1, "step": 0,
                    "tokenizer_sha256": file_sha256(self.tmp / "tokenizer.model")}, path)
        return path

    def test_v2_decoding_equals_v1_decoding(self):
        import bench_v2_generate
        import generate
        model, sp = generate.load(self.tiny_checkpoint())
        for q in ("User: What is 7 + 5?\nAidal:", "User: שלום\nAidal:"):
            self.assertEqual(bench_v2_generate.generate(model, sp, q, 80), generate.generate(model, sp, q, 0))

    def test_checkpoint_run_writes_replies_and_reports_per_language(self):
        import bench_v2_freetext as ft
        import bench_v2_tasks as tasks
        import benchmark_v2
        self.tiny_checkpoint()
        small = {lang: tasks.load(lang)[:3] + [x for x in tasks.load(lang) if x["pair"]][:2] for lang in tasks.LANGS}
        with mock.patch.object(tasks, "load", lambda lang: small[lang]), \
                mock.patch.object(ft, "load", lambda lang, _l=ft.load: _l(lang)[:2]):
            out = self.tmp / "run"
            reports = benchmark_v2.run_checkpoint(self.tmp, out, ["en", "he"], ["strict", "freetext"])
        for lang in ("en", "he"):
            self.assertEqual(reports[lang]["lang"], lang)
            rows = [json.loads(line) for line in (out / f"strict-{lang}.replies.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 5)
            self.assertTrue(all("prompt_tokens" in r and "category" in r for r in rows))
            self.assertEqual(reports[lang]["freetext"]["replies"], 2)
            self.assertIn("tokenizer_sha256", reports[lang]["checkpoint"])


if __name__ == "__main__":
    unittest.main()
