# Hebrew for Aidal: a bilingual tokenizer and commercially usable data

Research only, 2026-12-22. Nothing here was trained into a model.

**Superseded in part by [POLICY.md](../POLICY.md) (23 December 2026):** no
model-written or machine-translated text enters Aidal's training, so the
translation and Aya options below are out, and web-crawl text (FineWeb-2,
FinePDFs) needs a written legal basis or a section 7 exception first. The
tokenizer table was made before `experiment.py` gained its long-line setting
(23 December, commit 31921d5) and has not been re-measured with it; that needs a
FineWeb-2 shard. Licences were
read from each dataset's own card on Hugging Face on that date. This note is not
legal advice; the licence column records what the publisher states.

## Why Hebrew fails today

v7-C, v8-A and v8-B share one SentencePiece tokenizer trained on text filtered to
English. Hebrew therefore falls back to UTF-8 bytes, two tokens per letter. With a
stand-in tokenizer trained the same way, Hebrew costs about 10 tokens per word, and
88% of Hebrew tokens are byte fallback. Only 14 of the 180 Hebrew strict items of
benchmark v2 fit the 256-token context with their reference reply, against all 180
English items (table below).

Changing the training data alone cannot fix this. Aidal ties its input and output
embeddings to the vocabulary, so a model can only produce Hebrew efficiently once
its vocabulary contains Hebrew pieces. Two routes:

1. **A new bilingual tokenizer and a new pretraining run** (v9). Clean, and every
   later run inherits it. It costs a full pretraining run.
2. **Extend the current vocabulary and continue training.** This is how DictaLM 2.0
   adapted Mistral-7B: it added 1,000 Hebrew tokens and continued pretraining with
   embedding distillation ([Shmidman et al., 2024](https://arxiv.org/abs/2407.07080)).
   Its [model card](https://huggingface.co/dicta-il/dictalm2.0) reports compression
   going from 5.78 to 2.76 tokens per Hebrew word (the paper gives 5.81 for Mistral's
   original tokenizer). For
   Aidal it means keeping every existing piece id, appending Hebrew pieces,
   initialising their embeddings (for example from the byte pieces they replace) and
   continuing training on mixed data. It is cheaper, but riskier at 12.58M parameters
   and fiddly with SentencePiece, which does not support appending learned pieces
   directly.

Tokenizers are not a detail. Rust et al. found a dedicated tokenizer matters about
as much as pretraining data size for downstream quality
([ACL 2021](https://aclanthology.org/2021.acl-long.243)). Petrov et al. measured
encoding-length gaps of up to 15× between languages for the same text, even in
tokenizers trained for multilingual use
([NeurIPS 2023](https://arxiv.org/abs/2305.15425)).

## Measurement: how much Hebrew should the tokenizer see?

`hebrew-tokenizer/experiment.py` trains tokenizers with `model/train.py`'s recipe:
BPE, character coverage 0.9995, byte fallback and `<|end|>`. The training text is
the repository's 858 Hebrew-free lesson files mixed with FineWeb-2 Hebrew, the
same total size each time, with Hebrew at 0%, 25% or 50% of the characters. Cost is
measured on held-out text: 80 lesson files for English and 1,500 FineWeb-2 documents
for Hebrew. "Fit" means prompt plus reference reply fits in 256 tokens on the v2
strict items as frozen now (re-measured on 2026-12-22 after the prompts gained
unit and bank-check wording). Results are in `hebrew-tokenizer/results.json`.

| Pieces | Hebrew share | EN tokens/word | HE tokens/word | HE byte fallback | v2 EN fit | v2 HE fit | Embedding parameters |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6,000 | 0% | 1.81 | 9.95 | 87.8% | 180/180 | 14/180 | 1.92M |
| 6,000 | 25% | 1.93 | 2.29 | 0.9% | 172/180 | 180/180 | 1.92M |
| 6,000 | 50% | 2.07 | 2.10 | 0.7% | 154/180 | 180/180 | 1.92M |
| 8,000 | 0% | 1.72 | 9.95 | 87.8% | 180/180 | 14/180 | 2.56M |
| 8,000 | 25% | 1.83 | 2.16 | 1.0% | 180/180 | 180/180 | 2.56M |
| 8,000 | 50% | 1.96 | 1.99 | 0.8% | 160/180 | 180/180 | 2.56M |
| 12,000 | 25% | 1.71 | 2.00 | 1.1% | 180/180 | 180/180 | 3.84M |
| 16,000 | 25% | 1.65 | 1.89 | 1.1% | 180/180 | 180/180 | 5.12M |

What it shows:

- **Any real Hebrew share removes the problem.** At 25%, Hebrew drops from about
  10 to 2.2–2.3 tokens per word, byte fallback from 88% to 1%, and every Hebrew v2
  item fits.
- **8,000 pieces with 25% Hebrew costs English almost nothing:** 1.83 tokens per
  word against 1.81 for today's English-only 6,000-piece recipe. It adds 0.64M
  embedding parameters (d = 320, tied), taking the model from 12.58M to about 13.2M.
  This is the configuration I would start from.
- **At 6,000 pieces, Hebrew starts to crowd English**: 172/180 English items fit
  at 25% Hebrew and 154/180 at 50%. At 8,000 pieces, 50% Hebrew leaves 160/180;
  25% leaves all 180.

Limits: the English sample is the lesson library, not v7's FineWeb-Edu and SmolTalk
mix, and the Hebrew is one FineWeb-2 shard of 26,089 documents. Words are split on
spaces; Hebrew attaches prefixes (ו, ה, ב, ל, מ, ש, כ) to words, so its words are
longer units than English ones and the two per-word figures are not directly
comparable. Tokenizer cost says nothing about model quality by itself. Re-run with
the real v9 corpus before deciding.

## Hebrew data: what is usable for a commercial model

| Dataset | Hebrew content | Licence on the card | Training use | Notes |
| --- | --- | --- | --- | --- |
| [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) `heb_Hebr` | 14,491,748 documents, 8.46B words, 68.71 GB UTF-8 | ODC-By 1.0, plus Common Crawl terms of use | **Needs a legal basis first** (POLICY.md) | Same terms as the FineWeb-Edu that v7 already uses. ODC-By covers the dataset, not the pages' copyright. Web text; the publisher offers a PII and copyright opt-out form. The strongest candidate for Hebrew pretraining. |
| [FinePDFs](https://huggingface.co/datasets/HuggingFaceFW/finepdfs) `heb_Hebr` | 827,347 documents, 8.64B tokens | ODC-By 1.0, plus Common Crawl terms of use | **Yes, with attribution** | Text extracted from PDFs; check quality and domains before use. |
| [HPLT 2.0 cleaned](https://huggingface.co/datasets/HPLT/HPLT2.0_cleaned) `heb_Hebr` | 17.1M documents, 9.97B words | CC0, for the packaging only | Unclear | The card licenses the packaging, not the text, and leaves legal compliance to the user. Likely overlaps FineWeb-2. |
| [Hebrew Wikipedia](https://huggingface.co/datasets/wikimedia/wikipedia) | not measured here | CC BY-SA and GFDL | Hold | Share-alike. Commercial use is allowed with attribution, but whether trained weights count as adapted material is unsettled. Decide with legal advice. |
| [HeQ](https://huggingface.co/datasets/Etelis/HeQ_v1) | 30,147 questions | CC BY 4.0 | Evaluation; training after checking sources | The card says the passages come from Hebrew Wikipedia (share-alike) and Geektime. |
| [OASST2](https://huggingface.co/datasets/OpenAssistant/oasst2) | **24 Hebrew messages** (counted in the ready file) | Apache 2.0 | Yes, but negligible | Already used by v7, English only. |
| [Aya Dataset](https://huggingface.co/datasets/CohereLabs/aya_dataset) | **none**: 65 languages on the card, 71 language values in the data, no Hebrew | Apache 2.0 | — | |
| [Aya Collection](https://huggingface.co/datasets/CohereLabs/aya_collection_language_split) `hebrew` | machine-translated instruction data | Apache 2.0 | Hold | The card says the translations were made with NLLB 3.3B, whose model card licence is CC BY-NC 4.0. Settle whether outputs of a non-commercial model may train a commercial one before using it. |
| [FLORES-200](https://huggingface.co/datasets/facebook/flores), [Belebele](https://huggingface.co/datasets/facebook/belebele) | parallel and reading-comprehension test sets | CC BY-SA 4.0 | **Evaluation only** | Standard multilingual tests; FLORES is gated. |
| CulturaX, OSCAR-2301 | Hebrew subsets | gated cards | Not checked | Access requires accepting terms. Not reviewed. |
| HeDC4 | Hebrew Common Crawl | **no licence on the card** | No | |

The gap is **Hebrew dialogue and instruction data**. Among the sources checked, none
is both clean for commercial training and substantial. Options, each a decision for
the owner:

- Native speakers write dialogues, as for the English core dialogues.
- Translate permissively licensed English instruction data with a translation model
  whose licence permits commercial use of its output (not NLLB).
- Use the Aya Collection after a decision on non-commercial-model outputs.

## Suggested Hebrew plan (not started)

1. Re-score v7-C, v8-A and v8-B on benchmark v2, and measure the real tokenizer
   with `model/tokenizer_report.py`, to confirm the stand-in numbers.
2. If the owner approves a v9 run: an 8,000-piece bilingual tokenizer trained on the
   v9 corpus with about 25% Hebrew characters from FineWeb-2 `heb_Hebr`, and a fresh
   pretraining run; record FineWeb-2's ODC-By attribution in DATA_MANIFEST.md.
3. Decide on Hebrew dialogue data, from the options above.
4. Evaluate Hebrew separately: benchmark v2's Hebrew files once their text is
   reviewed, plus HeQ, FLORES-200 and Belebele for general Hebrew, reported apart
   from English.
