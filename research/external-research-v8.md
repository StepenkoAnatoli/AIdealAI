# Aidal v8 external research — commercially usable resources

> **Superseded for Aidal's training (23 December 2026).** [POLICY.md](../POLICY.md) keeps model-written, synthetic, distilled and machine-translated text out of Aidal's training, and Aidal takes no adapters or base weights. Its training-data suggestions that are model-generated (for example Hermes and Glaive tool-call sets) do not apply. It is kept as history and authorises no training.

Date: 2026-12-22. Scope: 12.58M-param from-scratch LM, own SentencePiece
vocab 6,000, ctx 256, English now / Hebrew next, commercial sale intended,
free compute only (Modal L4 credits). Licence verdicts checked 2026-12-22
against GitHub/HF API metadata and dataset cards unless marked otherwise.
Rule applied: commercial use must be explicit; attribution/share-alike and
upstream-content caveats are flagged, not waved through.

## Top recommendations (ranked by business-task payoff per dollar)

1. **Stop asking the LM to do arithmetic. Train tool selection, execute
   deterministically.** v7-C failed 17+25, 38+46, 93−28. A 12.58M model
   will keep failing raw multi-digit arithmetic; a calculator tool will
   not. Train Aidal to emit one-line JSON tool calls
   (`{"tool":"calc","expr":"17+25"}`), validate against a JSON schema,
   execute in Python/`Decimal`, then verbalise the returned result.
   Generate unlimited verified arithmetic/business-calculation examples
   from the business simulator (quotation totals, VAT, gross profit,
   duplicate-payment checks) — gold answers computed by code, zero
   licence risk, exactly the target distribution. Use GSM8K (MIT, train
   split only) as format/reasoning-pattern data, not as the arithmetic
   teacher; keep its test split untouched for evaluation.
2. **CPU intent router in front of the LM.** fastText (MIT) or
   scikit-learn (BSD-3-Clause) TF-IDF char-ngram logistic regression,
   trained on MASSIVE en-US+he-IL and Banking77 (both CC BY 4.0), routes
   customer messages to {book, order-status, complaint, price-quote,
   invoice, human-escalation, general-chat} with a confidence threshold
   and abstention to human/LM. This is milliseconds on CPU, trains in
   minutes for free, and covers the highest-volume customer-service
   decisions more reliably than the 12.58M LM. MASSIVE he-IL gives
   19,521 Hebrew utterances with 60 intents + 55 slot types — the single
   best licensed Hebrew business-adjacent NLU resource found.
3. **Hebrew data: FineWeb-2 `heb_Hebr` slice + MASSIVE he-IL + HeQ.**
   FineWeb-2 is ODC-BY 1.0 (attribution; Common Crawl terms also apply;
   ODC-BY covers the database, not rights in individual pages — same
   posture as the FineWeb-Edu already in use). Hebrew subset is large
   (~14.5M documents); sample a small filtered slice (e.g. 20–50k docs)
   for v8-C. HeQ (`Etelis/HeQ_v1`, CC BY 4.0) is SQuAD-style Hebrew QA —
   use for eval and small SFT, not bulk pretraining. Before any Hebrew
   training, measure tokenizer fertility: vocab 6,000 trained on English
   will byte-fallback Hebrew into ~2 bytes/char, roughly tripling Hebrew
   sequence length vs English and wasting the 256-token context. Options
   in order: (a) retrain tokenizer on EN+HE mix with vocab 8–12k and
   accept checkpoint incompatibility (new version line), (b) keep 6k and
   accept Hebrew as retrieval/router language only. Do not silently mix
   Hebrew into the current tokenizer and call it bilingual.
4. **Invoice/receipt extraction: CORD only.** `naver-clova-ix/cord-v2`
   is CC BY 4.0 (800 train receipts, parse labels: item name/price/qty,
   tax, total). Convert its text+parse labels into JSON-extraction SFT
   examples. Reject FUNSD (non-commercial/research), SROIE (ICDAR
   research-only, no clear licence), DocILE (research access by form),
   RVL-CDIP (research-only). FATURA licence reports conflict (CC BY 4.0
   vs CC BY-NC 4.0 in different mirrors) — reject until verified at the
   original Zenodo record. Primary invoice training data should be
   simulator-generated Hebrew/English invoices with exact gold JSON.
5. **Scheduling/optimisation: OR-Tools CP-SAT (Apache-2.0).** Appointment
   rescheduling, mechanic/room capacity, delivery routing and inventory
   reorder constraints are constraint problems, not LM problems. Aidal
   extracts entities → CP-SAT solves → Aidal explains. Same pattern for
   DuckDB (MIT) over business CSV/Parquet (reconciliation, duplicate
   detection, cash-flow aggregates — SQL is exact and auditable),
   SymPy (BSD) for symbolic/unit algebra, Pint (BSD-style) for unit
   conversion in engineering answers.
6. **Structured output by construction, not hope.** Grammar-constrained
   decoding guarantees parseable JSON from a tiny model: llama.cpp GBNF
   (MIT) if inference moves there, Outlines (Apache-2.0) or XGrammar
   (Apache-2.0, verify at pin time) in Python, or a small own
   JSON-schema-subset logit masker (no dependency, full control, fits
   the own-model rule). Train tool-call format from Hermes
   function-calling v1 and Glaive v2 (both Apache-2.0 cards) **filtered
   and rewritten to Aidal's own tool set** — raw Hermes/Glaive teach
   other people's tools and verbose schemas that overflow ctx 256.
   Caveat: both datasets are synthetic and their upstream generation
   provenance is not fully documented on the cards; treat as format
   examples, prefer simulator-generated tool calls for the bulk.
7. **Training efficiency from modded-nanogpt/nanochat (both MIT).**
   Already adopted: QK-norm, RoPE. Worth controlled tests at 12.58M:
   Muon on GPU (dropped on CPU for speed; on L4 the calculus flips),
   ReLU² vs SwiGLU, batch-size ramp, sequence packing (ctx 256 with
   short dialogues wastes padding), bf16 autocast on CUDA (L4 supports
   bf16; current FP32 CUDA is leaving ~2× on the table), torch.compile.
   nanochat's useful lesson is process, not code: single depth dial,
   pretrain → midtrain (domain data) → SFT staging, which maps directly
   onto v8-A/B/C. llm.c (MIT) is reference only; CUDA kernels are
   over-engineering at this scale/budget.
8. **Retrieval: Tantivy (MIT) or existing SQLite FTS5+vec.** Tantivy is
   a fast Lucene-style Rust engine; embedding it adds a Rust dependency
   to a JS/Python stack. Only adopt if Hebrew retrieval (19/150 top-5
   fallback vs 140/150 English-gloss) needs its tokenizers/fuzzy
   matching; first fix Hebrew tokenization/normalisation (strip nikud,
   normalise sofit forms — HeQ scoring does exactly this) in the
   existing stack and re-measure.

## Licence verdict table

### Code / tools — all commercial-OK
| Resource | Licence | Use for Aidal |
|---|---|---|
| karpathy/nanochat | MIT | staging recipe reference |
| karpathy/llm.c | MIT | reference only |
| KellerJordan/modded-nanogpt | MIT | Muon, ReLU², schedule tricks |
| JustVugg/colibri | Apache-2.0 | later teacher-tier inference; irrelevant to dense 12.58M training |
| DuckDB | MIT | business SQL: reconciliation, duplicates, aggregates |
| SymPy | BSD | symbolic maths tool |
| Pint | BSD-style (GitHub NOASSERTION; check LICENSE at pin) | unit conversion |
| Google OR-Tools | Apache-2.0 | CP-SAT scheduling/routing |
| Tantivy | MIT | optional retrieval upgrade |
| fastText | MIT (pretrained vectors CC BY-SA 3.0 — do not ship vectors) | intent router; train own embeddings |
| scikit-learn | BSD-3-Clause | TF-IDF router, calibration |
| Outlines | Apache-2.0 | constrained JSON decoding |
| llama.cpp (GBNF) | MIT | constrained decoding if inference moves |
| XGrammar | Apache-2.0 (verify at pin; API rate-limited during check) | constrained decoding |

### Datasets — commercial-OK with attribution
| Dataset | Licence | Size / notes |
|---|---|---|
| Amazon MASSIVE 1.1 | CC BY 4.0 | 52 locales incl. he-IL + en-US, 19,521 utt/locale, 60 intents, 55 slots |
| PolyAI Banking77 | CC BY 4.0 | 13,083 queries, 77 banking intents |
| GSM8K | MIT | train split only for training; test = eval |
| Hermes function-calling v1 | Apache-2.0 (card) | synthetic; filter/rewrite to own tools |
| Glaive function-calling v2 | Apache-2.0 (card) | synthetic; same caveat |
| FineWeb-2 heb_Hebr | ODC-BY 1.0 + Common Crawl terms | ~14.5M Hebrew docs; sample slice |
| HeQ v1 | CC BY 4.0 | Hebrew extractive QA; eval + small SFT |
| CORD v2 | CC BY 4.0 | 1,000 receipts, parse labels → JSON extraction |
| AlephBench | CC BY 4.0 | Hebrew eval suite (11 tasks) |

### Rejected / do-not-use without further legal review
| Resource | Reason |
|---|---|
| FUNSD | non-commercial/research/educational only |
| SROIE | ICDAR research-only, no clear licence |
| DocILE | research access by request form |
| RVL-CDIP | research-only |
| FATURA | conflicting CC BY vs CC BY-NC reports |
| HebrewSentiment, HebNLI | licence `other` on card — not cleared |
| NeuLabs-TedTalks | CC BY-NC-ND |
| DictaLM weights/data | CC BY-SA 4.0 share-alike; also pretrained-model substitution is against owner rules — reference only |
| Hebrew Wikipedia | CC BY-SA share-alike on content; avoid as training corpus under current rules |
| fastText pretrained vectors | CC BY-SA 3.0 |
| Kaggle anything | owner-excluded (non-commercial terms) |

## Specific v8 implications

- **V8-A (data quality):** dedup + decontaminate against the frozen eval
  (MASSIVE/Banking77/GSM8K test, HeQ, AlephBench held out), cap repeats
  of core dialogues, add simulator business dialogues. Measure
  memorisation gap: exact-smoke vs paraphrase vs unseen.
- **V8-B (maths/tools):** simulator-generated verified arithmetic +
  tool-call JSON (calc, duckdb_query, schedule_check, invoice_extract),
  abstention/clarification examples where data is missing, GSM8K-train
  reformatted to tool-use traces. Success metric: tool-call exactness
  and end-task correctness, not raw-answer arithmetic.
- **V8-C (Hebrew):** tokenizer fertility measurement first; MASSIVE
  he-IL router + FineWeb-2 slice + HeQ eval. Decide vocab 8–12k EN+HE
  retrain vs Hebrew-as-router/retrieval-only before spending GPU credits.
- **V8-D (30M/44M):** only after V8-B shows tool-use works; bigger LM
  does not fix arithmetic or scheduling — tools do. Spend credits on
  data/curriculum first.

## Sources
- nanochat/modded-nanogpt: github.com/karpathy/nanochat,
  github.com/KellerJordan/modded-nanogpt (MIT; QK-norm/RoPE/ReLU²/Muon,
  0.73B tokens to GPT-2 val 3.28 on 8×H100).
- MASSIVE: huggingface.co/datasets/AmazonScience/massive (CC BY 4.0,
  he-IL listed, 19,521 utt/locale, 60 intents, 55 slots);
  amazon.science/code-and-datasets/massive.
- Banking77/GSM8K/Hermes/Glaive/FineWeb-2/HeQ/CORD licence fields via
  HF API dataset cards, checked 2026-12-22.
- FineWeb-2: github.com/huggingface/fineweb-2 (dataset ODC-BY, code
  Apache-2.0); Hebrew `heb_Hebr` subset stats on HF card.
- Hebrew benchmarks/licences: skills-il Hebrew LLM eval catalog
  (HeQ CC BY 4.0, AlephBench CC BY 4.0, HebrewSentiment/HebNLI `other`,
  TedTalks CC BY-NC-ND); DictaLM paper (CC BY-SA 4.0).
- Invoice datasets: CORD CC BY 4.0; FUNSD non-commercial; SROIE/DocILE/
  RVL-CDIP research-only; FATURA conflicting reports (Plety review
  2026-12-07 and HF benchmark cards).
- Tool licences via GitHub API SPDX: DuckDB MIT, OR-Tools Apache-2.0,
  Tantivy MIT, scikit-learn BSD-3-Clause, colibri Apache-2.0,
  Outlines Apache-2.0, llama.cpp MIT; fastText MIT (vectors CC BY-SA).
