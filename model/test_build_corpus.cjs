'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const crypto = require('node:crypto');
const { execFileSync } = require('node:child_process');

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
    execFileSync(process.execPath, [path.join(dir, 'model/build-corpus.cjs')]);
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
