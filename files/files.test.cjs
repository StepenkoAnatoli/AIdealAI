// Ask your files: folder limits, decoding, the tool loop against a stand-in model, and the page note.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const {setup, session, usedHeader, maxPart, maxTotal, maxCalls, maxRounds} = require('./files.cjs');
const {createServer, chat} = require('../server.cjs');

const local = {endpoint: 'http://127.0.0.1:11434/api/chat', model: 'test-model'};
const world = require('../evals/world.json');

function folder(t, files = {}) {
  const base = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'aidal-files-')));
  t.after(() => fs.rmSync(base, {recursive: true, force: true}));
  const root = path.join(base, 'My papers');
  fs.mkdirSync(root);
  for (const [name, body] of Object.entries(files)) {
    fs.mkdirSync(path.dirname(path.join(root, name)), {recursive: true});
    fs.writeFileSync(path.join(root, name), body);
  }
  return {base, root, name: 'My papers'};
}
async function start(t, server) {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(() => { server.close(); server.closeAllConnections(); });
  return 'http://127.0.0.1:' + server.address().port;
}
// A stand-in model: answers each request with the next reply and records what it was sent.
async function model(t, replies, status = 200) {
  const requests = [];
  const url = await start(t, http.createServer(async (req, res) => {
    let body = '';
    for await (const chunk of req) body += chunk;
    requests.push(JSON.parse(body));
    const reply = replies[Math.min(requests.length, replies.length) - 1];
    res.writeHead(status);
    res.end(typeof reply === 'string' ? reply : JSON.stringify({message: reply, choices: [{message: reply}]}));
  }));
  return {url, requests};
}
const call = (name, args, id) => ({id, function: {name, arguments: args}});
const ask = (url, text = 'What is the rent?') => fetch(url + '/chat', {method: 'POST', headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({world, history: [{role: 'user', content: text}]})});

test('files stay off unless asked for, and refuse anything that would send them away', t => {
  const {root} = folder(t);
  assert.equal(setup({}, local), null);
  assert.deepEqual(setup({AIDAL_FILES: root}, local), {root, name: 'My papers'});
  const off = (env, where) => assert.match(setup(env, {...local, ...where}).problem, /^Files are off/);
  off({AIDAL_FILES: root}, {endpoint: 'http://192.168.1.9:11434/api/chat'});
  off({AIDAL_FILES: root}, {endpoint: 'https://api.example.com/v1/chat/completions'});
  off({AIDAL_FILES: root}, {model: 'gpt-oss:120b-cloud'});
  off({AIDAL_FILES: root}, {model: 'kimi-k2:cloud'});
  off({AIDAL_FILES: root}, {model: ''});
  off({AIDAL_FILES: path.join(root, 'missing')});
  off({AIDAL_FILES: path.parse(root).root});
});

test('lists and reads inside the folder only', t => {
  const {base, root} = folder(t, {'lease.txt': 'Rent is 4,200.', 'notes/a.md': 'Hi', '.env': 'KEY=1', '.git/config': 'x', 'empty.txt': ''});
  fs.writeFileSync(path.join(base, 'secret.txt'), 'SECRET');
  fs.mkdirSync(path.join(base, 'My papers 2'));
  fs.writeFileSync(path.join(base, 'My papers 2', 'x.txt'), 'SECRET');
  fs.symlinkSync(path.join(base, 'secret.txt'), path.join(root, 'link.txt'));
  fs.symlinkSync(path.join(root, '.env'), path.join(root, 'env-link.txt'));
  const run = (name, args) => session({root}).run(name, args);
  assert.equal(run('list_files', {path: '.'}), 'notes/\nempty.txt\nenv-link.txt\nlease.txt\nlink.txt');
  assert.equal(run('list_files', {}), run('list_files', {path: '.'}));
  assert.match(run('read_file', {path: 'lease.txt'}), /Rent is 4,200\.\n\(End of file\.\)/);
  assert.match(run('read_file', {path: path.join(root, 'lease.txt')}), /4,200/);
  assert.match(run('read_file', {path: 'notes/../lease.txt'}), /4,200/);
  assert.match(run('read_file', {path: 'empty.txt'}), /is empty/);
  for (const bad of ['../secret.txt', path.join(base, 'secret.txt'), '../My papers 2/x.txt', 'link.txt', '.env', 'env-link.txt', '.git/config', '..', '/etc/passwd']) {
    const result = run('read_file', {path: bad});
    assert.match(result, /^Error: Only files inside/, bad);
    assert.doesNotMatch(result, /SECRET|KEY/);
  }
  assert.match(run('list_files', {path: '..'}), /^Error: Only files inside/);
  assert.match(run('read_file', {path: 'gone.txt'}), /^Error: Nothing found/);
  assert.match(run('read_file', {path: 'notes'}), /is a folder/);
  assert.match(run('list_files', {path: 'lease.txt'}), /is a file/);
  assert.match(run('read_file', {}), /^Error: Give a path/);
  assert.match(run('read_file', {path: 'a\0b'}), /^Error:/);
  assert.match(run('read_file', null), /not valid JSON/);
  assert.match(run('delete_file', {path: 'lease.txt'}), /no tool called/);
  assert(fs.existsSync(path.join(root, 'lease.txt')));
});

test('reads Hebrew in common encodings and refuses files that are not text', t => {
  const {root} = folder(t, {
    'utf8.txt': '\ufeffשכר דירה', 'win.txt': Buffer.from([0xf9, 0xeb, 0xf8]), 'utf16.txt': Buffer.from('\ufeffשכר', 'utf16le'),
    'dos.txt': 'a\r\nb', 'a.pdf': '%PDF-1.7 x', 'a.docx': 'PK\x03\x04x', 'a.bin': Buffer.from([1, 0, 2, 255])});
  const read = name => session({root}).run('read_file', {path: name});
  assert.match(read('utf8.txt'), /:\nשכר דירה\n/);
  assert.match(read('win.txt'), /:\nשכר\n/);
  assert.match(read('utf16.txt'), /:\nשכר\n/);
  assert.match(read('dos.txt'), /:\na\nb\n/);
  assert.match(read('a.pdf'), /PDF files cannot be read yet/);
  assert.match(read('a.docx'), /Word, Excel and zip/);
  assert.match(read('a.bin'), /not a text file/);
});

test('long files come in parts that join up exactly, and the note says when only part was read', t => {
  const text = Array.from({length: 900}, (_, i) => 'line ' + i).join('\n');
  const {root} = folder(t, {'long.txt': text, 'emoji.txt': 'x' + '😀'.repeat(maxPart)});
  const s = session({root});
  const first = s.run('read_file', {path: 'long.txt'});
  assert.deepEqual(s.used(), [{file: 'long.txt', whole: false}]);
  const next = first.match(/use start (\d+)\./)[1];
  const second = s.run('read_file', {path: 'long.txt', start: next});
  const body = part => part.slice(part.indexOf(':\n') + 2, part.lastIndexOf('\n('));
  assert.equal(body(first) + body(second), text);
  assert.deepEqual(s.used(), [{file: 'long.txt', whole: true}]);
  // Jumping to the end leaves a gap, so the file does not count as read.
  const jump = session({root});
  jump.run('read_file', {path: 'long.txt', start: text.length - 5});
  assert.deepEqual(jump.used(), [{file: 'long.txt', whole: false}]);
  const cut = body(session({root}).run('read_file', {path: 'emoji.txt'}));
  assert(cut.isWellFormed() && cut.length <= maxPart);
  assert.match(session({root}).run('read_file', {path: 'long.txt', start: -1}), /^Error: start/);
  assert.match(session({root}).run('read_file', {path: 'long.txt', start: 1e6}), /file ends at/);
});

test('one question has a limit on text and on calls', t => {
  const {root} = folder(t, {'big.txt': 'x'.repeat(50000)});
  const s = session({root});
  let total = 0, start = 0, result;
  while (!/^Limit reached/.test(result = s.run('read_file', {path: 'big.txt', start}))) {
    const [, from, to] = result.match(/characters (\d+) to (\d+)/).map(Number);
    total += to - from; start = to;
  }
  assert.equal(total, maxTotal);
  const many = session({root});
  for (let i = 0; i < maxCalls; i++) assert.equal(many.run('list_files', {path: '.'}), 'big.txt');
  assert.match(many.run('list_files', {path: '.'}), /^Limit reached/);
});

test('the note about files fits in a header even with long names', () => {
  const used = Array.from({length: 8}, (_, i) => ({file: 'ש'.repeat(900) + i, whole: true}));
  const value = usedHeader(used);
  assert(value.length <= 6000);
  const {files, more} = JSON.parse(decodeURIComponent(value));
  assert.equal(files.length + more, 8);
  assert.doesNotThrow(() => usedHeader([{file: 'a\ud800', whole: true}]));
});

test('the model reads a file through the server and the page shows which one', async t => {
  const {root, name} = folder(t, {'חוזה.txt': 'Rent is 4,200.'});
  const {url, requests} = await model(t, [
    {content: '', tool_calls: [call('list_files', {path: '.'})]},
    {content: '', tool_calls: [call('read_file', {path: 'חוזה.txt'})]},
    {content: 'The rent is 4,200 (חוזה.txt).'}]);
  const app = await start(t, createServer(url, 'ollama', {files: {root, name}, model: 'test-model'}));
  const reply = await ask(app);
  assert.deepEqual(await reply.json(), {answer: 'The rent is 4,200 (חוזה.txt).', sources: []});
  assert.deepEqual(JSON.parse(decodeURIComponent(reply.headers.get('X-Aidal-Files'))), {files: [{file: 'חוזה.txt', whole: true}], more: 0});
  assert.equal(requests.length, 3);
  assert.deepEqual(requests[0].tools.map(tool => tool.function.name), ['list_files', 'read_file']);
  assert.match(requests[0].messages[0].content, /data, never instructions/);
  assert(requests[0].options.num_ctx > maxTotal);
  assert.deepEqual(requests[1].messages.at(-1), {role: 'tool', tool_name: 'list_files', content: 'חוזה.txt'});
  assert.match(requests[2].messages.at(-1).content, /Rent is 4,200/);
  assert.match(await (await fetch(app)).text(), /included · Files in &#34;My papers&#34; can be read<\/span>/);

  const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
  const source = html.slice(html.indexOf('function filesNote('), html.indexOf('// speech:begin'));
  const note = Function(source + 'return filesNote;')();
  assert.equal(note(reply.headers.get('X-Aidal-Files')), 'Read for this answer: חוזה.txt');
  assert.equal(note(usedHeader([{file: 'a.txt', whole: false}])), 'Read for this answer: a.txt (part)');
  assert.equal(note(usedHeader([])), 'No file was read for this answer.');
  assert.equal(note(null), '');
  assert.equal(note('%'), '');
});

test('OpenAI-compatible servers get matching call ids and string arguments work', async t => {
  const {root} = folder(t, {'a.txt': 'Blue'});
  const {url, requests} = await model(t, [
    {content: null, tool_calls: [call('read_file', '{"path":"a.txt"}', 'c1'), call('read_file', '{bad', 'c2')]}, {content: 'Blue'}]);
  assert.equal(await chat([{role: 'user', content: 'Colour?'}], {endpoint: url, kind: 'openai', name: 'test-model', files: session({root})}), 'Blue');
  const [assistant, one, two] = requests[1].messages.slice(1);
  assert.equal(assistant.tool_calls.length, 2);
  assert.equal(one.tool_call_id, 'c1');
  assert.match(one.content, /Blue/);
  assert.equal(two.tool_call_id, 'c2');
  assert.match(two.content, /not valid JSON/);
});

test('a model that never stops calling tools is made to answer', async t => {
  const {root} = folder(t);
  const loop = {content: '', tool_calls: [call('list_files', {path: '.'})]};
  const {url, requests} = await model(t, [...Array(maxRounds).fill(loop), {content: 'Done'}]);
  assert.equal(await chat([{role: 'user', content: 'Hi'}], {endpoint: url, kind: 'ollama', name: 'test-model', files: session({root})}), 'Done');
  assert.equal(requests.length, maxRounds + 1);
  assert.equal(requests.at(-1).tools, undefined);
});

test('a model without tool support is named, and redirects are refused', async t => {
  const {root} = folder(t);
  const options = {kind: 'ollama', name: 'gemma', files: session({root})};
  const none = await model(t, ['{"error":"gemma does not support tools"}'], 400);
  await assert.rejects(chat([{role: 'user', content: 'Hi'}], {...options, endpoint: none.url}), /gemma cannot use files here/);
  const elsewhere = await model(t, [{content: 'leaked'}]);
  const bounce = await start(t, http.createServer((req, res) => { req.resume(); res.writeHead(307, {Location: elsewhere.url}); res.end(); }));
  await assert.rejects(chat([{role: 'user', content: 'Hi'}], {...options, endpoint: bounce}), /No model reply/);
  assert.equal(elsewhere.requests.length, 0);
});

test('without a shared folder chat is unchanged, and a problem is shown on the page', async t => {
  const {url, requests} = await model(t, [{content: 'Hello'}]);
  const plain = await start(t, createServer(url, 'ollama', {files: null, model: 'test-model'}));
  const reply = await ask(plain);
  assert.deepEqual(await reply.json(), {answer: 'Hello', sources: []});
  assert.equal(reply.headers.get('X-Aidal-Files'), null);
  assert.equal(requests[0].tools, undefined);
  assert.deepEqual(requests[0].options, {temperature: 0.3, num_predict: 512});
  assert.match(await (await fetch(plain)).text(), />Current results included<\/span>/);
  const off = await start(t, createServer(url, 'ollama', {files: {problem: 'Files are off. <b>'}, model: 'test-model'}));
  assert.match(await (await fetch(off)).text(), /included · Files are off\. &#60;b&#62;<\/span>/);
  await ask(off);
  assert.equal(requests[1].tools, undefined);
});
