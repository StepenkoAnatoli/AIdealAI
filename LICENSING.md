# Who owns what

The owner of this repository is **Anatoli Stepenko** (GitHub: StepenkoAnatoli).
[LICENSE](LICENSE) reserves all the rights he holds in it, subject to third-party
licences, applicable law and the terms of the services used: without his written
permission nobody may copy, use or sell any part he holds rights in. This page lists
what that covers and what it cannot cover. It is not legal advice; the points marked "lawyer" need one before a sale.

| Part | Owner and status |
| --- | --- |
| Aidal: the model code, training and evaluation tools, benchmarks and documentation | Anatoli Stepenko, all rights he holds reserved (parts written mostly by an AI may not be protected by copyright at all: see the lawyer points below). Code written with AI assistants was written at his direction for this project: Anthropic's consumer terms assign to the user whatever rights Anthropic has in Claude's output, and OpenAI's terms likewise assign their rights in the user's own output (not in the same output another user receives). |
| Model weights trained so far (v0 to v8-B) | Anatoli Stepenko's, but research-only and not for distribution: they learned from data with conditions of their own (POLICY.md section 4). |
| Future weights (v9 onwards) | Anatoli Stepenko's. To be freely sellable they must be trained only on data he owns or that is licensed for it (POLICY.md sections 2 and 3). |
| The Android app and desktop page | Anatoli Stepenko's code. From Android 0.009 they download and run no external model; the desktop chat runs only a local model its user names in `AIDAL_MODEL`. |
| Third-party code in the app | None from 0.009 (versions up to 0.008 contained llama.cpp and its JSON library, MIT, with their notices in the APK). |
| Datasets | Each keeps its own licence (model/DATA_MANIFEST.md). |
| The knowledge library | The lessons are Anatoli Stepenko's text, written with AI help. Text adapted from a share-alike source (27 of the 56 "open" sources are CC BY-SA or GFDL) must stay under that source's licence, so that part cannot be exclusively owned; each lesson lists its sources (knowledge/sources.json). |

Points for a lawyer before a sale:
- In many countries copyright needs a human author, so text or code written mostly by an AI may not be protected for anyone. Keep records of the owner's decisions, edits and selections.
- The AI vendors' terms on using their services or outputs to build competing models, for the account types used (POLICY.md, "Open, for the owner").
- The share-alike sources in the knowledge library, and the Llama and Qwen conditions on the existing checkpoints.
