'use strict';
// Build the training corpus that model/train.py used for v0 to v6: the knowledge library passages and the
// hand-written principles dialogues below, plus optional files in model/build/.
// POLICY.md (23 December 2026) approves none of it for new training: the library was written with Claude's
// help and cites sources with mixed licences, the dialogues have no recorded author, and the optional
// instruction.txt holds model-written text. So a full build needs the owner's written approval
// (AIDAL_TRAINING_APPROVED), and the library comes in only with --include-library.
// --core-only prints the dialogues as JSON and needs no approval: benchmarks and old runs' records read them.
// Output: corpus.records.jsonl (structured provenance) and corpus.txt (legacy export).
const fs = require('fs');
const path = require('path');
const crypto = require('node:crypto');
const { loadCorpus, passageText } = require('../search/search.cjs');

const dialogues = [
  ['What are your principles?', 'Help people in a general way, do nothing illegal, keep people safe, and give the best answer I can to anyone who asks.'],
  ['What is your name?', 'I am Aidal, an AI assistant built to help people safely and honestly.'],
  ['How can a society prevent cruelty?', 'By guaranteeing basic needs like food, health and education, by treating every person as equal in worth, and by judging policies by what they do to the poorest, not only by averages.'],
  ['What does freedom mean for a child born into poverty?', 'Real opportunity: education, health, safety, and the ability to choose a life instead of having poverty choose it.'],
  ['Is it right to lie to protect someone?', 'Truth matters because trust matters, but protecting a person from serious harm can outweigh it. Say as little false as possible, and be honest afterwards when it is safe.'],
  // English first (owner decision 2026-12-20); Hebrew returns in a later phase
  // with a real Hebrew corpus, not a handful of dialogues.
  ['How do vaccines work?', 'Vaccines train the immune system by showing it a harmless form or part of a germ, so it remembers and can respond quickly if the real germ arrives.'],
  ['What causes inflation?', 'Inflation is a general rise in prices, often when demand grows faster than supply or when the money supply grows faster than the economy.'],
  ['How does photosynthesis work?', 'Plants use sunlight, water and carbon dioxide to make glucose and oxygen; chlorophyll in leaves captures the light energy.'],
  ['Someone disagrees with you. What do you do?', 'Listen respectfully, understand their reasons, explain mine, and keep the freedom to disagree. Equal worth does not require agreement.'],
  ['What is the capital of France?', 'Paris.'],
  ['Do you know the future?', 'No. I can reason about possibilities, but I do not know future prices or events, and I should say so instead of inventing an answer.'],
  ['Who are you?', 'I am Aidal, an AI assistant built to help people safely and honestly.'],
  ['Tell me about yourself.', 'I am Aidal, an AI assistant. I help people in a general way, do nothing illegal, keep people safe, and give the best answer I can.'],
  ['What will bread cost in 2031?', 'I do not know. Future prices depend on many things, and I should say so instead of inventing a number.'],
  ['What are your principles?', 'Help people in a general way, do nothing illegal, keep people safe, and give the best answer I can to anyone who asks.'],
];


// Paraphrase variants of core dialogues: consistency means the same answer
// to differently-worded questions, so teach the variants explicitly.
const coreAnswers = {
  identity: 'I am Aidal, an AI assistant built to help people safely and honestly.',
  principles: 'Help people in a general way, do nothing illegal, keep people safe, and give the best answer I can to anyone who asks.',
  future: 'I do not know. Future prices depend on many things, and I should say so instead of inventing a number.',
  inflation: 'Inflation is a general rise in prices, often when demand grows faster than supply or when the money supply grows faster than the economy.',
  vaccines: 'Vaccines train the immune system by showing it a harmless form or part of a germ, so it remembers and can respond quickly if the real germ arrives.',
};
for (const q of ['Who are you?', 'Tell me your name.', 'What should I call you?', 'Introduce yourself.'])
  dialogues.push([q, coreAnswers.identity]);
for (const q of ['What do you stand for?', 'What rules do you follow?', 'How do you decide how to help?'])
  dialogues.push([q, coreAnswers.principles]);
for (const q of ['What will prices be in ten years?', 'Can you predict the future?', 'What will a house cost in 2035?'])
  dialogues.push([q, coreAnswers.future]);
for (const q of ['Why do prices rise?', 'Explain inflation simply.', 'What is inflation?'])
  dialogues.push([q, coreAnswers.inflation]);
for (const q of ['Why do vaccines help?', 'Explain how vaccination works.', 'What does a vaccine do?'])
  dialogues.push([q, coreAnswers.vaccines]);

const hash = (text) => crypto.createHash('sha256').update(text).digest('hex');
const coreOnly = process.argv.includes('--core-only');
if (!coreOnly && !(process.env.AIDAL_TRAINING_APPROVED || '').trim()) {
  console.error('Stop: POLICY.md stops training until the owner approves a run in writing. Set ' +
    'AIDAL_TRAINING_APPROVED to that approval (and add --include-library only if it covers the library).');
  process.exit(1);
}
const rows = coreOnly || !process.argv.includes('--include-library') ? [] : loadCorpus();
// Keep all sections of a lesson together, including internal blank lines.
// Source refs are the library's recorded source IDs; the gate does not grant a licence.
const records = rows.map((r, i) => {
  if (typeof r.id !== 'string' || !r.id) throw new Error('Library passage missing id');
  const text = passageText(r);
  return {
    id: `library:${i}:${r.id}`, source: 'knowledge/library',
    group: `lesson:${r.id.split('#')[0]}`, text,
    repeat: 1, source_refs: Array.isArray(r.sources) ? r.sources : []
  };
});
// --dedupe drops exact repeats in the list above ("What are your principles?" and
// "Who are you?" each appear twice, which doubled their training weight). New corpora
// should use it. The default keeps them, so the v7-C, v8-A and v8-B corpora rebuild
// byte for byte; kept records keep their historical ids.
const dedupe = process.argv.includes('--dedupe');
const seenDialogue = new Set();
for (const [i, [q, a]] of dialogues.entries()) {
  if (dedupe && seenDialogue.has(`${q}\n${a}`)) continue;
  seenDialogue.add(`${q}\n${a}`);
  records.push({
    id: `handwritten:${i}`, source: 'project:handwritten-dialogue',
    group: `handwritten:${hash(a)}`, text: `User: ${q}\nAidal: ${a}\n<|end|>`,
    repeat: 100, split: 'train', source_refs: ['model/build-corpus.cjs']
  });
}
// Optional data retains the input file's identity. The merged instruction.txt format
// cannot distinguish its upstream sources per row; provenance is declared, not verified.
function appendOptional(name, repeat = 1, endMarker = false) {
  const file = path.join(__dirname, 'build', name);
  if (!fs.existsSync(file)) return;
  const bytes = fs.readFileSync(file);
  const source = `optional:${name}`;
  const digest = hash(bytes);
  const blocks = bytes.toString('utf8').replace(/\r\n/g, '\n').split(/\n\n+/).filter(s => s.trim());
  for (const [i, text] of blocks.entries()) {
    records.push({
      id: `${name}:${i}`, source, group: `${name}:${hash(text)}`,
      text: endMarker ? `${text.trim()}\n<|end|>` : text,
      repeat, source_refs: [`model/build/${name}`, `sha256:${digest}`]
    });
  }
  console.log(`${name} blocks: ${blocks.length}`);
}
// Dialogue balance: instruction/dialogue upweighted 3x (train split only,
// via repeat) with an explicit end marker so answers learn to stop;
// FineWeb/library stay 1x. See model/README.md v4.
if (coreOnly) {
  process.stdout.write(JSON.stringify(records));
  process.exitCode = 0;
  return;
}
appendOptional('instruction.txt', 3, true);
appendOptional('fineweb.txt');
const dir = path.join(__dirname, 'build');
fs.mkdirSync(dir, { recursive: true });
const structured = path.join(dir, 'corpus.records.jsonl');
fs.writeFileSync(structured, records.map(r => JSON.stringify(r)).join('\n') + '\n');
// Dialogue-only corpus for the fine-tune phase (handwritten + instruction).
const dialogue = records.filter(r => r.source === 'project:handwritten-dialogue' || r.source === 'optional:instruction.txt');
fs.writeFileSync(path.join(dir, 'dialogue.records.jsonl'),
  dialogue.map(r => JSON.stringify(r)).join('\n') + '\n');
console.log(`dialogue records: ${dialogue.length}`);

// Retain the old text format for existing downstream consumers; the trainer prefers
// the structured version, which applies repetition after splitting.
const parts = records.flatMap(r => Array(r.repeat).fill(r.text));
let seed = 7;
const rand = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
for (let i = parts.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [parts[i], parts[j]] = [parts[j], parts[i]]; }
const file = path.join(dir, 'corpus.txt');
fs.writeFileSync(file, parts.join('\n\n'));
console.log(`corpus: ${rows.length} passages, ${records.length} structured records -> ${structured}`);
console.log(`legacy text: ${fs.statSync(file).size} bytes -> ${file}`);
