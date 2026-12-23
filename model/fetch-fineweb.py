#!/usr/bin/env python3
"""Fetch a small FineWeb-Edu slice for Aidal via the HF datasets-server rows API.

FineWeb-Edu (HuggingFaceFW/fineweb-edu) is ODC-BY: commercial use with
attribution. We take the sample-10BT config, keep English educational docs
(int_score >= 3, 200-1500 tokens), and write plain text, one document per
blank-line-separated block, to model/build/fineweb.txt.
"""
import json, os, sys, time, urllib.error, urllib.request

TARGET = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
out = os.path.join(os.path.dirname(__file__), "build", "fineweb.txt")
os.makedirs(os.path.dirname(out), exist_ok=True)
def keep(row, docs):
    if row.get("language") != "en":
        return
    if int(row.get("int_score") or 0) < 3:
        return
    if not (200 <= int(row.get("token_count") or 0) <= 1500):
        return
    text = " ".join(row["text"].split())
    if len(text) > 500:
        docs.append(text[:6000])

def fetch_parquet(docs):
    """Fallback when the datasets-server rows API fails (observed 2026-12-21):
    same dataset/config/filters, read from the parquet shard directly."""
    from huggingface_hub import hf_hub_download
    import pyarrow.parquet as pq
    path = hf_hub_download("HuggingFaceFW/fineweb-edu",
                           "sample/10BT/000_00000.parquet", repo_type="dataset")
    # Stream row groups, needed columns only: loading the whole shard was
    # SIGKILLed (OOM) in Colab at a 20,000-doc target on 2026-12-21.
    pf = pq.ParquetFile(path)
    cols = ["text", "language", "int_score", "token_count"]
    for batch in pf.iter_batches(batch_size=1000, columns=cols):
        for row in batch.to_pylist():
            keep(row, docs)
            if len(docs) >= TARGET:
                break
        if len(docs) >= TARGET:
            break

docs, offset = [], 0
# Parquet shard first: the rows API failed repeatedly on 2026-12-21 and is
# slow at larger targets; same dataset/config/filters either way.
try:
    fetch_parquet(docs)
    print(f"parquet shard kept {len(docs)} docs", flush=True)
except Exception as e:
    print(f"parquet fetch failed ({e}); trying rows API", flush=True)
    docs = []
while len(docs) < TARGET:
    url = ("https://datasets-server.huggingface.co/rows?dataset=HuggingFaceFW/fineweb-edu"
           f"&config=sample-10BT&split=train&offset={offset}&length=100")
    rows = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                rows = json.load(r)["rows"]
            break
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"rows API attempt {attempt + 1} failed: {e}", flush=True)
            time.sleep(5 * (attempt + 1))
    if rows is None:
        print("falling back to parquet shard", flush=True)
        docs = []
        fetch_parquet(docs)
        break
    if not rows:
        break
    offset += len(rows)
    for item in rows:
        keep(item["row"], docs)
    print(f"scanned {offset}, kept {len(docs)}", flush=True)
with open(out, "w", encoding="utf-8") as f:
    f.write("\n\n".join(docs[:TARGET]) + "\n")
print(f"wrote {min(len(docs), TARGET)} docs, {os.path.getsize(out)} bytes -> {out}")
