'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const k = require('./tool.cjs');

test('the library passes its own check', () => {
  assert.deepStrictEqual(k.check(k.load()), []);
});

test('a lesson draws only on open sources; the others are further reading', () => {
  // Fable's review of #29 (M4): 167 of 188 lessons listed a noncommercial, link-only or unverified source
  // beside the ones they drew on, so nothing separated what a lesson used from what it pointed to
  const lib = k.load();
  const lesson = k.lessons(lib).find((l) => l.fm);
  const restricted = lib.sources.sources.find((s) => s.class === 'noncommercial').id;
  const open = lib.sources.sources.find((s) => s.class === 'open').id;
  // GPT's review of 27eb5a4: mixed sources need each item's licence checked, which no lesson records yet
  const mixed = lib.sources.sources.find((s) => s.class === 'mixed').id;
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-'));
  try {
    fs.cpSync(lib.root, root, { recursive: true });
    const file = path.join(root, path.relative(lib.root, path.join(lib.root, lesson.file.replace(/^knowledge\//, ''))));
    const original = fs.readFileSync(file, 'utf8');
    const withMeta = (sources, further) => original.replace(/^sources: .*\n(further_reading: .*\n)?/m,
      `sources: [${sources.join(', ')}]\n` + (further === null ? '' : `further_reading: [${further.join(', ')}]\n`));
    const problems = (text) => { fs.writeFileSync(file, text); return k.check(k.load(root)).filter((e) => e.includes(lesson.name)); };
    assert.deepStrictEqual(problems(withMeta([open], [restricted])), []);
    assert.deepStrictEqual(problems(withMeta([open], null)), []);
    assert.match(problems(withMeta([open, restricted], []))[0], new RegExp(`${restricted}.*further_reading`));
    assert.match(problems(withMeta([open], ['no-such-source']))[0], /unknown source no-such-source/);
    assert.match(problems(withMeta([open, mixed], []))[0], new RegExp(`${mixed}.*further_reading`));
    assert.match(problems(withMeta([], []))[0], /no sources/);
    assert.deepStrictEqual(problems(withMeta([], [restricted])), [], 'a lesson may rest on further reading only');
  } finally {
    fs.rmSync(root, { recursive: true, force: true });
  }
});

test('every subject cites known sources and the map covers all 11 broad fields', () => {
  const lib = k.load();
  assert.strictEqual(lib.index.fields.length, 11);
  for (const e of lib.subjects) for (const id of e.subject.sources) assert.ok(lib.byId.has(id), id);
});

test('corpus chunks carry their subject, sources and no reference lists', () => {
  const rows = k.corpus(k.load());
  assert.ok(rows.length > 100);
  for (const r of rows) {
    assert.ok(r.text.length > 0 && r.sources.length + r.further_reading.length > 0 && /^\d{4}\//.test(r.id));
    assert.notStrictEqual(r.section, 'Sources and further reading');
  }
  assert.strictEqual(new Set(rows.map((r) => r.id)).size, rows.length);
});

test('fetch plan never includes link-only, mixed or unverified sources', () => {
  const lib = k.load();
  for (const opts of [{}, { includeNc: true, large: true }]) {
    for (const s of k.plan(lib, opts)) assert.strictEqual(s.class, 'open', s.id);
  }
  assert.ok(k.plan(lib, {}).every((s) => s.class === 'open' && !s.large));
});

test('fetch downloads, records sha256 and refuses a wrong size', async () => {
  const body = Buffer.from('public domain text\n');
  const server = http.createServer((req, res) => {
    if (req.url === '/moved') { res.writeHead(302, { location: '/a.txt' }); return res.end(); }
    res.writeHead(200); res.end(body);
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-'));
  const mk = (bytes) => ({ sources: { sources: [
    { id: 'pd', class: 'open', licence: 'PD', files: [{ url: `${base}/moved`, bytes }] },
    { id: 'nd', class: 'link-only', licence: 'ND', files: [{ url: `${base}/nd.txt`, bytes: 1 }] },
  ] }, root: dir });
  try {
    const got = await k.fetchAll(mk(body.length), { cacheDir: dir }, () => {});
    assert.deepStrictEqual(got.sources, ['pd']);
    const entry = got.manifest[`${base}/moved`];
    assert.strictEqual(entry.sha256, crypto.createHash('sha256').update(body).digest('hex'));
    assert.strictEqual(fs.readFileSync(path.join(dir, 'pd', 'moved'), 'utf8'), body.toString());
    await assert.rejects(k.fetchAll(mk(999), { cacheDir: fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-')) }, () => {}), /expected 999 bytes/);
  } finally {
    server.close();
  }
});

test('every subject has a school-to-doctorate path that covers exactly its levels', () => {
  const lib = k.load();
  for (const e of lib.subjects) {
    const key = `${e.detailed.code}/${e.subject.slug}`;
    const stages = lib.syllabus[key];
    assert.ok(Array.isArray(stages) && stages.length > 0, key);
    const lv = stages.flatMap((s) => s.levels).sort((a, b) => a - b);
    assert.deepStrictEqual(lv, [...e.subject.levels].sort((a, b) => a - b), key);
    for (const s of stages) assert.ok(s.topics.length >= 4, `${key} ${s.stage}`);
  }
});

test('fetch refuses file names and source ids that leave the cache', async () => {
  // Fable's engineering review: a percent-encoded ../ in the URL wrote outside the cache
  const server = http.createServer((req, res) => { res.writeHead(200); res.end('x'); });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-'));
  const cacheDir = path.join(root, 'cache');
  const lib = (id, url) => ({ sources: { sources: [{ id, class: 'open', licence: 'PD', files: [{ url, bytes: 1 }] }] }, root });
  try {
    await assert.rejects(k.fetchAll(lib('pd', `${base}/a/..%2F..%2Fescaped.txt`), { cacheDir }, () => {}), /unsafe file name/);
    await assert.rejects(k.fetchAll(lib('../pd', `${base}/a.txt`), { cacheDir }, () => {}), /unsafe source id/);
    assert.ok(!fs.existsSync(path.join(root, 'escaped.txt')) && !fs.existsSync(path.join(root, 'a.txt')));
  } finally {
    server.close();
  }
});

test('a download of the wrong size leaves no file behind, and a stalled one times out', async () => {
  const server = http.createServer((req, res) => {
    if (req.url === '/stall') return;  // never answers
    res.writeHead(200); res.end('short');
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-'));
  const cacheDir = path.join(root, 'cache');
  const lib = (url, bytes) => ({ sources: { sources: [{ id: 'pd', class: 'open', licence: 'PD', files: [{ url, bytes }] }] }, root });
  try {
    await assert.rejects(k.fetchAll(lib(`${base}/f.txt`, 999), { cacheDir }, () => {}), /expected 999 bytes/);
    assert.deepStrictEqual(fs.readdirSync(path.join(cacheDir, 'pd')), []);
    await assert.rejects(k.fetchAll(lib(`${base}/stall`, 1), { cacheDir, timeoutMs: 300 }, () => {}), /timed out/);
  } finally {
    server.closeAllConnections?.();
    server.close();
  }
});

test('two files that would share a cache file are refused before anything is fetched', async () => {
  // GPT's review: two URLs ending in the same name, under one source, wrote the same file
  let hits = 0;
  const server = http.createServer((req, res) => { hits++; res.writeHead(200); res.end(req.url); });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-'));
  const lib = { root, sources: { sources: [{ id: 'pd', class: 'open', licence: 'PD', files: [{ url: `${base}/a/data.zip` }, { url: `${base}/b/data.zip` }] }] } };
  try {
    await assert.rejects(k.fetchAll(lib, { cacheDir: path.join(root, 'cache') }, () => {}), /same cache file/);
    assert.equal(hits, 0);
  } finally {
    server.close();
  }
});

test('a manifest write cut off half way leaves the old manifest readable', async () => {
  // GPT's review: an interrupted manifest write left truncated JSON, and every later fetch failed
  const server = http.createServer((req, res) => { res.writeHead(200); res.end('x'); });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-'));
  const cacheDir = path.join(root, 'cache');
  const manifest = path.join(cacheDir, 'manifest.json');
  const lib = (name) => ({ root, sources: { sources: [{ id: 'pd', class: 'open', licence: 'PD', files: [{ url: `${base}/${name}`, bytes: 1 }] }] } });
  const real = fs.writeFileSync;
  try {
    await k.fetchAll(lib('a.txt'), { cacheDir }, () => {});
    fs.writeFileSync = (file, data, ...rest) => {
      if (String(file).startsWith(manifest)) { real(file, String(data).slice(0, 5)); throw new Error('cut off'); }
      return real(file, data, ...rest);
    };
    await assert.rejects(k.fetchAll(lib('b.txt'), { cacheDir }, () => {}), /cut off/);
    fs.writeFileSync = real;
    assert.ok(JSON.parse(fs.readFileSync(manifest, 'utf8'))[`${base}/a.txt`]);
  } finally {
    fs.writeFileSync = real;
    server.close();
  }
});

test('downloads are checked as they arrive, and a cut-off or stale file is never kept', async () => {
  // Fable's security review of 05cd184: a short body, an oversized body, a slow drip and a cut-off transfer were
  // accepted or left a .part file behind, and a file changed on disk was never checked again
  const server = http.createServer((req, res) => {
    if (req.url === '/big.txt') { res.writeHead(200); res.end('x'.repeat(10000)); return; }
    if (req.url === '/short.txt') { res.writeHead(200); res.end('only nineteen bytes'); return; }
    if (req.url === '/drip.txt') {
      res.writeHead(200); let n = 0;
      const t = setInterval(() => { res.write('x'); if (++n === 30) { clearInterval(t); res.end(); } }, 100);
      res.on('close', () => clearInterval(t)); return;
    }
    if (req.url === '/cut.txt') { res.writeHead(200, { 'content-length': 100 }); res.write('x'.repeat(50)); setTimeout(() => res.socket.destroy(), 50); return; }
    res.writeHead(200); res.end('good');
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-'));
  const cacheDir = path.join(root, 'cache');
  const lib = (name, size) => ({ root, sources: { sources: [{ id: 'pd', class: 'open', licence: 'PD', files: [{ url: `${base}/${name}`, ...size }] }] } });
  const leftovers = () => (fs.existsSync(path.join(cacheDir, 'pd')) ? fs.readdirSync(path.join(cacheDir, 'pd')).filter((n) => n.endsWith('.part')) : []);
  try {
    await assert.rejects(k.fetchAll(lib('big.txt', { bytes_approx: 1000 }), { cacheDir }, () => {}), /big\.txt.*more than/);
    await assert.rejects(k.fetchAll(lib('short.txt', { bytes_approx: 2400000 }), { cacheDir }, () => {}), /short\.txt.*smaller/);
    await assert.rejects(k.fetchAll(lib('drip.txt', { bytes: 30 }), { cacheDir, deadlineMs: 1000 }, () => {}), /drip\.txt.*took longer/);
    await assert.rejects(k.fetchAll(lib('cut.txt', { bytes: 100 }), { cacheDir }, () => {}), /cut\.txt/);
    assert.deepEqual(leftovers(), []);
    await k.fetchAll(lib('good.txt', { bytes: 4 }), { cacheDir }, () => {});
    fs.writeFileSync(path.join(cacheDir, 'pd', 'good.txt'), 'BAD!');
    const said = [];
    await k.fetchAll(lib('good.txt', { bytes: 4 }), { cacheDir }, (m) => said.push(m));
    assert.equal(fs.readFileSync(path.join(cacheDir, 'pd', 'good.txt'), 'utf8'), 'good');
    assert.ok(said.some((m) => /changed on disk/.test(m)), said.join('\n'));
  } finally {
    server.closeAllConnections?.();
    server.close();
  }
});

test('a redirect may not leave https', () => {
  assert.equal(k.redirectAllowed('https://a.org/x', 'http://a.org/x'), false);
  assert.equal(k.redirectAllowed('https://a.org/x', 'https://b.org/y'), true);
  assert.equal(k.redirectAllowed('http://127.0.0.1/x', 'http://127.0.0.1/y'), true);
  assert.equal(k.redirectAllowed('https://a.org/x', 'file:///etc/passwd'), false);
});

test('a cached file must still meet the current source list', async () => {
  // GPT's review of 6e5b38c: a cached file was kept on its old manifest hash after sources.json changed
  const server = http.createServer((req, res) => { res.writeHead(200); res.end('good'); });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'knowledge-'));
  const cacheDir = path.join(root, 'cache');
  const lib = (file) => ({ root, sources: { sources: [{ id: 'pd', class: 'open', licence: 'PD', files: [{ url: `${base}/a.txt`, ...file }] }] } });
  try {
    await k.fetchAll(lib({ bytes: 4 }), { cacheDir }, () => {});
    const said = [];
    await assert.rejects(k.fetchAll(lib({ bytes: 4, sha256: '0'.repeat(64) }), { cacheDir }, (m) => said.push(m)), /sha256 mismatch/);
    assert.ok(!said.some((m) => /^have /.test(m)), 'the cached file was not taken as current');
  } finally {
    server.close();
  }
});
