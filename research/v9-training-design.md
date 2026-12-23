# Next training phase (v9): design, not started (2026-12-22)

Nothing here has been trained. It is a design, and every choice of what to
change in the model waits for the re-scored results of v7-C, v8-A and v8-B
(`model/RESCORE.md`). The design says which result leads to which change. It
does not recommend a change yet.

## Fixed constraints

- **Aidal's own parameters, trained from scratch.** External models may be
  research references and evaluation baselines only. No pretrained base, no
  adapter on someone else's weights, no training on GPT or Claude output.
- **Data:** only licences that allow commercial use, every source recorded in
  `model/DATA_MANIFEST.md`.
- **Benchmark text stays out of training.** The training generators must not
  reuse the v1, v2 or v3 benchmark templates. The review gate
  (`template_review.approved_for_training()`) checks wording; it does not lift
  the rule against training on Claude output. New training templates must be
  written by people, or come from a source whose licence allows it. The
  v3 template parser scores 48 of 48 pairs, so any leak would fake the result.
- **Cost:** free Colab T4 sessions and the remaining Modal credits (about
  $28.60 after v8-B, `model/README.md`). If the owner's separate low-cost
  training experiment (TrainBarbaricWay) produces a measured cheaper recipe,
  this plan should adopt it.
- **One change at a time:** each run changes one thing against a fixed
  evaluation, so a result can be attributed.

## What the re-scoring must tell us first

| Measurement (from the re-scoring) | Why it decides something |
| --- | --- |
| v3 numeric pairs, English, per checkpoint, and the failure categories (no JSON, wrong method, wrong value) | whether numeric work fails on format, on tool use or on reading the question |
| v3 pairs by variant type and with or without distractors | which reasoning skills are missing: extra steps, ignoring numbers, details that change the method |
| v8-B against v7-C on v3 tool calls | whether tool-call training transfers to new wording at all |
| v2 decision pairs, English | business judgement apart from arithmetic |
| v2 free text, graded blind by people | customer service and conversation, which the strict tracks do not cover |
| `tokenizer.json`, `prompts_over_context` | the real Hebrew cost of the current tokenizer (only a stand-in was measured so far) |
| Human labels on the 60-reply samples (`of_sampled_passes_wrong`, `of_sampled_fails_correct`) | whether the scorers err on real replies; the samples are stratified on the scorer's verdict, so their unweighted false-acceptance rate is not comparable with the constructed sets' |

Until these exist, model changes stay proposals.

Two cautions when reading failure types (from the review of 03fd2de):

- **The decoding works against some correct replies.** Every benchmark decodes
  greedily with repetition penalty 1.2 on every token already seen, the prompt
  included (`bench_v2_generate.py`, `generate.py`). A correct JSON reply must copy
  the skeleton's punctuation and the question's numbers, so the penalty pushes
  away from them. This is the same for every checkpoint, so comparisons between
  checkpoints stay fair, but absolute counts of "no JSON" and "wrong value" may be
  partly the decoder's. It is not measured. A diagnostic would re-generate the 96
  English v3 replies of one checkpoint with penalty 1.0 and compare the
  categories; it would be reported beside the frozen results, never in place of
  them, because the benchmarks' decoding is frozen.
- **The report's `categories` put wrong method and wrong value together** under
  `wrong`. To tell them apart, count each reply's `reason` in the reply files.

## Workstream A: a bilingual tokenizer

**Evidence so far** (`research/hebrew-tokenizer-and-data.md`, measured with a
stand-in tokenizer, not the real one):
- Today's English-only tokenizer turns Hebrew into bytes: about 10 tokens per
  Hebrew word and 88% byte fallback.
- Only 14 of 180 Hebrew v2 items fit the 256-token context.
- No v3 Hebrew item fits; the prompt alone is 345 to 633 tokens (measured
  2026-12-22 with the same 6,000-piece stand-in on the frozen v3 items).
- An 8,000-piece tokenizer with about 25% Hebrew characters brings Hebrew to
  2.16 tokens per word and fits all 180 Hebrew v2 items, at almost no English
  cost (1.83 against 1.81 tokens per word).
- It adds 0.64M embedding parameters (tied, width 320): 12.58M becomes about
  13.2M.

**Design:**
1. Train candidate tokenizers on the actual v9 corpus mix, not the lesson
   library: 8,000 and 12,000 pieces, at 20%, 25% and 33% Hebrew characters.
   Hebrew text comes from FineWeb-2 `heb_Hebr` (ODC-By 1.0, attribution).
2. Measure on held-out text and on the frozen benchmarks:
   - English and Hebrew tokens per word, and byte fallback;
   - v2 and v3 prompt plus reference reply against 256 tokens, per language.
3. **Pick the smallest vocabulary** that meets all of these:
   - English costs at most 2% more tokens per word than today;
   - Hebrew byte fallback is under 2%;
   - every v2 and v3 item fits 256 tokens with its reference reply, in both
     languages.
   If nothing meets them, report it and decide whether the context must grow
   (that changes the attention cost and is a separate decision).
4. **Route:** a new tokenizer means a new pretraining run. Extending the
   current vocabulary (as DictaLM 2.0 did for Mistral) keeps v7-C's training,
   but SentencePiece cannot append learned pieces directly, and it is risky at
   this size. The choice waits for the re-scoring:
   - if Hebrew matters for the next release and the real tokenizer confirms the
     stand-in's cost, a new pretraining run, because every later run inherits it;
   - extension only if the pretraining budget is the blocker;
   - neither yet if the English results show a more urgent problem.
5. **Hebrew data gaps decided by the owner, not by this plan:** no clean,
   substantial Hebrew dialogue or instruction set exists. The options are
   native-speaker dialogues, translation with a model whose licence allows
   commercial use of its output, or the Aya Collection after a ruling on
   non-commercial-model outputs.

## Workstream B: stronger reasoning at 12.6M parameters

A model this small should not do multi-digit arithmetic in its weights: v8-A
was trained on 4,000 arithmetic rows and still wrote 17+25=31. The design keeps
the model's job to reading the question and choosing steps, and lets code
compute.

1. **Multi-step tool use.** v3's variants need two to four steps (stock set
   aside, a break before whole jobs, a discount before VAT). Today the model can
   emit one call. Add a loop:
   - the model emits a call;
   - the runtime appends the exact result;
   - the model emits the next call or the answer.
   Training traces come from the simulator and the task generators, with every
   intermediate computed by code. The protocol is one JSON object per turn, the
   same validation as `tools.py`, and the loop is capped at four calls.
2. **Contrast pairs in training, from new templates.** The benchmark's lesson
   is that a detail must change the method. Train on base and variant pairs
   written fresh by people, and checked for overlap with v1, v2 and v3 by an
   n-gram leakage test. That test still has to be written: today's 4-gram test
   compares only v1's training and held-out templates. Keep shops, customers and parts
   disjoint, as now.
3. **Irrelevant numbers.** Add distractor sentences of new kinds (not the five
   benchmark kinds), so the model learns to ignore numbers in general rather
   than five sentences.
4. **No long reasoning text.** A written-out chain of thought costs tokens
   that a 256-token context does not have. Tool steps are the reasoning trace.

**Which of these first depends on the re-scoring:**
- **Most v3 replies are not JSON:** format training comes first; nothing else
  can be measured until it works.
- **JSON, but wrong method on variants:** contrast pairs and the multi-step
  loop.
- **Right method, but distractor items fail:** distractor training.
- **v8-B shows no transfer from its training wording:** more varied phrasings
  before more steps.

## Workstream C: business capabilities

| Capability | Data (licence) | How it is checked |
| --- | --- | --- |
| Quotes, VAT, profit, stock, capacity, instalments | simulator and task generators, gold computed by code (no third-party text) | v3 pairs, held out |
| Business decisions: duplicate payment, overdue reminder, missing information, safety | new reviewed templates, distinct from v2's | v2 decision pairs |
| Customer service and conversation, English | core dialogues; OASST2 (Apache 2.0) and SmolTalk `smol-magpie-ultra` (Apache 2.0 for that subset, with the Llama 3.1 naming question DATA_MANIFEST.md leaves open), as in v7 | v2 free text, graded blind |
| Hebrew customer messages | depends on the Workstream A data decision; MASSIVE he-IL (CC BY 4.0) for intents | Hebrew v2 and v3 files once their text is reviewed; HeQ, Belebele, FLORES (evaluation only) |
| Receipts and invoices to JSON | CORD (CC BY 4.0), simulator invoices | a new held-out extraction set, to be built |
| The business simulator as a teacher | simulator rollouts once it exists (PR #17's plan) | the simulator evaluation design in `research/business-simulator-evaluation.md` |

Two rules for all of it:
- **Generators that write training text must not import the benchmark
  modules.** `test_datasets.py` checks this, now through indirect imports too.
- **Every new template set goes through the review sheets** (`model/review/`)
  before it is used.

## Model size and runs

The starting point, if the re-scoring gives no reason to change it, is the
320-wide, 8-layer architecture with the bigger vocabulary (about 13.2M
parameters). A wider model (512×8, 30.3M) only makes sense after a same-data
comparison. `model/README.md` projects about 130 minutes on a T4 at 12,000
steps, against 54 for the current size, and about 4.9 hours with fine-tuning
at the current size's exposure per parameter.

Candidate runs, each against the same frozen evaluation. Which run comes first,
and whether the tokenizer run comes at all, is decided from the re-scoring as
above:

| Run | Changes | Compared with | Proceed if |
| --- | --- | --- | --- |
| v9-T | tokenizer only (new bilingual vocabulary), same English data and schedule as v7-C | v7-C | English held-out loss in bits per character (not per token: the vocabularies differ) and v3/v2 English scores are not worse beyond run-to-run noise (measure noise with two seeds first) |
| v9-H | v9-T plus about 25% Hebrew pretraining text | v9-T | English stays within noise and Hebrew loss and Hebrew fit improve |
| v9-R | v9-H plus multi-step tool traces and contrast pairs (fine-tune) | v9-H and v8-B | v3 English pairs improve, held out, with no rise in null-check-like replies |
| v9-B | v9-R plus business decisions and customer service data | v9-R | v2 decision pairs and blind free-text grades improve, safety does not regress |

Each run records its commit, data hashes, tokenizer hash, steps, best
validation loss (per token and in bits per character) and the full re-scoring folder (`model/rescore_check.py
--checkpoints` must pass on it).

## What is not decided here

- Any change to the model, until the re-scoring results exist. The runs and
  the starting architecture above are candidates, not recommendations.
- The Hebrew dialogue data source.
- Whether the context grows beyond 256.
- Model width.
- Whether the business simulator's outputs become training data. That depends
  on the simulator existing and on its evaluation.
