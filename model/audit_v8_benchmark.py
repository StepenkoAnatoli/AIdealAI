#!/usr/bin/env python3
"""Reproduce the PR #19 audit findings about the v8 business data and the
benchmark as it was at 2907ede. Read-only; prints JSON.

    python model/audit_v8_benchmark.py

It rebuilds the exact v8-A/v8-B training call (seed 20261222, 4,000 rows)
and the exact old benchmark call (seed 999, 40 rows) with the legacy
generator, and applies the old business scoring rule, copied below.
Compare with the repaired benchmark: python model/benchmark.py --null-check
and python model/business_tasks.py leakage.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import business_sim_v8_legacy as old  # noqa: E402

HEBREW = re.compile(r"[\u0590-\u05FF]")


def old_business_score(reply, row):
    """benchmark.py at 2907ede, business section (tool-call branch omitted)."""
    return str(row["gold"]) in reply or row["gold"] in ("insufficient", "escalate") \
        and any(w in reply.lower() for w in ("not enough", "do not", "no.", "tow", "inspect"))


def without_names(text):
    for name in old.TRAIN_SHOPS + old.EVAL_SHOPS:
        text = text.replace(name, "SHOP")
    for name in old.CUSTOMERS_EN + old.CUSTOMERS_HE:
        text = text.replace(name, "CUSTOMER")
    return text


def template(text):
    return re.sub(r"\d+(?:\.\d+)?", "N", without_names(text))


def hebrew_share(text):
    letters = re.findall(r"[A-Za-z\u0590-\u05FF]", text)
    return sum(bool(HEBREW.match(c)) for c in letters) / max(1, len(letters))


def main():
    train = old.generate(20261222, 4000, "train")
    bench = old.generate(999, 40, "eval")
    train_q = {without_names(r["q"]) for r in train}
    train_a = {without_names(r["a"]) for r in train}
    train_t = {template(r["q"]) for r in train}
    he = [r for r in train if r["lang"] == "he"]
    capacity = [r for r in train if r["kind"] == "capacity"]

    def correct_capacity(q):
        m, h, j = map(int, re.findall(r"\d+", q)[:3])
        return m * (h // j)

    distinct_capacity = {r["q"]: r for r in capacity}.values()
    nulls = {"repeat the question": lambda r: r["q"],
             "I do not know.": lambda r: "I do not know.",
             "question + I do not know.": lambda r: r["q"] + " I do not know.",
             "No. Do not drive.": lambda r: "No. Do not drive.",
             "every number 0..2000": lambda r: " ".join(map(str, range(2001)))}
    kinds = {}
    for r in train:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(json.dumps({
        "benchmark_questions_equal_to_training_without_names": f"{sum(without_names(r['q']) in train_q for r in bench)}/40",
        "benchmark_answers_equal_to_training_without_names": f"{sum(without_names(r['a']) in train_a for r in bench)}/40",
        "benchmark_templates_seen_in_training": f"{sum(template(r['q']) in train_t for r in bench)}/40",
        "distinct_training_templates": len(train_t),
        "old_score_of_replies_with_no_skill": {k: f"{sum(old_business_score(f(r), r) for r in bench)}/40"
                                               for k, f in nulls.items()},
        "hebrew_labelled_training_rows": f"{len(he)}/{len(train)}",
        "hebrew_rows_whose_question_is_mostly_hebrew": sum(hebrew_share(r["q"]) > 0.5 for r in he),
        "capacity_training_rows_with_wrong_gold": f"{sum(int(r['gold']) != correct_capacity(r['q']) for r in capacity)}/{len(capacity)}",
        "distinct_capacity_questions_with_wrong_gold": f"{sum(int(r['gold']) != correct_capacity(r['q']) for r in distinct_capacity)}/{len(distinct_capacity)}",
        "training_rows_by_kind": kinds,
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
