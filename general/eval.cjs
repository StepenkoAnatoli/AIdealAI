'use strict';
// Measure library grounding on general questions: node general/eval.cjs
// A question with expect: [] is a known library gap; grounding it in an unrelated
// lesson counts as a false ground, which is the failure mode that hurts small models.
const { Searcher, loadCorpus } = require('../search/search.cjs');
const { ground } = require('./ground.cjs');
const questions = require('./questions.json');

(async () => {
  const searcher = await Searcher.create(loadCorpus());
  let covered = 0, top1 = 0, top3 = 0, gaps = 0, falseGrounds = 0;
  for (const { question, expect } of questions) {
    const g = await ground(searcher, question, { limit: 3 });
    const titles = g ? g.passages.map((p) => p.title) : [];
    if (!expect.length) {
      gaps++;
      if (g) falseGrounds++;
      console.log(`${g ? 'FALSE-GROUND' : 'gap-ok      '} ${question} -> ${titles.join(' | ') || '(none)'}`);
      continue;
    }
    covered++;
    if (expect.includes(titles[0])) top1++;
    if (titles.some((t) => expect.includes(t))) top3++;
    console.log(`${expect.includes(titles[0]) ? 'top1        ' : titles.some((t) => expect.includes(t)) ? 'top3        ' : 'MISS        '} ${question} -> ${titles.join(' | ') || '(none)'}`);
  }
  console.log(`\nCovered questions: ${covered}; expected lesson first ${top1}/${covered}, in top 3 ${top3}/${covered}.`);
  console.log(`Known gaps: ${gaps}; falsely grounded ${falseGrounds}/${gaps} (prompt tells the model to say the library does not cover it).`);
})().catch((e) => { console.error(e.message); process.exit(1); });
