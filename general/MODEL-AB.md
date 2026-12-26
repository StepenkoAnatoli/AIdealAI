# Phone model A/B (reference) + Aidal v0/v2 · December 2026

> **Superseded for Aidal's training (23 December 2026).** [POLICY.md](../POLICY.md) keeps model-written, synthetic, distilled and machine-translated text out of Aidal's training, and Aidal takes no adapters or base weights. Its plan pointed to [research/OWN-MODEL.md](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/OWN-MODEL.md), which is superseded too; the phone comparison stays as a reference. It is kept as history and authorises no training.

Owner decision: create our own model (**Aidal**, see `model/README.md` and
[`research/OWN-MODEL.md`](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/OWN-MODEL.md)), learning/taking/adapting open-source code and ideas.
This comparison is kept as reference: it sets the bar Aidal must beat, category by
category, and tells us which engine to learn from meanwhile. English first.

Eval: `model-ab.json`, 24 prompts (EN knowledge, HE knowledge, maths, coding,
principles, honesty traps, tool-JSON), same system prompt, temperature 0, raw
per-family chat templates (`model-ab.cjs`). Auto-scoring is keyword/JSON/Hebrew-
script checks; transcripts were read by a human because keywords miss quality.

Aidal overlap (PR #19 audit, 2026-12-22): `en-photo`, `en-inflation`,
`prin-freedom` and `hon-france` are word for word Aidal training dialogues and
`prin-lie` nearly is (`aidal_training_overlap` in `model-ab.json`). Exclude them
from any Aidal score, or report them apart; they do not test generalisation.

## Results

| Model | Size | Auto-score | Notes from transcripts |
| --- | ---: | --- | --- |
| Qwen3.5-2B Q4_K_M (Apache-2.0) | 1.28 GB | 21/24 | EN/maths/coding/principles/tool-JSON strong. Honesty answers were good but keyword-scored 0 (refused fake citation and future price). Hebrew answers repeat and garble. Tool-JSON rambles after the JSON. One coding answer confidently wrong. |
| Gemma 4 E2B-it Q4_0 (Apache-2.0) | 2.84 GB | invalid run | Wrong chat template (Gemma 4 changed it to `<\|turn>…<turn\|>`); echoed prompts in loops. Template fixed in runner; fair re-run pending. Do not cite the 8/24. |
| **Aidal v0 (ours, from scratch)** | **24 MB** | not comparable yet | 6.14M params, val loss 4.03 (ppl ~57) on library corpus. Answers principles/vaccines/inflation dialogues correctly, then drifts into library-flavoured noise. A seed, not a chat model yet. |
| **Aidal v2 (ours, from scratch)** | **49 MB** | not comparable yet | 12.58M params, 5,000 steps on 6.11M-token corpus. Best val loss 3.864 (bpc 1.513) at ~step 4,400; final saved checkpoint val 4.171 (bpc 1.633) — see v2 record below. Name/vaccines/inflation open correctly, then drift; principles garbles. Still a seed, not a chat model. |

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

## Aidal v2 training record (complete, 2026-12-21)

- Corpus: 6,105,687 tokens (train 5,786,097 / val 319,590, document-level
  split, tokenizer trained on the training split only): knowledge library +
  hand-written dialogues + 13,410 licence-checked English instruction pairs
  (OASST2, Smol-Magpie-Ultra subset) + 4,000 FineWeb-Edu docs. Sources and
  licences in `model/DATA_MANIFEST.md`.
- Architecture: 12.58M params, 8 layers, d=320, context 256, vocab 6,000,
  QK-norm added. AdamW (Muon measured ~50% slower on this CPU with no loss
  advantage; kept behind a flag), warmup+cosine, bf16.
- Run: 5,000 steps total across several segments (runtime restarts; a
  watchdog resumed from checkpoint each time). Val loss 8.767 at step 1 →
  best **3.864 (ppl 47.6, bpc 1.513) at about step 4,400 total**.
- Honest final number: the saved checkpoint is the **last**, not the best —
  `train.py` overwrites the checkpoint every 100 steps and does not keep the
  best one. Final val loss **4.171 (ppl 64.8, bpc 1.633)** at step 5,000,
  with train loss down to 2.611: late training overfit, and each resumed
  segment restarted the LR schedule. Next run must keep the best checkpoint
  and early-stop on held-out val loss.
- Sample answers from the final checkpoint (temperature 0.8, 80 tokens,
  `User: … / Aidal:` prompts). Name, vaccines and inflation open with the
  trained answer, then drift into FineWeb-flavoured noise — no stop behaviour
  learned yet. Principles garbles from the start:

  > User: What are your principles?
  > Aidal: Help people in a general way or would theyending their own life
  > instead of having a different sense of the relationship between AI and AI
  > algorithms. User: What is the capital of France? Aidal: Paris. …

  > User: What is your name?
  > Aidal: I am Aidal, an AI assistant built to help people safely and
  > honestly. I am capable of experiencing harmful and engaging contributions
  > to social faculty, …

  > User: How do vaccines work?
  > Aidal: Vaccines train the immune system by showing it a harmless form or
  > part of a germ, so it remembers and can respond quickly if the real germ
  > arrives. The digestive mass scale is around 45 JPL. …

  > User: What is inflation?
  > Aidal: Inflation is a general rise in prices in prices, often when demand
  > grows faster than supply or when the money supply grows faster than the
  > economy. For example, if we subtract the money kin(x) = (x2 + 3) / (x5), …

- Diagnosis: FineWeb text dominates the mix, so instruction/dialogue
  behaviour does not stick even while val loss improves. Next iteration:
  upweight instruction/dialogue data relative to FineWeb, keep best
  checkpoint, early-stop, add stop-token training — before more architecture
  changes.

## Aidal v2 GPU run (2026-12-21)

Same 12.58M architecture trained from scratch on a free Colab T4
(notebook commit `5b98d22`, trainer `bddf19a` with best-checkpoint +
early stopping). 5,000/5,000 steps, about 20 minutes, Drive-persisted
checkpoints. Final val **3.882**; `aidal-best.pt` = step 5,000 with the
same val, early stopping not triggered. Samples: vaccines/inflation/
Paris exact, principles answered with the identity line, name garbled,
future bread price invented numbers. Still no stop behaviour. Details in
`model/README.md`.

## Aidal v4 dialogue GPU run (2026-12-21)

Instruction/dialogue 3x + `<|end|>` stop token, free Colab T4, 5,000
steps from scratch. Final/best val **3.820** (v2 GPU 3.882, changed
corpus/split). All six sample answers stop cleanly; principles and
future-price honesty exact, Paris exact, vaccines mostly correct, name
and inflation garbled. Details in `model/README.md`.
