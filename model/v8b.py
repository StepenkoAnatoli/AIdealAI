#!/usr/bin/env python3
"""Aidal v8-B: tool-call fine-tune from v7-C SFT checkpoint.

Data: original business simulator tasks + verified arithmetic + core
dialogues. Gold answers computed by code. Trains dialogue-only at low LR
from v7-c-sft/aidal-best.pt into a separate v8-b directory; v7 untouched.
Run inside Modal (see modal_v8.py) with volumes mounted at /runs (v7) and
/runs8 (v8 output), or locally with paths as argv.
"""
import json
import random
import subprocess
import policy_gate
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from business_sim_v8_legacy import generate  # noqa: E402  (historical; see its notice)


def arithmetic(rng, n):
    rows = []
    for _ in range(n):
        op = rng.choice(["+", "-", "*"])
        a, b = rng.randint(11, 999), rng.randint(11, 999)
        if op == "-" and b > a:
            a, b = b, a
        if op == "*":
            a, b = rng.randint(3, 99), rng.randint(3, 19)
        ans = {"+" : a + b, "-": a - b, "*": a * b}[op]
        rows.append((f"What is {a} {op} {b}?", f"{a} {op} {b} = {ans}."))
    return rows


def build_corpus(path):
    rng = random.Random(20261222)
    records = []
    core = json.loads(subprocess.check_output(
        ["node", str(HERE / "build-corpus.cjs"), "--core-only"]))
    records += core
    for i, row in enumerate(generate(20261222, 4000, "train")):
        records.append(dict(
            id=f"bizsim:{i}", source="project:business-simulator",
            group=f"bizsim:{row['kind']}:{i}", repeat=2,
            source_refs=["model/business_sim.py"],
            text=f"User: {row['q']}\nAidal: {row['a']}\n<|end|>"))
    # Tool calls: model copies numbers into JSON, code calculates.
    for i in range(6000):
        op = rng.choice(["+", "-", "*"])
        a, b = rng.randint(11, 999), rng.randint(11, 999)
        if op == "*":
            a, b = rng.randint(3, 99), rng.randint(3, 19)
        call = json.dumps({"tool": "calculate", "args": {"a": a, "b": b, "op": op}})
        records.append(dict(
            id=f"toolcalc:{i}", source="project:tool-calls",
            group=f"toolcalc:{a}{op}{b}", repeat=2,
            source_refs=["model/tools.py"],
            text=f"User: What is {a} {op} {b}?\nAidal: {call}\n<|end|>"))
    for i in range(3000):
        parts = [rng.choice([45, 120, 180, 310, 380, 420, 650, 900])
                 for _ in range(rng.randint(1, 3))]
        hours, rate = rng.choice([0.5, 1, 1.5, 2, 3]), rng.choice([180, 220, 260])
        call = json.dumps({"tool": "quote_total", "args": {
            "parts": parts, "labour_hours": hours, "labour_rate": rate, "vat_rate": 0.18}})
        q = (f"Quote: parts {parts} ILS, labour {hours} hours at {rate} ILS/hour, "
             f"VAT 18%. What is the total?")
        records.append(dict(
            id=f"toolquote:{i}", source="project:tool-calls",
            group=f"toolquote:{parts}{hours}{rate}", repeat=2,
            source_refs=["model/tools.py"],
            text=f"User: {q}\nAidal: {call}\n<|end|>"))
    rng.shuffle(records)
    with open(path, "w", encoding="utf8") as f:
        for r in records:
            print(json.dumps(r, ensure_ascii=False), file=f)
    print("v8b corpus records", len(records), flush=True)
    return len(records)


if __name__ == "__main__":
    policy_gate.refuse_historical("v8b.py")
    v7_root, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    corpus = out / "corpus.records.jsonl"
    if not corpus.exists():
        build_corpus(corpus)
    parent = v7_root / "v7-c-sft"
    latest = out / "aidal.pt"
    step = 0
    if latest.exists():
        import torch
        step = torch.load(latest, map_location="cpu", weights_only=True)["step"]
    target = 1500
    if step < target:
        # train.py checks the parent and tokenizer on resume too, so both flags stay (as in v7.py)
        flags = ["--finetune-from", str(parent / "aidal-best.pt"), "--tokenizer-from", str(parent),
                 *(["--resume"] if step else [])]
        subprocess.run([sys.executable, str(HERE / "train.py"),
                        "--device", "cuda", "--out", str(out),
                        "--corpus", str(corpus), "--dim", "320", "--layers", "8",
                        "--ctx", "256", "--vocab-size", "6000", "--lr", "0.0002",
                        "--schedule-steps", str(target),
                        "--steps", str(target - step), *flags], check=True)
    print("v8-B complete", latest, flush=True)
