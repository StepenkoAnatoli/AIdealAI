'use strict';
// Embedding + reranker bake-off for library grounding. See general/BAKEOFF.md for results.
//
//   npm install --no-save @huggingface/transformers@4
//   node general/bakeoff.cjs baseline
//   node general/bakeoff.cjs embed Xenova/multilingual-e5-small
//   node general/bakeoff.cjs embed Xenova/bge-m3
//   node general/bakeoff.cjs embed onnx-community/Qwen3-Embedding-0.6B-ONNX
//   node general/bakeoff.cjs rerank Xenova/multilingual-e5-small onnx-community/bge-reranker-v2-m3-ONNX
//
// Golden set: general/golden.json (95 EN covered, 17 HE covered, 13 known gaps; 97 EN with two
// duplicates when the 2026-12-20 results in BAKEOFF.md were measured).
// Metrics: Recall@1/3/5 and MRR on covered questions, split EN/HE; for gaps, the top
// score distribution, so an abstention threshold can be chosen with a false-ground budget.
// Vectors are cached in general/build/ (gitignored); results print as JSON lines.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { Searcher, loadCorpus, lessonOf, sameLesson, passageText, rrf, rank, tokenize } = require('../search/search.cjs');

const golden = require('./golden.json').questions;
const rows = loadCorpus();
const lessons = [...new Set(rows.map((r) => lessonOf(r)))];

const { recipe } = require('../search/neural.cjs');
const { readVectors, writeVectors, modelFingerprint } = require('../search/vectors.cjs');

async function transformers() {
  try { return await import('@huggingface/transformers'); }
  catch { throw new Error('Needs Transformers.js: npm install --no-save @huggingface/transformers@4'); }
}

async function embedder(model, dtype = 'q8') {
  const lib = await transformers();
  const { pipeline } = lib;
  const extract = await pipeline('feature-extraction', model, { dtype });
  const { query, passage, pooling } = recipe(model);
  const embed = async (texts, batch = 2) => {
    const out = [];
    for (let i = 0; i < texts.length; i += batch) { if (texts.length > 100 && i % (batch * 10) === 0) console.error(`  embed ${i}/${texts.length}`);
      const t = await extract(texts.slice(i, i + batch).map((x) => x.slice(0, 2000)), { pooling, normalize: true, truncation: true, max_length: 512 });
      const [n, d] = t.dims;
      for (let r = 0; r < n; r++) out.push(Float32Array.from(t.data.subarray(r * d, (r + 1) * d)));
    }
    return out;
  };
  return {
    name: model, pooling,
    async embedDocs() {
      const texts = rows.map((r) => passage(passageText(r)));
      // the weights' fingerprint is in the key, so other weights under the same name are embedded again
      const weights = modelFingerprint(model, [lib.env && lib.env.cacheDir]);
      const key = crypto.createHash('sha256').update(model + dtype + pooling).update(weights).update(JSON.stringify(texts)).digest('hex').slice(0, 16);
      const dir = path.join(__dirname, 'build');
      // v2: a header, a check for NaN and an atomic write (search/vectors.cjs); older files are not read
      const file = path.join(dir, `vectors-${key}.v2.f32`);
      const probe = await embed([texts[0]]);
      const dims = probe[0].length;  // the model's own width: a cache of another width is recomputed
      // without a fingerprint the weights are unknown, so nothing is read from or written to the cache
      const cached = weights ? readVectors(file, texts.length, dims) : null;
      if (cached) return { vectors: cached, cached: true, ms: 0 };
      const t0 = Date.now();
      // Checkpoint every 160 passages so an OOM/restart resumes instead of restarting.
      const part = file + '.part';
      let vectors = [];
      // The checkpoint has the same header; its count says how many vectors it holds.
      // without a fingerprint a checkpoint cannot be trusted either, so it is not read, written or removed
      const head = weights && fs.existsSync(part) ? fs.readFileSync(part).subarray(0, 8) : Buffer.alloc(0);
      const held = head.length === 8 ? head.readUInt32LE(4) : 0;
      const resumed = weights && held && held <= texts.length ? readVectors(part, held, dims) : null;
      if (resumed) {
        vectors = resumed;
        console.error(`  resuming from checkpoint: ${vectors.length}/${texts.length}`);
      }
      for (let i = vectors.length; i < texts.length; i += 160) {
        vectors.push(...await embed(texts.slice(i, i + 160)));
        if (weights) {
          writeVectors(part, vectors);
          console.error(`  checkpoint ${vectors.length}/${texts.length}`);
        }
      }
      if (weights) {
        writeVectors(file, vectors);
        fs.rmSync(part, { force: true });
      }
      return { vectors, cached: false, ms: Date.now() - t0 };
    },
    embedQuery: async (q) => (await embed([query(q)]))[0],
  };
}

function dot(a, b) { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }

/** Lesson ranking (best passage per lesson) + top passage score, from passage scores. */
function lessonRanking(scores) {
  const best = new Map();
  rows.forEach((r, i) => {
    const id = lessonOf(r);
    if (!best.has(id) || scores[i] > best.get(id).score) best.set(id, { lesson: id, score: scores[i], passage: i });
  });
  return [...best.values()].sort((a, b) => b.score - a.score);
}

function evaluate(name, perQuestion) {
  const groups = { en: [], he: [], gap: [] };
  golden.forEach((g, i) => groups[g.lessons.length ? g.lang : 'gap'].push(perQuestion[i]));
  const covered = (list) => {
    const n = list.length;
    const at = (k) => list.filter((r) => r.rank && r.rank <= k).length / n;
    return {
      n, recall1: +at(1).toFixed(3), recall3: +at(3).toFixed(3), recall5: +at(5).toFixed(3),
      mrr: +(list.reduce((s, r) => s + (r.rank ? 1 / r.rank : 0), 0) / n).toFixed(3),
    };
  };
  const gapScores = groups.gap.map((r) => r.topScore).sort((a, b) => a - b);
  const coveredScores = [...groups.en, ...groups.he].map((r) => r.topScore).sort((a, b) => a - b);
  // Abstention thresholds: false-ground rate on gaps vs covered kept.
  const thresholds = [0.3, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9].map((t) => ({
    threshold: t,
    falseGround: +(gapScores.filter((s) => s >= t).length / gapScores.length).toFixed(3),
    coveredKept: +(coveredScores.filter((s) => s >= t).length / coveredScores.length).toFixed(3),
  }));
  return {
    name, en: covered(groups.en), he: covered(groups.he),
    gapTopScores: gapScores.map((s) => +s.toFixed(3)),
    coveredTopScoreP10: +coveredScores[Math.floor(coveredScores.length * 0.1)].toFixed(3),
    thresholds,
  };
}

function rankOf(g, ranking) {
  if (!g.lessons.length) return null;
  const i = ranking.findIndex((r) => g.lessons.some((l) => sameLesson(r.lesson, l)));
  return i < 0 ? null : i + 1;
}

async function baseline() {
  const searcher = await Searcher.create(rows);
  for (const mode of ['bm25', 'vector', 'hybrid']) {
    const per = [];
    for (const g of golden) {
      const order = await searcher.ranking(g.q, mode);
      const scores = new Float64Array(rows.length);
      order.forEach((passageIdx, i) => { scores[passageIdx] = 1 / (i + 1); });
      // For threshold analysis use BM25 max score in bm25 mode, else rank score is meaningless: report 0.
      const ranking = lessonRanking(scores);
      const topScore = mode === 'bm25'
        ? Math.max(...searcher.bm25.scores(tokenize(g.q)))
        : ranking[0].score;
      per.push({ rank: rankOf(g, ranking), topScore });
    }
    console.log(JSON.stringify(evaluate('baseline-' + mode, per)));
  }
}

async function embedRun(model, dtype) {
  const emb = await embedder(model, dtype);
  const { vectors, cached, ms } = await emb.embedDocs();
  console.error(`${model}: ${vectors.length} passages x ${vectors[0].length} dims, cached=${cached}, embedDocsMs=${ms}`);
  const searcher = await Searcher.create(rows, {
    embedder: { name: model, embedDocs: async () => vectors, embedQuery: (q) => emb.embedQuery(q) },
  });
  for (const mode of ['vector', 'hybrid']) {
    const per = [];
    const t0 = Date.now();
    for (const g of golden) {
      const qv = await emb.embedQuery(g.q);
      const cos = Float64Array.from(vectors, (v) => dot(v, qv));
      let ranking;
      if (mode === 'vector') ranking = lessonRanking(cos);
      else {
        const fused = rrf([rank(searcher.bm25.scores(tokenize(g.q))), rank(cos)], 60);
        const scores = new Float64Array(rows.length);
        fused.forEach((passageIdx, i) => { scores[passageIdx] = 1 / (60 + i + 1); });
        ranking = lessonRanking(scores);
        ranking.topCos = Math.max(...cos);
      }
      per.push({ rank: rankOf(g, ranking), topScore: mode === 'vector' ? ranking[0].score : ranking.topCos });
    }
    const result = evaluate(`${model}:${mode}`, per);
    result.embedDocsMs = ms; result.cached = cached; result.queryMsPerQuestion = Math.round((Date.now() - t0) / golden.length);
    result.dims = vectors[0].length;
    console.log(JSON.stringify(result));
  }
}

async function rerankRun(embedModel, rerankModel, dtype = 'q8') {
  const emb = await embedder(embedModel, dtype);
  const { vectors } = await emb.embedDocs();
  const { AutoTokenizer, AutoModelForSequenceClassification } = await transformers();
  const tokenizer = await AutoTokenizer.from_pretrained(rerankModel);
  const net = await AutoModelForSequenceClassification.from_pretrained(rerankModel, { dtype });
  const searcher = await Searcher.create(rows);
  const per = [];
  const t0 = Date.now();
  for (const g of golden) {
    const qv = await emb.embedQuery(g.q);
    const cos = Float64Array.from(vectors, (v) => dot(v, qv));
    const fused = rrf([rank(searcher.bm25.scores(tokenize(g.q))), rank(cos)], 60);
    const top = fused.slice(0, 20);
    const texts = top.map((i) => passageText(rows[i]));
    const scores = [];
    for (let i = 0; i < texts.length; i += 4) {
      const chunk = texts.slice(i, i + 4);
      const inputs = tokenizer(chunk.map(() => g.q), { text_pair: chunk, padding: true, truncation: true, max_length: 512 });
      const { logits } = await net(inputs);
      scores.push(...Array.from(logits.sigmoid().data));
    }
    const passageScores = new Float64Array(rows.length).fill(-1);
    top.forEach((passageIdx, i) => { passageScores[passageIdx] = scores[i]; });
    const ranking = lessonRanking(passageScores).filter((r) => r.score >= 0);
    per.push({ rank: rankOf(g, ranking), topScore: Math.max(...scores) });
  }
  const result = evaluate(`${embedModel}+rerank:${rerankModel}`, per);
  result.queryMsPerQuestion = Math.round((Date.now() - t0) / golden.length);
  console.log(JSON.stringify(result));
}

(async () => {
  const [cmd, a, b] = process.argv.slice(2);
  if (cmd === 'baseline') await baseline();
  else if (cmd === 'embed') await embedRun(a, b || 'q8');
  else if (cmd === 'rerank') await rerankRun(a, b);
  else { console.error('Usage: bakeoff.cjs baseline | embed MODEL [dtype] | rerank EMBED_MODEL RERANK_MODEL'); process.exit(2); }
})().catch((e) => { console.error(e.stack || e.message); process.exit(1); });
