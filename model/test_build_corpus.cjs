'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const crypto = require('node:crypto');
const { execFileSync } = require('node:child_process');

const approved = { ...process.env, AIDAL_TRAINING_APPROVED: 'test only' };

test('builder preserves records, lesson groups, optional-input hashes and train-only repeat requests', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'aidal-corpus-'));
  try {
    for (const name of ['model/build', 'search', 'knowledge/build']) fs.mkdirSync(path.join(dir, name), { recursive: true });
    fs.copyFileSync(path.join(__dirname, 'build-corpus.cjs'), path.join(dir, 'model/build-corpus.cjs'));
    fs.copyFileSync(path.join(__dirname, '..', 'search/search.cjs'), path.join(dir, 'search/search.cjs'));
    const rows = [
      { id: 'subject/example#a', lesson: 'Example', section: 'First', text: 'First paragraph.\n\nSecond paragraph.', sources: ['source-one'] },
      { id: 'subject/example#b', lesson: 'Example', section: 'Second', text: 'Other text.', sources: ['source-one'] },
    ];
    fs.writeFileSync(path.join(dir, 'knowledge/build/corpus.jsonl'), rows.map(r => JSON.stringify(r)).join('\n'));
    const optional = 'User: Test prompt\r\nAidal: An answer.\r\n\r\nUser: Another prompt\r\nAidal: Another answer.';
    fs.writeFileSync(path.join(dir, 'model/build/instruction.txt'), optional);
    execFileSync(process.execPath, [path.join(dir, 'model/build-corpus.cjs'), '--include-library'], { env: approved });
    const records = fs.readFileSync(path.join(dir, 'model/build/corpus.records.jsonl'), 'utf8').trim().split('\n').map(JSON.parse);
    const library = records.filter(r => r.source === 'knowledge/library');
    assert.equal(library.length, 2);
    assert.equal(library[0].group, library[1].group);
    assert.match(library[0].text, /First paragraph\.\n\nSecond paragraph\./);
    assert.deepEqual(library[0].source_refs, ['source-one']);
    const handwritten = records.filter(r => r.source === 'project:handwritten-dialogue');
    assert.equal(handwritten.length, 31);
    assert.ok(handwritten.every(r => r.repeat === 100 && r.split === 'train'));
    const core = execFileSync(process.execPath, [path.join(dir, 'model/build-corpus.cjs'), '--core-only']);
    assert.deepEqual(JSON.parse(core), handwritten);
    const instructions = records.filter(r => r.source === 'optional:instruction.txt');
    assert.equal(instructions.length, 2);
    const hash = crypto.createHash('sha256').update(optional).digest('hex');
    assert.ok(instructions.every(r => r.source_refs.includes('sha256:' + hash)));
    const legacy = fs.readFileSync(path.join(dir, 'model/build/corpus.txt'), 'utf8');
    for (const { text } of handwritten) {
      const copies = handwritten.filter(r => r.text === text).length;
      assert.equal(legacy.split(text).length - 1, 100 * copies);
    }
    assert.equal(new Set(records.map(r => r.id)).size, records.length);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('--dedupe drops repeated dialogues; the default output is unchanged for old runs', () => {
  const script = path.join(__dirname, 'build-corpus.cjs');
  const plain = execFileSync(process.execPath, [script, '--core-only']);
  // The core corpus behind v7-C, v8-A and v8-B. Changing it breaks their reproduction.
  assert.equal(crypto.createHash('sha256').update(plain).digest('hex'),
    '021f33c59b21ad761859af01d292056e65a8e5d50e3bb76788261ac8d6f13b0e');
  const all = JSON.parse(plain);
  const unique = JSON.parse(execFileSync(process.execPath, [script, '--core-only', '--dedupe']));
  assert.equal(all.length, 31);
  assert.equal(unique.length, new Set(all.map(r => r.text)).size);
  assert.equal(new Set(unique.map(r => r.text)).size, unique.length);
  const byId = new Map(all.map(r => [r.id, r]));
  assert.ok(unique.every(r => JSON.stringify(byId.get(r.id)) === JSON.stringify(r)));
});

test('a training corpus needs the owner\'s approval, and the library only comes in when asked for', () => {
  // Fable's licence and owner reviews of 05cd184: the default build trained on the knowledge library,
  // which POLICY.md section 5 does not approve, and nothing stopped it
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'aidal-corpus-'));
  try {
    for (const name of ['model/build', 'search', 'knowledge/build']) fs.mkdirSync(path.join(dir, name), { recursive: true });
    fs.copyFileSync(path.join(__dirname, 'build-corpus.cjs'), path.join(dir, 'model/build-corpus.cjs'));
    fs.copyFileSync(path.join(__dirname, '..', 'search/search.cjs'), path.join(dir, 'search/search.cjs'));
    fs.writeFileSync(path.join(dir, 'knowledge/build/corpus.jsonl'),
      JSON.stringify({ id: 'subject/example#a', lesson: 'Example', section: 'One', text: 'Text.', sources: ['s'] }));
    const script = path.join(dir, 'model/build-corpus.cjs');
    const env = { ...process.env }; delete env.AIDAL_TRAINING_APPROVED;
    assert.throws(() => execFileSync(process.execPath, [script], { env, stdio: 'pipe' }), /POLICY\.md/);
    assert.ok(!fs.existsSync(path.join(dir, 'model/build/corpus.records.jsonl')));
    execFileSync(process.execPath, [script], { env: approved, stdio: 'pipe' });
    const records = fs.readFileSync(path.join(dir, 'model/build/corpus.records.jsonl'), 'utf8').trim().split('\n').map(JSON.parse);
    assert.equal(records.filter(r => r.source === 'knowledge/library').length, 0);
    // printing the core dialogues for a benchmark or an old run's record needs no approval
    assert.equal(JSON.parse(execFileSync(process.execPath, [script, '--core-only'], { env })).length, 31);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
