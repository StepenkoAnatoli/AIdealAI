#!/usr/bin/env python3
"""Check that a re-scoring run (model/rescore.sh) left a complete, consistent result folder.

  python3 model/rescore_check.py model/build/rescore-YYYYMMDD --checkpoints model/build/checkpoints
  python3 model/rescore_check.py OUT --runs v8-b --params 0 --checkpoints CKPT   # a partial run of a stand-in;
                                                                  # 0 skips the size checks (parameters, vocabulary)

--checkpoints is the folder rescore.sh downloaded the checkpoints to (its CKPT).
With it, every prompt's token count and the whole tokenizer report are recomputed
with each run's own tokenizer.model, after checking its hash against files.sha256;
that needs sentencepiece. Without it the token counts are only checked against each
other, and the last line says they were not checked.

It checks files, replies against the frozen benchmark items, report contents,
hashes (of the checkpoint, and of model/train.py and model/generate.py against
this checkout at the commit the run used) and the null checks. It re-scores
every saved reply with the frozen scorers and rebuilds every report's score
sections, which must match exactly: any score is a valid result, but only the
one the scorer gives. Run it from a checkout of the commit in commit.txt. It prints "rescore output complete" and exits 0, or lists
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


def _frozen(rel):
    lines = (HERE / FROZEN[rel]).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def expected_ids(rel):
    """The question ids a reply file must answer, each once, from the frozen benchmark file."""
    return [x["id"] for x in _frozen(rel)]


FIELDS = {"v1/replies.jsonl": {"passed": bool, "reason": str, "split": str},
          "v2/strict": {"passed": bool, "reason": str, "category": str},
          "v2/freetext": {"category": str, "flags": list},
          "v3/numeric": {"passed": bool, "reason": str, "category": str, "role": str}}


def _fields(rel):
    return next(v for k, v in FIELDS.items() if rel.startswith(k))


def _replies(path, field="reply"):
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line) if line.strip() else None
            except ValueError:
                continue
            if isinstance(row, dict) and "id" in row:
                out[str(row["id"])] = row.get(field)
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


def _plain(data):
    """A scorer's result as it reads back from a saved report (Counters and defaultdicts become dicts)."""
    return json.loads(json.dumps(data, ensure_ascii=False))


def _rows_by_id(path):
    rows = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue  # reported with the line checks
            if isinstance(row, dict) and isinstance(row.get("reply"), str):
                rows[row.get("id")] = row
    return rows


def _rescored(d, rel, items, score, names, problems, sp=None, prompt="prompt"):
    """Each saved score must be what the frozen scorer gives the saved reply, and each
    truncation flag what its prompt length gives; with the run's tokenizer (sp), each
    prompt length must be what it gives the prompt. Returns the replies by id."""
    import benchmark as b1
    rows, wrong, cut, counted = _rows_by_id(d / rel), [], [], []
    for x in items:
        r = rows.get(x["id"])
        if r is None:
            continue  # missing ids are reported with the line checks
        if [r.get(n) for n in names] != list(score(x, r["reply"]))[:len(names)]:
            wrong.append(x["id"])
        if "prompt_tokens" in r and (not isinstance(r["prompt_tokens"], int)
                                     or r.get("truncated") is not (r["prompt_tokens"] > CTX)):
            cut.append(x["id"])
        if sp is not None and r.get("prompt_tokens") != len(sp.encode(b1.PROMPT.format(q=x[prompt]))):
            counted.append(x["id"])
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
        if not isinstance(saved, dict) or saved.get(key) != value:
            problems.append(f"{where}: {key} is not what re-scoring the saved replies gives")


TAUGHT_LINE = "{passed}/{total} (taught word for word, not held out)"  # benchmark.py run_checkpoint
TOKENIZER_STATS = ("items", "mean_prompt_tokens", "max_prompt_tokens", "tokens_per_character", "byte_fallback_share",
                   "unknown_share", "prompts_over_context", "reference_answers_over_reply_budget",
                   "prompt_plus_reference_over_context")


def _files(d):
    """files.sha256 as {file name: (hash, the path rescore.sh hashed)}."""
    files = {}
    if (d / "files.sha256").exists():
        for line in (d / "files.sha256").read_text().splitlines():
            if line.strip():
                digest, name = line.split(maxsplit=1)
                files[Path(name.strip()).name] = (digest, name.strip())
    return files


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
    hashed = _files(d).get("tokenizer.model", (None, None))[1]
    if tok.get("tokenizer") != hashed:  # rescore.sh hashes and reports the same "$ck/tokenizer.model"
        problems.append(f"{where}: tokenizer is {tok.get('tokenizer')!r}, but the tokenizer hashed in files.sha256 "
                        f"is {hashed!r}")
    wanted = [("ctx", CTX), ("reply_tokens", 80)]
    if parameters:
        wanted.append(("vocab_size", VOCAB))
    if sp is not None:
        wanted.append(("vocab_size", sp.vocab_size()))
    for key, want in wanted:
        if tok.get(key) != want:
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
            if stats[key] != value:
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
                if got != fresh[lang][key]:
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
        if reports.get("v1.json") is not None and reports["v1.json"] != report:
            problems.append(f"{run}/v1.json must be what benchmark.py printed, the same as v1/report.json")
    taught = _json(d / "v1/taught.json", problems)
    if taught is not None:
        if not (isinstance(taught, list) and len(taught) == len(b1.TAUGHT) and all(
                isinstance(t, dict) and t.get("q") == q and isinstance(t.get("reply"), str)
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
            or free_rows[c["id"]].get("flags") != ft.flags(c, free_rows[c["id"]]["reply"], free_rows[c["id"]].get("stop")))]
        if wrong:
            problems.append(f"{run}/v2/freetext-{lang}.replies.jsonl: {len(wrong)} replies' category or flags are not "
                            f"what the frozen case and flag rules give (first: {wrong[0]})")
        report = reports.get(f"v2/report-{lang}.json")
        if isinstance(report, dict):
            _same(problems, f"{run}/v2/report-{lang}.json", report, {"strict": b2.score_replies(items, replies),
                                                                     "freetext": {"replies": len(free)}})
            if report.get("strict_prompts_over_context") != sum(r.get("truncated") is True for r in rows.values()):
                problems.append(f"{run}/v2/report-{lang}.json: strict_prompts_over_context is not the number of "
                                "truncated strict replies")
        items = b3.tasks.load(lang)
        replies, rows = _rescored(d, f"v3/numeric-{lang}.replies.jsonl", items, b3.safe_score,
                                  ("passed", "category", "reason"), problems, sp)
        report = reports.get(f"v3/report-{lang}.json")
        if isinstance(report, dict):
            _same(problems, f"{run}/v3/report-{lang}.json", report, {"numeric": b3.score_replies(items, replies)})
            if report.get("prompts_over_context") != sum(r.get("truncated") is True for r in rows.values()):
                problems.append(f"{run}/v3/report-{lang}.json: prompts_over_context is not the number of "
                                "truncated replies")


def _run_tokenizer(checkpoints, run, hashes, problems):
    """The run's own tokenizer.model from the checkpoints folder, if its hash is the one in files.sha256."""
    path = Path(checkpoints) / run / "tokenizer.model"
    if not path.exists():
        problems.append(f"missing: {path} (the run's tokenizer, to check the token counts)")
        return None
    if _sha256(path) != hashes.get("tokenizer.model"):
        problems.append(f"{path}: hash differs from {run}/files.sha256, so it is not the tokenizer the run used")
        return None
    try:
        import sentencepiece as spm
    except ImportError:
        problems.append("install sentencepiece to check the token counts with --checkpoints")
        return None
    return spm.SentencePieceProcessor(model_file=str(path))


def check(out, runs=RUNS, parameters=PARAMETERS, checkpoints=None):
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
                elif any(not isinstance(row.get(f), t) for f, t in _fields(rel).items()):
                    problems.append(f"{path} line {i}: needs {', '.join(_fields(rel))} (the score and its reason)")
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
        sp = _run_tokenizer(checkpoints, run, hashes, problems) if checkpoints else None
        _score_problems(d, reports, problems, parameters, sp)

    for lang in ("en", "he"):
        if not (out / f"grading-{lang}" / "key.json").exists():
            problems.append(f"missing: {out / f'grading-{lang}' / 'key.json'} (keep it private)")
        if not (out / f"grading-{lang}" / "sheet.csv").exists():
            problems.append(f"missing: {out / f'grading-{lang}' / 'sheet.csv'}")
        else:
            problems += _grading_problems(out, lang, runs)
    problems += _label_problems(out, runs)
    weights = [p for p in out.rglob("*") if p.suffix in (".pt", ".part") or p.name == "tokenizer.model"]
    if weights:
        problems.append("weights or tokenizers must not be in the results folder: " + ", ".join(map(str, weights)))
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--runs", nargs="+", default=list(RUNS))
    parser.add_argument("--params", type=int, default=PARAMETERS)
    parser.add_argument("--checkpoints", type=Path, help="rescore.sh's CKPT folder, to recompute the token counts")
    args = parser.parse_args()
    problems = check(args.out, args.runs, args.params, args.checkpoints)
    for p in problems:
        print(p)
    if problems:
        print(f"{len(problems)} problems")
    elif args.checkpoints:
        print(f"rescore output complete: {len(args.runs)} runs")
    else:
        print(f"rescore output complete except token counts: {len(args.runs)} runs (token counts not checked; "
              "give --checkpoints, the folder rescore.sh downloaded the checkpoints to)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
