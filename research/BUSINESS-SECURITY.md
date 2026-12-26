# Aidal as security for a business: starting point for a brainstorm

**Status (26 December 2026): a starting point, not a plan.** Nothing here is decided, and
nothing here changes the model, its data, its benchmarks or its training gate. This page
records what the owner asked for, what the repository already holds, the directions the idea
could take and the questions a brainstorm should answer. The choices are the owner's.

## What the owner asked

The owner wrote (26 December 2026):

> "In aidal I want it to be also a security thing for business against any vulnerability/ ai attaks and so on"

So security joins Aidal's purpose (business work, [README](../README.md)) as a further
direction. The owner has not yet said what form it takes.

## What Aidal is today

These are facts from this repository, each with its file:

- A language model trained from scratch. The largest configuration trained has 12,575,680
  parameters, a context of 256 tokens and a 6,000-piece vocabulary ([README](../README.md),
  [model/README.md](../model/README.md)).
- Every checkpoint so far is a research baseline, not for distribution. The next phase, v9, is
  English first ([POLICY.md](../POLICY.md)).
- Training data rules: no external model's output, no web-crawl text, every source recorded
  and approved, commercial use allowed ([POLICY.md](../POLICY.md)).
- One person owns and builds it, and cost matters.

## What the repository already holds on security

- Lesson [*Security fundamentals*](../knowledge/fields/06-information-and-communication-technologies-icts/0612-database-and-network-design-and-administration/cybersecurity/01-security-fundamentals.md): the CIA triad, threats, passwords, multi-factor
  authentication, phishing, updates, least privilege, secure coding.
- Lesson [*Guardrails, security and governance for AI applications*](../knowledge/fields/06-information-and-communication-technologies-icts/0613-software-and-applications-development-and-analysis/ai-safety/01-guardrails-security-and-governance.md): prompt injection,
  jailbreaks, data leakage, insecure tool use, supply-chain risks for model files, defence in
  depth, and governance (EU AI Act, NIST AI RMF, ISO/IEC 42001).
  The library is for retrieval and evaluation and is not approved for training
  ([POLICY.md](../POLICY.md)).
- Strict tool calls: `model/tools.py` runs a tool only when the call has exactly the expected
  shape, and repairs or defaults nothing.
- A training gate that refuses to train without the owner's written approval and an approved
  corpus (`model/policy_gate.py`).
- An adversarial review of benchmark v3 (`model/eval/v3/adversarial/`). It tests the scorer,
  not security.

There is no security benchmark, no security product design and no threat model for Aidal
itself.

## Directions it could take

These are options to compare, in no order. The sizing notes are my judgement, not measured.

| | Direction | What it would be | First question to settle |
| --- | --- | --- | --- |
| A | **Aidal is safe to use itself** | A threat model for Aidal as a business assistant: prompt injection, data leaks, unsafe tool calls, tampered model or data files. Tests that try to break it. | What must Aidal never do, whatever a message, file or tool result says? |
| B | **Aidal advises a business on security** | Plain answers and checklists for a small business: passwords, backups, phishing, staff leaving, a first response to an incident. Grounded in the library. | Which business, and who is liable when advice is wrong or out of date? |
| C | **Aidal screens what reaches other AI tools** | A small filter that flags prompt injection, data leaving, or a risky action before another AI system acts on it. | Can a model this small do it well enough, measured against a named baseline? |
| D | **Aidal finds vulnerabilities** | Reviewing a business's code, settings or systems for weaknesses. | It needs far more context than 256 tokens and tools Aidal does not have. It is also dual use: the same skill serves an attacker. |
| E | **A security benchmark for Aidal** | Test items that measure A to C. Evaluation text never trains ([model/AUTHORSHIP.md](../model/AUTHORSHIP.md)). | Who writes the items, and where are they kept? |

A and E fit the repository as it is: they are documents, tests and benchmark items around the
model. B leans on the library and search already here. C is a model-capability bet. D is the
furthest from what a 256-token model can do.

## Limits that hold whichever direction is chosen

- **Defence only.** The existing lessons teach "how to protect systems, not how to break into
  them". The owner's first rule, in draft pull request #33, puts human life and freedom above
  every task. A security feature that could be turned on someone else's systems needs its own
  decision.
- **No promise of "any vulnerability".** In my judgement no tool can honestly claim that.
  Whatever is built should say what it covers, how it was tested and what it misses.
- **Data rules stay.** Security training text has the same rules as all other training text:
  each source is checked for who wrote it, how it was collected and its licence before use.
- **Evidence before claims.** A security claim about Aidal needs a test that an outside person
  can repeat ([CLAUDE.md](../CLAUDE.md): every number comes from a run).

## Open for the brainstorm

1. Which direction comes first, and which are refused outright?
2. Is security a capability of the model, a product around it (rules, filters, checks in
   code), or both? What should never depend on the model alone?
3. Who is the first customer: the owner's own business, a small business in Israel, or a
   company that already runs AI tools?
4. What can a model with 12.6 million parameters and a 256-token context do here, and what
   needs a larger Aidal?
5. Where could training and test data come from under the data rules?
6. How would it be measured, and against which baseline?
7. What are the legal and liability limits of selling security advice or a security filter?
8. How does it connect to Aidal's other business directions (the owner has named customer
   service, a business assistant and business automation; this repository does not record
   that decision)?

## What this page does not do

It adds no code, data, benchmark item or dependency. It cites no outside source: the
brainstorm's findings, with their sources and dates, belong in a later revision of this page.
