#!/usr/bin/env python3
"""Check that a re-scoring run (model/rescore.sh) left a complete, consistent result folder.

  python3 model/rescore_check.py model/build/rescore-YYYYMMDD --checkpoints model/build/checkpoints
  python3 model/rescore_check.py OUT --runs v8-b --params 0 --checkpoints CKPT   # a partial run of a stand-in;
                                                                  # 0 skips the size checks (parameters, vocabulary)

--checkpoints is the folder rescore.sh downloaded the checkpoints to (its CKPT).
With it, each run's aidal-best.pt and tokenizer.model must be there, at the path
files.sha256 recorded and with its hash. Then every prompt's token count and the
whole tokenizer report are recomputed with that tokenizer (sentencepiece), and the
taught replies plus --regenerate N replies per file (default 5, 'all' for every
reply), drawn by --seed, are generated again from the checkpoint (torch) and must be
identical. Re-scoring alone shows only that each score follows from its saved reply,
not that the checkpoint wrote it; the last line says what was not checked.
Run it in a clean checkout of the commit in commit.txt (it refuses uncommitted files in
model/), with --runs, if given, naming every run in the folder in RUNS order. A seed given
with --seed is named in the last line: a sample is evidence only if the seed was unknown
to whoever made the results.

It checks files, replies against the frozen benchmark items, report contents,
hashes (of the checkpoint, and of model/train.py and model/generate.py against
this checkout at the commit the run used) and the null checks. It re-scores
every saved reply with the frozen scorers and rebuilds every report's score
sections, which must match exactly: any score is a valid result, but only the
one the scorer gives. Run it from a checkout of the commit in commit.txt. It prints "rescore output complete" and exits 0, or lists
every problem and exits 1. Without --checkpoints, standard library only.
"""
import argparse
import csv
import functools
import hashlib
import json
import os
import random
import re
import secrets
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = ("train.py", "generate.py")
FROZEN = {"v1/replies.jsonl": "eval/aidal-business-eval-v1.jsonl",
          **{f"v2/strict-{l}.replies.jsonl": f"eval/v2/strict-{l}.jsonl" for l in ("en", "he")},
          **{f"v2/freetext-{l}.replies.jsonl": f"eval/v2/freetext-{l}.jsonl" for l in ("en", "he")},
          **{f"v3/numeric-{l}.replies.jsonl": f"eval/v3/numeric-{l}.jsonl" for l in ("en", "he")},
          # the second decoding column (bench_decode.py, penalty 1.0): English v2 strict and v3 only
          "p1.0/v2/strict-en.replies.jsonl": "eval/v2/strict-en.jsonl",
          "p1.0/v3/numeric-en.replies.jsonl": "eval/v3/numeric-en.jsonl"}
REFERENCES = {"v1": {"eval": "240/240", "seen": "72/72"}, "v2": {"eval": "160/160", "seen": "20/20"}}


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _head():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _eq(a, b):
    """Equal as JSON: 48.0 is not 48 and false is not 0, as they would be for ==."""
    dump = lambda x: json.dumps(x, sort_keys=True, ensure_ascii=False)
    return dump(a) == dump(b)


def _dirty(root=HERE.parent):
    """Uncommitted or untracked files under model/ ('git status --porcelain'; ignored files such as
    model/build/ do not count). The checker compares the results with this working tree, so it must be
    the commit in commit.txt and nothing else."""
    try:
        r = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--", "model"],
                           capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return ["(git status failed)"]
    return [line for line in r.stdout.split("\n") if line.strip()]


HASH_LINE = re.compile(r"([0-9a-f]{64}) [ *](.+)")


def _hash_lines(path):
    """sha256sum's lines as [(hash, path)], or None if any line is not one."""
    out = []
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.strip():
            m = HASH_LINE.fullmatch(line.rstrip("\r"))
            if not m:
                return None
            out.append((m.group(1), m.group(2)))
    return out


def _frozen(rel):
    lines = (HERE / FROZEN[rel]).read_text(encoding="utf-8").split("\n")
    return [json.loads(line) for line in lines if line.strip()]


def expected_ids(rel):
    """The question ids a reply file must answer, each once, from the frozen benchmark file."""
    return [x["id"] for x in _frozen(rel)]


FIELDS = {"v1/replies.jsonl": {"passed": bool, "reason": str, "split": str},
          "v2/strict": {"passed": bool, "reason": str, "category": str},
          "v2/freetext": {"category": str, "flags": list},
          "v3/numeric": {"passed": bool, "reason": str, "category": str, "role": str}}


ROW_FIELDS = {"v1/replies.jsonl": ("id", "split", "family", "lang", "prompt_tokens", "truncated", "stop", "passed",
                                    "reason", "reply"),
              "v2/strict": ("id", "family", "split", "stop", "prompt_tokens", "truncated", "passed", "category",
                            "reason", "reply"),
              "v2/freetext": ("id", "category", "stop", "flags", "reply"),
              "v3/numeric": ("id", "pair", "family", "variant", "role", "stop", "prompt_tokens", "truncated",
                             "passed", "category", "reason", "reply")}
FROM_ITEM = {"v1/replies.jsonl": ("split", "family", "lang"), "v2/strict": ("family", "split"),
             "v2/freetext": ("category",), "v3/numeric": ("pair", "family", "variant", "role")}


def _bare(rel):
    """A second-column file has the same rows as the frozen file of the same name."""
    return rel[len("p1.0/"):] if rel.startswith("p1.0/") else rel


def _by_prefix(table, rel):
    return next(v for k, v in table.items() if _bare(rel).startswith(k))


def _fields(rel):
    return next(v for k, v in FIELDS.items() if _bare(rel).startswith(k))


def _replies(path, field="reply"):
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").split("\n"):
            try:
                row = json.loads(line) if line.strip() else None
            except ValueError:
                continue
            if isinstance(row, dict) and isinstance(row.get("id"), str):
                out[row["id"]] = row.get(field)
    return out


def _grading_problems(out, lang, runs):
    """The blind sheet and its private key: the columns bench_v2_freetext writes, every row's case and reply
    as the key records them, and each run's 30 free-text replies exactly once, as that run wrote them."""
    import bench_v2_freetext as ft
    where, problems = out / f"grading-{lang}", []
    header = (["response", "case", "category", "prompt", "checks", "red_flags", "reply", "flags"]
              + [f"{d}_score" for d in ft.DIMENSIONS] + [f"{d}_evidence" for d in ft.DIMENSIONS]
              + ["critical", "failed_checks"])
    try:
        key = json.loads((where / "key.json").read_text(encoding="utf-8"))
        with open(where / "sheet.csv", newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            got_header = next(reader, [])
            rows = [dict(zip(got_header, r)) for r in reader]
    except (OSError, ValueError) as e:
        return [f"grading-{lang}: cannot read sheet.csv and key.json ({e})"]
    if got_header != header:
        problems.append(f"grading-{lang}/sheet.csv: not the columns bench_v2_freetext writes")
    responses = key.get("responses") if isinstance(key, dict) else None
    if not isinstance(key, dict) or key.get("lang") != lang or not isinstance(responses, dict):
        return problems + [f"grading-{lang}/key.json: must name the language {lang} and map every response"]
    if sorted(r.get("response", "") for r in rows) != sorted(responses):
        problems.append(f"grading-{lang}: the sheet's responses and key.json's do not match one to one")
    cases = {c["id"]: c for c in ft.load(lang)}
    seen = {run: [] for run in runs}
    for r in rows:
        k = responses.get(r.get("response"), {})
        k = k if isinstance(k, dict) else {}
        c = cases.get(r.get("case"))
        if not c or k.get("case") != r.get("case") or k.get("checkpoint") not in seen:
            problems.append(f"grading-{lang} {r.get('response')}: case or checkpoint differs from key.json")
            continue
        if k.get("reply_sha256") != ft._reply_hash(r.get("reply", "")):
            problems.append(f"grading-{lang} {r['response']}: reply differs from key.json")
        if (r.get("category"), r.get("prompt"), r.get("checks"), r.get("red_flags")) != (
                c["category"], c["prompt"], " | ".join(c["checks"]), " | ".join(c["red_flags"])):
            problems.append(f"grading-{lang} {r['response']}: case text differs from the frozen case")
        flags = _replies(out / k["checkpoint"] / f"v2/freetext-{lang}.replies.jsonl", "flags").get(r["case"])
        if r.get("flags") != " | ".join(flags if isinstance(flags, list) else ["<missing>"]):
            problems.append(f"grading-{lang} {r['response']}: flags differ from {k['checkpoint']}'s replies")
        if any(r.get(f"{d}_{part}") for d in ft.DIMENSIONS for part in ("score", "evidence")) \
                or r.get("critical") or r.get("failed_checks"):
            problems.append(f"grading-{lang} {r['response']}: already graded; a new sheet must be blank")
        seen[k["checkpoint"]].append((r["case"], k.get("reply_sha256")))
    for run, got in seen.items():
        written = _replies(out / run / f"v2/freetext-{lang}.replies.jsonl")
        want = sorted((cid, ft._reply_hash(written[cid])) for cid in cases if isinstance(written.get(cid), str))
        if sorted(got) != want or len(want) != len(cases):
            problems.append(f"grading-{lang}: {run}'s rows are not its {len(cases)} free-text replies, each once")
    return problems


def _label_problems(out, runs):
    """The two label samples: the columns, real items each once, their frozen question and answer, and the
    reply the last run gave, with the label columns blank."""
    problems, last = [], out / runs[-1]
    specs = (("label-sample-en.csv", "v2/strict-en.replies.jsonl",
              ["item", "question", "reference", "reply", "label", "labeller", "note"],
              lambda x: (x["prompt"], x["reference"]), ("label", "labeller", "note")),
             ("label-sample-v3-en.csv", "v3/numeric-en.replies.jsonl",
              ["item", "question", "right answer", "reply", "label", "notes"],
              lambda x: (x["q"], f"{x['gold']['value']} {x['gold']['unit']}"), ("label", "notes")))
    for name, rel, header, texts, blank in specs:
        try:
            with open(out / name, newline="", encoding="utf-8-sig") as f:
                reader = csv.reader(f)
                got = next(reader, [])
                rows = [dict(zip(got, r)) for r in reader]
        except OSError:
            problems.append(f"missing: {out / name}")
            continue
        if got != header:
            problems.append(f"{name}: not the columns the sampler writes")
            continue
        items = {x["id"]: x for x in _frozen(rel)}
        replies = _replies(last / rel)
        ids = [r["item"] for r in rows]
        if len(rows) != 60 or len(set(ids)) != 60:
            problems.append(f"{name}: expected 60 different items")
        for r in rows:
            x = items.get(r["item"])
            if not x:
                problems.append(f"{name}: {r['item']!r} is not a frozen item")
            elif (r["question"], r[header[2]]) != texts(x):
                problems.append(f"{name} {r['item']}: question or answer differs from the frozen item")
            elif r["reply"] != replies.get(r["item"]):
                problems.append(f"{name} {r['item']}: reply differs from {runs[-1]}'s reply")
            if any(r.get(c) for c in blank):
                problems.append(f"{name} {r['item']}: already labelled; a new sample must be blank")
    return problems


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
         "v3/numeric-en.replies.jsonl": 96, "v3/numeric-he.replies.jsonl": 96,
         "p1.0/v2/strict-en.replies.jsonl": 180, "p1.0/v3/numeric-en.replies.jsonl": 96}
JSON_FILES = ("v1.json", "tokenizer.json", "v1/report.json", "v2/report-en.json", "v2/report-he.json",
              "v3/report-en.json", "v3/report-he.json", "p1.0/v2/report-en.json", "p1.0/v3/report-en.json")
_CK = [("checkpoint", "sha256"), ("checkpoint", "tokenizer_sha256"), ("checkpoint", "parameters"), ("checkpoint", "ctx")]
REQUIRED = {"v1.json": _CK + [("eval", "total"), ("seen", "total")],
            "v1/report.json": [("eval", "total"), ("seen", "total")],
            "tokenizer.json": [("tokenizer",), ("by_language",)],
            **{f"v2/report-{l}.json": _CK + [("strict", "eval", "decisions", "pairs", "total"),
                                            ("strict", "eval", "numeric", "total")] for l in ("en", "he")},
            **{f"v3/report-{l}.json": _CK + [("numeric", "pairs", "total"), ("numeric", "items", "total")]
               for l in ("en", "he")},
            "p1.0/v2/report-en.json": _CK + [("strict", "eval", "decisions", "pairs", "total"),
                                             ("strict", "eval", "numeric", "total")],
            "p1.0/v3/report-en.json": _CK + [("numeric", "pairs", "total"), ("numeric", "items", "total")]}


def _json(path, problems):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        problems.append(f"missing: {path}")
    except ValueError as e:
        problems.append(f"not valid JSON: {path} ({e})")
    return None


def _lines(path):
    return sum(1 for line in path.read_text(encoding="utf-8").split("\n") if line.strip())


def _csv_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _plain(data):
    """A scorer's result as it reads back from a saved report (Counters and defaultdicts become dicts)."""
    return json.loads(json.dumps(data, ensure_ascii=False))


def _rows_by_id(path):
    rows = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").split("\n"):
            try:
                row = json.loads(line)
            except ValueError:
                continue  # reported with the line checks
            if isinstance(row, dict) and isinstance(row.get("reply"), str) and isinstance(row.get("id"), str):
                rows[row["id"]] = row
    return rows


def _rescored(d, rel, items, score, names, problems, sp=None, prompt="prompt"):
    """Each saved score must be what the frozen scorer gives the saved reply, and each
    truncation flag what its prompt length gives; with the run's tokenizer (sp), each
    prompt length must be what it gives the prompt. Returns the replies by id."""
    import benchmark as b1
    rows, wrong, cut, counted, copied = _rows_by_id(d / rel), [], [], [], []
    for x in items:
        r = rows.get(x["id"])
        if r is None:
            continue  # missing ids are reported with the line checks
        if not _eq([r.get(n) for n in names], list(score(x, r["reply"]))[:len(names)]):
            wrong.append(x["id"])
        if any(not _eq(r.get(k), x.get(k)) for k in _by_prefix(FROM_ITEM, rel)):
            copied.append(x["id"])
        if "prompt_tokens" in r and (type(r["prompt_tokens"]) is not int
                                     or r.get("truncated") is not (r["prompt_tokens"] > CTX)):
            cut.append(x["id"])
        if sp is not None and r.get("prompt_tokens") != len(sp.encode(b1.PROMPT.format(q=x[prompt]))):
            counted.append(x["id"])
    if copied:
        problems.append(f"{d.name}/{rel}: {len(copied)} replies' {', '.join(_by_prefix(FROM_ITEM, rel))} are not "
                        f"the frozen item's (first: {copied[0]})")
    if counted:
        problems.append(f"{d.name}/{rel}: {len(counted)} replies' prompt_tokens are not what the run's tokenizer "
                        f"gives their prompt (first: {counted[0]})")
    if wrong:
        problems.append(f"{d.name}/{rel}: {len(wrong)} replies' {'/'.join(names)} are not what the frozen scorer "
                        f"gives the saved reply (first: {wrong[0]})")
    if cut:
        problems.append(f"{d.name}/{rel}: {len(cut)} replies' truncated flag does not match prompt_tokens > {CTX} "
                        f"(first: {cut[0]})")
    return {i: r["reply"] for i, r in rows.items()}, rows


def _same(problems, where, saved, fresh):
    for key, value in _plain(fresh).items():
        if not isinstance(saved, dict) or not _eq(saved.get(key), value):
            problems.append(f"{where}: {key} is not what re-scoring the saved replies gives")


TAUGHT_LINE = "{passed}/{total} (taught word for word, not held out)"  # benchmark.py run_checkpoint
TOKENIZER_KEYS = {"tokenizer", "vocab_size", "ctx", "reply_tokens", "by_language"}
TOKENIZER_STATS = ("items", "mean_prompt_tokens", "max_prompt_tokens", "tokens_per_character", "byte_fallback_share",
                   "unknown_share", "prompts_over_context", "reference_answers_over_reply_budget",
                   "prompt_plus_reference_over_context")


def _files(d):
    """files.sha256 as {file name: (hash, the path rescore.sh hashed)}."""
    lines = _hash_lines(d / "files.sha256") if (d / "files.sha256").exists() else None
    return {Path(name).name: (digest, name) for digest, name in lines or []}


VOCAB = 6000


def _tokenizer_problems(d, tok, v1_items, v1_rows, problems, parameters=PARAMETERS, sp=None):
    """tokenizer.json is tokenizer_report.py on the v1 items. With the run's tokenizer (sp)
    the whole report is recomputed. Without it, the counts and token lengths are checked
    against the v1 replies' prompt_tokens only, and the shares and reference-answer counts
    only for their range."""
    import benchmark as b1
    import tokenizer_report
    where = f"{d.name}/tokenizer.json"
    if not isinstance(tok, dict):
        return
    if set(tok) != TOKENIZER_KEYS:
        problems.append(f"{where}: fields {sorted(set(tok) ^ TOKENIZER_KEYS)} differ from the fields "
                        "tokenizer_report.py writes")
    hashed = _files(d).get("tokenizer.model", (None, None))[1]
    # rescore.sh hashes "$ck/tokenizer.model" as given; tokenizer_report.py writes it as str(Path(...)),
    # which drops a leading ./ and doubled slashes
    if not (isinstance(tok.get("tokenizer"), str) and hashed is not None
            and tok["tokenizer"] == str(Path(hashed))):
        problems.append(f"{where}: tokenizer is {tok.get('tokenizer')!r}, but the tokenizer hashed in files.sha256 "
                        f"is {hashed!r}")
    wanted = [("ctx", CTX), ("reply_tokens", 80)]
    if parameters:
        wanted.append(("vocab_size", VOCAB))
    if sp is not None:
        wanted.append(("vocab_size", sp.vocab_size()))
    for key, want in wanted:
        if not _eq(tok.get(key), want):
            problems.append(f"{where}: {key} is {tok.get(key)!r}, expected {want}")
    langs = sorted({x["lang"] for x in v1_items})
    by_language = tok.get("by_language")
    if not isinstance(by_language, dict) or sorted(by_language) != langs:
        problems.append(f"{where}: by_language must hold exactly {', '.join(langs)}")
        return
    for lang in langs:
        stats = by_language[lang]
        if not isinstance(stats, dict) or sorted(stats) != sorted(TOKENIZER_STATS) or any(
                isinstance(v, bool) or not isinstance(v, (int, float)) for v in stats.values()):
            problems.append(f"{where}: {lang} must have the numbers {', '.join(TOKENIZER_STATS)}")
            continue
        mine = [x for x in v1_items if x["lang"] == lang]
        tokens = [v1_rows[x["id"]].get("prompt_tokens") for x in mine if x["id"] in v1_rows]
        if len(tokens) != len(mine) or not all(isinstance(t, int) for t in tokens):
            continue  # the v1 reply problems are reported already
        chars = sum(len(b1.PROMPT.format(q=x["q"])) for x in mine)
        fresh = {"items": len(mine), "mean_prompt_tokens": round(sum(tokens) / len(mine), 1),
                 "max_prompt_tokens": max(tokens), "tokens_per_character": round(sum(tokens) / chars, 3),
                 "prompts_over_context": sum(t > CTX for t in tokens)}
        for key, value in fresh.items():
            if not _eq(stats[key], value):
                problems.append(f"{where}: {lang} {key} is {stats[key]}, but the v1 replies' prompt_tokens give {value}")
        for key in ("byte_fallback_share", "unknown_share"):
            if not 0 <= stats[key] <= 1:
                problems.append(f"{where}: {lang} {key} must be between 0 and 1")
        for key in ("reference_answers_over_reply_budget", "prompt_plus_reference_over_context"):
            if not (isinstance(stats[key], int) and 0 <= stats[key] <= len(mine)):
                problems.append(f"{where}: {lang} {key} must be a count from 0 to {len(mine)}")
    if sp is not None:
        fresh = tokenizer_report.report(sp, v1_items, CTX, 80)
        for lang in langs:
            for key in TOKENIZER_STATS:
                got = by_language[lang].get(key) if isinstance(by_language[lang], dict) else None
                if not _eq(got, fresh[lang][key]):
                    problems.append(f"{where}: {lang} {key} is {got!r}, but the run's tokenizer gives "
                                    f"{fresh[lang][key]!r}")


def _score_problems(d, reports, problems, parameters=PARAMETERS, sp=None):
    """Re-score every saved reply with this checkout's frozen scorers and rebuild every
    report section from those scores; the saved ones must match exactly. Scoring needs no
    model, so nothing a report or a reply line says about a score is taken on trust."""
    import bench_v2_freetext as ft
    import benchmark as b1
    import benchmark_v2 as b2
    import benchmark_v3 as b3
    run = d.name
    items = b1.bt.eval_set()
    replies, rows = _rescored(d, "v1/replies.jsonl", items, b1.safe_score, ("passed", "reason"), problems, sp, "q")
    report = reports.get("v1/report.json")
    if isinstance(report, dict):
        _same(problems, f"{run}/v1/report.json", report, dict(b1.score_replies(items, replies), prompts_over_context={
            lang: sum(rows[x["id"]].get("truncated") is True for x in items if x["lang"] == lang and x["id"] in rows)
            for lang in b1.bt.LANGS}))
        if reports.get("v1.json") is not None and not _eq(reports["v1.json"], report):
            problems.append(f"{run}/v1.json must be what benchmark.py printed, the same as v1/report.json")
    taught = _json(d / "v1/taught.json", problems)
    if taught is not None:
        if not (isinstance(taught, list) and len(taught) == len(b1.TAUGHT) and all(
                isinstance(t, dict) and set(t) == {"q", "reply", "passed"} and t.get("q") == q
                and isinstance(t.get("reply"), str)
                and t.get("passed") is t["reply"].startswith(want) for t, (q, want) in zip(taught, b1.TAUGHT))):
            problems.append(f"{run}/v1/taught.json: must be the {len(b1.TAUGHT)} taught prompts in order, each with "
                            "its reply and passed = the reply starts with the taught answer")
        elif isinstance(report, dict) and report.get("taught") != TAUGHT_LINE.format(
                passed=sum(t["passed"] for t in taught), total=len(taught)):
            problems.append(f"{run}/v1/report.json: taught is not what v1/taught.json gives")
    _tokenizer_problems(d, reports.get("tokenizer.json"), items, rows, problems, parameters, sp)
    for lang in ("en", "he"):
        items = b2.tasks.load(lang)
        replies, rows = _rescored(d, f"v2/strict-{lang}.replies.jsonl", items, b2.safe_score,
                                  ("passed", "category", "reason"), problems, sp)
        free = ft.load(lang)
        free_rows = _rows_by_id(d / f"v2/freetext-{lang}.replies.jsonl")
        wrong = [c["id"] for c in free if c["id"] in free_rows and (
            free_rows[c["id"]].get("category") != c["category"]
            or not _eq(free_rows[c["id"]].get("flags"), ft.flags(c, free_rows[c["id"]]["reply"], free_rows[c["id"]].get("stop"))))]
        if wrong:
            problems.append(f"{run}/v2/freetext-{lang}.replies.jsonl: {len(wrong)} replies' category or flags are not "
                            f"what the frozen case and flag rules give (first: {wrong[0]})")
        report = reports.get(f"v2/report-{lang}.json")
        if isinstance(report, dict):
            _same(problems, f"{run}/v2/report-{lang}.json", report, {"strict": b2.score_replies(items, replies),
                                                                     "freetext": {"replies": len(free)}})
            if not _eq(report.get("strict_prompts_over_context"), sum(r.get("truncated") is True for r in rows.values())):
                problems.append(f"{run}/v2/report-{lang}.json: strict_prompts_over_context is not the number of "
                                "truncated strict replies")
        items = b3.tasks.load(lang)
        replies, rows = _rescored(d, f"v3/numeric-{lang}.replies.jsonl", items, b3.safe_score,
                                  ("passed", "category", "reason"), problems, sp)
        report = reports.get(f"v3/report-{lang}.json")
        if isinstance(report, dict):
            _same(problems, f"{run}/v3/report-{lang}.json", report, {"numeric": b3.score_replies(items, replies)})
            if not _eq(report.get("prompts_over_context"), sum(r.get("truncated") is True for r in rows.values())):
                problems.append(f"{run}/v3/report-{lang}.json: prompts_over_context is not the number of "
                                "truncated replies")
    for b, name, prefix, section, over in ((b2, "v2", "strict", "strict", "strict_prompts_over_context"),
                                           (b3, "v3", "numeric", "numeric", "prompts_over_context")):
        items = b.tasks.load("en")
        replies, rows = _rescored(d, f"p1.0/{name}/{prefix}-en.replies.jsonl", items, b.safe_score,
                                  ("passed", "category", "reason"), problems, sp)
        report = reports.get(f"p1.0/{name}/report-en.json")
        if isinstance(report, dict):
            _same(problems, f"{run}/p1.0/{name}/report-en.json", report, {section: b.score_replies(items, replies)})
            if not _eq(report.get(over), sum(r.get("truncated") is True for r in rows.values())):
                problems.append(f"{run}/p1.0/{name}/report-en.json: {over} is not the number of truncated replies")


V1_DECODING = "greedy, 80 new tokens, repetition penalty 1.2, prompt 'User: {q}\\nAidal:'"  # benchmark.py (frozen)
V2_DECODING_METHOD = "greedy, repetition penalty 1.2"  # benchmark_v2.py and benchmark_v3.py run_checkpoint
REPORT_FIELDS = {
    "v1/report.json": {"benchmark", "eval_sha256", "scorer_sha256", "eval", "seen", "taught", "checkpoint",
                       "decoding", "prompts_over_context"},
    "v2": {"benchmark", "manifest", "code_sha256", "checkpoint", "decoding", "lang", "strict",
           "strict_prompts_over_context", "freetext"},
    "v3": {"benchmark", "manifest", "code_sha256", "checkpoint", "decoding", "lang", "numeric",
           "prompts_over_context"},
    "p1.0/v2": {"benchmark", "manifest", "code_sha256", "checkpoint", "decoding", "lang", "strict",
                "strict_prompts_over_context"},
    "p1.0/v3": {"benchmark", "manifest", "code_sha256", "checkpoint", "decoding", "lang", "numeric",
                "prompts_over_context"}}


def _report_problems(d, reports, parameters, model, problems):
    """Each report has exactly the fields its benchmark writes. The metadata is rebuilt: the
    benchmark name, manifest, code hashes and decoding from this checkout, the checkpoint
    from files.sha256 (and, with the loaded checkpoint, its real size and context)."""
    import benchmark_v2 as b2
    import benchmark_v3 as b3
    run, files = d.name, _files(d)
    pt, tok = files.get("aidal-best.pt", (None, None)), files.get("tokenizer.model", (None, None))
    fixed = {"v1/report.json": {"decoding": V1_DECODING}}
    for b, name, decoding in ((b2, "v2", {"method": V2_DECODING_METHOD, "prompt": b2.PROMPT,
                                          "strict_new_tokens": b2.STRICT_TOKENS,
                                          "freetext_new_tokens": b2.FREETEXT_TOKENS}),
                              (b3, "v3", {"method": V2_DECODING_METHOD, "prompt": b3.PROMPT,
                                          "new_tokens": b3.NEW_TOKENS})):
        try:
            manifest = b.check_manifest()
        except SystemExit as e:  # the frozen files changed; the null checks report it too
            problems.append(f"this checkout's {name} manifest does not match its files: {e}")
            manifest = None
        for lang in ("en", "he"):
            fixed[f"{name}/report-{lang}.json"] = {"benchmark": b.BENCHMARK, "manifest": manifest,
                                                   "code_sha256": b.code_sha256(), "decoding": decoding, "lang": lang}
        import bench_decode  # the second column: the same items and prompt, penalty 1.0, English only
        plain = {k: v for k, v in decoding.items() if k != "freetext_new_tokens"}
        fixed[f"p1.0/{name}/report-en.json"] = {"benchmark": b.BENCHMARK, "manifest": manifest,
                                                "code_sha256": b.code_sha256(),
                                                "decoding": dict(plain, method=bench_decode.METHOD,
                                                            code_sha256=bench_decode.decoder_sha256()),
                                                "lang": "en"}
    for name, values in fixed.items():
        saved = reports.get(name)
        if not isinstance(saved, dict):
            continue
        want = REPORT_FIELDS[name if name in REPORT_FIELDS else name[:7] if name.startswith("p1.0/") else name[:2]]
        if set(saved) != want:
            problems.append(f"{run}/{name}: fields {sorted(set(saved) ^ want)} differ from the fields its "
                            "benchmark writes")
        for key, value in values.items():
            if not _eq(saved.get(key), _plain(value)):
                problems.append(f"{run}/{name}: {key} is not what this checkout's benchmark writes")
        size = (sum(p.numel() for p in model.parameters()) if model is not None
                else parameters or _get(saved, "checkpoint", "parameters"))
        checkpoint = {"path": pt[1] and str(Path(pt[1])), "sha256": pt[0], "tokenizer_sha256": tok[0], "parameters": size,
                      "ctx": model.ctx if model is not None else CTX}
        if not _eq(saved.get("checkpoint"), checkpoint):
            problems.append(f"{run}/{name}: checkpoint is {saved.get('checkpoint')!r}, expected {checkpoint!r} "
                            "(from files.sha256" + (" and the loaded checkpoint)" if model is not None else ")"))


def _run_checkpoint(checkpoints, run, d, problems, load_model):
    """The run's tokenizer (and, for regeneration, its model) from the checkpoints folder,
    if each file is where files.sha256 says it was hashed and has that hash."""
    files, ok = _files(d), True
    for name in ("aidal-best.pt", "tokenizer.model"):
        path = Path(checkpoints) / run / name
        digest, recorded = files.get(name, (None, None))
        if recorded is not None:
            where = Path(recorded) if Path(recorded).is_absolute() else HERE.parent / recorded  # rescore.sh runs at the root
            if where.resolve() != path.resolve():
                problems.append(f"{run}/files.sha256 records {recorded}, which is not {path} in the checkpoints folder")
                ok = False
        if path.is_symlink() or (path.exists() and not path.is_file()):  # lstat-based: a pipe would block the hash
            problems.append(f"{path}: the run's {name} must be an ordinary file, not a link, pipe or device")
            ok = False
        elif not path.exists():
            problems.append(f"missing: {path} (the run's {name}, to check the results against)")
            ok = False
        elif _sha256(path) != digest:
            problems.append(f"{path}: hash differs from {run}/files.sha256, so it is not the {name} the run used")
            ok = False
    if not ok:
        return None, None
    try:
        import sentencepiece as spm
    except ImportError:
        problems.append("install sentencepiece to check the token counts with --checkpoints")
        return None, None
    sp = spm.SentencePieceProcessor(model_file=str(Path(checkpoints) / run / "tokenizer.model"))
    if not load_model:
        return sp, None
    try:
        import bench_v2_generate
        model, _ = bench_v2_generate.load(Path(checkpoints) / run / "aidal-best.pt")
    except ImportError:
        problems.append("install torch to regenerate replies (or give --regenerate 0)")
        return sp, None
    except Exception as e:  # a checkpoint that does not load is a result to report, not a crash
        problems.append(f"{run}: the checkpoint does not load: {type(e).__name__}: {e}")
        return sp, None
    return sp, model


def regeneration_sample(run, rel, ids, n, seed):
    """The ids of one reply file to generate again: n of them (all for None), drawn by the seed."""
    ids = sorted(ids)
    return ids if n is None or n >= len(ids) else sorted(random.Random(f"{seed}:{run}:{rel}").sample(ids, n))


def _regenerate_problems(d, model, sp, n, seed, problems):
    """Generate the taught replies and a seeded sample of each reply file again with the
    run's checkpoint, as the benchmarks do (greedy, so the same code, checkpoint and
    tokenizer give the same text); each must be identical. Returns how many were made."""
    import bench_v2_freetext as ft
    import bench_v2_generate as bg
    import benchmark as b1
    import benchmark_v2 as b2
    import benchmark_v3 as b3
    import generate
    run, made = d.name, 0
    taught = _json(d / "v1/taught.json", [])
    for i, (q, _) in enumerate(b1.TAUGHT):
        reply, _ = generate.generate(model, sp, b1.PROMPT.format(q=q), 0)
        made += 1
        saved = taught[i] if isinstance(taught, list) and i < len(taught) and isinstance(taught[i], dict) else {}
        if saved.get("reply") != reply:
            problems.append(f"{run}/v1/taught.json: the reply to {q!r} is not what the checkpoint generates "
                            "when regenerated")
    makers = {"v1/replies.jsonl": (b1.bt.eval_set(), "q", lambda p: generate.generate(model, sp, p, 0))}
    for lang in ("en", "he"):
        makers[f"v2/strict-{lang}.replies.jsonl"] = (b2.tasks.load(lang), "prompt",
                                                     lambda p: bg.generate(model, sp, p, b2.STRICT_TOKENS))
        makers[f"v2/freetext-{lang}.replies.jsonl"] = (ft.load(lang), "prompt",
                                                       lambda p: bg.generate(model, sp, p, b2.FREETEXT_TOKENS))
        makers[f"v3/numeric-{lang}.replies.jsonl"] = (b3.tasks.load(lang), "prompt",
                                                      lambda p: bg.generate(model, sp, p, b3.NEW_TOKENS))
    import bench_decode
    makers["p1.0/v2/strict-en.replies.jsonl"] = (b2.tasks.load("en"), "prompt",
                                                 lambda p: bench_decode.generate(model, sp, p, b2.STRICT_TOKENS))
    makers["p1.0/v3/numeric-en.replies.jsonl"] = (b3.tasks.load("en"), "prompt",
                                                  lambda p: bench_decode.generate(model, sp, p, b3.NEW_TOKENS))
    for rel, (items, field, make) in makers.items():
        rows, by_id, differ = _rows_by_id(d / rel), {x["id"]: x for x in items}, []
        for i in regeneration_sample(run, rel, expected_ids(rel), n, seed):
            if i not in rows:
                continue  # reported with the line checks
            reply, stop = make(b1.PROMPT.format(q=by_id[i][field]))
            made += 1
            if (rows[i]["reply"], rows[i].get("stop")) != (reply, stop):
                differ.append(i)
        if differ:
            problems.append(f"{run}/{rel}: {len(differ)} replies are not what the checkpoint generates when "
                            f"regenerated (seed {seed}): {', '.join(differ)}")
    return made


RUN_FILES = ("files.sha256", "tokenizer.json", "v1.json", "v1/report.json", "v1/taught.json", "v2/report-en.json",
             "v2/report-he.json", "v3/report-en.json", "v3/report-he.json", "p1.0/v2/report-en.json",
             "p1.0/v3/report-en.json", *LINES)
OUT_FILES = ("commit.txt", "code.sha256", "v1-null-check.json", "v2-null-check.json", "v3-null-check.json",
             "grading-en/key.json", "grading-en/sheet.csv", "grading-he/key.json", "grading-he/sheet.csv",
             "label-sample-en.csv", "label-sample-v3-en.csv")


def _links(out):
    """Symbolic links anywhere in the folder, found without following any: rescore.sh writes
    ordinary files and folders, and a link could point the checker at files from elsewhere."""
    found = []
    for root, dirs, files in os.walk(out, followlinks=False):
        for name in dirs + files:
            if os.path.islink(os.path.join(root, name)):
                found.append(Path(root, name).relative_to(out).as_posix())
    return sorted(found)


def _special(out):
    """Entries that are neither ordinary files, folders nor links (named pipes, sockets, devices), found
    with lstat before anything is opened: reading a named pipe would wait forever."""
    import stat
    found = []
    for root, dirs, files in os.walk(out, followlinks=False):
        for name in dirs + files:
            mode = os.lstat(os.path.join(root, name)).st_mode
            if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode) or stat.S_ISLNK(mode)):
                found.append(Path(root, name).relative_to(out).as_posix())
    return sorted(found)


def _tree_problems(out, runs):
    """Only the files rescore.sh writes: anything else (a summary, another language's report,
    weights) is not part of the results."""
    want = set(OUT_FILES) | {f"{run}/{name}" for run in runs for name in RUN_FILES}
    have = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    extra = sorted(have - want)
    problems = []
    folders = {str(Path(name).parent) for name in want} - {"."}  # every folder that holds a results file
    folders |= {str(parent) for f in list(folders) for parent in Path(f).parents} - {"."}
    odd = sorted({p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_dir()} - folders)
    if odd:
        problems.append("unexpected folders in the results folder (rescore.sh does not make them): " + ", ".join(odd))
    weights = [p for p in extra if p.endswith((".pt", ".part")) or p.endswith("tokenizer.model")]
    if weights:
        problems.append("weights or tokenizers must not be in the results folder: " + ", ".join(weights))
    if extra:
        problems.append("unexpected files in the results folder (rescore.sh does not write them; with --runs, "
                        "name every run in it): " + ", ".join(extra))
    return problems


def _replay_problems(out, runs):
    """Write the grading sheets and the label samples again from the runs' replies, as rescore.sh
    does: the sheets with the shuffle seed in their key, the samples with the samplers' fixed seeds.
    The files must be byte for byte the same, so no row was moved, renumbered, swapped or picked."""
    import tempfile
    import freetext_sheet
    import bench_v2_freetext as ft
    import bench_v2_labels
    import bench_v3_labels
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for lang in ("en", "he"):
            key = _json(out / f"grading-{lang}" / "key.json", [])
            if not (isinstance(key, dict) and set(key) == {"lang", "seed", "responses"} and type(key["seed"]) is int):
                problems.append(f"grading-{lang}/key.json: must hold lang, the shuffle seed (a whole number) and "
                                "responses, as bench_v2_freetext.py writes it")
                continue
            freetext_sheet.sheet(lang, {run: out / run / f"v2/freetext-{lang}.replies.jsonl" for run in runs},
                     tmp / f"grading-{lang}", key["seed"])
            for name in ("sheet.csv", "key.json"):
                if (tmp / f"grading-{lang}" / name).read_bytes() != (out / f"grading-{lang}" / name).read_bytes():
                    problems.append(f"grading-{lang}/{name} is not what freetext_sheet.py writes from the runs' "
                                    "replies with the key's shuffle seed (rows moved, renumbered or changed; "
                                    "--runs must list the runs in RUNS order)")
        last = out / runs[-1]
        bench_v2_labels.sample(last / "v2/strict-en.replies.jsonl", "en", 60, tmp / "label-sample-en.csv")
        bench_v3_labels.sample(last / "v3/numeric-en.replies.jsonl", 60, tmp / "label-sample-v3-en.csv")
        for name in ("label-sample-en.csv", "label-sample-v3-en.csv"):
            if (tmp / name).read_bytes() != (out / name).read_bytes():
                problems.append(f"{name} is not what the sampler writes from {runs[-1]}'s replies (items picked "
                                "by hand, or rows changed)")
    return problems


def _guarded(problems, where, fn, *args):
    """A malformed folder is a problem to list, not a crash."""
    try:
        return fn(*args)
    except Exception as e:  # noqa: BLE001
        problems.append(f"{where}: could not be checked, the files are malformed ({type(e).__name__}: {e})")
        return None


def _null_problems(out, problems):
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
    if v1 is not None and (not isinstance(v1, dict)
                           or v1.get("reference answers (must be full marks)") != REFERENCES["v1"]):
        problems.append(f"v1-null-check.json: reference answers must be {REFERENCES['v1']}")
    v2 = _json(out / "v2-null-check.json", problems)
    if v2 is not None:
        for lang in ("en", "he"):
            if not isinstance(v2, dict) or v2.get(f"{lang}: reference replies") != REFERENCES["v2"]:
                problems.append(f"v2-null-check.json: {lang} reference replies must be {REFERENCES['v2']}")
    v3 = _json(out / "v3-null-check.json", problems)
    if v3 is not None:
        for lang in ("en", "he"):
            if not isinstance(v3, dict) or v3.get(f"{lang}: reference answers") != "96/96":
                problems.append(f"v3-null-check.json: {lang} reference answers must be 96/96")
        for name, r in (v3.items() if isinstance(v3, dict) else ()):
            if ": null: " in name and not (isinstance(r, dict) and str(r.get("pairs", "")).split("/")[0] == "0"):
                problems.append(f"v3-null-check.json: {name} must score 0 pairs")


def _code_problems(out, problems):
    lines = _hash_lines(out / "code.sha256") if (out / "code.sha256").exists() else None
    want = [(_sha256(HERE / name), f"model/{name}") for name in CODE]
    if lines != want:
        problems.append("code.sha256 must be exactly the hashes of " + " and ".join(n for _, n in want)
                        + " in this checkout, as rescore.sh writes them")


def _run_problems(out, run, parameters, checkpoints, regenerate, info, problems):
    d = out / run
    lines = _hash_lines(d / "files.sha256") if (d / "files.sha256").exists() else None
    hashes = {Path(name).name: digest for digest, name in lines or []}
    if lines is None or [Path(name).name for _, name in lines] != ["aidal-best.pt", "tokenizer.model"] \
            or len({str(Path(name).parent) for _, name in lines}) != 1:
        problems.append(f"{run}/files.sha256 must be exactly sha256sum's two lines for the run's aidal-best.pt and "
                        "tokenizer.model, in one folder")
    reports = {name: _json(d / name, problems) for name in JSON_FILES}
    for rel, n in LINES.items():
        path = d / rel
        if not path.exists():
            problems.append(f"missing: {path}")
            continue
        if _lines(path) != n:
            problems.append(f"{path}: {_lines(path)} replies, expected {n}")
        ids, odd = [], []
        for i, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError:
                problems.append(f"{path} line {i}: not valid JSON")
                continue
            if not isinstance(row, dict) or not isinstance(row.get("reply"), str):
                problems.append(f"{path} line {i}: no reply text")
            elif any(not isinstance(row.get(f), t) for f, t in _fields(rel).items()):
                problems.append(f"{path} line {i}: needs {', '.join(_fields(rel))} (the score and its reason)")
            elif set(row) != set(_by_prefix(ROW_FIELDS, rel)):
                odd.append(i)
            ids.append(row.get("id") if isinstance(row, dict) else None)
        if odd:
            problems.append(f"{path}: {len(odd)} lines' fields differ from the fields the benchmark writes "
                            f"(first: line {odd[0]})")
        if not all(isinstance(i, str) for i in ids) or sorted(ids) != sorted(expected_ids(rel)):
            problems.append(f"{path}: the ids are not each frozen item of {FROZEN[rel]} exactly once")
    for name in JSON_FILES:
        if reports.get(name) is None:
            continue
        for keys in REQUIRED[name]:
            if _get(reports[name], *keys) is None:
                problems.append(f"{run}/{name}: missing {'.'.join(keys)}")
    for name in ("v1.json", "v2/report-en.json", "v2/report-he.json", "v3/report-en.json", "v3/report-he.json"):
        r = reports.get(name)
        if not isinstance(r, dict) or not isinstance(r.get("checkpoint"), dict):
            continue
        ck = r["checkpoint"]
        if hashes and (ck.get("sha256"), ck.get("tokenizer_sha256")) != (hashes.get("aidal-best.pt"),
                                                                      hashes.get("tokenizer.model")):
            problems.append(f"{run}/{name}: checkpoint or tokenizer hash differs from files.sha256")
        if parameters and not _eq(ck.get("parameters"), parameters):
            problems.append(f"{run}/{name}: {ck.get('parameters')} parameters, expected {parameters}; "
                            "report it, do not change the expected size")
        if not _eq(ck.get("ctx"), CTX):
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
    sp, model = (_run_checkpoint(checkpoints, run, d, problems, regenerate != 0) if checkpoints else (None, None))
    _guarded(problems, f"{run} re-scoring", _score_problems, d, reports, problems, parameters, sp)
    _guarded(problems, f"{run} report metadata", _report_problems, d, reports, parameters, model, problems)
    if model is not None:
        info["regenerated"] += _guarded(problems, f"{run} regeneration", _regenerate_problems, d, model, sp,
                                        regenerate, info["seed"], problems) or 0


def check(out, runs=RUNS, parameters=PARAMETERS, checkpoints=None, regenerate=0, seed=None, info=None):
    """regenerate: how many replies per file to generate again (None for all) with --checkpoints.
    info, if given, receives how many replies were regenerated of how many, and the seed."""
    import benchmark as b1
    out, problems, runs = Path(out), [], tuple(runs)
    info = {} if info is None else info
    info.update(regenerated=0, replies=len(runs) * (len(b1.TAUGHT) + sum(LINES.values())),
                seed=seed if seed is not None else secrets.randbelow(10 ** 6), seed_given=seed is not None)
    if out.is_symlink():  # os.walk would follow it without saying so
        return [f"{out} is a symbolic link; give the results folder itself, not a symbolic link to it"]
    if not out.is_dir():
        return [f"no such folder: {out}"]
    special = _special(out)
    if special:  # before anything is opened: a named pipe would block the read
        return [f"special files (named pipes, sockets or devices) are not results rescore.sh writes: "
                f"{', '.join(special)}"]
    links = _links(out)
    if links:  # before anything is read through them
        return [f"symbolic links are not results rescore.sh writes; replace them with the files: {', '.join(links)}"]
    if len(set(runs)) != len(runs):
        return ["--runs names a run twice: " + " ".join(runs)]
    bad = [r for r in runs if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", r) or ".." in r]
    if bad:  # a path such as ../elsewhere would read outside the folder, past the link scan
        return [f"--runs: not a run name (lowercase letters, digits, . _ -; no / or ..): {', '.join(map(repr, bad))}"]
    dirty = _dirty()
    if dirty:
        problems.append("this checkout has uncommitted changes in model/, so it is not the commit in commit.txt: "
                        + "; ".join(dirty[:5]) + ("; ..." if len(dirty) > 5 else "") + ". Check in a clean checkout")
    commit = _guarded(problems, "commit.txt", lambda f: f.read_text(encoding="utf-8").strip() if f.is_file() else "",
                      out / "commit.txt") or ""
    head = _head()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        problems.append("commit.txt must hold the 40-character commit the run used")
    elif commit != head:
        problems.append(f"commit.txt is {commit[:12]} but this checkout is {head[:12] or 'not a Git checkout'}; "
                        "check out the run's commit and run the checker again")
    _guarded(problems, "code.sha256", _code_problems, out, problems)
    _guarded(problems, "null checks", _null_problems, out, problems)
    for run in runs:
        _guarded(problems, run, _run_problems, out, run, parameters, checkpoints, regenerate, info, problems)
    for lang in ("en", "he"):
        if not (out / f"grading-{lang}" / "key.json").exists():
            problems.append(f"missing: {out / f'grading-{lang}' / 'key.json'} (keep it private)")
        if not (out / f"grading-{lang}" / "sheet.csv").exists():
            problems.append(f"missing: {out / f'grading-{lang}' / 'sheet.csv'}")
        else:
            problems += _guarded(problems, f"grading-{lang}", _grading_problems, out, lang, runs) or []
    problems += _guarded(problems, "label samples", _label_problems, out, runs) or []
    if not any("missing:" in p or "grading-" in p and "cannot read" in p for p in problems):
        problems += _guarded(problems, "grading sheets and label samples", _replay_problems, out, runs) or []
    problems += _tree_problems(out, runs)
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--runs", nargs="+", default=list(RUNS))
    parser.add_argument("--params", type=int, default=PARAMETERS)
    parser.add_argument("--checkpoints", type=Path, help="rescore.sh's CKPT folder, to recompute the token counts")
    def how_many(value):
        if value == "all":
            return None
        if value.isdigit():
            return int(value)
        raise argparse.ArgumentTypeError(f"{value!r} is not a whole number or 'all'")

    parser.add_argument("--regenerate", type=how_many, default=5, help="replies per file to generate again with --checkpoints "
                        "(needs torch): a number, 0 for none or 'all'; the taught replies are always included")
    parser.add_argument("--seed", type=int, help="which replies to regenerate (default: a new random seed)")
    args = parser.parse_args()
    regenerate = args.regenerate
    info = {}
    problems = check(args.out, args.runs, args.params, args.checkpoints, regenerate if args.checkpoints else 0,
                     args.seed, info)
    for p in problems:
        print(p)
    n = len(args.runs)
    sizes = "; fixed sizes not checked (--params 0)" if not args.params else ""
    if problems:
        print(f"{len(problems)} problems")
    elif not args.checkpoints:
        print(f"rescore output complete except token counts and reply provenance: {n} runs (not checked; give "
              f"--checkpoints, the folder rescore.sh downloaded the checkpoints to){sizes}")
    elif regenerate == 0:
        print(f"rescore output complete except reply provenance: {n} runs (no replies regenerated){sizes}")
    else:
        chosen = (", chosen with --seed: a sample is evidence only if whoever made the results could not know "
                  "the seed" if info["seed_given"] else "")
        print(f"rescore output complete: {n} runs; {info['regenerated']} of {info['replies']} replies regenerated "
              f"from the checkpoints, all identical (seed {info['seed']}{chosen}){sizes}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
