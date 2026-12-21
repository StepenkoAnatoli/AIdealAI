// Voice input checks. No microphone, model or download needed: a stand-in whisper-server
// answers like whisper.cpp does. Run with node --test speech/speech.test.cjs
// (chat.test.cjs also loads this file, so CI runs it).
const test = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const {createServer} = require('../server.cjs');
const {checkWav, clean, maxBytes} = require('./whisper.cjs');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const script = html.split('<script>')[1].split('</script>')[0];
const {downsample, encodeWav} = Function(script.split('// speech:begin')[1].split('// speech:end')[0] +
  ';return {downsample,encodeWav}')();

function tone(seconds, rate = 48000, hz = 220) {
  return Float32Array.from({length: Math.round(seconds * rate)}, (_, i) => 0.5 * Math.sin(2 * Math.PI * hz * i / rate));
}
const wav = samples => Buffer.from(encodeWav(downsample(samples, 48000)));

async function listen(t, server) {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(() => server.close());
  return 'http://127.0.0.1:' + server.address().port;
}

// A stand-in for whisper.cpp's whisper-server. It records each multipart request and answers
// with the next queued text.
async function fakeWhisper(t, answers) {
  const seen = [];
  const url = await listen(t, http.createServer(async (req, res) => {
    let body = Buffer.alloc(0);
    for await (const chunk of req) body = Buffer.concat([body, chunk]);
    const text = body.toString('latin1');
    seen.push({type: req.headers['content-type'], path: req.url,
      language: /name="language"\r\n\r\n([^\r]*)/.exec(text)?.[1],
      format: /name="response_format"\r\n\r\n([^\r]*)/.exec(text)?.[1],
      hasWav: text.includes('RIFF') && text.includes('WAVE')});
    const answer = answers.shift();
    if (answer === 500) { res.writeHead(500); return res.end('failed'); }
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({text: answer}));
  }));
  return {url: url + '/inference', seen};
}

test('The page records 16 kHz mono 16-bit WAV that whisper.cpp accepts', () => {
  const samples = downsample(tone(1), 48000);
  assert.equal(samples.length, 16000);
  assert(Math.max(...samples) > 0.45 && Math.max(...samples) <= 0.5);
  const file = wav(tone(1));
  assert.equal(file.length, 44 + 32000);
  assert.equal(checkWav(file), null);
  assert.equal(file.readUInt32LE(24), 16000);
  assert.equal(file.readUInt16LE(22), 1);
  // 44.1 kHz devices are common too.
  assert.equal(downsample(tone(2, 44100), 44100).length, 32000);
  // Loud input is clipped, never wrapped around.
  const loud = Buffer.from(encodeWav(Float32Array.from([2, -2])));
  assert.deepEqual([loud.readInt16LE(44), loud.readInt16LE(46)], [32767, -32767]);
});

test('The server refuses recordings whisper.cpp would misread', () => {
  assert.match(checkWav(Buffer.from('not audio at all, just some text that is long enough')), /Expected a WAV/);
  const stereo = wav(tone(1)); stereo.writeUInt16LE(2, 22);
  assert.match(checkWav(stereo), /mono/);
  const fast = wav(tone(1)); fast.writeUInt32LE(44100, 24);
  assert.match(checkWav(fast), /16 kHz/);
  assert.match(checkWav(wav(tone(0.1))), /too short/);
});

test('Silence markers never become a message', () => {
  assert.equal(clean(' [BLANK_AUDIO] '), '');
  assert.equal(clean('(music) Which village   gained most? [inaudible]'), 'Which village gained most?');
  assert.equal(clean('איזה כפר הרוויח?'), 'איזה כפר הרוויח?');
});

test('POST /transcribe passes audio to the local whisper server and returns its words', async t => {
  const whisper = await fakeWhisper(t, [' Which village benefited most? ', 'Какая деревня?', '[BLANK_AUDIO]', 500]);
  const before = process.env.AIDEAL_WHISPER;
  process.env.AIDEAL_WHISPER = whisper.url;
  t.after(() => { if (before === undefined) delete process.env.AIDEAL_WHISPER; else process.env.AIDEAL_WHISPER = before; });
  const url = await listen(t, createServer('http://127.0.0.1:9/unused'));
  const post = (body, {lang, type = 'audio/wav', origin} = {}) => fetch(url + '/transcribe' + (lang ? '?lang=' + lang : ''),
    {method: 'POST', headers: {'Content-Type': type, ...(origin ? {Origin: origin} : {})}, body});

  let reply = await post(wav(tone(1)));
  assert.equal(reply.status, 200);
  assert.equal(await reply.text(), 'Which village benefited most?');
  assert.deepEqual(whisper.seen[0], {type: whisper.seen[0].type, path: '/inference', language: 'auto', format: 'json', hasWav: true});
  assert.match(whisper.seen[0].type, /^multipart\/form-data/);

  reply = await post(wav(tone(1)), {lang: 'ru'});
  assert.equal(await reply.text(), 'Какая деревня?');
  assert.equal(whisper.seen[1].language, 'ru');

  reply = await post(wav(tone(1)));
  assert.equal(reply.status, 422);
  assert.match(await reply.text(), /No speech heard/);

  reply = await post(wav(tone(1)));
  assert.equal(reply.status, 503);
  assert.match(await reply.text(), /whisper-server --port 8178/);

  // Requests the stand-in never sees.
  const count = whisper.seen.length;
  assert.equal((await post(wav(tone(1)), {type: 'application/json'})).status, 415);
  assert.equal((await post(wav(tone(1)), {lang: 'he;rm'})).status, 400);
  assert.equal((await post(wav(tone(1)), {origin: 'https://example.com'})).status, 403);
  assert.equal((await post(wav(tone(0.1)))).status, 415);
  const big = Buffer.alloc(maxBytes + 1);
  assert.equal((await post(big)).status, 413);
  assert.equal(whisper.seen.length, count);
});

test('POST /transcribe explains how to start whisper-server when none is running', async t => {
  const before = process.env.AIDEAL_WHISPER;
  process.env.AIDEAL_WHISPER = 'http://127.0.0.1:9/inference';
  t.after(() => { if (before === undefined) delete process.env.AIDEAL_WHISPER; else process.env.AIDEAL_WHISPER = before; });
  const url = await listen(t, createServer('http://127.0.0.1:9/unused'));
  const reply = await fetch(url + '/transcribe', {method: 'POST', headers: {'Content-Type': 'audio/wav'}, body: wav(tone(1))});
  assert.equal(reply.status, 503);
  assert.match(await reply.text(), /No speech server at http:\/\/127\.0\.0\.1:9\/inference\. Start whisper\.cpp/);
});

test('Speak button records, puts the words in the box and never sends them by itself', async t => {
  const whisper = await fakeWhisper(t, ['How fair was the shared buffer?']);
  const before = process.env.AIDEAL_WHISPER;
  process.env.AIDEAL_WHISPER = whisper.url;
  t.after(() => { if (before === undefined) delete process.env.AIDEAL_WHISPER; else process.env.AIDEAL_WHISPER = before; });
  const chats = [];
  const url = await listen(t, createServer('http://127.0.0.1:9/unused'));

  const fields = {};
  for (const [, id, value] of html.matchAll(/id="(\w+)"[^>]*?(?:value="(\d+)"[^>]*)?>/g))
    fields[id] = {value, clientWidth: 320, setAttribute(k, v) { this[k] = v; }, append() {},
      checkValidity: () => true, reportValidity: () => true};
  let node, stopped = 0, closed = 0;
  class FakeContext {
    constructor() { this.sampleRate = 48000; this.destination = {}; }
    createMediaStreamSource() { return {connect() {}}; }
    createScriptProcessor() { return node = {connect() {}, disconnect() {}}; }
    close() { closed++; return Promise.resolve(); }
  }
  const navigator = {mediaDevices: {getUserMedia: async () => ({getTracks: () => [{stop: () => stopped++}]})}};
  Function('document', 'window', 'fetch', 'navigator', script)(
    {getElementById: id => fields[id], createElement: () => ({})},
    {AudioContext: FakeContext},
    (route, options) => { if (route === '/chat') chats.push(options); return fetch(url + route, options); },
    navigator);

  assert.equal(fields.mic.disabled, false);
  fields.question.value = 'Also,';
  await fields.mic.onclick();
  assert.equal(fields.mic.textContent, 'Stop');
  assert.equal(fields.mic['aria-pressed'], 'true');
  const second = tone(1);
  for (let at = 0; at < second.length; at += 4096)
    node.onaudioprocess({inputBuffer: {getChannelData: () => second.subarray(at, at + 4096)}});
  await fields.mic.onclick();
  assert.equal(fields.mic.textContent, 'Speak');
  assert.equal(fields.mic['aria-pressed'], 'false');
  assert.equal(stopped, 1);
  assert.equal(closed, 1);
  assert.equal(fields.question.value, 'Also, How fair was the shared buffer?');
  assert.match(fields.status.textContent, /Check the text, then press Send/);
  assert.equal(whisper.seen.length, 1);
  assert(whisper.seen[0].hasWav);
  assert.equal(chats.length, 0);
  assert.equal(fields.mic.disabled, false);

  // A browser without recording explains itself instead of failing silently.
  Function('document', 'window', 'fetch', 'navigator', script)(
    {getElementById: id => fields[id], createElement: () => ({})}, {}, () => {}, {});
  await fields.mic.onclick();
  assert.match(fields.status.textContent, /cannot record audio/);
});

// A page with a fake microphone and a fake /transcribe, for the recording life cycle.
// getUserMedia and /transcribe wait until the test lets them go.
function page({failContext = false, failNode = false, close = 'now', where = {ready: true, remote: false, host: '127.0.0.1:8178'}} = {}) {
  const fields = {};
  for (const [, id] of html.matchAll(/id="(\w+)"/g))
    fields[id] = {value: '', clientWidth: 320, setAttribute(k, v) { this[k] = v; }, append() {},
      checkValidity: () => true, reportValidity: () => true};
  fields.question.maxLength = 2000;
  const counts = {mics: 0, stopped: 0, closed: 0, transcribe: 0, chats: 0, checks: 0, signals: []};
  const pending = {mic: [], words: [], close: []};
  let node;
  class FakeContext {
    constructor() { if (failContext) throw Error('no audio device'); this.sampleRate = 48000; this.destination = {}; }
    createMediaStreamSource() { return {connect() {}}; }
    createScriptProcessor() { if (failNode) throw Error('not supported'); return node = {connect() {}, disconnect() {}}; }
    close() {
      counts.closed++;
      if (close === 'reject') return Promise.reject(Error('close failed'));
      if (close === 'later') return new Promise(resolve => pending.close.push(resolve));
      return Promise.resolve();
    }
  }
  const navigator = {mediaDevices: {getUserMedia: () => new Promise(resolve => {
    counts.mics++;
    pending.mic.push(() => resolve({getTracks: () => [{stop: () => counts.stopped++}]}));
  })}};
  const fakeFetch = (route, options = {}) => {
    if (route === '/chat') { counts.chats++; return new Promise(() => {}); }
    if (route === '/speech') { counts.checks++; return Promise.resolve({json: async () => where}); }
    counts.transcribe++;
    counts.signals.push(options.signal);
    return new Promise(resolve => pending.words.push((text, headers = {}, ok = true) =>
      resolve({ok, text: async () => text, headers: {get: name => headers[name] ?? null}})));
  };
  Function('document', 'window', 'fetch', 'navigator', script)(
    {getElementById: id => fields[id], createElement: () => ({})}, {AudioContext: FakeContext}, fakeFetch, navigator);
  const tick = () => new Promise(resolve => setImmediate(resolve));
  const speak = () => { const audio = tone(1);
    for (let at = 0; at < audio.length; at += 4096)
      node.onaudioprocess({inputBuffer: {getChannelData: () => audio.subarray(at, at + 4096)}}); };
  const waitFor = async ready => { for (let i = 0; i < 100 && !ready(); i++) await tick(); assert(ready(), 'timed out'); };
  // Let the browser's microphone question be answered with yes.
  const grant = async () => { await waitFor(() => pending.mic.length); pending.mic.shift()(); };
  return {fields, counts, pending, tick, speak, waitFor, grant};
}

test('Two quick presses of Speak open one microphone, and a failed start releases it', async () => {
  const p = page();
  const first = p.fields.mic.onclick(), second = p.fields.mic.onclick();
  assert.equal(p.fields.mic.disabled, true);
  await second;
  await p.grant();
  await first;
  assert.equal(p.counts.mics, 1);
  assert.equal(p.counts.checks, 1);
  assert.equal(p.fields.mic.textContent, 'Stop');
  p.speak();
  const stopping = p.fields.mic.onclick();
  await p.tick();
  p.pending.words.shift()('Hello');
  await stopping;
  assert.equal(p.counts.stopped, 1);
  assert.equal(p.counts.closed, 1);
  assert.equal(p.fields.question.value, 'Hello');

  // Audio set-up fails after the browser gave us the microphone: the microphone is released
  // and Speak works again.
  for (const option of [{failContext: true}, {failNode: true}]) {
    const q = page(option);
    const start = q.fields.mic.onclick();
    await q.grant();
    await start;
    assert.equal(q.counts.stopped, 1, JSON.stringify(option));
    assert.equal(q.counts.closed, option.failNode ? 1 : 0);
    assert.match(q.fields.status.textContent, /No microphone access/);
    assert.equal(q.fields.mic.disabled, false);
    assert.equal(q.fields.mic.textContent, undefined);
    const again = q.fields.mic.onclick();
    await q.grant();
    await again;
    assert.equal(q.counts.mics, 2);
  }
});

test('Changing the world while recording or transcribing drops the recording', async () => {
  // Reset while the page is still checking where speech goes: no microphone is asked for.
  let p = page();
  let start = p.fields.mic.onclick();
  p.fields.clear.onclick();
  await start;
  assert.equal(p.counts.checks, 1);
  assert.equal(p.counts.mics, 0);
  assert.equal(p.fields.mic.disabled, false);

  // Reset while the browser is still asking for the microphone.
  p = page();
  start = p.fields.mic.onclick();
  await p.waitFor(() => p.pending.mic.length);
  p.fields.clear.onclick();
  p.pending.mic.shift()();
  await start;
  assert.equal(p.counts.stopped, 1);
  assert.equal(p.fields.mic.textContent, 'Speak');

  // Reset during recording: the microphone is released and nothing is transcribed.
  p = page();
  start = p.fields.mic.onclick();
  await p.grant();
  await start;
  p.speak();
  p.fields.clear.onclick();
  assert.equal(p.counts.stopped, 1);
  assert.equal(p.counts.closed, 1);
  assert.equal(p.fields.mic.textContent, 'Speak');
  assert.equal(p.fields.mic['aria-pressed'], 'false');
  const restart = p.fields.mic.onclick();
  await p.grant();
  await restart;
  assert.equal(p.counts.mics, 2);
  assert.equal(p.fields.mic.textContent, 'Stop');
  p.fields.clear.onclick();
  assert.equal(p.counts.transcribe, 0);

  // Reset while whisper is still working: its words never reach the new conversation.
  p = page();
  start = p.fields.mic.onclick();
  await p.grant();
  await start;
  p.speak();
  const stopping = p.fields.mic.onclick();
  await p.tick();
  assert.equal(p.counts.transcribe, 1);
  p.fields.clear.onclick();
  const status = p.fields.status.textContent;
  p.pending.words.shift()('Words about the old world');
  await stopping;
  assert.equal(p.fields.question.value, '');
  assert.equal(p.fields.status.textContent, status);
  assert.equal(p.fields.mic.disabled, false);
  assert.equal(p.counts.chats, 0);
});

test('Long dictation never pushes the message past 2000 characters or cuts the draft', async () => {
  const draft = 'Draft 👋🏽 ' + 'א'.repeat(1960);
  const hebrew = 'איזה כפר הרוויח הכי הרבה מהשיתוף ולמה זה הוגן לכולם '.repeat(4);
  const russian = 'Какая деревня выиграла больше всего от общего буфера 🌾 '.repeat(4);
  for (const words of [hebrew, russian]) {
    const p = page();
    p.fields.question.value = draft;
    const start = p.fields.mic.onclick();
    await p.grant();
    await start;
    p.speak();
    const stopping = p.fields.mic.onclick();
    await p.tick();
    p.pending.words.shift()(words.trim());
    await stopping;
    const value = p.fields.question.value;
    assert(value.length <= 2000, value.length);
    assert(value.startsWith(draft.trim() + ' '));
    assert.equal(value, value.toWellFormed(), 'no half emoji');
    const kept = value.slice(draft.trim().length + 1);
    assert(words.startsWith(kept) && kept.length > 10);
    const left = Array.from(words.trim()).length - Array.from(kept).length;
    assert.equal(p.fields.status.textContent,
      `Only part of what you said fit in the message box (2,000 characters at most). ${left} characters were left out.`);
  }
  // A full box keeps the draft as it is and says nothing fit.
  const p = page();
  p.fields.question.value = 'x'.repeat(2000);
  const start = p.fields.mic.onclick();
  await p.grant();
  await start;
  p.speak();
  const stopping = p.fields.mic.onclick();
  await p.tick();
  p.pending.words.shift()('שלום עולם');
  await stopping;
  assert.equal(p.fields.question.value, 'x'.repeat(2000));
  assert.match(p.fields.status.textContent, /9 characters were left out/);
});

test('Recordings go only to a speech server on this computer unless remote is switched on', async t => {
  const {isLocal, destination, transcribe} = require('./whisper.cjs');
  for (const address of ['http://127.0.0.1:8178/inference', 'http://localhost:8178/inference', 'http://[::1]:8178/inference', 'http://127.1.2.3/x'])
    assert(isLocal(address), address);
  for (const address of ['http://192.168.1.5:8178/inference', 'https://speech.example.com/inference', 'http://127.0.0.1.example.com/',
      'http://localhost.example.com/', 'http://0.0.0.0:8178/', 'file:///etc/passwd', 'not an address'])
    assert(!isLocal(address), address);
  assert.deepEqual(destination({}), {endpoint: 'http://127.0.0.1:8178/inference', remote: false});
  assert.throws(() => destination({AIDEAL_WHISPER: 'https://speech.example.com/inference'}), /AIDEAL_WHISPER_REMOTE=1/);
  assert.deepEqual(destination({AIDEAL_WHISPER: 'https://speech.example.com/inference', AIDEAL_WHISPER_REMOTE: '1'}),
    {endpoint: 'https://speech.example.com/inference', remote: true});

  // The server refuses a remote address without the opt-in. Requests to speech.example.com
  // are routed to the stand-in so no real network is used.
  const saved = {AIDEAL_WHISPER: process.env.AIDEAL_WHISPER, AIDEAL_WHISPER_REMOTE: process.env.AIDEAL_WHISPER_REMOTE};
  const realFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = realFetch;
    for (const [k, v] of Object.entries(saved)) if (v === undefined) delete process.env[k]; else process.env[k] = v; });
  const whisper = await fakeWhisper(t, ['Far away words']);
  const url = await listen(t, createServer('http://127.0.0.1:9/unused'));
  const remote = 'https://speech.example.com/inference';
  globalThis.fetch = (address, options) => realFetch(String(address) === remote ? whisper.url : address, options);
  const post = () => realFetch(url + '/transcribe', {method: 'POST', headers: {'Content-Type': 'audio/wav'}, body: wav(tone(1))});
  process.env.AIDEAL_WHISPER = remote;
  delete process.env.AIDEAL_WHISPER_REMOTE;
  let reply = await post();
  assert.equal(reply.status, 503);
  assert.match(await reply.text(), /Speech stays on this computer/);
  assert.equal(whisper.seen.length, 0);

  // With the opt-in the recording goes, the reply is marked so the page can warn, and the
  // terminal says where recordings go.
  process.env.AIDEAL_WHISPER_REMOTE = '1';
  const warn = console.warn, warnings = [];
  console.warn = message => warnings.push(message);
  try { reply = await post(); } finally { console.warn = warn; }
  assert.equal(reply.status, 200);
  assert.equal(await reply.text(), 'Far away words');
  assert.equal(reply.headers.get('X-AIdeal-Speech'), 'remote');
  assert.match(warnings.join(' '), /outside this computer/);
  assert.equal(whisper.seen.length, 1);

  // A local server that redirects elsewhere is not followed.
  const redirect = await listen(t, http.createServer((req, res) => { res.writeHead(307, {Location: whisper.url}); res.end(); }));
  globalThis.fetch = realFetch;
  await assert.rejects(transcribe(wav(tone(1)), {endpoint: redirect + '/inference'}), e => e.status === 503 && /tried to redirect/.test(e.message));
  assert.equal(whisper.seen.length, 1);
});

test('The page warns when the recording went to a remote speech server', async () => {
  const p = page();
  const start = p.fields.mic.onclick();
  await p.grant();
  await start;
  p.speak();
  const stopping = p.fields.mic.onclick();
  await p.tick();
  p.pending.words.shift()('Hello', {'X-AIdeal-Speech': 'remote'});
  await stopping;
  assert.match(p.fields.status.textContent, /Check the text, then press Send\. Your recording went to the speech server set in AIDEAL_WHISPER, outside this computer\./);
});

test('Clearing while the microphone is closing sends nothing, and a failed close never locks Speak', async () => {
  // Close finishes only after Clear: the cancelled recording is never uploaded and the new
  // chat's status stays as Clear left it.
  let p = page({close: 'later'});
  let start = p.fields.mic.onclick();
  await p.grant();
  await start;
  p.speak();
  let stopping = p.fields.mic.onclick();
  await p.tick();
  assert.equal(p.pending.close.length, 1);
  p.fields.clear.onclick();
  const status = p.fields.status.textContent;
  p.pending.close.forEach(resolve => resolve());
  await stopping;
  assert.equal(p.counts.transcribe, 0);
  assert.equal(p.fields.status.textContent, status);
  assert.equal(p.fields.mic.disabled, false);
  assert.equal(p.fields.mic.textContent, 'Speak');

  // Close fails: the words still arrive and Speak works again.
  p = page({close: 'reject'});
  start = p.fields.mic.onclick();
  await p.grant();
  await start;
  p.speak();
  stopping = p.fields.mic.onclick();
  await p.waitFor(() => p.pending.words.length);
  p.pending.words.shift()('Still heard');
  await stopping;
  assert.equal(p.fields.question.value, 'Still heard');
  assert.equal(p.fields.mic.disabled, false);
  // A failed close during Clear is harmless too.
  start = p.fields.mic.onclick();
  await p.grant();
  await start;
  p.fields.clear.onclick();
  await p.tick();
  assert.equal(p.fields.mic.disabled, false);

  // Clear during transcription cancels the upload itself.
  p = page();
  start = p.fields.mic.onclick();
  await p.grant();
  await start;
  p.speak();
  stopping = p.fields.mic.onclick();
  await p.waitFor(() => p.pending.words.length);
  assert.equal(p.counts.signals[0].aborted, false);
  p.fields.clear.onclick();
  assert.equal(p.counts.signals[0].aborted, true);
  p.pending.words.shift()('late');
  await stopping;
  assert.equal(p.fields.question.value, '');
});

test('A remote speech server is named before the microphone opens and in every later message', async () => {
  const where = {ready: true, remote: true, host: 'speech.example.com'};
  let p = page({where});
  let start = p.fields.mic.onclick();
  await p.waitFor(() => p.pending.mic.length);
  // Shown while the browser is still asking for the microphone.
  assert.match(p.fields.status.textContent, /will go to the speech server at speech\.example\.com, outside this computer/);
  p.pending.mic.shift()();
  await start;
  assert.match(p.fields.status.textContent, /^Listening\..*speech\.example\.com, outside this computer\.$/);
  p.speak();
  let stopping = p.fields.mic.onclick();
  await p.waitFor(() => p.pending.words.length);
  assert.equal(p.fields.status.textContent, 'Sending your recording to the speech server at speech.example.com, outside this computer…');
  assert.doesNotMatch(p.fields.status.textContent, /on this computer/);
  // An error from the remote server still says where the recording went.
  p.pending.words.shift()('No speech heard. Try again closer to the microphone.', {}, false);
  await stopping;
  assert.equal(p.fields.status.textContent,
    'No speech heard. Try again closer to the microphone. Your recording goes to the speech server at speech.example.com, outside this computer.');

  // A local server never shows the warning.
  p = page();
  start = p.fields.mic.onclick();
  await p.grant();
  await start;
  assert.doesNotMatch(p.fields.status.textContent, /outside this computer/);
  p.speak();
  stopping = p.fields.mic.onclick();
  await p.waitFor(() => p.pending.words.length);
  assert.equal(p.fields.status.textContent, 'Turning your recording into text on this computer…');
  p.pending.words.shift()('Hi');
  await stopping;
  assert.equal(p.fields.status.textContent, 'Check the text, then press Send.');

  // A refused setting is explained and no microphone is asked for.
  p = page({where: {ready: false, remote: false, message: 'Speech stays on this computer, so AIDEAL_WHISPER must be local.'}});
  await p.fields.mic.onclick();
  assert.equal(p.counts.mics, 0);
  assert.match(p.fields.status.textContent, /Speech stays on this computer/);
  assert.equal(p.fields.mic.disabled, false);
});

test('GET /speech tells the page where recordings would go', async t => {
  const saved = {AIDEAL_WHISPER: process.env.AIDEAL_WHISPER, AIDEAL_WHISPER_REMOTE: process.env.AIDEAL_WHISPER_REMOTE};
  t.after(() => { for (const [k, v] of Object.entries(saved)) if (v === undefined) delete process.env[k]; else process.env[k] = v; });
  const url = await listen(t, createServer('http://127.0.0.1:9/unused'));
  const ask = async () => (await fetch(url + '/speech')).json();
  delete process.env.AIDEAL_WHISPER; delete process.env.AIDEAL_WHISPER_REMOTE;
  assert.deepEqual(await ask(), {ready: true, remote: false, host: '127.0.0.1:8178'});
  process.env.AIDEAL_WHISPER = 'https://speech.example.com/inference';
  const refused = await ask();
  assert.equal(refused.ready, false);
  assert.match(refused.message, /AIDEAL_WHISPER_REMOTE=1/);
  process.env.AIDEAL_WHISPER_REMOTE = '1';
  assert.deepEqual(await ask(), {ready: true, remote: true, host: 'speech.example.com'});
  assert.equal((await fetch(url + '/speech', {headers: {Origin: 'https://example.com'}})).status, 403);
});

test('Cancelling a partial upload keeps chat alive and sends no partial audio to Whisper', {timeout: 8000}, async t => {
  const whisper = await fakeWhisper(t, ['שלום']);
  const before = process.env.AIDEAL_WHISPER;
  process.env.AIDEAL_WHISPER = whisper.url;
  t.after(() => { if (before === undefined) delete process.env.AIDEAL_WHISPER; else process.env.AIDEAL_WHISPER = before; });
  const app = createServer();
  const url = await listen(t, app);
  const audio = wav(tone(1));
  const closed = new Promise(resolve => app.once('request', req => {
    req.once('close', () => resolve(req.complete));
    req.once('data', () => upload.destroy());
  }));
  const upload = http.request(url + '/transcribe', {
    method: 'POST', headers: {'Content-Type':'audio/wav', 'Content-Length':audio.length}
  });
  upload.on('error', error => assert.equal(error.code, 'ECONNRESET'));
  upload.write(audio.subarray(0, 12000));
  assert.equal(await closed, false);
  assert.equal((await fetch(url + '/speech')).status, 200);
  assert.equal(whisper.seen.length, 0);
  const reply = await fetch(url + '/transcribe', {
    method: 'POST', headers: {'Content-Type':'audio/wav'}, body:audio
  });
  assert.equal(await reply.text(), 'שלום');
  assert.equal(whisper.seen.length, 1);
});

// Runs AIdealAI's server in its own process, so a crash shows up as an exit instead of
// taking the tests down with it.
async function serverProcess(t, env) {
  const {spawn} = require('node:child_process');
  const child = spawn(process.execPath, ['-e',
    `require(${JSON.stringify(path.join(__dirname, '..', 'server.cjs'))}).createServer('http://127.0.0.1:9/unused')
       .listen(0, '127.0.0.1', function () { console.log(this.address().port); });`],
    {env: {...process.env, ...env}, stdio: ['ignore', 'pipe', 'pipe']});
  let stderr = '', exited = null;
  child.stderr.on('data', d => stderr += d);
  child.on('exit', code => exited = code);
  t.after(() => child.kill());
  const port = await new Promise((resolve, reject) => {
    child.stdout.once('data', d => resolve(Number(String(d).trim())));
    child.once('exit', () => reject(Error('server exited: ' + stderr)));
  });
  return {url: 'http://127.0.0.1:' + port, port, alive: () => exited === null, stderr: () => stderr};
}

test('Leaving during transcription cancels the request to whisper and keeps the server up', async t => {
  let whisperCancelled, answered = false;
  const cancelled = new Promise(resolve => whisperCancelled = resolve);
  const slow = await listen(t, http.createServer(async (req, res) => {
    for await (const chunk of req) void chunk;
    res.on('close', () => { if (!res.writableFinished) whisperCancelled(); });
    setTimeout(() => { answered = true; res.end(JSON.stringify({text: 'too late'})); }, 3000).unref();
  }));
  const server = await serverProcess(t, {AIDEAL_WHISPER: slow + '/inference'});
  const browser = new AbortController();
  const upload = fetch(server.url + '/transcribe', {method: 'POST', headers: {'Content-Type': 'audio/wav'},
    body: wav(tone(1)), signal: browser.signal}).catch(error => error);
  await new Promise(resolve => setTimeout(resolve, 300));
  browser.abort();
  assert.equal((await upload).name, 'AbortError');
  await Promise.race([cancelled, new Promise((_, reject) => setTimeout(() => reject(Error('whisper request kept running')), 2000))]);
  assert.equal(answered, false);
  assert(server.alive(), 'server exited: ' + server.stderr());
  assert.equal((await fetch(server.url + '/speech')).status, 200);
});
