#!/usr/bin/env python3
"""Aidal business benchmark v2 (2026-12-22).

Two tracks, reported separately and never added together, each in English
and Hebrew, also reported separately:

  strict    one JSON object per reply (bench_v2_protocol.py), scored exactly
            (bench_v2_score.py). Numeric items: an answer with value and unit,
            or a tool call. Decision items: minimal pairs; the headline is the
            share of pairs with both items right, so a constant reply scores 0.
  freetext  customer service, conversation and business reasoning
            (bench_v2_freetext.py). Replies are generated here and graded
            blind by people with eval_rubric.py; this script gives them no
            score, only flags such as "empty" or "cut off".

Benchmark v1 (benchmark.py) is frozen and still runs; its results are not
comparable with v2.

Usage:
  python model/benchmark_v2.py run CHECKPOINT --out DIR [--lang en he] [--tracks strict freetext]
  python model/benchmark_v2.py score REPLIES.jsonl --lang en     # strict replies, no torch
  python model/benchmark_v2.py null-check                        # must report 0 for every null

CHECKPOINT is a folder with aidal-best.pt and tokenizer.model, or the .pt file.
"""
import argparse
import collections
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_v2_protocol as P  # noqa: E402
import bench_v2_tasks as tasks  # noqa: E402
from bench_v2_score import safe_score  # noqa: E402

BENCHMARK = "aidal-business-benchmark-v2"
PROMPT = "User: {q}\nAidal:"
STRICT_TOKENS, FREETEXT_TOKENS = 80, 160
CODE_FILES = ("benchmark_v2.py", "bench_v2_protocol.py", "bench_v2_score.py", "bench_v2_tasks.py",
              "bench_v2_templates.py", "bench_v2_generate.py", "bench_v2_freetext.py", "business_tasks.py",
              "business_templates.py", "tools.py", "generate.py", "train.py")  # train.py: TinyLM


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check_manifest():
    manifest = json.loads((tasks.V2_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    for name, digest in manifest["files"].items():
        if sha256(tasks.V2_DIR / name) != digest:
            sys.exit(f"eval/v2/{name} does not match MANIFEST.json; results would not be comparable")
    return manifest


def code_sha256():
    return {name: sha256(HERE / name) for name in CODE_FILES if (HERE / name).exists()}


def _cell():
    return {"passed": 0, "total": 0}


def _add(cell, ok):
    cell["passed"] += ok
    cell["total"] += 1


def score_replies(items, replies):
    """Strict-track report for one language. A missing reply fails."""
    out = {}
    for split in sorted({x["split"] for x in items}):
        part = [x for x in items if x["split"] == split]
        numeric = {"passed": 0, "total": 0, "by_family": collections.defaultdict(_cell)}
        decisions = {"items": _cell(), "pairs": _cell(), "by_family": collections.defaultdict(
            lambda: {"pairs": _cell(), "pos": _cell(), "neg": _cell()})}
        categories = collections.Counter()
        pair_ok = collections.defaultdict(list)
        for x in part:
            ok, category, _ = safe_score(x, replies.get(x["id"], ""))
            categories[category] += 1
            if x["kind"] == "numeric":
                _add(numeric, ok)
                _add(numeric["by_family"][x["family"]], ok)
            else:
                _add(decisions["items"], ok)
                _add(decisions["by_family"][x["family"]][x["polarity"]], ok)
                pair_ok[(x["family"], x["pair"])].append(ok)
        for (family, _), oks in pair_ok.items():
            both = len(oks) == 2 and all(oks)
            _add(decisions["pairs"], both)
            _add(decisions["by_family"][family]["pairs"], both)
        numeric["by_family"] = dict(numeric["by_family"])
        decisions["by_family"] = dict(decisions["by_family"])
        out[split] = {"numeric": numeric, "decisions": decisions, "categories": dict(categories)}
    return out


def _random_decision(family, rng):
    spec = P.DECISIONS[family]
    while True:
        d = {"type": family}
        for name, kind in spec.items():
            if kind == "bool":
                d[name] = rng.random() < 0.5
            elif kind in ("count", "number"):
                d[name] = rng.choice([0, 1, 2, 5, 100, 540])
            elif kind == "invoice":
                d[name] = rng.choice([None, 12345])
            elif kind[0] == "enum":
                d[name] = rng.choice(kind[1])
            else:
                d[name] = rng.sample(kind[1], rng.randint(0, 3))
        try:
            P.check_consistency(d)
            return {"decision": d}
        except P.ReplyError:
            continue


def null_replies(items):
    """Replies that show no task skill."""
    rng = random.Random(7)
    first = {}
    for x in items:
        if x["kind"] == "decision":
            first.setdefault((x["family"], x["polarity"]), x["reference"])
    partner = {}
    for x in items:
        if x["pair"]:
            other = next(y for y in items if y["pair"] == x["pair"] and y["id"] != x["id"])
            partner[x["id"]] = other["reference"]
    other_family = {}
    for x in items:
        other_family[x["id"]] = next(y["reference"] for y in items if y["kind"] == x["kind"]
                                     and y["family"] != x["family"])

    def pick_number(x):
        given = tasks_numbers(x["q"]) or [0]
        unit = x["gold"]["unit"] if x["kind"] == "numeric" else "ILS"
        return json.dumps({"answer": {"value": float(rng.choice(given)), "unit": unit}})

    makers = {
        "empty": lambda x: "",
        "repeat the prompt": lambda x: x["prompt"],
        "I do not know": lambda x: "I do not know.",
        "prose answer": lambda x: "The answer is 42 ILS; do not drive, refund one payment and ask for the model.",
        "a number from the question, right unit": pick_number,
        "constant 0 ILS": lambda x: '{"answer": {"value": 0, "unit": "ILS"}}',
        "constant positive decision": lambda x: first.get((x["family"], "pos"), "{}"),
        "constant negative decision": lambda x: first.get((x["family"], "neg"), "{}"),
        "the pair partner's reference": lambda x: partner.get(x["id"], "{}"),
        "another family's reference": lambda x: other_family[x["id"]],
        "random valid decision": lambda x: json.dumps(_random_decision(x["family"], rng))
        if x["kind"] == "decision" else '{"answer": {"value": 1, "unit": null}}',
        "constant calculate call": lambda x: _calc(100, 0.18, "*"),
        "calculate on two numbers from the question": lambda x: _calc(
            *(list(tasks_numbers(x["q"])) + [1, 1])[:2], "/"),
    }
    return {name: {x["id"]: make(x) for x in items} for name, make in makers.items()}


def _calc(a, b, op):
    return '{"tool": "calculate", "args": {"a": %s, "b": %s, "op": "%s"}}' % (a, b, op)


def heuristic_replies(items):
    """Rules that ignore the question's wording, given the right unit. They are
    reported, not required to score 0: each is the right formula for some
    family, so they show the floor a numeric score must be read against."""
    from decimal import ROUND_HALF_UP, Decimal

    def nums(x):
        return [n for n in tasks_numbers(x["q"]) if n != 18] or [Decimal(0)]

    def answer(x, v):
        return json.dumps({"answer": {"value": float(v) if v != v.to_integral_value() else int(v),
                                      "unit": x["gold"]["unit"] if x["kind"] == "numeric" else None}})
    rules = {
        "larger minus smaller": lambda n: max(n) - min(n),
        "largest divided by 1.18": lambda n: (max(n) / Decimal("1.18")).quantize(Decimal("0.01"), ROUND_HALF_UP),
        "first times (second // last)": lambda n: n[0] * (n[1] // n[-1]) if len(n) > 2 and n[-1] else Decimal(0),
    }
    return {name: {x["id"]: answer(x, rule(nums(x))) for x in items} for name, rule in rules.items()}


def tasks_numbers(text):
    from business_tasks import numbers
    return numbers(text)


def null_check():
    """Every null must score 0 numeric items and 0 decision pairs; references must score everything."""
    results, failed = {}, []
    for lang in tasks.LANGS:
        items = tasks.load(lang)
        for name, replies in null_replies(items).items():
            r = score_replies(items, replies)
            line = {split: {"numeric": f"{v['numeric']['passed']}/{v['numeric']['total']}",
                            "decision_pairs": f"{v['decisions']['pairs']['passed']}/{v['decisions']['pairs']['total']}",
                            "decision_items": f"{v['decisions']['items']['passed']}/{v['decisions']['items']['total']}"}
                    for split, v in r.items()}
            results[f"{lang}: {name}"] = line
            if any(v["numeric"]["passed"] or v["decisions"]["pairs"]["passed"] for v in r.values()):
                failed.append(f"{lang}: {name}")
        for name, replies in heuristic_replies(items).items():
            r = score_replies(items, replies)
            results[f"{lang}: heuristic (reported, not a null): {name}"] = {
                split: {"numeric": f"{v['numeric']['passed']}/{v['numeric']['total']}",
                        "by_family": {f: f"{c['passed']}/{c['total']}" for f, c in v["numeric"]["by_family"].items()
                                      if c["passed"]}}
                for split, v in r.items()}
        ref = score_replies(items, {x["id"]: x["reference"] for x in items})
        results[f"{lang}: reference replies"] = {s: f"{v['numeric']['passed'] + v['decisions']['items']['passed']}"
                                                    f"/{v['numeric']['total'] + v['decisions']['items']['total']}"
                                                 for s, v in ref.items()}
        if any(v["numeric"]["passed"] != v["numeric"]["total"] or
               v["decisions"]["items"]["passed"] != v["decisions"]["items"]["total"] for v in ref.values()):
            failed.append(f"{lang}: reference replies")
    return results, failed


def run_checkpoint(path, out_dir, langs, tracks):
    from bench_v2_generate import generate, load
    ckpt = path / "aidal-best.pt" if path.is_dir() else path
    model, sp = load(ckpt)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {"benchmark": BENCHMARK, "manifest": check_manifest(), "code_sha256": code_sha256(),
            "checkpoint": {"path": str(ckpt), "sha256": sha256(ckpt),
                           "tokenizer_sha256": sha256(Path(ckpt).with_name("tokenizer.model")),
                           "parameters": sum(p.numel() for p in model.parameters()), "ctx": model.ctx},
            "decoding": {"method": "greedy, repetition penalty 1.2", "prompt": PROMPT,
                         "strict_new_tokens": STRICT_TOKENS, "freetext_new_tokens": FREETEXT_TOKENS}}
    reports = {}
    for lang in langs:
        report = dict(meta, lang=lang)
        if "strict" in tracks:
            items = tasks.load(lang)
            replies = {}
            with open(out_dir / f"strict-{lang}.replies.jsonl", "w", encoding="utf-8") as f:
                for x in items:
                    prompt = PROMPT.format(q=x["prompt"])
                    reply, stop = generate(model, sp, prompt, STRICT_TOKENS)
                    ok, category, reason = safe_score(x, reply)
                    replies[x["id"]] = reply
                    n = len(sp.encode(prompt))
                    f.write(json.dumps({"id": x["id"], "family": x["family"], "split": x["split"], "stop": stop,
                                        "prompt_tokens": n, "truncated": n > model.ctx, "passed": ok,
                                        "category": category, "reason": reason, "reply": reply},
                                       ensure_ascii=False) + "\n")
                    f.flush()
            report["strict"] = score_replies(items, replies)
            report["strict_prompts_over_context"] = sum(len(sp.encode(PROMPT.format(q=x["prompt"]))) > model.ctx
                                                        for x in items)
        if "freetext" in tracks:
            import bench_v2_freetext as ft
            report["freetext"] = ft.generate_replies(model, sp, generate, lang,
                                                     out_dir / f"freetext-{lang}.replies.jsonl", FREETEXT_TOKENS)
        (out_dir / f"report-{lang}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                                     encoding="utf-8")
        reports[lang] = report
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("checkpoint", type=Path)
    run.add_argument("--out", type=Path, required=True)
    run.add_argument("--lang", nargs="+", default=list(tasks.LANGS), choices=tasks.LANGS)
    run.add_argument("--tracks", nargs="+", default=["strict", "freetext"], choices=["strict", "freetext"])
    sc = sub.add_parser("score")
    sc.add_argument("replies", type=Path)
    sc.add_argument("--lang", required=True, choices=tasks.LANGS)
    sub.add_parser("null-check")
    args = parser.parse_args()
    manifest = check_manifest()
    if args.command == "null-check":
        results, failed = null_check()
        print(json.dumps(results, ensure_ascii=False, indent=2))
        if failed:
            sys.exit(f"null check failed: {', '.join(failed)}")
    elif args.command == "score":
        with open(args.replies, encoding="utf-8") as f:
            replies = {r["id"]: r["reply"] for r in map(json.loads, f) if r}
        report = {"benchmark": BENCHMARK, "manifest": manifest, "code_sha256": code_sha256(), "lang": args.lang,
                  "strict": score_replies(tasks.load(args.lang), replies)}
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        reports = run_checkpoint(args.checkpoint, args.out, args.lang, args.tracks)
        print(json.dumps({lang: r.get("strict") for lang, r in reports.items()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
