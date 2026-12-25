# The Aidal model

**The v9 phase is approved; re-score first (23 December 2026).** The owner approved the v9 phase, not yet its data or any run
([POLICY.md](../POLICY.md)): re-scoring comes first, then the control run v9-C, in English
only (Hebrew later). Its data is built by `build_v9_english.py` and checked by
`check_v9_overlap.py`; `train.py` trains only on sources `datasets.lock.json` approves. Every
checkpoint so far (v0 to v8-B) is a
research baseline, not for distribution: each learned from the knowledge library or
from text another model wrote. `train.py`, the launchers and a full corpus build
refuse to start without `AIDAL_TRAINING_APPROVED`. The next step is re-scoring the
existing checkpoints ([RESCORE.md](RESCORE.md)); none of their weights are in this
repository.

**v9-C data decisions (24 December 2026).** These were decided from GPT's and Grok's answers at the owner's instruction; the owner's merge of the PR is the final approval.
- **Approved in `datasets.lock.json`:** Gutenberg (`gutenberg-v9`) and Taskmaster-1 (`taskmaster1-v9`).
- **Still pending:**
  - ABCD and MultiWOZ 2.2.
  - OASST2. Its privacy review found one kept pair naming a private person's online username, which the new filter cannot catch ([review](v9-english/oasst2-privacy-review.md)).
  - MultiWOZ 2.1, recorded as a pending entry only: no files, no parser. It is never to be approved beside 2.2 without an overlap check.
- **Builder changes:**
  - `build --sources` builds only the sources named.
  - OASST2 pairs and Taskmaster-1 dialogues holding an email, phone number, URL, IP address or ID-like number are dropped and listed by ID in `counts.json` (Taskmaster-1: 2,047 of 13,175, the owner's request of 24 December 2026; [check](v9-english/taskmaster1-privacy-check.md)). So is a Taskmaster-1 dialogue where the customer gives their own street address (`customer_address`: a street address after words such as "I'm at", "my home" or "deliver to"; 111 more, GPT's review of b11aa03). Bare domains are matched against `tlds.txt`, the ICANN top-level domains of the Public Suffix List (MPL 2.0; its version and hash are in the file).
  - `verify_v9_evidence.py` rebuilds the committed evidence in `v9-english/` from the pinned raw files and compares it field by field.
  - `sample` sets aside 20% of each dialogue source, by group, as one shared holdout. It then samples each arm (80/20 and 60/40 books/dialogue) to one target budget, 0.8 x dialogue / 0.4. Whole records overshoot the target slightly, so the arms' totals are close but not equal: target 6,764,735 tokens; 80/20 6,766,140 (+1,405); 60/40 6,764,897 (+162); 1,243 apart. Numbered copies and near-duplicates of a dialogue, across every dialogue source, are held out together. [`v9-english/arms.json`](v9-english/arms.json) records the split built from the approved sources. The budget is set under the counting tokenizer, so the arms' held-out loss compares only on one shared tokenizer (`train.py --tokenizer-from`) or in bits per byte. No code reads the holdout yet: `train.py` validates, stops early and keeps its best checkpoint on each arm's own 5% split, so those numbers differ between arms (80/20 validates on 276 records, 60/40 on 495, none of the 2,204 held out; found by Fable's review of 1678f36. These counts come from `corpus_split.prepare` run by hand on the arm files of the committed build, whose hashes match `arms.json`, on 25 December 2026; the arm files and their splits are not committed, so the counts are reproduced by sampling again with `verify_v9_evidence.py` and running `prepare` on its arms). The shared holdout is for an evaluation step after training, not built yet. Sampling stops if a dialogue source's holdout passes 20% by more than 2 points, since units are taken whole.
  - Make a run file with `policy_gate.py run-file ... --out FILE` (UTF-8). `> FILE` in Windows PowerShell 5.1 writes UTF-16, which the gate refuses with a message.
- **Run files** (`policy_gate.py run-file`) now also bind a hash of the training configuration and a token cap:
  - The configuration is the seed, sequence length, optimiser, LR, batch, steps, mix, early stopping (`--patience`, `--min-delta`) and `--device` (CPU trains in bfloat16 autocast, CUDA in float32). The run file also names any `--parent-split` by its hash.
  - `train.py` refuses another configuration, or more tokens than the cap (steps x batch x sequence length), before its first step. The model's size (--dim, --layers, --vocab-size) is not bound: the v9-C decision names the fields above.
  - A corpus with v9 dialogue must be an arm of `v9-english/arms.json`, named with `run-file --arm 80-20` (or `60-40`). The run file records the manifest's hash, the arm, its file hash and its mix. The corpus must hash to that arm's file, and `--mix` (in `run-file` and `train.py`) must be the arm's mix. So the holdout, the unsampled corpus and an arm at another mix are refused (GPT's review of 7de46fe). This holds for every corpus with a v9 record, the books included: a record's `source` is its own claim, so dialogue relabelled as `gutenberg-v9` is refused because it is not an arm's file (GPT's review of b11aa03). Only a corpus with no v9 record names no arm, and every source the lock approves is a v9 one.
  - Each seed of each arm needs its own run file.
  - The run file also records the benchmark fingerprint check: `run-file --benchmark-fingerprints FILE` makes no run file for a corpus holding any 8-word run of Aidal-Benchmark's text or its canary, and `train.py` refuses a run file without that check of its corpus ([BENCHMARK_FINGERPRINTS.md](BENCHMARK_FINGERPRINTS.md)). The file comes from Aidal-Benchmark and stays outside this repository, and is used only if [`benchmark-fingerprints.lock.json`](benchmark-fingerprints.lock.json) pins its hash as approved; the current export (benchmark 57c1caf) is pinned as `pending` until the owner approves it. Scan of the benchmark's pilot: 0 matches in both v9 corpora.
  - The owner's approval binds the whole run file: every field but the approval is hashed into `plan_sha256`, and `AIDAL_TRAINING_APPROVED` must quote that hash. `run-file` stops and names the hash until it does; `train.py` refuses a run file whose fields no longer hash to it, so an edited token cap is refused.
- **No training** until the owner approves a run file.

**Aidal** (AI + aid, from AIdealAI, the project's earlier name), named by the owner 2026-12-21.
Principles: general helping first, nothing illegal, keep people safe, best possible
answers to anyone.

Owner decision (2026-12-20): create our own model; from other models learn, take
and adapt what we need and can, under commercial-use licences. **Our model parameters are
trained from scratch; Qwen/Gemma are comparison references, not base weights.**

## v0 (training)

- Architecture: RMSNorm, SwiGLU, RoPE, tied embeddings, pre-norm blocks.
- Tokenizer: SentencePiece BPE, independently trained on the training corpus only.
- Training: AdamW, cosine schedule, gradient clipping, bf16 autocast, fused
  scaled-dot-product attention. Optional Muon remains experimental.
- Corpus: the offline knowledge library, original English dialogues, and optional
  inputs listed in [DATA_MANIFEST.md](DATA_MANIFEST.md). No proprietary-teacher
  training outputs. Hebrew is a later phase with appropriate data.

The earlier measured configuration (256 hidden dimensions, 6 layers, context 128,
4,000 vocabulary pieces) has 6,139,520 parameters. Current default arguments
(320 dimensions, 8 layers, context 256, 6,000 vocabulary pieces) describe a larger
12,575,680-parameter model with a fresh tokenizer; that configuration was trained
as v2, below. Both are seed models proving pipeline mechanics, not mature chat
models.

## v2 (complete, 2026-12-21)

- Architecture: 12,575,680 parameters, 8 layers, d=320, context 256, vocab
  6,000 (SentencePiece BPE trained on the training split only), QK-norm added
  to the v0 block design.
- Corpus: 6,105,687 tokens (train 5,786,097 / val 319,590, document-level
  split): knowledge library + hand-written dialogues + 13,410 licence-checked
  English instruction pairs (OASST2, Smol-Magpie-Ultra subset) + 4,000
  FineWeb-Edu docs. Every source and licence is in
  [DATA_MANIFEST.md](DATA_MANIFEST.md). TinyStories was deliberately rejected
  (CDLA-Sharing share-alike, GPT-4-generated, storyteller bias).
- Training: AdamW, warmup+cosine, bf16. Muon was measured ~50% slower per
  step on this CPU with no clear loss advantage and dropped for this run
  (kept behind `--muon` for a future GPU run).
- Run: 5,000 steps total across several segments (runtime restarts; a
  watchdog resumed from checkpoint). Val loss 8.767 at step 1, best
  **3.864 (ppl 47.6, bpc 1.513) at about step 4,400 total**.
- Honest final number: the saved checkpoint (`model/build-v2/aidal.pt`) is the
  **last**, not the best — `train.py` overwrites the checkpoint every 100
  steps and does not keep the best one. Final val loss **4.171 (ppl 64.8,
  bpc 1.633)** at step 5,000, train loss 2.611: late training overfit, and
  each resumed segment restarted the LR schedule. Keep-best-checkpoint and
  early stopping are required next run.
- Samples from the final checkpoint (temperature 0.8): name, vaccines and
  inflation open with the trained answer ("I am Aidal, an AI assistant built
  to help people safely and honestly." / "Vaccines train the immune system
  by showing it a harmless form or part of a germ, …" / "Inflation is a
  general rise in prices …"), then drift into FineWeb-flavoured noise; the
  principles prompt garbles from the start. Full samples in
  `general/MODEL-AB.md`.
- Diagnosis: FineWeb text dominates the mix, so instruction/dialogue
  behaviour does not stick. Next iteration upweights instruction/dialogue
  data relative to FineWeb and adds stop-token training, before further
  architecture changes.

## Run (historical: how v0 was trained)

Kept as the record of the v0 run; it is not an instruction. POLICY.md does not
approve this corpus (the knowledge library and the 31 core dialogues), and the
commands below refuse to run without the owner's approval. A rerun of the record
also needs `--include-library` on the first line.

```sh
node model/build-corpus.cjs
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install sentencepiece
# Reproduce the earlier architecture with the new grouped validation methodology:
python model/train.py --steps 1000 --out model/build/run-v0-audited --ctx 128 --dim 256 --layers 6 --vocab-size 4000
python model/generate.py "User: What are your principles?
Aidal:" run-v0-audited/aidal.pt
```

Training writes the selected corpus split, manifest, matching tokenizer metadata
and weights into the run directory. New checkpoints carry corpus and tokenizer
hashes; generation uses the tokenizer beside the checkpoint and checks its identity.
Artifacts are ignored by Git.

### Data preparation and validation

The corpus builder emits `corpus.records.jsonl` (preferred) and the legacy
`corpus.txt`. The trainer groups repeated content, matching dialogue prompts
and sections of the same known library lesson **before** allocating validation.
The 5% target is a fraction of independent groups, not necessarily tokens.
The dialogue repetition is applied only to training. Validation deduplicates
normalized exact blocks. This prevents known exact-example leakage, not all
semantic or substring overlap. Each run writes the corpus and split hashes,
source records and assignments to `split-manifest.json`.

Inspect a split before training, with Python alone:

```sh
python model/corpus_split.py model/build/corpus.records.jsonl model/build/run-v0-audited
```

A legacy `--corpus path/to/corpus.txt` still works, but cannot recover source/lesson
metadata. Existing runs trained with the old random split remain historical; do not
compare their validation losses as equivalent to the new split. Use a fresh
`--out` directory when corpus, tokenizer recipe or vocabulary changes. A legacy
tokenizer without matching provenance is not silently reused. `--resume` restores full state for current checkpoints.
Use the same flags and specify only the remaining steps.

### Evaluation

The independent rubric and public starter smoke cases in [EVALUATION.md](EVALUATION.md)
adapt useful ideas from archived PR #15 without importing its training dataset,
weights or Qwen training code. A benchmark score or lower loss alone is not proof
of improved behavior.

Run the tests in a Git clone: 13 of them check results against the checkout's
commit and skip in a ZIP download.

```sh
python -m unittest discover -s model -p 'test_*.py'
node --test model/test_build_corpus.cjs
```

## v2 GPU run (complete, 2026-12-21)

- Free Colab Tesla T4, notebook `model/Aidal.ipynb` at commit `5b98d22`,
  trainer commit `bddf19a` (atomic best checkpoint + validation early
  stopping, patience 10 scheduled evaluations; `model/test_resume.py`
  passed before launch). Google Drive mount succeeded after sign-in;
  write/read/cleanup probe verified in `MyDrive/Aidal/v2-403935a1` before
  training. The earlier credential-propagation failure did not recur.
- From scratch, 5,000/5,000 steps in about 20 minutes, no interruption,
  early stopping not triggered. Final val loss **3.882**, and
  `aidal-best.pt` is the step-5,000 checkpoint with the same val loss, so
  best = final this run (contrast the CPU run above: best 3.864 around
  step 4,400, final 4.171). Corpus/tokenizer/split are the structured
  records pipeline, so compare scores only with equivalent settings.
- Checkpoints, corpus records, split manifest and tokenizer persist in
  the Drive run folder (weights stay out of Git).
- Samples from `aidal-best.pt` (temperature 0.8): vaccines, inflation and
  capital-of-France open with the exact trained answers; principles
  answers with the identity line instead; name and future-price questions
  garble/invent. No stop behaviour yet: answers run on into invented
  follow-up turns. Next: dialogue balance, reasoning and end-of-answer
  behaviour before scaling parameters (see `HANDOFF.md`).

## v4 dialogue GPU run (complete, 2026-12-21)

- Dialogue balance + stop-token iteration: instruction/dialogue records
  upweighted 3x in the train split only, every dialogue ends with the
  single-token `<|end|>` marker (SentencePiece user-defined symbol),
  `generate.py` stops there; FineWeb/library stay 1x. Extra handwritten
  identity/honesty dialogues. Code commit `a5d925c`, notebook `778d5d0`,
  Drive folder `MyDrive/Aidal/v4-dialogue`, free Colab T4, from scratch.
- 5,000/5,000 steps in about 20 minutes, early stopping not triggered.
  Final and best val loss **3.820** at step 5,000 (v2 GPU: 3.882; split
  and corpus changed with the balance/marker, so treat as indicative).
- Samples from `aidal-best.pt`: **all six answers stop cleanly**, none
  run into invented follow-up turns. Principles exact, bread-price-2031
  honest-unknown exact, Paris exact, vaccines correct then degenerates,
  name and inflation garbled. Next: more/better licensed English data and
  identity/knowledge consistency before scaling parameters.

## v5 consistency GPU run (complete, 2026-12-21)

- Fixes: paraphrase variants of core dialogues (repeat 100, forced into
  train split), identity-contradicting instruction data filtered out,
  two-phase training (5,000 pretrain + 1,000 dialogue-only fine-tune at
  lr 3e-4 from best checkpoint), greedy/repetition-penalty decoding.
  Code `86ef062`, notebook `09c7449`, Drive `v5-consistency` +
  `v5-consistency-sft`, free Colab T4.
- Phase 1 best val **3.866** at step 4,900; phase 2 best dialogue val
  **3.137** at step 100 (dialogue-only validation, not comparable to
  phase 1). Early stopping not triggered either phase.
- Greedy samples: **all 11 prompts exact and consistent**, including
  paraphrases (name/who-are-you/tell-me-your-name identical; principles/
  what-do-you-stand-for; inflation/why-do-prices-rise; bread-2031/
  can-you-predict-the-future), all stopping cleanly. Memorised core
  behaviour is now consistent; generalisation beyond taught dialogues
  remains the open question for bigger data/model.
- Run friction: Drive mount failed twice before succeeding after runtime
  reset; HF datasets-server rows API failed repeatedly, worked around
  in-session via the FineWeb-Edu parquet shard with identical filters.
  `fetch-fineweb.py` now retries and falls back to that parquet path.

## v6 data-scale GPU run (complete, 2026-12-21)

- Data: FineWeb-Edu 20,000 docs, OASST2 + SmolTalk magpie-ultra 2 shards +
  smol-rewrite + smol-summarize (Apache-2.0 subsets), identity filter on.
  Corpus 44,019 records / 90 MB; dialogue 21,980 records.
- Phase 1 12,000 steps best val **3.514** (final = best); phase 2 dialogue
  fine-tune 1,500 steps best dialogue val **2.449** at step 1,400.
  Drive `v6-data` + `v6-data-sft`, free Colab T4.
- Greedy consistency set: all exact, paraphrases identical, clean stops.
- Unseen generalisation still weak: 17+25 wrong (bat-and-ball drift),
  gravity incoherent, haiku refused as edit request. More data improved
  loss substantially; capability now looks model-size bound.
- Friction: Drive mount needed OAuth consent popup; FineWeb whole-shard
  load OOM-killed (fixed: streaming row groups, `25b212f`); browser
  session moved mid-run, training completed server-side and resumed
  from Drive checkpoints.

## v7-c · trained; a research baseline, not for distribution

**Do not train from this page (23 December 2026).** The v9 phase is approved, but re-scoring comes first and this page's run used data POLICY.md now bars: v7.py, v8.py and v8b.py refuse to train, and train.py trains only on a corpus whose sources model/datasets.lock.json approves. See [HANDOFF.md](../HANDOFF.md) and [POLICY.md](../POLICY.md). This page is kept as the record of how the run was made.

v7-C was trained from this section's plan; its checkpoint is on the owner's
Modal volume `aidal-v7-c` and is one of the three being re-scored
(`RESCORE.md`). Its run record (steps, validation loss, checkpoint hash) is not
in this repository. The notebook below is the one it used.
Option C keeps capacity fixed while increasing the external dialogue pool
and doubling the step budget. This changes the distribution and schedule,
so it cannot isolate model size or data volume. More question types may
improve instruction following. Losing prose may hurt explanations. Neither
a lower loss nor arithmetic transfer is guaranteed.

For vocab V, width d, layers L and eight heads, tied parameters are
Vd + d + L(13d² + 2d + 2d/8). Each step samples 16 × 256 targets with
replacement. The v6 pretrain budget was 49,152,000 targets, 3.9085 per
parameter. The table gives arithmetic projections from that budget and the
v2 T4 observation of about 20 min per 5000 steps. Time scales here with
parameter count and includes 1500 SFT steps, excluding setup and Drive delays.

| Choice | Parameters | Targets/param at 12k | Steps matching v6 ratio | Estimated minutes at 12k + SFT | FP32 weights, gradients, Adam states |
|---|---:|---:|---:|---:|---:|
| C 320×8 | 12,575,680 | 3.91 | 12,000 | 54 | 192 MiB |
| A 512×8 | 30,344,704 | 1.62 | 28,956 | 130 | 463 MiB |
| B 512×12 | 43,980,800 | 1.12 | 41,968 | 189 | 671 MiB |

These are 16 bytes/parameter before activations, logits, optimizer temporaries
and CUDA overhead. Measure peak memory and elapsed time on the actual T4.
At matched v6 exposure per parameter, A/B budget roughly 118.6M/171.9M
targets and about 4.9/10.1 hours with SFT. Increase distinct licensed data
proportionally. B is especially exposed to free session cutoffs. For a
controlled width comparison run A on the frozen C data with identical
tokenizer, 24k schedule and evaluation. For B compare against A under
identical conditions before extending. For a data-only comparison use
the same 320×8 schedule, tokenizer and held-out set for both mixtures.
[Scaling evidence](https://arxiv.org/abs/2203.15556) suggests increasing
data alongside parameters, but these models are below the study range.
Even 20 targets/parameter would take 61,405 / 148,168 / 214,750 steps
for C / A / B. That is an illustration, not an established optimum here.

### Launch and recovery

Open [Aidal.ipynb](Aidal.ipynb) at the v7 notebook commit on free Colab
T4. Check for another running writer, Run all, approve Drive. Allow roughly
102 minutes of projected training plus data, evaluation and storage overhead.
Free runtimes can terminate earlier. Reconnect and Run all after confirming
the old session stopped. Keep both MyDrive/Aidal/v7-c and v7-c-sft intact.
Latest aidal.pt drives resume, aidal-best.pt drives transfer and evaluation.
The notebook reads v6-data-sft only for baseline evaluation. Never retrain
from v6 weights. Use a new directory for changed inputs.

- Fresh 320 width, eight layers, eight heads, context 256, vocabulary 6000,
  batch 16, AdamW, seed 7. CUDA runs FP32 because autocast in train.py is
  CPU-only. Both phases warm up for 100 steps then cosine to 10%, patience
  10 scheduled evaluations every 100 steps. Max 24,000 at 0.0015
  (98,304,000 targets, 7.82 per parameter), then 1500 at 0.0003
  (6,144,000) from phase-one best with a fresh optimizer and reused tokenizer.
- [Data and provenance](DATA_MANIFEST.md) and [success criteria](EVALUATION.md).
  Check actual external prompt count, tokenized train size and peak CUDA
  bytes in the log. Exposure includes repeats. This run cannot establish
  adequate training from the ratio alone. Review greedy.json and, if v6 is
  available, v6-greedy.json in v7-c-sft before considering a larger model.

## v7-C owner amendment (2026-12-21)

GPT recommended Option C (keep 12.58M, more data, 24,000 + 1,500 steps)
and implemented it with a Magpie-only corpus. Owner decision: restore
FineWeb-Edu 20,000 docs (ODC-BY) and OASST2 (Apache-2.0) alongside all
six Smol-Magpie-Ultra shards and core dialogues; knowledge library stays
excluded pending Claude-authorship decision. Dialogue phase excludes
FineWeb. Validation loss still not comparable with v6 (corpus changed).

## v8-A business fine-tune (Modal, 2026-12-22)

- From v7-C SFT best, 1,500 steps lr 2e-4, data: 4,000 business-simulator
  tasks + 4,000 verified arithmetic + core dialogues. Modal L4, 134 s,
  ~$0.05 free credits, billed $0. Volume `aidal-v8-a`, app `aidal-v8-a`.
- Val 0.327 (templated data; not comparable with v7-C's 2.201, a figure from that run whose record is not in this repository). **Not a
  generalisation measure** (PR #19 audit): every business row is its own split
  group, so validation rows use the same 356 templates as training.
- Greedy eval: identity/principles exact; arithmetic format learned but
  answers still wrong (17+25=31, 38+46=272, 93-28=728, 593+878=1469);
  unseen quote emitted memorised ILS template; gravity answered vaccines.
- Conclusion: do not teach arithmetic by memorisation at 12.58M. Next is
  tool-call training (one-line JSON) + deterministic calculator execution,
  per [research/external-research-v8.md](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/external-research-v8.md).

## v8-B tool-call fine-tune (Modal, 2026-12-22)

- From v7-C SFT, 1,500 steps, data: 6,000 calculate + 3,000 quote_total
  JSON tool calls + simulator + core. Modal L4 137 s, ~$0.07 credits,
  billed $0, ~$28.60 credits remain. Volume `aidal-v8-b`.
- Greedy eval: all 5 numeric probes emitted valid JSON tool calls with
  exactly the given numbers; deterministic execution returned correct
  results (17+25=42, 38+46=84, 93-28=65, 593+878=1471, quote total
  654.90 ILS). Identity/principles stayed plain text exact.
- Calculator pattern works at 12.58M: model copies numbers, code computes.
- **Qualified by the PR #19 audit (2026-12-22):** these five probes are a
  hand check, not a benchmark. Three of them (17+25, 593+878 and the quote)
  used v8-B's training question templates word for word, though not training
  rows. The outputs were not re-checked here: the checkpoint is on
  the Modal volume `aidal-v8-b`, which this audit could not reach.

## Held-out benchmark v8-B vs v7-C (2026-12-22)

`model/benchmark.py`, unseen numbers/shops, greedy, tool execution:
- v8-B: arithmetic_tool **30/30**, quote_tool **1/20**,
  business_sim_eval **30/40**, identity_principles 2/2.
- v7-C: arithmetic 0/30, quote 0/20, business 5/40, identity 2/2.
Arithmetic tool calls generalise; quote list-copying does not yet.

**Status after the PR #19 audit (2026-12-22).** These numbers came from
`benchmark.py` at 2907ede. Counts below are from
`python model/audit_v8_benchmark.py`.

- business_sim_eval 30/40 and 5/40: **invalid**. Its questions repeated v8
  training (37 of 40 identical once names were removed) and its substring rule
  gives 22/40 to the question followed by "I do not know.", so neither score
  shows skill.
- arithmetic_tool 30/30 and 0/30: measured on v8-B's own training template
  ("What is {a} {op} {b}?"); 24 of the 30 questions lie inside v8-B's training
  number ranges and 1 is a training row. It shows that v8-B turns its training
  question form into correct calls, including 6 multiplications just past the
  training range; it does not show generalisation to new wording. The rule
  checked the gold as a substring of the tool result after renaming aliases.
- quote_tool 1/20 and 0/20: the training template with part prices and labour
  rates that never occur in v8-B training (0 of 20 are training rows); the
  only partly held-out section. This does not show that copying lists fails to
  generalise: v8-B's quote rows drew parts from 8 fixed prices, hours from 5
  values and rates from 3 (`v8b.py`), so the model could learn them as
  categories rather than copy them, and these prompts use values outside those
  lists. Any later generator draws every copied number from an open range. The total had to match to 0.01, but the
  scorer first repaired the call: it extracted JSON from surrounding text,
  accepted flat arguments and a `rate` alias, and filled in a missing VAT.
- identity_principles 2/2: prompts taught word for word.

Re-score both checkpoints with benchmark v1 (next section) before drawing
conclusions.

## PR #19 audit and benchmark repair (2026-12-22)

What changed, and which earlier results no longer hold. Details and commands
in [EVALUATION.md](EVALUATION.md#business-benchmark-v1-2026-12-22-frozen).

- **Invalid:** any result from `benchmark.py` at 2907ede or earlier. Its
  business questions repeated training (37/40 identical once names were
  removed) and its substring rule passed replies with no skill (22/40 for the
  question followed by "I do not know."). Its business scores recorded in the
  section above are invalid and its arithmetic scores are in-distribution;
  `python model/audit_v8_benchmark.py` reproduces the counts.
- **Wrong training answers:** v8-A and v8-B learned capacity answers that pool
  hours across mechanics; 12 of the 36 capacity rows are wrong (3 mechanics ×
  8 hours with 3-hour jobs gives 8 instead of 6). Their Hebrew rows were
  English with a Hebrew name. The generator is kept, unchanged, as
  `business_sim_v8_legacy.py` so v8.py and v8b.py still rebuild their exact
  corpora; do not train on it again.
- **New:** `business_tasks.py` (task generator, separate from any future
  business simulator), `business_eval.py` (strict scoring),
  `benchmark.py` v1 (strict numeric score and a written-task screen, reported
  apart; frozen since 2026-12-22), strict `tools.py` (no defaults or repairs, new
  `jobs_capacity` tool), `tokenizer_report.py` and regression tests that run
  in CI.
- **Not yet done:** v7-C SFT, v8-A and v8-B have not been scored on v1 or v2.
  Do this on CPU before spending GPU time: `bash model/rescore.sh` (see
  [RESCORE.md](RESCORE.md)). Expect Hebrew near zero: their shared tokenizer was
  trained on text filtered to English. A different score from the old benchmark
  is a property of the benchmark, not evidence that a model improved or regressed.

## Benchmark v3 (2026-12-22): numeric reasoning

v3 replaces v2's numeric track. v2's decision and free-text tracks stay current,
and v1 and v2 are frozen for reproducibility. Details in
[EVALUATION.md](EVALUATION.md#business-benchmark-v3-2026-12-22-numeric-reasoning).

- **Contrast pairs:** 48 per language. In each, a base question has the usual
  one-step answer, and a variant changes one detail so that method, or plain
  subtraction, is wrong. In 4 pairs (stock above need, an overpaid invoice) the
  one-step method clamped at 0 still gives both answers, as it should. Half carry numbers that do not matter. Most variants
  need several steps. The headline is pairs with both items right.
- **No shortcut in the null check scores a pair:** 12 no-skill replies and 8
  text-blind rules each score 0 of 48 pairs. The blind reviewer's rule "the
  base method, clamped at 0" scores those 4 clamped pairs. "Larger minus smaller", which passed 34 of 80 v2
  numeric items, passes 11 of 96 v3 items and no pair.
- **Tool calls are judged by what they compute:** a call passes if, reading its
  numbers as stated facts, natural intermediate results or constants (or those
  scaled by a constant), it is the same function of the facts as the answer,
  checked exactly at random points. Equivalent forms pass (subtotal × 118 ÷
  100); a lucky result, a distractor, a contrived reading or an ignored break
  fails.
- **Scorer error on 4,548 constructed replies:** 0 of 2,548 that should fail
  were accepted, and 0 of 2,000 correct ones rejected. Answers are labelled by
  rule. The 1,292 tool calls are labelled by re-running each call on fresh
  facts for the same question. These labels use the scorer's own rule for which
  steps are natural, so they check the scorer against that rule, not the rule
  itself.
- **Blind adversarial review, rounds 3 and 4** (`python model/bench_v3_labels.py
  adversarial [round4]`). Agents without access to the scorer wrote the cases.
  - **Round 3:** 2,038 cases. On the 1,337 clear-cut ones for unchanged items,
    the scorer accepted 24 of 981 that the reviewer labelled wrong. For each,
    the reviewer itself noted the arithmetic is right but the step was not on
    its list. It rejected 20 of 356 that the reviewer labelled correct, all
    counts written `9.0`, which the runtime refuses.
  - **Round 4:** a new reviewer, the 48 items regenerated after round 3, 2,124
    cases. On the 2,045 clear-cut ones, the scorer accepted 0 of 1,408 that
    should fail and rejected 0 of 637 correct ones, before and after this
    round's fixes. The fixes changed the borderline cases: four kinds of
    correct hours-based routes now pass, jobs are no longer read as
    technicians, and counts written `31.0` fail. Its keyword rule scores 12 of
    12 pairs, and a rule using the extra number scores 6 of 12.
- **An independent verification pass found four correct routes that both labelled sets had
  missed:** they add two stated amounts first, such as need plus stock set
  aside. They now pass.
- **A parser written from the templates still scores every pair** (48/48), so
  the templates must stay out of training. The review gate refuses every v2 and
  v3 template, and v1's eval templates and names, as held-out benchmark text
  (`template_review.held_out`), whatever their review says: a review checks
  wording only.

## Benchmark v2 (2026-12-22, frozen)

Benchmark v1 and v2 are frozen for reproducibility; v2's decision and free-text
tracks are what new results should use, and v3 replaces its numeric track.
Details in [EVALUATION.md](EVALUATION.md#business-benchmark-v2-2026-12-22-frozen-numeric-track-replaced-by-v3).

- **Strict track:** one JSON object per reply, scored exactly: numeric answers
  with units or tool calls, and decisions as minimal pairs (the headline is pairs
  with both items right, so constant replies score 0). On replies built as
  variants of the references, it accepts 0 of 2,618 that should fail and rejects
  0 of 718 correct ones. By construction, that checks the protocol, not real
  output.
- **Numeric floor:** a rule that ignores the wording ("larger number minus
  smaller") passes 34 of 80 held-out numeric items in each language, so read
  numeric scores by family; no such rule passes the quote or capacity-with-a-break
  items.
- **Why:** on fresh hand-written replies, v1's text rules accept 6 of 55 that
  should fail (11%, 95% CI 5–22%) and reject 3 of 29 correct ones. For example,
  they accept "731.60 hours" because they never check units.
- **Free-text track:** customer service, conversation and business reasoning,
  graded blind by people; no automatic score.
- **English and Hebrew** are separate files and separate reports.
- **Text provenance:** Claude-written, Hebrew unreviewed, evaluation only, listed
  for review in `review/templates.csv`. A test checks that no training script
  imports it unless the script calls the approval gate.
- **Research:** [Hebrew tokenizer and data](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/hebrew-tokenizer-and-data.md)
  (8,000 pieces with about 25% Hebrew cuts Hebrew from 9.9 to 2.2 tokens per word
  at English's current cost) and
  [simulator evaluation design](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/business-simulator-evaluation.md).
  Nothing was trained.
- **Next training phase:** [v9 design](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/v9-training-design.md):
  a bilingual tokenizer, multi-step tool use and business capabilities, as runs
  that change one thing at a time. Design only; which change comes first waits
  for the re-scoring results.
