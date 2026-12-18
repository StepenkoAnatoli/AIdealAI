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
