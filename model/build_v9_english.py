#!/usr/bin/env python3
"""Build v9-C's English corpus from the five sources model/datasets.lock.json lists for it.

The owner's decision (23 December 2026): English first, Hebrew later (POLICY.md). Sources:
  oasst2-v9     OASST2's ready messages, Apache-2.0: an English prompt that opens a conversation and its
                reply ranked first (rank 0), both recorded as written by people (synthetic=false, no
                model_name: absent or empty on every English row of the pinned file, counted 23
                December 2026), not deleted and passed in review (review_result=true), and no reply
                that speaks as another AI. A pair holding an email address, phone number, URL, IP
                address or ID-like number is dropped (private_data; the owner's v9-C decision, 24
                December 2026), and counts.json lists it by ID and category only.
  abcd-v9       ABCD's 10,042 human-to-human customer-service dialogues (MIT, repository licence):
                customer and agent turns, the system's action lines left out.
  gutenberg-v9  Project Gutenberg books in English, public domain in the USA by the book's own record,
                and every contributor in the catalog and in that record (author, translator, editor,
                illustrator...) dead by 1955, so also free in
                Israel, where copyright lasts 70 years after the author's death. The Project Gutenberg
                header, licence and every line naming it are removed. Books come from the PGLAF mirror,
                2 seconds apart (gutenberg.org/policy/robot_access.html asks robots not to use the site).
  taskmaster1-v9  Taskmaster-1's self-dialogs and spoken dialogs (CC BY 4.0, Google LLC), copied from a
                clone at a pinned commit; turns with no speaker are left out. Added by the owner, 23 December.
                A dialogue holding personal data, as for OASST2, or a customer turn giving the customer's
                own street address, is dropped and listed in counts.json (the owner's decision, 24 December
                2026; the addresses, GPT's review of b11aa03).
  multiwoz22-v9 MultiWOZ 2.2's dialogues, utterances only (which licence covers the data is open: MIT
                toolkit, Apache 2.0 on the author's card), copied from a clone at a pinned commit.

  python3 model/build_v9_english.py pin --raw model/build/v9-english/raw --abcd /path/to/abcd/clone \
      --taskmaster /path/to/Taskmaster/clone --multiwoz /path/to/multiwoz/clone
      downloads each source at a fixed revision and records the revision and file hashes in
      datasets.lock.json; the statuses stay "pending" until the owner approves them. A source
      already pinned keeps its revision, and every file must match its recorded hash, whether
      kept on disk or fetched again; to pin a newer version, remove its hashes from the lock first.
      Files from a clone (ABCD, Taskmaster-1, MultiWOZ) are read from its commit, not its working tree.
      Every source is checked before any copy on disk is replaced or the lock is written, so a refusal
      changes neither
  python3 model/build_v9_english.py build --raw model/build/v9-english/raw --out model/build/v9-english
      [--sources oasst2-v9,taskmaster1-v9,gutenberg-v9]
      checks every chosen source's files (all five by default) against the lock and writes
      corpus.records.jsonl and counts.json; then
      python3 model/check_v9_overlap.py <corpus>, and build again with --exclude <overlap.json>
      if it found benchmark text
  python3 model/build_v9_english.py tokens --out model/build/v9-english
      trains a 6,000-piece tokenizer on the corpus as train.py would, and counts its tokens per source
  python3 model/build_v9_english.py sample --corpus model/build/v9-english/corpus.records.jsonl \
      --tokenizer model/build/v9-english/count-tokenizer.model --out model/build/v9-english/arms
      the v9-C first experiment (the owner's decision, 24 December 2026): sets aside 20% of each dialogue
      source's tokens, whole groups with their numbered copies and near-duplicates, as one holdout every
      arm shares; then samples each arm (--mix books/dialogue, 80/20 and 60/40 by default) to one token
      budget, the dialogue the holdout leaves / the largest dialogue share (0.8 x dialogue / 0.4). Writes
      holdout.records.jsonl, arm-80-20.records.jsonl, arm-60-40.records.jsonl and arms.json

It reads no benchmark text. Standard library only, except `tokens` (sentencepiece).
"""
import argparse
import collections
import csv
import fnmatch
import gzip
import hashlib
import json
import os
import random
import re
import shutil
import time
import urllib.error
import urllib.request
from pathlib import Path

import policy_gate

OASST2_REPO = "OpenAssistant/oasst2"
OASST2_FILE = "2023-11-05_oasst2_ready.messages.jsonl.gz"
ABCD_FILE = "abcd_v1.1.json.gz"
CATALOG = "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv"
MIRROR = "https://gutenberg.pglaf.org/cache/epub/{n}/pg{n}.{ext}"
LAST_DEATH = 1955  # dead by 1955: 70 years after the death have passed by the end of 2025
CHUNK = 6000
SOURCES = ("oasst2-v9", "abcd-v9", "gutenberg-v9", "taskmaster1-v9", "multiwoz22-v9")
# the sources pinned from a git clone at a fixed commit: their folder under raw/ and the files taken
CLONES = {"taskmaster1-v9": ("taskmaster1", "google-research-datasets/Taskmaster",
                             ["TM-1-2019/self-dialogs.json", "TM-1-2019/woz-dialogs.json"]),
          "multiwoz22-v9": ("multiwoz22", "budzianowski/multiwoz", "data/MultiWOZ_2.2/*/dialogues_*.json")}
# Personal data an OASST2 pair may not hold (the owner's v9-C decision, 24 December 2026). Each kind is looked
# for in turn, and what one finds is blanked before the next looks, so a URL's digits are not also a phone.
DASHES = "\\-\u2010-\u2015\u2212"  # a hyphen, the Unicode hyphens and dashes, and the minus sign, for a [ ] class
TLD_FILE = Path(__file__).resolve().parent / "tlds.txt"  # the ICANN TLDs of the Public Suffix List (MPL 2.0)
TLD_SET = frozenset(l.strip().lower() for l in TLD_FILE.read_text(encoding="utf-8").split("\n")
                    if l.strip() and not l.startswith("#"))
_TLDS = "|".join(sorted(TLD_SET, key=len, reverse=True))
# a domain label: letters (any script) and digits, and hyphens; not an underscore (break test of d7ba0a9: ASCII only
# hid an internationalised name)
LABEL = r"(?:[^\W_]|-)+"
PRIVATE = (("email", re.compile(rf"[\w.+-]+@{LABEL}(?:\.{LABEL})*\.[^\W\d_]{{2,}}")),
           ("url", re.compile(r"\b(?:https?|ftp)://\S+|\bwww\.[A-Za-z0-9-]+\.\S+", re.I)),
           # a bare domain (any ICANN TLD); in markdown code only where it can be one (_code_view)
           ("bare", re.compile(rf"(?<![\w.@-])(?=[\w-]*[^\W\d_]){LABEL}(?:\.{LABEL})*\.(?:{_TLDS})\b"
                               r"(?:/\S*)?(?![.-]?\w|\()", re.I)),  # not a call: a.run(
           ("ip", re.compile(r"(?<![\w.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?!\.?\d|\w)|"
                             r"(?<![\w:])(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}(?![\w:])|"
                             r"(?<![\w:])(?:[0-9A-Fa-f]{1,4}:)+:(?:[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4})*)?(?![\w:])")),
           ("id", re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)|(?<![\d.,])\d{9,}(?!\d)")),  # an SSN, a long number
           # grouped digits: a phone or a card. Separators include Unicode dashes and _; an extension (x12, ext. 12)
           # may follow; a letter and a dot (Mob.) may come before, a digit and a dot (a decimal) may not
           ("phone", re.compile(rf"(?<![\w+])(?<!\d[.,])\+?\(?\d[\d ().{DASHES}_]{{4,}}\d\)?"
                                r"(?=(?:\s?(?:x|ext\.?)\s?\d{1,6})?(?!\w))")))
# fenced and inline markdown code, as CommonMark 0.31.2 reads it (break test of d7ba0a9): a fence opens at a line's
# start (up to 3 spaces in), and runs to its closing ``` or the end; ``` in mid-line only with a closing ```. Two
# departures, both toward reading less as code: inline code in single backticks stays on one line (CommonMark lets it
# cross a line ending), and a backtick between two letters or digits (it`s) is an apostrophe (CommonMark pairs it)
_EDGE = r"(?:(?<![^\W_])`|`(?![^\W_]))"
CODE = re.compile(r"(?m)(?:^|(?<=^ )|(?<=^  )|(?<=^   ))```.*?(?:```|\Z)|```.*?```|"
                  rf"(?<!`){_EDGE}(?!`)[^`\n]*(?<!`){_EDGE}(?!`)", re.S)
# in code, a.name is an attribute and a.run( a call: a domain is looked for only in quoted strings, under the
# classic suffixes (which code does not use), after nginx's server_name, and in the values (key: value,
# key = value) of a fence tagged as a config language (GPT's review of a2419a6)
CODE_QUOTED = re.compile(r'"([^"\n]{1,300})"|\'([^\'\n]{1,300})\'')
CODE_TEMPLATE = re.compile(r"`([^`\n]{1,300})`")  # a JavaScript template literal, looked for inside a fence only
# a value may be followed by a comment (# or ;, or // in some formats); nginx's server_name takes several names,
# over lines, up to its ; (GPT's review of 3cf52de)
CODE_CONFIG = re.compile(r'(?m)^[ \t]*[\w.-]+[ \t]*[:=][ \t]*([^\s#;,(){}\[\]"\'`]+)[ \t]*[;,]?[ \t]*'
                         r'(?:(?:#|;|//)[^\n]*)?$')
CODE_SERVER = re.compile(r"\bserver_name[ \t]+([^;`{}]{1,1000})")
INTERPOLATION = re.compile(r"\$?\{[^{}\n]*\}\.?")  # {a.name}, ${user}: code; with the dot after it, so
                                                    # ${user}.example.io leaves example.io to be found
CONFIG_LANGS = {"yaml", "yml", "ini", "toml", "conf", "cfg", "config", "properties", "env", "dotenv", "nginx",
                "apache", "apacheconf", "hosts", "dns", "zone"}
CODE_CLASSIC = re.compile(r"(?<![\w.@-])(?=[\w-]*[A-Za-z])[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:com|org|net|edu|gov|mil|int)\b"
                          r"(?:/\S*)?(?![.-]?\w|\()", re.I)


def _code_view(code):
    """A markdown code span with everything blanked (same length) except where a domain can stand."""
    out = [" "] * len(code)
    for m in CODE_CLASSIC.finditer(code):
        out[m.start():m.end()] = code[m.start():m.end()]
    tag = re.match(r"```[ \t]*([\w.+-]*)", code)
    config = tag is not None and tag.group(1).lower() in CONFIG_LANGS

    def show(m, g):  # a group of m, without its interpolations
        out[m.start(g):m.end(g)] = code[m.start(g):m.end(g)]
        for e in INTERPOLATION.finditer(code, m.start(g), m.end(g)):
            out[e.start():e.end()] = " " * (e.end() - e.start())

    if code.startswith("```"):  # inside the fence only: its own backticks are not a template literal
        for m in CODE_TEMPLATE.finditer(code, 3, len(code) - 3 if code.endswith("```") else len(code)):
            show(m, 1)
    for pattern in (CODE_QUOTED, CODE_SERVER, *([CODE_CONFIG] if config else [])):
        for m in pattern.finditer(code):
            for g in range(1, (m.lastindex or 0) + 1):
                if m.group(g):
                    show(m, g)
    return "".join(out)


PHONE_CUE = re.compile(r"\b(?:call|phone|tel|telephone|ring|mobile|cell|fax|whatsapp|text|sms|number|contact|reach|"
                       r"dial)\b[^\n]{0,25}$", re.I)
NOT_PHONE = re.compile(rf"\d+\.\d+|(?:1[5-9]|20)\d\d\s*[{DASHES}]\s*(?:1[5-9]|20)\d\d|\d{{4}}-\d{{2}}-\d{{2}}|\d{{1,3}}(?: \d{{3}})+")


def _short_phone(text, m):
    """A 7- or 8-digit run counts as a phone number only after a word such as "call" or "mobile", or with a
    leading + or (; and never when it is a year range, a date, a decimal or a number grouped in thousands."""
    hit = m.group()
    if not re.search(rf"[ (){DASHES}._]", hit) or NOT_PHONE.fullmatch(hit.strip("()")):
        return False
    return hit.startswith(("+", "(")) or bool(PHONE_CUE.search(text[max(0, m.start() - 40):m.start()]))


def private_data(text):
    """The kinds of personal data in `text` (sorted): email, phone, url, ip, id."""
    found, rest = set(), str(text)
    for kind, pattern in PRIVATE:
        spans = []
        where = CODE.sub(lambda c: _code_view(c.group()), rest) if kind == "bare" else rest  # same offsets
        for m in pattern.finditer(where):
            hit, digits = m.group(), sum(c.isdigit() for c in m.group())
            if kind == "ip" and ":" in hit and not any(c.isdigit() for c in hit):
                continue  # a::b is a name, not an address
            if kind == "phone":
                if digits < 7 or re.fullmatch(r"\(?\d+\.\d+\)?", hit) or (digits < 9 and not _short_phone(rest, m)):
                    continue  # a date, a score, a decimal, or a short number with nothing to say it is a phone
                found.add("id" if digits >= 13 else "phone")  # 13 digits and more: a card or account number
            else:
                found.add("url" if kind == "bare" else kind)
            spans.append(m.span())
        for a, z in reversed(spans):
            rest = rest[:a] + " " + rest[z:]
    return sorted(found)


STREET = re.compile(r"\b\d{1,5}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][a-z]+\s+){1,3}(?:St|Street|Ave|Avenue|Rd|Road|Blvd|"
                    r"Boulevard|Dr|Drive|Ln|Lane|Way|Ct|Court|Pl|Place|Pkwy|Parkway)\b", re.I)
OWN_PLACE = re.compile(r"\b(?:i'?m at|i am at|we are at|we're at|my (?:home|house|address|apartment|place)|i live|"
                       r"deliver(?:ed|y)? (?:it )?to|pick (?:me|us) up (?:at|from)|from my|address is)\b", re.I)


def customer_address(text):
    """Whether a customer's turn gives a street address as where they are, live or want something delivered: a
    street address (a number, one to three words and a street type) with "I'm at", "my home", "I live",
    "deliver to", "pick me up at" or the like in the 50 characters before it. The pattern scan of the
    kept Taskmaster-1 dialogues (taskmaster1-privacy-check.md) found 111 such dialogues; GPT's review of b11aa03
    asked for them to be dropped or kept by decision, and they are dropped. A business's address, with no such
    words before it, stays."""
    return any(OWN_PLACE.search(text[max(0, m.start() - 50):m.start() + 5]) for m in STREET.finditer(text))


OTHER_AI = re.compile(r"\b(as an ai|i am an ai|i'm an ai|language model|chatgpt|gpt-?\d|openai|anthropic|claude)\b", re.I)


def clean(text):
    return " ".join(str(text).split())


def oasst2_pairs(path, dropped=None):
    """(reply id, prompt, reply) for each English prompt and its top-ranked human English reply. A pair that
    holds personal data (private_data) is left out and, when `dropped` is a list, added to it as (reply id,
    kinds)."""
    msgs = {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                m = json.loads(line)
                msgs[m["message_id"]] = m

    def human(m):  # each condition must be recorded, not merely absent (GPT's advice on the pending sources)
        return (m.get("lang") == "en" and m.get("synthetic") is False and m.get("deleted") is False
                and m.get("review_result") is True and not m.get("model_name"))

    for m in msgs.values():
        parent = msgs.get(m.get("parent_id") or "")
        if m.get("role") != "assistant" or not parent or parent.get("role") != "prompter":
            continue
        if parent.get("parent_id"):  # a follow-up: its reply would be learnt without the turns before it
            continue
        if not (human(m) and human(parent)) or m.get("rank") != 0:  # ranked first, not merely unranked
            continue
        q, a = clean(parent["text"]), clean(m["text"])
        if 10 <= len(q) <= 600 and 20 <= len(a) <= 2400 and not OTHER_AI.search(q + " " + a):
            # filtered as written, with its line breaks: clean() puts a fence's lines on one line (break test of d7ba0a9)
            kinds = sorted(set(private_data(str(parent["text"]))) | set(private_data(str(m["text"]))))
            if kinds:
                if dropped is not None:
                    dropped.append((m["message_id"], kinds))
                continue
            yield m["message_id"], q, a


def abcd_dialogues(path):
    """(conversation id, text) with the customer's and agent's turns; the action lines are the system's."""
    with gzip.open(path, "rt", encoding="utf-8") as f:
        data = json.load(f)
    for split in ("train", "dev", "test"):
        for c in data[split]:
            turns = [f"{who.capitalize()}: {clean(text)}" for who, text in c["original"] if who in ("customer", "agent")]
            if turns:
                yield str(c["convo_id"]), "\n".join(turns)


def _turns(pairs):
    """Customer/Agent lines; empty when either side never speaks, since that is not a dialogue."""
    lines = [f"{'Customer' if who == 'USER' else 'Agent'}: {clean(text)}" for who, text in pairs
             if who in ("USER", "ASSISTANT", "SYSTEM") and clean(text)]
    sides = {line.split(":", 1)[0] for line in lines}
    return "\n".join(lines) if sides == {"Customer", "Agent"} else ""


def taskmaster_dialogues(path, dropped=None):
    """(conversation id, text) from a Taskmaster-1 file; turns with no speaker are left out. An id the file
    gives to several dialogues (woz-dialogs.json at the pinned commit has one used six times) is numbered
    #1, #2... in file order, so every record keeps an id of its own. A dialogue with personal data
    (private_data) in any turn it keeps, or a customer turn giving the customer's own street address
    (customer_address, kind "address"), is left out and, when `dropped` is a list, added to it as (id, kinds):
    the owner's decision of 24 December 2026, after the Fable security review found Taskmaster-1 approved
    with no privacy filter, and GPT's review of b11aa03 for the addresses."""
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    uses, seen = collections.Counter(d["conversation_id"] for d in rows), collections.Counter()
    for d in rows:
        cid = d["conversation_id"]
        seen[cid] += 1
        did = f"{cid}#{seen[cid]}" if uses[cid] > 1 else cid
        pairs = [(u.get("speaker"), u.get("text", "")) for u in d["utterances"]]
        text = _turns(pairs)
        if not text:
            continue
        # each turn as written, as for OASST2 (break test of d7ba0a9: clean() changes what the filter sees)
        kinds = {k for who, t in pairs if who in ("USER", "ASSISTANT", "SYSTEM") for k in private_data(str(t))}
        kinds = sorted(kinds | ({"address"} if any(who == "USER" and customer_address(str(t)) for who, t in pairs) else set()))
        if kinds:
            if dropped is not None:
                dropped.append((did, kinds))
            continue
        yield did, text


def multiwoz_dialogues(path):
    """(dialogue id, text) from a MultiWOZ 2.2 file: the utterances only, not the dialogue-act annotations
    (dialog_acts.json, partly filled in by a T5 model and checked by people)."""
    for d in json.loads(Path(path).read_text(encoding="utf-8")):
        text = _turns((t.get("speaker"), t.get("utterance", "")) for t in d["turns"])
        if text:
            yield d["dialogue_id"], text


def _death(person):
    """The death year of one catalog person ("Austen, Jane, 1775-1817 [Editor]"), BCE as negative, or None."""
    person = re.sub(r"\[[^\]]*\]", "", person).strip()
    m = re.search(r",\s*[^,]*-\s*(\d{1,4})\??\s*(BCE)?\s*$", person)
    if not m:
        return None
    return -int(m.group(1)) if m.group(2) else int(m.group(1))


def eligible(row):
    """An English text whose every listed person died by LAST_DEATH (unknown years are refused)."""
    if row.get("Type") != "Text" or row.get("Language") != "en":
        return False
    people = [p for p in (row.get("Authors") or "").split(";") if p.strip()]
    deaths = [_death(p) for p in people]
    return bool(people) and all(d is not None and d <= LAST_DEATH for d in deaths)


def contributors_dead_by(rdf, year=LAST_DEATH):
    """(ok, reason): every contributor in the book's own record (author, translator, editor, illustrator and
    the other roles) has a death year no later than `year`. A contributor with no year, or named only by
    reference, is refused, and so is a record with no contributor (GPT's review of 27eb5a4)."""
    role = r"dcterms:creator|dcterms:contributor|marcrel:\w+"
    roles = re.findall(rf"<({role})>(.*?)</\1>", rdf, re.S)
    if re.search(rf"<(?:{role})\s+rdf:resource=", rdf):
        return False, "a contributor named only by reference"
    if not roles:
        return False, "no contributor in its record"
    placed = sum(len(re.findall(r"<pgterms:agent\b", block)) for _, block in roles)
    if placed != len(re.findall(r"<pgterms:agent\b", rdf)):  # GPT's re-review of afdba40: fail closed
        return False, "a person under a role this check does not read"
    for role, block in roles:
        agents = re.findall(r"<pgterms:agent\b.*?</pgterms:agent>", block, re.S)
        if not agents:
            return False, f"{role} without a recorded person"
        for a in agents:
            m = re.search(r"<pgterms:deathdate[^>]*>\s*(-?\d+)\s*</pgterms:deathdate>", a)
            if not m:
                return False, f"{role} with no death year"
            if int(m.group(1)) > year:
                return False, f"{role} died in {m.group(1)}"
    return True, ""


def public_domain_in_the_us(rdf):
    m = re.search(r"<dcterms:rights>([^<]*)</dcterms:rights>", rdf)
    return bool(m) and m.group(1).strip() == "Public domain in the USA."


START = re.compile(r"^\*\*\* ?START OF (?:THE|THIS) PROJECT GUTENBERG E-?BOOK.*$", re.I | re.M)
END = re.compile(r"^\*\*\* ?END OF (?:THE|THIS) PROJECT GUTENBERG E-?BOOK.*$", re.I | re.M)


def gutenberg_body(text):
    """The book between Project Gutenberg's start and end markers, without any line that names it."""
    start, end = START.search(text), END.search(text)
    if not start or not end or end.start() < start.end():
        raise ValueError("no Project Gutenberg start and end markers")
    body = text[start.end():end.start()]
    lines = [l for l in body.splitlines() if "gutenberg" not in l.lower()]
    return "\n".join(lines).strip()


def book_records(n, body):
    """Records of at most CHUNK characters, whole paragraphs where they fit, all in the book's group."""
    pieces = []
    for para in re.split(r"\n\s*\n", body):
        para = clean(para)
        while len(para) > CHUNK:
            cut = para.rfind(" ", 0, CHUNK)
            cut = cut if cut > 0 else CHUNK
            pieces.append(para[:cut])
            para = para[cut:].strip()
        if para:
            pieces.append(para)
    chunks, current = [], ""
    for p in pieces:
        if current and len(current) + 2 + len(p) > CHUNK:
            chunks.append(current)
            current = p
        else:
            current = f"{current}\n\n{p}" if current else p
    if current:
        chunks.append(current)
    return [dict(id=f"gutenberg:{n}:{k}", source="gutenberg-v9", group=f"gutenberg:{n}", repeat=1,
                 source_refs=[f"Project Gutenberg ebook {n}"], text=t) for k, t in enumerate(chunks)]


def _get(url, dest=None):
    with urllib.request.urlopen(url, timeout=120) as r:
        data = r.read()
    if dest:
        Path(dest).parent.mkdir(parents=True, exist_ok=True)
        Path(dest).write_bytes(data)
    return data


def _kept(path, url, recorded):
    """A file's text, as the lock pinned it. A kept copy is used if its bytes are the recorded ones (GPT's
    re-review of afdba40). A missing one is fetched again, 2 seconds after the last request, and then must
    have the recorded bytes too, so a pin cannot change identity because a copy was deleted (GPT's re-review
    of 84282f3). With no recorded hash, the file is fetched and pinned for the first time."""
    path = Path(path)
    if path.exists() and recorded:
        if policy_gate.sha256_file(path) != recorded:
            raise SystemExit(f"Stop: {path.name} is not the file the lock records; it changed after it was pinned.")
        return path.read_text(encoding="utf-8", errors="replace")
    time.sleep(2)
    _get(url, path)
    if recorded and policy_gate.sha256_file(path) != recorded:
        path.unlink()
        raise SystemExit(f"Stop: {path.name} was pinned and is missing here, and the copy fetched again is not the "
                         "pinned file. Restore the pinned copy, or remove its hash from the lock to pin a new one.")
    return path.read_text(encoding="utf-8", errors="replace")



def _git(clone, *args):
    import subprocess
    return subprocess.check_output(["git", "-C", str(clone), *args])


def _committed(clone, commit, files):
    """{name: bytes} of `files` (a list, or a pattern whose * stays within one folder) as committed at `commit`:
    from the commit itself, never the working tree, so an edited or untracked file cannot be recorded under it."""
    if isinstance(files, str):
        names = _git(clone, "ls-tree", "-r", "--name-only", "-z", commit).decode().split("\0")
        files = sorted(n for n in names if n and fnmatch.fnmatchcase(n, files) and n.count("/") == files.count("/"))
    import subprocess
    blobs = {}
    for name in files:
        try:
            blobs[name] = _git(clone, "cat-file", "blob", f"{commit}:{name}")
        except subprocess.CalledProcessError:
            raise SystemExit(f"Stop: {name} is not in {clone} at commit {commit[:12]}; commit it or check out the commit that has it.")
    return blobs


def _place(path, data):
    """Write `data` to `path` through a temporary file, so a failure never leaves a half-written copy."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _checked_clone(entry, clone, files):
    """(commit, {name: bytes}, {name: sha256}) of `files` (a list or a pattern) as committed at the clone's HEAD.
    Once pinned, the clone must be at the pinned commit and its files must be the pinned ones. Writes nothing."""
    commit = _git(clone, "rev-parse", "HEAD").decode().strip()
    recorded = entry.get("files") or {}
    if recorded and entry.get("revision") != commit:
        raise SystemExit(f"Stop: {clone} is at {commit[:12]}, not the pinned commit {str(entry.get('revision'))[:12]}; "
                         "check that commit out, or remove the source's hashes from the lock to pin a new one.")
    blobs = _committed(clone, commit, files)
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in blobs.items()}
    if not hashes:
        raise SystemExit(f"Stop: {clone} has none of the files at {commit[:12]}.")
    if recorded and set(recorded) != set(hashes):
        raise SystemExit(f"Stop: {clone} has other files than the pinned ones.")
    for name in hashes:
        if recorded and hashes[name] != recorded[name]:
            raise SystemExit(f"Stop: {name} at the pinned commit is not the pinned file.")
    return commit, blobs, hashes


def _pin_clone(entry, clone, files, dest):
    """Copy `files` as committed at the clone's HEAD into `dest`, and record the commit and their hashes in
    `entry`. Everything is checked before anything is written, so a refusal leaves `entry` and the copies
    already in `dest` as they were."""
    commit, blobs, hashes = _checked_clone(entry, clone, files)
    for name, data in blobs.items():
        _place(Path(dest) / name, data)
    entry.update(revision=commit, files=hashes)


def _write_lock(lock):
    tmp = policy_gate.LOCK_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, policy_gate.LOCK_PATH)


def pin(raw, abcd_clone, books, seed, clones=None):
    """Two phases (GPT's re-review of 032292e): first every source is checked, then the copies from the clones
    are written and, last, the lock. A refusal anywhere replaces no copy and leaves the lock as it was; the only
    files phase one can add are OASST2 and Gutenberg files missing from `raw`, fetched and checked by `_kept`."""
    raw = Path(raw)
    writes, updates = [], []  # phase two: (path, bytes) to place, then (entry, fields) to record
    lock = json.loads(policy_gate.LOCK_PATH.read_text(encoding="utf-8"))
    d = lock["datasets"]
    # a pinned revision and file stay pinned: no newer upstream version replaces them silently
    o = d["oasst2-v9"]
    recorded = (o.get("files") or {}).get(OASST2_FILE)
    rev = o.get("revision") if recorded else json.loads(_get(f"https://huggingface.co/api/datasets/{OASST2_REPO}"))["sha"]
    raw.mkdir(parents=True, exist_ok=True)
    _kept(raw / OASST2_FILE, f"https://huggingface.co/datasets/{OASST2_REPO}/resolve/{rev}/{OASST2_FILE}", recorded)
    o.update(revision=rev, files={OASST2_FILE: policy_gate.sha256_file(raw / OASST2_FILE)})
    a = d["abcd-v9"]
    commit = _git(abcd_clone, "rev-parse", "HEAD").decode().strip()
    recorded = (a.get("files") or {}).get(ABCD_FILE)
    if recorded and a.get("revision") != commit:
        raise SystemExit(f"Stop: the ABCD clone is at {commit[:12]}, not the pinned commit {str(a.get('revision'))[:12]}; "
                         "check that commit out, or remove ABCD's hash from the lock to pin a new one.")
    data = _committed(abcd_clone, commit, [f"data/{ABCD_FILE}"])[f"data/{ABCD_FILE}"]  # the commit's bytes
    if recorded and hashlib.sha256(data).hexdigest() != recorded:
        raise SystemExit(f"Stop: {ABCD_FILE} at the pinned commit is not the pinned file.")
    writes.append((raw / ABCD_FILE, data))
    updates.append((a, dict(revision=commit, files={ABCD_FILE: hashlib.sha256(data).hexdigest()})))
    for source, clone in (clones or {}).items():
        folder, _, files = CLONES[source]
        commit, blobs, hashes = _checked_clone(d[source], clone, files)
        writes.extend((raw / folder / name, data) for name, data in blobs.items())
        updates.append((d[source], dict(revision=commit, files=hashes)))
    entry = d["gutenberg-v9"]
    old_files, old_meta = entry.get("files", {}), entry.get("metadata", {})
    kept = raw / "pg_catalog.csv"  # reused when its bytes are the recorded ones: a newer catalog draws other books
    recorded = old_meta.get("pg_catalog.csv") or (entry.get("revision") or "").removeprefix("catalog sha256 ") or None
    _kept(kept, CATALOG, recorded)
    catalog = kept.read_bytes()
    rows = [r for r in csv.DictReader(catalog.decode("utf-8").splitlines()) if eligible(r)]
    order = sorted(r["Text#"] for r in rows)
    random.Random(seed).shuffle(order)
    files, skipped = {}, {}
    meta = {"pg_catalog.csv": hashlib.sha256(catalog).hexdigest()}
    books_dir = raw / "gutenberg"
    books_dir.mkdir(parents=True, exist_ok=True)
    for n in order:
        if len(files) >= books:
            break
        rdf, txt = books_dir / f"{n}.rdf", books_dir / f"{n}.txt"
        try:  # a stopped pin is resumed: files already downloaded and recorded are reused
            record = _kept(rdf, MIRROR.format(n=n, ext="rdf"), old_meta.get(f"{n}.rdf"))
            if not public_domain_in_the_us(record):
                skipped[n] = "not public domain in the USA by its record"
                continue
            dead, why = contributors_dead_by(record)
            if not dead:
                skipped[n] = why
                continue
            _kept(txt, MIRROR.format(n=n, ext="txt"), old_files.get(f"{n}.txt"))
        except urllib.error.HTTPError as e:
            if old_files.get(f"{n}.txt") or old_meta.get(f"{n}.rdf"):  # a pinned book is kept or stops the pin
                raise SystemExit(f"Stop: {n}.txt is pinned and missing here, and the mirror refused it (HTTP {e.code}). "
                                 "Restore the pinned copy, or remove its hash from the lock to pin a new book.")
            skipped[n] = f"not on the mirror (HTTP {e.code})"
            continue
        try:
            gutenberg_body(txt.read_text(encoding="utf-8", errors="replace"))
        except ValueError as e:
            skipped[n] = str(e)
            continue
        files[f"{n}.txt"] = policy_gate.sha256_file(txt)
        meta[f"{n}.rdf"] = policy_gate.sha256_file(rdf)
    d["gutenberg-v9"].update(revision=f"catalog sha256 {hashlib.sha256(catalog).hexdigest()}", files=files, metadata=meta,
                             selection={"eligible": len(rows), "seed": seed, "books": books, "skipped": skipped,
                                        "rule": "English text; every person in the catalog's Authors field and "
                                                "every contributor in the book's own record dead by 1955; public "
                                                "domain in the USA by the book's record; shuffled with the seed, "
                                                "first N kept"})
    for path, data in writes:  # phase two: every source passed
        if not (path.exists() and path.read_bytes() == data):
            _place(path, data)
    for entry, fields in updates:
        entry.update(fields)
    _write_lock(lock)
    return {k: len(d[k]["files"]) for k in SOURCES}


def _verified(raw, lock, sources=SOURCES):
    problems = []
    for source in sources:
        entry = lock.get(source, {})
        if not entry.get("files"):
            problems.append(f"{source}: not pinned (run `pin`)")
            continue
        for name, sha in entry["files"].items():
            path = raw / ("gutenberg/" + name if source == "gutenberg-v9" else
                          f"{CLONES[source][0]}/{name}" if source in CLONES else name)
            if not path.exists() or policy_gate.sha256_file(path) != sha:
                problems.append(f"{source}: {name} is not the file the lock records")
            if source != "gutenberg-v9":
                continue
            # the record that made the book eligible is pinned too, and the rules are checked again on it
            rdf_name = name.replace(".txt", ".rdf")
            rdf, recorded = raw / "gutenberg" / rdf_name, entry.get("metadata", {}).get(rdf_name)
            if not rdf.exists() or policy_gate.sha256_file(rdf) != recorded:
                problems.append(f"{source}: {rdf_name} is not the record the lock records")
                continue
            record = rdf.read_text(encoding="utf-8", errors="replace")
            dead, why = contributors_dead_by(record)
            if not public_domain_in_the_us(record) or not dead:
                problems.append(f"{source}: book {name.split('.')[0]} fails the rules: {why or 'not public domain in the USA'}")
    if problems:
        raise SystemExit("Stop: the downloads are not the locked files:\n- " + "\n- ".join(problems))


def locked_refs(lock):
    """{source: the source_refs a record may name}: each one a file the lock pins for that source."""
    refs = {"oasst2-v9": {f"{OASST2_REPO}@{lock['oasst2-v9'].get('revision')}/{n}" for n in lock["oasst2-v9"].get("files", {})},
            "abcd-v9": {f"asappresearch/abcd@{lock['abcd-v9'].get('revision')}/data/{n}" for n in lock["abcd-v9"].get("files", {})},
            "gutenberg-v9": {f"Project Gutenberg ebook {n.split('.')[0]}" for n in lock["gutenberg-v9"].get("files", {})}}
    for source, (_, repo, _) in CLONES.items():
        refs[source] = {f"{repo}@{lock[source].get('revision')}/{n}" for n in lock[source].get("files", {})}
    return refs


def _group_ok(r):
    """The group a record must have for its source: a dialogue is its own group, a book chunk is in its book's
    group, and an OASST2 pair is in the group of its prompt, so no group is split across training and held-out."""
    source, group = r["source"], r.get("group")
    if source in ("abcd-v9", "taskmaster1-v9", "multiwoz22-v9"):
        return group == r["id"]
    if source == "gutenberg-v9":
        n = r["source_refs"][0].removeprefix("Project Gutenberg ebook ")
        return group == f"gutenberg:{n}" and re.fullmatch(rf"gutenberg:{re.escape(n)}:\d+", r["id"]) is not None
    if source == "oasst2-v9":
        m = re.match(r"User: ([^\n]+)\nAidal: ", r["text"])
        return bool(m) and group == f"oasst2:{hashlib.sha256(m.group(1).lower().encode()).hexdigest()}"
    return False


def _unique_and_locked(records, lock):
    """Every record ID once, every record traced to exactly one file the lock pins for its source, and every
    record in the group its source's rule gives it (GPT's re-review of 032292e)."""
    seen, twice = set(), set()
    for r in records:
        (twice if r["id"] in seen else seen).add(r["id"])
    if twice:
        raise SystemExit("Stop: record IDs seen more than once: " + ", ".join(sorted(twice)[:10]))
    allowed = locked_refs(lock)
    stray = [r["id"] for r in records
             if len(r.get("source_refs") or []) != 1 or r["source_refs"][0] not in allowed.get(r["source"], set())]
    if stray:
        raise SystemExit("Stop: records that do not name exactly one file the lock pins: " + ", ".join(stray[:10]))
    regrouped = [r["id"] for r in records if not _group_ok(r)]
    if regrouped:
        raise SystemExit("Stop: records outside the group their source gives them: " + ", ".join(regrouped[:10]))


def parse_sources(text):
    return [s.strip() for s in text.split(",") if s.strip()]


def _chosen(sources):
    """The sources to build, in SOURCES order: every one by default."""
    if sources is None:
        return list(SOURCES)
    sources = list(sources)
    unknown = [s for s in sources if s not in SOURCES]
    if not sources or unknown or len(set(sources)) != len(sources):
        raise SystemExit(f"Stop: choose one or more of {', '.join(SOURCES)}, each once"
                         + (f"; not {', '.join(unknown)}" if unknown else "") + ".")
    return [s for s in SOURCES if s in sources]


def build(raw, out, exclude=None, sources=None):
    """exclude: check_v9_overlap.py's report; the records it found are left out. sources: the sources to build
    (all of SOURCES by default); only their files are read and checked against the lock."""
    raw, out = Path(raw), Path(out)
    sources = _chosen(sources)
    leave_out = {m["id"] for m in json.loads(Path(exclude).read_text(encoding="utf-8"))["matches"]} if exclude else set()
    lock = json.loads(policy_gate.LOCK_PATH.read_text(encoding="utf-8"))["datasets"]
    _verified(raw, lock, sources)
    records, private, dropped_pairs = [], [], []  # private: (record id, kinds) the privacy filter left out
    for mid, q, a in (oasst2_pairs(raw / OASST2_FILE, dropped=dropped_pairs) if "oasst2-v9" in sources else ()):
        records.append(dict(id=f"oasst2:{mid}", source="oasst2-v9", group=f"oasst2:{hashlib.sha256(q.lower().encode()).hexdigest()}",
                            repeat=1, source_refs=[f"{OASST2_REPO}@{lock['oasst2-v9']['revision']}/{OASST2_FILE}"],
                            text=f"User: {q}\nAidal: {a}\n<|end|>"))
    private += [(f"oasst2:{mid}", kinds) for mid, kinds in dropped_pairs]
    for cid, text in (abcd_dialogues(raw / ABCD_FILE) if "abcd-v9" in sources else ()):
        records.append(dict(id=f"abcd:{cid}", source="abcd-v9", group=f"abcd:{cid}", repeat=1,
                            source_refs=[f"asappresearch/abcd@{lock['abcd-v9']['revision']}/data/{ABCD_FILE}"],
                            text=text + "\n<|end|>"))
    for source, parse in (("taskmaster1-v9", taskmaster_dialogues), ("multiwoz22-v9", multiwoz_dialogues)):
        if source not in sources:
            continue
        folder, repo, _ = CLONES[source]
        short = source.removesuffix("-v9")
        for name in sorted(lock[source]["files"]):
            gone = []
            for did, text in (parse(raw / folder / name, dropped=gone) if source == "taskmaster1-v9"
                              else parse(raw / folder / name)):
                key = f"{short}:{Path(name).stem}:{did}"
                records.append(dict(id=key, source=source, group=key, repeat=1,
                                    source_refs=[f"{repo}@{lock[source]['revision']}/{name}"], text=text + "\n<|end|>"))
            private += [(f"{short}:{Path(name).stem}:{did}", kinds) for did, kinds in gone]
    for name in (sorted(lock["gutenberg-v9"]["files"], key=lambda s: int(s.split(".")[0]))
                 if "gutenberg-v9" in sources else ()):
        records.extend(book_records(name.split(".")[0], gutenberg_body((raw / "gutenberg" / name).read_text(encoding="utf-8", errors="replace"))))
    _unique_and_locked(records, lock)
    seen, kept, dropped = set(), [], 0
    excluded = [r["id"] for r in records if r["id"] in leave_out]
    records = [r for r in records if r["id"] not in leave_out]
    for r in records:
        key = hashlib.sha256(clean(r["text"]).lower().encode()).hexdigest()
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        kept.append(r)
    out.mkdir(parents=True, exist_ok=True)
    corpus = out / "corpus.records.jsonl"
    tmp = corpus.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for r in kept:
            f.write(json.dumps(r) + "\n")  # ASCII: corpus_split reads with splitlines(), which also splits on U+2028
    os.replace(tmp, corpus)
    counts = {"sources": sources,
              "records": {s: sum(r["source"] == s for r in kept) for s in sources},
              "words": {s: sum(len(r["text"].split()) for r in kept if r["source"] == s) for s in sources},
              "characters": {s: sum(len(r["text"]) for r in kept if r["source"] == s) for s in sources},
              "duplicates_dropped": dropped, "excluded_benchmark_overlap": excluded,
              "privacy_dropped": [{"id": rid, "categories": kinds} for rid, kinds in private],
              "corpus_sha256": policy_gate.sha256_file(corpus),
              "lock_sha256": policy_gate.sha256_file(policy_gate.LOCK_PATH)}
    (out / "counts.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    return counts


def _vocab_sha256(sp):
    """A sentencepiece model's identity: its pieces and scores (the model file also records its own path)."""
    return hashlib.sha256(json.dumps([(sp.id_to_piece(i), sp.get_score(i))
                                      for i in range(sp.get_piece_size())]).encode()).hexdigest()


def tokens(out, vocab=6000):
    """Tokens per source under a tokenizer trained on this corpus with train.py's settings."""
    import sentencepiece as spm
    out = Path(out)
    rows = [json.loads(l) for l in (out / "corpus.records.jsonl").read_text(encoding="utf-8").split("\n") if l]
    text = out / "tokenizer-input.txt"
    text.write_text("\n".join(clean(r["text"]) for r in rows) + "\n", encoding="utf-8")
    # every line, in file order, so nothing in the training is random (sentencepiece has no seed option)
    settings = dict(vocab_size=vocab, model_type="bpe", character_coverage=0.9995, byte_fallback=True,
                    user_defined_symbols=["<|end|>"], input_sentence_size=0, shuffle_input_sentence=False,
                    max_sentence_length=1 << 16)
    spm.SentencePieceTrainer.train(input=str(text), model_prefix=str(out / "count-tokenizer"), minloglevel=2,
                                   **settings)
    sp = spm.SentencePieceProcessor(model_file=str(out / "count-tokenizer.model"))
    result = {s: 0 for s in SOURCES}
    for r in rows:
        result[r["source"]] += len(sp.encode(r["text"]))
    counts = json.loads((out / "counts.json").read_text(encoding="utf-8"))
    counts["tokens"] = dict(result, total=sum(result.values()), tokenizer={
        "sentencepiece": spm.__version__, "settings": settings,
        "vocab_sha256": _vocab_sha256(sp),
        "corpus_sha256": policy_gate.sha256_file(out / "corpus.records.jsonl"),
        "note": "trained on this corpus for counting only, not v9-C's tokenizer; the vocabulary hash, not the "
                "model file's (which records its own path), identifies it"})
    (out / "counts.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    text.unlink()
    return counts["tokens"]


BOOKS = "gutenberg-v9"
MIXES = ((0.8, 0.2), (0.6, 0.4))  # books/dialogue, the owner's v9-C decision (24 December 2026)


def parse_mix(text):
    """'80/20' -> (0.8, 0.2): books/dialogue in whole percent, summing to 100."""
    m = re.fullmatch(r"(\d{1,3})/(\d{1,3})", text.strip())
    if not m or int(m.group(1)) + int(m.group(2)) != 100:
        raise SystemExit(f"Stop: a mix is books/dialogue in whole percent that sum to 100, such as 80/20; not {text!r}.")
    return int(m.group(1)) / 100, int(m.group(2)) / 100


def _arm_name(mix):
    return f"{round(mix[0] * 100)}-{round(mix[1] * 100)}"


def _ordered(records, seed, label):
    """{group: records in corpus order}, the groups in an order the seed and the label fix."""
    groups = collections.defaultdict(list)
    for r in records:
        groups[r["group"]].append(r)
    order = sorted(groups)
    random.Random(f"{seed}:{label}").shuffle(order)
    return [(g, groups[g]) for g in order]


SHINGLE, NEAR, COMMON = 10, 0.5, 100  # near-duplicate rule for the holdout (break-test of 5198113)


def _holdout_units(rows):
    """One dialogue source's records joined into the units the holdout takes whole: records that share a group,
    an id up to its #n suffix (Taskmaster-1 numbers edited copies of one conversation #1..#6), or at least NEAR
    of the shorter one's SHINGLE-word runs (near-copies under different ids). A run found in more than COMMON
    records (a stock phrase) is not counted. Returns the units, each a list of records in corpus order."""
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(i, j):
        a, c = find(i), find(j)
        if a != c:
            parent[max(a, c)] = min(a, c)

    first = {}
    for i, r in enumerate(rows):
        for key in (("group", r["group"]), ("id", re.sub(r"#\d+$", "", r["id"]))):
            join(i, first.setdefault(key, i))
    grams, posting = [], collections.defaultdict(list)
    for i, r in enumerate(rows):
        w = re.findall(r"\w+", r["text"].lower())
        g = {hashlib.blake2b(" ".join(w[k:k + SHINGLE]).encode(), digest_size=8).digest()
             for k in range(len(w) - SHINGLE + 1)}
        grams.append(g)
        for x in g:
            posting[x].append(i)
    for i, g in enumerate(grams):
        shared = collections.Counter(j for x in g if len(posting[x]) <= COMMON for j in posting[x] if j > i)
        for j, n in shared.items():
            if n >= NEAR * min(len(g), len(grams[j])):
                join(i, j)
    units = collections.defaultdict(list)
    for i, r in enumerate(rows):
        units[find(i)].append(r)
    return list(units.values())


HOLDOUT_SLACK = 0.02  # a source's holdout may pass its fraction by this much (whole units), no more


def _take(ordered, target, count):
    """Whole entries of `ordered` (groups, or single records), in order, while fewer than `target` tokens are taken."""
    taken, n = [], 0
    for _, rows in ordered:
        if n >= target:
            break
        taken.extend(rows)
        n += sum(count(r) for r in rows)
    return taken, n


def sample_arms(records, count, mixes=MIXES, holdout=0.2, seed=9, budget=None, books=BOOKS):
    """The holdout and one corpus per mix. `count(record)` gives a record's tokens. First, for each dialogue
    source (every source but `books`), its holdout units (_holdout_units: groups, numbered copies and
    near-duplicates, each whole) in a seeded order go to the holdout until it has `holdout` of the source's tokens: one holdout, fixed before any arm is drawn and shared by all. Then each arm takes
    budget x its dialogue share from the rest of each dialogue source, in proportion to that source's
    tokens, whole groups in a seeded order, and budget x its books share from the books, record by record
    in a seeded order of books; each side stops at the first record that reaches its share. The budget
    defaults to the dialogue the holdout leaves / the largest dialogue share, so the arm with that share
    takes all of it. The same seed gives the same holdout whatever the mixes are, and the same arms for the same
    budget; the default budget follows the largest dialogue share among `mixes`, so there an arm changes with
    the other mixes (break test of d7ba0a9)."""
    mixes = [tuple(m) for m in mixes]
    if not mixes or any(len(m) != 2 or not (0 <= m[0] < 1 and 0 < m[1] <= 1) or abs(sum(m) - 1) > 1e-9
                        for m in mixes):
        raise SystemExit("Stop: each mix is (books, dialogue), each from 0 to 1, with some dialogue, summing to 1.")
    if not 0 < holdout < 1:
        raise SystemExit("Stop: the holdout is a fraction between 0 and 1.")
    tokens = [count(r) for r in records]
    index = {id(r): i for i, r in enumerate(records)}
    tok = lambda r: tokens[index[id(r)]]  # noqa: E731
    sources = sorted({r["source"] for r in records} - {books})
    book_rows = [r for r in records if r["source"] == books]
    if not sources or not book_rows:
        raise SystemExit(f"Stop: the corpus needs books ({books}) and at least one dialogue source to sample arms.")
    held, trainable, totals, held_units = [], {}, {}, 0
    # units across every dialogue source (GPT's review of 7de46fe: made per source, a dialogue's near-copy in another
    # source stayed trainable when it was held out); each unit is drawn by the first source it has records in
    units = _holdout_units([r for r in records if r["source"] != books])
    home = {id(u[0]): min(r["source"] for r in u) for u in units}
    out_ids = set()
    for source in sources:
        mine = sorted((u for u in units if home[id(u[0])] == source), key=lambda u: min(r["group"] for r in u))
        random.Random(f"{seed}:holdout:{source}").shuffle(mine)
        totals[source] = sum(tok(r) for r in records if r["source"] == source)
        if not totals[source]:
            raise SystemExit(f"Stop: {source} has no tokens to hold out or sample.")
        already = sum(tok(r) for r in held if r["source"] == source)  # near-copies an earlier source held out
        out, _ = _take([(None, u) for u in mine], holdout * totals[source] - already,
                       lambda r: tok(r) if r["source"] == source else 0)
        held.extend(out)
        out_ids |= {id(r) for r in out}
        held_units += sum(1 for u in mine if id(u[0]) in out_ids)
    for source in sources:
        n = sum(tok(r) for r in held if r["source"] == source)
        # Fable's correctness review of 1678f36: units are taken whole, so one large unit, or a source of few
        # units, could hold out far more than the fraction while the report said the fraction
        if n / totals[source] > holdout + HOLDOUT_SLACK or n >= totals[source]:
            raise SystemExit(f"Stop: the holdout of {source} is {n / totals[source]:.1%} of its tokens, more than "
                             f"{holdout:.0%} + {HOLDOUT_SLACK:.0%}: its units (groups, copies, near-duplicates, each "
                             "whole, across the dialogue sources) are too large or too few for this fraction. Try "
                             "another --seed or --holdout, or leave the source out.")
        trainable[source] = _ordered([r for r in records if r["source"] == source and id(r) not in out_ids],
                                     seed, f"dialogue:{source}")
    left = {s: sum(tok(r) for _, rows in trainable[s] for r in rows) for s in sources}
    dialogue_left = sum(left.values())
    if budget is None:
        budget = round(dialogue_left / max(m[1] for m in mixes))
    shelf = [(r["id"], [r]) for _, rows in _ordered(book_rows, seed, "books") for r in rows]  # book by book
    book_total = sum(tokens[index[id(r)]] for r in book_rows)
    arms, report = {}, {}
    for mix in mixes:
        name, want_d, want_b = _arm_name(mix), budget * mix[1], budget * mix[0]
        if want_d > dialogue_left + 1 or want_b > book_total:
            raise SystemExit(f"Stop: the {name} arm needs {want_d:,.0f} dialogue and {want_b:,.0f} book tokens; the "
                             f"corpus has {dialogue_left:,} dialogue tokens outside the holdout and {book_total:,} "
                             "book tokens.")
        rows = []
        for source in sources:
            rows += _take(trainable[source], want_d * left[source] / dialogue_left, tok)[0]
        rows += _take(shelf, want_b, tok)[0]
        rows.sort(key=lambda r: index[id(r)])
        arms[name] = rows
        per = {s: sum(tok(r) for r in rows if r["source"] == s) for s in [books, *sources]}
        total = sum(per.values())
        report[name] = {"mix": {"books": mix[0], "dialogue": mix[1]},
                        "records": {s: sum(r["source"] == s for r in rows) for s in [books, *sources]},
                        "tokens": {**per, "total": total},
                        "over_budget": total - budget,  # whole records: each side stops at the one that reaches it
                        "dialogue_share": round((total - per[books]) / total, 4)}
    held.sort(key=lambda r: index[id(r)])
    return {"holdout": held, "arms": arms, "report": {
        "seed": seed, "holdout_fraction": holdout, "budget_tokens": budget,
        "budget_rule": "dialogue tokens outside the holdout / the largest dialogue share; a target each arm meets "
                       "or passes by part of a record on each side (over_budget), so the arms' totals differ by "
                       "arm_total_spread",
        "arm_total_spread": max(r["tokens"]["total"] for r in report.values())
                            - min(r["tokens"]["total"] for r in report.values()),
        "dialogue_tokens": totals, "dialogue_tokens_outside_holdout": left, "book_tokens": book_total,
        "holdout": {"records": {s: sum(r["source"] == s for r in held) for s in sources},
                    "tokens": {s: sum(tok(r) for r in held if r["source"] == s) for s in sources},
                    "groups": len({r["group"] for r in held}), "units": held_units,
                    "unit_rule": f"records sharing a group, an id up to its #n suffix, or at least {NEAR:.0%} of the "
                                 f"shorter one's {SHINGLE}-word runs (runs in more than {COMMON} records not "
                                 "counted) are held out together"},
        "arms": report}}


def _write_records(path, rows):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")  # ASCII, as build writes it
    os.replace(tmp, path)


def write_sample(corpus, out, count, seed=9, mixes=MIXES, holdout=0.2, budget=None, tokenizer=None):
    """sample_arms on a corpus file: writes holdout.records.jsonl, arm-<books>-<dialogue>.records.jsonl and
    arms.json (the report, each file's hash, the corpus's and the counting tokenizer's)."""
    corpus, out = Path(corpus), Path(out)
    rows = [json.loads(l) for l in corpus.read_text(encoding="utf-8").split("\n") if l]
    got = sample_arms(rows, count, mixes, holdout, seed, budget)
    out.mkdir(parents=True, exist_ok=True)
    files = {"holdout.records.jsonl": got["holdout"],
             **{f"arm-{name}.records.jsonl": arm for name, arm in got["arms"].items()}}
    for name, arm in files.items():
        _write_records(out / name, arm)
    report = {**got["report"], "corpus_sha256": policy_gate.sha256_file(corpus), "count_tokenizer": tokenizer,
              "files": {name: policy_gate.sha256_file(out / name) for name in files}}
    (out / "arms.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pin")
    p.add_argument("--raw", required=True)
    p.add_argument("--abcd", required=True, help="a clone of github.com/asappresearch/abcd")
    p.add_argument("--taskmaster", required=True, help="a clone of github.com/google-research-datasets/Taskmaster")
    p.add_argument("--multiwoz", required=True, help="a clone of github.com/budzianowski/multiwoz")
    p.add_argument("--books", type=int, default=300)
    p.add_argument("--seed", type=int, default=9)
    q = sub.add_parser("build")
    q.add_argument("--raw", required=True)
    q.add_argument("--out", required=True)
    q.add_argument("--exclude", help="check_v9_overlap.py's overlap.json: leave its records out")
    q.add_argument("--sources", type=parse_sources, help=f"comma-separated, from {','.join(SOURCES)} (default: all)")
    t = sub.add_parser("tokens")
    t.add_argument("--out", required=True)
    s = sub.add_parser("sample")
    s.add_argument("--corpus", required=True, help="a corpus build wrote")
    s.add_argument("--tokenizer", required=True, help="the count-tokenizer.model `tokens` trained on that corpus")
    s.add_argument("--out", required=True)
    s.add_argument("--seed", type=int, default=9)
    s.add_argument("--holdout", type=float, default=0.2)
    s.add_argument("--mix", action="append", type=parse_mix, help="books/dialogue, repeatable (default 80/20 and 60/40)")
    args = ap.parse_args()
    if args.command == "pin":
        print(json.dumps(pin(args.raw, args.abcd, args.books, args.seed,
                             {"taskmaster1-v9": args.taskmaster, "multiwoz22-v9": args.multiwoz})))
    elif args.command == "build":
        print(json.dumps(build(args.raw, args.out, args.exclude, args.sources), indent=2))
    elif args.command == "sample":
        import sentencepiece as spm
        sp = spm.SentencePieceProcessor(model_file=args.tokenizer)
        tokenizer = {"model": Path(args.tokenizer).name, "vocab_sha256": _vocab_sha256(sp)}
        print(json.dumps(write_sample(args.corpus, args.out, lambda r: len(sp.encode(r["text"])), args.seed,
                                      args.mix or MIXES, args.holdout, tokenizer=tokenizer), indent=2))
    else:
        print(json.dumps(tokens(args.out), indent=2))


if __name__ == "__main__":
    main()
