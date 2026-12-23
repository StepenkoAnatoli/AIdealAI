# Who wrote the text Aidal could learn from

GPT's recommendation, accepted by the owner on 23 December 2026: text whose author is not
recorded is quarantined. It is not training data until the owner records who wrote it
([POLICY.md](../POLICY.md) sections 3 and 5). This page lists every set of text in this
repository that a training run could read, with what is recorded about its author. It
does not cover code: the training and evaluation code is the owner's
([LICENSING.md](../LICENSING.md)), and code is not training text.

| Text | Where | Author, as recorded | For training |
| --- | --- | --- | --- |
| The core dialogues (31, per [DATA_MANIFEST.md](DATA_MANIFEST.md)) and their paraphrase variants | `build-corpus.cjs` | Not recorded | **Quarantined** until the owner records the author |
| The v8 business-simulation templates | `business_sim_v8_legacy.py` | Not recorded ([DATA_MANIFEST.md](DATA_MANIFEST.md), v8-A and v8-B) | **Quarantined** until the owner records the author; the file also has known defects |
| v8-A's arithmetic rows and v8-B's tool-call rows | built by `v8.py` and `v8b.py` | Computed by code; the authorship of their wording is not recorded | **Quarantined** with the v8 templates |
| The v1 business templates | `business_templates.py` | Claude, at the owner's request (`template_review.model_drafted`) | **Never** (POLICY.md sections 2 and 5), even after review |
| The v2 and v3 benchmark templates | `bench_v2_templates.py`, `bench_v3_templates.py`, `bench_v2_freetext_cases.py` | Claude, at the owner's request | **Never**: benchmark text, held out (`template_review.held_out`) |
| The knowledge library's lessons | `../knowledge/fields/` | Written with Claude; lesson commits credit Claude ([DATA_MANIFEST.md](DATA_MANIFEST.md)) | **Not approved** (POLICY.md section 5) |
| OASST2 | downloaded, not in the repository | People (OpenAssistant), Apache 2.0 | Allowed under section 3, once recorded in DATA_MANIFEST.md for the run |

To release a quarantined set, the owner writes its author and the date in the "Author"
column here, and the run's record quotes that line. A set written by a model stays out
whatever its review status: recording the author does not change what POLICY.md says
about model-written text.
