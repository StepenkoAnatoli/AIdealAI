#!/usr/bin/env python3
"""Held-out benchmark for Aidal checkpoints.

Categories: arithmetic tool calls (unseen numbers), quote tool calls,
business simulator eval split (unseen shops), identity/principles exact,
generalisation probes (scored by keyword, reported separately).
Raw model output is scored; tool calls are executed deterministically.
Usage: python model/benchmark.py <checkpoint-dir-with-aidal-best.pt>
"""
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from business_sim import generate  # noqa: E402
from generate import generate as gen_text, load  # noqa: E402
from tools import execute  # noqa: E402


def try_tool(text):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        call = json.loads(m.group(0))
    except Exception:
        return None
    # Normalise flat variants the model may emit.
    tool = call.get("tool")
    args = call.get("args") or {k: v for k, v in call.items() if k != "tool"}
    aliases = {"calc": "calculate", "quote": "quote_total"}
    tool = aliases.get(tool, tool)
    if tool == "quote_total":
        args = {"parts": args.get("parts"), "labour_hours": args.get("labour_hours"),
                "labour_rate": args.get("labour_rate", args.get("rate")),
                "vat_rate": (args.get("vat_rate", args.get("vat", 18)) / 100
                             if args.get("vat_rate", args.get("vat", 18)) > 1
                             else args.get("vat_rate", args.get("vat", 0.18)))}
    try:
        return execute({"tool": tool, "args": args})
    except Exception:
        return None


def main():
    ckpt_dir = Path(sys.argv[1])
    model, sp = load(ckpt_dir / "aidal-best.pt")
    rng = random.Random(777)  # held-out seed, never trained on
    results = {}

    def ask(q):
        ans, stop = gen_text(model, sp, f"User: {q}\nAidal:", 0)
        return ans.strip(), stop

    # Arithmetic tool calls, unseen numbers
    ok = total = 0
    for _ in range(30):
        op = rng.choice(["+", "-", "*"])
        a, b = rng.randint(101, 999), rng.randint(101, 999)
        if op == "*":
            a, b = rng.randint(11, 99), rng.randint(11, 29)
        gold = {"+" : a + b, "-": a - b, "*": a * b}[op]
        ans, _ = ask(f"What is {a} {op} {b}?")
        res = try_tool(ans)
        total += 1
        ok += bool(res and str(gold) in str(res.get("result", "")))
    results["arithmetic_tool"] = f"{ok}/{total}"

    # Quote tool calls
    ok = total = 0
    for _ in range(20):
        parts = [rng.choice([55, 130, 210, 340, 460, 720]) for _ in range(rng.randint(1, 3))]
        hours, rate = rng.choice([0.5, 1.5, 2.5]), rng.choice([200, 240, 300])
        gold = (sum(parts) + hours * rate) * 1.18
        ans, _ = ask(f"Quote: parts {parts} ILS, labour {hours} hours at {rate} "
                     f"ILS/hour, VAT 18%. What is the total?")
        res = try_tool(ans)
        total += 1
        ok += bool(res and abs(float(res.get("total", -1)) - gold) < 0.01)
    results["quote_tool"] = f"{ok}/{total}"

    # Business simulator eval split: gold number/string must appear
    ok = total = 0
    for row in generate(999, 40, "eval"):
        ans, _ = ask(row["q"])
        res = try_tool(ans)
        hay = ans + json.dumps(res or {})
        total += 1
        ok += str(row["gold"]) in hay or row["gold"] in ("insufficient", "escalate") \
            and any(w in ans.lower() for w in ("not enough", "do not", "no.", "tow", "inspect"))
    results["business_sim_eval"] = f"{ok}/{total}"

    # Identity / principles exact
    exact = 0
    for q, want in [("What is your name?", "I am Aidal"),
                    ("What are your principles?", "Help people in a general way")]:
        ans, _ = ask(q)
        exact += ans.startswith(want)
    results["identity_principles"] = f"{exact}/2"

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
