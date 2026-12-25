# Data notice: Aidal's v9-C training data

This notice goes with every Aidal model trained by `train.py`. It is stored inside each checkpoint (`data_notice`) and written beside it as `DATA_NOTICE.md`. If you copy or publish an Aidal v9-C model, keep this notice with it.

It covers the five English sources that `model/build_v9_english.py` builds v9-C's corpus from. Each source stays `pending` in `model/datasets.lock.json` until the owner approves it, so a given run may use fewer of them.

## Changes made to every source

The builder takes each source at the pinned revision recorded below and makes these changes:

- It turns the source into plain-text training records.
- It collapses runs of whitespace into single spaces.
- It leaves out records that repeat another record's text.
- It leaves out the records that the benchmark overlap check found (listed by ID in `model/v9-english/excluded.json`).
- A run may train on a sample of these records, not all of them (see "Holdout and arms" below).

What else each source loses, and the speaker labels it gets, is listed under it. No wording is rewritten or translated; the builder adds only those speaker labels and an end-of-record marker, `<|end|>`, after each dialogue.

## OASST2 (`oasst2-v9`)

- Source: OpenAssistant Conversations, release 2 (oasst2), https://huggingface.co/datasets/OpenAssistant/oasst2 at revision `179dd21fc55192153d94adb0e0ce8f69e222bf75`, file `2023-11-05_oasst2_ready.messages.jsonl.gz`.
- Licence: Apache License 2.0, https://www.apache.org/licenses/LICENSE-2.0.
- Kept: English prompts that open a conversation, each with its first-ranked reply, written as `User:` and `Aidal:` turns. The rest is left out: synthetic, deleted or unreviewed rows; rows naming a model; and replies that speak as another AI.
- Privacy filter: a pair is also left out if its prompt or its reply holds an email address, a phone number, a URL (bare domains under any ICANN top-level domain included; inside markdown code, only in quoted strings and template literals, config values and nginx server names, and under the classic suffixes such as .com, since there a.name is code), an IP address or an ID-like number (an SSN-style number, or a run of 9 or more digits, grouped or not). A phone number of 7 or 8 digits counts after a word such as "call" or with a leading + or (. At the pinned revision this drops 209 of 4,533 pairs. The top-level domains come from the Public Suffix List (MPL 2.0), copied into `model/tlds.txt` with its version and hash. The filter does not detect names or usernames. `model/v9-english/oasst2-privacy-review.md` reports the record-by-record review of its results.

## ABCD (`abcd-v9`)

- Source: Action-Based Conversations Dataset, https://github.com/asappresearch/abcd at commit `6b8700ce67c6b37b062dd7a60abc76d7ef832a97`, file `data/abcd_v1.1.json.gz`.
- Licence: the repository's MIT License, "Copyright (c) 2021 ASAPP Research"; the licence text is below. Whether it covers the data file is still to be confirmed with ASAPP.
- Kept: customer and agent turns, written as `Customer:` and `Agent:` turns; the system's action lines are left out.

## Project Gutenberg books (`gutenberg-v9`)

- Source: 300 English books drawn from the Project Gutenberg catalog (catalog `pg_catalog.csv` with sha256 `585d9527f0e569be358c8941a811431c62794e22773bbb8088c1c464073c2841`). Each book is listed by its ebook number in `model/datasets.lock.json`.
- Licence: public domain in the United States by each book's own record, with every contributor dead by 1955. The Project Gutenberg header, licence and every line naming Project Gutenberg are removed, as its terms ask of texts distributed without its name.
- Kept: the book's text, cut into records of at most 6,000 characters, whole paragraphs where they fit.

## Taskmaster-1 (`taskmaster1-v9`)

- Source: https://github.com/google-research-datasets/Taskmaster at commit `d92cb6af3005f1dc09c39e75e7daf4a04905e00b`, files `TM-1-2019/self-dialogs.json` and `TM-1-2019/woz-dialogs.json`.
- Credit: Taskmaster-1 by Bill Byrne, Karthik Krishnamoorthi, Chinnadhurai Sankar, Arvind Neelakantan, Amit Dubey, Kyu-Young Kim and Andy Cedilnik, Google LLC, CC BY 4.0.
- Licence: Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The dataset's README states it as: "This is the work of Bill Byrne, Karthik Krishnamoorthi, Chinnadhurai Sankar, Arvind Neelakantan, Amit Dubey, Kyu-Young Kim and Andy Cedilnik from Google LLC, made available under the Creative Commons Attribution 4.0 License."
- Paper: Byrne et al., "Taskmaster-1: Toward a Realistic and Diverse Dialog Dataset", EMNLP-IJCNLP 2019.
- Changes made: the dialogues were modified. USER turns are written as `Customer:` and ASSISTANT turns as `Agent:`. Turns with no speaker are left out, and so are dialogues where only one side speaks. The annotations are not used. A dialogue holding an email address, phone number, URL, IP address or ID-like number in any kept turn is left out, as for OASST2 (the owner's request, 24 December 2026): 2,047 of the 13,175 dialogues the earlier rules kept. So is a dialogue where the customer gives their own street address, as where they are, live or want something delivered (GPT's review of b11aa03): 111 more. All 2,158 are listed by ID and category in `counts.json` ([check](v9-english/taskmaster1-privacy-check.md)).

## MultiWOZ 2.2 (`multiwoz22-v9`)

- Source: https://github.com/budzianowski/multiwoz at commit `fe0c8e65cfcd8462bd33c86e35f21addc84ca82b`, the 21 files `data/MultiWOZ_2.2/{train,dev,test}/dialogues_*.json`.
- Licence: not settled. The repository's MIT License ("Copyright (c) 2019 Paweł Budzianowski"; text below) names the toolkit, and the Hugging Face card `pfb30/multi_woz_v22` says Apache License 2.0.
- Papers:
  - Budzianowski et al., "MultiWOZ - A Large-Scale Multi-Domain Wizard-of-Oz Dataset for Task-Oriented Dialogue Modelling", EMNLP 2018.
  - Zang, Rastogi, Sunkara, Gupta, Zhang and Chen, "MultiWOZ 2.2: A Dialogue Dataset with Additional Annotation Corrections and State Tracking Baselines", NLP4ConvAI workshop, ACL 2020.
- Changes made: only the utterances are used, with USER turns written as `Customer:` and SYSTEM turns as `Agent:`. The frames, the services and the dialogue-act file `dialog_acts.json` are not used.

## Holdout and arms (the v9-C first experiment)

`build_v9_english.py sample` splits a built corpus for the first v9-C experiment:

- **Holdout.** First, 20% of each dialogue source's tokens are set aside, as whole dialogues (whole groups) in an order fixed by a seed. Numbered copies of one dialogue, and near-duplicates (at least half of the shorter one's 10-word runs shared; a run found in more than 100 records, a stock phrase, is not counted), go to the same side, across every dialogue source. This one holdout is shared by every arm. No arm trains on it, and its held-out dialogue loss is what compares the arms. Books are not held out.
- **Arms.** Each arm is then sampled from the rest to the same target budget. The budget is the dialogue tokens outside the holdout divided by the largest dialogue share, 0.8 x dialogue / 0.4. Records are taken whole, so each arm passes the target by part of a record on each side, and the arms' actual totals differ slightly. At the committed build the target is 6,764,735 tokens; the 80/20 arm has 6,766,140 (+1,405) and the 60/40 arm 6,764,897 (+162), 1,243 tokens apart (`arms.json`: `over_budget`, `arm_total_spread`). Arms differ only in their books/dialogue mix: 80/20 and 60/40.
- **How each arm is filled.** Dialogue is taken from each source in proportion to its tokens. Books are taken record by record in a seeded order of books.

A model trained on an arm has learned from that arm's records only. The notice above still covers every source the arm draws from.

## MIT License text (ABCD and the MultiWOZ repository)

The same licence text in both repositories, with these copyright lines:

Copyright (c) 2021 ASAPP Research (ABCD)

Copyright (c) 2019 Paweł Budzianowski (MultiWOZ)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
