#!/usr/bin/env python3
"""Find benchmark and evaluation text inside a training corpus, before the owner approves it.

The repository is public, so its benchmark items can turn up in downloaded text; GPT's review of the v9
plan asked for this check. Every string of six words or more in the evaluation files is a benchmark text.
A record overlaps if it holds a whole benchmark text, or shares 13 consecutive words with one. Words are
compared case-folded, with punctuation removed. A match is reported for the owner to look at, not
removed: a short common phrase can match by chance.

  python3 model/check_v9_overlap.py model/build/v9-english/corpus.records.jsonl

Benchmark side: it reads the benchmark files; no training script may (test_datasets.py).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHORT, LONG = 6, 13


def norm(text):
    return " ".join(re.sub(r"[^\w\s]", " ", str(text).casefold()).split())


def benchmark_files():
    model = ROOT / "model"
    files = sorted(p for p in (model / "eval").rglob("*") if p.suffix in (".json", ".jsonl"))
    files += [model / "eval-cases.jsonl"] + [ROOT / n for n in ("general/golden.json", "general/questions.json",
                                                                 "general/model-ab.json", "search/questions.json")]
    return [p for p in files if p.exists()]


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def benchmark_texts():
    texts = set()
    for path in benchmark_files():
        raw = path.read_text(encoding="utf-8")
        values = [json.loads(l) for l in raw.split("\n") if l.strip()] if path.suffix == ".jsonl" else [json.loads(raw)]
        for v in values:
            for s in _strings(v):
                n = norm(s)
                if len(n.split()) >= SHORT:
                    texts.add(n)
    return sorted(texts)


def _grams(words, n):
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def overlaps(corpus, texts):
    """[(record id, the benchmark text it overlaps)] in corpus order."""
    starts, longs = {}, {}
    for t in texts:
        w = t.split()
        starts.setdefault(" ".join(w[:SHORT]), []).append(t)
        for g in _grams(w, LONG):
            longs.setdefault(g, t)
    found = []
    with open(corpus, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            text = norm(r["text"])
            words = text.split()
            hit = None
            for g in _grams(words, SHORT):
                for t in starts.get(g, ()):
                    if f" {t} " in f" {text} ":
                        hit = t
                        break
                if hit:
                    break
            if not hit:
                hit = next((longs[g] for g in _grams(words, LONG) if g in longs), None)
            if hit:
                found.append((r["id"], hit))
    return found


def main():
    corpus = Path(sys.argv[1])
    texts = benchmark_texts()
    found = overlaps(corpus, texts)
    out = corpus.with_name("overlap.json")
    out.write_text(json.dumps({"benchmark_texts": len(texts), "overlapping_records": len(found),
                               "matches": [{"id": i, "benchmark_text": t} for i, t in found]}, indent=2) + "\n",
                   encoding="utf-8")
    print(f"{len(found)} of the corpus records overlap the {len(texts)} benchmark texts; details in {out}")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
