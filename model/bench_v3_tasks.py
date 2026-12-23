"""Benchmark v3 numeric items: contrast pairs without numeric shortcuts.

Every item is half of a pair about the same facts. In the "base" question the
usual one-step method is right; the "variant" adds or changes one detail
(stock set aside, a credit note, VAT included, a break, two-person jobs, a
deposit...) so that method, or plain subtraction, gives a wrong answer. Half of
the pairs also carry two sentences with numbers that do not matter (a year, a
job card number, kilometres...). A pair counts only if both items are right.

Each item states its computation (facts, named quantities, gold, region) for
bench_v3_math, so a tool call is judged by what it computes, not by its form.
Built from a fixed seed; frozen in eval/v3/. v1 and v2 are frozen separately.

  python bench_v3_tasks.py freeze    rewrite eval/v3/numeric-{en,he}.jsonl and MANIFEST
"""
import hashlib
import json
import random
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import bench_v3_math as M
import bench_v3_templates as T
from business_tasks import CONFIGS, numbers
from tools import execute, result_value

HERE = Path(__file__).resolve().parent
V3_DIR = HERE / "eval" / "v3"
LANGS = ("en", "he")
SEED = 20261222 + 3
PAIRS_PER_VARIANT = 2
UNITS = {"inventory": "units", "balance": "ILS", "profit": "ILS", "capacity": "jobs", "quote": "ILS",
         "instalments": "ILS"}
PROVENANCE = ("Written by Claude for Aidal benchmark v3, 2026-12-22; Hebrew unreviewed; evaluation only, "
              "not for training until approved in review/templates.csv")


def r10(rng, lo, hi):
    """A random multiple of 10 between lo and hi."""
    return 10 * rng.randint(-(-lo // 10), hi // 10)


# ---------------------------------------------------------------- the families
# sample(rng) -> facts for a pair; build(f, role) -> the item's computation:
#   fill: placeholder values for the template; facts: the numbers it states that
#   the task uses; quantities: ordered (name, expression); gold; region (each
#   expression > 0 in the question's situation); tool: (name, args) where each
#   arg is a quantity name, a list of names, or a literal.

def _inventory(vtype):
    def sample(rng):
        have = rng.randint(6, 30)
        need = have + rng.randint(6, 40)
        return {"have": have, "need": need, "reserved": rng.randint(2, have - 2),
                "incoming": rng.randint(2, need - have - 3), "have2": need + rng.randint(3, 20),
                "jobs": rng.randint(2, 6), "per": have + rng.randint(4, 25)}

    def build(f, role):
        if vtype == "per_job":
            facts = {"have": f["have"], "jobs": f["jobs"], "per": f["per"]}
            if role == "base":  # the number of repairs is stated but does not matter here
                return dict(fill=facts, facts={"have": f["have"], "per": f["per"]}, quantities=[],
                            gold="max(0, per - have)", region=["per - have"], irrelevant=["jobs"],
                            tool=("order_needed", {"need": "per", "have": "have"}))
            return dict(fill=facts, facts=facts, quantities=[("total", "jobs * per")], gold="max(0, total - have)",
                        region=["jobs * per - have"], tool=("order_needed", {"need": "total", "have": "have"}))
        if role == "base":
            facts = {"have": f["have"], "need": f["need"]}
            return dict(fill=facts, facts=facts, quantities=[], gold="max(0, need - have)", region=["need - have"],
                        tool=("order_needed", {"need": "need", "have": "have"}))
        if vtype == "reserved":
            facts = {"have": f["have"], "need": f["need"], "reserved": f["reserved"]}
            return dict(fill=facts, facts=facts, quantities=[("available", "have - reserved"),
                                                             ("shortfall_before", "need - have"),
                                                             ("need_with_reserved", "need + reserved")],
                        gold="max(0, need - available)", region=["need - have + reserved", "have - reserved"],
                        tool=("order_needed", {"need": "need", "have": "available"}))
        if vtype == "incoming":
            facts = {"have": f["have"], "need": f["need"], "incoming": f["incoming"]}
            return dict(fill=facts, facts=facts, quantities=[("stock", "have + incoming"),
                                                             ("shortfall_before", "need - have"),
                                                             ("need_after_delivery", "need - incoming")],
                        gold="max(0, need - stock)", region=["need - have - incoming"],
                        tool=("order_needed", {"need": "need", "have": "stock"}))
        facts = {"have": f["have2"], "need": f["need"]}  # overstock: more in stock than needed
        return dict(fill=facts, facts=facts, quantities=[("surplus", "have - need")], gold="max(0, need - have)",
                    region=["have - need"],
                    tool=("order_needed", {"need": "need", "have": "have"}))
    return sample, build


def _balance(vtype):
    def sample(rng):
        invoice = r10(rng, 300, 4000)
        paid = r10(rng, invoice // 5, invoice * 7 // 10)
        left = invoice - paid
        return {"invoice": invoice, "paid": paid, "credit": r10(rng, 20, left - 20),
                "paid2": r10(rng, 10, left - 20), "over": invoice + r10(rng, 20, 300)}

    def build(f, role):
        base = {"invoice": f["invoice"], "paid": f["paid"]}
        if role == "base":
            return dict(fill=base, facts=base, quantities=[], gold="invoice - paid", region=["invoice - paid"],
                        tool=("calculate", {"a": "invoice", "b": "paid", "op": "-"}))
        if vtype == "credit":
            facts = dict(base, credit=f["credit"])
            return dict(fill=facts, facts=facts, quantities=[("owed_before", "invoice - paid"),
                                                             ("invoice_after_credit", "invoice - credit"),
                                                             ("paid_and_credit", "paid + credit")],
                        gold="invoice - paid - credit", region=["invoice - paid - credit"],
                        tool=("calculate", {"a": "owed_before", "b": "credit", "op": "-"}))
        if vtype == "overpaid":
            facts = {"invoice": f["invoice"], "paid": f["over"]}
            return dict(fill=facts, facts=facts, quantities=[("overpaid_by", "paid - invoice")],
                        gold="max(0, invoice - paid)",
                        region=["paid - invoice"], tool=None)
        if vtype == "two_payments":
            facts = dict(base, paid2=f["paid2"])
            return dict(fill=facts, facts=facts, quantities=[("paid_total", "paid + paid2"),
                                                             ("owed_after_first", "invoice - paid"),
                                                             ("owed_after_second", "invoice - paid2")],
                        gold="invoice - paid_total", region=["invoice - paid - paid2"],
                        tool=("calculate", {"a": "invoice", "b": "paid_total", "op": "-"}))
        return dict(fill=base, facts=base, quantities=[("with_vat", "invoice * 1.18"),  # vat
                                                       ("owed_before_vat", "invoice - paid")],
                    gold="with_vat - paid", region=["invoice * 1.18 - paid"],
                    tool=("calculate", {"a": "with_vat", "b": "paid", "op": "-"}))
    return sample, build


def _profit(vtype):
    def sample(rng):
        pre = r10(rng, 400, 3000)
        price = pre * Fraction(118, 100) if vtype == "vat" else pre
        cost = r10(rng, pre // 5, pre * 3 // 5)
        return {"price": price, "cost": cost, "cost2": r10(rng, 20, (pre - cost) // 2),
                "discount": rng.choice((5, 10, 15, 20, 25)), "refund": r10(rng, 20, (pre - cost) // 2)}

    def build(f, role):
        base = {"price": f["price"], "cost": f["cost"]}
        tool = ("gross_profit", {"price": "price", "cost": "cost"})
        if role == "base":
            return dict(fill=base, facts=base, quantities=[], gold="price - cost", region=["price - cost"], tool=tool)
        if vtype == "vat":
            return dict(fill=base, facts=base, quantities=[("net", "price / 1.18"), ("vat_in_price", "price - net"),
                                                           ("profit_with_vat", "price - cost")], gold="net - cost",
                        region=["price / 1.18 - cost"], tool=("gross_profit", {"price": "net", "cost": "cost"}))
        if vtype == "two_costs":
            facts = dict(base, cost2=f["cost2"])
            return dict(fill=facts, facts=facts, quantities=[("costs", "cost + cost2"),
                                                             ("profit_before_labour", "price - cost"),
                                                             ("profit_before_parts", "price - cost2")],
                        gold="price - costs",
                        region=["price - cost - cost2"], tool=("gross_profit", {"price": "price", "cost": "costs"}))
        if vtype == "discount":
            facts = dict(base, discount=f["discount"])
            return dict(fill=facts, facts=facts, quantities=[("charged", "price * (100 - discount) / 100"),
                                                             ("discount_amount", "price * discount / 100"),
                                                             ("profit_before_discount", "price - cost")],
                        gold="charged - cost", region=["price * (100 - discount) / 100 - cost", "100 - discount"],
                        tool=("gross_profit", {"price": "charged", "cost": "cost"}))
        facts = dict(base, refund=f["refund"])  # refund
        return dict(fill=facts, facts=facts, quantities=[("kept", "price - refund"),
                                                         ("profit_before_refund", "price - cost"),
                                                         ("cost_with_refund", "cost + refund")], gold="kept - cost",
                    region=["price - refund - cost"], tool=("gross_profit", {"price": "kept", "cost": "cost"}))
    return sample, build


def _capacity(vtype):
    def sample(rng):
        return {"workers": rng.randint(3, 12), "hours": rng.choice((6, 7, 8, 9, 10, 11)),
                "job": Fraction(rng.choice((3, 4, 5, 6, 8)), 2), "minutes": rng.choice((30, 45, 75, 90)),
                "booked": rng.randint(2, 6)}

    def build(f, role):
        base = {"workers": f["workers"], "hours": f["hours"], "job": f["job"]}
        per = [("per", "floor(hours / job)"), ("used", "per * job"), ("all_used", "workers * used")]
        if role == "base":
            return dict(fill=base, facts=base, quantities=per, gold="workers * per", region=[],
                        tool=("jobs_capacity", {"workers": "workers", "hours_each": "hours", "job_hours": "job"}))
        if vtype == "break":
            facts = dict(base, minutes=f["minutes"])
            return dict(fill=facts, facts=facts, quantities=[("left", "hours - minutes / 60"), ("per", "floor(left / job)"),
                                                             ("used", "per * job"), ("all_used", "workers * used")],
                        gold="workers * per", region=["hours - minutes / 60"],
                        tool=("jobs_capacity", {"workers": "workers", "hours_each": "left", "job_hours": "job"}))
        if vtype == "pairs":
            return dict(fill=base, facts=base, quantities=[("teams", "floor(workers / 2)")] + per
                        + [("team_hours", "teams * used")], gold="teams * per",
                        region=[], tool=("jobs_capacity", {"workers": "teams", "hours_each": "hours", "job_hours": "job"}))
        if vtype == "absent":
            return dict(fill=base, facts=base, quantities=[("present", "workers - 1")] + per
                        + [("full_capacity", "workers * per"), ("present_hours", "present * used")],
                        gold="present * per",
                        region=["workers - 1"],
                        tool=("jobs_capacity", {"workers": "present", "hours_each": "hours", "job_hours": "job"}))
        facts = dict(base, booked=f["booked"])  # booked
        return dict(fill=facts, facts=facts, quantities=per + [("total", "workers * per"),
                                                               ("booked_hours", "booked * job"),
                                                               ("free_hours", "all_used - booked_hours")],
                    gold="total - booked",
                    region=[], tool=("calculate", {"a": "total", "b": "booked", "op": "-"}))
    return sample, build


def _quote(vtype):
    def sample(rng):
        return {"parts": r10(rng, 80, 900), "hours": Fraction(rng.choice((2, 3, 4, 5, 6, 7, 8)), 2),
                "rate": r10(rng, 180, 320), "discount": rng.choice((10, 20, 25, 50)), "fee": r10(rng, 50, 250),
                "deposit": r10(rng, 100, 400)}

    def build(f, role):
        base = {"parts": f["parts"], "hours": f["hours"], "rate": f["rate"]}
        labour = [("labour", "hours * rate")]
        if role == "base":
            return dict(fill=base, facts=base, quantities=labour + [("subtotal", "parts + labour")],
                        gold="subtotal * 1.18", region=[],
                        tool=("quote_total", {"parts": ["parts"], "labour_hours": "hours", "labour_rate": "rate",
                                              "vat_rate": 0.18}))
        if vtype == "discount":
            facts = dict(base, discount=f["discount"])
            return dict(fill=facts, facts=facts,
                        quantities=labour + [("rate_paid", "rate * (100 - discount) / 100"),
                                             ("hours_paid", "hours * (100 - discount) / 100"),
                                             ("labour_paid", "hours * rate_paid"), ("subtotal", "parts + labour_paid"),
                                             ("labour_discount", "labour - labour_paid"),
                                             ("subtotal_before_discount", "parts + labour")],
                        gold="subtotal * 1.18", region=["100 - discount"],
                        tool=("calculate", {"a": "subtotal", "b": 1.18, "op": "*"}))
        if vtype == "callout":
            facts = dict(base, fee=f["fee"])
            return dict(fill=facts, facts=facts, quantities=labour + [("subtotal", "parts + labour + fee"),
                                                                      ("subtotal_before_fee", "parts + labour"),
                                                                      ("parts_and_fee", "parts + fee")],
                        gold="subtotal * 1.18", region=[],
                        tool=("quote_total", {"parts": ["parts", "fee"], "labour_hours": "hours", "labour_rate": "rate",
                                              "vat_rate": 0.18}))
        if vtype == "parts_vat":
            return dict(fill=base, facts=base, quantities=labour + [("labour_vat", "labour * 1.18"),
                                                                    ("subtotal_all", "parts + labour")],
                        gold="parts + labour_vat", region=[],
                        tool=("calculate", {"a": "parts", "b": "labour_vat", "op": "+"}))
        facts = dict(base, deposit=f["deposit"])  # deposit
        return dict(fill=facts, facts=facts,
                    quantities=labour + [("subtotal", "parts + labour"), ("total", "subtotal * 1.18")],
                    gold="total - deposit", region=["(parts + hours * rate) * 1.18 - deposit"],
                    tool=("calculate", {"a": "total", "b": "deposit", "op": "-"}))
    return sample, build


def _instalments(vtype):
    def sample(rng):
        months = rng.choice((3, 4, 5, 6, 8, 10, 12))
        k = rng.randint(12, 120)
        return {"months": months, "total": months * 10 * k, "made": rng.randint(2, months - 1),
                "deposit": months * 10 * rng.randint(1, k // 3), "fee": months * 5 * rng.randint(1, 6)}

    def build(f, role):
        base = {"total": f["total"], "months": f["months"]}
        if role == "base":
            return dict(fill=base, facts=base, quantities=[("each", "total / months")], gold="each", region=[],
                        tool=("calculate", {"a": "total", "b": "months", "op": "/"}))
        if vtype == "paid_some":
            facts = dict(base, made=f["made"])
            return dict(fill=facts, facts=facts, quantities=[("each", "total / months"), ("paid", "made * each"),
                                                             ("payments_left", "months - made")],
                        gold="total - paid", region=["months - made"],
                        tool=("calculate", {"a": "total", "b": "paid", "op": "-"}))
        if vtype == "deposit":
            facts = dict(base, deposit=f["deposit"])
            return dict(fill=facts, facts=facts, quantities=[("rest", "total - deposit")], gold="rest / months",
                        region=["total - deposit"], tool=("calculate", {"a": "rest", "b": "months", "op": "/"}))
        if vtype == "vat":
            return dict(fill=base, facts=base, quantities=[("with_vat", "total * 1.18"), ("each_net", "total / months")],
                        gold="with_vat / months",
                        region=[], tool=("calculate", {"a": "with_vat", "b": "months", "op": "/"}))
        facts = dict(base, fee=f["fee"])  # fee
        return dict(fill=facts, facts=facts, quantities=[("due", "total + fee"), ("each_net", "total / months"),
                                                         ("fee_each", "fee / months")], gold="due / months", region=[],
                    tool=("calculate", {"a": "due", "b": "months", "op": "/"}))
    return sample, build


# What each quantity is, per family: it decides which constants may scale it and
# which tool arguments it may fill (bench_v3_math.SCALINGS, TOOL_KINDS).
_KINDS = {
    "inventory": dict.fromkeys(["have", "need", "reserved", "incoming", "jobs", "per", "available", "stock",
                                "shortfall_before", "need_after_delivery", "surplus", "total", "need_with_reserved"], "count"),
    "balance": dict.fromkeys(["invoice", "paid", "paid2", "credit", "owed_before", "invoice_after_credit",
                              "overpaid_by", "paid_total", "owed_after_first", "with_vat", "owed_before_vat",
                              "paid_and_credit", "owed_after_second"], "money"),
    "profit": {**dict.fromkeys(["price", "cost", "cost2", "refund", "net", "vat_in_price", "profit_with_vat", "costs",
                                "profit_before_labour", "charged", "discount_amount", "profit_before_discount", "kept",
                                "profit_before_refund", "profit_before_parts", "cost_with_refund"], "money"),
               "discount": "percent"},
    "capacity": {**dict.fromkeys(["workers", "teams", "present"], "people"),
                 **dict.fromkeys(["booked", "per", "total", "full_capacity"], "jobs"),
                 **dict.fromkeys(["hours", "job", "used", "all_used", "left", "team_hours", "present_hours",
                                  "booked_hours", "free_hours"], "hours"), "minutes": "minutes"},
    "quote": {**dict.fromkeys(["parts", "fee", "deposit", "labour", "subtotal", "labour_paid", "labour_discount",
                               "subtotal_before_discount", "subtotal_before_fee", "labour_vat", "subtotal_all", "total",
                               "parts_and_fee"],
                              "money"), "hours": "hours", "hours_paid": "hours", "rate": "rate", "rate_paid": "rate",
              "discount": "percent"},
    "instalments": {**dict.fromkeys(["total", "deposit", "fee", "each", "paid", "rest", "with_vat", "each_net", "due",
                                     "fee_each"], "money"), **dict.fromkeys(["months", "made", "payments_left"], "count")},
}


FAMILIES = {"inventory": _inventory, "balance": _balance, "profit": _profit, "capacity": _capacity,
            "quote": _quote, "instalments": _instalments}


# ---------------------------------------------------------------- building items

def fmt(x):
    """A number as the question writes it: whole numbers plain, money to the cent."""
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = Decimal(x.numerator) / Decimal(x.denominator)
    return format(d.quantize(Decimal("0.01")), "f") if (x * 100).denominator == 1 and (x * 10).denominator != 1 \
        else format(d.normalize(), "f")


def _json_number(x):
    x = Fraction(x)
    return x.numerator if x.denominator == 1 else float(fmt(x))


def _distractor_values(rng):
    return {"year": rng.randint(1985, 2019), "card": rng.randint(1000, 9999), "km": rng.randint(12000, 98000),
            "warranty": rng.choice((6, 12, 24, 36)), "ext": rng.randint(100, 999)}


def _insert(q, first, second):
    """First distractor before the question, second before its last sentence."""
    cut = max(q.rfind(". "), q.rfind("? ", 0, len(q) - 1))
    return f"{first} {q[:cut + 2]}{second} {q[cut + 2:]}" if cut > 0 else f"{first} {second} {q}"


def _item(family, vtype, n, role, lang, comp, names, distract):
    tpl = T.TEMPLATES[family][vtype][role][lang]
    fill = {k: fmt(v) for k, v in comp["fill"].items()}
    fill.update(names[lang])
    q = tpl.format(**fill)
    if distract:
        kinds, values = distract
        parts = [T.DISTRACTORS[k][lang].format(**{**names[lang], **{k2: v for k2, v in values.items()}}) for k in kinds]
        q = _insert(q, *parts)
    item = {"id": f"v3:{family}:{lang}:{n:02d}:{role}", "pair": f"v3:{family}:{n:02d}", "family": family,
            "variant": vtype, "role": role, "lang": lang, "split": "eval", "kind": "numeric",
            "distractors": ([str(distract[1][_VALUE_KEY[k]]) for k in distract[0]] if distract else [])
            + [fmt(comp["fill"][k]) for k in comp.get("irrelevant", [])],
            "q": q, "prompt": q + " " + T.NUMERIC_FORMAT[lang],
            "math": {"facts": {k: fmt(v) for k, v in comp["facts"].items()},
                     "quantities": [list(q) for q in comp["quantities"]], "gold": comp["gold"],
                     "region": comp["region"],
                     "kinds": {k: _KINDS[family][k] for k in list(comp["facts"]) + [n for n, _ in comp["quantities"]]}},
            "shop": names[lang]["shop"], "customer": names[lang]["customer"], "source": PROVENANCE}
    env = {k: Fraction(v) for k, v in comp["facts"].items()}
    for name, expr in comp["quantities"]:
        env[name] = M.evaluate(expr, env)
    gold = M.evaluate(comp["gold"], env)
    item["gold"] = {"value": fmt(gold), "unit": UNITS[family]}
    item["values"] = {k: fmt(v) for k, v in env.items()}
    item["tool"] = None
    if comp["tool"]:
        tool, spec = comp["tool"]
        args = {}
        for k, v in spec.items():
            if k == "op":
                args[k] = v
            elif isinstance(v, list):
                args[k] = [_json_number(env[x]) for x in v]
            else:
                args[k] = _json_number(env[v]) if isinstance(v, str) else v
        item["tool"] = {"tool": tool, "args": args}
    ref = json.dumps({"answer": {"value": _json_number(gold), "unit": UNITS[family]}})
    item["reference"] = ref
    item["references"] = [ref] + ([json.dumps(item["tool"])] if item["tool"] else [])
    return item, env, gold


_VALUE_KEY = {"since": "year", "card": "card", "van": "km", "warranty": "warranty", "extension": "ext"}


def _ok(item, env, gold):
    """Facts this generator accepts: exact to the cent, positive, and every
    reference call executes to the answer and is a correct method."""
    if gold < 0 or (item["gold"]["unit"] != "ILS" and gold.denominator != 1):
        return False
    if any((v * 100).denominator != 1 or v < 0 for v in env.values()):  # every amount exact to the cent
        return False
    if len(set(env.values())) != len(env):  # distinct, so each number reads as one quantity
        return False
    if set(env.values()) & {Fraction(c) for c in M.CONSTANTS}:  # no value of the task looks like a constant
        return False
    if Decimal(item["gold"]["value"]) in set(numbers(item["q"])):  # the answer is never stated
        return False
    if gold in {Fraction(c) for c in M.CONSTANTS}:  # nor a constant
        return False
    own = item["math"]["gold"].strip()
    if gold in {v for k, v in env.items() if k != own}:  # nor another value of the task (paid = still owed)
        return False
    if item["tool"]:
        try:
            got = result_value(item["tool"]["tool"], execute(item["tool"]))
        except ValueError:
            return False
        if Fraction(got) != gold:
            return False
    return True


def _pair(family, vtype, n, rng, names, kinds):
    sample, build = FAMILIES[family](vtype)
    for _ in range(2000):
        f = sample(rng)
        distract = (kinds, _distractor_values(rng)) if kinds else None
        comps = {role: build(f, role) for role in ("base", "variant")}
        items = {}
        good = True
        for lang in LANGS:
            for role, comp in comps.items():
                item, env, gold = _item(family, vtype, n, role, lang, comp, names, distract)
                if not _ok(item, env, gold):
                    good = False
                items[(lang, role)] = (item, env, gold)
        if not good:
            continue
        b, v = items[("en", "base")], items[("en", "variant")]
        if b[2] == v[2]:  # the detail must change the answer
            continue
        if not _no_shortcut(v[0], strict=True) or (distract and not _no_shortcut(b[0], strict=False)):
            continue
        if not all(_consistent(it[0]) for it in items.values()):
            continue
        return [items[(lang, role)][0] for lang in LANGS for role in ("base", "variant")]
    raise RuntimeError(f"no facts found for {family}/{vtype}")


def _no_shortcut(item, strict):
    """Subtraction of the question's numbers must not give the answer: for a
    variant, no difference of two of its numbers; for a base question with
    distractors, not the largest minus the smallest."""
    nums = numbers(item["q"])
    gold = Decimal(item["gold"]["value"])
    if len(nums) < 2:
        return True
    if strict:
        return gold not in {a - b for a in nums for b in nums if a > b}
    return gold != max(nums) - min(nums)


def _consistent(item):
    """The reference call is a correct method, and no distractor can be read as a task quantity."""
    task = M.Task(item)
    if item["tool"] and task.explains(item["tool"]["tool"], item["tool"]["args"]) is None:
        return False
    for v, readings in task.derived.items():  # a scaled reading must not look like another quantity
        same = {vec for _, vec in task.atomic.get(v, [])}
        if same and any(vec not in same for _, vec in readings):
            return False
    names_values = {Fraction(v) for v in item["values"].values()}
    return all(not task.readings(d) and Fraction(d) not in names_values for d in item["distractors"])


def build():
    cfg = CONFIGS["eval"]
    out = []
    for family in FAMILIES:
        for vtype in T.TEMPLATES[family]:
            for k in range(PAIRS_PER_VARIANT):
                rng = random.Random(f"{SEED}|{family}|{vtype}|{k}")  # one stream per pair
                n = len([x for x in out if x["family"] == family and x["lang"] == "en"]) // 2
                part = cfg["parts"][rng.randrange(len(cfg["parts"]))]
                shop, cust = rng.randrange(len(cfg["shops"]["en"])), rng.randrange(len(cfg["customers"]["en"]))
                names = {lang: {"shop": cfg["shops"][lang][shop], "customer": cfg["customers"][lang][cust],
                                "part": part[0] if lang == "en" else part[1]} for lang in LANGS}
                kinds = rng.sample(sorted(T.DISTRACTORS), 2) if k % 2 == 1 else None
                out.extend(_pair(family, vtype, n, rng, names, kinds))
    return out


def load(lang):
    with open(V3_DIR / f"numeric-{lang}.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def write_manifest():
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(V3_DIR.glob("*.jsonl"))}
    (V3_DIR / "MANIFEST.json").write_text(json.dumps({"benchmark": "aidal-business-benchmark-v3",
                                                      "files": files}, indent=2) + "\n", encoding="utf-8")


def freeze():
    V3_DIR.mkdir(parents=True, exist_ok=True)
    items = build()
    for lang in LANGS:
        with open(V3_DIR / f"numeric-{lang}.jsonl", "w", encoding="utf-8") as f:
            for x in items:
                if x["lang"] == lang:
                    f.write(json.dumps(x, ensure_ascii=False, sort_keys=True) + "\n")
    write_manifest()
    return items


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        items = freeze()
        print(len(items), "items written to", V3_DIR)
    else:
        sys.exit(__doc__)
