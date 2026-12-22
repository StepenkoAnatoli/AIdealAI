# Re-scoring v7-C, v8-A and v8-B (for Muse AI)

Goal: score the three existing checkpoints with their own tokenizers on
benchmark v1 (frozen, for history) and benchmark v2, **before any further GPU
training**. Everything runs on CPU. Nothing is trained, and no Modal container or
GPU is started: the script only downloads files with `modal volume get`.

## Before you start

1. Check out the head of PR #19 (branch `research/model-ab`) and confirm the
   checks pass:

   ```sh
   python3 -m unittest discover -s model -p 'test_*.py'
   python3 model/benchmark_v2.py null-check > /dev/null && echo ok
   ```

2. Install CPU PyTorch 2.8 and SentencePiece 0.2.1, the versions the runs used:

   ```sh
   pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
   pip install sentencepiece==0.2.1 modal
   ```

3. Authenticate the Modal CLI to the owner's workspace (`modal token new`). Only
   read access to these volumes is needed:

   | Run | Volume | Files |
   | --- | --- | --- |
   | v7-C (SFT) | `aidal-v7-c` | `v7-c-sft/aidal-best.pt`, `v7-c-sft/tokenizer.model` |
   | v8-A | `aidal-v8-a` | `v8-a/aidal-best.pt`, `v8-a/tokenizer.model` |
   | v8-B | `aidal-v8-b` | `v8-b/aidal-best.pt`, `v8-b/tokenizer.model` |

   Check they exist with `modal volume ls aidal-v8-b v8-b`. Never write to these
   volumes.

## Run

```sh
bash model/rescore.sh
```

It downloads each checkpoint and tokenizer into `model/build/checkpoints/`, which
Git ignores, so weights cannot be committed by accident. For each run it records SHA-256
hashes, then runs the tokenizer report, benchmark v1 and benchmark v2, both tracks
and both languages. At the end it prints a summary table. `generate.load` refuses
a checkpoint whose recorded tokenizer hash differs from the tokenizer beside it.

Expected time on 2 CPU cores: about 30 minutes per checkpoint (an untrained
model of the same size took 12 minutes for v1; v2 has more items and longer
free-text replies). More cores are faster.

## What to send back

From `model/build/rescore-YYYYMMDD/`, everything except weights:

- `*/v1.json`, `*/v2/report-en.json`, `*/v2/report-he.json`,
  `*/tokenizer.json`, `*/files.sha256` and `commit.txt`
- `*/v1/replies.jsonl` and `*/v2/*.replies.jsonl`: every reply with its score
  and reason
- `grading-en/` and `grading-he/`: free-text grading sheets (`sheet.csv`) and
  their keys (`key.json`). Give graders only `sheet.csv`.
- `label-sample-en.csv`: 60 real strict replies for a person to label, to
  measure scorer error on real output

`model/build/` is ignored by Git, so add the results folder explicitly, for example
`git add -f model/build/rescore-YYYYMMDD` (the weights are in `model/build/checkpoints/`, a
different folder, and are not included), on a new branch or on PR #19 as the owner prefers.

## Reading the results

- **v1 and v2 are different benchmarks.** Do not compare their numbers, and do
  not read a change between them as model improvement.
- **English and Hebrew are separate.** Expect Hebrew near zero: the shared
  tokenizer was trained on English-filtered text, and most Hebrew prompts do not
  fit the 256-token context (`tokenizer.json`; `prompts_over_context` in the v2
  reports).
- **v2 strict needs JSON.** None of these checkpoints was trained on v2's answer
  or decision format, so low v2 strict scores are expected. v8-B was trained on
  tool calls and may pass some numeric items that way.
- **Free text has no automatic score.** People grade `sheet.csv` blind with the
  rubric in `model/EVALUATION.md`, then run
  `python3 model/bench_v2_freetext.py unblind DIR --lang en`.
- **Scorer error:** after a person fills in the `label` column of
  `label-sample-en.csv`, run
  `python3 model/bench_v2_labels.py measure --human label-sample-en.csv --lang en`.
