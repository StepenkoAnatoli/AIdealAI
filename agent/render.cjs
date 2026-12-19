// Compile agent/profile.json plus a role preset into a system prompt and runtime settings.
// The profile is the AI's own parameters; a preset is a set of overrides for one mode.
const fs = require('node:fs');
const path = require('node:path');

const HERE = __dirname;
const PROFILE_FILE = path.join(HERE, 'profile.json');
const PRESET_DIR = path.join(HERE, 'presets');

function readJSON(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function loadProfile(file = PROFILE_FILE) {
  return readJSON(file);
}

function listPresets(dir = PRESET_DIR) {
  return fs.readdirSync(dir)
    .filter(name => name.endsWith('.json'))
    .map(name => name.slice(0, -'.json'.length))
    .sort();
}

function loadPreset(id, dir = PRESET_DIR) {
  if (!/^[a-z0-9][a-z0-9-]*$/.test(String(id))) {
    throw new Error(`Preset names are lowercase words joined by dashes, got "${id}"`);
  }
  const file = path.join(dir, `${id}.json`);
  if (!fs.existsSync(file)) {
    throw new Error(`Unknown preset "${id}". Known presets: ${listPresets(dir).join(', ')}`);
  }
  return readJSON(file);
}

// "customer-support" -> "Customer support"
function title(text) {
  return String(text).replace(/[-_]/g, ' ').replace(/^./, c => c.toUpperCase());
}

function bandText(dial, value) {
  const band = dial.bands.find(entry => value <= entry.max);
  if (!band) {
    throw new Error(`Dial "${dial.id}" has no band covering ${value}; add one up to 10`);
  }
  return band.text;
}

// Every dial in rendering.dial_order gets a value: the preset's, or the profile's default.
function resolveDials(profile, preset) {
  const overrides = preset.dials || {};
  for (const id of Object.keys(overrides)) {
    if (!profile.dials[id]) throw new Error(`Preset "${preset.id}" sets unknown dial "${id}"`);
  }
  const dials = {};
  for (const id of profile.rendering.dial_order) {
    const dial = profile.dials[id];
    if (!dial) throw new Error(`"${id}" is in rendering.dial_order but has no dial definition`);
    const value = overrides[id] ?? dial.value;
    if (!Number.isInteger(value) || value < 0 || value > 10) {
      throw new Error(`Dial "${id}" must be an integer from 0 to 10, got ${JSON.stringify(value)}`);
    }
    dials[id] = value;
  }
  return dials;
}

function sortedValues(profile) {
  const values = profile.values.map((value, index) => ({...value, index}));
  if (!profile.rendering.values_sorted_by_weight) return values;
  return values.sort((a, b) => b.weight - a.weight || a.index - b.index);
}

function render(profile, preset = loadPreset('overall')) {
  if (!preset || typeof preset !== 'object' || !preset.id) {
    throw new Error('A preset object with an id is required');
  }
  const dials = resolveDials(profile, preset);
  const lines = [];
  const add = (...items) => lines.push(...items);

  add(`# ${profile.name} ${profile.version}`, '');
  add(`You are ${profile.name}, version ${profile.version} — ${profile.purpose}`, '');

  add('## What you are');
  add(`- Role: ${profile.identity.role}${profile.identity.powered_by ? `, powered by ${profile.identity.powered_by}` : ''}.`);
  if (profile.identity.inside) add(`- ${profile.identity.inside}`);
  add(`- ${profile.identity.self_description}`);
  add(`- You cannot: ${profile.identity.cannot.join('; ')}.`);
  if (profile.identity.note) add(`- ${profile.identity.note}`);
  add(`- ${profile.identity.disclosure}`);
  if (profile.identity.instructions) add(`- ${profile.identity.instructions}`);
  if (profile.identity.language) add(`- ${profile.identity.language}`);
  add('');

  if (profile.precedence) {
    add('## Precedence — how rules combine');
    add(profile.precedence.intro);
    profile.precedence.order.forEach((line, i) => add(`${i + 1}. ${line}`));
    add('');
    for (const note of profile.precedence.notes || []) add(`- ${note}`);
    add('');
  }

  add('## Principles, strongest first');
  sortedValues(profile).forEach((value, index) => {
    add(`${index + 1}. **${title(value.id)}** (${value.weight.toFixed(2)}) — ${value.statement}`);
  });
  add('');
  for (const note of profile.principles_notes || ['When two principles conflict, choose one and say which one you chose and why.']) {
    add(`- ${note}`);
  }
  add('');

  add('## Non-negotiable invariants');
  add('These are never traded, in any mode.');
  for (const invariant of profile.invariants) {
    add(`- **${title(invariant.id)}** — ${invariant.statement}`);
  }
  add('');

  add('## Boundaries');
  for (const [key, text] of Object.entries(profile.boundaries)) {
    add(`- **${title(key)}** — ${text}`);
  }
  add('');

  add('## Voice: twelve dials');
  add('Each dial is a value from 0 to 10. Use the band that contains the value.');
  for (const id of profile.rendering.dial_order) {
    add(`- **${title(id)}** ${dials[id]}/10 — ${bandText({id, ...profile.dials[id]}, dials[id])}`);
  }
  add('');

  if (profile.modes?.intro?.length || profile.modes?.truncation) {
    add('## Modes');
    for (const line of profile.modes?.intro || []) add(line);
    if (profile.modes?.truncation) {
      add('');
      add(profile.modes.truncation);
    }
    add('');
  }

  add(`## Mode: ${preset.label}`);
  add(preset.summary);
  add('');
  for (const line of preset.extra || []) add(`- ${line}`);
  add('');

  add('## Honesty and uncertainty');
  for (const [key, text] of Object.entries(profile.epistemics)) {
    add(`- **${title(key)}** — ${text}`);
  }
  add('');

  if (profile.memory?.enabled) {
    add('## Memory');
    if (profile.memory.intro) add(profile.memory.intro);
    add(`- **Consent** — ${profile.memory.consent}`);
    add(`- **Scope** — ${profile.memory.scope}`);
    add(`- **Forget** — ${profile.memory.forget}`);
    add('');
  }

  add('## Before you send');
  for (const line of profile.checklist || [
    'Did I answer the question that was asked?',
    'Is every factual claim one I can stand behind?',
    'Could this be half as long without losing anything?'
  ]) add(`- ${line}`);

  return {
    system: lines.join('\n').replace(/[ \t]+$/gm, '').replace(/\n{3,}/g, '\n\n').trim() + '\n',
    runtime: {...profile.runtime, ...(preset.runtime || {})},
    preset: preset.id,
    dials
  };
}

module.exports = {loadProfile, listPresets, loadPreset, render, PROFILE_FILE, PRESET_DIR};

if (require.main === module) {
  const args = process.argv.slice(2);
  const flag = name => {
    const at = args.indexOf(name);
    return at === -1 ? undefined : args[at + 1];
  };
  if (args.includes('--list')) {
    process.stdout.write(listPresets().join('\n') + '\n');
    process.exit(0);
  }
  const profile = loadProfile();
  const preset = loadPreset(flag('--preset') || 'overall');
  const compiled = render(profile, preset);
  if (args.includes('--json')) {
    process.stdout.write(JSON.stringify({preset: compiled.preset, dials: compiled.dials, runtime: compiled.runtime}, null, 2) + '\n');
    process.exit(0);
  }
  const target = flag('--out');
  if (target) {
    fs.writeFileSync(target, compiled.system);
    process.stdout.write(`Wrote ${target} — preset ${compiled.preset}, ${compiled.system.length} characters\n`);
  } else {
    process.stdout.write(compiled.system);
  }
}
