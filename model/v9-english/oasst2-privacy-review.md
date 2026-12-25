# OASST2 privacy review for v9-C (24 December 2026)

Decision 1 of the owner's v9-C decisions: approve OASST2 once a privacy check passes. The builder drops every pair holding an email address, phone number, URL, IP address or ID-like number. Then a review reads 500 random kept pairs and every dropped pair. If the review finds personal data the filter missed, OASST2 stays pending.

The review ran in three passes. Pass 1 read the first filter's results. Pass 2 followed GPT's review of `7400692`, which found the first filter too narrow; it widened the filter and read what changed (see "Pass 2" below). Pass 3 followed the break test of `d7ba0a9`, which fixed four gaps in the filter, and read what changed (see "Pass 3" below).

**Result: OASST2 stays `pending`.** One of the 500 kept pairs names a private person's online username. The filter has no rule for usernames, so this is personal data it missed.

This report names records by ID and gives counts and categories only. It quotes no record text and no personal data. The per-record lists are in [`oasst2-privacy-review.json`](oasst2-privacy-review.json).

## What was reviewed

- Source: `oasst2-v9` at revision `179dd21fc55192153d94adb0e0ce8f69e222bf75`, file sha256 `a9f240c4…`, as the lock pins it.
- Built with `build_v9_english.py build --sources oasst2-v9 --exclude model/v9-english/excluded.json`.
- 4,533 pairs pass the earlier rules. The privacy filter (`private_data`, as fixed in pass 3) drops 209, leaving 4,324.
- Records dropped, by the kind the filter found (a record can have several kinds): url 186, id 10, phone 9, ip 6, email 6.
- Kept sample: the sorted IDs of the 4,337 pairs the first filter kept, shuffled with `random.Random(2026)`; the first 500 that the current filter still keeps.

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

One in 500 suggests roughly 9 such pairs among the 4,324. That is an estimate from the sample, not a count.

## Dropped pairs: all 209

| Verdict | Pairs |
|---|---|
| Private person's data | 0 |
| Public or organisational (public websites, documentation, a public helpline) | 145 |
| Placeholder or fictional (example.com, localhost, sample data) | 28 |
| False positive (maths, version strings, CVE IDs, code namespaces, file names, coordinates, code) | 36 |

The filter over-blocks: every drop was safe text, lost on purpose. A few dropped pairs held other borderline details: a named executive's professional profile, a court-case claimant named by surname, and profile names from a roleplay site. They are not in the corpus.

## Pass 2: the wider filter

GPT's review of `7400692` found the first filter too narrow. It knew 21 domain suffixes and needed 9 digits for a phone number. The filter now:
- finds a bare domain under any ICANN top-level domain. The list is `model/tlds.txt`, from the Public Suffix List (MPL 2.0), with its version and hash in the file. It does not count a name followed by `(` (a call). Inside markdown code, where `a.name` is an attribute, it looks only where a domain can stand: in quoted strings and JavaScript template literals (not their `{…}` or `${…}` interpolations), in every name after nginx's `server_name` up to its `;`, in the values of a fence tagged as a config language (yaml, ini, toml, conf, env, nginx…), with or without a trailing comment, and at any domain under `.com`, `.org`, `.net`, `.edu`, `.gov`, `.mil` or `.int`. This narrower code rule came from GPT's reviews of `a2419a6` (skipping all code hid `PERSONAL_SITE = "my-private-domain.com"`) and `3cf52de` (trailing comments, several server names, template literals). It drops no further pair at the pinned revision, so the counts below are unchanged;
- counts 7 or 8 grouped digits as a phone number after a word such as "call", "mobile" or "number", or with a leading `+` or `(`. It never counts a year range, a date, a decimal or a number grouped in thousands.

What changed, all read by the session that wrote the filter:
- **16 new drops:** 14 false positives (file names such as a script name, and code outside markdown code) and 2 public (a public agency's website, and the names of two public chat products). None is a private person's data.
- **2 pass-1 drops are now kept:** a module path inside code, and a decimal in brackets. Pass 1 had judged both false positives.
- **2 of the 500 sampled pairs are now dropped.** They are replaced by the next 2 in the same seeded order, and both replacements hold no personal data. The flagged pairs are unchanged.

Measured on the 4,337 pairs the first filter kept: the full top-level-domain list without the code rules would have matched 75 pairs, nearly all code. The 7-and-8-digit phone rule matches none of them; every candidate was a year range or a date.

## Pass 3: the break test's fixes

The break test of `d7ba0a9` found four gaps, each shown by a test that failed first:
- The build filtered each pair after putting it on one line, so the rules that read a fence line by line (config values, `server_name` over several lines) never matched. Each pair is now filtered as written.
- A phone number with an extension (`x89`, `ext. 12`), en dashes, underscores, or after `Mob.` was missed.
- A domain or email with letters beyond ASCII (an accented name, a Cyrillic top-level domain) was missed. `model/tlds.txt` now adds the 160 IDN top-level domains from the same Public Suffix List version.
- A backtick used as an apostrophe, or ``` in mid-line with nothing to close it, was read as code, hiding the prose after it.

What changed, all read by the session that wrote the fixes:
- **1 new drop:** a false positive: Python code written between single backticks over several lines, so it is no longer read as code. No personal data.
- **2 pass-1 drops are now kept:** a magic square and a nutrition table, whose digits on separate lines ran together once the text was on one line. Pass 1 had judged both false positives.
- **1 drop changed kinds** (`oasst2:a677ecef…`, url only now, as the same digits no longer run together); it stays dropped, a placeholder.
- The 500 sampled pairs are all still kept, and the flagged pairs are unchanged. The new phone, IDN and code rules found nothing else in the pinned file.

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
