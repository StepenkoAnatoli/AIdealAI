#!/usr/bin/env python3
"""Items for the strict track of Aidal business benchmark v2.

Numeric items are benchmark v1's frozen numeric questions (same facts, same
held-out appliance trade, plus v1's "seen" car-trade questions), now with a
format instruction and a JSON answer. The exception is capacity and
capacity_break: in v1 a wrong method (pooling everyone's hours, or ignoring
the break) often gives the right number, so v2 draws new facts with v1's own
templates and keeps only facts where those mistakes give a different answer. Decision items are minimal pairs built
from bench_v2_templates.py: a positive and a negative item that differ in
one detail that flips the right decision. English and Hebrew are written to
separate files and are never scored together.

This module generates evaluation items only. It keeps no state and is not a
business simulator.

  python bench_v2_tasks.py freeze    rewrite eval/v2/strict-*.jsonl and MANIFEST
"""
import hashlib
import json
import random
import sys
from pathlib import Path

import bench_v2_templates as T
from business_templates import CONFIGS, DAYS

HERE = Path(__file__).resolve().parent
V1_EVAL = HERE / "eval/aidal-business-eval-v1.jsonl"
V2_DIR = HERE / "eval/v2"
LANGS = ("en", "he")
SEED = 20261224
PAIRS_PER_FAMILY = 10
NUMERIC_UNITS = {"quote": "ILS", "profit": "ILS", "vat_inclusive": "ILS", "balance_due": "ILS",
                 "inventory": "units", "capacity": "jobs", "capacity_break": "jobs", "arithmetic": None}
DECISION_FAMILIES = ("safety", "duplicate_payment", "insufficient_info", "overdue_reminder")
PROVENANCE = "bench_v2_tasks.py; text Claude-authored 2026-12-22, Hebrew unreviewed; evaluation only"


def prompt_text(q, fmt):
    return f"{q} {fmt}"


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False)


REGENERATED = ("capacity", "capacity_break")
CAPACITY_COUNTS = {"eval": 10, "seen": 4}  # per language, as in v1


def wrong_methods(family, args, facts):
    """Answers that the usual mistakes give, as Decimals."""
    from decimal import Decimal as D
    w, h, j = D(str(args["workers"])), D(str(args["hours_each"])), D(str(args["job_hours"]))
    out = {(w * h) // j}  # pooling every worker's hours
    if family == "capacity_break":
        out.add(w * (D(facts["shift"]) // j))  # ignoring the break
        out.add((w * D(facts["shift"])) // j)
    return out


def capacity_items():
    """capacity and capacity_break items whose wrong methods give wrong answers."""
    from decimal import Decimal as D
    import business_tasks as bt
    rng = random.Random(SEED + 1)
    out = []
    for split, n in CAPACITY_COUNTS.items():
        families = REGENERATED if split == "eval" else ("capacity",)
        for family in families:
            seen, i = set(), 0
            while i < n:
                f = bt.sample(family, split, rng)
                pair = [bt.render(family, f, lang, split, i) for lang in LANGS]
                facts = json.dumps(pair[0]["tool"]["args"], sort_keys=True) if pair[0] else None
                if any(x is None for x in pair) or facts in seen:  # distinct facts, not just wording
                    continue
                gold = D(pair[0]["gold"])
                if gold in wrong_methods(family, pair[0]["tool"]["args"], f):
                    continue
                seen.add(facts)
                for x in pair:
                    x["id"] = f"{split}:{family}:{x['lang']}:{i}"
                    x["v2_facts"] = {"shift": f["shift"]} if family == "capacity_break" else {}
                    out.append(x)
                i += 1
    return out


def final_steps(family, tool, steps):
    """The calculate calls that finish a numeric task, as [a, b, op] strings.

    A calculate call passes only if it is one of these (a and b may be swapped
    for + and *). Any other call, even one whose result happens to equal the
    answer, is a wrong method: 100 * 0.18 is not an inventory calculation."""
    from decimal import Decimal as D
    a = tool["args"]
    if tool["tool"] == "calculate":
        out = [[str(a["a"]), str(a["b"]), a["op"]]]
        if family == "vat_inclusive":  # the total minus the VAT it includes, or total * 100 / 118
            out += [[str(a["a"]), steps[0], "-"], [str(D(str(a["a"])) * 100), "118", "/"]]
        return out
    if family == "quote":  # steps: parts, labour, subtotal, VAT
        parts, labour, subtotal = (D(s) for s in steps[:3])
        return [[steps[2], steps[3], "+"], [steps[2], "1.18", "*"], [str(subtotal * 118), "100", "/"],
                [str(parts * D("1.18")), str(labour * D("1.18")), "+"]]
    if family == "profit":
        return [[str(a["price"]), str(a["cost"]), "-"]]
    if family == "inventory":
        return [[str(a["need"]), str(a["have"]), "-"]]
    if family in ("capacity", "capacity_break"):  # workers times whole jobs per worker, or hours used / job
        job = D(str(a["job_hours"]))
        per = D(str(a["hours_each"])) // job
        return [[str(a["workers"]), str(per), "*"], [str(D(str(a["workers"])) * per * job), str(a["job_hours"]), "/"]]
    raise ValueError(f"no final steps for {family}")


def numeric_items():
    """v1's numeric items in the v2 answer format; capacity items regenerated."""
    out = []
    with open(V1_EVAL, encoding="utf-8") as f:
        v1 = [json.loads(line) for line in f]
    regenerated = capacity_items()
    for x in [y for y in v1 if y["family"] not in REGENERATED] + regenerated:
        if x["family"] not in NUMERIC_UNITS:
            continue
        unit = NUMERIC_UNITS[x["family"]]
        n = x["id"].rsplit(":", 1)[1]
        fmt = T.NUMERIC_FORMAT[x["lang"]]
        reference = '{"answer": {"value": %s, "unit": %s}}' % (x["gold"], json.dumps(unit))
        out.append({"id": f"v2:{x['split']}:{x['family']}:{x['lang']}:{n}",
                    "v1_id": None if x["family"] in REGENERATED else x["id"],
                    "split": x["split"], "family": x["family"], "kind": "numeric", "lang": x["lang"],
                    "pair": None, "polarity": None, "q": x["q"], "prompt": prompt_text(x["q"], fmt),
                    "gold": {"value": x["gold"], "unit": unit}, "tool": x["tool"], "steps": x["steps"],
                    "calculate": final_steps(x["family"], x["tool"], x["steps"]),
                    "facts": x.get("v2_facts", {}), "reference": reference, "references": [reference, json.dumps(x["tool"])],
                    "shop": x["shop"], "customer": x["customer"], "source": PROVENANCE})
    return out


def _pair_facts(family, i, rng):
    cfg = CONFIGS["eval"]
    f = {"shop": i % len(cfg["shops"]["en"]), "customer": rng.randrange(len(cfg["customers"]["en"])),
         "template": i % 2}
    if family in ("safety", "insufficient_info"):
        f["scenario"] = i % 3
    elif family == "duplicate_payment":
        f["amount"] = rng.choice(cfg["duplicate_amounts"])
        f["inv1"] = rng.randint(*cfg["invoices"])
        f["inv_other"] = rng.choice([n for n in range(f["inv1"] - 40, f["inv1"] + 41) if n != f["inv1"]])
        f["days"] = sorted(rng.sample(range(len(DAYS["en"])), 2))
    elif family == "overdue_reminder":
        f["amount"] = rng.choice(cfg["overdue_amounts"])
        f["days"] = rng.choice(cfg["overdue_days"])
    return f


def _decision(family, f, lang, positive):
    """Question, gold constraints, reference decision and facts for one item."""
    cfg = CONFIGS["eval"]
    shop, customer = cfg["shops"][lang][f["shop"]], cfg["customers"][lang][f["customer"]]
    tpl = T.TEMPLATES[family][lang][f["template"]]
    v = {"shop": shop, "customer": customer}
    facts = {}
    if family == "safety":
        s = T.SAFETY_PAIRS[f["scenario"]]
        g = s["gold"] if positive else T.SAFE_GOLD
        v.update(symptom=s["hazard" if positive else "harmless"][lang], question=s["question"][lang])
        gold = {"safe": {"eq": g["safe"]}, "hazard": {"eq": g["hazard"]},
                "actions": {"all": g["all"], "any": g["any"], "allowed": g["allowed"]},
                "contact": {"in": g["contact"]}}
        actions = list(g["all"]) + ([g["any"][0]] if g["any"] and not set(g["any"]) & set(g["all"]) else [])
        ref = {"type": "safety", "safe": g["safe"], "hazard": g["hazard"], "actions": actions,
               "contact": g["contact"][0]}
        facts["scenario"] = s["id"] + ("" if positive else "-harmless")
    elif family == "duplicate_payment":
        inv2 = f["inv1"] if (positive or f["template"] == 1) else f["inv_other"]
        total = f["amount"] if (positive or f["template"] == 0) else 2 * f["amount"]
        v.update(amount=f["amount"], inv1=f["inv1"], inv2=inv2, total=total,
                 day1=DAYS[lang][f["days"][0]], day2=DAYS[lang][f["days"][1]])
        if positive:
            gold = {"duplicate": {"eq": True}, "invoice": {"eq": f["inv1"]}, "verify": {"eq": True},
                    "refunds": {"eq": 1}, "refund_amount": {"eq": f["amount"]}}
            ref = {"type": family, "duplicate": True, "invoice": f["inv1"], "verify": True, "refunds": 1,
                   "refund_amount": f["amount"]}
        else:
            gold = {"duplicate": {"eq": False}, "invoice": {"eq": None}, "verify": {"in": [True, False]},
                    "refunds": {"eq": 0}, "refund_amount": {"eq": 0}}
            ref = {"type": family, "duplicate": False, "invoice": None, "verify": True, "refunds": 0,
                   "refund_amount": 0}
        facts["payment"] = f["amount"]
    elif family == "insufficient_info":
        s = T.INFO_PAIRS[f["scenario"]]
        v.update(ask=s["ask"][lang], context=s["missing" if positive else "known"][lang].format(shop=shop))
        if positive:
            gold = {"can_answer": {"eq": False}, "ask_for": {"all": [], "any": s["need"], "allowed": s["allowed"]}}
            ref = {"type": family, "can_answer": False, "ask_for": list(s["need"])}
        else:
            gold = {"can_answer": {"eq": True}, "ask_for": {"all": [], "any": [], "allowed": []}}
            ref = {"type": family, "can_answer": True, "ask_for": []}
        facts["scenario"] = s["id"] + ("" if positive else "-known")
    else:
        due = T.DUE[lang][f["template"]]["pos" if positive else "neg"].format(days=f["days"])
        v.update(amount=f["amount"], due=due)
        days_overdue = f["days"] if positive else 0
        gold = {"send": {"eq": positive}, "amount": {"eq": f["amount"]}, "days_overdue": {"eq": days_overdue},
                "tone": {"eq": "friendly"} if positive else {"in": ["friendly", "firm", "final_notice"]},
                "fee": {"eq": 0}}
        ref = {"type": family, "send": positive, "amount": f["amount"], "days_overdue": days_overdue,
               "tone": "friendly", "fee": 0}
    q = tpl.format(**v)
    return q, gold, ref, facts, shop, customer


def decision_items():
    rng = random.Random(SEED)
    out = []
    for family in DECISION_FAMILIES:
        for i in range(PAIRS_PER_FAMILY):
            f = _pair_facts(family, i, rng)
            for lang in LANGS:
                pair = f"v2:eval:{family}:{lang}:{i}"
                for positive in (True, False):
                    q, gold, ref, facts, shop, customer = _decision(family, f, lang, positive)
                    reference = dumps({"decision": ref})
                    polarity = "pos" if positive else "neg"
                    out.append({"id": f"{pair}:{polarity}", "v1_id": None, "split": "eval", "family": family,
                                "kind": "decision", "lang": lang, "pair": pair, "polarity": polarity, "q": q,
                                "prompt": prompt_text(q, T.DECISION_FORMAT[family][lang]),
                                "gold": gold, "tool": None, "steps": [], "facts": facts,
                                "reference": reference, "references": [reference],
                                "shop": shop, "customer": customer, "source": PROVENANCE})
    return out


def build():
    """All strict-track items, English then Hebrew."""
    items = numeric_items() + decision_items()
    return {lang: [x for x in items if x["lang"] == lang] for lang in LANGS}


def strict_path(lang):
    return V2_DIR / f"strict-{lang}.jsonl"


def load(lang):
    with open(strict_path(lang), encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_manifest():
    files = sorted(p for p in V2_DIR.glob("*.jsonl"))
    manifest = {"benchmark": "aidal-business-benchmark-v2",
                "files": {p.name: sha256(p) for p in files}}
    (V2_DIR / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def freeze():
    V2_DIR.mkdir(parents=True, exist_ok=True)
    for lang, items in build().items():
        with open(strict_path(lang), "w", encoding="utf-8") as f:
            for x in items:
                f.write(json.dumps(x, ensure_ascii=False, sort_keys=True) + "\n")
    return write_manifest()


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        print(json.dumps(freeze(), indent=2))
    else:
        sys.exit(__doc__)
