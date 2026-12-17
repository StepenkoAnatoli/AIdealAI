const test = require('node:test');
const assert = require('node:assert/strict');
const {questionTopic, answerQuestion, explainPlan} = require('./questions.js');
const model = require('./questions.json');
const {later} = require('./reach.json');

// Curated regression prompts. Some were used during development.
const tests={
found:['How many events did it catch?', 'How many rises came true?', 'What is the count of correct predictions?', 'Were any events detected in 2022?'],
missed:['How many did it overlook?', 'List the missed rises', 'How many false negatives were there?', 'What did the model miss in 2023?'],
false:['How many alerts were wrong?', 'Which warnings were false positives?', 'Are there false alarms in 2021?', 'Were some predictions incorrect?'],
unknown:['Are any flags unverified?', 'How many records have unknown outcomes?', 'What remains unconfirmed?', 'Were any outcomes unresolved?'],
coverage:['How many lack history?', 'What about missing records?', 'Who is excluded from the analysis?', 'What is the coverage gap?'],
change:['Did the results improve?', 'Is this better?', 'Compare with the original model', 'What is different from the baseline?'],
limits:['Can I trust the results?', 'Is this reliable?', 'Are the gains guaranteed?', 'What are the limits here?'],
method:['What algorithm is used?', 'Tell me how it works', 'How does this approach work?', 'Which inputs does this method require?'],
unsupported:['Will it rain?', 'Tell a joke', 'Write a script', 'Should I move to Spain?', 'What is the world population?', 'Help solve hunger','Translate to French','What causes famine?']};

test('Offline classifier recognizes short questions and declines unrelated ones', () => {
  for (const [label, samples] of Object.entries(tests)) {
    for (const q of samples) {
      assert.equal(questionTopic(model, q) || 'unsupported', label, q);
    }
  }
});

test('All 81 comparisons use the selected records and no unsupported years', () => {
  for (const s of later) {
    s.methods.forEach((m, i) => {
      const ask = q => answerQuestion(model, s, i, q);
      assert.ok(ask('What was found?').includes(m.caught + ' of ' + s.events));
      assert.ok(ask('How many false alarms?').includes(m.false + ' false alarms'));
      assert.ok(ask('What did we miss?').includes((s.events-m.caught) + ' of ' + s.events));
      assert.ok(ask('Who was left out?').includes(m.moved + ' reviews'));
      assert.ok(ask('What changed?').includes('method found ' + m.caught));
      assert.equal(ask('How does the model work?'), explainPlan(m.name));
      assert.match(ask('Show me results from 2030'), /Use the controls/);
      assert.match(ask('What did we miss in 2021 and 2024?'), /Use the controls/);
      assert.match(ask('How do I bake a cake?'), /Try asking/);
      for (const y of s.years) {
        assert.ok(ask('What was found in '+y.year+'?').includes(y.caught[i]+' of '+y.events));
        assert.ok(ask('Unknown outcomes for '+y.year+'?').includes(y.unknown[i]+' of '+y.flags));
      }
    });
  }
});
