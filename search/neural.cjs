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
// The vector cache: an 8-byte header (vector width, vector count) and the vectors, written to a
// temporary name and renamed, so an interrupted write cannot leave a short file that reads as valid.
function readVectors(file, count) {
  if (!fs.existsSync(file)) return null;
  const buf = fs.readFileSync(file);
  if (buf.length < 8) return null;
  const d = buf.readUInt32LE(0), n = buf.readUInt32LE(4);
  if (n !== count || d < 1 || buf.length !== 8 + 4 * d * n) return null;
  const all = new Float32Array(new Uint8Array(buf.subarray(8)).buffer);
  return Array.from({ length: n }, (_, i) => all.slice(i * d, (i + 1) * d));
}

function writeVectors(file, vectors) {
  const d = vectors.length ? vectors[0].length : 0;
  if (vectors.some((v) => v.length !== d)) throw new Error('vectors of different widths');
  const head = Buffer.alloc(8);
  head.writeUInt32LE(d, 0); head.writeUInt32LE(vectors.length, 4);
  const flat = new Float32Array(d * vectors.length);
  vectors.forEach((v, i) => flat.set(v, i * d));
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file + '.part', Buffer.concat([head, Buffer.from(flat.buffer)]));
  fs.renameSync(file + '.part', file);
}

async function miniLM({ models, model = MINILM, batch = 32, cache = path.join(__dirname, 'build') } = {}) {
  const { pipeline } = await transformers(models);
  const extract = await load(model, models, () => pipeline('feature-extraction', model, { dtype: 'fp32' }));
  const embed = async (texts) => {
    const out = [];
    for (let i = 0; i < texts.length; i += batch) {
      const t = await extract(texts.slice(i, i + batch), { pooling: 'mean', normalize: true });
      const [n, d] = t.dims;
      for (let r = 0; r < n; r++) out.push(Float32Array.from(t.data.subarray(r * d, (r + 1) * d)));
    }
    return out;
  };
  return {
    name: 'all-MiniLM-L6-v2',
    // Library vectors take a minute or two on a CPU, so they are kept in search/build/ by content hash.
    async embedDocs(texts) {
      const key = crypto.createHash('sha256').update(model).update(JSON.stringify(texts)).digest('hex').slice(0, 16);
      const file = path.join(cache, `vectors-${key}.v2.f32`);  // v2: with a header; older files are not read
      const cached = readVectors(file, texts.length);
      if (cached) return cached;
      const vectors = await embed(texts);
      writeVectors(file, vectors);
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

module.exports = { miniLM, bgeReranker, MINILM, RERANKER, readVectors, writeVectors };
