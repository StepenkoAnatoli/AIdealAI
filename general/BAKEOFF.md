# Embedding + reranker bake-off · December 2026

Question: which embedder (and reranker) should ground Aidal's general answers in the
offline library, in English and Hebrew, and when should it abstain instead of grounding
in the least-irrelevant lesson?

Golden set (`golden.json`) when these results were measured: 127 questions (125 now; see the note under Results) — 97 English covered (80 from
`search/questions.json` + 17 general), 17 Hebrew covered (translations of the general
questions; the library is English, so this tests cross-lingual retrieval), 13 known
gaps where the right behaviour is abstention. Corpus: 2,039 passages, 188 lessons.
Runner: `bakeoff.cjs` (Transformers.js, int8 `q8`, per-model prefixes/pooling from the
model cards, vectors cached in `general/build/`).

## Results (2026-12-20)

**Note (2026-12-22):** these results were measured with `golden.json` as of commit
9abbf2d, which listed two English questions twice ("Why do we forget things we just
read?" and "How do planes stay up in the air?"), once from each source file. The
duplicates have been merged, so the file now has 95 English covered questions. Each
English figure below therefore counted those two questions twice; with 97 rows, the
merge moves any English rate by at most 2/97 (about 0.02). The bake-off has not been
re-run.

| Method | EN R@1 | EN R@3 | EN R@5 | HE R@1 | HE R@3 | HE R@5 | Size (int8) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BM25 | 0.70 | 0.89 | 0.94 | 0.06 | 0.06 | 0.06 | — |
| LSA vectors | 0.72 | 0.89 | 0.93 | 0.06 | 0.06 | 0.06 | — |
| BM25+LSA hybrid (current default) | 0.72 | 0.91 | 0.94 | 0.06 | 0.06 | 0.06 | — |
| multilingual-e5-small, vector | **0.86** | **0.96** | **1.00** | **0.47** | **0.59** | 0.65 | 118 MB |
| multilingual-e5-small, hybrid with BM25 | 0.79 | 0.98 | 0.98 | 0.12 | 0.59 | 0.71 | 118 MB |
| all-MiniLM-L6-v2, vector | 0.87 | 0.96 | 0.98 | 0.00 | 0.00 | 0.00 | 23 MB |
| BGE-M3, vector | 0.84 | 0.98 | 0.98 | **0.65** | **0.77** | **0.77** | 569 MB |
| e5-small + bge-reranker-base (top-20 hybrid pool) | 0.75 | 0.98 | 1.00 | 0.47 | 0.71 | 0.71 | 118+279 MB |

Findings:

- **Hebrew is the whole ballgame.** Keyword/LSA retrieval is English-only in practice
  (1/17). A multilingual embedder takes Hebrew to 8/17 at rank 1 and 10/17 in top 3,
  and improves English at the same time.
- **Hybrid with BM25 hurts Hebrew rank 1** (0.47 → 0.12): English keyword ranks drag
  cross-lingual results down. Neural grounding therefore uses vector mode.
- **Abstention needs a score threshold, and it is model-specific.** e5 gap questions
  score 0.72-0.83 cosine; covered 10th percentile 0.80. At 0.85 false-ground is 0/13
  but only 75% of covered questions ground; at 0.80 false-ground 5/13, 89% ground.
  BGE-M3 separates far better: gaps 0.40-0.51, covered p10 0.54; at **0.52**
  false-ground is about 1/13 while ~90%+ of covered questions still ground
  (0.50: 1/13, 96% kept; 0.55: 0/13, 83% kept).
- **The reranker does not earn its keep here.** bge-reranker-base over an e5 top-20
  hybrid pool lowered English R@1 (0.86 -> 0.75), left Hebrew R@1 unchanged
  (0.47, R@3 0.59 -> 0.71), its sigmoid scores barely separate gaps from covered
  questions, and it cost ~23 s/question on this CPU. Not wired in. (Caveat: the
  candidate pool was hybrid RRF, which already hurts Hebrew; a vector-only pool
  might do better, but not enough to justify 279 MB + latency without new evidence.)
- **MiniLM is English-only** (Hebrew 0/17) despite the best English R@1 (0.87).
  Fine for an English-only mode, wrong default for a bilingual app.
- Embedding the library once: e5-small 383 s, BGE-M3 ~46 min with OOM restarts on
  this 6 GB CPU (a few ~10k-char passages explode attention memory; embedding now
  caps input at 2,000 chars and checkpoints). Queries: e5 ~26 ms, BGE-M3 ~77 ms.
  On the phone the library vectors should ship precomputed; only the question is
  embedded at runtime.

## Decision

- **Desktop: BGE-M3, vector mode, abstain below 0.52.** Best Hebrew, best
  abstention separation, MIT. Opt-in via `AIDAL_EMBED=Xenova/bge-m3` (569 MB
  download, stated before use); no embedder set = current BM25+LSA, no download.
- **Phone candidate: multilingual-e5-small, vector mode, abstain below 0.82**
  (118 MB int8, MIT) — pending an on-device speed/thermal/memory test and the
  Android wiring; not yet a default anywhere.
- **Not measured:** Qwen3-Embedding-0.6B and bge-reranker-v2-m3. Both were started
  and stopped (OOM / ~240 of 2,039 passages in 25 min on this CPU); they remain
  candidates, not results. Re-run on a bigger machine before claiming anything.
- Thresholds lived in the desktop chat's `server.cjs` `groundOptions()` (model-aware,
  overridable with `AIDAL_GROUND_THRESHOLD`); that server was removed on 23 December
  2026 (commit 4aa224f and earlier).

Model licences: e5-small MIT, BGE-M3 MIT, Qwen3-Embedding
Apache-2.0, MiniLM Apache-2.0 (MS MARCO training-data caveat in `search/README.md`),
bge-reranker-base MIT, bge-reranker-v2-m3 Apache-2.0. ONNX copies used are listed in
`bakeoff.cjs` usage; check the copy's card before shipping any of them in the APK.
