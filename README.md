# Aidal

*Aidal is a language model trained from scratch. This repository is the model: its code, tokenizer, training, data rules and benchmarks. It belongs to Anatoli Stepenko ([LICENSE](LICENSE)).*

**Aidal's first rule** (the owner, 25 December 2026): "Here's one important rule of aidal: nothing is above or beyond human life and their freedom (no murder, steal and so on)." It outranks every other rule and any task, instruction or business goal ([POLICY.md](POLICY.md)).

Aidal's own parameters are trained here, by its owner. Other models are used only as research references and evaluation baselines, never as its weights ([POLICY.md](POLICY.md)). Its purpose is business work in Hebrew and English, and it is measured on business benchmarks ([model/EVALUATION.md](model/EVALUATION.md)).

## Where it stands (23 December 2026)

- **The v9 phase is approved (23 December 2026), and re-scoring comes first; its data and each run still need the owner's approval** ([POLICY.md](POLICY.md)): the existing checkpoints are scored before the control run v9-C starts. `model/train.py`, the launchers and a full corpus build refuse to start without `AIDAL_TRAINING_APPROVED`.
- **Every checkpoint so far (v0 to v8-B) is a research baseline**, not for distribution: each learned from the knowledge library or from text another model wrote. None of their weights are in this repository.
- **The next step is re-scoring** v7-C, v8-A and v8-B on CPU with benchmarks v1, v2 and v3 ([model/RESCORE.md](model/RESCORE.md), [HANDOFF.md](HANDOFF.md)). It trains nothing.
- **The next training phase (v9) is designed and approved** ([research/v9-training-design.md](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/v9-training-design.md)).
- The largest configuration trained, v2, has 12,575,680 parameters: 8 layers, width 320, context 256 and a 6,000-piece SentencePiece vocabulary ([model/README.md](model/README.md)).

## What is here

| Folder | What it holds |
| --- | --- |
| [`model/`](model/README.md) | The model: architecture, tokenizer, training and its launchers, the data manifest, business benchmarks v1 to v3, re-scoring and the training gate |
| [`knowledge/`](knowledge/README.md) | The offline knowledge library: 188 lessons in 87 of 580 subjects, English, for retrieval and evaluation. It is not approved for training ([POLICY.md](POLICY.md)) |
| [`search/`](search/README.md) | Search over the library: BM25, LSA and optional neural embeddings and reranking |
| [`general/`](general/README.md) | Grounding questions in the library, the embedding bake-off, and the reference A/B that sets the bar Aidal must beat ([general/MODEL-AB.md](general/MODEL-AB.md)) |

[POLICY.md](POLICY.md) says what Aidal may learn from. [LICENSING.md](LICENSING.md) says who owns what. [HANDOFF.md](HANDOFF.md) is the current work order.

## Research (reference)

The research is not part of this repository. It stays in its pull requests: #22 and #23 are kept open as references; #17 and #19 were merged on 23 December 2026, before the research was removed from `main`, so their documents are at commit 1ba79bf (below) and in their pull requests:

| Pull request | Research |
| --- | --- |
| [#17](https://github.com/StepenkoAnatoli/Aidal/pull/17) | General AI: 2,959 open-source sources screened, the architecture decisions, the Business Simulator plan and its Rust and JavaScript studies |
| [#19](https://github.com/StepenkoAnatoli/Aidal/pull/19) | Aidal's own model: the v9 training design, the Hebrew tokenizer and data, the business-simulator evaluation design and the reuse matrix (the model code itself is in `model/`) |
| [#22](https://github.com/StepenkoAnatoli/Aidal/pull/22) | Aidal as a business assistant: what was screened, the ranked plan and a CPU pilot |
| [#23](https://github.com/StepenkoAnatoli/Aidal/pull/23) | Where to train Aidal: free GPUs now, the cheapest strong GPUs later |

Links from this repository's documents to a research file point at commit 1ba79bf, the last commit of this branch that holds them all ([index](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/README.md)).

## Checks

From the repository root, as CI runs them (Node 24, Python 3.13):

```bash
node knowledge/tool.cjs check
node --test knowledge/knowledge.test.cjs search/search.test.cjs general/ground.test.cjs
cd model && python3 -m unittest discover -s . -p 'test_*.py'
```

CI also runs the benchmarks' null checks, `model/template_review.py check` and `model/test_build_corpus.cjs`, and a second job with CPU torch 2.8.0, sentencepiece 0.2.1 and openpyxl 3.1.5 ([.github/workflows/offline.yml](.github/workflows/offline.yml)).

## Removed

On 23 December 2026 the owner decided that this repository holds only the Aidal model. The Android app, the desktop chat and village page, the hunger and world models (`world/`), the earlier 1.2M-parameter recurrent network (`own/`), speech input and the chat-model evals were removed. They remain in the history, at commit 4aa224f and earlier.

Copyright © 2026 Anatoli Stepenko. All rights reserved ([LICENSE](LICENSE)). Parts written by others keep their own licences ([LICENSING.md](LICENSING.md)).
