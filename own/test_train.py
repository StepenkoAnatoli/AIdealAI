"""own/train.py saves model.pt by writing a temporary file and renaming it. Fable's security review of
05cd184: it saved straight over the committed model.pt, so a cut-off save broke it. Run with
python3 -m unittest discover -s own (needs torch)."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    import torch
    import train
except ModuleNotFoundError as exc:
    raise unittest.SkipTest("needs torch") from exc


class SaveTests(unittest.TestCase):
    def test_a_cut_off_save_leaves_the_old_model_whole(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.pt"
            path.write_bytes(b"old model")

            def cut_off(obj, where):
                Path(where).write_bytes(b"half")
                raise OSError("disk full")
            with patch.object(train.torch, "save", cut_off), self.assertRaises(OSError):
                train.save({"x": 1}, path)
            self.assertEqual(path.read_bytes(), b"old model")
            train.save({"x": 1}, path)
            self.assertEqual(torch.load(path, weights_only=True), {"x": 1})
            self.assertFalse(path.with_name("model.pt.part").exists())


if __name__ == "__main__":
    unittest.main()
