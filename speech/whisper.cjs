// Offline voice input. The chat page records a short WAV and the local server passes it
// to whisper.cpp's whisper-server on this computer. Nothing is saved and nothing leaves
// the machine. whisper.cpp and the Whisper models are MIT licensed.
const defaultEndpoint = 'http://127.0.0.1:8178/inference';
// 16 kHz mono 16-bit audio is 32,000 bytes a second, so 4 MB is a little over two minutes.
const maxBytes = 4 * 1024 * 1024;
const minDataBytes = 8000; // a quarter of a second
const startHint = 'Start whisper.cpp with: whisper-server --port 8178 -l auto -m models/ggml-base.bin';

// Return null for a 16 kHz mono 16-bit PCM WAV with audio in it, or a message saying what is wrong.
function checkWav(buf) {
  if (!Buffer.isBuffer(buf) || buf.length < 44 ||
      buf.toString('latin1', 0, 4) !== 'RIFF' || buf.toString('latin1', 8, 12) !== 'WAVE')
    return 'Expected a WAV recording';
  let format = null, dataBytes = 0;
  for (let at = 12; at + 8 <= buf.length;) {
    const id = buf.toString('latin1', at, at + 4), size = buf.readUInt32LE(at + 4);
    if (id === 'fmt ' && size >= 16 && at + 24 <= buf.length)
      format = {code: buf.readUInt16LE(at + 8), channels: buf.readUInt16LE(at + 10),
        rate: buf.readUInt32LE(at + 12), bits: buf.readUInt16LE(at + 22)};
    if (id === 'data') dataBytes = Math.min(size, buf.length - at - 8);
    at += 8 + size + (size % 2);
  }
  if (!format || format.code !== 1 || format.channels !== 1 || format.rate !== 16000 || format.bits !== 16)
    return 'Expected 16 kHz mono 16-bit audio';
  if (dataBytes < minDataBytes) return 'Recording too short. Hold the microphone button a little longer.';
  return null;
}

// Whisper sometimes writes markers such as [BLANK_AUDIO] or (music) for silence. Drop them so
// silence never turns into a message.
function clean(text) {
  return String(text || '').replace(/\[[^\]]*\]|\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();
}

// Recordings stay on this computer unless the person opts in with AIDEAL_WHISPER_REMOTE=1.
// Only loopback addresses count as local; names other than localhost are refused because they
// could resolve anywhere.
function isLocal(endpoint) {
  let url;
  try { url = new URL(endpoint); } catch { return false; }
  if (url.protocol !== 'http:' && url.protocol !== 'https:') return false;
  const host = url.hostname.replace(/^\[|\]$/g, '').toLowerCase();
  return host === 'localhost' || host === '::1' || /^127\.\d{1,3}\.\d{1,3}\.\d{1,3}$/.test(host);
}
// Decide where a recording may go. Returns {endpoint, remote} or throws a safe message.
function destination(env = process.env) {
  const endpoint = env.AIDEAL_WHISPER || defaultEndpoint;
  if (isLocal(endpoint)) return {endpoint, remote: false};
  if (env.AIDEAL_WHISPER_REMOTE === '1') {
    try { new URL(endpoint); } catch { throw Object.assign(Error('AIDEAL_WHISPER is not a valid address'), {status: 503}); }
    return {endpoint, remote: true};
  }
  throw Object.assign(Error('Speech stays on this computer, so AIDEAL_WHISPER must be a 127.0.0.1 or localhost address. ' +
    'To send recordings to another machine on purpose, also set AIDEAL_WHISPER_REMOTE=1.'), {status: 503});
}
let warned = false;

// What the page may know before it records: whether speech is set up correctly and whether a
// recording would leave this computer, with the host it would go to.
function capability(env = process.env) {
  try {
    const {endpoint, remote} = destination(env);
    return {ready: true, remote, host: new URL(endpoint).host};
  } catch (error) {
    return {ready: false, remote: false, message: error.message};
  }
}

// Send one recording to whisper-server and return the words it heard. Errors carry a message
// that is safe to show the person. Redirects are refused, so a local server cannot pass the
// recording on to somewhere else.
async function transcribe(wav, {endpoint, language = 'auto', timeout = 120000, signal} = {}) {
  if (!endpoint) endpoint = destination().endpoint;
  const problem = checkWav(wav);
  if (problem) throw Object.assign(Error(problem), {status: 415});
  const form = new FormData();
  form.append('file', new Blob([wav], {type: 'audio/wav'}), 'speech.wav');
  form.append('response_format', 'json');
  form.append('temperature', '0.0');
  form.append('language', language);
  let reply;
  try {
    const timer = AbortSignal.timeout(timeout);
    reply = await fetch(endpoint, {method: 'POST', body: form, redirect: 'error',
      signal: signal ? AbortSignal.any([signal, timer]) : timer});
  } catch (error) {
    if (signal?.aborted) throw Object.assign(Error('The browser cancelled the recording.'), {status: 499, cancelled: true});
    if (/redirect/i.test(String(error?.message) + String(error?.cause?.message)))
      throw Object.assign(Error('The speech server at ' + endpoint + ' tried to redirect the recording somewhere else, so AIdealAI stopped. Nothing was transcribed.'), {status: 503});
    reply = null;
  }
  if (!reply || !reply.ok) throw Object.assign(Error('No speech server at ' + endpoint + '. ' + startHint), {status: 503});
  let text;
  try { text = clean((await reply.json()).text); }
  catch { throw Object.assign(Error('The speech server sent an unreadable answer. ' + startHint), {status: 503}); }
  if (!text) throw Object.assign(Error('No speech heard. Try again closer to the microphone.'), {status: 422});
  return text;
}

// Route handler for POST /transcribe?lang=xx. The caller has already checked host and origin.
async function handle(req, send, res) {
  // When the browser goes away during transcription (Clear cancels the upload), cancel the
  // request to whisper-server too, so it stops working on a recording nobody wants.
  const gone = new AbortController();
  const leave = () => { if (!res?.writableFinished) gone.abort(); };
  res?.once('close', leave);
  if (req.headers['content-type'] !== 'audio/wav') return send(415, 'Expected audio/wav');
  const lang = new URL(req.url, 'http://local').searchParams.get('lang') || 'auto';
  if (!/^(auto|[a-z]{2,3})$/.test(lang)) return send(400, 'Unknown language');
  const chunks = [];
  let size = 0;
  // Clear can interrupt the HTTP body while the microphone upload is in progress.
  try {
    for await (const chunk of req) {
      size += chunk.length;
      if (size > maxBytes) return send(413, 'Recording too long. Keep it under two minutes.');
      chunks.push(chunk);
    }
  } catch {
    if (!req.destroyed && !req.socket.destroyed) send(400, 'Recording interrupted.');
    return;
  }
  if (!req.complete || req.socket.destroyed) return;
  try {
    const {endpoint, remote} = destination();
    if (remote && !warned) {
      warned = true;
      console.warn('AIdealAI: AIDEAL_WHISPER_REMOTE=1, so recordings go to ' + endpoint + ', outside this computer.');
    }
    const text = await transcribe(Buffer.concat(chunks), {endpoint, language: lang, signal: gone.signal});
    if (!gone.signal.aborted) send(200, text, 'text/plain', remote ? {'X-AIdeal-Speech': 'remote'} : {});
  } catch (error) {
    if (!gone.signal.aborted) send(error.status || 503, error.message);
  } finally {
    res?.off('close', leave);
  }
}

module.exports = {transcribe, handle, capability, checkWav, clean, isLocal, destination, maxBytes, defaultEndpoint};
