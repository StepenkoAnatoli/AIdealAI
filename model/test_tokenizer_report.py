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
