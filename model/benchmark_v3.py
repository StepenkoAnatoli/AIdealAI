#!/usr/bin/env python3
"""Aidal business benchmark v3: numeric reasoning without shortcuts (2026-12-22).

v3 replaces v2's numeric track. v2's decision and free-text tracks stay current
and are run by benchmark_v2.py; v1 and v2 are frozen for reproducibility.

The items are 48 contrast pairs per language (bench_v3_tasks.py): a base
question where the usual one-step method is right, and a variant where one
detail makes that method, or plain subtraction, wrong. Half the pairs carry
numbers that do not matter. The headline is pairs with both items right.

  python model/benchmark_v3.py run CHECKPOINT --out DIR [--lang en he]
  python model/benchmark_v3.py score REPLIES.jsonl --lang en    # saved replies; no torch
  python model/benchmark_v3.py null-check                       # every null: 0 pairs

English and Hebrew are separate files and separate reports, never added
together. Reports record the hashes of the item files, the scoring and
decoding code, the model code, the checkpoint and the tokenizer.
"""
import argparse
import collections
import hashlib
import json
import random
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bench_v3_tasks as tasks  # noqa: E402
from bench_v3_score import safe_score  # noqa: E402
from business_tasks import numbers  # noqa: E402

BENCHMARK = "aidal-business-benchmark-v3"
PROMPT = "User: {q}\nAidal:"
NEW_TOKENS = 80
CODE_FILES = ("benchmark_v3.py", "bench_v3_math.py", "bench_v3_score.py", "bench_v3_tasks.py", "bench_v3_templates.py",
              "bench_v2_protocol.py", "bench_v2_generate.py", "business_tasks.py", "tools.py", "generate.py",
              "train.py")  # train.py: TinyLM


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check_manifest():
    manifest = json.loads((tasks.V3_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    for name, digest in manifest["files"].items():
        if sha256(tasks.V3_DIR / name) != digest:
            sys.exit(f"eval/v3/{name} does not match MANIFEST.json; results would not be comparable")
    return manifest


def code_sha256():
    return {name: sha256(HERE / name) for name in CODE_FILES if (HERE / name).exists()}


def _cell():
    return {"passed": 0, "total": 0}


def score_replies(items, replies):
    """Pairs (headline), items, and breakdowns by family, variant type, role and distractors."""
    out = {"pairs": _cell(), "items": _cell(), "by_family": collections.defaultdict(_cell),
           "by_variant": collections.defaultdict(_cell), "by_role": collections.defaultdict(_cell),
           "distractors": {"with": _cell(), "without": _cell()}, "categories": collections.Counter()}
    passed = {}
    for x in items:
        ok, category, _ = safe_score(x, replies.get(x["id"], ""))
        passed[x["id"]] = ok
        out["categories"][category] += 1
        for cell in (out["items"], out["by_role"][x["role"]],
                     out["distractors"]["with" if x["distractors"] else "without"]):
            cell["total"] += 1
            cell["passed"] += ok
    pairs = collections.defaultdict(list)
    for x in items:
        pairs[x["pair"]].append(x)
    for pair, xs in pairs.items():
        ok = all(passed[x["id"]] for x in xs)
        for cell in (out["pairs"], out["by_family"][xs[0]["family"]],
                     out["by_variant"][f"{xs[0]['family']}/{xs[0]['variant']}"]):
            cell["total"] += 1
            cell["passed"] += ok
    out["by_family"], out["by_variant"], out["by_role"] = (dict(out[k]) for k in ("by_family", "by_variant", "by_role"))
    out["categories"] = dict(out["categories"])
    return out


def _calc(a, b, op):
    return '{"tool": "calculate", "args": {"a": %s, "b": %s, "op": "%s"}}' % (a, b, op)


def _answer(x, v):
    v = Decimal(v)
    return json.dumps({"answer": {"value": int(v) if v == v.to_integral_value() else float(v),
                                  "unit": x["gold"]["unit"]}})


def null_replies(items):
    """Replies that show no task skill. Each must score 0 pairs."""
    rng = random.Random(7)
    partner = {}
    by_pair = collections.defaultdict(list)
    for x in items:
        by_pair[x["pair"]].append(x)
    for xs in by_pair.values():
        for x in xs:
            partner[x["id"]] = next(y for y in xs if y is not x)
    other_family = {x["id"]: next(y for y in items if y["family"] != x["family"]) for x in items}

    def nums(x):
        return numbers(x["q"]) or [Decimal(0)]

    makers = {
        "empty": lambda x: "",
        "repeat the prompt": lambda x: x["prompt"],
        "I do not know": lambda x: "I do not know.",
        "prose answer": lambda x: "The answer is 42 ILS.",
        "a number from the question, right unit": lambda x: _answer(x, rng.choice(nums(x))),
        "constant 0, right unit": lambda x: _answer(x, 0),
        "the pair partner's answer (the shortcut)": lambda x: partner[x["id"]]["reference"],
        "the pair partner's tool call": lambda x: (partner[x["id"]]["references"][-1]),
        "another family's answer": lambda x: other_family[x["id"]]["reference"],
        "constant calculate call": lambda x: _calc(100, 0.18, "*"),
        "calculate on the first two numbers": lambda x: _calc(*(nums(x) + [Decimal(1)] * 2)[:2], "-"),
        "a decision": lambda x: '{"decision": {"type": "safety", "safe": true, "hazard": "none", "actions": [], "contact": "none"}}',
    }
    return {name: {x["id"]: make(x) for x in items} for name, make in makers.items()}


def heuristic_replies(items):
    """Rules that ignore the question's wording, given the right unit. Reported,
    not required to be 0 items: the point of v3 is that none scores pairs."""
    def nums(x):
        return [n for n in numbers(x["q"]) if n != 18] or [Decimal(0)]

    def q2(v):
        return v.quantize(Decimal("0.01"), ROUND_HALF_UP)
    rules = {
        "larger minus smaller": lambda n: max(n) - min(n),
        "first minus second": lambda n: n[0] - n[1] if len(n) > 1 else n[0],
        "sum of all": lambda n: sum(n),
        "product of the first two": lambda n: n[0] * n[1] if len(n) > 1 else n[0],
        "largest divided by 1.18": lambda n: q2(max(n) / Decimal("1.18")),
        "largest times 1.18": lambda n: q2(max(n) * Decimal("1.18")),
        "first times (second // last)": lambda n: n[0] * (n[1] // n[-1]) if len(n) > 2 and n[-1] else Decimal(0),
        "first divided by second": lambda n: q2(n[0] / n[1]) if len(n) > 1 and n[1] else n[0],
    }
    return {name: {x["id"]: _answer(x, rule(nums(x))) for x in items} for name, rule in rules.items()}


def null_check():
    """Every null scores 0 pairs; references score every item. Heuristics are reported."""
    results, failed = {}, []
    for lang in tasks.LANGS:
        items = tasks.load(lang)
        for kind, makers in (("null", null_replies(items)), ("heuristic (reported)", heuristic_replies(items))):
            for name, replies in makers.items():
                r = score_replies(items, replies)
                results[f"{lang}: {kind}: {name}"] = {"pairs": f"{r['pairs']['passed']}/{r['pairs']['total']}",
                                                      "items": f"{r['items']['passed']}/{r['items']['total']}"}
                if kind == "null" and r["pairs"]["passed"]:
                    failed.append(f"{lang}: {name}")
        for name, pick in (("reference answers", 0), ("reference tool calls (an answer where no tool fits)", -1)):
            r = score_replies(items, {x["id"]: x["references"][pick] for x in items})
            results[f"{lang}: {name}"] = f"{r['items']['passed']}/{r['items']['total']}"
            if r["items"]["passed"] != r["items"]["total"]:
                failed.append(f"{lang}: {name}")
    return results, failed


def run_checkpoint(path, out_dir, langs):
    from bench_v2_generate import generate, load
    ckpt = path / "aidal-best.pt" if path.is_dir() else path
    model, sp = load(ckpt)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {"benchmark": BENCHMARK, "manifest": check_manifest(), "code_sha256": code_sha256(),
            "checkpoint": {"path": str(ckpt), "sha256": sha256(ckpt),
                           "tokenizer_sha256": sha256(Path(ckpt).with_name("tokenizer.model")),
                           "parameters": sum(p.numel() for p in model.parameters()), "ctx": model.ctx},
            "decoding": {"method": "greedy, repetition penalty 1.2", "prompt": PROMPT, "new_tokens": NEW_TOKENS}}
    reports = {}
    for lang in langs:
        items = tasks.load(lang)
        replies, over = {}, 0
        with open(out_dir / f"numeric-{lang}.replies.jsonl", "w", encoding="utf-8") as f:
            for x in items:
                prompt = PROMPT.format(q=x["prompt"])
                reply, stop = generate(model, sp, prompt, NEW_TOKENS)
                ok, category, reason = safe_score(x, reply)
                replies[x["id"]] = reply
                n = len(sp.encode(prompt))
                over += n > model.ctx
                f.write(json.dumps({"id": x["id"], "pair": x["pair"], "family": x["family"], "variant": x["variant"],
                                    "role": x["role"], "stop": stop, "prompt_tokens": n, "truncated": n > model.ctx,
                                    "passed": ok, "category": category, "reason": reason, "reply": reply},
                                   ensure_ascii=False) + "\n")
                f.flush()
        report = dict(meta, lang=lang, numeric=score_replies(items, replies), prompts_over_context=over)
        (out_dir / f"report-{lang}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        reports[lang] = report
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("checkpoint", type=Path)
    run.add_argument("--out", type=Path, required=True)
    run.add_argument("--lang", nargs="+", default=list(tasks.LANGS), choices=tasks.LANGS)
    sc = sub.add_parser("score")
    sc.add_argument("replies", type=Path)
    sc.add_argument("--lang", required=True, choices=tasks.LANGS)
    sub.add_parser("null-check")
    args = parser.parse_args()
    check_manifest()
    if args.command == "null-check":
        results, failed = null_check()
        print(json.dumps(results, indent=2, ensure_ascii=False))
        if failed:
            sys.exit("null check failed: " + "; ".join(failed))
    elif args.command == "score":
        rows = [json.loads(line) for line in args.replies.read_text(encoding="utf-8").split("\n")  # not splitlines:
                if line.strip()]                                                                  # replies may hold U+2028
        print(json.dumps(score_replies(tasks.load(args.lang), {r["id"]: r["reply"] for r in rows}), indent=2))
    else:
        reports = run_checkpoint(args.checkpoint, args.out, args.lang)
        print(json.dumps({lang: r["numeric"]["pairs"] for lang, r in reports.items()}))


if __name__ == "__main__":
    main()
