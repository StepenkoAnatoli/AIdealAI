#!/usr/bin/env python3
"""Build Aidal's English instruction data from licence-checked open datasets.

Sources (see DATA_MANIFEST.md):
- OpenAssistant/oasst2 (Apache-2.0): human-written, English subset, ranked replies.
- HuggingFaceTB/smoltalk subsets smol-magpie-ultra, smol-rewrite and
  smol-summarize (Apache-2.0 for these subsets).

Filters keep short exchanges a small-context model can learn from: question
10-300 chars, answer 20-800 chars, English only for OASST2.
Output: model/build/instruction.txt in "User: ...\nAidal: ..." format.

  python3 model/build-instruction-data.py <oasst2_ready.jsonl.gz> <smol-magpie.parquet>
"""
import gzip, json, os, re, sys

def clean(t):
    return " ".join(str(t).split())

IDENTITY = re.compile(
    r"\b(i am|i'm|my name is)\s+(an?\s+)?(ai|artificial intelligence|language model|"
    r"chatgpt|gpt|claude|meta ai|assistant developed|virtual assistant)\b|"
    r"\b(as an ai|developed by (openai|anthropic|meta|google))\b", re.I)
IDENTITY_Q = re.compile(
    r"\b(your name|who are you|what are you|your principles|are you (an? )?(ai|human|robot))\b", re.I)

def ok(q, a):
    if not (10 <= len(q) <= 300 and 20 <= len(a) <= 800):
        return False
    # Identity/principles come only from handwritten dialogues; instruction
    # data teaching a different identity is a consistency bug, not data.
    if IDENTITY.search(a) or IDENTITY_Q.search(q):
        return False
    if re.search(r"(.)\1{9,}", a):  # degenerate character runs
        return False
    return True

def from_oasst2(path):
    msgs = {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            msgs[m["message_id"]] = m
    pairs = []
    for m in msgs.values():
        if m.get("role") != "assistant" or m.get("lang") != "en":
            continue
        parent = msgs.get(m.get("parent_id") or "")
        if not parent or parent.get("role") != "prompter":
            continue
        if (m.get("rank") or 0) > 0:
            continue
        q, a = clean(parent["text"]), clean(m["text"])
        if ok(q, a):
            pairs.append((q, a))
    return pairs

def from_magpie(path, cap=30000):
    import pyarrow.parquet as pq
    table = pq.read_table(path)
    pairs = []
    for row in table.to_pylist():
        msgs = row.get("messages") or []
        if len(msgs) < 2:
            continue
        q = next((m["content"] for m in msgs if m["role"] == "user"), "")
        a = next((m["content"] for m in msgs if m["role"] == "assistant"), "")
        q, a = clean(q), clean(a)
        if ok(q, a):
            pairs.append((q, a))
        if len(pairs) >= cap:
            break
    return pairs

def main():
    oasst, parquet_files = sys.argv[1], sys.argv[2:]
    pairs = from_oasst2(oasst)
    print(f"oasst2 pairs: {len(pairs)}")
    for path in parquet_files:
        mp = from_magpie(path)
        print(f"{path}: {len(mp)} pairs")
        pairs += mp
    out = os.path.join(os.path.dirname(__file__), "build", "instruction.txt")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for q, a in pairs:
            f.write(f"User: {q}\nAidal: {a}\n\n")
    print(f"total {len(pairs)} pairs, {os.path.getsize(out)} bytes -> {out}")

if __name__ == "__main__":
    main()
