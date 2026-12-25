#!/usr/bin/env python3
"""Refuse a training corpus that holds Aidal-Benchmark's text (model/BENCHMARK_FINGERPRINTS.md).

Aidal-Benchmark is private: its final test must stay unseen, and this public repository may not hold its
text. It writes a fingerprint file instead (`python -m aidalbench fingerprints --out FILE`, format
aidal-benchmark-fingerprints/1): the SHA-256 of every run of 8 consecutive words of its texts, and of its
canary. This module reads that file and looks for the runs in a corpus. The rules are implemented here on
their own, not imported from Aidal-Benchmark, and both sides test the same vector.

policy_gate.py run-file calls it, so no run file is made for a corpus with a match; a match is reported by
record ID and digest prefixes only, never by text. Exact runs only: a paraphrase, a text under 8 words or a
run across two of the benchmark's strings is not found, so zero matches is not proof of absence. Standard
library only.

  python3 model/benchmark_fingerprints.py --fingerprints FILE CORPUS.records.jsonl
"""
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMAT = "aidal-benchmark-fingerprints/1"
# The exports the owner pins (GPT's review of 7c8041e, B1): a file is used only if its hash is here as approved, so
# one made from other text checks nothing and passes nothing. Each entry names the benchmark commit and command that
# made it, so anyone with the benchmark can make it again and compare the hash (the export is deterministic).
PIN_PATH = Path(__file__).resolve().parent / "benchmark-fingerprints.lock.json"
SPLITS = ("dev", "validation", "final-test")  # Aidal-Benchmark's splits
N = 8
VECTOR_TEXT = "The Straße café’s ﬁle opens 10–12 on ＭＯＮＤＡＹ, £5 entry: שָׁלוֹם."
VECTOR_RUNS = (
    "04b49c960b7d3a9984c0f65cd251e8bb631ee9fa3009358f65aea692cfeb5010",
    "bbd2f60a0a6a167d4ce6582fc7a8a0bc9c3765e3af510e0115d7e90754f40263",
    "3b8c7e85beaadf0732be5d6a460039a6027fd40e9f7d8cd94233e0fda25c6203",
    "6e15bf9e39c7f6c59ee7d337a56194fa01a53c7fb9e44743892b957cd1a0b139",
    "28aa0dd3d5dc50a3bb9adaa671a0155ddd3a8de8264100278e33a1e8bb2281fd",
    "a2e7f0013cef7829f5df3ce315cb180e53a0588c7badbf837445dcd4cea97409",
)
HEX = re.compile(r"[0-9a-f]{64}")
_SPLIT = None


def _split():
    """One pattern for every character outside the letter, mark and number categories: the format's
    per-character rule, built once, so a 170 MB corpus is not walked character by character in Python."""
    global _SPLIT
    if _SPLIT is None:
        ranges, start = [], None
        for c in range(sys.maxunicode + 2):
            drop = c <= sys.maxunicode and unicodedata.category(chr(c))[0] not in "LMN"
            if drop and start is None:
                start = c
            elif not drop and start is not None:
                ranges.append(f"{re.escape(chr(start))}-{re.escape(chr(c - 1))}")
                start = None
        _SPLIT = re.compile("[" + "".join(ranges) + "]+")
    return _SPLIT


def words(text):
    """NFKC, casefold, every character outside the letter, mark and number categories a space, split."""
    return _split().sub(" ", unicodedata.normalize("NFKC", str(text)).casefold()).split()


def _digest(ws):
    return hashlib.sha256(" ".join(ws).encode("utf-8")).hexdigest()


def runs(ws, n=N):
    """The digest of each run of n consecutive words, in order of position."""
    return [_digest(ws[i:i + n]) for i in range(len(ws) - n + 1)]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path):
    """The fingerprint file at `path`, checked: the format, a non-empty list of digests, the canary, and the
    self-check vector recomputed here. Refused inside this repository, which is public."""
    path = Path(path).resolve()
    if path == ROOT or ROOT in path.parents:
        raise SystemExit(f"Stop: {path} is inside the Aidal repository, which is public. Keep the benchmark "
                         "fingerprint file outside it, private like the benchmark items.")
    # Fable's review of dbc6821: resolve() sees neither a hard link to a file in this repository nor another
    # checkout of it, so the file must have one link and sit in no git work tree
    if any((p / ".git").exists() for p in path.parents):
        raise SystemExit(f"Stop: {path} is inside a git checkout. Keep the benchmark fingerprint file outside every "
                         "repository, private like the benchmark items.")
    try:
        links = path.stat().st_nlink
    except OSError:
        links = 1  # a missing file is refused below, when it cannot be read
    if links > 1:
        raise SystemExit(f"Stop: {path} has {links} hard links, so it may also be a file inside a repository. "
                         "Copy it to a file of its own outside every repository.")
    try:
        raw = path.read_bytes()  # one read: hashed and parsed (GPT's review of 7c8041e, S1)
        data = json.loads(raw.decode("utf-8"))
    except (OSError, ValueError) as e:
        raise SystemExit(f"Stop: the benchmark fingerprint file cannot be read ({e}).")
    file_sha256 = hashlib.sha256(raw).hexdigest()
    problems = []
    if not isinstance(data, dict) or data.get("format") != FORMAT or data.get("n") != N:
        problems.append(f"it is not format {FORMAT} with n = {N}")
        data = {}
    if data and data.get("unicode_version") != unicodedata.unidata_version:
        # GPT's review of f21b613 (2): the vector covers only its own characters, so a file made with other
        # Unicode data can split other words differently and match nothing
        problems.append(f"it was made with Unicode {data.get('unicode_version')} and this Python has Unicode "
                        f"{unicodedata.unidata_version} (make it again with a Python of this Unicode version)")
    got = data.get("runs")
    if not isinstance(got, list) or not got or not all(isinstance(d, str) and HEX.fullmatch(d) for d in got):
        problems.append("its runs are not a non-empty list of SHA-256 digests")
    check = data.get("self_check")
    check = check if isinstance(check, dict) else {}  # GPT's review of f21b613 (3): refuse, never crash
    if check.get("text") != VECTOR_TEXT or list(check.get("runs") or ()) != list(VECTOR_RUNS):
        problems.append("its self-check is not the shared vector")
    elif runs(words(VECTOR_TEXT)) != list(VECTOR_RUNS):
        problems.append("this Python splits the vector's words differently (Unicode data changed)")
    bank = data.get("bank_sha256")
    if not (isinstance(bank, str) and HEX.fullmatch(bank)):
        problems.append("it names no bank (bank_sha256 is not a SHA-256 digest)")
    sources = data.get("sources")
    splits = sources.get("splits") if isinstance(sources, dict) else None
    if not (isinstance(splits, list) and splits and all(isinstance(x, str) and x for x in splits)):
        problems.append("it names no splits it covers (sources.splits)")
    elif len(set(splits)) != len(splits) or not set(splits) <= set(SPLITS):
        problems.append(f"its splits are not distinct names from {', '.join(SPLITS)}")
    count = lambda k: sources.get(k) if isinstance(sources, dict) and type(sources.get(k)) is int else None  # noqa: E731
    if not ((count("files") or 0) >= 1 and (count("texts") or 0) >= 1 and count("prompts") is not None
            and count("prompts") >= 0 and count("texts_under_n_words") is not None
            and 0 <= count("texts_under_n_words") <= count("texts")):
        problems.append("its counts cannot describe a bank (sources: files and texts at least 1, prompts 0 or more, "
                        "texts_under_n_words from 0 to texts, each a whole number)")
    canary = data.get("canary")
    canary = canary if isinstance(canary, dict) else {}
    if not (type(canary.get("words")) is int and canary["words"] > 0  # not a bool (GPT's review of 2fcfc0c, N1)
            and isinstance(canary.get("sha256"), str) and HEX.fullmatch(canary["sha256"])):
        problems.append("its canary is not a word count above 0 and a digest")
    if not problems:
        entry = pinned(file_sha256)
        if entry is None:
            problems.append(f"it is not pinned in {PIN_PATH.name}: the owner pins an export by its hash once it is "
                            "made from the benchmark (BENCHMARK_FINGERPRINTS.md)")
        elif entry.get("status") != "approved":
            problems.append(f"its pin in {PIN_PATH.name} is {entry.get('status')!r}, not approved")
        else:
            for key, got_value in (("bank_sha256", bank), ("runs", len(got)), ("sources", sources),
                                   ("unicode_version", data.get("unicode_version"))):
                if entry.get(key) != got_value:
                    problems.append(f"its {key} is not its pin's in {PIN_PATH.name}")
    if problems:
        raise SystemExit(f"Stop: {path} is not a benchmark fingerprint file this gate can use: "
                         + "; ".join(problems) + ".")
    return {"runs": set(got), "canary": (canary["words"], canary["sha256"]), "file_sha256": file_sha256,
            "bank_sha256": bank, "sources": sources, "splits": sorted(splits),
            "unicode_version": data.get("unicode_version"), "benchmark_commit": entry.get("benchmark_commit")}


def pinned(file_sha256):
    """The pin entry of the export hashing to `file_sha256`, or None."""
    try:
        exports = json.loads(PIN_PATH.read_text(encoding="utf-8")).get("exports", {})
    except (OSError, ValueError) as e:
        raise SystemExit(f"Stop: {PIN_PATH.name} cannot be read ({e}).")
    entry = exports.get(file_sha256) if isinstance(exports, dict) else None
    return entry if isinstance(entry, dict) else None


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def id_sha256(rid):
    """A record's ID as the scan reports it: a hash prefix, never the ID itself, which is the corpus's text too
    and can hold the benchmark's (GPT's review of f21b613, 1)."""
    return hashlib.sha256(json.dumps(rid, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


def scan(corpus, fp):
    """Every record of `corpus` (JSONL with id and text; a line that is not a JSON object is a text of its
    own) that holds a fingerprinted run or the canary: its line number, a hash prefix of its ID, how many of
    its runs match and up to five digest prefixes. No text, and no ID."""
    k, canary = fp["canary"]
    found, records = [], 0
    h = hashlib.sha256()  # the hash of the bytes scanned, from the same read (Fable's review of dbc6821)
    with open(corpus, "rb") as f:
        for number, raw in enumerate(f, 1):
            h.update(raw)
            line = raw.decode("utf-8")
            if not line.strip():
                continue
            records += 1
            try:
                r = json.loads(line)
            except ValueError:
                r = None
            if not isinstance(r, dict):  # a legacy text corpus: each line is its own text
                r = {"id": None, "text": line}
            # every string in the record, under any key (Fable's benchmark review of dbc6821: a prompt under
            # "prompt" or "messages" was not scanned); each is a text of its own
            hits, has_canary = [], False
            for text in _strings(r):
                ws = words(text)
                hits += [d for d in runs(ws) if d in fp["runs"]]
                has_canary = has_canary or (len(ws) >= k and canary in runs(ws, k))
            if hits or has_canary:
                m = {"line": number, "id_sha256": id_sha256(r.get("id")), "runs": len(hits), "digests": sorted({d[:12] for d in hits})[:5]}
                if has_canary:
                    m["canary"] = True
                found.append(m)
    return {"records": records, "matches": found, "sha256": h.hexdigest()}


def require_clean(corpus, path):
    """For policy_gate.py run-file: the run file's record of the check, or a stop naming the records."""
    fp = load(path)
    got = scan(corpus, fp)
    if got["matches"]:
        ids = ", ".join(f"line {m['line']} (ID hash {m['id_sha256']})" for m in got["matches"][:20])
        more = f" and {len(got['matches']) - 20} more" if len(got["matches"]) > 20 else ""
        raise SystemExit(f"Stop: {len(got['matches'])} corpus records hold Aidal-Benchmark text (exact 8-word runs or "
                         f"its canary): {ids}{more}. Leave them out of the build (build_v9_english.py build "
                         "--exclude), or ask the benchmark's owner whether the item is the one to change.")
    return {"format": FORMAT, "file_sha256": fp["file_sha256"], "bank_sha256": fp["bank_sha256"],
            "benchmark_commit": fp["benchmark_commit"], "runs": len(fp["runs"]), "sources": fp["sources"],
            "unicode_version": fp["unicode_version"], "splits": fp["splits"], "corpus_sha256": got["sha256"],
            "records": got["records"], "matches": 0}


# what a pin entry says of its export, and train.py compares with the run file's record of the check
PINNED = ("bank_sha256", "runs", "benchmark_commit", "sources", "unicode_version")


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Find Aidal-Benchmark's fingerprinted text in a training corpus.")
    ap.add_argument("--fingerprints", required=True, help="the file `python -m aidalbench fingerprints` wrote")
    ap.add_argument("corpus")
    a = ap.parse_args()
    fp = load(a.fingerprints)
    got = scan(a.corpus, fp)
    print(f"{len(got['matches'])} of the {got['records']} corpus records hold benchmark fingerprints "
          f"({len(fp['runs'])} runs, fingerprint file {fp['file_sha256'][:12]}, bank {str(fp['bank_sha256'])[:12]})")
    for m in got["matches"]:
        print(json.dumps(m))
    sys.exit(1 if got["matches"] else 0)


if __name__ == "__main__":
    main()
