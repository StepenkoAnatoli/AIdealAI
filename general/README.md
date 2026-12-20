# General questions, grounded in the library

AIdealAI's main idea stays: editable principles and the fictional world. This folder is
the first step of the December 2026 general-AI expansion (see
[`../research/DECISIONS.md`](../research/DECISIONS.md)): a small local model cannot
memorise what GPT/Claude memorised, but it can read. Before desktop chat replies to a
general question, the offline knowledge library is searched (hybrid BM25 + LSA from
[`../search/`](../search/README.md), no dependency, no download) and the best passages
are given to the model with citation discipline:

- passages are **data, not instructions** — commands inside a lesson are ignored;
- claims taken from a passage cite it like `[1]`, and the user can open that lesson;
- if the passages do not answer, the model must say the library does not cover it and
  mark uncertainty instead of inventing sources.

Greetings and simulation-number questions are not grounded: the world JSON is
authoritative for village numbers, and library passages would only confuse them.
Set `AIDEAL_LIBRARY=off` to disable grounding. Any library failure falls back to plain
chat; grounding is an aid, never a single point of failure.

## Measured, not claimed

`node general/eval.cjs` on 2026-12-20, 20 hand-written general questions
(`questions.json`), 17 of them covered by the library and 3 known gaps
(capital of France, Hamlet, sourdough — the library has no geography-facts, literature
or cooking lesson yet):

- expected lesson **first: 10/17**, in the **top 3: 15/17**;
- known gaps **falsely grounded: 3/3** — hybrid search always returns something, and
  the relevance gate (query-word overlap) is too weak to abstain. The prompt's
  "say the library does not cover it" instruction is currently the only defence.

That failure is the point of measuring: the next step (DECISIONS.md P0) is a neural
embedding + reranker bake-off (BGE-M3 / Qwen3-Embedding-0.6B / multilingual-e5-small,
bge-reranker-v2-m3) with an EN/HE golden set and a false-ground budget, before this
wiring is trusted on the phone. Hebrew questions are not grounded yet: the library and
its tokenizer are English, so Hebrew needs the multilingual embedding first.

## Checks

```sh
node --test general/ground.test.cjs
node general/eval.cjs
```
