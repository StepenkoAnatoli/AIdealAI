# Aidal — AIdealAI's own model

**Aidal** (AI + aid, from AIdealAI), named by the owner 2026-12-21.
Principles: general helping first, nothing illegal, keep people safe, best possible
answers to anyone.

Owner decision: create our own model; from other models learn, take and adapt
what we need and can, under commercial-use licences. **Our model parameters are
trained from scratch; Qwen/Gemma are comparison references, not base weights.**

## v0 (training)

- Architecture: RMSNorm, SwiGLU, RoPE, tied embeddings, pre-norm blocks.
- Tokenizer: SentencePiece BPE, independently trained on the training corpus only.
- Training: AdamW, cosine schedule, gradient clipping, bf16 autocast, fused
  scaled-dot-product attention. Optional Muon remains experimental.
- Corpus: the offline knowledge library, original English dialogues, and optional
  inputs listed in [DATA_MANIFEST.md](DATA_MANIFEST.md). No proprietary-teacher
  training outputs. Hebrew is a later phase with appropriate data.

The earlier measured configuration (256 hidden dimensions, 6 layers, context 128,
4,000 vocabulary pieces) has 6,139,520 parameters. Current default arguments
(320 dimensions, 8 layers, context 256, 6,000 vocabulary pieces) describe a larger
12,575,680-parameter model with a fresh tokenizer; they are **not** a new measured
training result. Both are seed models proving pipeline mechanics, not mature chat
models.

## Run

```sh
node model/build-corpus.cjs
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install sentencepiece
# Reproduce the earlier architecture with the new grouped validation methodology:
python model/train.py --steps 1000 --out model/build/run-v0-audited --ctx 128 --dim 256 --layers 6 --vocab-size 4000
python model/generate.py "User: What are your principles?
Aidal:" run-v0-audited/aidal.pt
```

Training writes the selected corpus split, manifest, matching tokenizer metadata
and weights into the run directory. New checkpoints carry corpus and tokenizer
hashes; generation uses the tokenizer beside the checkpoint and checks its identity.
Artifacts are ignored by Git.

### Data preparation and validation

The corpus builder emits `corpus.records.jsonl` (preferred) and the legacy
`corpus.txt`. The trainer groups repeated content, matching dialogue prompts
and sections of the same known library lesson **before** allocating validation.
The 5% target is a fraction of independent groups, not necessarily tokens.
The dialogue repetition is applied only to training. Validation deduplicates
normalized exact blocks. This prevents known exact-example leakage, not all
semantic or substring overlap. Each run writes the corpus and split hashes,
source records and assignments to `split-manifest.json`.

Inspect a split before training, with Python alone:

```sh
python model/corpus_split.py model/build/corpus.records.jsonl model/build/run-v0-audited
```

A legacy `--corpus path/to/corpus.txt` still works, but cannot recover source/lesson
metadata. Existing runs trained with the old random split remain historical; do not
compare their validation losses as equivalent to the new split. Use a fresh
`--out` directory when corpus, tokenizer recipe or vocabulary changes. A legacy
tokenizer without matching provenance is not silently reused. `--resume` currently
loads matching weights only; exact optimizer/scheduler/RNG/step restoration still
needs implementation.

### Evaluation

The independent rubric and public starter smoke cases in [EVALUATION.md](EVALUATION.md)
adapt useful ideas from archived PR #15 without importing its training dataset,
weights or Qwen training code. A benchmark score or lower loss alone is not proof
of improved behavior.

```sh
python -m unittest discover -s model -p 'test_*.py'
node --test model/test_build_corpus.cjs
```
