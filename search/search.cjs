#!/usr/bin/env node
// Hybrid search over the knowledge library: finds the lesson that answers a question.
//
//   node search/search.cjs "How do planes stay up?"            hybrid (keywords + meaning)
//   node search/search.cjs "..." --mode bm25|vector|hybrid|rerank [--limit 5] [--json]
//   node search/search.cjs "..." --neural [--models DIR]        MiniLM vectors and bge reranker
//
// Keyword search is Okapi BM25. Vector search is latent semantic analysis (LSA), a model-free
// embedding built from the library itself, or all-MiniLM-L6-v2 with --neural. The two rankings
// are merged with Reciprocal Rank Fusion, score = sum of 1 / (60 + rank). The rerank mode then
// rescores the top 10 passages with the bge-reranker-base cross-encoder (needs --neural).
// Passages are lesson sections from `node knowledge/tool.cjs corpus`; results are whole lessons.
// No dependencies; the neural parts are optional (see search/README.md).
'use strict';
const fs = require('fs');
const path = require('path');

const STOP = new Set(('a an and are as at be been but by can could did do does doing for from had has have '
  + 'how i if in into is it its just me more most my no not of on one or our out so some such than that the '
  + 'their them then there these they this those to too up us very was we were what when where which while '
  + 'who whom why will with would you your about also any each else ever get got lot lots much make makes made '
  + 'tell want really').split(' '));

function stem(w) {
  if (w.length > 4 && w.endsWith('ies')) return w.slice(0, -3) + 'y';
  if (w.length > 4 && /(sses|xes|ches|shes|zzes)$/.test(w)) return w.slice(0, -2);
  if (w.length > 3 && w.endsWith('s') && !/(ss|us|is)$/.test(w)) return w.slice(0, -1);
  return w;
}

/** Lowercase words without accents, stop words or plural s. */
function tokenize(text) {
  return String(text).normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
    .split(/[^a-z0-9]+/).filter((w) => w.length > 1 && !STOP.has(w)).map(stem);
}

function counts(tokens) {
  const m = new Map();
  for (const t of tokens) m.set(t, (m.get(t) || 0) + 1);
  return m;
}

/** Okapi BM25 with the defaults and negative-idf floor of rank_bm25's BM25Okapi. */
class BM25 {
  constructor(docs, { k1 = 1.5, b = 0.75, epsilon = 0.25 } = {}) {
    this.k1 = k1; this.b = b;
    this.tf = docs.map(counts);
    this.len = docs.map((d) => d.length);
    this.avgdl = this.len.reduce((a, n) => a + n, 0) / Math.max(1, docs.length);
    const df = new Map();
    for (const m of this.tf) for (const t of m.keys()) df.set(t, (df.get(t) || 0) + 1);
    const N = docs.length;
    this.idf = new Map();
    let sum = 0; const negative = [];
    for (const [t, n] of df) {
      const idf = Math.log(N - n + 0.5) - Math.log(n + 0.5);
      this.idf.set(t, idf); sum += idf;
      if (idf < 0) negative.push(t);
    }
    const floor = epsilon * (sum / Math.max(1, df.size));
    for (const t of negative) this.idf.set(t, floor);
  }
  scores(query) {
    const out = new Float64Array(this.tf.length);
    for (const q of query) {
      const idf = this.idf.get(q);
      if (idf === undefined) continue;
      for (let i = 0; i < this.tf.length; i++) {
        const f = this.tf[i].get(q);
        if (!f) continue;
        out[i] += idf * (f * (this.k1 + 1)) / (f + this.k1 * (1 - this.b + this.b * this.len[i] / this.avgdl));
      }
    }
    return out;
  }
}

function rng(seed) { // mulberry32
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function dot(a, b) { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
function normalize(v) {
  const n = Math.sqrt(dot(v, v));
  if (n > 0) for (let i = 0; i < v.length; i++) v[i] /= n;
  return v;
}

/** Modified Gram-Schmidt on an array of columns, in place. */
function orthonormalize(cols) {
  for (let k = 0; k < cols.length; k++) {
    for (let j = 0; j < k; j++) {
      const d = dot(cols[j], cols[k]);
      const c = cols[k], q = cols[j];
      for (let i = 0; i < c.length; i++) c[i] -= d * q[i];
    }
    normalize(cols[k]);
  }
  return cols;
}

/** Eigenvalues and eigenvectors of a small symmetric matrix (cyclic Jacobi). Returns columns. */
function symmetricEigen(A) {
  const n = A.length;
  const a = A.map((r) => Float64Array.from(r));
  const v = Array.from({ length: n }, (_, i) => { const r = new Float64Array(n); r[i] = 1; return r; });
  for (let sweep = 0; sweep < 100; sweep++) {
    let off = 0;
    for (let p = 0; p < n; p++) for (let q = p + 1; q < n; q++) off += a[p][q] * a[p][q];
    if (off < 1e-22) break;
    for (let p = 0; p < n; p++) for (let q = p + 1; q < n; q++) {
      if (Math.abs(a[p][q]) < 1e-300) continue;
      const theta = (a[q][q] - a[p][p]) / (2 * a[p][q]);
      const t = Math.sign(theta || 1) / (Math.abs(theta) + Math.sqrt(theta * theta + 1));
      const c = 1 / Math.sqrt(t * t + 1), s = t * c;
      for (let k = 0; k < n; k++) {
        const akp = a[k][p], akq = a[k][q];
        a[k][p] = c * akp - s * akq; a[k][q] = s * akp + c * akq;
      }
      for (let k = 0; k < n; k++) {
        const apk = a[p][k], aqk = a[q][k];
        a[p][k] = c * apk - s * aqk; a[q][k] = s * apk + c * aqk;
      }
      for (let k = 0; k < n; k++) {
        const vkp = v[k][p], vkq = v[k][q];
        v[k][p] = c * vkp - s * vkq; v[k][q] = s * vkp + c * vkq;
      }
    }
  }
  const order = [...Array(n).keys()].sort((i, j) => a[j][j] - a[i][i]);
  return {
    values: order.map((i) => a[i][i]),
    vectors: order.map((i) => Float64Array.from(v, (row) => row[i])),
  };
}

/**
 * Latent semantic analysis: tf-idf rows reduced by a seeded randomized SVD. Words that appear in
 * similar passages end up close together, so "plane" can find a passage about "lift" and "wings".
 */
class LSA {
  constructor(docs, { dims = 128, oversample = 10, iterations = 2, seed = 1, minDf = 2 } = {}) {
    const df = new Map();
    for (const d of docs) for (const t of new Set(d)) df.set(t, (df.get(t) || 0) + 1);
    this.vocab = new Map();
    for (const [t, n] of df) if (n >= minDf) this.vocab.set(t, this.vocab.size);
    const N = docs.length;
    this.idf = new Float64Array(this.vocab.size);
    for (const [t, j] of this.vocab) this.idf[j] = Math.log((1 + N) / (1 + df.get(t))) + 1;
    const rows = docs.map((d) => this.weigh(d));
    const n = this.vocab.size;
    const l = Math.min(dims + oversample, n, N);
    const random = rng(seed);
    const gauss = () => Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random());
    const times = (cols) => cols.map((c) => { // A * cols, cols are vocabulary-length
      const out = new Float64Array(N);
      rows.forEach((r, i) => { let s = 0; for (let k = 0; k < r.idx.length; k++) s += r.val[k] * c[r.idx[k]]; out[i] = s; });
      return out;
    });
    const timesT = (cols) => cols.map((c) => { // A^T * cols, cols are document-length
      const out = new Float64Array(n);
      rows.forEach((r, i) => { const x = c[i]; if (x) for (let k = 0; k < r.idx.length; k++) out[r.idx[k]] += r.val[k] * x; });
      return out;
    });
    let Q = orthonormalize(timesT(Array.from({ length: l }, () => Float64Array.from({ length: N }, gauss))));
    for (let it = 0; it < iterations; it++) Q = orthonormalize(timesT(orthonormalize(times(Q))));
    const B = times(Q); // N x l, as l columns
    const G = Array.from({ length: l }, (_, i) => Array.from({ length: l }, (_, j) => dot(B[i], B[j])));
    const { values, vectors } = symmetricEigen(G);
    const keep = Math.min(dims, l);
    this.dims = keep;
    this.singular = values.slice(0, keep).map((x) => Math.sqrt(Math.max(0, x)));
    // V = Q W: one row per vocabulary word, keep columns
    this.V = Array.from({ length: n }, () => new Float32Array(keep));
    for (let c = 0; c < keep; c++) {
      const w = vectors[c];
      for (let j = 0; j < n; j++) {
        let s = 0; for (let k = 0; k < l; k++) s += Q[k][j] * w[k];
        this.V[j][c] = s;
      }
    }
    this.docVectors = rows.map((r) => this.project(r));
  }
  weigh(tokens) {
    const idx = [], val = [];
    for (const [t, f] of counts(tokens)) {
      const j = this.vocab.get(t);
      if (j === undefined) continue;
      idx.push(j); val.push((1 + Math.log(f)) * this.idf[j]);
    }
    const norm = Math.sqrt(val.reduce((s, x) => s + x * x, 0)) || 1;
    return { idx, val: val.map((x) => x / norm) };
  }
  project(row) {
    const out = new Float32Array(this.dims);
    for (let k = 0; k < row.idx.length; k++) {
      const v = this.V[row.idx[k]], x = row.val[k];
      for (let c = 0; c < this.dims; c++) out[c] += x * v[c];
    }
    return normalize(out);
  }
  embed(text) { return this.project(this.weigh(tokenize(text))); }
}

/** Ranks indices by score, highest first; ties keep index order. */
function rank(scores) {
  return [...scores.keys()].sort((i, j) => scores[j] - scores[i] || i - j);
}

/** Reciprocal Rank Fusion: score(d) = sum over rankings of 1 / (k + rank), rank counted from 1. */
function rrf(rankings, k = 60) {
  const score = new Map();
  for (const r of rankings) r.forEach((d, i) => score.set(d, (score.get(d) || 0) + 1 / (k + i + 1)));
  return [...score.keys()].sort((a, b) => score.get(b) - score.get(a) || a - b);
}

function lessonOf(row) { return row.id.split('#')[0]; }

/** True if a lesson id matches a label written without the field code. */
function sameLesson(id, label) { return id === label || id.endsWith('/' + label); }

function passageText(row) { return `${row.lesson}. ${row.section}. ${row.text}`; }

class Searcher {
  /**
   * rows: corpus rows ({id, lesson, section, text, ...}).
   * embedder: 'lsa' (default) or { name, embedDocs(texts), embedQuery(text) } returning unit vectors.
   * reranker: optional { name, score(query, texts) } returning higher-is-better scores.
   */
  static async create(rows, { embedder = 'lsa', reranker = null, rrfK = 60, rerankTop = 10, lsa = {} } = {}) {
    const s = new Searcher();
    s.rows = rows; s.rrfK = rrfK; s.rerankTop = rerankTop; s.reranker = reranker;
    const texts = rows.map(passageText);
    const tokens = texts.map(tokenize);
    s.bm25 = new BM25(tokens);
    if (embedder === 'lsa') {
      const model = new LSA(tokens, lsa);
      s.embedder = { name: 'lsa', embedQuery: async (q) => model.embed(q) };
      s.vectors = model.docVectors;
    } else {
      s.embedder = embedder;
      s.vectors = await embedder.embedDocs(texts);
    }
    return s;
  }
  /** Cosine similarity of every passage to the query (unit vectors). */
  async cosineScores(query) {
    const q = await this.embedder.embedQuery(query);
    return Float64Array.from(this.vectors, (v) => dot(v, q));
  }
  /** Passage indices, best first, for one mode. */
  async ranking(query, mode = 'hybrid', cos = null) {
    const keyword = () => rank(this.bm25.scores(tokenize(query)));
    const vector = async () => rank(cos || await this.cosineScores(query));
    if (mode === 'bm25') return keyword();
    if (mode === 'vector') return vector();
    const fused = rrf([keyword(), await vector()], this.rrfK);
    if (mode === 'hybrid') return fused;
    if (mode !== 'rerank') throw new Error(`Unknown mode ${mode}: use bm25, vector, hybrid or rerank`);
    if (!this.reranker) throw new Error('The rerank mode needs a reranker (run with --neural).');
    const top = fused.slice(0, this.rerankTop);
    const scores = await this.reranker.score(query, top.map((i) => passageText(this.rows[i])));
    const order = top.map((d, i) => [d, scores[i], i]).sort((a, b) => b[1] - a[1] || a[2] - b[2]).map((x) => x[0]);
    return order.concat(fused.slice(this.rerankTop));
  }
  /** Whole lessons, best first, each with its best passage. */
  async search(query, { mode = 'hybrid', limit = 5 } = {}) {
    const cos = mode === 'bm25' ? null : await this.cosineScores(query);
    const seen = new Map();
    for (const i of await this.ranking(query, mode, cos)) {
      const row = this.rows[i], id = lessonOf(row);
      if (!seen.has(id)) seen.set(id, { lesson: id, title: row.lesson, section: row.section, passage: row.text, row, score: cos ? cos[i] : null });
      if (seen.size >= limit) break;
    }
    return [...seen.values()];
  }
}

/** Corpus rows from a corpus.jsonl file, or built straight from knowledge/ when it exists. */
function loadCorpus(file) {
  const parse = (f) => fs.readFileSync(f, 'utf8').split('\n').filter((l) => l.trim()).map((l) => JSON.parse(l));
  if (file) return parse(file);
  const root = path.join(__dirname, '..', 'knowledge');
  const tool = path.join(root, 'tool.cjs');
  if (fs.existsSync(tool)) {
    const lib = require(tool);
    if (typeof lib.corpus === 'function' && typeof lib.load === 'function') return lib.corpus(lib.load());
  }
  const built = path.join(root, 'build', 'corpus.jsonl');
  if (fs.existsSync(built)) return parse(built);
  throw new Error('No knowledge library found. Merge the knowledge folder first, or pass --corpus FILE '
    + '(a corpus.jsonl from `node knowledge/tool.cjs corpus`).');
}

function option(args, name, fallback) {
  const i = args.indexOf(name);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : fallback;
}

/** Searcher from command-line options: --corpus, --neural, --models. */
async function fromArgs(args) {
  const rows = loadCorpus(option(args, '--corpus'));
  if (!args.includes('--neural')) return Searcher.create(rows);
  const neural = require('./neural.cjs');
  const models = option(args, '--models');
  const embedder = await neural.miniLM({ models });
  const reranker = await neural.bgeReranker({ models });
  return Searcher.create(rows, { embedder, reranker });
}

module.exports = { STOP, stem, tokenize, BM25, LSA, rrf, rank, symmetricEigen, orthonormalize, Searcher,
  loadCorpus, fromArgs, option, lessonOf, sameLesson, passageText };

if (require.main === module) {
  (async () => {
    const args = process.argv.slice(2);
    const valued = new Set(['--mode', '--limit', '--corpus', '--models']);
    const query = args.filter((a, i) => !a.startsWith('--') && !valued.has(args[i - 1])).join(' ');
    if (!query) {
      console.error('Usage: node search/search.cjs "question" [--mode bm25|vector|hybrid|rerank] [--limit 5] [--json] [--neural]');
      process.exit(2);
    }
    const mode = option(args, '--mode', args.includes('--neural') ? 'rerank' : 'hybrid');
    const s = await fromArgs(args);
    const hits = await s.search(query, { mode, limit: Number(option(args, '--limit', 5)) });
    if (args.includes('--json')) {
      console.log(JSON.stringify(hits.map(({ row, ...h }) => h), null, 2));
      return;
    }
    hits.forEach((h, i) => console.log(`${i + 1}. ${h.title} (${h.lesson})\n   ${h.section}: ${h.passage.replace(/\s+/g, ' ').slice(0, 160)}…`));
  })().catch((e) => { console.error(e.message); process.exit(1); });
}
