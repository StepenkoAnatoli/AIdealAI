---
title: Embeddings, vector search and retrieval-augmented generation
subject: 0613/ai-engineering
order: 2
levels: [6, 7]
sources: [d2l, wikipedia-en, python-docs, open-data-structures]
further_reading: [arxiv]
---
# Embeddings, vector search and retrieval-augmented generation

A small model on a phone cannot remember the world, but it can look things up. This lesson opens up the retriever in a retrieval-augmented generation (RAG) system: embeddings and similarity, exact and approximate vector indexes (including HNSW), chunking, the BM25 keyword score worked by hand, hybrid search with reciprocal rank fusion and reranking, the RAG pipeline and how it fails, and measuring retrieval with recall@k and MRR. The running example is Aidal searching its own folder of lessons. Lesson 4 of the artificial intelligence subject introduced RAG and cosine similarity; this lesson builds on it.

## Embeddings and similarity

An **embedding model** maps a piece of text to a fixed-length vector, typically a few hundred to a few thousand numbers, so that texts with similar meaning get nearby vectors. "How do plants make food?" and "photosynthesis converts light into chemical energy" share almost no words but should land close together.

**Bi-encoders** encode each text separately, so comparing texts is a cheap vector operation. Reimers and Gurevych's "Sentence-BERT" (2019) reported that finding the most similar pair among 10,000 sentences fell from about 65 hours with full BERT on every pair to about 5 seconds. Karpukhin and colleagues' Dense Passage Retrieval (2020) trained question and passage encoders that beat a strong BM25 baseline on open-domain question answering benchmarks.

Similarity is **cosine similarity**, the **dot product** (equal to cosine for unit-length vectors) or **Euclidean distance** (for unit vectors, squared distance is 2 − 2 × cosine, so the ranking is the same). Embed queries and documents with the same model, with any prefix the model card asks for, and re-embed everything when you change models.

Embeddings blur exact identifiers (a part number, `Q4_K_M`, a rare name), may treat "X causes Y" and "Y causes X" as near-identical, and are weaker in languages and domains rare in training. Keyword search covers these gaps.

## Vector indexes: exact and approximate

**Exact (brute-force) search** compares the query vector with every stored vector. For about 2,000 lesson chunks with 384-dimensional vectors, that is 2,000 × 384 = 768,000 multiply-adds per query, trivial for a phone, and the vectors take 2,000 × 384 × 4 bytes ≈ 3.1 MB as 32-bit floats. Up to a few hundred thousand vectors, exact search is often the right choice: simple, and it never misses.

At tens of millions of vectors, systems switch to **approximate nearest neighbour (ANN)** indexes, which trade a little recall for large speed-ups:
- **Inverted file (IVF)**: cluster the vectors, then search only the clusters whose centres are nearest the query.
- **Product quantisation (PQ)**: compress each vector into short codes from small codebooks and compute distances on the codes. The FAISS library (Johnson, Douze and Jégou, 2017) combined such methods at billion-vector scale.
- **Graph indexes**, now the most popular family.

**HNSW** (Hierarchical Navigable Small World graphs; Malkov and Yashunin, 2016) links each vector to some near neighbours, so that a greedy walk (always step to the neighbour closest to the query) approaches the answer. For long jumps it adds layers: every vector is in the bottom layer, and each also appears in higher layers with exponentially falling probability, so the top layers are sparse highways. Search starts at the top, walks greedily until it can get no closer, drops a layer and repeats, keeping a short candidate list at the bottom. The design resembles a **skip list**, the randomised linked structure whose upper levels skip many elements. Its settings trade speed against recall; search time grows roughly logarithmically with collection size, and the graph costs extra memory.

## Chunking strategies

Documents are split into **chunks** before indexing. Small chunks match precisely but lose context ("it" with no antecedent); large ones keep context but dilute the vector and fill the window.

- **Fixed size with overlap**: for example 300 tokens with 50 overlapping, so a sentence cut at a boundary survives whole in one chunk. A 1,000-token document then gives chunks starting at tokens 0, 250, 500 and 750: four chunks.
- **Structural**: split at headings, paragraphs or functions, the author's own units of meaning; if a piece is still too long, split it **recursively** at paragraphs, then sentences.
- **Semantic**: start a new chunk where the meaning of consecutive sentences shifts sharply.
- **Enriched**: prepend the title and section path so each chunk makes sense alone.

Store metadata (source, title, section, date, level) with every chunk for filtering and citation. Aidal's knowledge tool is structural: `tool.cjs corpus` writes one chunk per lesson section, each with an id, subject, lesson title, section heading, ISCED levels and source ids.

## Keyword search with BM25

The best-known keyword ranking formula, **Okapi BM25**, is still a strong baseline. It grew from the probabilistic retrieval work of Stephen Robertson, Karen Spärck Jones and others in the 1970s and 1980s and is named after City University London's Okapi system; Robertson and Zaragoza's review "The Probabilistic Relevance Framework: BM25 and Beyond" (2009) explains it. For query terms q₁ … qₙ and document D:

`score(D, Q) = Σ IDF(qᵢ) × f(qᵢ, D) × (k₁ + 1) / ( f(qᵢ, D) + k₁ × (1 − b + b × |D| / avgdl) )`

`IDF(q) = ln( 1 + (N − n(q) + 0.5) / (n(q) + 0.5) )`

- f(q, D): the term's count in D; |D| and avgdl: D's length and the average length, in terms; N: number of documents; n(q): how many contain the term.
- IDF rewards rare terms; a word in every document says almost nothing. (This form, used by Lucene and many libraries, never goes negative.)
- k₁ (usually 1.2 to 2.0) controls **saturation**: the fifth occurrence of a word adds much less than the first.
- b (usually 0.75) controls **length normalisation**, so long documents are not rewarded just for having more words.

BM25 needs only an **inverted index** (for each word, the documents containing it and the counts). It is fast, small, explainable and excellent with names, numbers and jargon. It fails on synonyms and paraphrase ("sunlight" and "light" are unrelated to it), and choices such as stop-word removal and **stemming** (treating "cells" and "cell" as one term) change results.

## Hybrid search, rank fusion and reranking

Keyword and vector search fail in different places, so **hybrid search** combines them, most simply by **ranks**, since their scores are on incomparable scales. **Reciprocal rank fusion (RRF)**, from Cormack, Clarke and Büttcher's SIGIR 2009 paper "Reciprocal Rank Fusion outperforms Condorcet and Individual Rank Learning Methods", scores each document

`RRF(d) = Σ over rankings of 1 / (k + rank(d))`

with k = 60 in the paper; a ranking that omits a document adds nothing. The constant damps the advantage of the very top places, so a document ranked well by both methods usually beats one ranked first by only one.

**Reranking** adds a slower, more careful second stage. A **cross-encoder** reads the query and one candidate passage together and outputs a relevance score. Seeing both texts at once makes it far more accurate than comparing two separately computed vectors, but it runs once per candidate, so it is applied only to the top 20 to 100 first-stage results. Nogueira and Cho's "Passage Re-ranking with BERT" (2019) showed large gains this way on the MS MARCO benchmark. On a phone, the language model itself can act as a crude reranker.

## The RAG pipeline and its failure modes

**Indexing (offline):** clean, chunk, add metadata, embed, and build the vector and BM25 indexes.

**Answering (online):**
1. Optionally rewrite the query (resolve "it" from the conversation, expand abbreviations, generate alternative phrasings).
2. Retrieve with BM25 and vectors, filtered by metadata such as subject or level.
3. Fuse with RRF, rerank, keep the top few.
4. Build the prompt: instructions, passages labelled with ids and sources, the question (lesson 1's context budget).
5. Generate an answer that cites passage ids, or says the lessons do not cover it; optionally check each claim against its passage.

| Symptom | Likely cause |
|---|---|
| Right document exists but is not retrieved | Answer split across chunks; vocabulary mismatch; no hybrid search |
| Retrieved, but the answer ignores it | Too many passages; key passage buried in the middle |
| Answer adds facts not in the passages | Model falls back on its own memory; no faithfulness check |
| Out-of-date or contradictory answer | Stale documents; no dates in metadata |
| Answer obeys instructions hidden in a document | Prompt injection through retrieved text |

For Aidal's lesson folder a sensible design is BM25 over the section chunks (no neural model needed), optionally a small embedding model with exact search, RRF, a subject and level filter, and the top three sections in the prompt with their lesson titles for citation.

## Evaluating retrieval

Evaluate the retriever separately from the generator, on test questions each labelled with the chunks that answer it:
- **Recall@k**: the share of a question's relevant chunks found in the top k, averaged over questions. It matters most for RAG, because the generator can use only what reaches the prompt.
- **Precision@k**: the share of the top k that is relevant.
- **Reciprocal rank**: 1 over the rank of the first relevant result (0 if none); **MRR** is its mean.
- **nDCG@k**: rewards relevant results more the higher they appear, and allows graded relevance.

Draw questions from real use, include some the collection cannot answer, and keep the set fixed (lesson 4).

## Worked examples

**Example 1: BM25 by hand.** Six toy "lesson sections" (in the code below) are indexed with stop words removed and no stemming. Their term counts are 10, 10, 8, 8, 10 and 7, so avgdl = 53 / 6 ≈ 8.833. Query: "how do plants use sunlight" leaves the terms "plants" and "sunlight", each found in exactly one document (N = 6, n = 1).

- IDF = ln(1 + (6 − 1 + 0.5) / (1 + 0.5)) = ln(1 + 3.667) = ln 4.667 ≈ 1.540.
- d1 (photosynthesis, 10 terms) contains "plants" once. Length factor 1 − 0.75 + 0.75 × 10 / 8.833 ≈ 1.099; score 1.540 × 2.2 / (1 + 1.2 × 1.099) ≈ 3.389 / 2.319 ≈ 1.461.
- d3 (solar panels, 8 terms) contains "sunlight" once. Length factor ≈ 0.929; score ≈ 3.389 / 2.115 ≈ 1.602.

BM25 puts the solar panel text first, and the chlorophyll text (d5), about "light" and "leaves", scores zero: a vocabulary mismatch.

**Example 2: rank fusion by hand.** For the same query, vector search ranks d5, d1, d3, d2, d6, d4. BM25 ranks d3, d1. With k = 60:
- d3: 1/61 + 1/63 ≈ 0.016393 + 0.015873 = 0.032266.
- d1: 1/62 + 1/62 ≈ 0.032258.
- d5: 1/61 (vector only) ≈ 0.016393; d2: 1/64 ≈ 0.015625.

Fused order: d3, d1, d5, d2. Both relevant sections (d1 and d5) are now in the top three; a reranker could then push d3 down.

**Example 3: a runnable retriever.** BM25 and RRF in plain Python. Real embeddings need a neural model, so hand-made vectors over five themes (biology, light, electricity, water, chemistry) stand in for them.

```python
import math, re
from collections import Counter

DOCS = {
    "d1": "Photosynthesis: plants use light energy to turn water and carbon dioxide into sugar and oxygen.",
    "d2": "Cell respiration releases the energy stored in sugar, using oxygen and giving off carbon dioxide.",
    "d3": "Solar panels turn sunlight into electricity using photovoltaic cells made of silicon.",
    "d4": "In the water cycle, water evaporates, condenses into clouds and falls as rain.",
    "d5": "Chlorophyll, the green pigment in leaves, absorbs red and blue light and reflects green.",
    "d6": "A battery stores energy in chemical form and releases it as electricity.",
}
STOP = {"the", "a", "an", "and", "in", "of", "to", "into", "as", "it", "is", "do", "how",
        "using", "use", "made", "off"}

def tokens(text):
    return [w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP]

class BM25:
    def __init__(self, docs, k1=1.2, b=0.75):
        self.k1, self.b = k1, b
        self.tf = {d: Counter(tokens(t)) for d, t in docs.items()}
        self.len = {d: sum(c.values()) for d, c in self.tf.items()}
        self.avgdl = sum(self.len.values()) / len(docs)
        df, N = Counter(w for c in self.tf.values() for w in c), len(docs)
        self.idf = {w: math.log(1 + (N - n + 0.5) / (n + 0.5)) for w, n in df.items()}
    def score(self, query, d):
        s = 0.0
        for w in tokens(query):
            f = self.tf[d].get(w, 0)
            if f:
                norm = 1 - self.b + self.b * self.len[d] / self.avgdl
                s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * norm)
        return s
    def rank(self, query):
        scores = {d: self.score(query, d) for d in self.tf}
        return [d for d, s in sorted(scores.items(), key=lambda x: -x[1]) if s > 0]

VEC = {"d1": [0.9, 0.6, 0.0, 0.3, 0.4], "d2": [0.7, 0.0, 0.0, 0.0, 0.7],
       "d3": [0.0, 0.7, 0.9, 0.0, 0.1], "d4": [0.1, 0.0, 0.0, 1.0, 0.1],
       "d5": [0.8, 0.8, 0.0, 0.0, 0.3], "d6": [0.0, 0.0, 0.9, 0.0, 0.6]}
def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))
def dense_rank(qvec):
    return sorted(VEC, key=lambda d: -cosine(qvec, VEC[d]))
def rrf(rankings, k=60):
    fused = Counter()
    for ranking in rankings:
        for r, d in enumerate(ranking, start=1):
            fused[d] += 1 / (k + r)
    return [d for d, _ in fused.most_common()]

def recall_at_k(ranking, rel, k):
    return len(set(ranking[:k]) & rel) / len(rel)
def reciprocal_rank(ranking, rel):
    return next((1 / r for r, d in enumerate(ranking, start=1) if d in rel), 0.0)

bm = BM25(DOCS)
tests = [("how do plants use sunlight", [0.8, 0.9, 0.1, 0.0, 0.1], {"d1", "d5"}),
         ("what is silicon used for",   [0.0, 0.0, 0.3, 0.0, 0.9], {"d3"}),
         ("where does rain come from",  [0.0, 0.0, 0.0, 1.0, 0.0], {"d4"})]
methods = {"BM25":   lambda q, v: bm.rank(q),
           "dense":  lambda q, v: dense_rank(v),
           "hybrid": lambda q, v: rrf([bm.rank(q), dense_rank(v)])}
for name, rank in methods.items():
    runs = [(rank(q, v), rel) for q, v, rel in tests]
    rec = sum(recall_at_k(r, rel, 3) for r, rel in runs) / len(runs)
    mrr = sum(reciprocal_rank(r, rel) for r, rel in runs) / len(runs)
    print(f"{name:6} recall@3 = {rec:.3f}  MRR = {mrr:.3f}  top 3 per query:", [r[:3] for r, _ in runs])
```

Output:

```
BM25   recall@3 = 0.833  MRR = 0.833  top 3 per query: [['d3', 'd1'], ['d3'], ['d4']]
dense  recall@3 = 1.000  MRR = 0.778  top 3 per query: [['d5', 'd1', 'd3'], ['d6', 'd2', 'd3'], ['d4', 'd1', 'd2']]
hybrid recall@3 = 1.000  MRR = 0.833  top 3 per query: [['d3', 'd1', 'd5'], ['d3', 'd6', 'd2'], ['d4', 'd1', 'd2']]
```

BM25 misses d5 on the sunlight question, so its recall@3 is (0.5 + 1 + 1) / 3 ≈ 0.833. The vector stand-in finds both plant texts but puts the right text third for the rare word "silicon", so its MRR is (1 + 1/3 + 1) / 3 ≈ 0.778. Fusion matches the best recall and the best MRR. Three questions are far too few to choose a system; real comparisons use hundreds.

## Common mistakes

- Embedding queries and documents with different models, or forgetting a required query prefix.
- Reaching for an approximate index for a few thousand vectors, where exact search is simpler and perfect.
- Chunks with no title or context, so a retrieved passage is meaningless on its own.
- Judging the whole RAG system only by final answers, without measuring retrieval recall separately.
- Assuming retrieved text is trustworthy; documents can be wrong, stale or contain injected instructions.

## Key terms

- **Embedding model**: a network that maps text to a vector so similar meanings lie close together.
- **Bi-encoder / cross-encoder**: encodes query and document separately / reads them together to score relevance.
- **HNSW**: a layered proximity graph searched greedily from sparse top layers down to the full bottom layer.
- **BM25**: a keyword ranking function combining term frequency with saturation, rarity (IDF) and length normalisation.
- **Hybrid search**: combining keyword and vector retrieval.
- **Reciprocal rank fusion**: combining rankings by summing 1 / (k + rank) for each document.
- **Recall@k / MRR**: share of relevant items in the top k / mean of 1 over the rank of the first relevant item.

## Check yourself

1. Why can BM25 find "Q4_K_M" when an embedding search might not?
Answer: BM25 matches exact tokens and gives rare terms high IDF; embeddings blur rare identifiers into general meaning.

2. What do the parameters k₁ and b in BM25 control?
Answer: k₁ controls how quickly repeated occurrences of a term stop adding score (saturation); b controls how strongly long documents are penalised (length normalisation).

3. A document is ranked 2nd by BM25 and 5th by vector search. What is its RRF score with k = 60?
Answer: 1/62 + 1/65 ≈ 0.016129 + 0.015385 = 0.031514.

4. Why does HNSW use several layers?
Answer: Sparse upper layers allow long jumps across the collection, so greedy search reaches the right region quickly before refining in the dense bottom layer.

5. A system retrieves 5 chunks for a question with 2 relevant chunks; one relevant chunk is at rank 3, the other is missing. What are recall@5 and the reciprocal rank?
Answer: Recall@5 = 1/2 = 0.5; reciprocal rank = 1/3 ≈ 0.333.

6. How many chunks does a 1,900-token document give with 400-token chunks and 100 tokens of overlap?
Answer: The step is 300 tokens, so chunks start at 0, 300, 600, 900, 1,200 and 1,500; the last covers tokens 1,500 to 1,899. Six chunks.

## Sources and further reading

- [Dive into Deep Learning](https://d2l.ai): chapters on word embeddings and BERT.
- [arXiv preprints](https://arxiv.org): "Sentence-BERT" (Reimers and Gurevych, 2019), "Dense Passage Retrieval for Open-Domain Question Answering" (Karpukhin and others, 2020), "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs" (Malkov and Yashunin, 2016), "Billion-scale similarity search with GPUs" (Johnson, Douze and Jégou, 2017) and "Passage Re-ranking with BERT" (Nogueira and Cho, 2019).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on Okapi BM25, tf-idf and nearest neighbour search.
- [Python documentation](https://docs.python.org/3/): `collections.Counter`, `math` and `re`.
- [Pat Morin, Open Data Structures](https://opendatastructures.org): the chapter on skip lists, the structure HNSW's layers resemble.
