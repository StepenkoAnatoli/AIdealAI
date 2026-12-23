# Who wrote the text Aidal could learn from

GPT's recommendation, accepted by the owner on 23 December 2026: text whose author is not
recorded is quarantined. It is not training data until the owner records who wrote it
([POLICY.md](../POLICY.md) sections 3 and 5). This page lists the sets of text earlier runs
trained on or a training run could be built from, with what is recorded about their authors,
and the evaluation text, which never trains. Which sources a run may use is enforced by
[`datasets.lock.json`](datasets.lock.json): `train.py` refuses a record from any source not
approved there. It does not cover code: the training and evaluation code is the owner's
([LICENSING.md](../LICENSING.md)), and code is not training text.

| Text | Where | Author, as recorded | For training |
| --- | --- | --- | --- |
| The core dialogues: 31 records, 29 distinct texts, the paraphrases included (`node model/build-corpus.cjs --core-only`, 23 December 2026) | `build-corpus.cjs` | Not recorded | **Quarantined** until the owner records the author |
| The v8 business-simulation templates | `business_sim_v8_legacy.py` | Not recorded ([DATA_MANIFEST.md](DATA_MANIFEST.md), v8-A and v8-B) | **Quarantined** until the owner records the author; the file also has known defects |
| v8-A's arithmetic rows and v8-B's tool-call rows | built by `v8.py` and `v8b.py` | Computed by code; the authorship of their wording is not recorded | **Quarantined** with the v8 templates |
| The v1 business templates | `business_templates.py` | Claude, at the owner's request (`template_review.model_drafted`) | **Never** (POLICY.md sections 2 and 5), even after review |
| The v2 and v3 benchmark templates | `bench_v2_templates.py`, `bench_v3_templates.py`, `bench_v2_freetext_cases.py` | Claude, at the owner's request | **Never**: benchmark text, held out (`template_review.held_out`) |
| The knowledge library's lessons | `../knowledge/fields/` | Written with Claude; lesson commits credit Claude ([DATA_MANIFEST.md](DATA_MANIFEST.md)) | **Not approved** (POLICY.md section 5) |
| Evaluation and test text: `eval/`, `eval-cases.jsonl`, the scorer-label files, `eval/v3/adversarial/`, `../general/golden.json`, `../general/questions.json`, `../search/questions.json` | in the repository | Not recorded here, apart from the benchmark templates above | **Never**: evaluation text, held out |
| OASST2, v9 filter (`oasst2-v9`) | downloaded by `build_v9_english.py` | People (OpenAssistant), Apache 2.0; kept only with synthetic=false, no model name, not deleted and a passed review recorded, as GPT advised; that is the dataset's record, not proof, so GPT also advises a manual sample audit | **Pending** in `datasets.lock.json` until the owner approves it |
| ABCD (`abcd-v9`) | downloaded by `build_v9_english.py` | People: crowdworkers in pairs (Expert Live Chat), MIT repository licence | **Pending** in `datasets.lock.json`; whether MIT covers the data file is to be confirmed |
| Project Gutenberg books (`gutenberg-v9`) | downloaded by `build_v9_english.py` | Published authors dead by 1955; public domain in the US and in Israel | **Pending** in `datasets.lock.json` |
| Taskmaster-1 (`taskmaster1-v9`) | copied from a clone at a pinned commit by `build_v9_english.py pin --taskmaster` | People: self-dialogs written by crowdworkers; spoken dialogs between crowdworkers and trained call-centre operators, the users' turns transcribed (method not stated) and checked by people. CC BY 4.0, Google LLC; the credit, licence link and changes are in [DATA_NOTICE.md](DATA_NOTICE.md), which every checkpoint carries | **Pending** in `datasets.lock.json` |
| MultiWOZ 2.2 (`multiwoz22-v9`) | copied from a clone at a pinned commit by `build_v9_english.py pin --multiwoz` | People: crowdworkers in pairs (Budzianowski et al., EMNLP 2018); version 2.2 by Zang, Rastogi, Sunkara, Gupta, Zhang and Chen (NLP4ConvAI, ACL 2020) corrected the annotations. Only the utterances are used; the dialogue-act file, partly filled in by a T5 model, is not. MIT repository licence for the toolkit, Apache 2.0 on the author's Hugging Face card | **Pending** in `datasets.lock.json`; which licence covers the dialogues is to be settled |
| OASST2, v7 filter (`oasst2`) | downloaded by `v7.py` | People, but the filter keeps rows marked synthetic | **Barred** |
| Smol-Magpie-Ultra, FineWeb-Edu | downloaded by `v7.py` | A language model; web pages | **Barred** (POLICY.md) |

To release a quarantined set, the owner writes its author and the date in the "Author"
column here, and the run's record quotes that line. A set written by a model stays out
whatever its review status: recording the author does not change what POLICY.md says
about model-written text.
