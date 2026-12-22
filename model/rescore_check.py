#!/usr/bin/env python3
"""Check that a re-scoring run (model/rescore.sh) left a complete, consistent result folder.

  python3 model/rescore_check.py model/build/rescore-YYYYMMDD
  python3 model/rescore_check.py OUT --runs v8-b --params 0      # a partial run; 0 skips the size check

It checks files, line counts, hashes and the null checks, not scores: any score
is a valid result. It prints "rescore output complete" and exits 0, or lists
every problem and exits 1. Standard library only.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

RUNS = ("v7-c-sft", "v8-a", "v8-b")
PARAMETERS = 12_575_680  # 320 wide, 8 layers, vocabulary 6,000, tied embeddings (model/README.md, option C)
CTX = 256
LINES = {"v1/replies.jsonl": 312,  # 240 held-out + 72 seen
         "v2/strict-en.replies.jsonl": 180, "v2/strict-he.replies.jsonl": 180,
         "v2/freetext-en.replies.jsonl": 30, "v2/freetext-he.replies.jsonl": 30,
         "v3/numeric-en.replies.jsonl": 96, "v3/numeric-he.replies.jsonl": 96}
JSON_FILES = ("v1.json", "tokenizer.json", "v1/report.json", "v2/report-en.json", "v2/report-he.json",
              "v3/report-en.json", "v3/report-he.json")


def _json(path, problems):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        problems.append(f"missing: {path}")
    except ValueError as e:
        problems.append(f"not valid JSON: {path} ({e})")
    return None


def _lines(path):
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def _csv_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check(out, runs=RUNS, parameters=PARAMETERS):
    out, problems = Path(out), []
    if not out.is_dir():
        return [f"no such folder: {out}"]
    commit = (out / "commit.txt").read_text().strip() if (out / "commit.txt").exists() else ""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        problems.append("commit.txt must hold the 40-character commit the run used")
    code = (out / "code.sha256").read_text().split("\n") if (out / "code.sha256").exists() else []
    if sum(bool(line.strip()) for line in code) != 2:
        problems.append("code.sha256 must list model/train.py and model/generate.py")

    v1 = _json(out / "v1-null-check.json", problems)
    if v1 is not None:
        ref = v1.get("reference answers (must be full marks)", {})
        if not ref or any(a != b for a, b in (v.split("/") for v in ref.values())):
            problems.append("v1-null-check.json: reference answers must score full marks")
    v2 = _json(out / "v2-null-check.json", problems)
    if v2 is not None:
        for lang in ("en", "he"):
            ref = v2.get(f"{lang}: reference replies")
            if not isinstance(ref, dict) or any(a != b for a, b in (str(v).split("/") for v in ref.values())):
                problems.append(f"v2-null-check.json: {lang} reference replies must score full marks")
    v3 = _json(out / "v3-null-check.json", problems)
    if v3 is not None:
        for lang in ("en", "he"):
            if v3.get(f"{lang}: reference answers") != "96/96":
                problems.append(f"v3-null-check.json: {lang} reference answers must be 96/96")
        for name, r in v3.items():
            if ": null: " in name and r.get("pairs", "").split("/")[0] != "0":
                problems.append(f"v3-null-check.json: {name} must score 0 pairs")

    for run in runs:
        d = out / run
        hashes = {}
        if (d / "files.sha256").exists():
            for line in (d / "files.sha256").read_text().splitlines():
                if line.strip():
                    digest, name = line.split(maxsplit=1)
                    hashes[Path(name).name] = digest
        if set(hashes) != {"aidal-best.pt", "tokenizer.model"}:
            problems.append(f"{run}/files.sha256 must hash aidal-best.pt and tokenizer.model")
        reports = {name: _json(d / name, problems) for name in JSON_FILES}
        for rel, n in LINES.items():
            path = d / rel
            if not path.exists():
                problems.append(f"missing: {path}")
            elif _lines(path) != n:
                problems.append(f"{path}: {_lines(path)} replies, expected {n}")
        for name in ("v2/report-en.json", "v2/report-he.json", "v3/report-en.json", "v3/report-he.json"):
            r = reports.get(name)
            if not r:
                continue
            ck = r.get("checkpoint", {})
            if hashes and (ck.get("sha256"), ck.get("tokenizer_sha256")) != (hashes.get("aidal-best.pt"),
                                                                          hashes.get("tokenizer.model")):
                problems.append(f"{run}/{name}: checkpoint or tokenizer hash differs from files.sha256")
            if parameters and ck.get("parameters") != parameters:
                problems.append(f"{run}/{name}: {ck.get('parameters')} parameters, expected {parameters}; "
                                "report it, do not change the expected size")
            if ck.get("ctx") != CTX:
                problems.append(f"{run}/{name}: context {ck.get('ctx')}, expected {CTX}")
        for lang in ("en", "he"):
            r3 = reports.get(f"v3/report-{lang}.json")
            if r3 and (r3["numeric"]["pairs"]["total"], r3["numeric"]["items"]["total"]) != (48, 96):
                problems.append(f"{run}/v3/report-{lang}.json: expected 48 pairs and 96 items")
            r2 = reports.get(f"v2/report-{lang}.json")
            if r2 and (r2["strict"]["eval"]["decisions"]["pairs"]["total"],
                       r2["strict"]["eval"]["numeric"]["total"]) != (40, 80):
                problems.append(f"{run}/v2/report-{lang}.json: expected 40 decision pairs and 80 numeric items")

    for lang in ("en", "he"):
        sheet = out / f"grading-{lang}" / "sheet.csv"
        if not (out / f"grading-{lang}" / "key.json").exists():
            problems.append(f"missing: {out / f'grading-{lang}' / 'key.json'} (keep it private)")
        if not sheet.exists():
            problems.append(f"missing: {sheet}")
        elif len(_csv_rows(sheet)) != 30 * len(runs):
            problems.append(f"{sheet}: {len(_csv_rows(sheet))} rows, expected {30 * len(runs)} (30 per run)")
    for name in ("label-sample-en.csv", "label-sample-v3-en.csv"):
        if not (out / name).exists():
            problems.append(f"missing: {out / name}")
        elif len(_csv_rows(out / name)) != 60:
            problems.append(f"{out / name}: expected 60 replies to label")
    weights = [p for p in out.rglob("*") if p.suffix in (".pt", ".part") or p.name == "tokenizer.model"]
    if weights:
        problems.append("weights or tokenizers must not be in the results folder: " + ", ".join(map(str, weights)))
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--runs", nargs="+", default=list(RUNS))
    parser.add_argument("--params", type=int, default=PARAMETERS)
    args = parser.parse_args()
    problems = check(args.out, args.runs, args.params)
    for p in problems:
        print(p)
    print(f"rescore output complete: {len(args.runs)} runs" if not problems else f"{len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
