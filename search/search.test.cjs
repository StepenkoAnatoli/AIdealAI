// Run with: node --test search/search.test.cjs
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { tokenize, BM25, LSA, rrf, symmetricEigen, Searcher, loadCorpus, sameLesson } = require('./search.cjs');
const { firstRight, evaluate, missingLabels, paired } = require('./eval.cjs');

const row = (id, lesson, section, text) => ({ id, field: '0000', subject: id.split('/')[1], lesson, section, levels: [3], sources: [], text });
const ROWS = [
  row('0533/fluid-dynamics/01-fluids#lift', 'Fluids', 'Lift', 'Air flowing over a wing is turned downward, so the wing is pushed up. This lift keeps an aircraft flying. Pressure falls where the air speeds up.'),
  row('0533/fluid-dynamics/01-fluids#pressure', 'Fluids', 'Pressure', 'Pressure in a still liquid grows with depth. Divers feel it in their ears.'),
  row('0511/biology/03-how-living-things-work#heart', 'How Living Things Work', 'Circulation', 'The heart is a muscle that pumps blood through arteries and veins to carry oxygen to every cell.'),
  row('0511/biology/01-cells#division', 'Cells', 'Cell division', 'In mitosis a cell copies its chromosomes and splits into two identical daughter cells.'),
  row('0612/sql/01-sql-queries#where', 'SQL queries', 'Filtering rows', 'SELECT name FROM customers WHERE city = \'London\' returns only the customers in London.'),
  row('0612/sql/01-sql-queries#join', 'SQL queries', 'Joins', 'A JOIN combines rows from two tables, such as customers and their orders, on a shared key.'),
];

test('modelFingerprint follows symlinks, and gives up on a link it cannot read', () => {
  // GPT's review of 82b0c7f and 6680c89: a symlinked model.onnx was skipped, so new weights kept the fingerprint
  const { modelFingerprint } = require('./vectors.cjs');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'fingerprint-'));
  try {
    const model = path.join(dir, 'models', 'Org/model');
    fs.mkdirSync(model, { recursive: true });
    fs.writeFileSync(path.join(model, 'config.json'), '{}');
    const blob = path.join(dir, 'blob-a');
    fs.writeFileSync(blob, 'first weights');
    fs.symlinkSync(blob, path.join(model, 'model.onnx'));
    const first = modelFingerprint('Org/model', [path.join(dir, 'models')]);
    assert.ok(first);
    const when = fs.statSync(blob).mtime;
    fs.writeFileSync(blob, 'other weights');
    fs.utimesSync(blob, when, when);
    assert.notEqual(modelFingerprint('Org/model', [path.join(dir, 'models')]), first, 'new weights behind the link');
    // a linked folder of weights (as in a Hugging Face snapshot) counts too
    fs.rmSync(path.join(model, 'model.onnx'));
    const onnx = path.join(dir, 'onnx-a');
    fs.mkdirSync(onnx);
    fs.writeFileSync(path.join(onnx, 'model.onnx'), 'first weights');
    fs.symlinkSync(onnx, path.join(model, 'onnx'));
    const folder = modelFingerprint('Org/model', [path.join(dir, 'models')]);
    fs.writeFileSync(path.join(onnx, 'model.onnx'), 'other weights');
    assert.notEqual(modelFingerprint('Org/model', [path.join(dir, 'models')]), folder, 'new weights in a linked folder');
    // a broken link: the weights cannot be identified, so there is no fingerprint and nothing is cached
    fs.symlinkSync(path.join(dir, 'missing'), path.join(model, 'tokenizer.json'));
    assert.equal(modelFingerprint('Org/model', [path.join(dir, 'models')]), '', 'a broken link');
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('tokenize drops stop words, accents and plural s', () => {
  assert.deepEqual(tokenize('What are the Schrödinger cats doing in Dijkstra\'s classes?'), ['schrodinger', 'cat', 'dijkstra', 'class']);
  assert.deepEqual(tokenize('Studies of bodies, boxes, matches and cases'), ['study', 'body', 'box', 'match', 'case']);
  assert.deepEqual(tokenize('class bus analysis glass'), ['class', 'bus', 'analysis', 'glass']);
});

test('BM25 scores match rank_bm25 BM25Okapi, including the negative-idf floor', () => {
  // Reference values from rank_bm25 0.2.2: BM25Okapi(docs).get_scores(query)
  const docs = [['cat', 'sat', 'mat'], ['dog', 'sat', 'log'], ['cat', 'cat', 'dog'], ['bird', 'flew'], ['cat', 'bird']];
  const bm = new BM25(docs);
  const close = (got, want) => want.forEach((w, i) => assert.ok(Math.abs(got[i] - w) < 1e-9, `doc ${i}: ${got[i]} vs ${w}`));
  close(bm.scores(['cat', 'sat']), [0.4472509032, 0.3146862645, 0.1929474847, 0, 0.1581672514]);
  close(bm.scores(['bird', 'dog', 'dog']), [0, 0.6293725289, 0.6293725289, 0.3754625816, 0.3754625816]);
});

test('symmetricEigen recovers eigenpairs, largest first', () => {
  const A = [[4, 1, 0], [1, 3, 1], [0, 1, 2]];
  const { values, vectors } = symmetricEigen(A);
  assert.ok(values[0] >= values[1] && values[1] >= values[2]);
  values.forEach((lambda, k) => {
    const v = vectors[k];
    const Av = A.map((r) => r.reduce((s, x, j) => s + x * v[j], 0));
    Av.forEach((x, i) => assert.ok(Math.abs(x - lambda * v[i]) < 1e-9));
  });
  assert.ok(Math.abs(values.reduce((a, b) => a + b) - 9) < 1e-9); // trace
});

test('LSA links words that share contexts and is deterministic', () => {
  const docs = [
    'car engine fuel road', 'automobile engine fuel road', 'car wheel road driver', 'automobile wheel driver',
    'cat milk fur pet', 'kitten milk fur pet', 'cat whiskers pet', 'kitten whiskers fur',
  ].map(tokenize);
  const a = new LSA(docs, { dims: 2, minDf: 1 });
  const b = new LSA(docs, { dims: 2, minDf: 1 });
  assert.deepEqual(Array.from(a.embed('automobile')), Array.from(b.embed('automobile')));
  const sim = (x, y) => x.reduce((s, v, i) => s + v * y[i], 0);
  const q = a.embed('automobile');
  // "car wheel road driver" never says automobile but is about the same thing
  assert.ok(sim(q, a.docVectors[2]) > sim(q, a.docVectors[6]));
  assert.ok(Math.abs(sim(q, q) - 1) < 1e-6);
});

test('rrf adds 1/(k + rank) across rankings', () => {
  // 0: 1/61 + 1/62, 2: 1/63 + 1/61, 1: 1/62 + 1/63
  assert.deepEqual(rrf([[0, 1, 2], [2, 0, 1]], 60), [0, 2, 1]);
  assert.deepEqual(rrf([[5], [7]], 60), [5, 7]); // ties keep the smaller index first
});

test('search returns whole lessons with their best passage in every mode', async () => {
  const s = await Searcher.create(ROWS, { lsa: { dims: 4, minDf: 1 } });
  for (const mode of ['bm25', 'vector', 'hybrid']) {
    const hits = await s.search('customers in London', { mode, limit: 3 });
    assert.equal(hits[0].lesson, '0612/sql/01-sql-queries', mode);
    assert.equal(new Set(hits.map((h) => h.lesson)).size, hits.length);
  }
  const [top] = await s.search('Why does an aircraft wing get pushed up?');
  assert.equal(top.lesson, '0533/fluid-dynamics/01-fluids');
  assert.equal(top.section, 'Lift');
  await assert.rejects(s.search('x', { mode: 'rerank' }), /needs a reranker/);
  await assert.rejects(s.search('x', { mode: 'other' }), /Unknown mode/);
});

test('rerank reorders only the top passages and accepts any embedder', async () => {
  const words = ['heart', 'blood', 'cell', 'customer', 'wing', 'pressure'];
  const embedder = { // bag-of-words stand-in for MiniLM
    name: 'fake',
    async embedDocs(texts) { return texts.map((t) => this.vec(t)); },
    async embedQuery(t) { return this.vec(t); },
    vec(t) { const v = Float32Array.from(words, (w) => (t.toLowerCase().includes(w) ? 1 : 0)); const n = Math.hypot(...v) || 1; return v.map((x) => x / n); },
  };
  const calls = [];
  const reranker = { name: 'fake', async score(q, texts) { calls.push(texts.length); return texts.map((t) => (t.includes('mitosis') ? 1 : 0)); } };
  const s = await Searcher.create(ROWS, { embedder, reranker, rerankTop: 3 });
  const plain = await s.ranking('cell blood', 'hybrid');
  const reranked = await s.ranking('cell blood', 'rerank');
  assert.deepEqual(calls, [3]);
  assert.equal(reranked.length, plain.length);
  assert.deepEqual(reranked.slice(3), plain.slice(3));
  assert.deepEqual(new Set(reranked.slice(0, 3)), new Set(plain.slice(0, 3)));
  assert.equal(ROWS[reranked[0]].section, 'Cell division');
});

test('evaluation counts the first right lesson, ties to labels without field codes', async () => {
  assert.ok(sameLesson('0612/sql/01-sql-queries', 'sql/01-sql-queries'));
  assert.ok(!sameLesson('0612/nosql/01-sql-queries', 'sql/01-sql-queries'));
  assert.equal(firstRight(['a/x', 'b/y'], ['y']), 2);
  assert.equal(firstRight(['a/x'], ['z']), Infinity);
  const questions = [
    { q: 'customers in London', lessons: ['sql/01-sql-queries'] },
    { q: 'how blood moves round the body', lessons: ['biology/03-how-living-things-work'] },
  ];
  assert.deepEqual(missingLabels(ROWS, [...questions, { q: 'x', lessons: ['gone/01-old'] }]), ['gone/01-old']);
  const s = await Searcher.create(ROWS, { lsa: { dims: 4, minDf: 1 } });
  const [bm25, hybrid] = await evaluate([{ name: 'b', searcher: s, mode: 'bm25' }, { name: 'h', searcher: s, mode: 'hybrid' }], questions);
  assert.equal(bm25.top1, 2);
  assert.equal(bm25.mrr, 1);
  assert.deepEqual(paired(hybrid, bm25), { gained: 0, lost: 2 - hybrid.top1 });
});

test('loadCorpus reads a corpus.jsonl file', () => {
  const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'search-')), 'corpus.jsonl');
  fs.writeFileSync(file, ROWS.map((r) => JSON.stringify(r)).join('\n') + '\n');
  assert.deepEqual(loadCorpus(file), ROWS);
});

test('the labelled questions are well formed', () => {
  const { questions } = require('./questions.json');
  assert.ok(questions.length >= 50);
  assert.equal(new Set(questions.map((q) => q.q)).size, questions.length);
  for (const q of questions) {
    assert.ok(q.q.trim() && q.lessons.length);
    for (const l of q.lessons) assert.match(l, /^[a-z0-9-]+\/\d\d-[a-z0-9-]+$/);
  }
});

test('the vector cache refuses a cut-off or mismatched file', () => {
  // Fable's engineering review: a file cut to 64 bytes was read as 4-wide vectors instead of 8
  const { readVectors, writeVectors } = require('./vectors.cjs');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'vectors-'));
  const file = path.join(dir, 'v.f32');
  const vectors = [Float32Array.from([1, 2, 3, 4, 5, 6, 7, 8]), Float32Array.from([8, 7, 6, 5, 4, 3, 2, 1])];
  writeVectors(file, vectors);
  assert.deepStrictEqual(readVectors(file, 2).map((v) => [...v]), vectors.map((v) => [...v]));
  assert.ok(!fs.existsSync(file + '.part'));
  assert.strictEqual(readVectors(file, 3), null);
  for (const cut of [71, 64, 62, 4]) {  // the whole file is 8 + 4 * 8 * 2 = 72 bytes
    fs.writeFileSync(file, fs.readFileSync(file).subarray(0, cut));
    assert.strictEqual(readVectors(file, 2), null, String(cut));
    writeVectors(file, vectors);
  }
});

test('the vector cache refuses vectors that are not finite numbers', () => {
  // GPT's review: a cache holding NaN or infinity passed the size checks
  const { readVectors } = require('./vectors.cjs');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'vectors-'));
  const file = path.join(dir, 'v.f32');
  for (const bits of [0x7fc00000, 0x7f800000, 0xff800000]) {  // NaN, +infinity, -infinity
    const buf = Buffer.alloc(16);
    buf.writeUInt32LE(2, 0); buf.writeUInt32LE(1, 4); buf.writeFloatLE(0.5, 8); buf.writeUInt32LE(bits, 12);
    fs.writeFileSync(file, buf);
    assert.strictEqual(readVectors(file, 1), null, bits.toString(16));
  }
});

test('the vector cache writes through its own temporary file, and refuses a wrong width', () => {
  // The owner's review of bd3d7e4: every writer used the same .part name, so two writers could interfere;
  // and a structurally valid cache of the wrong width was accepted
  const { readVectors, writeVectors } = require('./vectors.cjs');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'vectors-'));
  const file = path.join(dir, 'v.f32');
  fs.mkdirSync(file + '.part');  // another writer's name is taken (here by a folder, so a shared name fails)
  fs.writeFileSync(path.join(file + '.part', 'other'), 'x');
  const vectors = [Float32Array.from([1, 2, 3, 4]), Float32Array.from([4, 3, 2, 1])];
  writeVectors(file, vectors);
  assert.deepEqual(readVectors(file, 2).map((v) => [...v]), vectors.map((v) => [...v]));
  assert.ok(fs.existsSync(path.join(file + '.part', 'other')), "the other writer's file is untouched");
  assert.deepEqual(fs.readdirSync(dir).sort(), ['v.f32', 'v.f32.part'], 'no temporary file is left');
  assert.equal(readVectors(file, 2, 4).length, 2);
  assert.strictEqual(readVectors(file, 2, 8), null, 'a 4-wide cache is refused where 8 are expected');
});

test('miniLM refuses a cached file of another width', async () => {
  // The owner's review of bd3d7e4: a structurally valid cache of the wrong width was used
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'minilm-'));
  try {
    const mod = path.join(dir, 'node_modules/@huggingface/transformers');
    fs.mkdirSync(mod, { recursive: true });
    fs.writeFileSync(path.join(mod, 'package.json'), '{"name":"@huggingface/transformers","main":"index.js"}');
    fs.writeFileSync(path.join(mod, 'index.js'), `let calls = 0; exports.calls = () => calls; exports.env = {};
exports.pipeline = async () => async (texts) => { calls++; const d = 8, data = new Float32Array(texts.length * d).fill(0.5);
  return { dims: [texts.length, d], data }; };`);
    for (const f of ['neural.cjs', 'vectors.cjs', 'search.cjs']) fs.copyFileSync(path.join(__dirname, f), path.join(dir, f));
    const { miniLM } = require(path.join(dir, 'neural.cjs'));
    const { writeVectors } = require(path.join(dir, 'vectors.cjs'));
    const cache = path.join(dir, 'cache');
    const models = path.join(dir, 'models');
    fs.mkdirSync(path.join(models, 'Xenova/all-MiniLM-L6-v2'), { recursive: true });
    fs.writeFileSync(path.join(models, 'Xenova/all-MiniLM-L6-v2/model.onnx'), 'weights');
    const m = await miniLM({ models, cache });
    const texts = ['alpha one', 'beta two'];
    await m.embedDocs(texts);
    const file = path.join(cache, fs.readdirSync(cache).find((n) => n.endsWith('.f32')));
    writeVectors(file, [Float32Array.from([1, 0, 0, 0]), Float32Array.from([0, 1, 0, 0])]);  // valid, but 4 wide
    const got = await m.embedDocs(texts);
    assert.deepEqual(got.map((v) => v.length), [8, 8]);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('miniLM does not reuse vectors made by other weights under the same name', async () => {
  // GPT's review of 6e5b38c: the cache key was the model's name, so replaced weights reused old vectors
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'minilm-'));
  try {
    const mod = path.join(dir, 'node_modules/@huggingface/transformers');
    fs.mkdirSync(mod, { recursive: true });
    fs.writeFileSync(path.join(mod, 'package.json'), '{"name":"@huggingface/transformers","main":"index.js"}');
    fs.writeFileSync(path.join(mod, 'index.js'), `let calls = 0; exports.calls = () => calls; exports.env = {};
exports.pipeline = async () => async (texts) => { calls++; const d = 8, data = new Float32Array(texts.length * d).fill(0.5);
  return { dims: [texts.length, d], data }; };`);
    for (const f of ['neural.cjs', 'vectors.cjs', 'search.cjs']) fs.copyFileSync(path.join(__dirname, f), path.join(dir, f));
    const stub = require(path.join(mod, 'index.js'));
    const models = path.join(dir, 'models');
    const weights = path.join(models, 'Xenova/all-MiniLM-L6-v2/onnx/model.onnx');
    fs.mkdirSync(path.dirname(weights), { recursive: true });
    fs.writeFileSync(weights, 'first weights');
    const { miniLM } = require(path.join(dir, 'neural.cjs'));
    const cache = path.join(dir, 'cache');
    const texts = ['alpha one', 'beta two'];
    await (await miniLM({ models, cache })).embedDocs(texts);
    let before = stub.calls();
    await (await miniLM({ models, cache })).embedDocs(texts);
    assert.equal(stub.calls() - before, 1, 'same weights: read from the cache (one probe)');
    // GPT's review of a14091d: same size and the same modification time, different contents
    const when = fs.statSync(weights).mtime;
    fs.writeFileSync(weights, 'other weights');
    fs.utimesSync(weights, when, when);
    before = stub.calls();
    await (await miniLM({ models, cache })).embedDocs(texts);
    assert.equal(stub.calls() - before, 2, 'new weights of the same size and date: embedded again');
    // without model files to fingerprint, nothing is cached: a cache of unknown weights could be wrong
    const bare = path.join(dir, 'bare-cache');
    await (await miniLM({ cache: bare })).embedDocs(texts);
    assert.ok(!fs.existsSync(bare) || fs.readdirSync(bare).length === 0, 'no cache without a fingerprint');
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
