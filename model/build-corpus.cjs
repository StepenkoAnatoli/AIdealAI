'use strict';
// Build the training corpus for AIdealAI's own model (model/train.py) from material
// this repo already has rights to use: the offline knowledge library passages
// (licences recorded in knowledge/sources.json) plus hand-written principles
// dialogues below. No proprietary-teacher output, no scraped text.
// Output: model/build/corpus.txt (gitignored; regenerate any time).
const fs = require('fs');
const path = require('path');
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
];

const rows = loadCorpus();
const parts = rows.map((r) => passageText(r));
// Repeat the small dialogue set so the tiny model actually learns the format;
// the library text dominates by volume.
for (let i = 0; i < 40; i++) {
  for (const [q, a] of dialogues) parts.push(`User: ${q}\nAidal: ${a}`);
}
// Shuffle (seeded) so train/val splits see the same distribution; dialogues were
// appended last and otherwise land entirely in validation.
let seed = 7;
const rand = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
for (let i = parts.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [parts[i], parts[j]] = [parts[j], parts[i]]; }
const instruction = path.join(__dirname, 'build', 'instruction.txt');
if (fs.existsSync(instruction)) {
  const extra = fs.readFileSync(instruction, 'utf8').split(/\n\n+/).filter(Boolean);
  parts.push(...extra);
  console.log(`instruction pairs: ${extra.length}`);
}
const fineweb = path.join(__dirname, 'build', 'fineweb.txt');
if (fs.existsSync(fineweb)) {
  const docs = fs.readFileSync(fineweb, 'utf8').split(/\n\n+/).filter(Boolean);
  parts.push(...docs);
  console.log(`fineweb-edu docs: ${docs.length}`);
}
const dir = path.join(__dirname, 'build');
fs.mkdirSync(dir, { recursive: true });
const file = path.join(dir, 'corpus.txt');
fs.writeFileSync(file, parts.join('\n\n'));
console.log(`corpus: ${rows.length} passages, ${fs.statSync(file).size} bytes -> ${file}`);
