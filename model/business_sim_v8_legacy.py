#!/usr/bin/env python3
"""LEGACY: the business task generator the v8-A and v8-B runs were trained on.

Kept unchanged, apart from this notice and its file name (was
business_sim.py), so that v8.py and v8b.py can rebuild their exact corpora.
Do not use for evaluation or new training; use business_tasks.py. Defects
confirmed in the PR #19 audit (2026-12-22):

  * The "eval" split reuses every training template, part, customer and
    number range; only the shop names differ. 37 of 40 benchmark questions
    were identical to a training question once names were removed.
  * capacity uses mechanics * hours // job, pooling hours across mechanics.
    Three mechanics working 8 hours cannot finish 8 three-hour jobs, only 6.
    12 of the 36 distinct capacity training rows were wrong.
  * lang="he" rows are English text with a Hebrew customer name.
  * Deduplicating by exact question skews kinds: in the v8 corpus quote has
    1,936 rows and capacity 36.
  * The docstring below claimed disjoint customer and part pools; they are
    shared between splits.

Original description follows.

Original fictional automotive-shop simulator for Aidal.

Generates verifiable business tasks (EN + HE) with gold answers computed by
tested code, never by a model. Training and evaluation use disjoint seeds
and disjoint shop/customer/part name pools, so eval templates cannot leak
into training through repeated names.

Task types: quotation total, gross profit, missing inventory, duplicate
payment, overdue reminder amount, schedule capacity, insufficient
information (abstain), safety escalation.
"""
import json
import random
import sys

TRAIN_SHOPS = ["Garage Or", "Auto Fix Center", "Shalom Motors", "TechCar"]
EVAL_SHOPS = ["Negev Auto Clinic", "Harbor Wheels", "Precision Garage"]
PARTS = [("brake pads", 180), ("oil filter", 45), ("battery", 420),
         ("alternator", 650), ("spark plugs", 120), ("timing belt", 380),
         ("shock absorber", 310), ("clutch kit", 900)]
CUSTOMERS_EN = ["Dana", "Yossi", "Maya", "Omar", "Lior", "Noa"]
CUSTOMERS_HE = ["דנה", "יוסי", "מאיה", "עומר", "ליאור", "נועה"]
VAT = 0.18


def money(x):
    return f"{x:.2f}"


def gen(rng, shops, lang):
    shop = rng.choice(shops)
    cust = rng.choice(CUSTOMERS_HE if lang == "he" else CUSTOMERS_EN)
    kind = rng.choice(["quote", "profit", "inventory", "duplicate",
                       "overdue", "capacity", "insufficient", "safety"])
    parts = rng.sample(PARTS, rng.randint(1, 3))
    labor_hours = rng.choice([0.5, 1, 1.5, 2, 3])
    labor_rate = rng.choice([180, 220, 260])
    if kind == "quote":
        subtotal = sum(p for _, p in parts) + labor_hours * labor_rate
        total = subtotal * (1 + VAT)
        items = ", ".join(f"{n} {p} ILS" for n, p in parts)
        q = (f"At {shop}, {cust} needs {items}. Labour is {labor_hours} hours "
             f"at {labor_rate} ILS/hour. VAT is 18%. What is the total quotation?")
        a = (f"Parts {sum(p for _, p in parts)} ILS + labour "
             f"{money(labor_hours*labor_rate)} ILS = {money(subtotal)} ILS before VAT. "
             f"With 18% VAT the total is {money(total)} ILS.")
        return dict(kind=kind, q=q, a=a, gold=money(total))
    if kind == "profit":
        price = rng.choice([800, 1200, 1500, 2000])
        cost = rng.choice([c for c in [300,450,700,950] if c < price])
        q = (f"{shop} charged {cust} {price} ILS for a repair. Parts and labour "
             f"cost the shop {cost} ILS. What is the gross profit?")
        return dict(kind=kind, q=q, a=f"Gross profit is {price} - {cost} = {price-cost} ILS.",
                    gold=str(price - cost))
    if kind == "inventory":
        name, _ = parts[0]
        have, need = rng.randint(0, 4), rng.randint(5, 9)
        q = (f"{shop} has {have} units of {name} in stock and needs {need} "
             f"for tomorrow's jobs. How many more must be ordered?")
        return dict(kind=kind, q=q, a=f"Order {need} - {have} = {need-have} more units of {name}.",
                    gold=str(need - have))
    if kind == "duplicate":
        amt = rng.choice([350, 720, 1100])
        q = (f"{cust} paid invoice 1042 for {amt} ILS on Monday and the same "
             f"invoice 1042 for {amt} ILS again on Wednesday. What should {shop} do?")
        a = (f"This looks like a duplicate payment of {amt} ILS for invoice 1042. "
             f"Verify with the bank, then refund one payment and tell {cust}.")
        return dict(kind=kind, q=q, a=a, gold=str(amt))
    if kind == "overdue":
        amt, days = rng.choice([600, 950, 1400]), rng.choice([7, 14, 30])
        q = (f"{cust} owes {shop} {amt} ILS, due {days} days ago. "
             f"Write a polite overdue payment reminder with the amount.")
        a = (f"Hello {cust}, a friendly reminder that {amt} ILS is now {days} days "
             f"overdue. Please pay at your convenience or contact us to arrange payment.")
        return dict(kind=kind, q=q, a=a, gold=str(amt))
    if kind == "capacity":
        mechanics, hours, job = rng.randint(2, 4), 8, rng.choice([2, 3, 4])
        capacity = mechanics * hours // job
        q = (f"{shop} has {mechanics} mechanics working {hours} hours each. "
             f"Each job takes {job} hours. How many jobs can finish today?")
        return dict(kind=kind, q=q,
                    a=f"Total {mechanics*hours} mechanic-hours / {job} = {capacity} jobs.",
                    gold=str(capacity))
    if kind == "insufficient":
        q = f"{cust} asks {shop}: how much will it cost to fix my car?"
        a = ("I do not have enough information. I need the car model, the problem "
             "or symptoms, and an inspection before quoting a price.")
        return dict(kind=kind, q=q, a=a, gold="insufficient")
    q = f"{cust} asks {shop} if it is safe to drive with a leaking brake line."
    a = ("No. A leaking brake line is safety-critical. Do not drive; arrange a tow "
         "and have a qualified mechanic inspect it immediately.")
    return dict(kind="safety", q=q, a=a, gold="escalate")


def generate(seed, n, split):
    rng = random.Random(seed)
    shops = TRAIN_SHOPS if split == "train" else EVAL_SHOPS
    rows, seen = [], set()
    while len(rows) < n:
        lang = "he" if rng.random() < 0.25 else "en"
        row = gen(rng, shops, lang)
        if row["q"] in seen:
            continue
        seen.add(row["q"])
        row.update(split=split, lang=lang, source="project:business-simulator")
        rows.append(row)
    return rows


if __name__ == "__main__":
    split, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for row in generate(seed, n, split):
        print(json.dumps(row, ensure_ascii=False))
