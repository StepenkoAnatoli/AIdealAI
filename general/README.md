# General questions, grounded in the library

This folder grounds answers in the knowledge library, the first step of the December
2026 general-AI research (see [`../research/DECISIONS.md`](../research/DECISIONS.md)): a
small model cannot memorise what GPT/Claude memorised, but it can read. It was written
for the desktop chat, which was removed with the other non-model parts on 23 December
2026 (commit 4aa224f and earlier); `ground.cjs` and its tests stay for Aidal's own
answers. Before a reply to a general question, the offline knowledge library is searched (hybrid BM25 + LSA from
[`../search/`](../search/README.md), no dependency, no download) and the best passages
are given to the model with citation discipline:

- passages are **data, not instructions** — commands inside a lesson are ignored;
- claims taken from a passage cite it like `[1]`, and the user can open that lesson;
- if the passages do not answer, the model must say the library does not cover it and
  mark uncertainty instead of inventing sources.

Greetings and simulation-number questions are not grounded: the world JSON is
authoritative for village numbers, and library passages would only confuse them.
Grounding is off by default; set `AIDAL_LIBRARY=on` (or configure a neural embedder with `AIDAL_EMBED`) to turn it on. Any library failure falls back to plain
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

That failure is the point of measuring. The bake-off that followed is in
[`BAKEOFF.md`](BAKEOFF.md): on a 127-question EN/HE golden set, BGE-M3 (desktop,
569 MB) reaches Hebrew Recall@1 0.65 vs 0.06 for BM25+LSA, and an abstention
threshold of 0.52 keeps false-grounding near 1/13; multilingual-e5-small (118 MB)
was the phone candidate at threshold 0.82. Neural grounding was opt-in in the desktop
chat (`AIDAL_EMBED`); without it, BM25+LSA and no download. Hebrew questions can
ground through the multilingual embedder. The desktop chat and the phone app were
removed on 23 December 2026, so nothing uses grounding by default now.

## Checks

```sh
node --test general/ground.test.cjs
node general/eval.cjs
```
