// Fixed simulation facts sent before the current world JSON.
// The built-in server instruction and a compiled agent profile both need them:
// the profile replaces the built-in instruction, but its rules still talk about
// the experiment, and the model has to know what the data counts mean.
const worldBrief = 'Your experiment is fictional. Each village has 100 residents for 60 days. Valley starts poorer and has drought on days 21–40. Each person needs one meal a day. Standard donors keep one spare locally. Pool and Shared buffer rules allow the last spare locally. Shared buffer retains 26 meals per exporting village until day 60. Pool keep 1 or 4 reserves that number per exporter. The model compares protected pools with standard Across villages and rejects predicted increases in either village. Predictions can be wrong. Cross-village sharing follows local sharing and can lose shipments. Sharing is automatic. Counts are missed meals, not people. You cannot change settings or act outside chat.';
const dataRule = 'Use current data for numbers. Distinguish measured results from guesses. Never claim real-world proof. Do not invent experiments.';
// Appended after a system prompt, immediately before JSON.stringify(world).
const worldContext = `\n## Simulation world\n${worldBrief}\n${dataRule} Current simulation JSON follows:\n`;

module.exports = {worldBrief, dataRule, worldContext};
