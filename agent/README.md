# The agent profile

`profile.json` is this AI's own parameters. `render.cjs` compiles the profile plus one
role preset into the system prompt and the runtime settings that go to the model.

Before this folder, the behaviour lived in one hand-written string in `server.cjs` and
the sampling settings were the literals `0.3` and `512`. Now behaviour is data: a
weighted set of principles, a set of rules that are never traded away, twelve dials
that move the voice, honesty rules, boundaries, memory rules and sampling parameters.
A mode is a diff against those parameters, not a second copy of the prompt.

```text
agent/
  profile.json          the parameters
  presets/*.json        six modes, each overriding some dials and adding its own rules
  render.cjs            profile + preset -> { system, runtime, dials }
  PROMPT.md             generated output for the default preset; do not edit by hand
  render.test.cjs       checks, no model needed
  TRAINING.md           fine-tuning data specification, version 0
  training/seed.jsonl   reviewed seed examples in that format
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

## Use it in the desktop chat

```sh
AIDEAL_PROFILE=analyst node server.cjs
```

Without `AIDEAL_PROFILE` the server uses its original built-in instruction and the
original sampling settings, so existing installs and tests behave exactly as before.
The profile replaces the instruction and the sampling values; it does not change the
routes, the history limit or the world data appended to the prompt.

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
scope, harm, secrecy. A preset cannot weaken them; the tests check that every preset
still carries all six.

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
it. Nothing here trains a foundation model. Whether the profile works is a question
for `EVAL.md`, measured on the model you actually ship.

## Version 0

`PROMPT.md` is version 0 of the prompt: the compiled default. `TRAINING.md` is version 0
of the training data: 300 reviewed examples in the format the adapters already use.
`EVAL.md` is version 0 of the grading rubric. Each file names what it does not cover
yet, so the next version starts from a recorded limit rather than from memory.
