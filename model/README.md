# Aidal — AIdealAI's own model

**Aidal** (AI + aid, from AIdealAI), named by the owner 2026-12-21 after checking
the name is not used by an existing AI assistant/model. Principles: general
helping first, nothing illegal, keep people safe, best possible answers to anyone.

Owner decision (2026-12-20): create our own model; from other models learn, take
and adapt what we need and can, under commercial-use licences, to make it the best.

## v0 (training)

- Architecture adapted from open-model practice: RMSNorm, SwiGLU, RoPE, tied
  embeddings, pre-norm blocks (Llama/Qwen/Gemma family designs).
- Tokenizer: SentencePiece BPE (Apache-2.0) trained on our corpus, 4,000 pieces,
  byte fallback — subwords handle Hebrew far better than a word vocabulary.
- Training recipe adapted from nanoGPT (MIT): AdamW, cosine schedule, gradient
  clipping, bf16 autocast, fused scaled-dot-product attention.
- Corpus: only material this repo has rights to use — the offline library
  passages (licences in `knowledge/sources.json`) plus hand-written principles
  dialogues EN/HE (`build-corpus.cjs`). No proprietary-teacher output.
- ~6.6M parameters, 6 layers, context 128. A seed that proves the pipeline;
  scaling path in `research/OWN-MODEL.md`.

## Run

```sh
node model/build-corpus.cjs
pip install torch --index-url https://download.pytorch.org/whl/cpu sentencepiece
python3 model/train.py --steps 1000
python3 model/generate.py "User: What are your principles?
AIdealAI:"
```

Weights and tokenizer are written to `model/build/` (gitignored; they are build
artifacts, regenerate or publish separately with a model card).
