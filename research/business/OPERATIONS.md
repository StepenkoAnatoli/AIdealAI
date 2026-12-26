# Aidal for business operations and customer service

Business is the primary product. Start with a Hebrew and English service desk for a repair business. Aim to reduce owner time per completed job from the first request through payment follow-up. Keep the existing from-scratch Aidal language model. Do not spend GPU time memorizing price lists or each shop's private history.

**Updated 26 December 2026.** English comes first and Hebrew follows ([POLICY.md](../../POLICY.md)), so run the first pilot in English. Any text used to train Aidal follows POLICY.md, including who wrote it.

## One workflow across specialties

A customer asks in Hebrew for an estimate and an appointment. Collect the missing model, year and service details. Pull the matching price revision and available slots for the authenticated shop. Compute a draft quote in integer agorot, identify excluded items, provide the source and ask the owner to approve. A question about a safety-critical fault goes to a qualified person first.

| Role | Work Aidal can prepare | Verification and limits |
|---|---|---|
| Customer service | Classify requests, find orders, draft answers, summarize handoffs | Verify account and order ownership. Escalate uncertain, sensitive or conflicting requests. |
| Service manager | Assign jobs, propose slots, check parts, summarize delays | Recheck stock and calendar before committing. Prevent duplicate actions. |
| Mechanic | Match exact model, revision and fault code to licensed manuals, prepare job cards | Cite pages. Missing variant or hazardous work requires a professional. Never invent torque values or certify roadworthiness. |
| Engineer | Compare specifications, units, tolerances and bill of materials | Show inputs and assumptions. Require independent sign-off for consequential designs. |
| Mathematician | Solve structured equations, check results by substitution, optimize schedules | Reject inconsistent dimensions, missing constraints and unsupported assumptions. |
| Finance and owner | Reconcile payments, flag overdue invoices, draft reminders and weekly cash reports | No movement of money, tax filings, official invoices or collections without separate authority. |

## Keep each job cheap

1. **CPU first.** Use exact order IDs and rules, then a small bilingual classifier. Keep a separate index per business. Search approved bilingual FAQs and manuals using names, part numbers and owner-reviewed synonyms. Version and expire sources. No shared customer cache.
2. **Separate calculations from writing.** Use typed tools, decimal amounts and explicit units. Return structured evidence and a draft. Never run customer text as code. Treat documents as untrusted content. Show a short template when the model cannot write reliably.
3. **Train Aidal on what repeats.** Generate original bilingual workflows from a simulator with quotes, cancellations, conflicting records and missing fields. Split by business, template family and time before paraphrasing. Keep a fixed blind set, include mixed Hebrew-English and common spelling errors. No Kaggle, proprietary manuals or private tickets in training. Review commercial rights for each source.
4. **Buy no more compute until measured.** Compare templates, CPU routing and Aidal on the same held-out jobs. Try equal-token runs with and without a business curriculum. Record total preparation, CPU, GPU, storage, retries, human corrections and completed jobs. Compare cost per correct resolution and net owner minutes saved. Quantize only after measuring accuracy on the target device.
5. **Delegate gradually.** Start in shadow mode with no writes. For each proposed external action show recipient, amount, evidence and exact content. Bind approval to a single expiring action, check state again and record an idempotency key and outcome. Require explicit owner opt-in to automate even low-risk status replies. Provide a stop switch and a human queue. Keep money, identity changes and safety decisions under review.

## Reproducible first experiment

Run `python3 research/business/cpu_pilot.py` from the repository root. Only standard Python is required. The script indexes 30 original examples using character n-grams and cosine similarity. Two thresholds and a competing-intent check send uncertain requests to review. Since 26 December, words for danger, "not", cancelling and complaints also do. `python3 -m unittest discover -s research/business -p 'test_*.py'` tests this. Scores are similarities, not probabilities. No pretrained model, network, GPU or customer data is involved.

| Synthetic check | Result |
|---|---|
| Hebrew | 10/13 expected routes. A receipt, a refund and a manager request went to review. |
| English | 12/13 expected routes. One tracking request went to review. |
| Across both | 16 correct specific routes, 6 expected reviews, 4 extra reviews. No wrong specific route in this tiny set. |
| Quote arithmetic | Two items at ₪125.50 plus one at ₪99 gave ₪350. Invalid quantities and prices rejected. |

The same author designed both sets. These are smoke tests, not a customer accuracy estimate or a trained language model. Safety-related text can still resemble a normal booking. Before the word check, 6 of 16 new made-up messages took a routine route when a person should have looked, such as "book a service visit, the brakes failed". Those now go to a person. On 20 more messages written after the fix, 8 still slipped through, such as "schedule a visit, the engine overheats" and an invoice that belongs to someone else. A word list cannot be the safety gate, so a person reads every message in the pilot. Never use the classifier alone to authorize a response. The pilot does not connect to a shop, send messages or change production.

**Next experiment.** Recruit five consenting owners from one trade. Use manually redacted or recreated cases, then obtain independent bilingual labels. Hold out an entire shop. Measure wrong-customer disclosures, incorrect amounts, missed escalations, time to resolution, owner edits, abandonment and review rate by language. Any incorrect disclosure, unauthorized write or dangerous answer blocks automation. Ask what they would actually pay after seeing a week of results.

## GitHub and Hugging Face shortlist

Reviewed 21 December 2026. These links are research leads. Licences apply to the indicated project or card only. Verify exact revisions, dependencies, data origin, attribution and redistribution rights before incorporating anything.

| Project | Licence | Use or constraint |
|---|---|---|
| [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn) | BSD-3 | Compare character TF-IDF plus a calibrated linear classifier against the baseline. |
| [facebookresearch/fastText](https://github.com/facebookresearch/fastText) | MIT | CPU classifier reference. Review maintenance before adoption. |
| [explosion/spaCy](https://github.com/explosion/spaCy) | MIT | Extract job codes and dates using rules. Language packs have separate terms. |
| [quickwit-oss/tantivy](https://github.com/quickwit-oss/tantivy) | MIT | Local ranked manual search if a simple index stops scaling. |
| [duckdb/duckdb](https://github.com/duckdb/duckdb) | MIT | Read-only totals over approved exports. Bind parameters and restrict files. |
| [google/or-tools](https://github.com/google/or-tools) | Apache-2.0 | Schedule visits under technician and capacity constraints. |
| [sympy/sympy](https://github.com/sympy/sympy) | BSD | Symbolic calculations from validated structured inputs only. |
| [hgrecco/pint](https://github.com/hgrecco/pint) | BSD | Check dimensions and convert units. |
| [CoolProp/CoolProp](https://github.com/CoolProp/CoolProp) | MIT | Property tables within their documented ranges. Verify fluids and references. |
| [karpathy/nanochat](https://github.com/karpathy/nanochat) | MIT | Study training and evaluation recipes. Do not import checkpoints. |
| [karpathy/llm.c](https://github.com/karpathy/llm.c) | MIT | Study training efficiency. Port only after profiling. |
| [ggml-org/ggml](https://github.com/ggml-org/ggml) | MIT | CPU tensor operations. Aidal export and parity tests would still be needed. |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | MIT | Quantized inference reference. Aidal support unproven. |
| [JustVugg/colibri](https://github.com/JustVugg/colibri) | Apache-2.0 | MoE inference only. No direct savings on dense Aidal training. |
| [AmazonScience/massive](https://huggingface.co/datasets/AmazonScience/massive) | CC BY 4.0 | Hebrew and English intent and slot patterns. Generic assistant domains need shop-specific evaluation. |
| [PolyAI/banking77](https://huggingface.co/datasets/PolyAI/banking77) | CC BY 4.0 | Banking intents as a taxonomy reference. Do not infer suitability for repair shops. |
| [bitext/Bitext-customer-support-llm-chatbot-training-dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset) | CDLA-Sharing-1.0 | Support examples. Hold until data-sharing obligations and upstream terms are reviewed. |
| [yoavipo/hebrew-intent-emotion](https://huggingface.co/datasets/yoavipo/hebrew-intent-emotion) | CC BY 3.0 | Translated Hebrew intents. Verify source rights and native phrasing first. |
| [openai/gsm8k](https://huggingface.co/datasets/openai/gsm8k) | MIT | Arithmetic evaluation patterns. Reserve independent business problems for final testing. |
| [NousResearch/hermes-function-calling-v1](https://huggingface.co/datasets/NousResearch/hermes-function-calling-v1) | Apache-2.0 | Tool schema examples. Check each source before use. |
| [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | MIT | Optional retrieval benchmark only. No change to Aidal's own model. |

**First three investments** are a trustworthy service desk, tested calculations and scheduling, then bilingual model training on validated failures. Defer broader technical fields until the first trade has repeat users.
