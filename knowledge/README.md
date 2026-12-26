# Aidal knowledge library

A library of what people learn at school, in vocational training and at university, arranged so that Aidal can look things up (retrieval). It is a separate educational and research resource and is **not approved for Aidal model training** ([POLICY.md](../POLICY.md)): the lessons were written with Claude's help, and their sources have mixed licences. Lessons may differ in authorship and in what reuse they allow; publication here grants no permission to train on them. Everything here is either written for this repo in our own words, or a link to an openly licensed source that `tool.cjs fetch` can download on your machine. Copyrighted text is never copied in.

## What is here

| Path | What it is |
|---|---|
| `index.json` | The subject map: 11 broad fields, 29 narrow, 80 detailed, 580 subjects, each with school or university levels and suggested sources |
| `syllabus.json` | For every subject, the topics a full course covers at each stage from primary school to doctorate |
| `sources.json` | 110 sources, each with its licence, licence class, the page where the licence was checked, and file URLs and sizes where it can be downloaded |
| `fields/` | One folder per field and subject. Filled subjects hold full lessons (`NN-topic.md`); every folder has a generated `README.md` |
| `tool.cjs` | Checker, README builder, corpus builder and downloader (Node, no dependencies) |
| `knowledge.test.cjs` | Tests, run with `node --test knowledge/knowledge.test.cjs` |

Generated and downloaded files go in `build/` and `cache/`, which git ignores.

## How subjects are arranged

The backbone is UNESCO's **ISCED Fields of Education and Training 2013 (ISCED-F 2013)**, the scheme UNESCO, the OECD and Eurostat use to classify every school, vocational and university programme. Its 11 broad fields run from 00 Generic programmes to 10 Services, so it covers trades (building, welding, hairdressing, driving) as well as academic subjects. Levels use **ISCED 2011**: 1 primary, 2 lower secondary, 3 upper secondary, 4 and 5 vocational and short tertiary, 6 bachelor's, 7 master's, 8 doctorate.

Our own judgement, not UNESCO's, decided these placements, and they are marked in `index.json`:

- Artificial intelligence, machine learning and data engineering sit under 0613 Software and applications development; data science sits under 0542 Statistics. ISCED-F has no separate code for them.
- The building trades (carpentry, masonry, plumbing, roofing and so on) sit under 0732 Building and civil engineering, electricians under 0713, welding and metal trades under 0715, and motor mechanics under 0716.

## Lessons

188 lessons, about 553,000 words, fill 87 subjects. Levels run from primary school (ISCED 1) to doctorate (ISCED 8); psychology, ethics and humour have lessons at every stage, and maths, physics and computing now reach graduate and doctoral level:

- **Economics:** 7 lessons, from scarcity to how GDP and poverty are measured
- **History:** 8 lessons, from historical method and prehistory to today
- **Mathematics:** arithmetic, algebra, geometry, trigonometry, calculus (4), linear algebra (3), proof, number theory (2), abstract algebra (2), combinatorics, graph theory, set theory, real and complex analysis, measure theory and functional analysis, differential geometry, Galois theory, analytic and algebraic number theory, puzzles and games for children, differential equations (2), numerical analysis, optimisation, topology and the maths of cryptography
- **Statistics:** probability, statistics and data, and probability theory
- **Physics:** mechanics, electromagnetism, optics, fluids, acoustics, science for young explorers, quantum mechanics (3, up to quantum field theory), relativity (3, up to black holes and gravitational waves), statistical mechanics, nuclear and particle physics (2, up to the Standard Model and beyond), condensed matter (2, up to quantum materials), plasma and medical physics, with astronomy, astrophysics, cosmology and planetary science
- **Chemistry:** 3 lessons; **Biology:** 3 lessons
- **Coding and computing:** programming (9, from coding for kids), algorithms (2), web development (3), software engineering (2), mobile apps, computer architecture, operating systems (2), compilers, distributed and embedded systems, SQL and database design, networks, cybersecurity, system administration, cryptography, theory of computation (2) and quantum computing
- **Artificial intelligence:** 6 lessons, including how small models run on phones and open models trained on open data; machine learning theory, training large models, natural language processing (with Hebrew) and reinforcement learning, one each
- **AI engineering:** 4 lessons on building with language models: prompts and context, structured outputs and function calling; embeddings, hybrid search and retrieval (the way Aidal can search this library); agents, tools, memory and the Model Context Protocol; evaluation, observability and LLMOps. Also AI safety (guardrails, prompt injection, the EU AI Act and NIST framework) and data pipelines for machine learning
- **Psychology:** 23 lessons, from a children's lesson on feelings and friendship through research methods, cognition, the brain, emotions, development, social psychology, personality, mental health and wellbeing, to graduate lessons on advanced statistics, cognitive science, psychotherapy research, the philosophy of psychology and doing doctoral research. Studies that failed to replicate or are disputed are labelled as such, and the mental health lessons point to emergency services and crisis lines and give no diagnosis
- **Humour:** 10 lessons, from jokes and riddles for children to how humour works, kinds of jokes, writing and telling jokes (and when not to joke), the linguistics, psychology and neuroscience of humour, computational humour and humour research. About 155 original, family-friendly jokes. No comedian's material is copied, and no joke targets a group of people
- **Ethics:** 13 lessons: right and wrong for children, ethical theories, honesty, kindness, benefiting humanity, metaethics, bioethics, justice and the state, and five on technology and AI (helpful AI, privacy and fairness, AI alignment research, ethics of technology), and honest advice versus flattery (why an assistant should not just agree), drawing on UNESCO's 2021 Recommendation and the OECD AI principles
- **Building trades:** 5 lessons; **Civil engineering:** 1; **Electrician:** 1 (safety and principles only)

Each lesson has the same shape: teaching sections, worked examples, common mistakes, key terms, check-yourself questions with answers, and sources. Facts were limited to well-established ones; dates, constants and statistics that the writer was not sure of were checked against official or academic pages, and anything that could not be confirmed was left out or marked as approximate or debated. Every calculation and every program output was re-run. Contested topics give each side as its own supporters and critics would. Safety topics teach principles and say that local codes and licensed professionals apply.

## Licence classes

| Class | Meaning | Fetched by default |
|---|---|---|
| `open` | Public domain, CC0, CC BY, CC BY-SA, GFDL, MIT or similar: reuse allowed with attribution | yes |
| `noncommercial` | CC BY-NC or CC BY-NC-SA, for example all OpenStax books: listed as further reading for people only | never |
| `mixed` | Licence varies per item (arXiv, LibreTexts, Internet Archive): check each item | no |
| `link-only` | All rights reserved, no-derivatives, or terms that forbid AI use (FRED, IMF, ICC codes, Feynman Lectures): link and read only | never |
| `unverified` | We could not find a clear licence statement | never |

Decided on 2026-12-18: Aidal uses only sources that are free to reuse for any purpose, so that it can be sold or licensed later. "Free for any purpose" still carries conditions: 27 of the 56 `open` sources are share-alike (CC BY-SA or GFDL), so text adapted from them must be shared under the same licence, and every open source needs attribution. Check those conditions before selling or relicensing the library. Only `open` sources are downloaded or go into the corpus; `tool.cjs check` fails if any other class lists files to download. The lessons are written in our own words and may name noncommercial books as further reading, but copy nothing from them.

Each source's licence was read on its own official page on 2026-12-18; `checked_at` in `sources.json` says which page. Two surprises: OpenStax books are CC BY-NC-SA 4.0, not CC BY, and FRED and the IMF forbid use of their data for AI training. OpenStax's own pages also contradict each other (some older editions say CC BY 4.0, while the Economics 2e page says the books may not be used to train language models without permission), so subjects now point to replacements that allow any use instead: the Boundless books (economics, sociology, biology, anatomy, world history, art history), The American Yawp, an American government text from Lumen, Evans's cultural anthropology, two introductory physics books, A Byte of Python, How to Think Like a Computer Scientist, Software Carpentry's Git lesson, GitHub Docs, US government material (CDC, NCI, the Federal Acquisition Regulation) and William James's Principles of Psychology. No modern psychology or general political science textbook free for any use was found yet; MIT OpenCourseWare and Yale Open Courses have no equally broad open replacement.

## Path from school to doctorate

`syllabus.json` lists, for every subject and every stage it is taught at (primary, lower and upper secondary, vocational, bachelor's, master's, doctorate), the topics a full course covers: 1,802 stages in all. The topics were written from widely taught curricula in plain words, without copying any published syllabus; the doctorate stages name research areas, open questions and methods. Each subject's README shows its path and which stages already have written lessons (188 stages so far), so the path doubles as the list of lessons still to write.

## Using it

```
node knowledge/tool.cjs check      # validate everything
node knowledge/tool.cjs build      # regenerate the README.md files after editing index.json or adding lessons
node knowledge/tool.cjs corpus     # write build/corpus.jsonl: one chunk per lesson section, with its sources
node knowledge/tool.cjs stats      # counts
node knowledge/tool.cjs fetch --dry-run              # see what would download
node knowledge/tool.cjs fetch                        # open sources, about 0.68 GB
node knowledge/tool.cjs fetch --large                # adds English and Hebrew Wikipedia, about 12.6 GB more
node knowledge/tool.cjs fetch --source wikipedia-he  # one source
```

Downloads go to `cache/<source>/` with a `manifest.json` recording size, sha256 and licence of each file.

## Adding a lesson

1. Pick a subject from `index.json` (or add one there).
2. Write `fields/<broad>/<detailed>/<subject>/NN-topic.md` in the format of the existing lessons. The front matter's `subject` is `<detailed code>/<subject slug>`. `sources` lists the `open` sources the lesson draws on, and `further_reading` the `noncommercial`, `link-only`, `unverified` and `mixed` ones it only points readers to (a `mixed` source's licence differs by item, and no lesson records an item check yet); both use ids from `sources.json`, and `tool.cjs check` refuses a restricted source under `sources`. On 23 December 2026 the lessons that listed both kinds together were split this way (167 for the restricted classes, then 75 for `mixed`), by each source's class, not by rereading the lesson: whether a lesson's text drew on a source now under `further_reading` is not recorded, so the similarity check POLICY.md asks for before selling is still needed. Four lessons list only further reading.
3. Run `node knowledge/tool.cjs build` and `node knowledge/tool.cjs check`.

## Open questions

- Retrieval or training: `corpus.jsonl` suits retrieval; training data would need a different cut.
- Hebrew: the map and lessons are in English. Hebrew Wikipedia is listed; Hebrew lessons and Israeli law are not written yet.
