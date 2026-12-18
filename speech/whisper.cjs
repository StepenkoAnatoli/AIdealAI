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

// Send one recording to whisper-server and return the words it heard. Errors carry a message
// that is safe to show the person.
async function transcribe(wav, {endpoint = process.env.AIDEAL_WHISPER || defaultEndpoint,
    language = 'auto', timeout = 120000} = {}) {
  const problem = checkWav(wav);
  if (problem) throw Object.assign(Error(problem), {status: 415});
  const form = new FormData();
  form.append('file', new Blob([wav], {type: 'audio/wav'}), 'speech.wav');
  form.append('response_format', 'json');
  form.append('temperature', '0.0');
  form.append('language', language);
  let reply;
  try {
    reply = await fetch(endpoint, {method: 'POST', body: form, signal: AbortSignal.timeout(timeout)});
  } catch { reply = null; }
  if (!reply || !reply.ok) throw Object.assign(Error('No speech server at ' + endpoint + '. ' + startHint), {status: 503});
  let text;
  try { text = clean((await reply.json()).text); }
  catch { throw Object.assign(Error('The speech server sent an unreadable answer. ' + startHint), {status: 503}); }
  if (!text) throw Object.assign(Error('No speech heard. Try again closer to the microphone.'), {status: 422});
  return text;
}

// Route handler for POST /transcribe?lang=xx. The caller has already checked host and origin.
async function handle(req, send) {
  if (req.headers['content-type'] !== 'audio/wav') return send(415, 'Expected audio/wav');
  const lang = new URL(req.url, 'http://local').searchParams.get('lang') || 'auto';
  if (!/^(auto|[a-z]{2,3})$/.test(lang)) return send(400, 'Unknown language');
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > maxBytes) return send(413, 'Recording too long. Keep it under two minutes.');
    chunks.push(chunk);
  }
  try { send(200, await transcribe(Buffer.concat(chunks), {language: lang})); }
  catch (error) { send(error.status || 503, error.message); }
}

module.exports = {transcribe, handle, checkWav, clean, maxBytes, defaultEndpoint};
