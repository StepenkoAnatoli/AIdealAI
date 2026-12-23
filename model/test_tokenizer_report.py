"""Tokenizer cost check (PR #19 repair, 2026-12-22). Needs sentencepiece."""
import tempfile
import unittest
from pathlib import Path

try:
    import sentencepiece as spm
except ImportError:
    spm = None

import business_tasks as bt
import tokenizer_report


@unittest.skipUnless(spm, "sentencepiece not installed")
class TokenizerReportTests(unittest.TestCase):
    def test_long_lines_are_not_dropped(self):
        # Fable's ML review of afcceff: SentencePiece silently skips lines over 4,192 bytes, so a Hebrew
        # document of more than about 2,100 letters on one line never reached the tokenizer
        hebrew = " ".join(["שלום לכולם וברוכים הבאים למוסך שלנו היום"] * 80)
        self.assertGreater(len(hebrew.encode("utf-8")), 4192)
        self.assertGreater(tokenizer_report.max_sentence_length([]), 4192 - 1)
        with tempfile.TemporaryDirectory() as tmp:
            text = Path(tmp) / "mixed.txt"
            english = [x["q"] + " " + x["answer"] for x in bt.generate("train", 400, 1) if x["lang"] == "en"]
            text.write_text("\n".join(english + [hebrew] * 5), encoding="utf-8")
            self.assertGreaterEqual(tokenizer_report.max_sentence_length([text]), len(hebrew.encode("utf-8")))
            sp = spm.SentencePieceProcessor(model_file=str(tokenizer_report.train_proxy([text], Path(tmp) / "p", 400)))
            pieces = [sp.id_to_piece(i) for i in range(sp.vocab_size())]
        self.assertTrue(any(any("\u05d0" <= c <= "\u05ea" for c in p) for p in pieces), "no Hebrew piece learned")

    def test_english_only_tokenizer_spells_hebrew_in_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = Path(tmp) / "english.txt"
            text.write_text("\n".join(x["q"] + " " + x["answer"] for x in bt.generate("train", 400, 1)
                                      if x["lang"] == "en"), encoding="utf-8")
            path = tokenizer_report.train_proxy([text], Path(tmp) / "p", vocab_size=400)
            sp = spm.SentencePieceProcessor(model_file=str(path))
            result = tokenizer_report.report(sp, bt.eval_set(), ctx=256)
        self.assertLess(result["en"]["byte_fallback_share"], 0.05)
        self.assertGreater(result["he"]["byte_fallback_share"], 0.8)
        self.assertGreater(result["he"]["mean_prompt_tokens"], 2 * result["en"]["mean_prompt_tokens"])
        self.assertGreater(result["he"]["prompts_over_context"], 0)


if __name__ == "__main__":
    unittest.main()
