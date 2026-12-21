"""Run with python model/test_resume.py (CPU PyTorch and SentencePiece)."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

try:
    import torch
    import sentencepiece
    import train
except ModuleNotFoundError as exc:
    if exc.name not in ("torch", "sentencepiece"):
        raise
    raise unittest.SkipTest("resume integration requires torch and sentencepiece") from exc


class ResumeTest(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp) / "text.txt"
            corpus.write_text("\n\n".join(
                f"Example {i} explains how to count apples and oranges in a basket of fruit."
                for i in range(100)), encoding="utf-8")

            def run(name, steps, *extra):
                argv = ["train.py", "--out", tmp, "--name", name, "--corpus", str(corpus),
                        "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320",
                        "--steps", str(steps), *extra]
                with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1):
                    train.main()
                return torch.load(Path(tmp) / (name + ".pt"), map_location="cpu", weights_only=True)

            for flags in ([], ["--muon"]):
                with self.subTest(flags=flags):
                    full = run("full", 112, *flags)
                    run("split", 37, "--schedule-steps", "112", *flags)
                    run("split", 68, "--resume", *flags)
                    resumed = run("split", 7, "--resume", *flags)
                    self.addTypeEqualityFunc(torch.Tensor, lambda a, b, msg=None: self.assertTrue(torch.equal(a, b), msg))
                    def compare(a, b):
                        if isinstance(a, dict):
                            self.assertEqual(a.keys(), b.keys())
                            for key in a:
                                compare(a[key], b[key])
                        elif isinstance(a, (list, tuple)):
                            self.assertEqual(len(a), len(b))
                            for x, y in zip(a, b):
                                compare(x, y)
                        else:
                            self.assertEqual(a, b)
                    compare(full, resumed)
                    with self.assertRaisesRegex(ValueError, "cannot change schedule"):
                        run("split", 1, "--resume", "--schedule-steps", "113", *flags)
                    with self.assertRaisesRegex(ValueError, "count mismatch"):
                        run("split", 1, "--resume", *([] if flags else ["--muon"]))
                    extended = run("split", 2, "--resume", *flags)
                    for sc in extended["schedulers"]:
                        self.assertEqual(sc["_last_lr"], [lr * 0.1 for lr in sc["base_lrs"]])


if __name__ == "__main__":
    unittest.main()
