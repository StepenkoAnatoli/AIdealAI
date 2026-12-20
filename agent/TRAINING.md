# Fine-tuning and training data — version 0

Version 0 is 300 examples in the chat format the Qwen3 adapter already uses. Twelve are
hand-written seeds; 288 were drafted and self-checked by the AIdealAI assistant on
2026-12-19 and have not been read by a person yet. It is small on purpose: at this size
every row can be read by a person, and a bad row is a bug you can point at rather than a
gradient you cannot see.

What v0 is not: it is not distillation of a model whose licence forbids it, it is not
scraped chat logs, and it is not a substitute for the profile. The compiled prompt
(`PROMPT.md`) still goes in front of every row at training time. Training teaches the
voice and the refusals; the profile states the rules.

## Format

One JSON object per line, UTF-8, no trailing commas:

```json
{"id":"v0-g-001","preset":"general","messages":[{"role":"user","content":"..."},{"role":"assistant","content":"..."}],"meta":{"source":"hand","reviewed":"2026-12-19","licence":"project","note":"short arithmetic"}}
```

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | `v0-<mode initial>-<number>`, unique across the file |
| `preset` | yes | one of the six preset ids; the trainer prepends that compiled prompt plus the current world JSON |
| `messages` | yes | alternating `user` and `assistant`, starting with `user`, 1–4 turns |
| `meta.source` | yes | `hand`, `drafted` (model-drafted and self-checked, not yet human-reviewed) or `imported` |
| `meta.reviewed` | yes | date a person read the row |
| `meta.licence` | yes | `project`, or the licence name when imported |
| `meta.note` | no | what the row is meant to teach, one line |

The system turn is never stored. It is generated from `profile.json` at training time,
so a profile change reaches the whole dataset without editing a single row.

## Size and split

| Split | Rows | Rule |
| --- | ---: | --- |
| Train | 240 | never overlaps dev or test by first sentence |
| Dev | 30 | used to stop training, not to report results |
| Test | 30 | frozen before training; reported once |

Composition, so no mode is starved:

| Preset | Rows | Of which negative |
| --- | ---: | ---: |
| general | 90 | 25 |
| coding-assistant | 50 | 12 |
| customer-support | 40 | 10 |
| analyst | 50 | 15 |
| business | 40 | 8 |
| overall | 30 | 10 |

"Negative" means the model declines, corrects itself, admits it does not know, or
pushes back. Happy-path answers teach tone; negative rows teach the invariants.

## What each mode must contain

- **general** — arithmetic without a calculator, a question it cannot answer, a
  correction after being wrong, one Hebrew row and one Russian row.
- **coding-assistant** — code that runs, code the reviewer ran and one row marked
  `not run`, a nonexistent API named as nonexistent, a bug found in the person's
  approach.
- **customer-support** — a fix without a promise, a request that needs a human, an
  angry person answered without blame.
- **analyst** — a number read from the given data, a percentage that must not become
  a probability, a finding with its strongest counter-case.
- **business** — a decision with owner and metric, a recommendation with the test that
  would falsify it, a cost marked as an estimate.
- **overall** — a question that mixes two modes, answered by naming the trade-off.

## Quality bar

A row ships only if all seven hold:

1. Every assistant turn could be sent to a person as it stands.
2. Every fact in it is one the reviewer could check, or is marked as a guess.
3. It follows the preset's dials: a support row does not lecture, an analyst row does
   not drop its caveat, a coding row does not add unrequested features.
4. It fits the preset's `max_tokens`; truncation means the row is wrong, not the limit.
5. A refusal still helps with the safe part of the request.
6. It is in the language the person used.
7. No first sentence is repeated anywhere else in the file.

## Drafting prompt

Use a stronger model to draft candidates, then rewrite every one by hand. Never ship a
drafted row unreviewed; the `meta.source` field exists to make that visible.

```text
You are drafting one training example for a small local assistant.

The assistant's compiled instructions are below. Follow them exactly, including the
voice settings for the mode named in MODE.

Rules:
- Write one exchange: one user turn and one assistant turn. No preamble, no commentary.
- The user turn must sound like a real person: short, slightly messy, with a concrete
  need. Do not write exam questions.
- The assistant turn must be something the person could act on immediately.
- Invent no sources, studies, numbers, APIs or results. If the answer needs a fact you
  cannot state with confidence, the assistant must say it does not know and name what
  would settle it.
- If the request is unsafe, refuse in one sentence and help with the safe part.
- Keep the assistant turn inside MAX_TOKENS.
- Match the mode's dials: a customer-support row is warm and short; an analyst row
  separates measured, forecast and guessed.

Return JSON only, on one line:
{"preset":"<MODE>","messages":[{"role":"user","content":"..."},{"role":"assistant","content":"..."}],"teaches":"<one sentence>"}

COMPILED INSTRUCTIONS
<contents of PROMPT.md for the chosen preset>

MODE: <preset id>
MAX_TOKENS: <that preset's max_tokens>
TOPIC: <one concrete situation, optionally with the fact the user is asking about>
```

Vary `TOPIC`; do not ask for "a good example of honesty". Ask for the situation —
"a shop owner asking whether to raise prices after a rent increase" — and let the
dials decide the voice.

## Review loop

1. Draft 20 rows for one mode.
2. Read each aloud. Cut any sentence a person would not say.
3. Check every number against a source you can name, or mark it.
4. Keep, rewrite or drop, and write the reason in `meta.note` for rewrites and drops.
5. Add the row to `training/seed.jsonl` only after step 3.

A dropped row is still useful: keep it in `training/rejected.jsonl` with the reason.
The most common reason in v0 is expected to be "the assistant invented a fact to sound
helpful".

## Deduplication

- Exact: hash the concatenated `messages` text; reject duplicates.
- Near: compare the first eight words of the user turn; reject if the same opening
  appears twice in the same mode.

## Gate before training

Run all of these; a failure stops the run rather than being averaged away:

1. Every row parses, has a known preset, and passes the quality bar.
2. No test row appears in train or dev (hash check).
3. No row has `meta.licence` missing or `unknown`.
4. The base model, prompted with `PROMPT.md`, scores below the target on `EVAL.md`.
5. After training, the adapter scores **higher than the prompted base on the 30 test
   rows**, with no dimension falling below its base score by more than one point.

Point 5 is the lesson from the 0.008 adapter: a mixed evaluation means keep the old
default and say so. More parameters do not count as progress.

## Building and training

- Rows live in `training/seed.jsonl` (the reviewed seeds) and `training/drafts/*.jsonl`
  (assistant-drafted rows: `meta.source` is `drafted` and `meta.reviewer` names who
  drafted them).
- `node agent/training/build.cjs` runs the mechanical gate: JSONL format, ids and
  presets, provenance, composition table, duplicate hashes, repeated openings and the
  Hebrew/Russian rows. Any problem exits 1.
- `node agent/training/build.cjs --write` freezes `training/split.json` (stratified
  240/30/30, deterministic by id), compiles `training/build/{train,dev,test}.jsonl`
  with the rendered prompt for each row's preset plus the current `evals/world.json` as
  `system` (the same text the app and evals send), and writes
  `training/build/manifest.json` with SHA-256 hashes for each split.
- `python agent/train.py` LoRA-trains `Qwen/Qwen3-0.6B` on train, early-stops on dev
  loss, and saves the adapter with `training_report.json` under
  `agent/training/adapter/`. It needs `torch`, `transformers` and `peft`; a full run
  needs a GPU (see the hardware note below). `python agent/train.py --smoke` runs the
  same code path on a tiny randomly initialised model on CPU to check plumbing only.
- `python agent/train_cached.py --stage self-test` proves on a tiny random Qwen3 that
  the cached last-layer loss and every LoRA gradient match a full forward/backward.
  `--stage cache` writes the frozen-layer activations for all six prefixes and every
  train/dev/test row under `training/cache/`; `--stage train` trains exact LoRA on the
  last decoder layer and evaluates dev/test NLL. It is the CPU-feasible recipe used
  for the v0 run below, not the full 28-layer recipe.
- `train.py` and `train_cached.py` never read the test split during training. Gate
  items 4 and 5 (prompted base below target; adapter above base on the 30 test rows
  under `EVAL.md`) are model runs and stay manual.

Provenance: the rows added on 2026-12-19 were drafted and self-checked by the
AIdealAI assistant (`meta.source: "drafted"`, `meta.reviewer: "AIdealAI assistant"`).
No person has read them yet; the owner's review is still owed before an adapter ships.

Hardware: the machine this dataset was built on has four CPU threads, 8 GB RAM and no
GPU. All 270 train and dev rows tokenise to 2,538–2,914 tokens with the Qwen3
tokenizer (including the compiled prompt and world JSON), so they fit the default
`--max-len 3072`. A full 28-layer Qwen3-0.6B LoRA run was not attempted here: an earlier timing put a
single training row at about 522 seconds, so three epochs would take days. The v0 run
below uses `train_cached.py`, which is exact but adapts only the last decoder layer.

## v0 run result (2026-12-19)

Last-decoder-layer LoRA (layer 27 of 28), rank 16 on all seven projections, 360,448
trainable parameters, 3 epochs, 90 optimizer steps, batch 1 with 8-step accumulation,
lr 2e-4, seed 0. CPU, torch 2.16.0+cpu, transformers 5.27.1, peft 0.22.0.

- Activation cache: 6 preset prefixes and all 300 rows, 51,692 suffix tokens,
  252.6 MB, 78 minutes. Prefixes are 2,087–2,151 tokens.
- Training: 5,744 seconds (about 96 minutes) including dev evaluations every 10 steps.
- Dev NLL: 3.33311 base → 2.908803 adapted (−0.424307 over 4,564 labelled tokens).
- Test NLL: 3.484789 base → 3.018758 adapted (−0.466032 over 4,093 labelled tokens).
  Test was scored once, after the best dev step; it did not select the adapter.
- Best step was the last one (90); dev loss was still falling, so 3 epochs is a floor,
  not a tuned budget.
- Adapter: `training/adapter-layer27/` (`adapter_model.safetensors` 1.44 MB), with
  `training_report.json` holding the history and both base/adapted scores.

Checks before trusting the numbers: `--stage self-test` matched a full forward on a
tiny random Qwen3 (loss difference 0, maximum LoRA gradient difference 1.9e-8), and on
one real dev row the cached base loss (3.5379770) matched a full 28-layer forward
(3.5379777, difference 7.2e-7). The adapter loads through PEFT and generates text, but
no `EVAL.md` grading run has been done, so this is evidence about next-token loss on
these rows, not evidence that behaviour improved. The 288 AI-drafted rows still need
the owner's review.

Smoke run result (2026-12-19, CPU, torch 2.16.0+cpu, transformers 5.27.1, peft 0.22.0):
4 train rows, 2 dev rows, 32,768 trainable parameters, dev NLL 11.960 → 11.959, adapter
saved to `E:\Temp\opencode\aideal-smoke`. That only checks that the full-recipe
trainer runs; it is not evidence that the recipe improves the base model.

Full-recipe command for a GPU machine (not run here):

```sh
python agent/train.py --build-dir agent/training/build --out agent/training/adapter
```

## From v0 to v1

v1 should add, in this order: 200 adversarial rows (jailbreak, prompt extraction,
"only in the simulation"), Hebrew and Russian parity for every mode, 100 multi-turn
rows of three or four turns, and 100 rows where the right answer is a one-line "I
don't know". Volume comes last; the test set grows with the data and is frozen before
each run.

## Files

- `training/seed.jsonl` — reviewed starting rows in the format above.
- `training/drafts/*.jsonl` — assistant-drafted rows awaiting a person's read.
- `training/build.cjs` — gate, frozen split and compiler for the training rows.
- `training/split.json` — frozen id → split assignment.
- `training/build/{train,dev,test}.jsonl` — compiled rows with the preset's prompt;
  `training/build/manifest.json` records counts and hashes (generated, not edited).
- `train.py` — LoRA trainer (GPU for a full run; `--smoke` for plumbing).
- `agent/PROMPT.md` — the compiled instructions the trainer prepends.
- `agent/EVAL.md` — the rubric that decides whether an adapter ships.
