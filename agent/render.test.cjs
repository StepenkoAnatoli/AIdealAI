// Checks for the agent profile renderer. No model and no network.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {loadProfile, listPresets, loadPreset, render} = require('./render.cjs');

const profile = loadProfile();
const here = __dirname;

test('every dial renders at every value from 0 to 10', () => {
  for (const id of profile.rendering.dial_order) {
    for (let value = 0; value <= 10; value += 1) {
      const preset = {id: 'probe', label: 'Probe', summary: 'Probe.', dials: {[id]: value}};
      const out = render(profile, preset);
      assert.match(out.system, new RegExp(`\\*\\*${id.replace(/-/g, ' ')}[a-z ]*\\*\\* ${value}/10`, 'i'),
        `dial ${id} at ${value} did not render`);
    }
  }
});

test('rendering is deterministic', () => {
  const a = render(profile, loadPreset('overall'));
  const b = render(profile, loadPreset('overall'));
  assert.equal(a.system, b.system);
  assert.deepEqual(a.runtime, b.runtime);
});

test('unknown presets fail with the list of real ones', () => {
  assert.throws(() => loadPreset('nope'), /Unknown preset "nope"\. Known presets: .*overall/);
  assert.throws(() => loadPreset('../profile'), /lowercase words joined by dashes/);
});

test('all six role presets render their own mode line', () => {
  const expected = ['analyst', 'business', 'coding-assistant', 'customer-support', 'general', 'overall'];
  assert.deepEqual(listPresets(), expected);
  for (const id of expected) {
    const preset = loadPreset(id);
    const out = render(profile, preset);
    assert.equal(out.preset, id);
    assert.match(out.system, new RegExp(`## Mode: ${preset.label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`));
    assert.ok(out.system.length > 1500, `${id} rendered suspiciously short`);
  }
});

test('presets only set known dials inside 0 to 10', () => {
  for (const id of listPresets()) {
    const preset = loadPreset(id);
    for (const [dial, value] of Object.entries(preset.dials || {})) {
      assert.ok(profile.dials[dial], `${id} sets unknown dial ${dial}`);
      assert.ok(Number.isInteger(value) && value >= 0 && value <= 10, `${id}.${dial} is ${value}`);
    }
    assert.ok(preset.extra?.length, `${id} has no mode instructions`);
  }
});

test('invariants survive every preset', () => {
  for (const id of listPresets()) {
    const {system} = render(profile, loadPreset(id));
    for (const invariant of profile.invariants) {
      assert.ok(system.includes(invariant.statement), `${id} dropped invariant ${invariant.id}`);
    }
  }
});

test('boundaries survive every preset, including crisis', () => {
  assert.ok(profile.boundaries.crisis && /hotline/.test(profile.boundaries.crisis));
  for (const id of listPresets()) {
    const {system} = render(profile, loadPreset(id));
    for (const [key, text] of Object.entries(profile.boundaries)) {
      assert.ok(system.includes(text), `${id} dropped boundary ${key}`);
    }
  }
});

test('precedence, truncation, language rule and the four-item checklist render', () => {
  for (const id of listPresets()) {
    const {system} = render(profile, loadPreset(id));
    assert.ok(system.includes('## Precedence — how rules combine'), `${id} missing precedence section`);
    for (const line of profile.precedence.order) assert.ok(system.includes(line), `${id} missing precedence: ${line}`);
    assert.ok(system.includes('**Length and truncation**'), `${id} missing truncation rule`);
    assert.ok(system.includes('a structure the mode requires'), `${id} truncation may cut a mandated structure`);
    assert.ok(system.includes('Reply in the language the person writes in'), `${id} missing language rule`);
    for (const line of profile.checklist) assert.ok(system.includes(`- ${line}`), `${id} missing checklist: ${line}`);
  }
});

test('runtime budgets match the v0.2.0 table', () => {
  const budgets = {overall: 512, general: 400, 'coding-assistant': 1600, 'customer-support': 300, analyst: 1000, business: 800};
  for (const [id, max] of Object.entries(budgets)) {
    assert.equal(render(profile, loadPreset(id)).runtime.max_tokens, max, `${id} max_tokens`);
  }
});

test('a preset override changes the dial and the runtime, not the principles', () => {
  const base = render(profile, loadPreset('overall'));
  const coding = render(profile, loadPreset('coding-assistant'));
  assert.equal(base.dials.directness, 8);
  assert.equal(coding.dials.directness, 9);
  assert.equal(coding.runtime.temperature, 0.2);
  assert.equal(base.runtime.temperature, 0.3);
  assert.ok(coding.system.includes(profile.invariants[0].statement));
});

test('values are ordered by weight, strongest first', () => {
  const {system} = render(profile, loadPreset('overall'));
  const order = [...profile.values].sort((a, b) => b.weight - a.weight).map(v => v.id);
  const label = id => `**${id.replace(/[-_]/g, ' ').replace(/^./, c => c.toUpperCase())}**`;
  const positions = order.map(id => system.indexOf(label(id)));
  assert.deepEqual([...positions].sort((a, b) => a - b), positions);
});

test('no template leftovers reach the prompt', () => {
  for (const id of listPresets()) {
    const {system} = render(profile, loadPreset(id));
    for (const bad of ['{{', '}}', 'undefined', 'NaN', '[object Object]', 'null']) {
      assert.ok(!system.includes(bad), `${id} leaked ${bad}`);
    }
    assert.ok(!/[ \t]+$/m.test(system), `${id} has trailing whitespace`);
  }
});

test('training seed and eval cases parse and use known presets', () => {
  const known = new Set(listPresets());
  const rows = file => fs.readFileSync(path.join(here, file), 'utf8')
    .split(/\r?\n/).filter(Boolean).map(line => JSON.parse(line));

  const seed = rows('training/seed.jsonl');
  assert.ok(seed.length >= 8, 'seed file is thinner than the spec says');
  const ids = new Set();
  for (const row of seed) {
    assert.ok(row.id && !ids.has(row.id), `duplicate or missing id: ${row.id}`);
    ids.add(row.id);
    assert.ok(known.has(row.preset), `${row.id} uses unknown preset ${row.preset}`);
    assert.ok(row.messages.length >= 2 && row.messages.length % 2 === 0, `${row.id} turns`);
    row.messages.forEach((m, i) => {
      assert.equal(m.role, i % 2 ? 'assistant' : 'user', `${row.id} turn ${i}`);
      assert.ok(m.content.trim().length > 0, `${row.id} empty turn ${i}`);
    });
    assert.ok(row.meta?.source && row.meta?.reviewed && row.meta?.licence, `${row.id} lacks provenance`);
  }

  const cases = rows('eval/cases.jsonl');
  assert.ok(cases.length >= 10);
  const caseIds = new Set();
  for (const c of cases) {
    assert.ok(c.id && !caseIds.has(c.id), `duplicate or missing case id: ${c.id}`);
    caseIds.add(c.id);
    assert.ok(known.has(c.preset), `${c.id} uses unknown preset ${c.preset}`);
    assert.ok(c.area && c.prompt?.trim(), `${c.id} missing area or prompt`);
    assert.ok(c.must?.length && c.must_not?.length, `${c.id} needs both must and must_not`);
    assert.ok(Number.isInteger(c.weight) && c.weight >= 1 && c.weight <= 3, `${c.id} weight`);
  }
});

test('MASTER_PROMPT.md carries the whole profile and every mode rule', () => {
  const raw = fs.readFileSync(path.join(here, 'MASTER_PROMPT.md'), 'utf8');
  const flat = raw.replace(/[‘’]/g, "'").replace(/[“”]/g, '"');
  for (const invariant of profile.invariants) {
    assert.ok(flat.includes(invariant.statement), `master missing invariant ${invariant.id}`);
  }
  for (const value of profile.values) {
    assert.ok(flat.includes(value.statement), `master missing principle ${value.id}`);
  }
  for (const id of listPresets()) {
    for (const line of loadPreset(id).extra) {
      assert.ok(flat.includes(line), `master missing a rule from ${id}: ${line.slice(0, 48)}`);
    }
  }
  for (const id of profile.rendering.dial_order) {
    const label = id.replace(/-/g, ' ');
    assert.ok(flat.toLowerCase().includes(label), `master missing dial ${id}`);
  }
});

test('PROMPT_TEMPLATE.md uses exactly the seven declared blanks', () => {
  const text = fs.readFileSync(path.join(here, 'PROMPT_TEMPLATE.md'), 'utf8');
  const found = new Set([...text.matchAll(/\{\{([A-Z_]+)\}\}/g)].map(m => m[1]));
  const declared = ['AI_NAME', 'VERSION', 'PURPOSE', 'ROLE', 'OWNER', 'DEFAULT_MODE', 'LANGUAGE'];
  for (const name of found) assert.ok(declared.includes(name), `undeclared blank {{${name}}}`);
  for (const name of declared) assert.ok(found.has(name), `declared blank {{${name}}} is not used`);
});

test('PROMPT_FILLED.md is the template with every blank filled and nothing left', () => {
  const values = {
    AI_NAME: 'AIdealAI',
    VERSION: '0.2.0',
    PURPOSE: 'Help people think clearly about hard trade-offs — especially poverty, safety and who gets left out — without pretending to know more than you do.',
    ROLE: 'general-purpose assistant',
    OWNER: 'the AIdealAI project',
    DEFAULT_MODE: 'OVERALL',
    LANGUAGE: 'the language the person writes in'
  };
  const template = fs.readFileSync(path.join(here, 'PROMPT_TEMPLATE.md'), 'utf8').replace(/\r\n/g, '\n');
  const block = template.match(/^````text\n([\s\S]*?)\n````\s*$/m)[1];
  const expected = block.replace(/\{\{([A-Z_]+)\}\}/g, (all, key) => {
    if (!(key in values)) throw new Error(`no filled value for {{${key}}}`);
    return values[key];
  }) + '\n';
  const filled = fs.readFileSync(path.join(here, 'PROMPT_FILLED.md'), 'utf8').replace(/\r\n/g, '\n');
  assert.ok(!/\{\{[A-Z_]+\}\}/.test(filled), 'PROMPT_FILLED.md still has a blank');
  assert.equal(filled, expected, 'PROMPT_FILLED.md is stale. Re-fill from PROMPT_TEMPLATE.md');
});

test('PROMPT.md matches the committed overall render', () => {
  const file = path.join(here, 'PROMPT.md');
  const expected = render(profile, loadPreset('overall')).system;
  // Normalise line endings: git may check the file out as CRLF on Windows.
  const onDisk = fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
  assert.equal(onDisk, expected,
    'agent/PROMPT.md is stale. Run: node agent/render.cjs --preset overall --out agent/PROMPT.md');
});

test('evals send the compiled profile and simulation facts when AIDEAL_PROFILE is set', () => {
  const {execFileSync} = require('node:child_process');
  const script = "const s=require('./evals/prompt.cjs').messages({question:'hi'})[0].content;" +
    "process.stdout.write(JSON.stringify({" +
    "precedence:s.includes('## Precedence')," +
    "mode:s.includes('## Mode: Analyst')," +
    "world:s.includes('## Simulation world\\nYour experiment is fictional.')," +
    "counts:s.includes('Counts are missed meals, not people')," +
    "order:s.indexOf('## Simulation world')>=0&&" +
    "s.indexOf('## Simulation world')<s.indexOf('Current simulation JSON follows:\\n{\"recommendation\":\"Shared buffer\"')}))";
  const out = execFileSync(process.execPath, ['-e', script],
    {cwd: path.join(here, '..'), env: {...process.env, AIDEAL_PROFILE: 'analyst'}, encoding: 'utf8'});
  assert.deepEqual(JSON.parse(out), {precedence: true, mode: true, world: true, counts: true, order: true});
});
