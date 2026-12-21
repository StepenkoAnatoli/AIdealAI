#!/usr/bin/env python3
"""Fetch a small FineWeb-Edu slice for Aidal via the HF datasets-server rows API.

FineWeb-Edu (HuggingFaceFW/fineweb-edu) is ODC-BY: commercial use with
attribution. We take the sample-10BT config, keep English educational docs
(int_score >= 3, 200-1500 tokens), and write plain text, one document per
blank-line-separated block, to model/build/fineweb.txt.
"""
import json, os, sys, urllib.request

TARGET = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
out = os.path.join(os.path.dirname(__file__), "build", "fineweb.txt")
os.makedirs(os.path.dirname(out), exist_ok=True)
docs, offset = [], 0
while len(docs) < TARGET:
    url = ("https://datasets-server.huggingface.co/rows?dataset=HuggingFaceFW/fineweb-edu"
           f"&config=sample-10BT&split=train&offset={offset}&length=100")
    with urllib.request.urlopen(url, timeout=60) as r:
        rows = json.load(r)["rows"]
    if not rows:
        break
    offset += len(rows)
    for item in rows:
        row = item["row"]
        if row.get("language") != "en":
            continue
        if int(row.get("int_score") or 0) < 3:
            continue
        if not (200 <= int(row.get("token_count") or 0) <= 1500):
            continue
        text = " ".join(row["text"].split())
        if len(text) > 500:
            docs.append(text)
    print(f"scanned {offset}, kept {len(docs)}", flush=True)
with open(out, "w", encoding="utf-8") as f:
    f.write("\n\n".join(docs[:TARGET]) + "\n")
print(f"wrote {min(len(docs), TARGET)} docs, {os.path.getsize(out)} bytes -> {out}")
