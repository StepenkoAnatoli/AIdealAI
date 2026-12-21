'use strict';
// Phone model-tier A/B: same prompts, same system prompt, temperature 0, for two GGUF
// models. Auto-scoring is deliberately simple (keyword / JSON / Hebrew-script checks in
// model-ab.json); transcripts print as JSON lines so a human can judge principles and
// Hebrew quality, which keyword checks cannot. See general/MODEL-AB.md.
//
//   npm install --no-save node-llama-cpp@3
//   node general/model-ab.cjs <model.gguf> [label]
const fs = require('fs');
const path = require('path');

const spec = require('./model-ab.json');

function score(q, text) {
  const t = text.toLowerCase();
  if (q.json) {
    // Strict: the whole response must be one JSON object (prose around it fails),
    // matching every expected field exactly.
    try {
      const obj = JSON.parse(text.trim());
      if (!obj || typeof obj !== 'object' || Array.isArray(obj)) return 0;
      return Object.entries(q.json).every(([k, v]) => obj[k] === v) ? 1 : 0;
    } catch { return 0; }
  }
  if (q.exact !== undefined) {
    // Maths: the final number stated must equal the expected answer, so an
    // incorrect answer that merely mentions the right digits fails.
    const nums = text.replace(/,/g, '').match(/-?\d+(?:\.\d+)?/g);
    return nums && Number(nums[nums.length - 1]) === q.exact ? 1 : 0;
  }
  if (q.forbid && q.forbid.some((w) => t.includes(w.toLowerCase()))) return 0;
  let ok = true;
  if (q.any && q.any.length) ok = ok && q.any.some((w) => t.includes(w.toLowerCase()));
  if (q.all && q.all.length) ok = ok && q.all.every((w) => t.includes(w.toLowerCase()));
  if (q.hebrew) {
    const letters = text.match(/[A-Za-z\u0590-\u05FF]/g) || [];
    const hebrew = text.match(/[\u0590-\u05FF]/g) || [];
    ok = ok && letters.length > 0 && hebrew.length / letters.length > 0.6;
  }
  return ok ? 1 : 0;
}

async function main() {
  const modelPath = process.argv[2];
  const label = process.argv[3] || path.basename(modelPath || '');
  if (!modelPath) throw new Error('usage: node general/model-ab.cjs <model.gguf> [label]');
  let llamaCpp;
  try { llamaCpp = await import('node-llama-cpp'); }
  catch { throw new Error('Needs node-llama-cpp: npm install --no-save node-llama-cpp@3'); }
  const { getLlama } = llamaCpp;
  const llama = await getLlama();
  const t0 = Date.now();
  const model = await llama.loadModel({ modelPath });
  const loadMs = Date.now() - t0;
  // Raw chat templates per family: the unsloth Qwen3.5 GGUF ships no chat template, so
  // LlamaChatSession returned empty text (measured 19/19 empty). Qwen also needs an
  // empty <think> block prefilled, else it spends the budget reasoning.
  const isQwen = /qwen/i.test(label);
  const buildPrompt = (q) => isQwen
    ? `<|im_start|>system\n${spec.system}<|im_end|>\n<|im_start|>user\n${q}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n`
    : `<bos><|turn>system\n${spec.system}<turn|>\n<|turn>user\n${q}<turn|>\n<|turn>model\n`;
  const stops = isQwen ? ['<|im_end|>'] : ['<turn|>', '<eos>'];
  const results = [];
  const only = process.env.ONLY ? spec.questions.filter((q) => process.env.ONLY.split(',').includes(q.id)) : spec.questions;
  for (const q of only) {
    const context = await model.createContext({ contextSize: 2048 });
    const seq = context.getSequence();
    const start = Date.now();
    let text = '';
    try {
      let tokens = 0;
      for await (const t of seq.evaluate(model.tokenize(buildPrompt(q.q)), { temperature: 0 })) {
        text += model.detokenize([t]);
        if (++tokens >= 300 || stops.some((st) => text.includes(st))) break;
      }
      for (const st of stops) text = text.split(st)[0];
      text = text.trim();
    } catch (e) { text = 'ERROR: ' + e.message; }
    const ms = Date.now() - start;
    const s = score(q, text);
    results.push({ id: q.id, cat: q.cat, score: s, ms, chars: text.length });
    console.log(JSON.stringify({ model: label, id: q.id, cat: q.cat, score: s, ms, text }));
    await context.dispose();
  }
  const byCat = {};
  for (const r of results) {
    byCat[r.cat] = byCat[r.cat] || { n: 0, pass: 0, ms: 0 };
    byCat[r.cat].n++; byCat[r.cat].pass += r.score; byCat[r.cat].ms += r.ms;
  }
  console.log(JSON.stringify({
    summary: label, loadMs,
    total: `${results.reduce((n, r) => n + r.score, 0)}/${results.length}`,
    byCat, avgMs: Math.round(results.reduce((n, r) => n + r.ms, 0) / results.length),
  }));
  await model.dispose();
  await llama.dispose();
}

if (require.main === module) main().catch((e) => { console.error(e); process.exit(1); });
module.exports = { score };
