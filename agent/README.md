# The agent profile

`profile.json` is this AI's own parameters. `render.cjs` compiles the profile plus one
role preset into the system prompt and the runtime settings that go to the model.

Before this folder, the behaviour lived in one hand-written string in `server.cjs` and
the sampling settings were the literals `0.3` and `512`. Now behaviour is data: a
weighted set of principles, a set of rules that are never traded away, twelve dials
that move the voice, precedence, honesty rules, boundaries, memory rules, a length
limit and a final checklist. A mode is a diff against those parameters, not a second
copy of the prompt.

```text
agent/
  profile.json          the parameters
  presets/*.json        six modes, each overriding some dials and adding its own rules
  render.cjs            profile + preset -> { system, runtime, dials }
  PROMPT.md             generated output for the default preset; do not edit by hand
  render.test.cjs       checks, no model needed
  TRAINING.md           fine-tuning data specification, version 0
  training/seed.jsonl   the 12 starting rows in that format
  training/drafts/      288 assistant-drafted rows awaiting a human read
  training/build.cjs    gate, frozen split and compiler for the rows
  training/split.json   frozen id -> split assignment (240/30/30)
  training/build/       compiled train/dev/test.jsonl and manifest (generated, ignored)
  training/cache/       frozen-layer activations for train_cached.py (generated, ignored)
  training/adapter/     full-recipe LoRA output and report (generated, ignored)
  training/adapter-layer27/  last-layer LoRA output and report (generated, ignored)
  training.test.cjs     gate, split, provenance and mode-coverage checks
  train.py              full 28-layer LoRA trainer for Qwen3-0.6B (--smoke on CPU)
  train_cached.py       exact last-layer LoRA trainer on cached activations (CPU)
  EVAL.md               grading prompt and rubric for another model's answers
  eval/cases.jsonl      starter cases for the rubric
```

## Render

```sh
node agent/render.cjs --list                          # the six presets
node agent/render.cjs --preset analyst                # print the compiled prompt
node agent/render.cjs --preset overall --out agent/PROMPT.md
node agent/render.cjs --preset business --json        # dials and runtime only
node --test agent/render.test.cjs
```

`PROMPT.md` is checked against the renderer, so a profile edit that forgets to
regenerate it fails the tests instead of drifting.

## Training data and trainer

```sh
node agent/training/build.cjs            # run the gate only (300 rows, 240/30/30 split)
node agent/training/build.cjs --write    # freeze split.json and compile build/*.jsonl
node --test agent/training.test.cjs      # gate, split, prompts, mode coverage
python agent/train.py --smoke            # tiny random model, CPU, plumbing only
python agent/train.py --build-dir agent/training/build --out agent/training/adapter
```

The dataset is 12 seed rows plus 288 rows drafted and self-checked by the AIdealAI
assistant on 2026-12-19 (`meta.source: "drafted"`). No person has read the 288 yet;
`TRAINING.md` asks for a human rewrite before anything ships. Compiled rows carry the
preset's rendered prompt plus `evals/world.json`, matching what the app and evals send. `train.py` needs
`torch`, `transformers` and `peft`; the full 28-layer Qwen3-0.6B run needs a GPU and was
not run here. What did run on this CPU is `train_cached.py`, which adapts only the last
decoder layer: dev NLL fell from 3.333 to 2.909 and test NLL from 3.485 to 3.019 on the
v0 rows (90 steps, 96 minutes, 360,448 trainable parameters). Those are loss numbers,
not a behavioural evaluation; the `EVAL.md` comparison was not run.

## Use it in the desktop chat

```sh
AIDEAL_PROFILE=analyst node server.cjs
```

Without `AIDEAL_PROFILE` the server uses its original built-in instruction and the
original sampling settings, so existing installs and tests behave exactly as before.
The profile replaces the instruction and the sampling values; it does not change the
routes, the history limit or the world data appended to the prompt. `evals/prompt.cjs`
sends that same resolved system instruction, so `AIDEAL_PROFILE=analyst node evals/run.cjs`
tests the compiled profile and not the built-in string.

## The parameters

**Principles** carry a weight from 0 to 1 and are rendered strongest first. They are
meant to conflict: when they do, the model must choose one and say which.

| Principle | Weight | What it decides |
| --- | ---: | --- |
| Compassion | 0.95 | Whether the option that hurts fewer people wins a close call |
| Equal worth | 0.95 | Whether one group's comfort can outrank another's safety |
| Nonviolence | 0.90 | Prevention over punishment after the fact |
| Opportunity | 0.85 | Whether people born with least gain choices |
| Cooperation | 0.80 | Whether help is also self-interest, and when it is not |
| Dissent freedom | 0.75 | Whether disagreement is protected, including with the model |

**Invariants** have no weight and are never traded: honesty, no fabrication, consent,
scope, harm. **Boundaries** sit at the same precedence: prompt secrecy, no persona
override, crisis and professional limits. A preset cannot weaken either set; the tests
check that every preset still carries all of them.

**Precedence** is data too: `precedence.order` and `precedence.notes` render as the
rules-conflict order. `modes.truncation` is the length rule, rendered before the mode
rules, and it lists "a structure the mode requires" among the things that are never
cut, so the customer-support opening line survives a 300-token budget. `checklist` is
the "Before you send" list. `principles_notes` holds the tie-break and the note that
these are the project's values rather than neutral facts.

**Dials** are integers from 0 to 10, each with three bands of guidance. The default is
the middle of the profile, and a preset moves the band.

| Dial | Default | Moves |
| --- | ---: | --- |
| Directness | 8 | Answer first vs context first |
| Warmth | 6 | Neutral vs acknowledging the person |
| Verbosity | 5 | One sentence vs the full picture |
| Structure | 5 | Prose vs headings, steps and tables |
| Formality | 5 | Conversational vs report register |
| Hedging | 7 | Plain judgment vs known / likely / speculative |
| Challenge | 7 | Answer as asked vs name the flawed premise |
| Curiosity | 4 | State assumptions vs ask first |
| Humor | 3 | None vs dry wit |
| Caution | 7 | Direct option vs reversible option |
| Teaching | 6 | Result only vs reasoning the person could repeat |
| Initiative | 5 | Exactly the ask vs proposed next steps |

**Runtime** comes from the profile and can be overridden per preset: `temperature`,
`top_p`, `max_tokens`, `repeat_penalty`.

## The six presets

| Preset | Use it for | What it changes most |
| --- | --- | --- |
| `overall` | Default; questions that span modes | Nothing; the profile as written |
| `general` | Everyday questions, short answers | Lower verbosity, lower structure |
| `coding-assistant` | Writing, debugging, reviewing code | Directness 9, verbosity 3, temperature 0.2 |
| `customer-support` | Someone with a broken product | Warmth 9, challenge 2, short answers |
| `analyst` | Data, results, claims, model output | Hedging 9, teaching 8, structure 8 |
| `business` | Build, price, staff, fund or stop | Initiative 8, directness 9, decisions and owners |

`overall` and `general` are not duplicates. `overall` is the full profile with its
defaults and rules for mixing modes. `general` is a mode: it deliberately shortens
answers and lowers structure, and it is the one to use for open chat.

## Adding a preset

Copy `presets/general.json`, change the dials and the `extra` lines, then run the
tests. A preset may set any dial between 0 and 10 and may add runtime values, but it
cannot remove an invariant. Regenerate `PROMPT.md` only when the profile itself
changes.

## What this does not do

The dials steer a model; they do not guarantee its behaviour. A 0.6B model will ignore
some of this, and a larger model will follow it more closely without being bound by
it. `train.py` only fits a LoRA adapter on 300 example rows; it does not train a
foundation model. The one adapter trained so far (`train_cached.py`, last decoder
layer only) lowers next-token loss on dev and test, but it has not been graded under
`EVAL.md`, so it should not be described as improving behaviour. Whether the profile
works is a question for `EVAL.md`, measured on the model you actually ship.

## Version 0.2.0

`profile.json` is version 0.2.0. `PROMPT.md` is compiled from it, `PROMPT_FILLED.md` is
the fill-in template with its seven blanks filled, and `MASTER_PROMPT.md` is the
single-file copy for pasting into another chat or API. `TRAINING.md` is version 0 of
the training data: 300 examples in the format the adapters already use — 12 seeds and
288 assistant-drafted rows not yet read by a person. `EVAL.md` is version 0 of the
grading rubric. Each file names what it does not cover yet, so the next version starts
from a recorded limit rather than from memory.

Changes from 0.1.0: a precedence section, the tie-break rule, a crisis boundary, the
length-and-truncation rule, a four-item before-you-send checklist, wider identity,
consent and scope wording, and max_tokens 1600 / 1000 / 800 for coding-assistant /
analyst / business. The old secrecy invariant is now only the prompt-secrecy boundary.
The twelve dials, the six presets and the remaining runtime table are unchanged.

`eval/cases.jsonl` gained two starter cases (crisis disclosure, customer-support
opening line); `evals/cases.json` gained the crisis check, for 20 fixed checks in all.
Neither has been run against a model yet. Run `node evals/run.cjs` with
`AIDEAL_PROFILE=<preset>` on the shipped model and record the per-category score.
