# Aidal model independence and training policy

**Status (23 December 2026):** the default in force for all work on this
repository until the owner confirms or changes it. The owner's founding rule is
unchanged: "Aidal must retain its own independently trained model parameters.
External models can be used as research references and evaluation baselines,
not as a replacement for Aidal's own model." This file says what that rule
means for training data, checkpoints and products. It was drafted from a
whole-repo review and a GPT review on 23 December 2026. Strict independence was
chosen as the default because it is the only choice that can be relaxed later
at no cost: no training is approved, and the next run (v9) is a new
pretraining run.

This policy takes precedence over older plans. Documents that say otherwise
(`research/OWN-MODEL.md`, `research/DECISIONS.md` sections 2, 3 and 8) are
kept for history and are marked superseded.

## 1. Aidal's parameters are its own

Aidal is the TinyLM in `model/`, initialised at random and trained by the owner.
It never incorporates, fine-tunes, merges, adapts or distils another model's
parameters.

## 2. External models

External models (GPT, Claude, Llama, Qwen, Gemma and others) may be used as
research references, evaluation baselines, reviewers and development tools.
Their outputs never enter Aidal's training data. This covers generated examples,
synthetic replies, corrections, and text a model drafted and a person then
edited. A written exception (section 7) is the only way to change this.

## 3. What training data may be used

Each source must have:
- recorded provenance: where it came from, which revision, who wrote it;
- a licence that allows commercial use, or a documented legal basis;
- no condition incompatible with distributing Aidal under its own name.

Human-written text in which an AI assistant only corrected spelling or format
counts as human-written; record the help where it matters. Being publicly
accessible does not make text eligible.

## 4. Existing checkpoints

v7-C trained on Smol-Magpie-Ultra, which Llama 3.1 405B Instruct generated (the
Llama 3.1 licence's section 1.b.i puts naming conditions on distributed models
trained on Llama output). v8-A and v8-B are fine-tuned from v7-C. All three are
kept, and re-scored as **research baselines only, not for distribution**.
Every checkpoint records its parent, data and configuration
(`model/DATA_MANIFEST.md`).

## 5. Text written with AI assistants

- The benchmark templates (written by Claude) are evaluation text and are never
  trained on (`model/template_review.py`).
- The knowledge library (`knowledge/`) is a separate educational and research
  resource. Its lessons were written with Claude's help and cite sources with
  mixed licences, so it is not approved for Aidal training.
- The 31 core dialogues and the v8 training templates have no recorded author.
  They are not used for new training until the owner records who wrote them.

## 6. Products that use external models

The Android app (Qwen3 weights with two adapters) and desktop chat (Ollama
`qwen2.5:1.5b`) are separate products that use external models. They are
labelled as such and are never presented as running Aidal. `own/` is an earlier
experiment (a 1.2M-parameter recurrent network), not Aidal.

## 7. Exceptions

An exception is written down before it is used. It records what data or model it
covers, why, its licence and technical consequences, its effect on Aidal's
independence and distribution, and the owner's approval. An exception that would
change what Aidal is requires the owner to revise the founding rule instead.

## Open, for the owner

- Whether this strict default becomes the permanent rule, or a temporary one
  (parameter independence with permitted external data).
- A repository licence: none is added until it is decided who owns what. Code,
  model weights, datasets and the knowledge library may need different licences.
- Legal review is needed only before distributing a checkpoint, choosing a
  repository licence or publishing the knowledge library for reuse.
