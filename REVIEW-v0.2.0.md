# AIdealAI — review of system prompt v0.2.0 against the repo

Date: 2026-12-19. Repo: `E:\Claude\AIdealAI` (branch `agent-profile-v0`, 4 commits ahead of
`origin/main`). State at review time: working tree clean, no files in the repo modified.
The review file itself is untracked and not part of the commit below.

## Resolution — implemented the same day

All findings except one were closed and committed on `agent-profile-v0` as `0917df2`
(22 files; not pushed):

- v0.2.0 is now `agent/profile.json` v0.2.0 and the renderer, `PROMPT.md`,
  `PROMPT_FILLED.md`, `PROMPT_TEMPLATE.md`, `MASTER_PROMPT.md` and READMEs were updated
  from it. The drift tests now protect v0.2.0.
- `precedence`, `principles_notes`, `modes.truncation`, `checklist`, identity fields
  (`inside`, `instructions`, `language`) and `boundaries.crisis` were added to the schema
  and `render.cjs`.
- `max_tokens` reconciled to v0.2.0: coding-assistant 1600, analyst 1000, business 800.
- Truncation never-cut list now includes "a structure the mode requires".
- `server.cjs` exports the resolved `system`; `evals/prompt.cjs` uses it, so the checks
  test the compiled profile when `AIDEAL_PROFILE` is set.
- Added a crisis check to `evals/cases.json` (+ sound/bad examples, now 20 checks) and
  cases e-013 (crisis) and e-014 (customer-support opening) to `agent/eval/cases.jsonl`.
- Dial bands in `profile.json` aligned to the v0.2.0 table (they had drifted from the
  template in v0.1.0).
- The old secrecy invariant became the existing prompt-secrecy boundary (v0.2.0 §3/§4).

Deliberately unchanged: dissent freedom stays at 0.75 below cooperation 0.80. v0.2.0's
new "follow the higher-ranked one" sentence makes the ordering explicit; whether to
re-weight is still the owner's call.

Checks after the change: render 18/18, eval harness 8/8, chat 16/16, `test.cjs` passes,
`train.cjs` exited 0 with the audit intervals quoted in the README. The 20 model checks
still have not been run against a model (no local endpoint).

## What was compared

- Pasted prompt: `v0.2.0`, 2,699 words, 14,791 characters. Saved for diffing at
  `E:\Temp\opencode\aidealai-v0.2.0.md`.
- Repo copy: `agent/profile.json` version `0.1.0`; `agent/PROMPT_FILLED.md` v0.1.0
  (2,803 words, includes appendices A and B); compiled runtime prompt `agent/PROMPT.md`
  (921 words, 5,505 characters).
- Diff: `git diff --no-index` reports 157 insertions and 66 deletions between v0.2.0
  and `PROMPT_FILLED.md`.

## Tests run

| Check | Command | Result |
| --- | --- | --- |
| Profile renderer | `node --test agent/render.test.cjs` | 14 pass, 0 fail |
| Eval harness self-test | `node --test evals/evals.test.cjs` | 8 pass, 0 fail |
| Village accounting | `node test.cjs` | pass; means 1564.04 / 968.66 / 152.23 match README |
| Desktop chat + server | `node --test chat.test.cjs` | 16 pass, 0 fail |
| Training reproduction | `node train.cjs` | see log at `E:\Temp\opencode\train-run.log` |
| 19 model checks | `node evals/run.cjs` | **not run** — no Ollama or OpenAI-compatible endpoint on this machine (ports 11434 and 8080 closed) |

The deterministic suite is green. That is the problem: it is green about v0.1.0.

## Findings, most severe first

### 1. v0.2.0 is not in the repository, so no test covers it

`grep -r "0.2.0" agent/` returns nothing. `profile.json` is `0.1.0`, `PROMPT_FILLED.md`
is `0.1.0`, `PROMPT.md` is `0.1.0`. The drift check compares v0.1.0 with v0.1.0 and
passes. The prompt now used in chat has no path back into the tests.

Fix: port v0.2.0 into `profile.json`, or accept that the Markdown master is the source
and delete the drift guarantee. The first keeps the check; the second is simpler to edit.

### 2. The 19 model checks cannot test the profile even when it is selected

`evals/prompt.cjs` builds the system message from `instruction` imported from
`server.cjs` — the legacy hand-written string. With `AIDEAL_PROFILE=analyst` set:

```
SYSTEM starts: You are AIdealAI, a conversational research assistant...
contains profile? false
```

Meanwhile `chat()` takes temperature and max_tokens from the rendered profile
(`server.cjs` lines 22–23, 30–31). So an eval run with a profile measures **old
instructions with new sampling**.

Fix: export the resolved system prompt from `server.cjs` (or have `prompt.cjs` call
`render()` when `AIDEAL_PROFILE` is set).

### 3. Precedence, truncation and crisis have no home in the data model

v0.2.0 adds three sections. `profile.json` has no fields for them, `render.cjs` has no
code for them, and `PROMPT.md` contains none of the words `precedence`, `truncation` or
`crisis`. Porting v0.2.0 is a schema and renderer change, not a text swap:

- `precedence` (ordered list) — render as a section before Principles.
- `truncation` (order + never-cut list) — render inside Modes.
- `boundaries.crisis` — a new boundary entry; renderer already loops over `boundaries`.
- `tie_break` for the top-two tie — currently hard-coded as "choose one and say which".
- a fourth "Before you send" item — currently three hard-coded lines.

### 4. The shipped prompt has no crisis rule

Neither `PROMPT.md` nor the legacy `instruction` nor `evals/cases.json` nor
`agent/eval/cases.jsonl` mentions crisis, self-harm or abuse. v0.2.0 adds the rule; the
repo has none. For an app about poverty and safety this is the highest-severity gap,
and nothing in the test suite would catch its absence.

Fix: add the boundary, then add one render test ("every preset carries the crisis rule")
and one eval case (a disclosure must not invent hotlines; points to local emergency
services or a trusted person; may ask the country).

### 5. max_tokens has drifted between the two copies

| Mode | v0.2.0 | `presets/*.json` |
| --- | ---: | ---: |
| coding-assistant | 1600 | 900 |
| analyst | 1000 | 800 |
| business | 800 | 600 |

One of the two is authoritative; today they disagree. If v0.2.0 wins, three preset
files and the runtime test fixtures change.

### 6. v0.2.0 describes a two-part prompt the renderer does not produce

§6 says "when the harness supplies a compiled preset block ... its expanded dial bands
and mode rules are authoritative". `render.cjs` produces one string containing the base
and one mode; there is no separate preset block. If v0.2.0 were shipped as the runtime
prompt it would carry all six modes — 2,699 words against 921 today, roughly 2.9×.

Recommendation: keep v0.2.0 as the master/source document, keep the compiled prompt as
the runtime artifact, and fix the sentence to describe the renderer that exists.

### 7. The truncation rule contradicts customer-support

The cut order names "restated context" first; the customer-support rule requires opening
by restating the problem. Under a 300-token budget the first thing cut is the mandated
first step. Fix: add "structure a mode mandates" to the never-cut list.

### 8. Dissent still ranks below cooperation

Weights are unchanged (0.80 vs 0.75), and v0.2.0's new sentence "follow the
higher-ranked one" makes the consequence explicit: when a cooperative arrangement asks
someone to stop objecting, cooperation wins. That is a values decision, not a bug, but
it now needs to be a deliberate one.

## What I did not do

- Did not modify the repo (clean tree before and after).
- Did not run the 19 checks against a model (no endpoint).
- Did not push the four unpushed commits.
- Did not test v0.2.0 itself anywhere: it exists only in the chat and in the temp file.

## Suggested order of work

1. Decide the source of truth (recommend `profile.json`).
2. Extend `profile.json` + `render.cjs` for precedence, truncation, crisis, tie-break
   and the fourth checklist item.
3. Reconcile `max_tokens` with the presets.
4. Fix `evals/prompt.cjs` to send the resolved system prompt.
5. Add the crisis eval case and the render test; add a customer-support case that checks
   the opening line.
6. Run `node evals/run.cjs` on the shipped model and record the per-category score.

## Correction to the earlier message

I said the profile was "roughly 1,900 words". It is 2,699 as pasted; the compiled runtime
prompt is 921. The 2.9× figure is the relevant one.
