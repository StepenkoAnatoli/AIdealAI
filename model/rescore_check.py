#!/usr/bin/env python3
"""Check that a re-scoring run (model/rescore.sh) left a complete, consistent result folder.

  python3 model/rescore_check.py model/build/rescore-YYYYMMDD
  python3 model/rescore_check.py OUT --runs v8-b --params 0      # a partial run; 0 skips the size check

It checks files, replies against the frozen benchmark items, report contents,
hashes (of the checkpoint, and of model/train.py and model/generate.py against
this checkout at the commit the run used) and the null checks, not scores: any
score is a valid result. Run it from a checkout of the commit in commit.txt. It prints "rescore output complete" and exits 0, or lists
every problem and exits 1. Standard library only.
"""
import argparse
import csv
import functools
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = ("train.py", "generate.py")
FROZEN = {"v1/replies.jsonl": "eval/aidal-business-eval-v1.jsonl",
          **{f"v2/strict-{l}.replies.jsonl": f"eval/v2/strict-{l}.jsonl" for l in ("en", "he")},
          **{f"v2/freetext-{l}.replies.jsonl": f"eval/v2/freetext-{l}.jsonl" for l in ("en", "he")},
          **{f"v3/numeric-{l}.replies.jsonl": f"eval/v3/numeric-{l}.jsonl" for l in ("en", "he")}}
REFERENCES = {"v1": {"eval": "240/240", "seen": "72/72"}, "v2": {"eval": "160/160", "seen": "20/20"}}


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _head():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def expected_ids(rel):
    """The question ids a reply file must answer, each once, from the frozen benchmark file."""
    lines = (HERE / FROZEN[rel]).read_text(encoding="utf-8").splitlines()
    return [json.loads(line)["id"] for line in lines if line.strip()]


NULL_COMMANDS = {"v1": ["benchmark.py", "--null-check"], "v2": ["benchmark_v2.py", "null-check"],
                 "v3": ["benchmark_v3.py", "null-check"]}


@functools.lru_cache(maxsize=None)
def null_check_output(version):
    """What this checkout's null check prints, exactly as rescore.sh saves it. It takes about a second."""
    cmd = [sys.executable, str(HERE / NULL_COMMANDS[version][0])] + NULL_COMMANDS[version][1:]
    return subprocess.run(cmd, cwd=HERE.parent, capture_output=True, check=True).stdout


def _get(d, *keys):
    for k in keys:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d

RUNS = ("v7-c-sft", "v8-a", "v8-b")
PARAMETERS = 12_575_680  # 320 wide, 8 layers, vocabulary 6,000, tied embeddings (model/README.md, option C)
CTX = 256
LINES = {"v1/replies.jsonl": 312,  # 240 held-out + 72 seen
         "v2/strict-en.replies.jsonl": 180, "v2/strict-he.replies.jsonl": 180,
         "v2/freetext-en.replies.jsonl": 30, "v2/freetext-he.replies.jsonl": 30,
         "v3/numeric-en.replies.jsonl": 96, "v3/numeric-he.replies.jsonl": 96}
JSON_FILES = ("v1.json", "tokenizer.json", "v1/report.json", "v2/report-en.json", "v2/report-he.json",
              "v3/report-en.json", "v3/report-he.json")
_CK = [("checkpoint", "sha256"), ("checkpoint", "tokenizer_sha256"), ("checkpoint", "parameters"), ("checkpoint", "ctx")]
REQUIRED = {"v1.json": _CK + [("eval", "total"), ("seen", "total")],
            "v1/report.json": [("eval", "total"), ("seen", "total")],
            "tokenizer.json": [("tokenizer",), ("by_language",)],
            **{f"v2/report-{l}.json": _CK + [("strict", "eval", "decisions", "pairs", "total"),
                                            ("strict", "eval", "numeric", "total")] for l in ("en", "he")},
            **{f"v3/report-{l}.json": _CK + [("numeric", "pairs", "total"), ("numeric", "items", "total")]
               for l in ("en", "he")}}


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
    head = _head()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        problems.append("commit.txt must hold the 40-character commit the run used")
    elif commit != head:
        problems.append(f"commit.txt is {commit[:12]} but this checkout is {head[:12] or 'not a Git checkout'}; "
                        "check out the run's commit and run the checker again")
    code = {}
    if (out / "code.sha256").exists():
        for line in (out / "code.sha256").read_text().splitlines():
            if line.strip():
                digest, name = line.split(maxsplit=1)
                code[name.strip()] = digest
    for name in CODE:
        got = code.get(f"model/{name}")
        if got is None:
            problems.append(f"code.sha256 must list model/{name}")
        elif got != _sha256(HERE / name):
            problems.append(f"code.sha256: model/{name} does not match this checkout")

    for version in NULL_COMMANDS:  # every null, heuristic and reference entry, as this checkout computes them
        path = out / f"{version}-null-check.json"
        if path.exists():
            try:
                fresh = null_check_output(version)
            except subprocess.CalledProcessError as e:
                problems.append(f"this checkout's {version} null check failed: {e.stderr.decode()[-200:]}")
                continue
            if path.read_bytes() != fresh:
                problems.append(f"{path.name} is not what this checkout's {version} null check writes "
                                "(an entry is missing, extra or different)")
    v1 = _json(out / "v1-null-check.json", problems)
    if v1 is not None:
        if v1.get("reference answers (must be full marks)") != REFERENCES["v1"]:
            problems.append(f"v1-null-check.json: reference answers must be {REFERENCES['v1']}")
    v2 = _json(out / "v2-null-check.json", problems)
    if v2 is not None:
        for lang in ("en", "he"):
            if v2.get(f"{lang}: reference replies") != REFERENCES["v2"]:
                problems.append(f"v2-null-check.json: {lang} reference replies must be {REFERENCES['v2']}")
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
                continue
            if _lines(path) != n:
                problems.append(f"{path}: {_lines(path)} replies, expected {n}")
            ids = []
            for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    problems.append(f"{path} line {i}: not valid JSON")
                    continue
                if not isinstance(row, dict) or not isinstance(row.get("reply"), str):
                    problems.append(f"{path} line {i}: no reply text")
                ids.append(row.get("id") if isinstance(row, dict) else None)
            want = expected_ids(rel)
            if sorted(map(str, ids)) != sorted(want):
                problems.append(f"{path}: the ids are not each frozen item of {FROZEN[rel]} exactly once")
        for name in JSON_FILES:
            if reports.get(name) is None:
                continue
            for keys in REQUIRED[name]:
                if _get(reports[name], *keys) is None:
                    problems.append(f"{run}/{name}: missing {'.'.join(keys)}")
        for name in ("v1.json", "v2/report-en.json", "v2/report-he.json", "v3/report-en.json", "v3/report-he.json"):
            r = reports.get(name)
            if not isinstance(r, dict) or "checkpoint" not in r:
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
            if (_get(r3, "numeric", "pairs", "total"), _get(r3, "numeric", "items", "total")) != (48, 96):
                problems.append(f"{run}/v3/report-{lang}.json: expected 48 pairs and 96 items")
            r2 = reports.get(f"v2/report-{lang}.json")
            if (_get(r2, "strict", "eval", "decisions", "pairs", "total"),
                    _get(r2, "strict", "eval", "numeric", "total")) != (40, 80):
                problems.append(f"{run}/v2/report-{lang}.json: expected 40 decision pairs and 80 numeric items")
        for name in ("v1.json", "v1/report.json"):
            if (_get(reports.get(name), "eval", "total"), _get(reports.get(name), "seen", "total")) != (240, 72):
                problems.append(f"{run}/{name}: expected 240 held-out and 72 seen items")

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
