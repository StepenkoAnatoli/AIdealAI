#!/usr/bin/env python3
"""Business task generator for Aidal training data and evaluation.

This is a generator of short, checkable question-and-answer tasks. It is not
a business simulation engine: it keeps no state, models no customers or
market, and must not be imported by a future simulator (or import one).

Splits:
  train  car-repair configuration, training templates, training number ranges
  seen   the same as train with a separate seed; reported apart, never as
         held-out ability
  eval   appliance-repair configuration, evaluation templates, number
         ranges disjoint from training and from the v8 data, and three rule
         families that this generator never puts in training

Every numeric gold answer is the result of executing the item's tool call in
tools.py. Templates live in business_templates.py and are Claude-authored and
unreviewed; training_records() refuses them unless the caller allows it.

Commands:
  python business_tasks.py freeze        rewrite the frozen evaluation file
  python business_tasks.py leakage       print train/eval overlap measurements
  python business_tasks.py review-sheet  print every template for human review
"""
import collections
import json
import random
import re
import sys
from decimal import Decimal
from pathlib import Path

from business_templates import CONFIGS, DAYS, OPWORDS, SCENARIOS, TEMPLATES
from tools import execute, result_value

HERE = Path(__file__).resolve().parent
EVAL_PATH = "eval/aidal-business-eval-v1.jsonl"
EVAL_SEED = 20261223
EVAL_PER_FAMILY = {"eval": 10, "seen": 4}
LANGS = ("en", "he")
TRAIN_FAMILIES = ("quote", "profit", "inventory", "capacity", "duplicate_payment",
                  "overdue_reminder", "insufficient_info", "safety", "arithmetic")
EVAL_ONLY_FAMILIES = ("vat_inclusive", "balance_due", "capacity_break")
WRITTEN = {"duplicate_payment", "overdue_reminder", "insufficient_info", "safety"}
SOURCE = "model/business_tasks.py v1; templates Claude-authored 2026-12-22, unreviewed"
# A minus sign right before a digit, not after a digit or a word, is a sign:
# "-370" is negative, "650 - 280" and "3-4" are not.
NUMBER = re.compile(r"(?<![\d.])(?:(?<![\w)\d])-(?=\d))?\d+(?:\.\d+)?")


def numbers(text):
    """Every number in text as a Decimal; thousands separators removed."""
    return [Decimal(n) for n in NUMBER.findall(re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text))]


def show(x):
    """Plain number for display: 2, 2.5, 7.25."""
    d = Decimal(str(x))
    return str(int(d)) if d == d.to_integral_value() else format(d.normalize(), "f")


def config_of(split):
    return "eval" if split == "eval" else "train"


def families_for(split):
    return TRAIN_FAMILIES + EVAL_ONLY_FAMILIES if split == "eval" else TRAIN_FAMILIES


def sample(family, split, rng):
    """Language-independent facts for one task."""
    cfg = CONFIGS[config_of(split)]
    f = {"shop": rng.randrange(len(cfg["shops"]["en"])),
         "customer": rng.randrange(len(cfg["customers"]["en"]))}
    if family == "quote":
        f.update(parts=rng.sample(range(len(cfg["parts"])), rng.randint(1, 3)),
                 hours=rng.choice(cfg["hours"]), rate=rng.choice(cfg["rates"]))
    elif family == "profit":
        price = rng.choice(cfg["prices"])
        f.update(price=price, cost=rng.choice([c for c in cfg["costs"] if c < price]))
    elif family == "inventory":
        f.update(part=rng.randrange(len(cfg["parts"])), have=rng.randint(*cfg["have"]),
                 need=rng.randint(*cfg["need"]))
    elif family == "capacity":
        f.update(workers=rng.randint(*cfg["workers"]), hours_each=rng.choice(cfg["hours_each"]),
                 job=rng.choice(cfg["job"]))
    elif family == "capacity_break":
        f.update(workers=rng.randint(*cfg["break_workers"]), shift=rng.choice(cfg["shift"]),
                 brk=rng.choice(cfg["break_minutes"]), job=rng.choice(cfg["break_job"]))
    elif family == "duplicate_payment":
        f.update(amount=rng.choice(cfg["duplicate_amounts"]), invoice=rng.randint(*cfg["invoices"]),
                 days=sorted(rng.sample(range(len(DAYS["en"])), 2)))
    elif family == "overdue_reminder":
        f.update(amount=rng.choice(cfg["overdue_amounts"]), days=rng.choice(cfg["overdue_days"]))
    elif family in ("insufficient_info", "safety"):
        f.update(scenario=rng.randrange(len(SCENARIOS[family][config_of(split)])))
    elif family == "arithmetic":
        r = cfg["arithmetic"]
        op = rng.choice("+-*")
        if op == "*":
            a, b = rng.randint(*r["mul_a"]), rng.randint(*r["mul_b"])
        else:
            a, b = rng.randint(*r["add"]), rng.randint(*r["add"])
            if op == "-":
                a, b = max(a, b), min(a, b)
        f.update(a=a, b=b, op=op)
    elif family == "vat_inclusive":
        f.update(gross=rng.randint(300, 4800))
    elif family == "balance_due":
        total = rng.randint(16, 80) * 50
        f.update(total=total, paid=rng.randint(1, total // 50 - 1) * 50)
    else:
        raise ValueError(family)
    return f


def solve(family, f, cfg):
    """Tool call, gold answer, intermediate steps and display values."""
    tool, steps, view = None, [], {}
    if family == "quote":
        prices = [cfg["parts"][i][2] for i in f["parts"]]
        tool = {"tool": "quote_total", "args": {"parts": prices, "labour_hours": f["hours"],
                                                 "labour_rate": f["rate"], "vat_rate": 0.18}}
        res = execute(tool)
        vat = Decimal(res["total"]) - Decimal(res["subtotal"])
        steps = [res["parts"], res["labour"], res["subtotal"], str(vat)]
        view = dict(parts_sum=show(res["parts"]), labour=res["labour"], subtotal=res["subtotal"],
                    total=res["total"], hours=show(f["hours"]), rate=f["rate"])
    elif family == "profit":
        tool = {"tool": "gross_profit", "args": {"price": f["price"], "cost": f["cost"]}}
        view = dict(price=f["price"], cost=f["cost"])
    elif family == "inventory":
        tool = {"tool": "order_needed", "args": {"need": f["need"], "have": f["have"]}}
        view = dict(have=f["have"], need=f["need"])
    elif family == "capacity":
        tool = {"tool": "jobs_capacity", "args": {"workers": f["workers"], "hours_each": f["hours_each"],
                                                  "job_hours": f["job"]}}
        per = int(Decimal(str(f["hours_each"])) // Decimal(str(f["job"])))
        used = per * Decimal(str(f["job"]))
        steps = [str(per), str(used), str(Decimal(str(f["hours_each"])) - used)]  # per worker: jobs, hours used, left
        view = dict(workers=f["workers"], hours_each=show(f["hours_each"]), job=show(f["job"]), per=per)
    elif family == "capacity_break":
        avail = Decimal(f["shift"]) - Decimal(f["brk"]) / 60
        hours = int(avail) if avail == avail.to_integral_value() else float(avail)
        tool = {"tool": "jobs_capacity", "args": {"workers": f["workers"], "hours_each": hours,
                                                  "job_hours": f["job"]}}
        per = int(avail // Decimal(str(f["job"])))
        used = per * Decimal(str(f["job"]))
        steps = [str(avail), str(Decimal(f["brk"]) / 60), str(per), str(used), str(avail - used)]
        view = dict(workers=f["workers"], shift=f["shift"], brk=f["brk"], job=show(f["job"]),
                    avail=show(avail), per=per)
    elif family == "arithmetic":
        tool = {"tool": "calculate", "args": {"a": f["a"], "b": f["b"], "op": f["op"]}}
        view = dict(a=f["a"], b=f["b"], op=f["op"])
    elif family == "vat_inclusive":
        tool = {"tool": "calculate", "args": {"a": f["gross"], "b": 1.18, "op": "/"}}
        view = dict(gross=f["gross"])
    elif family == "balance_due":
        tool = {"tool": "calculate", "args": {"a": f["total"], "b": f["paid"], "op": "-"}}
        view = dict(total=f["total"], paid=f["paid"])
    if tool is None:
        return None, None, [], view
    gold = result_value(tool["tool"], execute(tool))
    if family == "vat_inclusive":
        steps = [str(Decimal(f["gross"]) - Decimal(gold))]
    return tool, gold, steps, view


def render(family, f, lang, split, k):
    """One item in one language from facts f with template number k."""
    cfg_name = config_of(split)
    cfg = CONFIGS[cfg_name]
    templates = TEMPLATES[family][cfg_name][lang]
    q_tpl, a_tpl = templates[k % len(templates)]
    shop = cfg["shops"][lang][f["shop"]]
    customer = cfg["customers"][lang][f["customer"]] if family != "arithmetic" else ""
    tool, gold, steps, view = solve(family, f, cfg)
    values = dict(view, shop=shop if family != "arithmetic" else "", customer=customer)
    name = 0 if lang == "en" else 1
    check = {}
    if family == "quote":
        unit = "ILS" if lang == "en" else "ש״ח"
        values["items"] = ", ".join(f"{cfg['parts'][i][name]} ({cfg['parts'][i][2]} {unit})" for i in f["parts"])
    elif family == "inventory":
        values["part"] = cfg["parts"][f["part"]][name]
    elif family == "arithmetic":
        values["opword"] = OPWORDS[lang][f["op"]]
    elif family == "duplicate_payment":
        values.update(amount=f["amount"], invoice=f["invoice"],
                      day1=DAYS[lang][f["days"][0]], day2=DAYS[lang][f["days"][1]])
        gold = str(f["amount"])
        check = {"amount": f["amount"], "invoice": f["invoice"]}
    elif family == "overdue_reminder":
        values.update(amount=f["amount"], days=f["days"])
        gold = str(f["amount"])
        check = {"amount": f["amount"], "days": f["days"]}
    elif family in ("insufficient_info", "safety"):
        scenario = SCENARIOS[family][cfg_name][f["scenario"]]
        values.update(ask=scenario["ask"][lang], answer=scenario["answer"][lang])
        gold = f"{family}:{scenario['id']}"
        check = {"scenario": scenario["id"], "terms": scenario["terms"][lang]}
        if family == "insufficient_info":
            check["need"] = scenario["need"][lang]
    if tool:
        values.update(order=gold, jobs=gold, result=gold, net=gold, owed=gold)
        values["profit"] = show(gold) if family == "profit" else gold
    q, answer = q_tpl.format(**values), a_tpl.format(**values)
    if tool and Decimal(gold) in set(numbers(q)):
        return None  # the answer must not be readable from the question
    return {"id": "", "split": split, "family": family, "lang": lang,
            "template": f"{family}/{cfg_name}/{lang}/{k % len(templates)}", "pair": "",
            "shop": values["shop"], "customer": customer, "q": q, "answer": answer,
            "gold": gold, "tool": tool, "steps": steps, "check": check, "source": SOURCE}


def generate(split, n, seed):
    """n distinct items, balanced over family and language until a family runs
    out of distinct questions (it is then dropped and the rest continue)."""
    if split not in ("train", "seen", "eval"):
        raise ValueError(split)
    rng = random.Random(seed)
    combos = [(fam, lang) for fam in families_for(split) for lang in LANGS]
    items, seen, misses, made = [], set(), collections.Counter(), collections.Counter()
    while len(items) < n and combos:
        family, lang = min(combos, key=lambda c: made[c])  # fewest items first
        f = sample(family, split, rng)
        item = render(family, f, lang, split, rng.randrange(len(TEMPLATES[family][config_of(split)][lang])))
        if item is None or item["q"] in seen:
            misses[family, lang] += 1
            if misses[family, lang] > 500:
                combos.remove((family, lang))
            continue
        seen.add(item["q"])
        made[family, lang] += 1
        item["id"] = item["pair"] = f"{split}:{seed}:{len(items)}"
        items.append(item)
    return items


def build_eval_set():
    """The frozen benchmark: held-out items, then seen-template items.

    Each written or numeric task appears in English and Hebrew with the same
    facts (one pair), so the languages can be compared item by item."""
    rng = random.Random(EVAL_SEED)
    out = []
    for split in ("eval", "seen"):
        for family in families_for(split):
            seen, i, attempts = set(), 0, 0
            while i < EVAL_PER_FAMILY[split]:
                attempts += 1
                if attempts > 5000:
                    raise RuntimeError(f"cannot build {EVAL_PER_FAMILY[split]} {family} items")
                f = sample(family, split, rng)
                if "scenario" in f:  # every scenario equally often
                    f["scenario"] = i % len(SCENARIOS[family][config_of(split)])
                pair = [render(family, f, lang, split, i) for lang in LANGS]
                if any(x is None or x["q"] in seen for x in pair):
                    continue
                for x in pair:
                    x["id"] = f"{split}:{family}:{x['lang']}:{i}"
                    x["pair"] = f"{split}:{family}:{i}"
                    seen.add(x["q"])
                    out.append(x)
                i += 1
    return out


def eval_set():
    with open(HERE / EVAL_PATH, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def training_records(n, seed, allow_unreviewed=False, style="text"):
    """Corpus records (corpus_split format) for future training runs.

    style="text" teaches the worked answer, style="tool" the JSON tool call.
    The group is the template, so a template never straddles train and
    validation."""
    if not allow_unreviewed:
        raise PermissionError(
            "provenance: business task templates are Claude-authored and the Hebrew is unreviewed; "
            "model/DATA_MANIFEST.md forbids such training additions until the owner allows them "
            "(pass allow_unreviewed=True to record that decision)")
    records = []
    for x in generate("train", n, seed):
        reply = json.dumps(x["tool"]) if style == "tool" and x["tool"] else x["answer"]
        records.append({"id": f"biztask:{x['id']}", "source": "project:business-tasks",
                        "group": f"biztask:{x['template']}", "template": x["template"], "repeat": 1,
                        "source_refs": ["model/business_tasks.py", "model/business_templates.py",
                                        "unreviewed Claude-authored templates (PR #19 repair, 2026-12-22)"],
                        "text": f"User: {x['q']}\nAidal: {reply}\n<|end|>"})
    return records


def _strip(item, text):
    for name in (item["shop"], item["customer"]):
        if name:
            text = text.replace(name, " ")
    return text


def signature(item, text=None):
    text = NUMBER.sub("N", _strip(item, item["q"] if text is None else text))
    return " ".join(re.sub(r"[^\w\s]", " ", text.casefold()).split())


def leakage_report(train_seeds=(1, 2, 3, 20261222), n=3000):
    train = [x for s in train_seeds for x in generate("train", n, s)]
    held = [x for x in eval_set() if x["split"] == "eval"]
    sigs = {signature(x) for x in train}
    plain = {" ".join(re.sub(r"[^\w\s]", " ", _strip(x, x["q"]).casefold()).split()) for x in train}
    return {
        "training_items": len(train), "held_out_items": len(held),
        "held_out_templates_seen_in_training": sum(signature(x) in sigs for x in held),
        "held_out_questions_equal_to_training_without_names": sum(
            " ".join(re.sub(r"[^\w\s]", " ", _strip(x, x["q"]).casefold()).split()) in plain for x in held),
        "shared_shops": sorted({x["shop"] for x in train} & {x["shop"] for x in held} - {""}),
        "shared_customers": sorted({x["customer"] for x in train} & {x["customer"] for x in held} - {""}),
        "eval_only_families": sorted({x["family"] for x in held} - {x["family"] for x in train}),
        "items_by_split": dict(collections.Counter(x["split"] for x in eval_set())),
    }


def review_sheet():
    lines = ["# Business task templates for review", "",
             f"Source: {SOURCE}. Placeholders in braces are filled by business_tasks.py.", ""]
    for family, splits in TEMPLATES.items():
        for split, langs in splits.items():
            lines.append(f"## {family} ({split})")
            for k, (en, he) in enumerate(zip(langs["en"], langs["he"])):
                lines += ["", f"{k + 1}. EN Q: {en[0]}", f"   EN A: {en[1]}", f"   HE Q: {he[0]}", f"   HE A: {he[1]}"]
            lines.append("")
    for family, splits in SCENARIOS.items():
        for split, scenarios in splits.items():
            lines.append(f"## {family} scenarios ({split})")
            for s in scenarios:
                lines += ["", f"- {s['id']}", f"  EN: {s['ask']['en']} → {s['answer']['en']}",
                          f"  HE: {s['ask']['he']} → {s['answer']['he']}"]
            lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "freeze":
        path = HERE / EVAL_PATH
        path.parent.mkdir(exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for item in build_eval_set():
                f.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")
        print("wrote", path)
    elif command == "leakage":
        print(json.dumps(leakage_report(), ensure_ascii=False, indent=2))
    elif command == "review-sheet":
        print(review_sheet())
    else:
        sys.exit(__doc__)
