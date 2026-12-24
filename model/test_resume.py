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


# train.py trains only an approved run (POLICY.md); these tests approve toy runs on a toy source
from test_benchmark_fingerprints import fingerprint_file
from test_policy_gate import approved_toy_run, write_records


class ResumeTest(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            corpus = write_records(Path(tmp) / "text.jsonl")

            def run(name, steps, *extra):
                argv = ["train.py", "--out", tmp, "--run", "test", "--name", name, "--corpus", str(corpus),
                        "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320",
                        "--steps", str(steps), *extra]
                with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1):
                    train.main()
                return torch.load(Path(tmp) / (name + ".pt"), map_location="cpu", weights_only=True)

            for flags in ([], ["--muon"]):
                # each optimiser is its own training configuration, so its own run file (policy_gate.py)
                with self.subTest(flags=flags), approved_toy_run(
                        tmp, corpus, config=dict(steps=112, optimiser="muon+adamw" if flags else "adamw")):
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


    def test_the_seed_is_an_option_and_is_recorded(self):
        # Fable's ML review of afcceff: train.py hard-coded seed 7, so run-to-run noise could not be measured
        with tempfile.TemporaryDirectory() as tmp:
            corpus = write_records(Path(tmp) / "text.jsonl")

            def run(name, steps, *extra, seed=7):  # each seed is its own run file (policy_gate.py)
                argv = ["train.py", "--out", tmp, "--run", "test", "--name", name, "--corpus", str(corpus),
                        "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320",
                        "--steps", str(steps), *extra]
                with approved_toy_run(tmp, corpus, config=dict(seed=seed, steps=2)), patch.object(sys, "argv", argv), \
                        patch("train.os.cpu_count", return_value=1):
                    train.main()
                return torch.load(Path(tmp) / (name + ".pt"), map_location="cpu", weights_only=True)

            default, seven, one = run("default", 2), run("seven", 2, "--seed", "7"), run("one", 2, "--seed", "1", seed=1)
            self.assertEqual((default["seed"], seven["seed"], one["seed"]), (7, 7, 1))
            self.assertTrue(all(torch.equal(default["state"][k], seven["state"][k]) for k in default["state"]))
            self.assertFalse(all(torch.equal(default["state"][k], one["state"][k]) for k in default["state"]))
            with self.assertRaisesRegex(ValueError, "seed"):
                run("one", 1, "--resume", "--seed", "2", seed=1)
            self.assertEqual(run("one", 1, "--resume", "--seed", "1", seed=1)["seed"], 1)
            self.assertEqual(run("one", 1, "--resume", seed=1)["seed"], 1)  # a resume keeps the run's seed
            with self.assertRaises(SystemExit) as e:  # a seed the run file does not name
                run("two", 2, "--seed", "2", seed=1)
            self.assertIn("seed", str(e.exception))

    def test_best_checkpoint_and_early_stopping(self):
        with tempfile.TemporaryDirectory() as tmp:
            corpus = write_records(Path(tmp) / "text.jsonl")
            self.enterContext(approved_toy_run(tmp, corpus, config=dict(steps=300, patience=1, min_delta=10.0)))
            argv = ["train.py", "--out", tmp, "--run", "test", "--name", "early", "--corpus", str(corpus),
                    "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320",
                    "--steps", "300", "--schedule-steps", "300",
                    "--patience", "1", "--min-delta", "10"]
            with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1):
                train.main()
            latest = torch.load(Path(tmp) / "early.pt", map_location="cpu", weights_only=True)
            best = torch.load(Path(tmp) / "early-best.pt", map_location="cpu", weights_only=True)
            # Scheduled evals at steps 100 and 200; the second cannot improve by
            # min-delta 10, so patience 1 stops there instead of running to 300.
            self.assertEqual(latest["step"], 200)
            self.assertTrue(latest["early_stopped"])
            self.assertEqual(best["step"], latest["best_step"])
            self.assertEqual(best["val_loss"], latest["best_val_loss"])
            # Resuming an early-stopped run is a no-op, not more training.
            argv = ["train.py", "--out", tmp, "--run", "test", "--name", "early", "--corpus", str(corpus),
                    "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320",
                    "--steps", "100", "--resume"]
            with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1):
                train.main()
            again = torch.load(Path(tmp) / "early.pt", map_location="cpu", weights_only=True)
            self.assertEqual(again["step"], 200)

    def test_train_py_keeps_to_the_run_file_s_config_and_token_cap(self):
        # the v9-C decision on the gate (24 December 2026)
        with tempfile.TemporaryDirectory() as tmp:
            corpus = write_records(Path(tmp) / "text.jsonl")
            self.enterContext(approved_toy_run(tmp, corpus, config=dict(steps=2, mix="80/20"), token_cap=2 * 16 * 8))

            def run(name, *extra):
                argv = ["train.py", "--out", tmp, "--run", "test", "--name", name, "--corpus", str(corpus),
                        "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320", "--steps", "2",
                        "--mix", "80/20", *extra]
                with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1):
                    train.main()

            run("capped")
            self.assertEqual(torch.load(Path(tmp) / "capped.pt", map_location="cpu", weights_only=True)["step"], 2)
            with self.assertRaises(SystemExit) as e:  # one step more than 2 x batch 16 x ctx 8 tokens
                run("capped", "--resume", "--steps", "1")
            self.assertIn("token cap", str(e.exception))
            self.assertEqual(torch.load(Path(tmp) / "capped.pt", map_location="cpu", weights_only=True)["step"], 2)
            for name, extra, field in (("lr", ["--lr", "0.003"], "lr"), ("mix", ["--mix", "60/40"], "mix"),
                                       ("ctx", ["--ctx", "4"], "sequence_length"), ("muon", ["--muon"], "optimiser"),
                                       ("steps", ["--schedule-steps", "3"], "steps"),
                                       ("patience", ["--patience", "3"], "patience"),
                                       ("min_delta", ["--min-delta", "0.01"], "min_delta"),
                                       ("split", ["--parent-split", str(corpus)], "parent split")):
                with self.subTest(field=field), self.assertRaises(SystemExit) as e:
                    run(name, *extra)
                self.assertIn(field, str(e.exception))
                self.assertFalse((Path(tmp) / f"{name}.pt").exists())

    def test_train_py_refuses_a_corpus_replaced_after_the_gate_checked_it(self):
        # break test of d7ba0a9 (H8): require_approved_data hashed the corpus, then prepare() read the path again,
        # so a file replaced in between was trained on unchecked
        import os
        import policy_gate
        with tempfile.TemporaryDirectory() as tmp:
            corpus = write_records(Path(tmp) / "text.jsonl")
            other = write_records(Path(tmp) / "other.jsonl", source="unapproved:source")
            self.enterContext(approved_toy_run(tmp, corpus, config=dict(steps=1), token_cap=10 ** 6))
            real = policy_gate.require_approved_data

            def gate_then_swap(*a, **k):
                got = real(*a, **k)
                os.replace(other, corpus)  # replaced after the check
                return got

            argv = ["train.py", "--out", tmp, "--run", "test", "--name", "swap", "--corpus", str(corpus), "--ctx", "8",
                    "--layers", "1", "--dim", "16", "--vocab-size", "320", "--steps", "1"]
            with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1), \
                    patch.object(train.policy_gate, "require_approved_data", gate_then_swap), \
                    self.assertRaises(SystemExit) as e:
                train.main()
            self.assertIn("not the one the run file names", str(e.exception))
            self.assertFalse((Path(tmp) / "swap.pt").exists())

    def test_train_py_refuses_a_parent_tokenizer_or_split_replaced_after_the_gate_checked_it(self):
        # Fable review of dbc6821 (security, 3): the gate hashed --finetune-from, --tokenizer-from and
        # --parent-split, then train.py read the paths again, so a file replaced in between was used unchecked
        import os
        import policy_gate
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            corpus = write_records(tmp / "text.jsonl")
            first = tmp / "first"
            with approved_toy_run(tmp, corpus, config=dict(steps=1), token_cap=10 ** 6):
                argv = ["train.py", "--out", str(first), "--run", "test", "--name", "parent", "--corpus", str(corpus),
                        "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320", "--steps", "1"]
                with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1):
                    train.main()
            parent, tok, split = first / "parent.pt", first / "tokenizer.model", first / "split-manifest.json"
            other_parent = tmp / "other.pt"
            ckpt = torch.load(parent, map_location="cpu", weights_only=True)
            ckpt["step"] = 999
            torch.save(ckpt, other_parent)
            other_tok = tmp / "other.model"
            other_tok.write_bytes(tok.read_bytes() + b"\0")
            other_split = tmp / "other-split.json"
            other_split.write_text(split.read_text(encoding="utf-8") + "\n", encoding="utf-8")  # same split, other bytes
            originals = {p: p.read_bytes() for p in (parent, tok, split)}
            for name, target, swap, word in (("parent", parent, other_parent, "parent checkpoint"),
                                             ("tokenizer", tok, other_tok, "tokenizer"),
                                             ("split", split, other_split, "parent split")):
                for p, data in originals.items():
                    p.write_bytes(data)
                out = tmp / f"ft-{name}"
                with self.subTest(name), approved_toy_run(tmp, corpus, config=dict(steps=1), token_cap=10 ** 6,
                                                          tokenizer_from=str(first), finetune_from=str(parent),
                                                          parent_split=str(split)):
                    real = policy_gate.require_approved_data

                    def gate_then_swap(*a, **k):
                        got = real(*a, **k)
                        target.write_bytes(swap.read_bytes())  # replaced after the check
                        return got

                    argv = ["train.py", "--out", str(out), "--run", "test", "--name", "ft", "--corpus", str(corpus),
                            "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320", "--steps", "1",
                            "--tokenizer-from", str(first), "--finetune-from", str(parent), "--parent-split", str(split)]
                    with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1), \
                            patch.object(train.policy_gate, "require_approved_data", gate_then_swap), \
                            self.assertRaises(SystemExit) as e:
                        train.main()
                    self.assertIn(word, str(e.exception))
                    self.assertFalse((out / "ft.pt").exists())
            for p, data in originals.items():  # the control: unchanged, the fine-tune runs
                p.write_bytes(data)
            with approved_toy_run(tmp, corpus, config=dict(steps=1), token_cap=10 ** 6, tokenizer_from=str(first),
                                  finetune_from=str(parent), parent_split=str(split)):
                argv = ["train.py", "--out", str(tmp / "ft-ok"), "--run", "test", "--name", "ft", "--corpus", str(corpus),
                        "--ctx", "8", "--layers", "1", "--dim", "16", "--vocab-size", "320", "--steps", "1",
                        "--tokenizer-from", str(first), "--finetune-from", str(parent), "--parent-split", str(split)]
                with patch.object(sys, "argv", argv), patch("train.os.cpu_count", return_value=1):
                    train.main()
            self.assertTrue((tmp / "ft-ok" / "ft.pt").exists())


if __name__ == "__main__":
    unittest.main()


class CudaRngTests(unittest.TestCase):
    """GPT's review of 31921d5: a CUDA checkpoint without its CUDA random state resumed on CUDA anyway,
    so the run went on from a different random stream with no message."""

    def test_a_cuda_checkpoint_resumed_on_cuda_needs_its_cuda_state(self):
        try:
            import train
        except ImportError:
            self.skipTest("torch is not installed")
        state = object()
        self.assertIs(train.cuda_rng_to_restore({"device": "cuda", "cuda_rng": state}, "cuda"), state)
        with self.assertRaisesRegex(ValueError, "CUDA random state"):
            train.cuda_rng_to_restore({"device": "cuda"}, "cuda")
        with self.assertRaisesRegex(ValueError, "CUDA random state"):
            train.cuda_rng_to_restore({"device": "cuda", "cuda_rng": None}, "cuda")
        # nothing to restore: a CPU checkpoint, or a CUDA one resumed on the CPU (train.py warns about the device)
        self.assertIsNone(train.cuda_rng_to_restore({"device": "cpu"}, "cuda"))
        self.assertIsNone(train.cuda_rng_to_restore({}, "cuda"))
        self.assertIsNone(train.cuda_rng_to_restore({"device": "cuda"}, "cpu"))

    def test_resume_refuses_a_checkpoint_another_run_made(self):
        # GPT's review of 27eb5a4: --resume loaded <out>/<name>.pt without tying it to the approved run, so
        # weights from anywhere, with matching corpus and tokenizer hashes, could continue under a fresh approval
        with tempfile.TemporaryDirectory() as tmp:
            corpus = write_records(Path(tmp) / "text.jsonl")
            argv = lambda run, *extra: ["train.py", "--out", tmp, "--run", run, "--corpus", str(corpus), "--ctx", "8",
                                        "--layers", "1", "--dim", "16", "--vocab-size", "320", "--steps", "2", *extra]
            with approved_toy_run(tmp, corpus, config=dict(steps=2)), patch.object(sys, "argv", argv("test")), \
                    patch("train.os.cpu_count", return_value=1):
                train.main()
            saved = torch.load(Path(tmp) / "aidal.pt", map_location="cpu", weights_only=True)
            self.assertEqual(saved["run"], "test")
            # GPT's review of 783475b: the data credits must go with the model, so they go in every checkpoint
            notice = (Path(train.__file__).with_name("DATA_NOTICE.md")).read_text(encoding="utf-8")
            self.assertEqual(saved["data_notice"], notice)
            self.assertEqual((Path(tmp) / "DATA_NOTICE.md").read_text(encoding="utf-8"), notice)
            with approved_toy_run(tmp, corpus, approval="test only: a second toy run", run="other",
                                  config=dict(steps=2)), \
                    patch.object(sys, "argv", argv("other", "--resume")), patch("train.os.cpu_count", return_value=1), \
                    self.assertRaises(SystemExit) as e:
                train.main()
            self.assertIn("checkpoint", str(e.exception))
            with approved_toy_run(tmp, corpus, config=dict(steps=2)), \
                    patch.object(sys, "argv", argv("test", "--resume", "--steps", "3")), \
                    patch("train.os.cpu_count", return_value=1):
                train.main()  # the run that made it resumes it
            # --steps on a resume adds steps: 2 + 3
            self.assertEqual(torch.load(Path(tmp) / "aidal.pt", map_location="cpu", weights_only=True)["step"], 5)

    def test_train_py_refuses_barred_data_even_with_the_approval_set(self):
        # Fable's review of #29 (M2): with the approval set, the core dialogues trained; against the
        # repository's own lock, their run file approved, train.py now stops before reading them
        import json
        import os
        import policy_gate
        with tempfile.TemporaryDirectory() as tmp:
            corpus = write_records(Path(tmp) / "corpus.records.jsonl", source="project:handwritten-dialogue")
            approval = 'owner, 23 December 2026: "Approve v9 training."'
            run_path = Path(tmp) / "approved-run.json"
            config = policy_gate.training_config(seed=7, sequence_length=256, optimiser="adamw", lr=1.5e-3, batch=16,
                                                 patience=10, min_delta=0.0, device="cpu",
                                                 steps=1, mix=None)
            fingerprints = fingerprint_file(tmp)
            plan = policy_gate.run_plan("v9-C", corpus, config=config, token_cap=4096, benchmark_fingerprints=fingerprints)
            approval += f" plan_sha256 {policy_gate.plan_sha256(plan)}"
            run_path.write_text(json.dumps(policy_gate.run_file("v9-C", approval, corpus, config=config,
                                                                token_cap=4096,
                                                                benchmark_fingerprints=fingerprints)),
                                encoding="utf-8")
            argv = ["train.py", "--out", tmp, "--run", "v9-C", "--corpus", str(corpus), "--steps", "1"]
            with patch.dict(os.environ, {"AIDAL_TRAINING_APPROVED": approval, "AIDAL_APPROVED_RUN": str(run_path)}), \
                    patch.object(sys, "argv", argv), self.assertRaises(SystemExit) as e:
                train.main()
            self.assertIn("project:handwritten-dialogue", str(e.exception))
            self.assertFalse((Path(tmp) / "split-manifest.json").exists())  # stopped before reading the corpus

    def test_train_py_refuses_without_the_owners_approval(self):
        import os
        try:
            import train
        except ImportError:
            self.skipTest("torch is not installed")
        with patch.dict(os.environ, {}, clear=True), patch.object(sys, "argv", ["train.py", "--steps", "1"]):
            with self.assertRaisesRegex(SystemExit, "POLICY.md"):
                train.main()

