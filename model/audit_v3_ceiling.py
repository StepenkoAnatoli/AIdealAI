#!/usr/bin/env python3
"""The most v3 pairs a model can pass by copying numbers alone.

A "copy-only" reply is one tool call, or a direct answer, whose numbers are
all stated in the question. A percentage such as 18% is also allowed as
0.18; that makes the bound generous. Every such reply is scored with the
frozen v3 scorer (bench_v3_score.safe_score). A pair counts as passable if
some copy-only reply passes its base item and some passes its variant.

The search is complete for the scorer as it stands: every answer value, every
calculate call and every call to the other tools over the stated numbers, and
every quote_total parts list of any length and with repeated prices whose sum
can make the rounded total equal the gold (see candidates).

This bounds what single-reply v3 can show for a model that, as Workstream B
intends, copies numbers into tools and does no arithmetic itself: most
variants need a number that is not in the question (14 - 9 = 5 in
order_needed(36, 5)), which takes a step the single reply has no room for.

  python3 model/audit_v3_ceiling.py --lang en
"""
import argparse
import collections
import itertools
import json
import re
from decimal import Decimal

import bench_v3_tasks as tasks
import tools
from bench_v3_score import safe_score, task

NUMBER = re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?!\d)|(?<![\w.])\d+(?:\.\d+)?(?!\d)")
OPS = ("+", "-", "*", "/")


def stated(item):
    """The numbers in the question (not in the reply-format line), as JSON numbers."""
    text = item["q"].split("Reply with JSON only")[0]
    out = set()
    for m in NUMBER.finditer(text):
        d = Decimal(m.group().replace(",", ""))
        out.add(d)
        if text[m.end():m.end() + 1] == "%":
            out.add(d / 100)
    return sorted(out)


def _json_number(d):
    return int(d) if d == d.to_integral_value() else float(d)


def candidates(item):
    nums = [_json_number(d) for d in stated(item)]
    unit = item["gold"]["unit"]
    for v in nums:
        yield json.dumps({"answer": {"value": v, "unit": unit}})
    for a, b in itertools.product(nums, repeat=2):
        for op in OPS:
            yield json.dumps({"tool": "calculate", "args": {"a": a, "b": b, "op": op}})
    for need, have in itertools.product(nums, repeat=2):
        yield json.dumps({"tool": "order_needed", "args": {"need": need, "have": have}})
    for price, cost in itertools.product(nums, repeat=2):
        yield json.dumps({"tool": "gross_profit", "args": {"price": price, "cost": cost}})
    for w, h, j in itertools.product(nums, repeat=3):
        yield json.dumps({"tool": "jobs_capacity", "args": {"workers": w, "hours_each": h, "job_hours": j}})
    if item["family"] == "quote":
        # Every parts list the scorer could accept, of any length and with repeats. Two rules of the
        # scorer bound it: each price must read as a money quantity of the question (the method check's
        # types), and the tool's total, rounded to cents, must equal the gold, so the parts' sum lies in a
        # window. The order of the parts cannot change the score (the tool and the method check both sum),
        # so each list is tried in one order.
        gold = Decimal(item["gold"]["value"])
        half_cent, slack = Decimal("0.005"), Decimal("1e-20")
        nums_d = stated(item)
        for hours, rate, vat in itertools.product(nums_d, nums_d, vat_rates(nums_d)):
            low = (gold - half_cent) / (1 + vat) - hours * rate - slack
            high = (gold + half_cent) / (1 + vat) - hours * rate + slack
            for p in parts_lists(money_values(item), max(low, Decimal(0)), high):
                yield json.dumps({"tool": "quote_total",
                                  "args": {"parts": [_json_number(x) for x in p], "labour_hours": _json_number(hours),
                                           "labour_rate": _json_number(rate), "vat_rate": _json_number(vat)}})


def vat_rates(nums):
    """The stated numbers quote_total accepts as a VAT rate: 0 up to, not including, 1."""
    return sorted({v for v in nums if 0 <= v < 1})


def money_values(item):
    """The stated numbers that can read as a money quantity of the question. The scorer's method check
    refuses a parts price with no such reading, so no other number can be in a passing parts list."""
    t = task(item)
    return [d for d in stated(item) if any(t.kind[r[0]] == "money" for r in t.readings(str(d)))]


def parts_lists(money, low, high):
    """Every multiset of the money values, as a sorted tuple, whose sum is from low to high."""
    vals = sorted(set(money))
    if any(v <= 0 for v in vals):
        raise ValueError("a price of 0 or less would allow parts lists of any length")

    def walk(i, total, chosen):
        if chosen and low <= total <= high:
            yield tuple(chosen)
        for j in range(i, len(vals)):
            if total + vals[j] > high:
                break
            chosen.append(vals[j])
            yield from walk(j, total + vals[j], chosen)
            chosen.pop()
    yield from walk(0, Decimal(0), [])


def _value(reply):
    """The reply's numeric result, or None; a cheap filter before the full scorer."""
    try:
        call = json.loads(reply)
        if "answer" in call:
            return Decimal(str(call["answer"]["value"]))
        return Decimal(str(tools.result_value(call["tool"], tools.execute(call))))
    except Exception:  # noqa: BLE001 - an invalid call is simply not a candidate
        return None


def passable(item):
    """The copy-only replies the scorer accepts for this item."""
    gold = Decimal(item["gold"]["value"])
    return [r for r in candidates(item) if _value(r) == gold and safe_score(item, r)[0]]


def ceiling(lang):
    items = tasks.load(lang)
    ok = {x["id"]: bool(passable(x)) for x in items}
    by_pair = collections.defaultdict(dict)
    for x in items:
        by_pair[x["pair"]][x["role"]] = ok[x["id"]]
    pairs = sorted(p for p, r in by_pair.items() if r.get("base") and r.get("variant"))
    return {"lang": lang,
            "items": {role: f"{sum(ok[x['id']] for x in items if x['role'] == role)}/"
                            f"{sum(x['role'] == role for x in items)}" for role in ("base", "variant")},
            "pairs": f"{len(pairs)}/{len(by_pair)}", "passable_pairs": pairs}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", default="en", choices=tasks.LANGS)
    print(json.dumps(ceiling(ap.parse_args().lang), indent=2))


if __name__ == "__main__":
    main()
