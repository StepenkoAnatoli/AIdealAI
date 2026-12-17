// Keep the phone's quick answers in sync with the full dashboard at build time.
const {writeFileSync} = require('node:fs');
const {answerQuestion, questionTopic} = require('../world/questions.js');
const model = require('../world/questions.json');
const scenario = require('../world/reach.json').later.find(s => s.budget===.2 && s.threshold===1);
const index = scenario.methods.findIndex(m => m.name==='20% reserve');
const prompts = {
  found:'What was found?', missed:'What did we miss?', false:'How many false alarms?',
  coverage:'Who was left out?', change:'What changed?', unknown:'Unknown outcomes?',
  method:'How does the model work?', limits:'Can I trust this?'
};
const years = ['', ...scenario.years.map(y => String(y.year))];
const answers = model.labels.map(label => {
  const prompt = prompts[label];
  if (!prompt || questionTopic(model, prompt)!==label) throw Error('Check question for '+label);
  return years.map(year => answerQuestion(model, scenario, index, prompt+' '+year));
});
function array(rows) {
  return '{'+rows.map(v => Array.isArray(v) ? array(v) : JSON.stringify(v)).join(',')+'}';
}
writeFileSync(process.argv[2], `package io.github.stepenkoanatoli.aidealai;
final class Model {
    static final String[] words = ${array(model.words)};
    static final double[] bias = ${array(model.bias)};
    static final double[][] weights = ${array(model.weights)};
    static final String[] years = ${array(years)};
    static final String[][] answers = ${array(answers)};
}
`);
