// The apps run no external model (owner's decision, 23 December 2026): Aidal's own model is not ready, so the
// phone app keeps the simulation, library and evidence lab, and chat is off. The local helpers (sums, the
// phrasebook, evidence answers) still work from library search.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const android = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(android, f), 'utf8');

test('the app source downloads, loads and names no external model', () => {
  for (const f of fs.readdirSync(path.join(android, 'src'))) {
    const s = read(path.join('src', f));
    assert.doesNotMatch(s, /qwen/i, `${f} names Qwen`);
    assert.doesNotMatch(s, /huggingface\.co|\.gguf/i, `${f} downloads model weights`);
    assert.doesNotMatch(s, /System\.loadLibrary|\bnative\s+[\w<>\[\]]+\s+\w+\s*\(/, `${f} loads a native model library`);
  }
  for (const gone of ['Weights', 'LocalAI', 'ChatWeights', 'TrialWeights', 'GoalWeights', 'GoalAdapter'])
    assert.ok(!fs.existsSync(path.join(android, 'src', gone + '.java')), `src/${gone}.java is still there`);
});

test('the APK is built without the native llama.cpp engine', () => {
  assert.ok(!fs.existsSync(path.join(android, 'native')), 'android/native is still there');
  const build = read('build.sh');
  assert.doesNotMatch(build, /native\/build\.sh|libaidal|AIDAL_NATIVE_APK/);
  assert.doesNotMatch(read('AndroidManifest.xml'), /qwen/i);
  // the only network use was the model download; links open in the phone's browser, which needs no permission
  assert.doesNotMatch(read('AndroidManifest.xml'), /android\.permission\.INTERNET/);
  assert.doesNotMatch(read('test/android-check.sh'), /WEIGHTS|java\.library\.path/);
});

test('the docs link only to files that exist', () => {
  // GPT's review of 13f22e0: search/README.md still linked to the removed android/src/LocalAI.java
  const root = path.join(android, '..');
  // GPT's review of 46b960d: the Android records (RESULTS.md, adapter/README.md) linked to deleted files too
  const walk = (d) => fs.readdirSync(path.join(root, d), { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? (e.name === 'build' ? [] : walk(path.join(d, e.name))) : e.name.endsWith('.md') ? [path.join(d, e.name)] : []);
  const docs = ['README.md', 'POLICY.md', 'LICENSING.md', 'search/README.md', ...walk('android')];
  for (const doc of docs) {
    const text = fs.readFileSync(path.join(root, doc), 'utf8');
    for (const [, target] of text.matchAll(/\]\(([^)\s#]+)(?:#[^)]*)?\)/g)) {
      if (/^[a-z]+:/i.test(target)) continue;  // web and mail links
      assert.ok(fs.existsSync(path.join(root, path.dirname(doc), target)), `${doc} links to missing ${target}`);
    }
  }
});
