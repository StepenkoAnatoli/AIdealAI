// Optional neural parts of search: all-MiniLM-L6-v2 sentence vectors and the bge-reranker-base
// cross-encoder, run on the CPU through Transformers.js. Nothing here loads unless --neural is
// given, so the default search needs no install and no download.
//
//   npm install --no-save @huggingface/transformers@4
//
// The first run downloads about 90 MB (MiniLM) and 280 MB (reranker) from Hugging Face into the
// Transformers.js cache. Pass --models DIR to load already-downloaded copies with no network.
'use strict';
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { readVectors, writeVectors, modelFingerprint } = require('./vectors.cjs');

const MINILM = 'Xenova/all-MiniLM-L6-v2'; // ONNX copy of sentence-transformers/all-MiniLM-L6-v2, Apache-2.0
const RERANKER = 'Xenova/bge-reranker-base'; // ONNX copy of BAAI/bge-reranker-base, MIT

async function transformers(models) {
  let lib;
  try {
    lib = await import('@huggingface/transformers');
  } catch {
    throw new Error('--neural needs Transformers.js: run `npm install --no-save @huggingface/transformers@4` in the repository folder.');
  }
  if (models) {
    lib.env.localModelPath = path.resolve(models);
    lib.env.allowRemoteModels = false;
  }
  return lib;
}

async function load(model, models, open) {
  try {
    return await open();
  } catch (e) {
    const where = models ? `in ${path.resolve(models)}/${model}` : 'from huggingface.co (first run only)';
    throw new Error(`Could not load ${model} ${where}: ${e.message}`);
  }
}

/** Sentence vectors: mean pooling and unit length, as sentence-transformers does for this model. */
async function miniLM({ models, model = MINILM, batch = 32, cache = path.join(__dirname, 'build') } = {}) {
  const lib = await transformers(models);
  const { pipeline } = lib;
  const extract = await load(model, models, () => pipeline('feature-extraction', model, { dtype: 'fp32' }));
  const embed = async (texts) => {
    const out = [];
    for (let i = 0; i < texts.length; i += batch) {
      const t = await extract(texts.slice(i, i + batch).map((x) => x.slice(0, 2000)), { pooling: 'mean', normalize: true });
      const [n, d] = t.dims;
      for (let r = 0; r < n; r++) out.push(Float32Array.from(t.data.subarray(r * d, (r + 1) * d)));
    }
    return out;
  };
  return {
    name: 'all-MiniLM-L6-v2',
    // Library vectors take a minute or two on a CPU, so they are kept in search/build/ by content hash.
    async embedDocs(texts) {
      // the weights' fingerprint is in the key, so other weights under the same name are embedded again
      const weights = modelFingerprint(model, [models, lib.env && lib.env.cacheDir]);
      const key = crypto.createHash('sha256').update(model).update(weights).update(JSON.stringify(texts)).digest('hex').slice(0, 16);
      const file = path.join(cache, `vectors-${key}.v2.f32`);  // v2: with a header; older files are not read
      const width = (await embed([texts[0] || ' ']))[0].length;  // the model's own width, from one short probe
      // without a fingerprint the weights are unknown, so nothing is read from or written to the cache
      const cached = weights ? readVectors(file, texts.length, width) : null;
      if (cached) return cached;
      const vectors = await embed(texts);
      if (weights) writeVectors(file, vectors);
      return vectors;
    },
    async embedQuery(text) { return (await embed([text]))[0]; },
  };
}

/** Cross-encoder relevance: reads query and passage together, returns sigmoid(logit) per passage. */
async function bgeReranker({ models, model = RERANKER } = {}) {
  const { AutoTokenizer, AutoModelForSequenceClassification } = await transformers(models);
  const [tokenizer, net] = await load(model, models, () => Promise.all([
    AutoTokenizer.from_pretrained(model),
    AutoModelForSequenceClassification.from_pretrained(model, { dtype: 'fp32' }),
  ]));
  return {
    name: 'bge-reranker-base',
    async score(query, texts) {
      const inputs = tokenizer(texts.map(() => query), { text_pair: texts, padding: true, truncation: true });
      const { logits } = await net(inputs);
      return Array.from(logits.sigmoid().data);
    },
  };
}

// Per-model query/passage prefixes and pooling, from each model card. Getting these
// wrong silently halves retrieval quality, so they live beside the loader.
function recipe(model) {
  if (/e5/i.test(model)) return { query: (q) => 'query: ' + q, passage: (p) => 'passage: ' + p, pooling: 'mean' };
  if (/Qwen3-Embedding/i.test(model)) return {
    query: (q) => 'Instruct: Given a question, retrieve relevant passages that answer the question\nQuery: ' + q,
    passage: (p) => p, pooling: 'last_token',
  };
  if (/bge-m3/i.test(model)) return { query: (q) => q, passage: (p) => p, pooling: 'cls' };
  return { query: (q) => q, passage: (p) => p, pooling: 'mean' };
}

/** Any Transformers.js feature-extraction model as a Searcher embedder, vectors cached. */
async function embeddingModel({ models, model, dtype = 'q8', batch = 4, cache = path.join(__dirname, 'build') } = {}) {
  const lib = await transformers(models);
  const { pipeline } = lib;
  const extract = await load(model, models, () => pipeline('feature-extraction', model, { dtype }));
  const { query, passage, pooling } = recipe(model);
  const embed = async (texts) => {
    const out = [];
    for (let i = 0; i < texts.length; i += batch) {
      const t = await extract(texts.slice(i, i + batch).map((x) => x.slice(0, 2000)), { pooling, normalize: true, truncation: true, max_length: 512 });
      const [n, d] = t.dims;
      for (let r = 0; r < n; r++) out.push(Float32Array.from(t.data.subarray(r * d, (r + 1) * d)));
    }
    return out;
  };
  return {
    name: model,
    async embedDocs(texts) {
      const prefixed = texts.map(passage);
      // the weights' fingerprint is in the key, so other weights under the same name are embedded again
      const weights = modelFingerprint(model, [models, lib.env && lib.env.cacheDir]);
      const key = crypto.createHash('sha256').update(model + dtype + pooling).update(weights).update(JSON.stringify(prefixed)).digest('hex').slice(0, 16);
      // v2: a header, a check for NaN and an atomic write (search/vectors.cjs); older files are not read
      const file = path.join(cache, `vectors-${key}.v2.f32`);
      const width = (await embed([prefixed[0] || ' ']))[0].length;  // the model's own width, from one short probe
      // without a fingerprint the weights are unknown, so nothing is read from or written to the cache
      const cached = weights ? readVectors(file, texts.length, width) : null;
      if (cached) return cached;
      const vectors = await embed(prefixed);
      if (weights) writeVectors(file, vectors);
      return vectors;
    },
    embedQuery: async (text) => (await embed([query(text)]))[0],
  };
}

module.exports = { miniLM, bgeReranker, embeddingModel, recipe, MINILM, RERANKER };
