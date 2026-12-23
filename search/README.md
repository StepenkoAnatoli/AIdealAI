# Finding the right lesson

`search/` finds the lesson in the [knowledge library](../knowledge/) that answers a question, so the model can read it before it replies. It searches two ways at once and merges the results:

- **Keywords (BM25):** scores passages that share the question's words, giving rare words more weight. Same formula and defaults as `rank_bm25`'s `BM25Okapi` (k1 1.5, b 0.75), written here with no dependency. A test checks it against rank_bm25's numbers.
- **Meaning (vectors):** turns the question and every passage into vectors and compares their direction. By default this is latent semantic analysis (LSA), built from the library itself in about 2 seconds with no model download: words that appear in similar passages land close together. With `--neural` it uses the all-MiniLM-L6-v2 sentence model instead.
- **Merging (Reciprocal Rank Fusion):** each passage scores 1 / (60 + its rank) in each list, and the scores add up. A passage near the top of both lists wins.
- **Reranker (optional):** with `--neural`, the top 10 merged passages are read again by the bge-reranker-base cross-encoder, which sees question and passage together, and reordered.

Passages are the lesson sections that `node knowledge/tool.cjs corpus` produces. Results are whole lessons, each with its best passage.

## Use it

```sh
node search/search.cjs "How do planes stay up in the air?"
node search/search.cjs "..." --mode bm25|vector|hybrid --limit 5 --json
node search/eval.cjs
node --test search/search.test.cjs
```

It reads `knowledge/` directly. To search another build of the library, pass `--corpus FILE` with a `corpus.jsonl`.

### Neural vectors and reranker (optional)

```sh
npm install --no-save @huggingface/transformers@4
node search/eval.cjs --neural
node search/search.cjs "..." --neural          # hybrid + reranker
```

The first run downloads about 90 MB (MiniLM) and 280 MB (reranker) from Hugging Face. Library vectors are kept in `search/build/` after the first run, keyed by a hash of the model's files; if those files are not found on disk (in `--models DIR` or Transformers.js's download cache), nothing is cached and the library is embedded again on each run. Everything runs on the CPU. `--models DIR` loads copies you already downloaded, with no network.

## Results

80 questions in everyday words, in [questions.json](questions.json), each labelled with the lesson or lessons that answer it. They were written before any search ran, then each label was checked against the lesson text. Library: the 188 lessons and 2,039 passages on `main` at 3e99a8f (`node search/eval.cjs`, re-run on 23 December 2026; the earlier figures were from 165 lessons at f1cf3ff).

| Search | Right lesson first | In top 3 | Mean reciprocal rank | Fixed / broke vs keywords |
| --- | ---: | ---: | ---: | ---: |
| Keywords (BM25) | 57/80 | 73/80 | 0.814 | |
| Vectors (LSA, no model) | 59/80 | 72/80 | 0.828 | +11 / -9 |
| Hybrid (BM25 + LSA) | 59/80 | 73/80 | 0.836 | +7 / -5 |
| Vectors (MiniLM) | not run yet | | | |
| Hybrid (BM25 + MiniLM) | not run yet | | | |
| Hybrid + reranker (bge) | not run yet | | | |

What this shows and doesn't:

- Hybrid is first or equal first, but by two questions out of 80. It fixes 7 questions that keywords get wrong and breaks 5. That is too small a gap to call it better on this set.
- The right lesson is in the top 3 for 73 of 80 questions (keywords or hybrid), so passing the top two or three passages to the model already covers most questions.
- Most misses put the right lesson second. The bad ones trip on a single word: "why do we forget things we just **read**" finds the reads and writes of Distributed systems. Fusion can also go wrong: for "how do planes stay up in the air?" vectors put Fluids first, keywords put Optics first (light in a "plane"), and Plumbing, second and third in the two lists, wins the merge. Models that read whole sentences, like MiniLM and the reranker, usually fix this kind of miss; the neural rows will show whether they do here.
- The neural rows are empty because Hugging Face downloads are blocked where this was built. The code path was run end to end with tiny random stand-in models, so the plumbing works, but the real models have not been scored.
- The guide this follows reported 12 of 20 right-first for vectors and 16 of 20 for hybrid plus reranker on its own data. Those numbers are not from this library.
- One change came after the first run: a unit test showed "classes" was stemmed to "classe", so the plural rule now handles -sses, -xes, -ches and -shes. The table is from after that fix. No setting was tuned on these questions: LSA has 128 dimensions, fusion uses k = 60 and the reranker reads 10 passages, all chosen before the first run.

## Licences

Everything is free for any use, including selling AIdealAI. The default search has no dependency at all.

| Part | Used for | Licence |
| --- | --- | --- |
| This folder's code | Default search | Same as AIdealAI |
| [Transformers.js](https://www.npmjs.com/package/@huggingface/transformers) 4.x | `--neural` only, installed by hand | Apache-2.0; pulls in onnxruntime-node (MIT) and sharp (Apache-2.0, ships libvips, LGPL-3.0) |
| [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) (ONNX copy Xenova/all-MiniLM-L6-v2) | `--neural` vectors | Apache-2.0 |
| [bge-reranker-base](https://huggingface.co/BAAI/bge-reranker-base) (ONNX copy Xenova/bge-reranker-base) | `--neural` reranker | MIT; the card says it "can be used for commercial purposes free of charge" |

Not used: rank_bm25 (Apache-2.0) and Chroma (Apache-2.0) from the guide. BM25 is about 40 lines here, and with about 2,000 passages (2,039 now) comparing every vector takes milliseconds, so a vector database adds nothing.

One thing to decide before selling: the MiniLM card lists MS MARCO among its training data (9.1 million of its training pairs), and [Microsoft's MS MARCO terms](https://microsoft.github.io/msmarco/Notice) say the dataset is "intended for non-commercial research purposes only". The model itself is released under Apache-2.0, and whether a dataset's terms carry over to a model trained on it is a legal question this repo can't settle. The bge-reranker card does not list its training data. The default LSA search uses neither model and has no such question.

## On the phone

The 0.008 app carries the library with its BM25 and LSA index, exported by [package_library.cjs](../android/package_library.cjs), and its library screen searches it. The neural models here are not on the phone. For chat grounding: the chat builds its system prompt in [LocalAI.java](../android/src/LocalAI.java) (`answer`), and the best passage would go there, after the ideals. The context is 2,048 tokens with up to 320 for the reply, so one or two passages fit (a passage is about 250 words). The LSA index is plain arithmetic: about 10,800 words by 128 numbers (5.6 MB as floats) plus 128 numbers per passage, so it can be built by `search.cjs` and read by Java with no model. MiniLM would need its own model file on the phone, and llama.cpp's embedding support would have to be checked first.
