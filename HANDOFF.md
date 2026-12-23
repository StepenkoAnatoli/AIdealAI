# Aidal training handoff for Muse AI

Muse AI is the agent the owner hands runs to. It works separately from the sessions that
wrote this repository and shares none of their access, and nothing here grants any. The
checkpoints are only on the owner's Modal volumes and Drive: for re-scoring, the owner signs
in to the owner's workspace on the machine that runs it ([model/RESCORE.md](model/RESCORE.md)
step 5), and Muse AI uses only that read access.

**23 December 2026 · The v9 phase is approved by the owner ([POLICY.md](POLICY.md)); its data and each run still need the owner's approval. The order does not change: re-score first ([model/RESCORE.md](model/RESCORE.md), now with a second decoding column at penalty 1.0 beside the frozen one), then the control run v9-C, then the arms the re-scoring points to ([v9 design](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/v9-training-design.md)). Each run quotes the approval in `AIDAL_TRAINING_APPROVED` and in its record.**

**23 December 2026 · English first.** v9-C trains on English only; Hebrew is a later phase (owner's decision, [POLICY.md](POLICY.md)). Its candidate data, OASST2 without synthetic rows, ABCD, public-domain Gutenberg books, and the Taskmaster-1 and MultiWOZ 2.2 task dialogues the owner added, is `pending` in [`model/datasets.lock.json`](model/datasets.lock.json). `train.py` refuses a corpus the owner's run file does not name or whose sources the lock does not approve, and `v7.py`, `v8.py` and `v8b.py` no longer train (their data is barred). Build the corpus with `model/build_v9_english.py` and send the owner its counts and run file to approve; do not start v9-C before that. Train with `AIDAL_APPROVED_RUN=<run file> python3 model/train.py --run v9-C ...`: the name must be the run file's.

Current build (23 December 2026, after the owner added Taskmaster-1 and MultiWOZ 2.2; `pin --books 300 --seed 9` with the two clones at their pinned commits, then `build --exclude model/v9-english/excluded.json`, `check_v9_overlap.py` and `tokens`; lock sha256 `c1fa5913…`, corpus sha256 `babbc286…`; the counts and the overlap report are committed in [`model/v9-english/`](model/v9-english/), and the corpus itself is not committed. These numbers are the builder's own report from this session, where two rebuilds from the pinned files gave the same hash; no reviewer has reproduced them independently): 4,533 OASST2 pairs (prompts that open a conversation, replies ranked first, every condition recorded), 10,042 ABCD dialogues, 13,170 Taskmaster-1 dialogues (those where only one side speaks left out; one id that Taskmaster gives to six different dialogues is numbered #1 to #6, so every record has an id of its own, which the build now checks), 10,417 MultiWOZ 2.2 dialogues and 21,197 records from 300 Gutenberg books; 24 duplicate records were dropped. Each book's own record and the catalog are pinned by hash too, and the build checks every book's rules again on its pinned record. Of the books drawn, 6 were skipped: 2 not on the mirror, 1 not public domain in the US by its record, and 3 with a contributor whose death year their record does not give. 27.6 million words; 42.9 million tokens (OASST2 1.5 million, ABCD 2.4 million, Taskmaster-1 4.2 million, MultiWOZ 2.8 million, Gutenberg 32.0 million) under a 6,000-piece tokenizer trained on the corpus for counting only (sentencepiece 0.2.1, no shuffling, vocabulary sha256 `5363f3fa…`). That is 74.5% book prose and 22.1% task and customer-service dialogue. The overlap check read 9,428 benchmark texts, including the template modules. It found 5 OASST2 records asking evaluation questions ("What is the capital of France?" three times, "Why is the sky blue?", "How does photosynthesis work?") and 2 Taskmaster-1 dialogues with a short benchmark item as a whole line; all 7 are listed by ID in `excluded.json` and left out, and the check then found 0. That is zero matches under its exact rules (a whole benchmark text, an exact run of 13 words, or a short item as a whole line); it does not detect paraphrases, reworded sentences or a short item inside a longer one, so it is not proof of no contamination.

**22 December 2026 · Before any further training, re-score v7-C, v8-A and v8-B on CPU with `bash model/rescore.sh`; follow [model/RESCORE.md](model/RESCORE.md) step by step. Use benchmark v3 for numeric results and v2's decision and free-text tracks for the rest; v1 and v2 are frozen.**

**22 December 2026 · Do not train until the re-scoring results are in. The next training phase is designed ([research/v9-training-design.md](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/v9-training-design.md)); the owner approved it on 23 December.**

**21 December 2026 · GPU run complete: 5,000/5,000 steps on free Colab T4, final/best val 3.882, Drive persistence verified. See model/README.md.**

Work on a branch from `main` ([PR #17](https://github.com/StepenkoAnatoli/Aidal/pull/17) and [PR #19](https://github.com/StepenkoAnatoli/Aidal/pull/19) were merged on 23 December 2026). Check the live branch before editing. Leave merging to the owner. **23 December 2026:** training is gated on the owner's written approval ([POLICY.md](POLICY.md)); re-scoring needs no approval, since it trains nothing.

## Start here (current)

1. Re-score v7-C, v8-A and v8-B on CPU: follow [model/RESCORE.md](model/RESCORE.md) step by step, in a clean checkout, and check the folder with `model/rescore_check.py --checkpoints`.
2. Send the results folder and the checker's last line to the owner. Do not train, and do not change the model or its data: the next phase waits for these results.

Everything below this point is the handoff for the v2 GPU run, which finished on 21 December 2026. It is kept as history. **Do not follow its steps:** they launch a training run.

## Historical: the v2 GPU run handoff (done; do not follow)

This part described revision `78049fc496f0112bdc0e3c116ada228d5e18c4d4`.

### Goal and constraints

Train Aidal from scratch with its own weights and tokenizer. English first, Hebrew later. Do not substitute a pretrained base model or adapter. Use only free compute, commercially permitted data and appropriately licensed code. Record provenance and attribution in [the data manifest](model/DATA_MANIFEST.md). Keep credentials, private data, downloaded corpora and weights out of Git. Never request passwords or verification codes in chat.

### Steps (done)

1. Check for an existing active run and saved checkpoints before launching anything. Use one writer per run directory. [Open the prepared Colab notebook](https://colab.research.google.com/github/StepenkoAnatoli/Aidal/blob/78049fc496f0112bdc0e3c116ada228d5e18c4d4/model/Aidal.ipynb) or inspect [its source](model/Aidal.ipynb). The previous browser signed in and obtained a free Tesla T4 with 15 GB GPU memory. Do not assume that session, account access or GPU allocation transfers to Muse. Confirm a free runtime and verify CUDA availability and device name.
2. Resolve persistent storage first. Google Drive file access was approved, but the mount failed with `MessageError: Error: credential propagation was unsuccessful`. The cause is unconfirmed. Retry in an authenticated Colab session with the intended account. Avoid unrelated permissions. Verify a small write, read and cleanup in the run folder before committing GPU time. If mounting fails, arrange approved persistent storage before a long run.
3. The notebook uses `/content/drive/MyDrive/Aidal/v2-403935a1`, latest checkpoint `aidal.pt` and frozen corpus `corpus.records.jsonl`. Preserve the whole directory including tokenizer, metadata and split manifest. Check matching hashes before resuming. Use a new directory for changed data or incompatible experiments.
4. **The notebook checks out trainer commit `403935a1f410629eafed1dc1785a0418ed4aab34`.** If you change the trainer, update the notebook pin to the tested commit and launch the updated notebook. The historical Colab link above will continue running the old code.
5. Add a separate atomic best checkpoint and validation-based early stopping. Persist best loss, best step and patience state across restarts. Count scheduled evaluations consistently across interruptions. Keep latest for recovery and best for evaluation.
6. Run `python model/test_resume.py` with PyTorch and SentencePiece. Then smoke-test CUDA in a separate directory, including save, reload and an optimizer update. Confirm loss is finite, the step advances and checkpoint files persist. CPU equality does not establish GPU reproducibility.
7. Launch the full v2 run with a 5,000-step target. Verify actual data counts and sources before training. The notebook prepares OASST2, the SmolTalk smol-magpie-ultra subset, FineWeb-Edu and repository material. Confirm the first optimizer step and a durable checkpoint before reporting success. Monitor validation loss, throughput, GPU memory and remaining free runtime. On interruption rerun the notebook to continue from latest. The CLI `--steps` means additional steps, so use only the remaining budget and keep `--schedule-steps 5000` fixed.
8. Evaluate best and latest using [the evaluation guide](model/EVALUATION.md). Report commit, device, data hashes, steps, best and final validation losses, checkpoint locations, sample outputs and limitations. Improve dialogue balance, reasoning and end-of-answer behavior before scaling parameters. Expand licensed data and rerun comparable evaluations.

### Model and historical results

Aidal v2 uses about 12.58 million parameters, 8 transformer layers, width 320, context 256 and a 6,000-token SentencePiece vocabulary. The historical split contained 5,786,097 train and 319,590 validation tokens. These counts are reference values, not a guarantee for newly downloaded data.

The [historical run](general/MODEL-AB.md) reached validation loss 3.864 around step 4,400 and ended at 4.171 at step 5,000. Only the latest weights were retained. Investigate overfitting and schedule effects. Compare scores only with equivalent data, tokenizer and evaluation settings.

### Changes made on PR #19 for that run

- [Resume fix](https://github.com/StepenkoAnatoli/Aidal/commit/3762a1f516f0b539a1b42c1cf2de423181f36240) preserves the schedule horizon, restores optimizer and scheduler state in order, isolates validation and sampling randomness, and checks optimizer compatibility. Older checkpoints without schedule metadata require explicit migration. Historical equivalence cannot be guaranteed.
- [CPU regression test](model/test_resume.py) passed for AdamW and Muon with AdamW. On a small model, 112 continuous steps matched 37 + 68 + 7 steps exactly, including weights and optimizer state.
- [CUDA trainer](model/train.py) adds explicit `--device cuda`, GPU random-state recovery and rejection when CUDA is unavailable. CPU regression passed. At the time of this handoff, end-to-end CUDA training, Drive persistence and model quality were unverified; the run of 21 December 2026 later verified the first two (banner above).
