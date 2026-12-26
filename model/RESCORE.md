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
2. Check out the exact commit the owner names in the handoff message
   (`git checkout <commit>`, on `main` or the branch the owner names), not just the branch's head. `rescore.sh` records it in `commit.txt`.
3. Install CPU PyTorch 2.8 and SentencePiece 0.2.1, the versions the runs used.
   The tests below need them:

   ```sh
   pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
   pip install sentencepiece==0.2.1 modal==1.7.1
   ```

4. From the repository root, confirm the checks pass. Each command must print
   `OK` or `null checks ok`:

   ```sh
   python3 -m unittest discover -s model -p 'test_*.py'
   python3 model/benchmark.py --null-check > /dev/null && \
   python3 model/benchmark_v2.py null-check > /dev/null && \
   python3 model/benchmark_v3.py null-check > /dev/null && echo "null checks ok"
   ```

5. On the machine that runs the re-scoring, the owner signs in to the Modal workspace with a token that expires:
   `python3 -m pip install modal==1.7.1`, then `modal token new --expires-in 6h`
   (as in `CLOUD.md`), and checks that the workspace's spend limit is $0. Only
   read access to these volumes is needed. Never write to them.

**This is evaluation only.** Do not train, fine-tune, merge, upload or publish
the checkpoints, and delete the downloaded copies when the results are sent.
v7-C, v8-A and v8-B are research baselines, not for distribution
([POLICY.md](../POLICY.md)).

**Before the operator starts, the owner records the checkpoints' hashes.** The
owner downloads the six files once (`modal volume get VOLUME FILE LOCAL`, as
`rescore.sh` does), runs `sha256sum` on them and sends the six lines with the
commit. After the run, the owner checks that each run's `files.sha256` holds
the same hashes: the checker proves the results come from the files in the
folder, and only this step proves those files are the owner's runs.

## Checkpoint locations

All three checkpoints are on Modal volumes in the owner's workspace.

| Run | What it is | Modal volume | Files on the volume | Downloaded to | Written by |
| --- | --- | --- | --- | --- | --- |
| v7-C (SFT) | From scratch: up to 24,000 steps of pre-training, then up to 1,500 of dialogue (early stopping; the run record is on the volume) | `aidal-v7-c` | `v7-c-sft/aidal-best.pt`, `v7-c-sft/tokenizer.model` | `model/build/checkpoints/v7-c-sft/` | `model/modal_v7.py` → `v7.py` |
| v8-A | v7-C + up to 1,500 steps of business and arithmetic data | `aidal-v8-a` | `v8-a/aidal-best.pt`, `v8-a/tokenizer.model` | `model/build/checkpoints/v8-a/` | `model/modal_v8.py` → `v8.py` |
| v8-B | v7-C + up to 1,500 steps of JSON tool calls | `aidal-v8-b` | `v8-b/aidal-best.pt`, `v8-b/tokenizer.model` | `model/build/checkpoints/v8-b/` | `model/modal_v8b.py` → `v8b.py` |

- **Same architecture for all three:** 12,575,680 parameters (320 wide, 8
  layers, 8 heads), context 256, a SentencePiece vocabulary of 6,000. The v2
  and v3 reports record the parameter count and context, and
  `rescore_check.py` checks those two.
- **Use `aidal-best.pt`, not `aidal.pt`.** `aidal.pt` is the latest weights,
  kept for resuming training.
- **Check the files exist** before running:

  ```sh
  modal volume ls aidal-v7-c v7-c-sft
  modal volume ls aidal-v8-a v8-a
  modal volume ls aidal-v8-b v8-b
  ```

  Each listing must include `aidal-best.pt` and `tokenizer.model`.
- **Other checkpoints are not part of this re-scoring.** Earlier runs (v2, v4,
  v5, v6) are recorded in `model/README.md` with Google Drive folders under
  `MyDrive/Aidal/`. Their presence was not checked from here.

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
- **Time:** only v1 was timed: an untrained model of the same size took 12
  minutes for v1 on 2 CPU cores. The rest is an estimate, not a run: about 30
  minutes per checkpoint for v1 and v2, and v3 adds about half of v2's strict-track
  work (96 items per language against 180), and the second decoding column
  (`p1.0/`) generates the English v2 strict and v3 items again, 276 replies
  more per checkpoint (an estimate of the extra time, not a run). v2 and v3 prompts are two to four
  times longer than v1's and generation re-reads the whole sequence for each
  token, so the estimate may be low. More cores are faster.

**If something goes wrong:**

| What you see | What to do |
| --- | --- |
| "does not match MANIFEST.json" or a null check fails | Stop. The checkout is not the commit the owner named; check it out again. Do not edit benchmark files |
| "install CPU torch…" or "install and authenticate the Modal CLI…" | Do step 3 or 5 of section 1 |
| A download is cut off | The script stops and leaves only a `.part` file. Run the same command again |
| The run is interrupted after the downloads (Ctrl-C, a closed terminal, a crash) | Run the same command with a new `OUT` folder (`OUT=model/build/rescore-YYYYMMDD-2`). Downloads are kept in `CKPT` and not repeated; the benchmarks start over. To see how far a run got, count the lines of `OUT/<run>/v1/replies.jsonl` (312 when v1 is done), then the v2 and v3 reply files |
| "torch 2.8.0 and sentencepiece 0.2.1 are needed" | Install exactly those versions (step 3): greedy replies are compared exactly, and other versions can differ on near ties |
| Null checks fail on Windows, or `set: pipefail: invalid option name` | The checkout converted line endings. The repository's `.gitattributes` turns that off for new clones; for an older clone, clone again with `git clone -c core.autocrlf=false` |
| "has grading keys from an earlier run" | That folder's grading sheets may already be with graders. Set `OUT=model/build/rescore-YYYYMMDD-2` and run again, then use that folder name below |
| A checkpoint fails to load (tokenizer hash) | Stop and report: the volume holds a tokenizer that does not belong to that checkpoint |
| Anything else after 3 attempts | Stop and report the command, the last 20 lines of output and the step |

## 3. Expected output

The script ends by printing a table with one row per run and language:

```text
run        lang  v3 pairs  v3 items  v2 dec. pairs  v2 numeric  v1 numeric  v1 written*  v3 pairs p1.0  v2 dec. p1.0
v7-c-sft   en        ?/48      ?/96           ?/40        ?/80        ?/80         ?/40           ?/48          ?/40
v7-c-sft   he        ?/48      ?/96           ?/40        ?/80        ?/80         ?/40
...                  (the same two rows for v8-a and v8-b)
```

The two `p1.0` columns are a **second decoding column**, declared on 23 December 2026
before any checkpoint was scored and approved by the owner with v9: the same English v2
strict and v3 items, decoded greedily with no repetition penalty (`bench_decode.py`). The
frozen columns decode with penalty 1.2, which pushes a reply away from the numbers and
the JSON it must copy. Read the two side by side; the frozen column stays the result of
record, and the second never replaces it.

`?` is the score. Any score is a valid result; none is expected in advance. Then
it prints the results folder. Check that the folder is complete:

```sh
python3 model/rescore_check.py model/build/rescore-YYYYMMDD --checkpoints model/build/checkpoints
```

It must print `rescore output complete: 3 runs; 141 of 3606 replies regenerated
from the checkpoints, all identical (seed S)`, with no `--seed` in it and nothing
after the closing bracket. Run it from the repository root of a clean checkout of
the commit in `commit.txt`: it refuses uncommitted or untracked files in `model/`,
and so does `rescore.sh`. Give `--checkpoints` the folder the script downloaded the
checkpoints to (torch and sentencepiece must be installed), and give `--runs`, if
at all, every run in the folder in `RUNS` order: the grading sheets are replayed in
that order. Other lines are not enough:
`rescore output complete except token counts and reply provenance` (no
`--checkpoints`), `rescore output complete except reply provenance`
(`--regenerate 0`), a line that says the seed was `chosen with --seed`, and a
line that ends `fixed sizes not checked (--params 0)`.

**What a pass proves.** A pass means something only from a clean checkout of a
commit the reader trusts, run by the reader. Re-scoring proves that each saved
score is the one the frozen scorer gives the saved reply. It does not prove that
the checkpoint wrote the reply. Regeneration does that: the two taught replies and, by default, 5
replies per reply file (45 per run, nine files, drawn by a random seed that the last line
prints) are generated again from the checkpoint, greedily as the benchmarks do,
and must be identical, stop reason included. A sample can miss made-up replies:
if a fraction f of one file's replies were made up, 5 draws miss all of them with
probability about (1 − f)⁵, for example 77% for f = 5% and 17% for f = 30%. The
other 1155 of each run's 1202 replies are not regenerated, which the last line shows.
The sample is evidence only if whoever made the results could not know the seed:
`--seed` repeats a draw, and a folder made for a known seed passes it every time,
so the last line says when the seed was given. For
proof of every reply, use `--regenerate all`; it takes about as long as the
generation in the run. Greedy decoding should give the same text for the same
code, checkpoint and tokenizer, but a different torch version or processor can
change a near tie. If a regenerated reply differs, run the check on the machine
and torch version that made the results before concluding anything.

It checks:
- the folder holds exactly the files `rescore.sh` writes (the tree below):
  nothing extra, such as a summary, another language's report or an empty
  folder, and no symbolic links, to files or folders, the results folder itself
  included, checked before any file is read. Hard links, permissions and
  timestamps are not checked: only what each file holds counts;
- every reply file holds each frozen benchmark item exactly once, as JSON lines
  (split on line feeds only, so a reply may contain any character). Each line
  has exactly the fields its benchmark writes, and the fields copied from the
  item (`split`, `family`, `lang`, `pair`, `variant`, `role`, `category`) are the
  frozen item's;
- numbers are compared as JSON, so `48.0` is not `48` and `false` is not `0`;
- each report has exactly the fields its benchmark writes. The benchmark name,
  manifest, code hashes, language and decoding settings must be what this
  checkout writes. `checkpoint` must be the path and hash of `aidal-best.pt` and
  the hash of `tokenizer.model` from `files.sha256`, with context 256 and
  12,575,680 parameters. With `--checkpoints` and regeneration, the size and
  context must also be those of the loaded checkpoint. `--params 0` skips only
  the 12,575,680; context 256 is always required (every real checkpoint uses
  it, so a stand-in with another context is rejected);
- `files.sha256` is exactly `sha256sum`'s two lines, for `aidal-best.pt` and
  `tokenizer.model` in one folder; `code.sha256` is exactly the two lines for
  `model/train.py` and `model/generate.py` in this checkout;
- `v1/taught.json` holds exactly the 2 taught prompts, each with only `q`,
  `reply` and `passed`;
- every reply line has its score fields (`passed`, `reason`, and `category`
  where the benchmark writes one; `category` and `flags` for free text);
- every saved score is re-computed: each reply is scored again by this
  checkout's frozen scorer and must have the same `passed`, `category` and
  `reason`; each free-text reply must have the flags the flag rules give it;
  each `truncated` flag must match its `prompt_tokens`; and every report's
  score sections (v1 `benchmark`, `eval_sha256`, `scorer_sha256`, `eval`,
  `seen` and `prompts_over_context`, v2 `strict`
  and `freetext`, v3 `numeric`) are rebuilt from the replies and must be
  identical. `v1.json` must equal `v1/report.json`;
- the report's `taught` line agrees with `v1/taught.json`'s pass marks. Only
  regeneration shows that the checkpoint wrote those replies;
- with `--checkpoints`, each run's `aidal-best.pt` and `tokenizer.model` must be
  in that folder (`CKPT/<run>/`), at the path `files.sha256` recorded (a
  relative path is taken from the repository root, where `rescore.sh` runs; a
  leading `./` or a doubled `/` from `CKPT=./x/` is fine), with the hash it
  recorded;
- with that tokenizer, every v1, v2 strict and v3 reply's
  `prompt_tokens` is its prompt's real token count, and `tokenizer.json` is
  exactly what `tokenizer_report.py` computes: all 9 numbers for each language,
  including the byte-fallback and unknown shares and the two reference-answer
  counts, and the vocabulary size (the tokenizer's own size);
- `tokenizer.json` has exactly the fields `tokenizer_report.py` writes, names the
  tokenizer path that `files.sha256` hashed (as `str(Path(...))` writes it), and
  has context 256, reply budget 80 and vocabulary 6,000. Without
  `--checkpoints`, the item counts, mean and maximum prompt tokens, tokens per
  character and prompts over context are checked only against the v1 replies'
  `prompt_tokens` (which could be changed with them), and the shares and the
  two reference-answer counts only for their range;
- each blind grading sheet has the columns `bench_v2_freetext.py` writes, is
  ungraded (no score, evidence, critical or failed checks), matches its
  private key row for row (case, run, reply hash), shows each case's frozen
  checks and red flags and each reply's own flags, and holds each run's 30
  free-text replies exactly once. The sheet and key are then written again
  from the runs' replies with the shuffle seed in `key.json`, and must be the
  same byte for byte, so the rows are in the shuffled order;
- each label sample has the sampler's columns, 60 different frozen items with
  their frozen question and answer, the last run's reply, and no labels yet.
  Both samplers use a fixed seed, so each sample is drawn again from the last
  run's replies and must be the same byte for byte: no item was picked by hand;
- each null-check file is exactly what this checkout's null check writes
  (every null, heuristic and reference entry), and the reference counts are
  the ones below.
Any score is a valid result: it checks that each score is the one the frozen
scorer gives the saved reply, not that it is high. Otherwise, it lists each
problem, including malformed files it could not read, and exits 1; send the
problems with the results.

```text
model/build/rescore-YYYYMMDD/
  commit.txt                 the commit the run used
  code.sha256                hashes of model/train.py and model/generate.py
  v1-null-check.json         v1: reference answers 240/240 and 72/72
  v2-null-check.json         v2: reference replies 160/160 and 20/20, per language
  v3-null-check.json         v3: reference answers 96/96, every null 0/48 pairs
  label-sample-en.csv        60 v2 replies for a person to label
  label-sample-v3-en.csv     60 v3 replies for a person to label
  grading-en/sheet.csv       90 free-text replies (30 per run), shuffled, blind
  grading-en/key.json        PRIVATE: which run wrote each reply
  grading-he/...             the same in Hebrew
  v7-c-sft/                  one folder per run, the same for v8-a and v8-b:
    files.sha256             hashes of aidal-best.pt and tokenizer.model
    tokenizer.json           tokens per prompt, by language
    v1.json, v1/             v1 report, taught.json and 312 replies (240 held out + 72 seen)
    v2/report-en.json        v2 report; checkpoint hash, 12,575,680 parameters, context 256
    v2/strict-en.replies.jsonl     180 replies, each with its score and reason
    v2/freetext-en.replies.jsonl   PRIVATE: 30 replies that would unblind the grading sheet
    v3/report-en.json        v3 report: pairs out of 48, items out of 96
    v3/numeric-en.replies.jsonl    96 replies, each with its score and reason
    ... and the same files with -he for Hebrew
    p1.0/v2/, p1.0/v3/       the second decoding column (penalty 1.0), English only: the
                             same report and reply files as v2/ strict and v3/
```

**Measured on a stand-in (2026-12-22, at commit 967d471, before round 4
changed the v3 scorer; the v3 stage was re-run at 0944aba with exit 0):** the
whole script ran for one run,
with a stand-in `modal` serving a tiny model (99,380 parameters). It finished
with exit 0 in 8 minutes 48 seconds on 2 CPU cores, and
the checker passed it; that was an earlier checker. (`--params 0` skips the fixed
sizes, 12,575,680 parameters and vocabulary 6,000, for the stand-in; the sizes of
the loaded checkpoint and its tokenizer are still compared. The latest stand-in
run, with the checker's exact last line, is in PR #19's comments.) The real checkpoints are about 126 times larger, so expect each run to
take much longer.

## 4. What to send back

From `model/build/rescore-YYYYMMDD/`, everything except weights:

- **Reports:** `*/v1.json`, `*/v2/report-{en,he}.json`, `*/v3/report-{en,he}.json`,
  `*/tokenizer.json`, `*/files.sha256`, `code.sha256`, `commit.txt` and the
  three `v*-null-check.json`.
- **Strict replies:** `*/v1/replies.jsonl`, `*/v2/strict-*.replies.jsonl` and
  `*/v3/numeric-*.replies.jsonl`, every one with its score and reason.
- **The second decoding column:** `*/p1.0/v2/` and `*/p1.0/v3/`, reports and replies.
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
a different folder, and are never included. Use a new branch, as the owner
prefers:

```sh
git add -f model/build/rescore-YYYYMMDD ':(exclude)model/build/rescore-YYYYMMDD/grading-*/key.json' ':(exclude)model/build/rescore-YYYYMMDD/*/v2/freetext-*.replies.jsonl'
```

**Grading sheets saved from a spreadsheet:**
- Graders can save `sheet.csv` from Excel or Google Sheets.
- If a spreadsheet changed a reply's text, `unblind` names the rows and stops.
  `unblind --allow-reply-changes` accepts them, after you have compared them
  with the replies file.
- The reports hold only the number of free-text replies, not their flags.

## 5. Reading the results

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
  - v2: `python3 model/human_labels.py v2 model/build/rescore-YYYYMMDD/label-sample-en.csv --lang en`
  - v3: `python3 model/bench_v3_labels.py measure --human model/build/rescore-YYYYMMDD/label-sample-v3-en.csv`

  The samples take the scorer's passes and fails in turn, so read
  `of_sampled_passes_wrong` (of the replies the scorer passed, how many a person
  marks not correct) and `of_sampled_fails_correct`. The output's
  `false_acceptance` and `false_rejection` are unweighted for that design and
  cannot be set beside the constructed sets' rates. A sheet saved by Excel as
  "CSV UTF-8" can be measured as it is.
