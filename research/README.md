# General-AI research · December 2026

Goal set by the owner: keep AIdealAI's main idea — a local AI with editable principles,
asking how a society can prevent cruelty and give people born into poverty more freedom —
and expand it into a much more general AI, as good and smart as GPT or Claude, using only
open-source-licensed work from GitHub and Hugging Face that we can use, copy or adapt.
This repo's own rule is stricter and wins: only material whose licence allows commercial
use, with its source recorded (see `CLAUDE.md` and `knowledge/README.md`).

For Aidal, the project's own model, [POLICY.md](../POLICY.md) (23 December 2026) is
stricter again and wins over every document here: no other model's output enters its
training. Reports below that recommend adapters, distillation, synthetic or translated
training data are marked superseded for Aidal; their notes on the apps, which use
external models, still apply.

## What was screened

`screened.csv` is the auditable record: **2,959 deduplicated entries** screened on
2026-12-20 — 1,841 GitHub repositories, 718 Hugging Face models, 300 datasets and
100 Spaces — each with URL, licence as reported by GitHub/Hugging Face, a licence class,
stars/downloads and the categories that surfaced it. `screen_sources.py` is the screening
script (32 GitHub topic/keyword searches, 12 Hugging Face API queries; top 100 by
stars/downloads each, then deduplicated). Stars and downloads are popularity, not quality;
they only decided what got a closer look.

Licence classes in the CSV:

| Class | Count | Meaning for AIdealAI |
| --- | ---: | --- |
| `permissive` | 2,057 | MIT/Apache-2.0/BSD/CC-BY/CC0/ODC-BY/MPL/EPL etc. Copy/adapt allowed with attribution and notices. Still check the actual licence file before copying. |
| `copyleft` | 168 | GPL/AGPL/CC-BY-SA. Commercial use allowed, but distributing derivatives carries share-alike obligations. Pattern-only unless we deliberately accept the obligations for a separate component. |
| `restricted-or-unknown` | 734 | No licence, `NOASSERTION`, non-commercial, or a custom licence (Llama, older Gemma, OpenRAIL, fair-code…). Do not copy. Some may be usable as a separately downloaded model under their own terms; that is a different decision, recorded per item. |

A licence tag is a lead, not proof. Several traps found in this pass are listed in
`DECISIONS.md` §7: permissive-looking families with one research-only size, datasets
whose card licence contradicts their subsets, and apps that are source-available rather
than open source.

## Deep dives

Three shortlist reports, each with candidate tables (URL, licence, fit, adopt/adapt/reject):

- [`models-inference-training.md`](models-inference-training.md) — open-weight models by
  device tier, Hebrew, inference engines, quantization, training stacks.
- [`agents-rag-memory-evals.md`](agents-rag-memory-evals.md) — agent core, tools/MCP,
  retrieval, memory, safety, evaluation suites and thresholds.
- [`products-data-simulation.md`](products-data-simulation.md) — general-assistant UX to
  learn from, document/vision/speech, training datasets and Hebrew strategy, simulation.
- [`simulator-rust.md`](simulator-rust.md) (2026-12-22) — Rust for the future business
  simulator: Rayon and deterministic parallel runs, WebAssembly, Android, PyO3 and
  licences. Research only; nothing ported.
- [`simulator-js-vs-rust-benchmark.md`](simulator-js-vs-rust-benchmark.md) (2026-12-22) —
  proposed JavaScript-versus-Rust comparison on identical workloads, with an output
  digest that must match before any timing counts. Not run.
- [`simulator-implementation-plan.md`](simulator-implementation-plan.md) (2026-12-22) —
  order of work for the business simulator: the JavaScript reference engine, a
  determinism contract shared with a Rust prototype, and the performance
  comparison on the existing engine and then on the business engine. Plan only.

Later reports (22 December 2026 unless marked):

- [`OWN-MODEL.md`](OWN-MODEL.md) — the first plan for a model of our own (superseded by POLICY.md).
- [`external-research-v8.md`](external-research-v8.md) — commercially usable resources for v8
  (superseded for Aidal's training).
- [`hebrew-tokenizer-and-data.md`](hebrew-tokenizer-and-data.md) — a bilingual tokenizer
  measurement and Hebrew data licences (superseded in part).
- [`business-simulator-evaluation.md`](business-simulator-evaluation.md) — how a future
  simulator should measure Aidal (design only).
- [`v9-training-design.md`](v9-training-design.md) — the next training phase (design only;
  nothing trained).
- [`reuse-matrix.md`](reuse-matrix.md) — what can be reused from the owner's other projects.

[`DECISIONS.md`](DECISIONS.md) is the synthesis: the architecture we will build, model
tiers, what we adopt/adapt/reject, the eval gates a change must pass, and the roadmap.
[`models.json`](models.json) is the machine-readable model-tier decision; every candidate
is `candidate`, not a default, until it passes the eval gate in DECISIONS §6.

## First implemented step

[`../general/`](../general/README.md) grounds desktop chat in the offline knowledge
library with citations, measured by `node general/eval.cjs`. It is deliberately the
smallest complete step: retrieval + citation discipline is the highest-leverage general
upgrade that needs no new model, no download and no licence risk.
