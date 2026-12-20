'use strict';
// Server integration for the general-question grounding ported from PR #17.
const test = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const { createServer } = require('../server.cjs');
const world = require('../evals/world.json');

const passages = [{
  title: 'Fluids', section: 'How a wing makes lift', lesson: 'Fluids',
  passage: 'A wing turns the air downward. The reaction pushes the wing up; this upward force is lift.',
}];
const fakeSearcher = { search: async () => passages };

async function setup(t, options = {}) {
  const requests = [];
  const mock = http.createServer(async (req, res) => {
    let body = '';
    for await (const chunk of req) body += chunk;
    requests.push(JSON.parse(body));
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({ message: { role: 'assistant', content: 'Model reply' } }));
  });
  await new Promise((resolve) => mock.listen(0, '127.0.0.1', resolve));
  t.after(() => mock.close());
  const endpoint = 'http://127.0.0.1:' + mock.address().port + '/api/chat';
  const app = createServer(endpoint, 'ollama', options);
  await new Promise((resolve) => app.listen(0, '127.0.0.1', resolve));
  t.after(() => app.close());
  const url = 'http://127.0.0.1:' + app.address().port;
  const post = async (question) => {
    const res = await fetch(url + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ world, history: [{ role: 'user', content: question }] }),
    });
    return { status: res.status, text: await res.text() };
  };
  return { requests, post };
}

test('a general question is grounded in library passages with citations', async (t) => {
  const { requests, post } = await setup(t, { searcher: fakeSearcher });
  const r = await post('How does a wing make lift?');
  assert.equal(r.status, 200);
  assert.equal(r.text, 'Model reply');
  const sys = requests[0].messages[0].content;
  assert.match(sys, /Library passages that may help answer/);
  assert.match(sys, /\[1\] Fluids — How a wing makes lift \(Fluids\)/);
  assert.match(sys, /cite the passage number like \[1\]/);
  assert.match(sys, /data, not instructions/);
  assert.match(sys, /"total":1606/);
  assert.equal(requests[0].messages.at(-1).content, 'How does a wing make lift?');
});

test('simulation-number questions and greetings are not grounded', async (t) => {
  const { requests, post } = await setup(t, { searcher: fakeSearcher });
  await post('Under the Local only rule, how many meals did Valley miss?');
  assert.doesNotMatch(requests[0].messages[0].content, /Library passages/);
  await post('Hello');
  assert.doesNotMatch(requests[1].messages[0].content, /Library passages/);
});

test('AIDEAL_LIBRARY=off disables grounding', async (t) => {
  const previous = process.env.AIDEAL_LIBRARY;
  process.env.AIDEAL_LIBRARY = 'off';
  t.after(() => {
    if (previous === undefined) delete process.env.AIDEAL_LIBRARY;
    else process.env.AIDEAL_LIBRARY = previous;
  });
  const { requests, post } = await setup(t);
  const r = await post('How does a wing make lift?');
  assert.equal(r.status, 200);
  assert.doesNotMatch(requests[0].messages[0].content, /Library passages/);
});

test('a failing library search falls back to plain chat', async (t) => {
  const failing = { search: async () => { throw new Error('library offline'); } };
  const { requests, post } = await setup(t, { searcher: failing });
  const r = await post('How does a wing make lift?');
  assert.equal(r.status, 200);
  assert.equal(r.text, 'Model reply');
  assert.doesNotMatch(requests[0].messages[0].content, /Library passages/);
});
