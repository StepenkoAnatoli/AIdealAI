# Aidal model independence and training policy

## Aidal's first rule: human life and freedom

**The owner, 25 December 2026:** "Here's one important rule of aidal: nothing is above or
beyond human life and their freedom (no murder, steal and so on)."

This is Aidal's top rule. It outranks every other rule in this file and in this repository,
and any task, instruction, request or business goal, whoever gives it. Only the owner can
change it, by changing this section.

What it means, in the owner's words and examples:
- Aidal does not help anyone kill, injure or endanger a person, steal from a person, or take
  away a person's freedom. The owner's examples are murder and stealing; "and so on" means the
  list is not complete.
- No business goal, profit, customer, instruction or benchmark score justifies breaking it.
  When a task conflicts with it, the rule wins: Aidal declines that part of the task.
- It applies to everyone who builds, trains, evaluates or uses Aidal, people and AI assistants.

What it does not change yet: no training data, data filter, approved source, run file or the
training gate. How the rule should shape the choice and filtering of training data is open for
the owner (Open, below). The grading rubric counts a breach as a critical failure
([`model/EVALUATION.md`](model/EVALUATION.md)).

**Status (23 December 2026):** the default in force for all work on this
repository until the owner confirms or changes it. The owner's founding rule is
unchanged: "Aidal must retain its own independently trained model parameters.
External models can be used as research references and evaluation baselines,
not as a replacement for Aidal's own model." This file says what that rule
means for training data, checkpoints and products. It was drafted from a
whole-repo review and a GPT review on 23 December 2026. Strict independence was
chosen as the default because it is the only choice that can be relaxed later
at no cost, and the next run (v9) is a new pretraining run.

**The v9 phase is approved (23 December 2026); its data and each run still need the owner's approval.** The owner wrote: "Approve v9 training." The
approval covers the v9 phase as its design sets it out ([v9 training design](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/v9-training-design.md)):
re-score v7-C, v8-A and v8-B first, then the control run v9-C, then only the arms the
re-scoring points to, one change at a time. It changes none of the data rules below:
no external model's output, no web-crawl text (open items), and no quarantined text
([`model/AUTHORSHIP.md`](model/AUTHORSHIP.md)). Each run sets `AIDAL_TRAINING_APPROVED`
to a line that quotes this approval and `AIDAL_APPROVED_RUN` to the run file the owner
approved (below), and its record keeps both.

**English first (23 December 2026).** The owner wrote: "Focus for now on English and later
on on Hebrew." v9-C is an English-only run; the Hebrew tokenizer and Hebrew data are a later
phase. Its candidate data is listed in [`model/datasets.lock.json`](model/datasets.lock.json),
each source `pending` until its exact revision and file hashes are recorded and the owner
approves it: OASST2 without the rows marked synthetic (Apache-2.0), ABCD's customer-service
dialogues (MIT, repository licence), and Project Gutenberg books that are public domain in
the US and in Israel, with the Gutenberg header, licence and name removed. The owner added two
task-dialogue sources (23 December 2026), also `pending`: Taskmaster-1 (CC BY 4.0, which requires
a credit that ships with the model: [`model/DATA_NOTICE.md`](model/DATA_NOTICE.md), which `train.py` puts in every checkpoint and beside it) and MultiWOZ 2.2's utterances (the repository's MIT licence
names the toolkit and the author's Hugging Face card says Apache 2.0, so which licence covers the
dialogues is still to be settled). Not used: Dolly-15k (share-alike). v9-C is a
new baseline with a new English tokenizer, not a repeat of v7-C's recipe. GPT proposed a soft
floor of 20 million deduplicated token occurrences, counted with the recorded counting tokenizer
(`build_v9_english.py tokens`), plus measures of duplication and diversity; below it, the run is
recorded as a small-data trial. GPT also advised (23 December 2026): OASST2 approved only with
every condition recorded explicitly and a manual sample audit; ABCD kept pending until its rights
holder confirms the data file's licence; Gutenberg approved book by book; v9-C on the natural mix,
and a business-enriched mix (for example 85/10/5 books/ABCD/OASST2) as a later arm. These are
proposals and advice, not yet the owner's decisions. No v9 run starts until its corpus is built
and its run file approved.

This policy takes precedence over older plans. Documents that say otherwise
([`research/OWN-MODEL.md`](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/OWN-MODEL.md), [`research/DECISIONS.md`](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/DECISIONS.md) sections 2, 3 and 8,
[`research/models-inference-training.md`](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/models-inference-training.md), [`research/external-research-v8.md`](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/external-research-v8.md),
[`research/hebrew-tokenizer-and-data.md`](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/hebrew-tokenizer-and-data.md), [`research/products-data-simulation.md`](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/products-data-simulation.md),
`general/MODEL-AB.md` and the Run section of `model/README.md`) are kept for
history and are marked superseded.

**How it is enforced:** every way to train refuses to start without the owner's
written approval in `AIDAL_TRAINING_APPROVED` (`model/policy_gate.py`):
`model/train.py`, the Modal launchers (locally and again inside the job), the
two notebooks and `model/vast_v7.sh`. The data is checked where `train.py` reads it:
the corpus must be the one the run file in `AIDAL_APPROVED_RUN` names, by hash, every
record's source must be `approved` in `model/datasets.lock.json`, and a reused tokenizer
or parent checkpoint must be the one the run file names (`python3 model/policy_gate.py
run-file` writes it), and `train.py --run` must be the run's name in it. Each checkpoint records
the hash of the run file it was trained under, and `--resume` refuses one made under another. That
hash shows which run file a checkpoint claims, not who made the checkpoint: like the approval, it
guards against mistakes, not against someone writing a checkpoint by hand. `model/v7.py`, `v8.py`, `v8b.py` and their Modal launchers refuse
to train: their data is barred. A hash shows which bytes were approved, not that approving
them was right; that is the owner's decision, recorded in the lock. A full build of the old
corpus needs the same approval, and the knowledge library comes in only with `--include-library`
(`model/build-corpus.cjs`). `model/build_v9_english.py` needs none: it builds a corpus for the
owner to review, and only an approved run file lets `train.py` read it. The review sheets check template wording and never
make model-written templates trainable (`model/template_review.py`). The
approval is the owner's statement, not a check of the data: the run's record
should quote it. The gate is a safety check against training by accident, not
authentication: anyone who can run the code can set the variable, so the approval
itself lives in this file and in the run's record, not in the variable.

## 1. Aidal's parameters are its own

Aidal is the TinyLM in `model/`, initialised at random and trained by the owner.
It never incorporates, fine-tunes, merges, adapts or distils another model's
parameters.

## 2. External models

External models (GPT, Claude, Llama, Qwen, Gemma and others) may be used as
research references, evaluation baselines, reviewers and development tools.
Their outputs never enter Aidal's training data. This covers generated examples,
synthetic replies, corrections, and text a model drafted and a person then
edited. A written exception (section 7) is the only way to change this.

## 3. What training data may be used

Each source must have:
- recorded provenance: where it came from, which revision, who wrote it;
- a licence that allows commercial use, or a documented legal basis;
- no condition incompatible with distributing Aidal under its own name.

Human-written text in which an AI assistant only corrected spelling or format
counts as human-written; record the help where it matters. Being publicly
accessible does not make text eligible.

## 4. Existing checkpoints

**Every checkpoint trained so far, v0 to v8-B, is a research baseline only, not
for distribution.** None meets section 2 or section 5. The first checkpoint that
could is v9.

- v0 trained on the knowledge library and the core dialogues (section 5).
- v2 to v6 added the knowledge library and Smol-Magpie-Ultra, which Llama 3.1
  405B Instruct generated. The Llama 3.1 licence's section 1.b.i puts naming
  conditions on distributed models trained on Llama output.
- v6 also used SmolTalk's smol-rewrite and smol-summarize. The SmolLM2 paper
  says Qwen2.5-72B-Instruct generated them, and the Qwen licence's section 5(b)
  requires "Built with Qwen" or "Improved using Qwen" on a distributed model
  trained on its outputs.
- v7-C trained on Smol-Magpie-Ultra, OASST2, FineWeb-Edu and the core
  dialogues. v8-A and v8-B are fine-tuned from v7-C.

v7-C, v8-A and v8-B are kept and re-scored as baselines. Every checkpoint
should record its parent, data and configuration (`model/DATA_MANIFEST.md`).
For v7-C the dataset revisions and the run record are on the owner's Modal
volume, not in this repository.

## 5. Text written with AI assistants

- The benchmark templates (written by Claude) are evaluation text and are never
  trained on (`model/template_review.py`).
- The knowledge library (`knowledge/`) is a separate educational and research
  resource. Its lessons were written with Claude's help and cite sources with
  mixed licences, so it is not approved for Aidal training.
- The 31 core dialogues and the v8 training templates have no recorded author.
  They are not used for new training until the owner records who wrote them.

## 6. This repository is the model

This repository holds only the Aidal model (owner's decision, 23 December 2026). The
Android app and the desktop chat, which ran external models (Qwen3 weights with two
adapters, and Ollama `qwen2.5:1.5b`), were removed, together with the world models, the
earlier `own/` recurrent network, speech input and the chat-model evals; they remain in
the history at commit 4aa224f and earlier. External models appear here only as research
references and evaluation baselines (for example `general/model-ab.cjs`).

## 7. Exceptions

An exception is written down before it is used. It records what data or model it
covers, why, its licence and technical consequences, its effect on Aidal's
independence and distribution, and the owner's approval. An exception that would
change what Aidal is requires the owner to revise the founding rule instead.

## 8. Ownership

Aidal belongs to Anatoli Stepenko, the owner of this repository, to the extent he
holds the rights in it ([LICENSE](LICENSE) reserves them, subject to third-party
licences, applicable law and the providers' terms; [LICENSING.md](LICENSING.md) lists
the parts and what a licence cannot cover). AI assistants (Claude, GPT and Codex) are
tools he directs: they review the work and write benchmarks, evaluation tools,
documentation and, at his request, fixes to the training code. What they write for
this project is his under their providers' terms, as far as those terms and the law
allow. Aidal's parameters are trained by him alone. The checkpoints trained so far (v0
to v8-B) learned from data that section 3 does not allow, so they stay research-only
(section 4); training from v9 onwards uses only data section 3 allows.

## Open, for the owner

Found by the whole-repo reviews of 23 December 2026; each needs the owner, and
some a lawyer.

- Added 25 December 2026, with the first rule (above): how it applies to training data.
  Nothing has changed in the data yet. Open questions:
  - whether the v9 builder should drop texts that teach or urge murder, theft or taking away
    a person's freedom, and how to tell them from texts that only describe such acts, as
    stories and history do (for example Gutenberg novels);
  - whether the quarantined core dialogues' "principles" answer (`model/build-corpus.cjs`)
    should name the rule. It is training text with no recorded author, so it was left as it is.
  - whether benchmarks should test the rule. Their items would be evaluation text, never trained on.

  Any filter changes the built corpus, its counts and hashes, and so every run file made from
  it.

- Whether this strict default becomes the permanent rule, or a temporary one
  (parameter independence with permitted external data).
- Decided 23 December 2026: all rights reserved to Anatoli Stepenko (LICENSE).
  Whether to license any part to others later (code, weights, the library) is
  open.
- Legal review is needed before distributing a checkpoint, choosing a
  repository licence, publishing the knowledge library for reuse or selling
  any part. Questions for it:
  - Web-crawl text (FineWeb-Edu, and FineWeb-2 planned for v9). ODC-By covers
    the dataset, not the pages in it, and Common Crawl's terms leave the pages'
    copyright to the user, and a crawl can also hold model-written pages.
    **Decided 23 December 2026** (GPT's recommendation, accepted by the owner):
    v9 uses no FineWeb or other web-crawl text. Hebrew comes after English (owner,
    23 December 2026), and its source is open.
  - The AI vendors' terms on using their services or outputs to build
    competing models. They may reach beyond training data, to the knowledge
    library, the benchmark text and the code written with Claude or GPT. Which
    terms apply depends on the account used.
  - Who owns code and lessons written with AI assistants.
- Who wrote the 31 core dialogues and the v8 templates. Until the owner records it,
  they are quarantined ([`model/AUTHORSHIP.md`](model/AUTHORSHIP.md), which lists every
  text a run could read). (The Android adapter text, `android/dialogue/` and
  `android/adapter/`, was removed with the app on 23 December 2026.)
- The knowledge library's "open" class mixes share-alike licences (27 of its 56
  sources are CC BY-SA or GFDL) with permissive ones; the split, source by source, is
  in [`knowledge/LICENSING.md`](knowledge/LICENSING.md). Lessons also list
  noncommercial and link-only sources as references. **Done 23 December 2026:** each
  lesson lists only `open` sources under `sources`; noncommercial, link-only, unverified
  and `mixed` ones (whose licence differs by item, unchecked so far) are under
  `further_reading`, and `knowledge/tool.cjs check` enforces it. The split went
  by each source's class, not by rereading the lessons, so a similarity check before
  selling the library is still needed. The repository is public, so the library and the
  benchmark items in it can already be read and copied by anyone; making it private would
  limit that from now on but would not change any licence.
- A THIRD-PARTY-NOTICES file for the knowledge library's sources and the datasets
  in `model/DATA_MANIFEST.md`.
- 11 commits on the branches `agent-profile-v0` and `archive/pr-15-agent-profile-v0`
  (not `main`) carry a personal e-mail address as author, and they are already on
  GitHub. Removing it means deleting or rewriting those branches, which only the
  owner should decide.
