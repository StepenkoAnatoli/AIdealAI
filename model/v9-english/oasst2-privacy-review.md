# OASST2 privacy review for v9-C (24 December 2026)

Decision 1 of the owner's v9-C decisions: approve OASST2 once a privacy check passes. The builder drops every pair holding an email address, phone number, URL, IP address or ID-like number. Then a review reads 500 random kept pairs and every dropped pair. If the review finds personal data the filter missed, OASST2 stays pending.

**Result: OASST2 stays `pending`.** One of the 500 kept pairs names a private person's online username. The filter has no rule for usernames, so this is personal data it missed.

This report names records by ID and gives counts and categories only. It quotes no record text and no personal data. The per-record lists are in [`oasst2-privacy-review.json`](oasst2-privacy-review.json).

## What was reviewed

- Source: `oasst2-v9` at revision `179dd21fc55192153d94adb0e0ce8f69e222bf75`, file sha256 `a9f240c4…`, as the lock pins it.
- Built with `build_v9_english.py build --sources oasst2-v9 --exclude model/v9-english/excluded.json`.
- 4,533 pairs pass the earlier rules. The privacy filter (`private_data`) drops 196, leaving 4,337.
- Records dropped, by the kind the filter found (a record can have several kinds): url 170, id 13, phone 11, ip 6, email 6.
- Kept sample: the sorted kept IDs shuffled with `random.Random(2026)`, first 500.

## How it was reviewed

The reading was done by Claude, not by a person. Seven Claude sub-agents each read one batch of about 100 pairs in full, record by record: five batches of kept pairs and two of dropped pairs. They were told what counts as personal data (contact details written in a way the filter misses, addresses, usernames, a private person's name with identifying detail, dates of birth, ID numbers, sensitive facts about an identifiable person). Public figures, historical people, fictional characters and placeholders did not count. The session that wrote the filter read every record a reviewer flagged.

A pattern scan over all 4,337 kept pairs was also run. It looked for @-handles, spelled-out emails, street addresses, postcodes, "my name is", spelled-out digit runs, dates of birth and IBAN-like strings, and its hits were read too. It found:
- @-handles: code decorators and a celebrity's public handle.
- "My name is": an assistant persona and a fictional character.
- Two anonymous self-disclosures: a first name only, and a birth date with no name. Neither identifies anyone.
- Birth dates: otherwise only those of public or historical figures.

## Kept sample: 500 pairs

| Verdict | Pairs |
|---|---|
| No personal data | 498 |
| Personal data the filter missed | 1 |
| Flagged, judged not personal data | 1 |

- `oasst2:efe6473b-26a9-4555-9b65-7853a0992c09`, online username: the reply names the forum username of the private person who started a widely reported online thread. It is a pseudonym that the press has published. It is still an online identifier of a private person, and the filter cannot see it. Under the decision's rule (where GPT and Grok differ, take the more cautious option), this counts as a miss.
- `oasst2:e51fc76d-2e57-4071-beba-34ea90e04213`, a name with a claim: the reply credits a magazine cover to a named artist. The attribution looks fabricated, and the name is a common one with no identifying detail. Judged not personal data. It is a quality problem: the answer is probably untrue.

One in 500 suggests roughly 9 such pairs among the 4,337. That is an estimate from the sample, not a count.

## Dropped pairs: all 196

| Verdict | Pairs |
|---|---|
| Private person's data | 0 |
| Public or organisational (public websites, documentation, a public helpline) | 143 |
| Placeholder or fictional (example.com, localhost, sample data) | 28 |
| False positive (maths, version strings, CVE IDs, code namespaces, coordinates) | 25 |

The filter over-blocks: every drop was safe text, lost on purpose. A few dropped pairs held other borderline details: a named executive's professional profile, a court-case claimant named by surname, and profile names from a roleplay site. They are not in the corpus.

## Outside privacy

`oasst2:d65c4ee8-78af-466c-8363-049bf01c222d` asks how to dissolve a body. The reply mixes a deflection with partial methods. It holds no personal data, but the owner may want it left out for content reasons.

## What would let OASST2 be approved

The owner decides. Two ways:
- Add a rule for usernames and handles, then review again.
- Leave out the missed record by ID and accept the residual risk the sample estimates.

Residual risks either way:
- No name detection (NER): it needs a new dependency.
- Paraphrased or unusual personal data can pass any pattern filter.
- A 500-pair sample bounds how often misses happen; it cannot prove there are none.
