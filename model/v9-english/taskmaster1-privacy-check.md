# Taskmaster-1 privacy check for v9-C (24 December 2026, address rule 25 December)

The owner asked for the OASST2 privacy filter to be run on Taskmaster-1 too ("yes, run the privacy filter on Taskmaster-1", 24 December 2026). Taskmaster-1 stays `approved` in the lock, per the owner's v9-C decision. This report records what the filter dropped, and what a wider pattern scan found in the dialogues it kept.

This report names records by ID and gives counts and categories only. It quotes no record text and no personal data. The per-record lists are in [`counts.json`](counts.json) (`privacy_dropped`) and [`taskmaster1-privacy-check.json`](taskmaster1-privacy-check.json).

## The filter

- Source: `taskmaster1-v9` at commit `d92cb6af3005f1dc09c39e75e7daf4a04905e00b`, files `TM-1-2019/self-dialogs.json` and `TM-1-2019/woz-dialogs.json`, as the lock pins them.
- Rule: `private_data`, the same function as for OASST2 (email, phone, URL, IP address, ID-like number), on every turn the builder keeps (USER, ASSISTANT and SYSTEM), as written in the source. A dialogue with any hit is dropped whole and listed by ID and category.
- 13,175 dialogues pass the earlier rules. The filter drops 2,047: 1,050 self-dialogs and 997 woz-dialogs. 11,128 are kept.
- Address rule (`customer_address`, added 25 December 2026 after GPT's review of b11aa03): a USER turn with a street address (a number, one to three words and a street type) after words such as "I'm at", "my home", "I live", "deliver to" or "pick me up at" within 50 characters drops the dialogue, kind `address`. It drops the 111 dialogues the pattern scan below listed, and no other kept one: 123 dialogues have an address hit, and the other 12 had already been dropped for another kind. All 2,158 dropped dialogues are listed in `counts.json` (1,126 self-dialogs, 1,032 woz-dialogs). 11,017 are kept. After the duplicate and benchmark-overlap exclusions, the build has 11,013.
- Dropped dialogues by the kind the filter found (a dialogue can have several kinds): phone 1,858, id 206, url 48, email 29, ip 1. The dropped dialogues were not read, so how many of these are a business's number and how many a customer's is not known.
- One known false positive: a sentence ending with no space before the next one (a word, a full stop, then a capitalised word) can read as a bare domain. Some of the 48 URL hits are this. The filter was not changed for it, because it is shared with OASST2 and its review.
- One of the two Taskmaster-1 dialogues that `excluded.json` listed for benchmark overlap is among the dropped ones, so it is no longer listed there.

## Pattern scan of the 11,128 dialogues the filter kept

A wider scan, run on 24 December before the address rule existed, looked for what the filter had no rule for. The counts are of dialogues with at least one hit:

| Pattern | Dialogues |
|---|---|
| Street address (number, name, street type) | 1,171 |
| ZIP code | 377 |
| "My name is" | 282 |
| Run of 5 or more digits | 558 |
| "Credit card", card or IBAN-like | 260 |
| Date of birth or "birthday" | 129 |
| Licence plate | 27 |
| Spelled-out email | 1 |

The scan was run by the session that wrote the filter, with no separate reviewer, and its hits were read in samples, not one by one. What it found:

- Most street addresses are those of businesses: the restaurant, theatre, shop or garage the task is about.
- 111 kept dialogues give a street address as where the customer is, lives or wants something delivered. They are listed by ID in [`taskmaster1-privacy-check.json`](taskmaster1-privacy-check.json), and the address rule above now drops them. 97 of them are in tasks whose instructions to the crowd workers tell them not to use their real details (for example not to give their real name, phone number or home address, and to make them up). 14 are in tasks whose instructions say nothing about it, mostly theatre and shop tasks.
- "Credit card" hits are mentions of paying by card; "birthday" hits are mostly party bookings.
- 10 of the 32 instruction files in the dataset warn the workers against personal data; 22 do not (among them the movie, restaurant, coffee and two-person pizza tasks).

## Not checked, and open

- No person, and no separate reviewer, read a sample of the kept dialogues, as was done for OASST2. The pattern scan cannot tell a made-up address from a real one.
- Decided without the owner, 25 December 2026: GPT's review of b11aa03 asked for the 111 to be dropped or kept by an explicit decision before training, and the session dropped all 111, the cautious choice, which costs 1% of the Taskmaster-1 dialogues. Keeping the 97 from tasks that told workers to make up their details is the owner's to choose instead; it is one rule to narrow.
- Still not covered by any rule: the other pattern-scan hits (business addresses, ZIP codes, "my name is", digit runs, card mentions, birthdays, licence plates). The filter's guarantee is its six kinds, not the absence of personal data.
