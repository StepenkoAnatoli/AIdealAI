// Gate, split and compile the v0 training data for the AIdealAI agent profile.
// Rows come from training/seed.jsonl (reviewed seeds) and training/drafts/*.jsonl
// (assistant-drafted rows, marked source "drafted" + reviewer). The gate refuses
// to build when a row breaks the format or the composition table in TRAINING.md.
// Compiled rows carry the exact compiled system prompt for their preset.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {loadProfile, listPresets, loadPreset, render} = require('../render.cjs');
const {worldContext} = require('../../world-context.cjs');

const HERE = __dirname;
const SEED_FILE = path.join(HERE, 'seed.jsonl');
const DRAFTS_DIR = path.join(HERE, 'drafts');
const SPLIT_FILE = path.join(HERE, 'split.json');
const BUILD_DIR = path.join(HERE, 'build');
const WORLD_FILE = path.join(HERE, '..', '..', 'evals', 'world.json');
// The app and evals append JSON.stringify(world) to the system prompt. Train on that
// exact context, otherwise the model never sees the world data it is asked to ground in.
const WORLD_JSON = JSON.stringify(JSON.parse(fs.readFileSync(WORLD_FILE, 'utf8')));

const PRESET_ORDER = ['overall', 'general', 'coding-assistant', 'customer-support', 'analyst', 'business'];
const LETTERS = {overall: 'o', general: 'g', 'coding-assistant': 'c', 'customer-support': 's', analyst: 'a', business: 'b'};
const EXPECTED = {
  overall: {rows: 80, negative: 43},
  general: {rows: 120, negative: 36},
  'coding-assistant': {rows: 50, negative: 12},
  'customer-support': {rows: 40, negative: 10},
  analyst: {rows: 50, negative: 15},
  business: {rows: 40, negative: 8}
};
const SPLIT_TARGET = {train: 304, dev: 38, test: 38};
const SOURCES = ['hand', 'drafted', 'imported'];

function readJsonl(file) {
  const text = fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
  return text.split('\n').map((line, i) => ({line, no: i + 1})).filter(x => x.line.trim()).map(({line, no}) => {
    try {
      return JSON.parse(line);
    } catch (err) {
      throw new Error(`${file}:${no}: invalid JSON (${err.message})`);
    }
  });
}

// seed rows first, then drafts in file-name order; stable sort by preset order then id.
function loadRows() {
  const files = [SEED_FILE];
  if (fs.existsSync(DRAFTS_DIR)) {
    for (const name of fs.readdirSync(DRAFTS_DIR).filter(n => n.endsWith('.jsonl')).sort()) {
      files.push(path.join(DRAFTS_DIR, name));
    }
  }
  const rows = [];
  for (const file of files) {
    for (const row of readJsonl(file)) rows.push({...row, _file: path.relative(HERE, file)});
  }
  const order = id => PRESET_ORDER.indexOf(id);
  return rows.sort((a, b) => order(a.preset) - order(b.preset) || String(a.id).localeCompare(String(b.id)));
}

function openingWords(text, count = 8) {
  return String(text).toLowerCase().replace(/[^\p{L}\p{N}\s]+/gu, ' ').split(/\s+/).filter(Boolean).slice(0, count).join(' ');
}

function messageHash(row) {
  return crypto.createHash('sha256').update(JSON.stringify(row.messages)).digest('hex');
}

function messageProblem(row, knownPresets) {
  if (!row.id) return 'missing id';
  if (!knownPresets.includes(row.preset)) return `${row.id} uses unknown preset ${row.preset}`;
  if (!Array.isArray(row.messages) || row.messages.length < 2 || row.messages.length > 8 || row.messages.length % 2 !== 0) {
    return `${row.id} messages must be 2, 4, 6 or 8 alternating turns`;
  }
  for (const [i, m] of row.messages.entries()) {
    if (!m || typeof m.content !== 'string' || !m.content.trim()) return `${row.id} turn ${i} is empty`;
    const want = i % 2 ? 'assistant' : 'user';
    if (m.role !== want) return `${row.id} turn ${i} should be ${want}`;
  }
  const meta = row.meta || {};
  if (!SOURCES.includes(meta.source)) return `${row.id} meta.source is ${JSON.stringify(meta.source)}`;
  if (typeof meta.reviewed !== 'string' || !meta.reviewed) return `${row.id} missing meta.reviewed`;
  if (typeof meta.licence !== 'string' || !meta.licence || meta.licence === 'unknown') return `${row.id} missing meta.licence`;
  if (meta.source === 'drafted' && (typeof meta.reviewer !== 'string' || !meta.reviewer)) {
    return `${row.id} is drafted and needs meta.reviewer`;
  }
  if (meta.negative !== undefined && typeof meta.negative !== 'boolean') return `${row.id} meta.negative must be boolean`;
  const match = /^v0-([gcsabo])-(\d{3})$/.exec(String(row.id));
  if (!match) return `${row.id} does not match v0-<letter>-<nnn>`;
  if (match[1] !== LETTERS[row.preset]) return `${row.id} has the wrong letter for ${row.preset}`;
  return null;
}

function validate(rows) {
  const known = listPresets();
  const problems = [];
  const seen = new Map();
  const hashes = new Map();
  const openings = new Map();
  for (const row of rows) {
    const bad = messageProblem(row, known);
    if (bad) problems.push(`${row._file || 'row'}: ${bad}`);
    if (seen.has(row.id)) problems.push(`duplicate id ${row.id} (${seen.get(row.id)} and ${row._file})`);
    seen.set(row.id, row._file);
    if (Array.isArray(row.messages) && row.messages[0]?.content) {
      const hash = messageHash(row);
      if (hashes.has(hash)) problems.push(`duplicate messages in ${row.id} and ${hashes.get(hash)}`);
      hashes.set(hash, row.id);
      const opening = openingWords(row.messages[0].content);
      if (opening) {
        if (openings.has(opening)) problems.push(`repeated opening "${opening}" in ${row.id} and ${openings.get(opening)}`);
        openings.set(opening, row.id);
      }
    }
  }
  const counts = {};
  for (const id of PRESET_ORDER) {
    const list = rows.filter(r => r.preset === id);
    counts[id] = {rows: list.length, negative: list.filter(r => r.meta?.negative === true).length};
    const want = EXPECTED[id];
    if (counts[id].rows !== want.rows) problems.push(`${id}: ${counts[id].rows} rows, expected ${want.rows}`);
    if (counts[id].negative !== want.negative) problems.push(`${id}: ${counts[id].negative} negative rows, expected ${want.negative}`);
  }
  const general = rows.filter(r => r.preset === 'general');
  if (!general.some(r => /[\u0590-\u05FF]/.test(r.messages[0].content))) problems.push('general: no Hebrew row');
  if (!general.some(r => /[\u0400-\u04FF]/.test(r.messages[0].content))) problems.push('general: no Russian row');
  return {problems, counts};
}

// Deterministic split, stratified by preset: 80% train, 10% dev, 10% test.
function assignSplit(rows) {
  const split = {};
  for (const preset of PRESET_ORDER) {
    const list = rows.filter(r => r.preset === preset).sort((a, b) => String(a.id).localeCompare(String(b.id)));
    list.forEach((row, i) => {
      split[row.id] = i % 10 === 8 ? 'dev' : i % 10 === 9 ? 'test' : 'train';
    });
  }
  return split;
}

function renderSystem(presetId) {
  const profile = loadProfile();
  return render(profile, loadPreset(presetId)).system + worldContext + WORLD_JSON;
}

// Compile rows to the training format. Each row carries the rendered prompt for its
// preset plus the simulation facts and current world JSON as `system`, matching
// server.cjs and evals/prompt.cjs; messages stay as stored (user/assistant only).
function buildSplits(rows, split) {
  const systems = Object.fromEntries(PRESET_ORDER.map(id => [id, renderSystem(id)]));
  const buckets = {train: [], dev: [], test: []};
  for (const row of rows) {
    const where = split[row.id];
    if (!buckets[where]) throw new Error(`${row.id} has no split (got ${where})`);
    buckets[where].push({
      id: row.id,
      preset: row.preset,
      system: systems[row.preset],
      messages: row.messages,
      meta: row.meta
    });
  }
  return buckets;
}

function sha256(text) {
  return crypto.createHash('sha256').update(text).digest('hex');
}

function writeBuild(outDir = BUILD_DIR, splitFile = SPLIT_FILE) {
  const rows = loadRows();
  const {problems, counts} = validate(rows);
  if (problems.length) throw new Error('Training gate failed:\n- ' + problems.join('\n- '));
  const split = assignSplit(rows);
  const buckets = buildSplits(rows, split);
  const sizes = Object.fromEntries(Object.entries(buckets).map(([k, v]) => [k, v.length]));
  if (JSON.stringify(sizes) !== JSON.stringify(SPLIT_TARGET)) {
    throw new Error(`Split sizes ${JSON.stringify(sizes)} do not match ${JSON.stringify(SPLIT_TARGET)}`);
  }
  fs.mkdirSync(outDir, {recursive: true});
  fs.writeFileSync(splitFile, JSON.stringify(split, null, 2) + '\n');
  const files = {};
  for (const [where, list] of Object.entries(buckets)) {
    const text = list.map(r => JSON.stringify(r)).join('\n') + '\n';
    const file = path.join(outDir, `${where}.jsonl`);
    fs.writeFileSync(file, text);
    files[where] = {file: path.relative(path.join(HERE, '..', '..'), file).replace(/\\/g, '/'), rows: list.length, sha256: sha256(text)};
  }
  const manifest = {
    version: 'v0',
    profileVersion: loadProfile().version,
    generated: new Date().toISOString(),
    counts,
    files,
    totalRows: rows.length,
    provenance: 'All rows are project-authored; 288 rows were drafted and self-checked by the AIdealAI assistant on 2026-12-19, 30 targeted rows on 2026-12-20, and 50 further targeted rows (30 overall, 20 general) on 2026-12-20 (source "drafted", reviewer "AIdealAI assistant"). The targeted rows were written after reading the fixed checks, so they are not a held-out test. No person has read the drafted rows; the owner\'s review is owed.'
  };
  fs.writeFileSync(path.join(outDir, 'manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
  return {manifest, split, buckets};
}

function sameOpening(a, b) {
  return openingWords(a) === openingWords(b);
}

module.exports = {
  HERE, SEED_FILE, DRAFTS_DIR, SPLIT_FILE, BUILD_DIR, WORLD_FILE, WORLD_JSON, WORLD_CONTEXT: worldContext, PRESET_ORDER, LETTERS, EXPECTED, SPLIT_TARGET,
  readJsonl, loadRows, openingWords, validate, assignSplit, renderSystem, buildSplits, writeBuild, sameOpening, sha256
};

if (require.main === module) {
  const args = process.argv.slice(2);
  try {
    const rows = loadRows();
    const {problems, counts} = validate(rows);
    const split = assignSplit(rows);
    const splitCounts = {train: 0, dev: 0, test: 0};
    for (const where of Object.values(split)) splitCounts[where]++;
    const summary = {
      rows: rows.length,
      counts,
      split: splitCounts,
      rowsBySource: rows.reduce((acc, r) => ({...acc, [r.meta.source]: (acc[r.meta.source] || 0) + 1}), {})
    };
    process.stdout.write(JSON.stringify(summary, null, 2) + '\n');
    if (problems.length) {
      process.stderr.write(`Gate failed (${problems.length} problems):\n- ${problems.join('\n- ')}\n`);
      process.exit(1);
    }
    if (args.includes('--write')) {
      const {manifest} = writeBuild();
      process.stdout.write(`Wrote ${path.relative(process.cwd(), BUILD_DIR)} and ${path.relative(process.cwd(), SPLIT_FILE)}\n`);
      process.stdout.write(JSON.stringify(manifest.files, null, 2) + '\n');
    } else {
      process.stdout.write('Gate passed. Run with --write to compile training/build/*.jsonl.\n');
    }
  } catch (err) {
    process.stderr.write(err.message + '\n');
    process.exit(1);
  }
}
