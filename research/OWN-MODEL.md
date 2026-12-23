# Path to our own model

> **Superseded (23 December 2026).** Aidal is now a model trained from scratch with its own parameters ([POLICY.md](../POLICY.md), [model/README.md](../model/README.md)). The plan below (adapters on an open base model, distillation from teacher models) no longer applies. It is kept as history and authorises no training.

Owner's question (2026-12-20): can't we create our own model instead of using other
models? Answer recorded here so the decision is auditable, not just a chat opinion.

## Three meanings of "our own model"

1. **Foundation model from scratch — not yet.** A competitive ~2B model needs
   trillions of training tokens (Chinchilla-optimal alone is ~40B tokens for 2B
   parameters; modern small models train far beyond that), thousands of GPU-days,
   and a large permissively-licensed corpus. The binding constraint for AIdealAI is
   data, especially Hebrew: there is no clean, large, commercial-use Hebrew corpus
   to train on, and this repo's rule is commercial-use licences only. Training from
   scratch today would produce a model far worse than the open engines and spend
   the budget that makes the product good.
2. **An open engine made truly ours — the plan.** Continued pre-training and
   fine-tuning (adapters first, then fuller training) of an Apache-2.0/MIT base on
   AIdealAI's own data: Hebrew, editable principles, library-grounded cited
   answers, tool use, world simulation. The resulting weights, behaviour and name
   are ours. This is how most production "own models" are actually built.
3. **Small specialist models from scratch — within reach now.** Embedders,
   rerankers, honesty/safety classifiers, simulation policy models. Small enough
   to train on our own data, and they are where principles get enforced
   deterministically instead of by prompt.

## Name

**Aidal** — named by the owner 2026-12-21. Checked: "Aida" is used by several AI
assistants; "Aidal" has no AI assistant/model using it (web/GitHub/Hugging Face
search 2026-12-21).

## Owner decision (2026-12-20)

Create our own model. From other models we learn, take and adapt what we need and
can (architecture, tokenizer, training recipe, distillation teachers under
commercial-use licences) to make ours the best. The Qwen/Gemma comparison is kept
for reference: it tells us which engine to learn from and what bar our model must
beat, category by category.

Principles reframed (owner decision 2026-12-21): general helping first; nothing
illegal; keep people safe; best possible answers to anyone who asks. The earlier
poverty-prevention focus becomes one application, not the centre. Eventual
ambition: a GPT/Claude-class model of our own.

English first (owner decision 2026-12-20): corpus, tokenizer and evals focus on
English now; Hebrew returns in a later phase with a real Hebrew corpus.

## Roadmap

- **Phase 0 (done):** pick the engine by measurement, not marketing —
  embedding bake-off (`general/BAKEOFF.md`), phone model A/B (`general/MODEL-AB.md`).
- **Phase 1:** LoRA adapters per task/language on the chosen base (principles,
  Hebrew dialogue, tool-JSON), DPO/KTO on preference pairs, eval-gated against the
  19 honesty/kindness checks and the EN/HE golden sets. No adapter ships if it
  regresses a gate.
- **Phase 2:** distillation from MIT teachers (DeepSeek-V4.1-Flash, GLM-5.3-Flash —
  future option, owner decision 2026-12-20) into the phone student; build the
  Hebrew SFT dataset by translating permissive English data with an Apache-2.0
  teacher plus HeQ/Aya-HE/human data, with a DATA_MANIFEST recording every source
  and licence.
- **Phase 3:** own specialist models (embedding/reranker/classifiers) trained from
  scratch or fine-tuned, shipped precomputed where possible.
- **Phase 4 (only with funding, data and users):** revisit a from-scratch
  foundation model. Revisit triggers: a permissive EN/HE corpus of sufficient
  size, compute budget for a multi-trillion-token run, and evidence the product
  needs weights no open licence can provide.

## Rules that do not change

- Commercial-use licences only, source recorded for everything copied or trained on.
- No training on proprietary-teacher outputs (GPT/Claude terms restrict it; it would
  also break the offline/privacy core).
- Every model change is eval-gated: Hebrew, tool-JSON validity, honesty checks,
  speed/thermal on a real phone, download size stated before use.
