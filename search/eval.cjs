#!/usr/bin/env node
// How often does each search mode put the right lesson first?
//
//   node search/eval.cjs                 BM25, LSA vectors and hybrid (no download)
//   node search/eval.cjs --neural        MiniLM vectors, hybrid and hybrid + bge reranker too
//   node search/eval.cjs --json FILE     also write per-question ranks
//   node search/eval.cjs --corpus FILE   use a corpus.jsonl instead of knowledge/
'use strict';
const fs = require('fs');
const path = require('path');
const { Searcher, loadCorpus, option, lessonOf, sameLesson } = require('./search.cjs');

/** Rank (from 1) of the first right lesson in a lesson list, or Infinity. */
function firstRight(lessons, labels) {
  const i = lessons.findIndex((id) => labels.some((l) => sameLesson(id, l)));
  return i < 0 ? Infinity : i + 1;
}

async function lessonRanking(searcher, q, mode) {
  const seen = new Set();
  for (const i of await searcher.ranking(q, mode)) seen.add(lessonOf(searcher.rows[i]));
  return [...seen];
}

/** Scores every question under every { name, searcher, mode } system. */
async function evaluate(systems, questions) {
  const results = [];
  for (const sys of systems) {
    const ranks = [];
    for (const item of questions) ranks.push(firstRight(await lessonRanking(sys.searcher, item.q, sys.mode), item.lessons));
    const n = ranks.length;
    results.push({
      name: sys.name,
      top1: ranks.filter((r) => r === 1).length,
      top3: ranks.filter((r) => r <= 3).length,
      mrr: ranks.reduce((s, r) => s + 1 / r, 0) / n,
      n, ranks,
    });
  }
  return results;
}

/** Labels that match no lesson in the corpus: the library changed under the questions. */
function missingLabels(rows, questions) {
  const ids = [...new Set(rows.map(lessonOf))];
  const out = [];
  for (const item of questions) for (const l of item.lessons) if (!ids.some((id) => sameLesson(id, l))) out.push(l);
  return [...new Set(out)];
}

/** Questions a system gets right first that the baseline does not, and the reverse. */
function paired(result, baseline) {
  let gained = 0, lost = 0;
  result.ranks.forEach((r, i) => {
    if (r === 1 && baseline.ranks[i] !== 1) gained++;
    if (r !== 1 && baseline.ranks[i] === 1) lost++;
  });
  return { gained, lost };
}

function table(results) {
  const base = results[0];
  const lines = [`| Search | Right lesson first | In top 3 | Mean reciprocal rank | Fixed / broke vs ${base.name} |`,
    '| --- | ---: | ---: | ---: | ---: |'];
  for (const r of results) {
    const { gained, lost } = paired(r, base);
    lines.push(`| ${r.name} | ${r.top1}/${r.n} | ${r.top3}/${r.n} | ${r.mrr.toFixed(3)} | ${r === base ? '' : `+${gained} / -${lost}`} |`);
  }
  return lines.join('\n');
}

module.exports = { firstRight, evaluate, missingLabels, paired, table };

if (require.main === module) {
  (async () => {
    const args = process.argv.slice(2);
    const rows = loadCorpus(option(args, '--corpus'));
    const { questions } = JSON.parse(fs.readFileSync(path.join(__dirname, 'questions.json'), 'utf8'));
    const missing = missingLabels(rows, questions);
    if (missing.length) console.warn(`Warning: ${missing.length} labels match no lesson (renamed or removed?): ${missing.slice(0, 5).join(', ')}${missing.length > 5 ? ', …' : ''}`);
    const lessons = new Set(rows.map(lessonOf)).size;
    console.log(`${questions.length} questions, ${lessons} lessons, ${rows.length} passages\n`);
    let started = Date.now();
    const lsa = await Searcher.create(rows);
    const built = Date.now() - started;
    const systems = [
      { name: 'Keywords (BM25)', searcher: lsa, mode: 'bm25' },
      { name: 'Vectors (LSA, no model)', searcher: lsa, mode: 'vector' },
      { name: 'Hybrid (BM25 + LSA)', searcher: lsa, mode: 'hybrid' },
    ];
    if (args.includes('--neural')) {
      const neural = require('./neural.cjs');
      const models = option(args, '--models');
      const embedder = await neural.miniLM({ models });
      const reranker = await neural.bgeReranker({ models });
      const deep = await Searcher.create(rows, { embedder, reranker });
      systems.push(
        { name: 'Vectors (MiniLM)', searcher: deep, mode: 'vector' },
        { name: 'Hybrid (BM25 + MiniLM)', searcher: deep, mode: 'hybrid' },
        { name: 'Hybrid + reranker (bge)', searcher: deep, mode: 'rerank' },
      );
    }
    started = Date.now();
    const results = await evaluate(systems, questions);
    console.log(table(results));
    console.log(`\nIndex built in ${(built / 1000).toFixed(1)} s; ${systems.length} systems scored in ${((Date.now() - started) / 1000).toFixed(1)} s.`);
    const hybrid = results.find((r) => r.name.startsWith('Hybrid'));
    const misses = questions.map((q, i) => [q.q, hybrid.ranks[i]]).filter(([, r]) => r !== 1);
    if (misses.length) console.log(`\n${hybrid.name} missed first place on:\n` + misses.map(([q, r]) => `- ${q} (right lesson at ${r})`).join('\n'));
    const out = option(args, '--json');
    if (out) fs.writeFileSync(out, JSON.stringify({ questions: questions.map((q) => q.q), results }, null, 2) + '\n');
  })().catch((e) => { console.error(e.message); process.exit(1); });
}
