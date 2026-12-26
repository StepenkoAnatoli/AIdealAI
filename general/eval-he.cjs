'use strict';
// Score library grounding on the Hebrew test set (general/golden-he.json). See general/HEBREW.md.
//
//   node general/eval-he.cjs                       # BM25, LSA and hybrid: no install, no download
//   node general/eval-he.cjs --field en            # same labels, English glosses: a label check
//   npm install --no-save @huggingface/transformers@4
//   node general/eval-he.cjs --embed Xenova/bge-m3               # 569 MB download, stated first
//   node general/eval-he.cjs --embed Xenova/multilingual-e5-small # 118 MB
//   ... --models DIR  use downloaded copies, no network    --misses  list failures    --json FILE
//
// The cutoff is chosen on the calibration split only. Everything reported as a score comes from
// the final split, which must not be used to tune anything.
const fs = require('fs');
const { Searcher, loadCorpus, lessonOf, sameLesson, tokenize, option } = require('../search/search.cjs');
const { ground } = require('./ground.cjs');

const RECALL_GATE = 0.80;       // Hebrew Recall@5, research/DECISIONS.md section 6 (commit 1ba79bf)
const FALSE_GROUND_BUDGET = 0.10; // share of calibration gaps allowed through when choosing a cutoff
// The cutoffs BAKEOFF.md chose for the removed desktop chat, so the run can say how they do on new questions.
const shippedCutoff = (model) => (/bge-m3/i.test(model) ? 0.52 : /e5/i.test(model) ? 0.82 : null);

/** 95% Wilson interval for k successes out of n. */
function wilson(k, n, z = 1.96) {
  if (!n) return [0, 1];
  const p = k / n, d = 1 + z * z / n;
  const mid = (p + z * z / (2 * n)) / d;
  const half = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d;
  return [Math.max(0, mid - half), Math.min(1, mid + half)];
}

const share = (k, n) => ({ k, n, rate: n ? k / n : 0, ci: wilson(k, n) });

/**
 * Lessons for one question, best first, each with the score ground.cjs would compare to a cutoff.
 * Passages scoring zero are dropped: with no matching word every passage ties at zero and the
 * first lesson in the library would otherwise count as an answer.
 */
async function rankLessons(searcher, question, mode) {
  const words = searcher.bm25.scores(tokenize(question));
  const cos = mode === 'bm25' ? null : await searcher.cosineScores(question);
  const live = (i) => (mode !== 'vector' && words[i] > 0) || (cos !== null && cos[i] > 0);
  const seen = new Map();
  for (const i of await searcher.ranking(question, mode, cos)) {
    if (!live(i)) continue;
    const lesson = lessonOf(searcher.rows[i]);
    if (!seen.has(lesson)) seen.set(lesson, { lesson, score: cos ? cos[i] : words[i] });
  }
  return [...seen.values()];
}

function rankOf(question, lessons) {
  const i = lessons.findIndex((h) => question.lessons.some((l) => sameLesson(h.lesson, l)));
  return i < 0 ? null : i + 1;
}

/** Lowest cutoff that lets at most `budget` of the gap questions through (score >= cutoff grounds). */
function chooseCutoff(gapScores, budget = FALSE_GROUND_BUDGET) {
  const sorted = [...gapScores].sort((a, b) => b - a);
  const allowed = Math.floor(budget * sorted.length);
  if (allowed >= sorted.length) return -Infinity;
  const blocked = sorted[allowed]; // the best-scoring gap that must be kept out
  const passing = sorted.filter((s) => s > blocked);
  return passing.length ? (blocked + passing[passing.length - 1]) / 2 : blocked + Math.max(1e-6, Math.abs(blocked) * 1e-6);
}

function atCutoff(results, cutoff) {
  const covered = results.filter((r) => r.kind === 'covered');
  const passes = (r) => r.score >= cutoff;
  const gaps = (kind) => results.filter((r) => (kind ? r.kind === kind : r.kind !== 'covered'));
  const abstained = (list) => share(list.filter((r) => !passes(r)).length, list.length);
  return {
    cutoff,
    abstainAll: abstained(gaps()), abstainNear: abstained(gaps('near')), abstainFar: abstained(gaps('far')),
    coveredKept: share(covered.filter(passes).length, covered.length),
    // ground() shows up to three lessons and drops each one below the cutoff, so a useful
    // grounding needs a right lesson in the top three that clears the cutoff itself.
    coveredUseful: share(covered.filter((r) => passes(r) && r.rank && r.rank <= 3 && r.rightScore >= cutoff).length, covered.length),
  };
}

function gate(recall5, target = RECALL_GATE) {
  const [low, high] = recall5.ci;
  const met = recall5.rate >= target;
  return { target, met, settled: low >= target || high < target };
}

async function evaluate(searcher, questions, mode, { field = 'q', shipped = null } = {}) {
  const results = [];
  for (const q of questions) {
    const lessons = await rankLessons(searcher, q[field], mode);
    const rank = q.kind === 'covered' ? rankOf(q, lessons) : null;
    // The best score among the accepted lessons in the top three: ground() keeps any of them that clears the cutoff.
    const right = lessons.slice(0, 3).filter((h) => rankOf(q, [h])).map((h) => h.score);
    results.push({ id: q.id, split: q.split, kind: q.kind, question: q[field], expect: q.lessons,
      rank, rightScore: right.length ? Math.max(...right) : null,
      score: lessons.length ? lessons[0].score : 0, top: lessons.slice(0, 3).map((l) => l.lesson) });
  }
  const calibration = results.filter((r) => r.split === 'calibration');
  const final = results.filter((r) => r.split === 'final');
  const covered = final.filter((r) => r.kind === 'covered');
  const recall = (k) => share(covered.filter((r) => r.rank && r.rank <= k).length, covered.length);
  const cutoff = chooseCutoff(calibration.filter((r) => r.kind !== 'covered').map((r) => r.score));
  return {
    mode, field, recall1: recall(1), recall3: recall(3), recall5: recall(5),
    mrr: covered.reduce((s, r) => s + (r.rank ? 1 / r.rank : 0), 0) / covered.length,
    gate: gate(recall(5)), chosen: atCutoff(final, cutoff),
    shipped: shipped === null ? null : atCutoff(final, shipped), results,
  };
}

/** What ground() does with the final questions when no embedder is set. */
async function withoutEmbedder(searcher, questions, field) {
  const final = questions.filter((q) => q.split === 'final');
  const grounded = [];
  for (const q of final) if (await ground(searcher, q[field])) grounded.push(q);
  const count = (list, covered) => list.filter((q) => (q.kind === 'covered') === covered).length;
  return { coveredGrounded: share(count(grounded, true), count(final, true)),
    gapsGrounded: share(count(grounded, false), count(final, false)) };
}

const show = (s) => `${s.k}/${s.n} = ${s.rate.toFixed(2)} (${s.ci[0].toFixed(2)}-${s.ci[1].toFixed(2)})`;

function report(name, r) {
  const lines = [`${name} ${r.mode}, field ${r.field}, final split, 95% intervals in brackets`,
    `  recall@1 ${show(r.recall1)}  @3 ${show(r.recall3)}  @5 ${show(r.recall5)}  MRR ${r.mrr.toFixed(2)}`,
    `  gate recall@5 >= ${r.gate.target.toFixed(2)}: ${r.gate.met ? 'met' : 'NOT met'}${r.gate.settled ? '' : ', but the interval includes the target, so this set cannot settle it'}`];
  for (const [label, c] of [['cutoff from calibration', r.chosen], ['earlier cutoff from BAKEOFF.md', r.shipped]]) {
    if (!c) continue;
    lines.push(`  ${label} ${c.cutoff.toFixed(3)}: gaps abstained ${show(c.abstainAll)}, near ${show(c.abstainNear)}, far ${show(c.abstainFar)}`,
      `    covered kept ${show(c.coveredKept)}, with a right lesson in the top 3 above the cutoff ${show(c.coveredUseful)}`);
  }
  return lines.join('\n');
}

async function main(args) {
  const { questions } = require('./golden-he.json');
  const field = option(args, '--field', 'q');
  if (!['q', 'en'].includes(field)) throw new Error('--field must be q (Hebrew) or en (the English gloss)');
  if (args.includes('--embed') && !option(args, '--embed')) throw new Error('--embed needs a model name');
  const model = option(args, '--embed');
  const rows = loadCorpus();
  const all = [];
  if (model) {
    const embedder = await require('../search/neural.cjs').embeddingModel({ model, models: option(args, '--models') });
    const searcher = await Searcher.create(rows, { embedder });
    for (const mode of ['vector', 'hybrid']) {
      all.push({ name: model, ...await evaluate(searcher, questions, mode, { field, shipped: mode === 'vector' ? shippedCutoff(model) : null }) });
    }
  } else {
    const searcher = await Searcher.create(rows);
    for (const mode of ['bm25', 'vector', 'hybrid']) {
      all.push({ name: mode === 'bm25' ? 'words' : 'LSA', ...await evaluate(searcher, questions, mode, { field }) });
    }
    const d = await withoutEmbedder(searcher, questions, field);
    console.log(`ground.cjs, no embedder, field ${field}: covered questions grounded ${show(d.coveredGrounded)}; gaps grounded anyway ${show(d.gapsGrounded)}`);
  }
  for (const r of all) {
    console.log(report(r.name, r));
    if (args.includes('--misses')) {
      for (const m of r.results.filter((x) => x.split === 'final' && x.kind === 'covered' && !(x.rank && x.rank <= 5)))
        console.log(`  MISS ${m.id} ${m.question} | expected ${m.expect.join(', ')} | got ${m.top.join(', ') || '(nothing)'}`);
    }
  }
  const file = option(args, '--json');
  if (file) fs.writeFileSync(file, JSON.stringify(all, null, 1) + '\n');
}

module.exports = { wilson, share, rankLessons, rankOf, chooseCutoff, atCutoff, gate, evaluate, withoutEmbedder, shippedCutoff };
if (require.main === module) main(process.argv.slice(2)).catch((e) => { console.error(e.message); process.exit(1); });
