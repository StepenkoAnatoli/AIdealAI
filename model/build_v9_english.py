#!/usr/bin/env python3
"""Build v9-C's English corpus from the five sources model/datasets.lock.json lists for it.

The owner's decision (23 December 2026): English first, Hebrew later (POLICY.md). Sources:
  oasst2-v9     OASST2's ready messages, Apache-2.0: an English prompt that opens a conversation and its
                reply ranked first (rank 0), both recorded as written by people (synthetic=false, no
                model_name: absent or empty on every English row of the pinned file, counted 23
                December 2026), not deleted and passed in review (review_result=true), and no reply
                that speaks as another AI.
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
      checks every file against the lock and writes corpus.records.jsonl and counts.json; then
      python3 model/check_v9_overlap.py <corpus>, and build again with --exclude <overlap.json>
      if it found benchmark text
  python3 model/build_v9_english.py tokens --out model/build/v9-english
      trains a 6,000-piece tokenizer on the corpus as train.py would, and counts its tokens per source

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
OTHER_AI = re.compile(r"\b(as an ai|i am an ai|i'm an ai|language model|chatgpt|gpt-?\d|openai|anthropic|claude)\b", re.I)


def clean(text):
    return " ".join(str(text).split())


def oasst2_pairs(path):
    """(reply id, prompt, reply) for each English prompt and its top-ranked human English reply."""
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


def taskmaster_dialogues(path):
    """(conversation id, text) from a Taskmaster-1 file; turns with no speaker are left out. An id the file
    gives to several dialogues (woz-dialogs.json at the pinned commit has one used six times) is numbered
    #1, #2... in file order, so every record keeps an id of its own."""
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    uses, seen = collections.Counter(d["conversation_id"] for d in rows), collections.Counter()
    for d in rows:
        cid = d["conversation_id"]
        seen[cid] += 1
        text = _turns((u.get("speaker"), u.get("text", "")) for u in d["utterances"])
        if text:
            yield (f"{cid}#{seen[cid]}" if uses[cid] > 1 else cid), text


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


def _verified(raw, lock):
    problems = []
    for source in SOURCES:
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


def build(raw, out, exclude=None):
    """exclude: check_v9_overlap.py's report; the records it found are left out."""
    raw, out = Path(raw), Path(out)
    leave_out = {m["id"] for m in json.loads(Path(exclude).read_text(encoding="utf-8"))["matches"]} if exclude else set()
    lock = json.loads(policy_gate.LOCK_PATH.read_text(encoding="utf-8"))["datasets"]
    _verified(raw, lock)
    records = []
    for mid, q, a in oasst2_pairs(raw / OASST2_FILE):
        records.append(dict(id=f"oasst2:{mid}", source="oasst2-v9", group=f"oasst2:{hashlib.sha256(q.lower().encode()).hexdigest()}",
                            repeat=1, source_refs=[f"{OASST2_REPO}@{lock['oasst2-v9']['revision']}/{OASST2_FILE}"],
                            text=f"User: {q}\nAidal: {a}\n<|end|>"))
    for cid, text in abcd_dialogues(raw / ABCD_FILE):
        records.append(dict(id=f"abcd:{cid}", source="abcd-v9", group=f"abcd:{cid}", repeat=1,
                            source_refs=[f"asappresearch/abcd@{lock['abcd-v9']['revision']}/data/{ABCD_FILE}"],
                            text=text + "\n<|end|>"))
    for source, parse in (("taskmaster1-v9", taskmaster_dialogues), ("multiwoz22-v9", multiwoz_dialogues)):
        folder, repo, _ = CLONES[source]
        short = source.removesuffix("-v9")
        for name in sorted(lock[source]["files"]):
            for did, text in parse(raw / folder / name):
                key = f"{short}:{Path(name).stem}:{did}"
                records.append(dict(id=key, source=source, group=key, repeat=1,
                                    source_refs=[f"{repo}@{lock[source]['revision']}/{name}"], text=text + "\n<|end|>"))
    for name in sorted(lock["gutenberg-v9"]["files"], key=lambda s: int(s.split(".")[0])):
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
    counts = {"records": {s: sum(r["source"] == s for r in kept) for s in SOURCES},
              "words": {s: sum(len(r["text"].split()) for r in kept if r["source"] == s) for s in SOURCES},
              "characters": {s: sum(len(r["text"]) for r in kept if r["source"] == s) for s in SOURCES},
              "duplicates_dropped": dropped, "excluded_benchmark_overlap": excluded,
              "corpus_sha256": policy_gate.sha256_file(corpus),
              "lock_sha256": policy_gate.sha256_file(policy_gate.LOCK_PATH)}
    (out / "counts.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    return counts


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
    vocab_list = [(sp.id_to_piece(i), sp.get_score(i)) for i in range(sp.get_piece_size())]
    counts = json.loads((out / "counts.json").read_text(encoding="utf-8"))
    counts["tokens"] = dict(result, total=sum(result.values()), tokenizer={
        "sentencepiece": spm.__version__, "settings": settings,
        "vocab_sha256": hashlib.sha256(json.dumps(vocab_list).encode()).hexdigest(),
        "corpus_sha256": policy_gate.sha256_file(out / "corpus.records.jsonl"),
        "note": "trained on this corpus for counting only, not v9-C's tokenizer; the vocabulary hash, not the "
                "model file's (which records its own path), identifies it"})
    (out / "counts.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    text.unlink()
    return counts["tokens"]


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
    t = sub.add_parser("tokens")
    t.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.command == "pin":
        print(json.dumps(pin(args.raw, args.abcd, args.books, args.seed,
                             {"taskmaster1-v9": args.taskmaster, "multiwoz22-v9": args.multiwoz})))
    elif args.command == "build":
        print(json.dumps(build(args.raw, args.out, args.exclude), indent=2))
    else:
        print(json.dumps(tokens(args.out), indent=2))


if __name__ == "__main__":
    main()
