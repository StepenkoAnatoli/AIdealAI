#!/usr/bin/env python3
"""Rebuild the committed v9 evidence from the pinned raw files and compare it with model/v9-english/.

GPT's review of 7400692 found the committed evidence tied to the lock only by the hashes it records: no check
showed it came from a build. This script makes every evidence file again, from the raw files `pin` fetched,
and compares each with the committed one, field by field:

- counts.json and overlap.json: `build` of every source (with excluded.json), check_v9_overlap.py and `tokens`;
- counts-approved.json and overlap-approved.json: the same, for the sources the lock approves;
- arms.json: `sample` of that approved build with its counting tokenizer. arms.json records the sha256 of
  holdout.records.jsonl and both arm files, so a match also means those files were made again byte for byte.

  python3 model/verify_v9_evidence.py --raw RAW --work SCRATCH

It prints "evidence reproduced: 5 of 5 files match" and exits 0, or lists every difference and exits 1. The
raw files and the corpora are not in the repository, so CI cannot run it; it is run by hand and its last line
quoted where the evidence changes. It reads the benchmark files only through check_v9_overlap.py.
"""
import argparse
import json
import sys
from pathlib import Path

import build_v9_english as b
import check_v9_overlap
import policy_gate

EVIDENCE = Path(__file__).resolve().parent / "v9-english"
EVIDENCE_FILES = ("counts.json", "overlap.json", "counts-approved.json", "overlap-approved.json", "arms.json")


def approved_sources():
    lock = json.loads(policy_gate.LOCK_PATH.read_text(encoding="utf-8"))["datasets"]
    return [s for s in b.SOURCES if lock[s]["status"] == "approved"]


def reproduce(raw, work):
    """Make every evidence file again under `work`/made/; returns that folder."""
    import sentencepiece as spm
    work = Path(work)
    made = work / "made"
    made.mkdir(parents=True, exist_ok=True)
    for folder, sources, suffix in ((work / "full", None, ""), (work / "approved", approved_sources(), "-approved")):
        b.build(raw, folder, EVIDENCE / "excluded.json", sources)
        check_v9_overlap.report(folder / "corpus.records.jsonl")
        b.tokens(folder)
        for name in ("counts", "overlap"):
            (made / f"{name}{suffix}.json").write_bytes((folder / f"{name}.json").read_bytes())
    model = work / "approved" / "count-tokenizer.model"
    sp = spm.SentencePieceProcessor(model_file=str(model))
    b.write_sample(work / "approved" / "corpus.records.jsonl", work / "arms", lambda r: len(sp.encode(r["text"])),
                   tokenizer={"model": model.name, "vocab_sha256": b._vocab_sha256(sp)})
    (made / "arms.json").write_bytes((work / "arms" / "arms.json").read_bytes())
    return made


def compare(committed, made):
    """Each difference between the committed evidence and the evidence made again, as a sentence."""
    problems = []
    for name in EVIDENCE_FILES:
        if not (Path(made) / name).exists():
            problems.append(f"{name}: not made")
            continue
        want = json.loads((Path(committed) / name).read_text(encoding="utf-8"))
        got = json.loads((Path(made) / name).read_text(encoding="utf-8"))
        for key in sorted(set(want) | set(got)):
            if want.get(key) != got.get(key):
                problems.append(f"{name}: {key} differs (committed {json.dumps(want.get(key))[:80]}, "
                                f"made {json.dumps(got.get(key))[:80]})")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", required=True, help="the raw folder `build_v9_english.py pin` filled")
    ap.add_argument("--work", required=True, help="an empty scratch folder")
    args = ap.parse_args()
    problems = compare(EVIDENCE, reproduce(args.raw, args.work))
    for p in problems:
        print(p)
    print(f"evidence reproduced: {len(EVIDENCE_FILES) - len({p.split(':')[0] for p in problems})} of "
          f"{len(EVIDENCE_FILES)} files match")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
