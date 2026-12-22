# Re-scoring v7-C, v8-A and v8-B (final handoff for Muse AI)

**Goal:** score the three existing checkpoints with their own tokenizers on
benchmarks v1, v2 and v3, **before any further GPU training**.

- **Benchmarks:**
  - **v1** is frozen and kept for history.
  - **v2** is frozen. Its decision and free-text tracks are current.
  - **v3** is the numeric track.
- **What runs:** everything runs on CPU. Nothing is trained, and no Modal
  container or GPU is started. The script only downloads files with
  `modal volume get`.

## 1. Before you start (checklist)

1. You need Python 3.11 to 3.13, Node 24, Git and Bash. Node runs part of the
   tests. torch 2.8.0 has wheels for Python 3.9 to 3.13 only, on PyPI and on the
   CPU index, so Python 3.14 will not work.
2. Check out the head of PR #19 (branch `research/model-ab`).
3. Install CPU PyTorch 2.8 and SentencePiece 0.2.1, the versions the runs used.
   The tests below need them:

   ```sh
   pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
   pip install sentencepiece==0.2.1 modal
   ```

4. From the repository root, confirm the checks pass. Each command must print
   `OK` or `null checks ok`:

   ```sh
   python3 -m unittest discover -s model -p 'test_*.py'
   python3 model/benchmark.py --null-check > /dev/null && \
   python3 model/benchmark_v2.py null-check > /dev/null && \
   python3 model/benchmark_v3.py null-check > /dev/null && echo "null checks ok"
   ```

5. Authenticate the Modal CLI to the owner's workspace (`modal token new`). Only
   read access to these volumes is needed:

   | Run | Volume | Files |
   | --- | --- | --- |
   | v7-C (SFT) | `aidal-v7-c` | `v7-c-sft/aidal-best.pt`, `v7-c-sft/tokenizer.model` |
   | v8-A | `aidal-v8-a` | `v8-a/aidal-best.pt`, `v8-a/tokenizer.model` |
   | v8-B | `aidal-v8-b` | `v8-b/aidal-best.pt`, `v8-b/tokenizer.model` |

   Check they exist with `modal volume ls aidal-v8-b v8-b`. Never write to these
   volumes.

## 2. Run

```sh
bash model/rescore.sh
```

- **Order of work:**
  1. The script stops at once if a frozen benchmark file no longer matches its
     recorded hash (the three null checks run first).
  2. It downloads each checkpoint and tokenizer into `model/build/checkpoints/`,
     which Git ignores, so weights cannot be committed by accident.
  3. For each run, it records SHA-256 hashes, then runs the tokenizer report and
     benchmarks v1, v2 and v3, in English and Hebrew.
  4. At the end it prints a summary table.
- **Tokenizer check:** `generate.load` refuses a checkpoint whose recorded
  tokenizer hash differs from the tokenizer beside it.
- **Time:** about 30 minutes per checkpoint on 2 CPU cores for v1 and v2. An
  untrained model of the same size took 12 minutes for v1. v3 adds about half
  of v2's strict-track work (96 items per language against 180), an estimate
  from item counts, not timed. More cores are faster.

**If something goes wrong:**

| What you see | What to do |
| --- | --- |
| "does not match MANIFEST.json" or a null check fails | Stop. The checkout is not the reviewed head; check out the PR #19 head again. Do not edit benchmark files |
| "install CPU torch…" or "install and authenticate the Modal CLI…" | Do step 1.2 or 1.3 |
| A download is cut off | The script stops and leaves only a `.part` file. Run the same command again |
| "has grading keys from an earlier run" | That folder's grading sheets may already be with graders. Set `OUT=model/build/rescore-YYYYMMDD-2` and run again, then use that folder name below |
| A checkpoint fails to load (tokenizer hash) | Stop and report: the volume holds a tokenizer that does not belong to that checkpoint |
| Anything else after 3 attempts | Stop and report the command, the last 20 lines of output and the step |

## 3. What to send back

From `model/build/rescore-YYYYMMDD/`, everything except weights:

- **Reports:** `*/v1.json`, `*/v2/report-{en,he}.json`, `*/v3/report-{en,he}.json`,
  `*/tokenizer.json`, `*/files.sha256`, `code.sha256`, `commit.txt` and the
  three `v*-null-check.json`.
- **Strict replies:** `*/v1/replies.jsonl`, `*/v2/strict-*.replies.jsonl` and
  `*/v3/numeric-*.replies.jsonl`, every one with its score and reason.
- **Grading sheets:** `grading-en/sheet.csv` and `grading-he/sheet.csv`, the blind
  free-text sheets, for the graders.
- **Label samples:** `label-sample-en.csv` (v2) and `label-sample-v3-en.csv` (v3):
  60 real replies each, for a person to label, to measure scorer error on real
  output.

**Keep two kinds of file private until grading is finished:**
- `grading-*/key.json`, which says which checkpoint wrote each reply.
- `*/v2/freetext-*.replies.jsonl`, the same replies by checkpoint, which
  unblind the sheet by matching text.

Send them to the owner only, not to graders and not to Git. After the grades are
in, run `python model/bench_v2_freetext.py unblind` and commit them then.

`model/build/` is ignored by Git, so add the results explicitly. The command
below leaves out the private files. The weights are in `model/build/checkpoints/`,
a different folder, and are never included. Use a new branch or PR #19, as the
owner prefers:

```sh
git add -f model/build/rescore-YYYYMMDD ':(exclude)model/build/rescore-YYYYMMDD/grading-*/key.json' ':(exclude)model/build/rescore-YYYYMMDD/*/v2/freetext-*.replies.jsonl'
```

**Grading sheets saved from a spreadsheet:**
- Graders can save `sheet.csv` from Excel or Google Sheets.
- If a spreadsheet changed a reply's text, `unblind` names the rows and stops.
  `unblind --allow-reply-changes` accepts them, after you have compared them
  with the replies file.
- The reports hold only the number of free-text replies, not their flags.

## 4. Reading the results

- **Headlines:** v3 numeric pairs and v2 decision pairs. Report both languages
  separately.
- **v1, v2 and v3 are different benchmarks.** Do not compare their numbers, and
  do not read a change between them as model improvement.
- **v1 and v2 numeric have a shortcut floor.** "Larger minus smaller", which
  ignores the wording, passes 34 of their 80 held-out numeric items. In v3 no
  such rule scores a single pair (`v3-null-check.json`).
- **Expect Hebrew near zero.** The shared tokenizer was trained on
  English-filtered text, and most Hebrew prompts do not fit the 256-token context
  (`tokenizer.json`; `strict_prompts_over_context` in v2 reports and
  `prompts_over_context` in v3 reports).
- **Strict tracks need JSON.** None of these checkpoints was trained on v2's or
  v3's formats, so low strict scores are expected. v8-B was trained on tool calls
  and may pass some numeric items that way. v3 accepts a tool call only if it
  computes the answer by a correct method.
- **Free text has no automatic score.** People grade `sheet.csv` blind with the
  rubric in `model/EVALUATION.md`, then run
  `python3 model/bench_v2_freetext.py unblind DIR --lang en`.
- **Scorer error on real replies:** after a person fills in the `label` column,
  run:
  - v2: `python3 model/bench_v2_labels.py measure --human model/build/rescore-YYYYMMDD/label-sample-en.csv --lang en`
  - v3: `python3 model/bench_v3_labels.py measure --human model/build/rescore-YYYYMMDD/label-sample-v3-en.csv`
