#!/usr/bin/env python3
"""Find benchmark and evaluation text inside a training corpus, before the owner approves it.

The repository is public, so its benchmark items can turn up in downloaded text; GPT's review of the v9
plan asked for this check. Benchmark texts are every string of three words or more (two with letters)
in the evaluation data (JSON and JSONL), and every string of six words or more in the Python files under
eval/ and the modules that define benchmark text (BENCHMARK_MODULES), a template's {placeholders}
splitting it into its fixed parts. A record
overlaps if it holds a whole benchmark text of six words or more, shares an exact run of 13 consecutive
words with one, or has a line that is exactly a shorter one (after a "User:", "Aidal:", "Customer:" or "Agent:" label).
Words are compared case-folded, with punctuation removed. A match is reported for the owner to look at;
`build_v9_english.py build --exclude` leaves it out.

Nothing here is fuzzy: a word added, dropped, reordered or changed breaks a match. What it cannot see: a
paraphrase or a reworded sentence, a short item inside a longer sentence, items under three words, and a
template part under six. Zero matches means zero matches under these rules, not no contamination
(GPT's re-review of afdba40).

  python3 model/check_v9_overlap.py model/build/v9-english/corpus.records.jsonl

Benchmark side: it reads the benchmark files; no training script may (test_datasets.py).
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHORT, LONG = 6, 13


def norm(text):
    return " ".join(re.sub(r"[^\w\s]", " ", str(text).casefold()).split())


BENCHMARK_MODULES = ("bench_v2_templates.py", "bench_v3_templates.py", "bench_v2_freetext_cases.py",
                     "business_templates.py")  # model/AUTHORSHIP.md: the benchmark text written as Python


def benchmark_files():
    model = ROOT / "model"
    files = sorted(p for p in (model / "eval").rglob("*")
                   if p.suffix in (".json", ".jsonl", ".py") and "__pycache__" not in p.parts)
    files += [model / n for n in BENCHMARK_MODULES]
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


def _python_strings(raw):
    import ast
    for node in ast.walk(ast.parse(raw)):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            yield from re.split(r"\{[^{}]*\}", node.value)  # a template's fixed parts


def benchmark_texts():
    texts = set()
    for path in benchmark_files():
        raw = path.read_text(encoding="utf-8")
        if path.suffix == ".py":
            strings = _python_strings(raw)
        else:
            values = [json.loads(l) for l in raw.split("\n") if l.strip()] if path.suffix == ".jsonl" else [json.loads(raw)]
            strings = (s for v in values for s in _strings(v))
        for s in strings:
            n = norm(s)
            words = n.split()
            # a template's fixed parts count only when they are long enough to be a question's own words;
            # a short item needs three words, two with letters (not "of a", not the number "7 5")
            if len(words) >= SHORT or (path.suffix != ".py" and len(words) >= 3
                                       and sum(any(c.isalpha() for c in w) for w in words) >= 2):
                texts.add(n)
    return sorted(texts)


LABEL = re.compile(r"^(?:user|aidal|customer|agent)\s+")


def _grams(words, n):
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def overlaps(corpus, texts):
    """[(record id, the benchmark text it overlaps)] in corpus order."""
    starts, longs, short = {}, {}, set()
    for t in texts:
        w = t.split()
        if len(w) < SHORT:
            short.add(t)
            continue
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
            if not hit:
                hit = next((n for n in (LABEL.sub("", norm(l)) for l in r["text"].split("\n")) if n in short), None)
            if hit:
                found.append((r["id"], hit))
    return found


def report(corpus):
    """Check `corpus` and write overlap.json beside it: what was found, and the hash and record count of the
    corpus checked, so the report can be tied to a build (GPT's review of 7400692)."""
    corpus = Path(corpus)
    texts = benchmark_texts()
    found = overlaps(corpus, texts)
    data = corpus.read_bytes()
    result = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
              "corpus_records": sum(1 for l in data.decode("utf-8").split("\n") if l.strip()),
              "benchmark_texts": len(texts), "overlapping_records": len(found),
              "matches": [{"id": i, "benchmark_text": t} for i, t in found]}
    corpus.with_name("overlap.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    got = report(sys.argv[1])
    out = Path(sys.argv[1]).with_name("overlap.json")
    print(f"{got['overlapping_records']} of the corpus records overlap the {got['benchmark_texts']} benchmark texts; "
          f"details in {out}")
    sys.exit(1 if got["overlapping_records"] else 0)


if __name__ == "__main__":
    main()
