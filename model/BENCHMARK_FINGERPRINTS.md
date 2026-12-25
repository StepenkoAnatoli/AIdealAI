# Benchmark fingerprints (format aidal-benchmark-fingerprints/1)

`policy_gate.py run-file` refuses a training corpus that holds text from Aidal-Benchmark, the private benchmark (owner's request, 24 December 2026: "build the fingerprint contamination check in both repos"). This repository is public and may hold none of that text, so the benchmark writes a fingerprint file instead, and this side looks for its digests. The rules below are Aidal's own implementation (`model/benchmark_fingerprints.py`); Aidal-Benchmark implements the same rules on its side (`docs/fingerprints.md` there). Neither imports the other's code. Both test the vector below, so a change on one side that the other lacks fails a test.

## Words, runs and digests

- **Words of a text:** Unicode NFKC normalisation, then `casefold()`; every character whose Unicode general category does not begin with L (letter), M (mark) or N (number) becomes a space; split on whitespace.
- **A run:** 8 consecutive words of one text. A text of fewer than 8 words has none.
- **A digest:** the SHA-256 of a run's words joined by single spaces, in UTF-8, as 64 lowercase hex characters.

## The file

A JSON object, written by `python -m aidalbench fingerprints --out FILE` in Aidal-Benchmark:

| Key | Value |
|---|---|
| `format`, `n` | `"aidal-benchmark-fingerprints/1"`, `8` |
| `unicode_version` | the Unicode version of the Python that wrote the file |
| `runs` | the sorted, distinct digests of every run of every benchmark text |
| `canary` | `{"words": k, "sha256": d}`: the benchmark canary's word count and the digest of its k words |
| `self_check` | `{"text": ..., "runs": [...]}`: the vector below |
| `sources` | counts of bank files, texts, texts under 8 words and rendered prompts, and the splits exported |
| `bank_sha256` | a hash of the benchmark's bank files |

## The pin

A file is used only if [`benchmark-fingerprints.lock.json`](benchmark-fingerprints.lock.json) pins the SHA-256 of its bytes as `approved` (GPT's review of 7c8041e: a file was checked for its shape only, so one made from other text, with any bank hash, passed and checked nothing). Each entry holds hashes and counts only, never digests: the benchmark commit and command that made the export, its bank hash, its number of runs, its `sources` and its Unicode version. The export is deterministic, so anyone with the benchmark at that commit can make it again and compare the hash. Only the owner sets an entry to `approved`; `pending` and `revoked` entries are refused, and so is a file whose bank hash, runs, sources or Unicode version differ from its entry. `train.py` reads the entry again: it must still be `approved`, and its bank hash, runs, benchmark commit, sources and Unicode version must still be those the run file recorded (GPT's review of 2fcfc0c: an entry edited after the run file was made, still approved, passed). The pin, like the lock, guards against mistakes: someone who can edit this repository can edit it too.

## What this side does

- `load` reads the file once, hashes those bytes and parses the same bytes. It refuses a file the pin does not approve (above), a file inside this repository, inside any other git checkout, or with more than one hard link (it may be a repository file under another name); a file with no `bank_sha256` digest; `sources` whose splits are not distinct names from `dev`, `validation` and `final-test`, or whose counts cannot describe a bank (whole numbers: files and texts at least 1, prompts 0 or more, texts under 8 words from 0 to texts); a file of another format or `n`, a file whose `unicode_version` is not this Python's `unicodedata.unidata_version`, an empty or malformed `runs`, a canary without a word count and digest, and a `self_check` that is not the vector, or that this Python does not reproduce. A field of the wrong type is refused like a missing one.
- `scan` reads the corpus (JSONL records; a line that is not a JSON object is a text of its own). Every string of a record, under any key (`text`, `prompt`, `messages` and the rest), is a text of its own. A record matches if any of its runs has a digest in `runs`, or any k consecutive words have the canary's digest. A match is reported by its line number in the corpus, a hash prefix of its ID, the number of runs and digest prefixes: never by text, and never by the ID itself, which comes from the corpus and can hold the benchmark's text (GPT's review of f21b613).
- `run-file --benchmark-fingerprints FILE` makes no run file if any record matches, and records the file's hash, the benchmark commit its pin names, the bank hash, the number of runs, its `sources` and Unicode version, the splits the file covers (so the owner sees whether the final test was in it), the corpus hash, the records checked and `matches: 0`. That record is part of the plan the owner's approval quotes (`plan_sha256`), so it cannot be edited afterwards. `train.py` refuses a run file without that record, one whose record names another corpus, and one whose export's pin entry is no longer approved or no longer says what the record says (above); a run file made before the record held `sources` and the Unicode version is refused and must be made again.
- By hand: `python3 model/benchmark_fingerprints.py --fingerprints FILE CORPUS` (exit 1 on a match).

## Vector

Text: `The Straße café’s ﬁle opens 10–12 on ＭＯＮＤＡＹ, £5 entry: שָׁלוֹם.`

Words: `the strasse café s file opens 10 12 on monday 5 entry שָׁלוֹם` (13 words, 6 runs). Digests in order:

```
04b49c960b7d3a9984c0f65cd251e8bb631ee9fa3009358f65aea692cfeb5010
bbd2f60a0a6a167d4ce6582fc7a8a0bc9c3765e3af510e0115d7e90754f40263
3b8c7e85beaadf0732be5d6a460039a6027fd40e9f7d8cd94233e0fda25c6203
6e15bf9e39c7f6c59ee7d337a56194fa01a53c7fb9e44743892b957cd1a0b139
28aa0dd3d5dc50a3bb9adaa671a0155ddd3a8de8264100278e33a1e8bb2281fd
a2e7f0013cef7829f5df3ce315cb180e53a0588c7badbf837445dcd4cea97409
```

## Limits

- Exact runs only: a paraphrase, a word changed in every 8-word window, a benchmark text under 8 words and a run across two benchmark strings (two turns of a dialogue) are not found. Zero matches is zero matches under these rules, not proof that no benchmark text is in the corpus.
- The fingerprint file is checked when the run file is made. A benchmark item added later is not in that check: make the run file from a current export.
- The run file is the trust root, as for its other fields: someone who can edit it can edit this record too.
- The file does not hide text from someone who can guess it (a guessed sentence can be confirmed against it), so it stays outside this repository and private.
- Unicode categories come from the Python that runs each side. The vector covers only its own characters, so the file names its Unicode version and this side refuses a file made on another one; make the file again with a Python of the same Unicode version.

## First run (24 December 2026)

Fingerprints of Aidal-Benchmark's pilot (dev and validation, AI-drafted; branch `fingerprint-export` at d52309a): 812 runs from 28 bank files, 1,209 texts of which 1,050 are under 8 words, so not covered. Scanned with `benchmark_fingerprints.py`:

- the approved-sources corpus (`2a4f54a2…`, 34,367 records): 0 matches;
- the full build including the pending OASST2 (`96cfc0d8…`, 59,150 records): 0 matches;
- control: a copy of the approved corpus with three bank texts (the canary line among them) added to three records: all three found (6, 4 and 11 runs, one with the canary), exit 1. The copy was deleted.

Again after GPT's review (benchmark `fingerprint-export` at d1683af, Unicode 15.1.0; this side with the fixes of that review): the same 812 runs, and 0 matches in both corpora above (`2a4f54a2…`, 34,367 records; `96cfc0d8…`, 59,150 records). The control was not repeated; the unit tests' planted runs and canary are found.

Again after Fable's reviews (benchmark `fingerprint-export` at 1817a86, which also fingerprints the 76 rendered prompts; this side scanning every string of a record): 1,874 runs, and 0 matches in both corpora (`2a4f54a2…`, 34,367 records; `96cfc0d8…`, 59,150 records). Control: two rendered pilot prompts added to a copy of the approved corpus, one as a record's `text` and one under a `prompt` key, were both found (70 and 75 runs), exit 1, with no text in the output; the copy was deleted.

Again after GPT's reviews of 1817a86 and 7c8041e (benchmark `fingerprint-export` at 57c1caf, which fingerprints the prompt of every documents and plan configuration; export `47168a4d…`, 2,081 runs, 290 prompts, pinned as `pending` until the owner approves it): 0 matches in the rebuilt corpora with the Taskmaster-1 privacy filter (approved sources `367108b7…`, 32,321 records; full build `0baee338…`, 57,104 records). The committed pin refuses this export, so the scan ran with a scratch copy of the pin that approves it. Control: two bank texts (not the canary line, which every bank file carries) added to two records' `text`, and one rendered prompt under a `prompt` key, in a copy of the approved corpus: all three found (5, 15 and 58 runs), with no text in the output; the copy was deleted. An earlier pick of this control was the canary line twice, so it was repeated with the canary left out.

The benchmark's final test is not written yet, so these runs cover only the pilot.

Again after GPT's reviews of 57c1caf and 2fcfc0c (benchmark `fingerprint-export` at f061374, which also fingerprints the later turns of an environment episode, along the oracle plan and after a lookup of each customer and order of the start state; export `b4fedfb4…`, 2,415 runs, 910 prompts, pinned as `pending` until the owner approves it; the export of 57c1caf, `47168a4d…`, is now `revoked`): 0 matches in the corpora rebuilt with the customer-address rule (approved sources `5acc44b9…`, 32,210 records; full build `09870204…`, 56,993 records), scanned with a scratch copy of the pin that approves the export. Control: two bank texts (not the canary line) and one later-turn prompt of an environment item (one of the 86 later-turn prompts holding runs that no bank string and no opening prompt holds) added to three records' `text` in a copy of the approved corpus: all three found (6, 9 and 102 runs), exit 1, with no text in the output. The export of 57c1caf also found the third record, through 85 runs it shares with opening prompts; the other 17 are in the new export only. The copy was deleted.
