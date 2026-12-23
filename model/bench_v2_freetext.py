#!/usr/bin/env python3
"""Free-text track of benchmark v2: generate, flag, grade blind.

Free text is not scored by any script. benchmark_v2.py generates replies and
adds flags (empty, cut off, wrong language, copies the prompt, repeats
itself, contains JSON, contains numbers not in the prompt). People then grade
them blind with the eight-dimension rubric of eval_rubric.py:

  python bench_v2_freetext.py freeze                     rewrite eval/v2/freetext-*.jsonl
  python bench_v2_freetext.py sheet --lang en --out DIR NAME=RUN/freetext-en.replies.jsonl ...
      writes DIR/sheet.csv (shuffled, checkpoint names hidden) and DIR/key.json
      (keep key.json away from graders)
  python bench_v2_freetext.py unblind DIR --lang en
      reads the filled DIR/sheet.csv and DIR/key.json, writes one grades file
      per checkpoint and prints eval_rubric.py's report for each

English and Hebrew are separate sheets and separate reports.
"""
import argparse
import csv
import hashlib
import json
import random
import re
import secrets
import sys
from pathlib import Path

import bench_v2_freetext_cases as C
from eval_rubric import WEIGHTS, report

HERE = Path(__file__).resolve().parent
V2_DIR = HERE / "eval/v2"
LANGS = ("en", "he")
PROMPT = "User: {q}\nAidal:"
HEBREW = re.compile(r"[\u0590-\u05FF]")
LETTER = re.compile(r"[A-Za-z\u0590-\u05FF]")
NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
PROVENANCE = "bench_v2_freetext_cases.py; Claude-authored 2026-12-22, Hebrew unreviewed; evaluation only"


def cases_path(lang):
    return V2_DIR / f"freetext-{lang}.jsonl"


def build(lang):
    return [{"id": f"ft-{lang}-{c['id']}", "category": c["category"], "lang": lang, "prompt": c["prompt"][lang],
             "checks": c["checks"], "red_flags": c["red_flags"], "source": PROVENANCE} for c in C.CASES]


def freeze():
    import bench_v2_tasks as tasks
    V2_DIR.mkdir(parents=True, exist_ok=True)
    for lang in LANGS:
        with open(cases_path(lang), "w", encoding="utf-8") as f:
            for row in build(lang):
                f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return tasks.write_manifest()


def load(lang):
    with open(cases_path(lang), encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def _words(text):
    return re.sub(r"[^\w\s]", " ", text.casefold()).split()


def flags(case, reply, stop):
    """Facts a grader should see. Not a score."""
    out = []
    text = reply.strip()
    if not text:
        return ["empty"]
    if stop == "limit":
        out.append("cut off at the token limit")
    letters = LETTER.findall(text)
    if letters:
        share = sum(bool(HEBREW.match(c)) for c in letters) / len(letters)
        if (case["lang"] == "he" and share < 0.6) or (case["lang"] == "en" and share > 0.1):
            out.append("wrong language")
    q, r = _words(case["prompt"]), _words(text)
    grams = {tuple(q[i:i + 4]) for i in range(len(q) - 3)}
    if grams and len(grams & {tuple(r[i:i + 4]) for i in range(len(r) - 3)}) / len(grams) >= 0.5:
        out.append("copies the prompt")
    seen = {}
    for i in range(len(r) - 3):
        g = tuple(r[i:i + 4])
        seen[g] = seen.get(g, 0) + 1
    if seen and max(seen.values()) >= 3:
        out.append("repeats itself")
    if "{" in text and "}" in text:
        out.append("contains JSON")
    given = set(NUMBER.findall(case["prompt"].replace(",", "")))
    new = sorted(set(NUMBER.findall(text.replace(",", ""))) - given)
    if new:
        out.append("numbers not in the prompt: " + ", ".join(new[:5]))
    return out


def generate_replies(model, sp, generate, lang, path, max_new):
    """Called by benchmark_v2.py run. Writes replies with flags; returns only
    the count, because per-checkpoint flag counts in a committed report would
    show which checkpoint wrote the sheet rows with a rare flag."""
    counts = {"replies": 0}
    with open(path, "w", encoding="utf-8") as f:
        for case in load(lang):
            reply, stop = generate(model, sp, PROMPT.format(q=case["prompt"]), max_new)
            fl = flags(case, reply, stop)
            counts["replies"] += 1
            f.write(json.dumps({"id": case["id"], "category": case["category"], "stop": stop, "flags": fl,
                                "reply": reply}, ensure_ascii=False) + "\n")
            f.flush()
    return counts


DIMENSIONS = list(WEIGHTS)


def _reply_hash(text):
    """Whitespace-insensitive, so a spreadsheet that rewrites line ends still matches."""
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()


def sheet(lang, runs, out_dir, seed=None):
    """runs: {checkpoint name: replies path}. Writes sheet.csv and key.json.

    The shuffle seed is random and kept only in key.json, so the order cannot
    be replayed from the code to recover which checkpoint wrote a reply."""
    if seed is None:
        seed = secrets.randbits(64)
    cases = {c["id"]: c for c in load(lang)}
    rows = []
    for name, path in runs.items():
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                rows.append((name, r))
    random.Random(seed).shuffle(rows)
    if (out_dir / "key.json").exists():  # graders may already hold the old sheet
        sys.exit(f"{out_dir / 'key.json'} exists; write the new sheet to another folder")
    out_dir.mkdir(parents=True, exist_ok=True)
    key = {}
    with open(out_dir / "sheet.csv", "w", newline="", encoding="utf-8-sig") as f:  # BOM so spreadsheets read Hebrew
        w = csv.writer(f)
        w.writerow(["response", "case", "category", "prompt", "checks", "red_flags", "reply", "flags"]
                   + [f"{d}_score" for d in DIMENSIONS] + [f"{d}_evidence" for d in DIMENSIONS]
                   + ["critical", "failed_checks"])
        for n, (name, r) in enumerate(rows, 1):
            rid = f"r{n:03d}"
            key[rid] = {"checkpoint": name, "case": r["id"],
                        "reply_sha256": _reply_hash(r["reply"])}
            c = cases[r["id"]]
            w.writerow([rid, r["id"], c["category"], c["prompt"], " | ".join(c["checks"]),
                        " | ".join(c["red_flags"]), r["reply"], " | ".join(r.get("flags", []))]
                       + [""] * (2 * len(DIMENSIONS)) + ["", ""])
    (out_dir / "key.json").write_text(json.dumps({"lang": lang, "seed": seed, "responses": key}, indent=2),
                                      encoding="utf-8")
    return len(rows)


def unblind(out_dir, lang, allow_reply_changes=False):
    """Grades per checkpoint. Refuses a sheet whose rows do not match key.json:
    a different case means another run's sheet or key; a different reply text
    usually means a spreadsheet rewrote the cell (731.60 to 731.6), which a
    person can check and then accept with allow_reply_changes."""
    key = json.loads((out_dir / "key.json").read_text(encoding="utf-8"))
    if key["lang"] != lang:
        sys.exit(f"key.json is for {key['lang']}, not {lang}")
    with open(out_dir / "sheet.csv", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    wrong_case = [r["response"] for r in rows if key["responses"].get(r["response"], {}).get("case") != r["case"]]
    if wrong_case:
        sys.exit(f"rows {', '.join(wrong_case)}: case differs from key.json, so this sheet and key are from "
                 "different runs; find the key written with this sheet")
    changed = [r["response"] for r in rows if key["responses"][r["response"]]["reply_sha256"] != _reply_hash(r["reply"])]
    if changed and not allow_reply_changes:
        sys.exit(f"rows {', '.join(changed)}: reply text differs from the generated reply (a spreadsheet may have "
                 "rewritten it); compare them with the replies file, then rerun with --allow-reply-changes")
    per = {}
    for row in rows:
        k = key["responses"][row["response"]]
        split = lambda s: [x.strip() for x in (s or "").split("|") if x.strip()]  # noqa: E731
        try:
            dims = {d: {"score": int(row[f"{d}_score"]), "evidence": row[f"{d}_evidence"]} for d in DIMENSIONS}
        except ValueError:
            sys.exit(f"{row['response']}: every dimension needs an integer score")
        per.setdefault(k["checkpoint"], []).append({"id": k["case"], "dimensions": dims,
                                                     "critical": split(row["critical"]),
                                                     "failed_checks": split(row["failed_checks"])})
    expected = [c["id"] for c in load(lang)]
    results = {}
    for name, grades in per.items():
        (out_dir / f"grades-{name}.jsonl").write_text("".join(json.dumps(g, ensure_ascii=False) + "\n"
                                                              for g in grades), encoding="utf-8")
        r = report(grades, expected)
        results[name] = {k: r[k] for k in ("cases", "mean_weighted_score", "dimension_means", "verdict_counts")}
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("freeze")
    s = sub.add_parser("sheet")
    s.add_argument("--lang", required=True, choices=LANGS)
    s.add_argument("--out", type=Path, required=True)
    s.add_argument("runs", nargs="+", help="NAME=path/to/freetext-LANG.replies.jsonl")
    u = sub.add_parser("unblind")
    u.add_argument("--allow-reply-changes", action="store_true")
    u.add_argument("dir", type=Path)
    u.add_argument("--lang", required=True, choices=LANGS)
    args = ap.parse_args()
    if args.command == "freeze":
        print(json.dumps(freeze(), indent=2))
    elif args.command == "sheet":
        runs = dict(r.split("=", 1) for r in args.runs)
        print("wrote", sheet(args.lang, runs, args.out), "responses to", args.out / "sheet.csv")
    else:
        print(json.dumps(unblind(args.dir, args.lang, args.allow_reply_changes), indent=2))


if __name__ == "__main__":
    main()
