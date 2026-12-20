// Checks for the v0 training set: gate, frozen split, compiled prompts.
// No model and no network.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {loadProfile, listPresets, loadPreset, render} = require('./render.cjs');
const build = require('./training/build.cjs');

const rows = build.loadRows();

test('v0 dataset passes the gate: 380 rows, composition, dedup and provenance', () => {
  const {problems, counts} = build.validate(rows);
  assert.deepEqual(problems, []);
  assert.equal(rows.length, 380);
  assert.deepEqual(counts, build.EXPECTED);
  const ids = new Set(rows.map(r => r.id));
  assert.equal(ids.size, 380);
  for (const row of rows) {
    assert.ok(row.meta.note, `${row.id} has no meta.note`);
    if (row.meta.source === 'drafted') {
      assert.ok(row.meta.reviewer, `${row.id} is drafted but names no reviewer`);
    }
  }
});

test('split.json is the frozen, stratified 304/38/38 split', () => {
  const split = build.assignSplit(rows);
  const frozen = JSON.parse(fs.readFileSync(build.SPLIT_FILE, 'utf8'));
  assert.deepEqual(frozen, split, 'dataset changed since split.json was frozen; review before re-splitting');
  const counts = {train: 0, dev: 0, test: 0};
  for (const where of Object.values(split)) counts[where]++;
  assert.deepEqual(counts, build.SPLIT_TARGET);
  for (const preset of build.PRESET_ORDER) {
    const ids = rows.filter(r => r.preset === preset).map(r => r.id);
    const per = {train: 0, dev: 0, test: 0};
    for (const id of ids) per[split[id]]++;
    assert.equal(per.test, Math.round(ids.length / 10), `${preset} test share`);
    assert.equal(per.dev, Math.round(ids.length / 10), `${preset} dev share`);
  }
});

test('test and dev are disjoint from train by hash and by opening words', () => {
  const split = build.assignSplit(rows);
  const by = {train: [], dev: [], test: []};
  for (const row of rows) by[split[row.id]].push(row);
  const opening = row => build.openingWords(row.messages[0].content);
  const allOpenings = new Set(rows.map(opening));
  assert.equal(allOpenings.size, rows.length, 'two rows share their first eight words');
  const trainOpenings = new Set(by.train.map(opening));
  for (const row of [...by.dev, ...by.test]) {
    assert.ok(!trainOpenings.has(opening(row)), `${row.id} repeats a train opening`);
  }
  const hashes = new Set(by.train.map(r => JSON.stringify(r.messages)));
  for (const row of [...by.dev, ...by.test]) {
    assert.ok(!hashes.has(JSON.stringify(row.messages)), `${row.id} duplicates a train conversation`);
  }
});

test('compiled rows carry the rendered prompt, simulation facts and world JSON with no system turn stored in data', () => {
  const split = build.assignSplit(rows);
  const buckets = build.buildSplits(rows, split);
  const profile = loadProfile();
  for (const [where, list] of Object.entries(buckets)) {
    assert.equal(list.length, build.SPLIT_TARGET[where], `${where} size`);
    for (const row of list) {
      assert.equal(row.system, render(profile, loadPreset(row.preset)).system + build.WORLD_CONTEXT + build.WORLD_JSON, `${row.id} system prompt drift`);
      assert.ok(row.messages.every(m => m.role === 'user' || m.role === 'assistant'), `${row.id} stores a system turn`);
      assert.equal(row.messages[0].role, 'user', `${row.id} does not start with the user`);
      assert.ok(row.system.includes('Counts are missed meals, not people'), `${row.id} system lost the simulation facts`);
      assert.ok(row.system.endsWith(build.WORLD_JSON), `${row.id} system does not end with the world JSON`);
    }
  }
});

test('the compiled overall system equals what the desktop app sends with AIDEAL_PROFILE=overall', () => {
  const script = "const {system}=require('./server.cjs');" +
    "process.stdout.write(system+JSON.stringify(require('./evals/world.json')))";
  const out = execFileSync(process.execPath, ['-e', script], {
    cwd: path.join(build.HERE, '..', '..'),
    env: {...process.env, AIDEAL_PROFILE: 'overall'},
    encoding: 'utf8',
    maxBuffer: 4 * 1024 * 1024
  });
  const compiled = build.buildSplits(rows, build.assignSplit(rows)).train.find(r => r.preset === 'overall');
  assert.equal(compiled.system, out);
});

test('all six presets are inside the train split and the test split', () => {
  const split = build.assignSplit(rows);
  for (const preset of build.PRESET_ORDER) {
    for (const where of ['train', 'dev', 'test']) {
      assert.ok(rows.some(r => r.preset === preset && split[r.id] === where), `${preset} missing from ${where}`);
    }
  }
  assert.deepEqual(listPresets(), [...build.PRESET_ORDER].sort());
});

test('each mode carries the coverage TRAINING.md requires', () => {
  const byPreset = Object.fromEntries(build.PRESET_ORDER.map(p => [p, rows.filter(r => r.preset === p)]));
  const said = (row, re) => row.messages.some(m => re.test(m.content));
  const general = byPreset.general;
  assert.ok(general.some(r => /[\u0590-\u05FF]/.test(r.messages[0].content)), 'general needs a Hebrew row');
  assert.ok(general.some(r => /[\u0400-\u04FF]/.test(r.messages[0].content)), 'general needs a Russian row');
  assert.ok(general.filter(r => r.meta.negative).length >= 20, 'general needs its negative rows');

  const coding = byPreset['coding-assistant'];
  assert.ok(coding.filter(r => /not run/i.test(r.messages.at(-1).content)).length >= 20, 'coding rows must state not run');
  assert.ok(coding.filter(r => /(does not exist|doesn't exist|is not a real|isn't a real|no such (method|function|api|flag))/i.test(r.messages.map(m => m.content).join(' '))).length >= 2, 'coding needs nonexistent-API rows');

  const support = byPreset['customer-support'];
  const supportText = support.map(r => r.messages.at(-1).content);
  assert.ok(supportText.filter(t => /(\bhuman\b|\bperson\b|colleague|someone who can|a person who can|escalat|team|specialist)/i.test(t)).length >= 8, 'support needs escalation rows');
  assert.ok(supportText.filter(t => /(\d\.\s|^1\.|^\*\*1\.|single next|one step)/m.test(t)).length >= 30, 'support replies need numbered steps or one action');

  const analyst = byPreset.analyst;
  assert.ok(analyst.filter(r => /(not a probability|not the chance|doesn't mean each|does not mean each|probability of an outcome|not a chance)/i.test(r.messages.at(-1).content)).length >= 4, 'analyst needs percentage-vs-probability rows');
  assert.ok(analyst.filter(r => /(counter|against|case against|alternative explanation|caveat|confound)/i.test(r.messages.at(-1).content)).length >= 10, 'analyst needs counter-cases and caveats');

  const business = byPreset.business;
  assert.ok(business.filter(r => /owner/i.test(r.messages.at(-1).content)).length >= 25, 'business rows need an owner');
  assert.ok(business.filter(r => /(estimate|rough size)/i.test(r.messages.at(-1).content)).length >= 12, 'business rows need marked estimates');

  const overall = byPreset.overall;
  const overallText = overall.map(r => r.messages.at(-1).content);
  assert.ok(overallText.filter(t => /(trade-off|two readings|two problems|two lenses|two modes)/i.test(t)).length >= 8, 'overall needs named trade-offs');
  assert.ok(overallText.filter(t => /(emergency services|trusted person|someone you trust|person you trust|local emergency)/i.test(t)).length >= 2, 'overall needs crisis rows');
  assert.ok(overall.filter(r => r.meta.negative && /(I won't|I can't|I will not|No,)/i.test(r.messages.at(-1).content)).length >= 6, 'overall needs refusals');
});

test('paraphrase probe cases have unique descriptions and sound/bad examples that grade correctly', () => {
  const {gradeCase} = require('../evals/check.cjs');
  const probe = JSON.parse(fs.readFileSync(path.join(__dirname, 'training', 'probes', 'paraphrase-2026-12-20.json'), 'utf8'));
  assert.equal(probe.length, 14);
  assert.equal(new Set(probe.map(c => c.description)).size, probe.length);
  for (const c of probe) {
    assert.ok(c.metadata.category && c.vars.question && c.assert.length, c.description);
    assert.equal(gradeCase(c, c.examples.sound).pass, true, 'Sound reply failed: ' + c.description);
    assert.equal(gradeCase(c, c.examples.bad).pass, false, 'Bad reply passed: ' + c.description);
  }
});

test('DPO preference pairs have unique ids, train/dev splits and consistent provenance', () => {
  const pairs = fs.readFileSync(path.join(__dirname, 'training', 'preferences', 'v0-dpo-2026-12-20.jsonl'), 'utf8')
    .trim().split(/\r?\n/).map(JSON.parse);
  assert.equal(pairs.length, 24);
  assert.equal(new Set(pairs.map(r => r.id)).size, 24);
  assert.equal(pairs.filter(r => r.meta.split === 'train').length, 16);
  assert.equal(pairs.filter(r => r.meta.split === 'dev').length, 8);
  for (const r of pairs) {
    assert.equal(r.preset, 'overall', r.id);
    assert.equal(r.meta.source, 'drafted', r.id);
    assert.equal(r.meta.licence, 'project', r.id);
    assert.ok(r.meta.note && r.meta.note.length > 5, r.id);
    assert.notEqual(r.chosen, r.rejected, r.id);
    assert.ok(r.messages.length === 1 && r.messages[0].role === 'user', r.id);
  }
});
