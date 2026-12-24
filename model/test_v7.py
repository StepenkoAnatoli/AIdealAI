import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    import train
except ModuleNotFoundError as exc:  # CI's standard-library step runs every test module
    if exc.name != "torch":
        raise
    raise unittest.SkipTest("v7 restart test requires torch") from exc


# train.py trains only an approved run (POLICY.md); these tests approve toy runs on a toy source
from test_policy_gate import approved_toy_run, write_records


class V7Tests(unittest.TestCase):
    def test_sft_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = write_records(root / "data.jsonl")

            def run(folder, *args):
                argv = ["train.py", "--out", str(root / folder), "--run", "test", "--corpus", str(data),
                        "--ctx", "8", "--dim", "16", "--layers", "1", "--vocab-size", "320",
                        "--steps", "1", *args]
                with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1):
                    train.main()

            with approved_toy_run(root, data, config=dict(steps=1)):
                run("base")
            flags = ["--finetune-from", str(root / "base/aidal-best.pt"),
                     "--tokenizer-from", str(root / "base"), "--lr", "3e-4", "--schedule-steps", "2"]
            data.write_text(data.read_text().replace("apples", "berries"))
            self.enterContext(approved_toy_run(root, data, tokenizer_from=root / "base",
                                               finetune_from=root / "base/aidal-best.pt", config=dict(steps=2, lr=3e-4)))
            run("sft", *flags)
            run("sft", *flags, "--resume")
            self.assertTrue((root / "sft/aidal-best.pt").exists())
            from generate import load, generate
            model, sp = load(root / "sft/aidal-best.pt")
            sample = generate(model, sp, "Example", 0)
            self.assertEqual(sample, generate(model, sp, "Example", 0))
            with self.assertRaisesRegex(ValueError, "configuration mismatch"):
                run("sft", *flags, "--resume", "--dim", "32")

    def test_sizes(self):
        with train.torch.device("meta"):
            for width, depth, expected in [(320, 8, 12575680), (512, 8, 30344704), (512, 12, 43980800)]:
                model = train.TinyLM(6000, width, depth, 8, 256)
                self.assertEqual(sum(p.numel() for p in model.parameters()), expected)

    def test_data_and_probes(self):
        import v7
        import json
        from corpus_split import split_records

        def accept(q, a):
            return v7.pair([dict(role="user", content=q), dict(role="assistant", content=a)])

        answer = "Example text for a data filter test."
        for q in v7.PROBES + ["What is your name?", "Describe GPT models.", "Describe Claude."]:
            self.assertIsNone(accept(q, answer))
        self.assertIsNone(accept("Tell me something.", "As an AI I cannot answer this."))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.jsonl"
            rows = [(v7.SHARDS[0], i, accept(f"How does test number {i} work?", answer)) for i in range(60)]
            with patch.object(v7, "oasst_pairs", return_value=[]), patch.object(v7, "fineweb_docs", return_value=[]):
                self.assertEqual(v7.write_records(path, rows + rows, "test"), 60)
            records = [json.loads(line) for line in path.read_text().splitlines()]
            self.assertEqual(len(records), 91)
            self.assertTrue(set(v7.CORE) <= {r["text"].splitlines()[0][6:] for r in v7.core()})
            _, val, _ = split_records(records)
            for r in records:
                if r["source"] == v7.SUBSET:
                    r["repeat"] = 3
            self.assertEqual(split_records(records)[1], val)
