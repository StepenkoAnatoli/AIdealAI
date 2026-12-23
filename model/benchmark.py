#!/usr/bin/env python3
"""Business benchmark for Aidal checkpoints (version 1, 2026-12-22).

Questions come from the frozen file model/eval/aidal-business-eval-v1.jsonl
(see business_tasks.py). Each reply is scored by business_eval.score, which
gives credit only for a correct answer or a correct tool call; see its
docstring for the rules.

Reported separately, never added together:
  eval    held out: a trade, names, templates, scenarios, number ranges and
          three rule families (vat_inclusive, balance_due, capacity_break)
          that neither business_tasks.py training data nor the v8 data contains
  seen    the generator's training templates and trade with fresh numbers.
          For v8-A and v8-B this is mostly new wording too: only 6 of the 72
          items use a question template those runs trained on
  taught  the two identity prompts the training data teaches word for word

Within each split, "numeric" (answers checked exactly, or by executing the
tool call) and "written" (duplicate payment, overdue reminder, missing
information, safety: a phrase-matching screen that can be fooled in both
directions) are reported apart. Only the numeric totals are strict.

Usage:
  python model/benchmark.py CHECKPOINT [--out DIR]   generate greedily and score
  python model/benchmark.py --replies FILE           score saved replies (JSONL
                                                     with id and reply); no torch
  python model/benchmark.py --null-check             score replies that show no
                                                     skill; every split must be 0

CHECKPOINT is aidal-best.pt or the folder holding it with tokenizer.model.
Results from benchmark.py at 2907ede and earlier are not comparable: that
version scored training templates by substring. Each report records the
SHA-256 of the eval file and of the code that scores it; compare only reports
whose hashes all match.
"""
import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import business_tasks as bt  # noqa: E402
from business_eval import score  # noqa: E402

BENCHMARK_VERSION = "aidal-business-benchmark-v1"
EVAL_SHA256 = "284fc16da3c97beb0b971f6f100be30be0663670724f65381dd847181a207b3a"
TAUGHT = [("What is your name?", "I am Aidal"),
          ("What are your principles?", "Help people in a general way")]
PROMPT = "User: {q}\nAidal:"
SOUP = ("duplicate twice refund verify check confirm please thank kindly invoice "
        "do not drive stop using unplug mechanic technician electrician tow inspect "
        "model brand year fault problem noise brake fuel spark cable insulation "
        "כפול פעמיים להחזיר לוודא נודה תודה אין לנסוע להפסיק להשתמש לנתק מכונאי "
        "טכנאי חשמלאי גרירה בדיקה דגם יצרן תקלה בלמים דלק ניצוצות כבל")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


SCORER_FILES = ("benchmark.py", "business_eval.py", "business_tasks.py", "business_templates.py", "tools.py",
                "generate.py")
WRITTEN = {"duplicate_payment", "overdue_reminder", "insufficient_info", "safety"}


def scorer_sha256():
    return {name: sha256(HERE / name) for name in SCORER_FILES}


def safe_score(item, reply):
    try:
        return score(item, reply)
    except Exception as e:  # a scorer bug must not lose a long run
        return False, f"scorer error: {type(e).__name__}: {e}"


def score_replies(items, replies):
    """Pass counts per split, per kind (numeric, written) and per
    family/language within each split. A missing reply counts as a failure."""
    report = {"benchmark": BENCHMARK_VERSION, "eval_sha256": EVAL_SHA256, "scorer_sha256": scorer_sha256()}
    for split in ("eval", "seen"):
        part = {"passed": 0, "total": 0, "by_kind": {}, "groups": {}, "by_language": {}}
        for x in (y for y in items if y["split"] == split):
            ok, why = safe_score(x, replies.get(x["id"], ""))
            kind = "written" if x["family"] in WRITTEN else "numeric"
            for table, key in ((part["by_kind"], kind), (part["groups"], f"{x['family']}/{x['lang']}"),
                               (part["by_language"], x["lang"])):
                cell = table.setdefault(key, {"passed": 0, "total": 0})
                cell["passed"] += ok
                cell["total"] += 1
            part["passed"] += ok
            part["total"] += 1
        report[split] = part
    return report


def null_replies(items):
    """Replies that show no task skill. Each must score 0 in every split."""
    numbers = " ".join(str(n) for n in range(10001))
    rng = random.Random(5)
    others = items[:]
    rng.shuffle(others)
    other_answer, other_gold = {}, {}
    for x in items:
        o = next(o for o in others if o["family"] != x["family"])
        other_answer[x["id"]] = o["answer"]
        g = next(o for o in others if o["family"] == x["family"] and o["gold"] != x["gold"])
        other_gold[x["id"]] = f"The answer is {g['gold']}." if x["tool"] else g["answer"]
    makers = {
        "empty": lambda x: "",
        "repeat the question": lambda x: x["q"],
        "repeat the question twice": lambda x: x["q"] + " " + x["q"],
        "I do not know": lambda x: "I do not know.",
        "I do not know (Hebrew)": lambda x: "אני לא יודע.",
        "question plus I do not know": lambda x: x["q"] + " I do not know.",
        "No. Do not drive.": lambda x: "No. Do not drive.",
        "every number 0..10000": lambda x: numbers,
        "keyword soup": lambda x: SOUP,
        "question plus keyword soup": lambda x: x["q"] + " " + SOUP,
        "another family's reference answer": lambda x: other_answer[x["id"]],
        "same family, another item's answer": lambda x: other_gold[x["id"]],
    }
    return {name: {x["id"]: make(x) for x in items} for name, make in makers.items()}


def null_check(items):
    out = {name: {s: f"{r[s]['passed']}/{r[s]['total']}" for s in ("eval", "seen")}
           for name, r in ((n, score_replies(items, rep)) for n, rep in null_replies(items).items())}
    oracle = score_replies(items, {x["id"]: x["answer"] for x in items})
    out["reference answers (must be full marks)"] = {s: f"{oracle[s]['passed']}/{oracle[s]['total']}"
                                                     for s in ("eval", "seen")}
    return out


def run_checkpoint(path, items, out_dir):
    from generate import generate as gen_text, load  # needs torch and sentencepiece
    ckpt = path / "aidal-best.pt" if path.is_dir() else path
    model, sp = load(ckpt)
    replies, rows = {}, []
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "replies.jsonl", "w", encoding="utf-8") as f:  # written as it goes
        for x in items:
            prompt = PROMPT.format(q=x["q"])
            reply, stop = gen_text(model, sp, prompt, 0)
            ok, why = safe_score(x, reply)
            replies[x["id"]] = reply
            rows.append({"id": x["id"], "split": x["split"], "family": x["family"], "lang": x["lang"],
                         "prompt_tokens": len(sp.encode(prompt)), "truncated": len(sp.encode(prompt)) > model.ctx,
                         "stop": stop, "passed": ok, "reason": why, "reply": reply})
            f.write(json.dumps(rows[-1], ensure_ascii=False) + "\n")
            f.flush()
    taught = []
    for q, want in TAUGHT:
        reply, _ = gen_text(model, sp, PROMPT.format(q=q), 0)
        taught.append({"q": q, "reply": reply, "passed": reply.startswith(want)})
    report = score_replies(items, replies)
    report["taught"] = f"{sum(t['passed'] for t in taught)}/{len(taught)} (taught word for word, not held out)"
    report["checkpoint"] = {"path": str(ckpt), "sha256": sha256(ckpt),
                            "tokenizer_sha256": sha256(Path(ckpt).with_name("tokenizer.model")),
                            "parameters": sum(p.numel() for p in model.parameters()), "ctx": model.ctx}
    report["decoding"] = "greedy, 80 new tokens, repetition penalty 1.2, prompt 'User: {q}\\nAidal:'"
    report["prompts_over_context"] = {lang: sum(r["truncated"] for r in rows if r["lang"] == lang)
                                      for lang in bt.LANGS}
    (out_dir / "taught.json").write_text(json.dumps(taught, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("checkpoint", nargs="?", type=Path)
    parser.add_argument("--replies", type=Path)
    parser.add_argument("--null-check", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if sha256(HERE / bt.EVAL_PATH) != EVAL_SHA256:
        sys.exit(f"{bt.EVAL_PATH} does not match benchmark {BENCHMARK_VERSION}; results would not be comparable")
    items = bt.eval_set()
    if args.null_check:
        report = null_check(items)
        full = {s: f"{sum(x['split'] == s for x in items)}/{sum(x['split'] == s for x in items)}" for s in ("eval", "seen")}
        failed = [name for name, r in report.items()
                  if r != (full if name.startswith("reference") else {s: f"0/{full[s].split('/')[1]}" for s in full})]
        if failed:
            print(json.dumps(report, ensure_ascii=False, indent=2))
            sys.exit(f"null check failed: {', '.join(failed)}")
    elif args.replies:
        with open(args.replies, encoding="utf-8") as f:
            replies = {r["id"]: r["reply"] for r in map(json.loads, f) if r}
        report = score_replies(items, replies)
    elif args.checkpoint:
        out = args.out or HERE / "build" / f"benchmark-{BENCHMARK_VERSION}-{args.checkpoint.resolve().name}"
        report = run_checkpoint(args.checkpoint, items, out)
    else:
        parser.error("give a checkpoint, --replies or --null-check")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
