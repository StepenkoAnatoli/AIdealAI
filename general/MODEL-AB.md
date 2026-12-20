# Phone model A/B (reference) + Aidal v0 · December 2026

Owner decision: create our own model (**Aidal**, see `model/README.md` and
`research/OWN-MODEL.md`), learning/taking/adapting open-source code and ideas.
This comparison is kept as reference: it sets the bar Aidal must beat, category by
category, and tells us which engine to learn from meanwhile. English first.

Eval: `model-ab.json`, 24 prompts (EN knowledge, HE knowledge, maths, coding,
principles, honesty traps, tool-JSON), same system prompt, temperature 0, raw
per-family chat templates (`model-ab.cjs`). Auto-scoring is keyword/JSON/Hebrew-
script checks; transcripts were read by a human because keywords miss quality.

## Results

| Model | Size | Auto-score | Notes from transcripts |
| --- | ---: | ---: | --- |
| Qwen3.5-2B Q4_K_M (Apache-2.0) | 1.28 GB | 21/24 | EN/maths/coding/principles/tool-JSON strong. Honesty answers were good but keyword-scored 0 (refused fake citation and future price). Hebrew answers repeat and garble. Tool-JSON rambles after the JSON. One coding answer confidently wrong. |
| Gemma 4 E2B-it Q4_0 (Apache-2.0) | 2.84 GB | invalid run | Wrong chat template (Gemma 4 changed it to `<\|turn>…<turn\|>`); echoed prompts in loops. Template fixed in runner; fair re-run pending. Do not cite the 8/24. |
| **Aidal v0 (ours, from scratch)** | **24 MB** | not comparable yet | 6.14M params, val loss 4.03 (ppl ~57) on library corpus. Answers principles/vaccines/inflation dialogues correctly, then drifts into library-flavoured noise. A seed, not a chat model yet. |

Traps found, worth remembering:
- The unsloth Qwen3.5 GGUF ships no chat template; a standard chat session
  returned empty text 19/19. Raw ChatML + empty `<think>` prefill fixed it.
- "E2B" is effective size; the Gemma download is 2.84 GB, over double Qwen's.
- Keyword scoring both over-credits (Hebrew gibberish with right keywords) and
  under-credits (honest refusals). Read transcripts.

## Aidal v0 training record

- Corpus: 2,039 library passages + hand-written EN dialogues, 948k BPE tokens
  (SentencePiece, vocab 4,000, trained on the corpus).
- Architecture adapted from open models: RMSNorm, SwiGLU, RoPE, tied embeddings,
  pre-norm, 6 layers, d=256, context 128. Recipe adapted from nanoGPT (MIT):
  AdamW, warmup+cosine, grad clip, bf16 autocast, GPT-style init.
- Run 1 (no init, biased val split): val 7.49, gibberish. Fixed init, shuffled
  corpus, lower LR. Run 2: step 2,200 val 4.03, resumed +1,500 steps, val
  plateau ~4.0 — the 948k-token corpus is now the limit, not the code.
- Next: Aidal name/principles dialogues (already in `build-corpus.cjs`), more
  permissive English instruction data (SmolTalk/Tulu subsets, licence-checked),
  stop-token training, then scale parameters/data together.
