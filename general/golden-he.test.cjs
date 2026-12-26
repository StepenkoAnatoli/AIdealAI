'use strict';
// node --test general/golden-he.test.cjs · Checks the Hebrew test set against the library it is
// labelled from, and the scoring in eval-he.cjs with a made-up embedder. No model is needed.
const test = require('node:test');
const assert = require('node:assert/strict');
const { Searcher, loadCorpus, lessonOf, sameLesson } = require('../search/search.cjs');
const { ground } = require('./ground.cjs');
const { questions } = require('./golden-he.json');
const { wilson, chooseCutoff, atCutoff, gate, evaluate, rankLessons, share } = require('./eval-he.cjs');

const rows = loadCorpus();
const clean = (s) => s.replace(/[*`]/g, '').replace(/\s+/g, ' ').trim();
const text = new Map();
for (const r of rows) text.set(lessonOf(r), `${text.get(lessonOf(r)) || ''} ${r.text}`);
const lessons = [...text.keys()];

test('every question is complete, in Hebrew, and asked once', () => {
  assert.equal(questions.length, 300);
  assert.equal(new Set(questions.map((q) => q.id)).size, 300);
  const old = require('./golden.json').questions.map((q) => q.q);
  assert.equal(new Set([...questions.map((q) => q.q), ...old]).size, 300 + new Set(old).size, 'repeated question');
  for (const q of questions) {
    assert.match(q.q, /[\u05D0-\u05EA]{2}/, q.id);
    assert.ok(q.en && !/[\u0590-\u05FF]/.test(q.en), q.id);
    assert.ok(['calibration', 'final'].includes(q.split), q.id);
    assert.ok(['covered', 'near', 'far'].includes(q.kind), q.id);
    assert.equal(q.kind === 'covered', q.lessons.length > 0, q.id);
  }
});

test('covered labels name real lessons and quote words that are in them', () => {
  for (const q of questions.filter((x) => x.kind === 'covered')) {
    for (const l of q.lessons) assert.equal(lessons.filter((id) => sameLesson(id, l)).length, 1, `${q.id} ${l}`);
    assert.ok(q.lessons.includes(q.evidence.lesson), q.id);
    const body = clean(text.get(lessons.find((id) => sameLesson(id, q.evidence.lesson))));
    assert.ok(body.includes(clean(q.evidence.text)), `${q.id}: quote not found, relabel this question`);
  }
});

test('every lesson has a question, and both splits hold covered, near and far questions', () => {
  for (const id of lessons) assert.ok(questions.some((q) => q.lessons.some((l) => sameLesson(id, l))), 'no question for ' + id);
  const count = (split, kind) => questions.filter((q) => q.split === split && q.kind === kind).length;
  assert.deepEqual(['covered', 'near', 'far'].map((k) => count('calibration', k)), [50, 20, 20]);
  assert.deepEqual(['covered', 'near', 'far'].map((k) => count('final', k)), [150, 30, 30]);
});

test('intervals, cutoff and gate', () => {
  const [low, high] = wilson(13, 17); // the older 17-question Hebrew set, BGE-M3 recall@5
  assert.ok(Math.abs(low - 0.527) < 0.002 && Math.abs(high - 0.904) < 0.002);
  const gaps = Array.from({ length: 20 }, (_, i) => i / 20);
  const cut = chooseCutoff(gaps, 0.10);
  assert.equal(gaps.filter((s) => s >= cut).length, 2);
  assert.equal([1, 1, 1].filter((s) => s >= chooseCutoff([1, 1, 1], 0.10)).length, 0, 'ties at the top stay out');
  assert.deepEqual([gate(share(13, 17)).met, gate(share(13, 17)).settled], [false, false]);
  assert.deepEqual([gate(share(140, 150)).met, gate(share(140, 150)).settled], [true, true]);
  assert.deepEqual([gate(share(60, 150)).met, gate(share(60, 150)).settled], [false, true]);
});

test('a right lesson below the cutoff is not useful, because ground() drops it', async () => {
  const two = [{ id: '1/a/wrong#x', lesson: 'Wrong', section: 'x', text: 'one' }, { id: '1/a/right#x', lesson: 'Right', section: 'x', text: 'two' }];
  const searcher = await Searcher.create(two, { embedder: { name: 'made-up',
    embedDocs: async () => [[1, 0, 0], [0, 1, 0]], embedQuery: async () => [0.9, 0.4, 0] } });
  const [wrong, right] = await rankLessons(searcher, 'שאלה כלשהי כאן', 'vector');
  const result = { kind: 'covered', rank: 2, score: wrong.score, rightScore: right.score };
  assert.ok(wrong.score > 0.8 && right.score < 0.8);
  assert.equal(atCutoff([result], 0.8).coveredKept.k, 1);
  assert.equal(atCutoff([result], 0.8).coveredUseful.k, 0);
  assert.equal(atCutoff([result], 0.3).coveredUseful.k, 1);
  const shown = await ground(searcher, 'שאלה כלשהי כאן', { mode: 'vector', minScore: 0.8 });
  assert.deepEqual(shown.passages.map((p) => p.title), ['Wrong']);
});

test('any accepted lesson in the top three can make a grounding useful, not only the first', async () => {
  // Hybrid order can put an accepted lesson with a low cosine above another accepted one that clears the cutoff.
  const lesson = (id) => ({ id: `1/a/${id}#x`, lesson: id, section: 'x', text: id });
  const three = [lesson('low'), lesson('other'), lesson('high')];
  const searcher = { rows: three, bm25: { scores: () => [1, 1, 1] },
    cosineScores: async () => [0.64, 0.9, 0.678], ranking: async () => [1, 0, 2] };
  const covered = { id: 'c', split: 'final', kind: 'covered', q: 'שאלה', lessons: ['1/a/low', '1/a/high'] };
  const gap = { id: 'g', split: 'calibration', kind: 'near', q: 'שאלה', lessons: [] };
  const r = await evaluate(searcher, [covered, gap], 'hybrid', { shipped: 0.674 });
  assert.deepEqual([r.results[0].rank, r.shipped.coveredUseful.k], [2, 1]);
});

test('a question that matches nothing gets no lesson, not the first one in the library', async () => {
  const searcher = await Searcher.create(rows);
  assert.deepEqual(await rankLessons(searcher, 'שלום לכולם', 'hybrid'), []);
});

test('scores come from the final split and the cutoff from the calibration split', async () => {
  // Made-up embedder: covered questions point at their own lesson, gaps at a weak direction.
  // Final gaps score 0.6, calibration gaps 0.3, so a cutoff leaked from the final split would show.
  const axis = new Map(lessons.map((l, i) => [l, i]));
  const unit = (i, strength) => { const v = new Float32Array(lessons.length + 1); v[i] = strength; v[lessons.length] = Math.sqrt(1 - strength ** 2); return v; };
  const byText = new Map(questions.map((q) => [q.q, q.kind === 'covered'
    ? unit(axis.get(lessons.find((id) => sameLesson(id, q.lessons[0]))), 0.9)
    : unit(0, q.split === 'final' ? 0.6 : 0.3)]));
  const searcher = await Searcher.create(rows, { embedder: { name: 'made-up',
    embedDocs: async () => rows.map((r) => { const v = new Float32Array(lessons.length + 1); v[axis.get(lessonOf(r))] = 1; return v; }),
    embedQuery: async (q) => byText.get(q) } });
  const r = await evaluate(searcher, questions, 'vector', { shipped: 0.7 });
  assert.deepEqual([r.recall1.k, r.recall1.n, r.gate.met], [150, 150, true]);
  assert.ok(r.chosen.cutoff > 0.3 && r.chosen.cutoff < 0.31);
  assert.deepEqual([r.chosen.abstainAll.k, r.chosen.abstainAll.n], [0, 60]);
  assert.deepEqual([r.shipped.abstainAll.k, r.shipped.coveredUseful.k], [60, 150]);
  assert.equal(atCutoff(r.results.filter((x) => x.split === 'final'), 0.95).coveredKept.k, 0);
});
