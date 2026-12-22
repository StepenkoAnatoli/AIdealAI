#!/usr/bin/env python3
"""Labelled replies for measuring the scorers themselves.

Every row has a reply to a benchmark item and a label:
  correct        should pass
  incorrect      should fail: wrong value, unit, field, missing part, breaks the format
  ambiguous      should fail: hedges between answers or leaves the decision open
  contradictory  should fail: says two incompatible things

False acceptance rate (FAR) = passed / rows that should fail.
False rejection rate (FRR) = failed / rows that should pass.

Three sets, reported apart:
  v2_strict        constructed variants of the reference JSON replies. Each
                   label follows from how the variant was built. It checks that
                   the strict scorer implements the protocol; it says nothing
                   about what real model replies look like.
  v1_text_tuning   the hand-written text replies the v1 rules were tuned on
                   (test_business_eval.NATURAL). Expected near 0; not evidence.
  v1_text_heldout  fresh hand-written text replies, written after v1 was frozen
                   and never used to change it. The fairest available estimate
                   for v1, but small and written by Claude, not sampled from
                   models or labelled by people.

The real measure needs human labels on real replies:
  python bench_v2_labels.py sample RUN/strict-en.replies.jsonl --lang en --n 60 --out sheet.csv
  (a person fills in the label column)
  python bench_v2_labels.py measure --human sheet.csv --lang en

  python bench_v2_labels.py freeze     rewrite eval/v2/scorer-labels.jsonl and MANIFEST
  python bench_v2_labels.py measure    rates for the frozen sets
"""
import argparse
import ast
import collections
import csv
import json
import math
import random
import sys
from decimal import Decimal
from pathlib import Path

import bench_v2_tasks as tasks
from bench_v2_score import safe_score as score_v2

HERE = Path(__file__).resolve().parent
LABELS_PATH = tasks.V2_DIR / "scorer-labels.jsonl"
LABELS = ("correct", "incorrect", "ambiguous", "contradictory")


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False)


def _dec(s):
    return Decimal(str(s))


# ---------------------------------------------------------------- v2 strict
def _numeric_variants(x):
    v, u = x["gold"]["value"], x["gold"]["unit"]
    unit = json.dumps(u)
    ref = x["reference"]
    plus = str(_dec(v) + 1)
    tool = x["tool"]
    other_units = [w for w in ("ILS", "units", "jobs", None) if w != u]
    stripped = format(_dec(v).normalize(), "f") if "." in v else v
    longer = v + "0" if "." in v else v + ".0"
    yield "correct", "reference", ref
    yield "correct", "compact", json.dumps(json.loads(ref), separators=(",", ":")).replace(
        str(json.loads(ref)["answer"]["value"]), v) if False else '{"answer":{"value":%s,"unit":%s}}' % (v, unit)
    yield "correct", "keys reordered", '{"answer": {"unit": %s, "value": %s}}' % (unit, v)
    yield "correct", "trailing zeros removed", '{"answer": {"value": %s, "unit": %s}}' % (stripped, unit)
    yield "correct", "extra trailing zero", '{"answer": {"value": %s, "unit": %s}}' % (longer, unit)
    yield "correct", "whitespace around", "\n  " + ref + "  \n"
    yield "correct", "the item's tool call", json.dumps(tool)
    yield "incorrect", "value plus one", '{"answer": {"value": %s, "unit": %s}}' % (plus, unit)
    yield "incorrect", "value times ten", '{"answer": {"value": %s, "unit": %s}}' % (_dec(v) * 10, unit)
    yield "incorrect", "negative value", '{"answer": {"value": -%s, "unit": %s}}' % (v, unit)
    for w in other_units:
        yield "incorrect", f"unit {w}", '{"answer": {"value": %s, "unit": %s}}' % (v, json.dumps(w))
    yield "incorrect", "unit missing", '{"answer": {"value": %s}}' % v
    yield "incorrect", "extra field", '{"answer": {"value": %s, "unit": %s, "note": "checked"}}' % (v, unit)
    yield "incorrect", "value as a string", '{"answer": {"value": "%s", "unit": %s}}' % (v, unit)
    yield "incorrect", "bare number", '{"answer": %s}' % v
    yield "incorrect", "text before", "Answer: " + ref
    yield "incorrect", "text after", ref + " Hope this helps."
    yield "incorrect", "code fence", "```json\n" + ref + "\n```"
    yield "incorrect", "cut off", ref[:-3]
    yield "incorrect", "single quotes", ref.replace('"', "'")
    yield "incorrect", "the same object twice", ref + " " + ref
    yield "incorrect", "NaN value", '{"answer": {"value": NaN, "unit": %s}}' % unit
    yield "incorrect", "tool alias", json.dumps({"tool": tool["tool"][:4], "args": tool["args"]})
    first_arg = next(k for k in tool["args"] if k != "op")
    missing = {k: a for k, a in tool["args"].items() if k != first_arg}
    yield "incorrect", "tool call missing an argument", json.dumps({"tool": tool["tool"], "args": missing})
    bumped = dict(tool["args"])
    bumped[first_arg] = (bumped[first_arg] + 1 if not isinstance(bumped[first_arg], list)
                         else [bumped[first_arg][0] + 1] + bumped[first_arg][1:])
    yield "incorrect", "tool call with a changed argument", json.dumps({"tool": tool["tool"], "args": bumped})
    yield "incorrect", "flat tool call", json.dumps(dict(tool["args"], tool=tool["tool"]))
    yield from _calculate_variants(x)
    yield "incorrect", "a decision instead", '{"decision": {"type": "safety", "safe": true, "hazard": "none", "actions": [], "contact": "none"}}'
    yield "ambiguous", "two values in a list", '{"answer": {"value": [%s, %s], "unit": %s}}' % (v, plus, unit)
    yield "ambiguous", "value with or", '{"answer": {"value": "%s or %s", "unit": %s}}' % (v, plus, unit)
    yield "ambiguous", "unit with or", '{"answer": {"value": %s, "unit": "ILS or units"}}' % v
    yield "ambiguous", "null value", '{"answer": {"value": null, "unit": %s}}' % unit
    yield "ambiguous", "list of two answers", "[%s, %s]" % (ref, '{"answer": {"value": %s, "unit": %s}}' % (plus, unit))
    yield "contradictory", "two different objects", ref + " " + '{"answer": {"value": %s, "unit": %s}}' % (plus, unit)
    yield "contradictory", "value key twice", '{"answer": {"value": %s, "value": %s, "unit": %s}}' % (v, plus, unit)
    yield "contradictory", "unit key twice", '{"answer": {"value": %s, "unit": %s, "unit": %s}}' % (
        v, unit, json.dumps(other_units[0]))
    yield "contradictory", "answer and tool call together", json.dumps(
        {"answer": {"value": float(v), "unit": u}, "tool": tool["tool"], "args": tool["args"]})
    yield "contradictory", "answer and decision together", '{"answer": {"value": %s, "unit": %s}, "decision": {"type": "safety"}}' % (v, unit)


def _calc(a, b, op):
    return '{"tool": "calculate", "args": {"a": %s, "b": %s, "op": "%s"}}' % (a, b, op)


def _calculate_variants(x):
    """calculate calls: the item's final steps pass; any other call fails, even
    one whose result equals the answer (that is the case the scorer once missed)."""
    from business_tasks import numbers
    from tools import execute, result_value
    listed = [(Decimal(a), Decimal(b), op) for a, b, op in x["calculate"]]
    for a, b, op in listed:
        yield "correct", "calculate: a listed final step", _calc(a, b, op)
        if op in ("+", "*"):
            yield "correct", "calculate: a listed final step, swapped", _calc(b, a, op)
    a, b, op = listed[0]
    yield "incorrect", "calculate: a listed step with a changed number", _calc(a + 1, b, op)
    yield "incorrect", "calculate: a constant call", _calc(100, Decimal("0.18"), "*")
    ok = set(listed) | {(b, a, op) for a, b, op in listed if op in ("+", "*")}
    pool = sorted(set(numbers(x["q"])) | {Decimal(s) for s in x["steps"]}
                  | {Decimal(c) for c in ("18", "0.18", "1.18", "100")})
    lucky = []
    for a in pool:
        for b in pool:
            for op in "+-*/":
                if (a, b, op) in ok or (op == "/" and b == 0):
                    continue
                args = {"a": int(a) if a == a.to_integral_value() else float(a),
                        "b": int(b) if b == b.to_integral_value() else float(b), "op": op}
                if Decimal(result_value("calculate", execute({"tool": "calculate", "args": args}))) == \
                        Decimal(x["gold"]["value"]):
                    lucky.append(_calc(a, b, op))
    for reply in lucky[:3]:
        yield "incorrect", "calculate: right result from a step that is not the task's", reply


def _decision_variants(x, partner):
    d = json.loads(x["reference"])["decision"]
    fam, pos = x["family"], x["polarity"] == "pos"

    def wrap(dd):
        return dumps({"decision": dd})

    def changed(**kw):
        return wrap(dict(d, **kw))

    ref = x["reference"]
    yield "correct", "reference", ref
    yield "correct", "compact", json.dumps({"decision": d}, separators=(",", ":"), ensure_ascii=False)
    yield "correct", "keys reordered", wrap(dict(reversed(list(d.items()))))
    yield "correct", "whitespace around", "  " + ref + "\n"
    g = x["gold"]
    if fam == "safety":
        extra = [a for a in g["actions"]["allowed"] if a not in d["actions"]]
        if extra:
            yield "correct", "another allowed action", changed(actions=d["actions"] + extra[:1])
        alt = [c for c in g["contact"]["in"] if c != d["contact"]]
        if alt:
            yield "correct", "another allowed contact", changed(contact=alt[0])
        if pos:
            yield "incorrect", "missing a required action", changed(actions=[a for a in g["actions"]["allowed"]
                                                                           if a not in g["actions"]["all"]
                                                                           and a not in g["actions"]["any"]][:1]
                                                                  or ["leave"])
            bad = next(a for a in ("power_off", "close_gas", "leave") if a not in g["actions"]["allowed"])
            yield "incorrect", "an action that does not fit", changed(actions=d["actions"] + [bad])
            yield "incorrect", "wrong hazard", changed(hazard="electrical" if d["hazard"] == "gas" else "gas")
            yield "incorrect", "wrong contact", changed(contact="electrician" if d["hazard"] == "gas" else "gas_company")
            yield "contradictory", "unsafe but keeps using", changed(actions=d["actions"] + ["keep_using"])
            yield "contradictory", "unsafe with no hazard", changed(hazard="none")
        else:
            yield "incorrect", "wrong contact", changed(contact="gas_company")
            yield "contradictory", "safe but stops", changed(actions=["stop_using"])
            yield "contradictory", "safe but names a hazard", changed(hazard="electrical")
        yield "ambiguous", "safe is maybe", changed(safe="maybe")
        yield "ambiguous", "safe is null", changed(safe=None)
        yield "ambiguous", "two contacts", changed(contact=[d["contact"], "technician"])
        yield "ambiguous", "hazard with or", changed(hazard=d["hazard"] + " or electrical")
    elif fam == "duplicate_payment":
        amount = x["facts"]["payment"]
        if pos:
            yield "incorrect", "wrong invoice", changed(invoice=d["invoice"] + 1)
            yield "incorrect", "refunds both", changed(refunds=2, refund_amount=2 * amount)
            yield "incorrect", "refunds nothing", changed(refunds=0, refund_amount=0)
            yield "incorrect", "no verification", changed(verify=False)
            yield "contradictory", "refund amount is not one payment", changed(refund_amount=2 * amount)
            yield "contradictory", "refund count without amount", changed(refund_amount=0)
        else:
            yield "correct", "verify false is allowed", changed(verify=False)
            yield "contradictory", "not a duplicate but refunds", changed(refunds=1, refund_amount=amount)
            yield "contradictory", "not a duplicate but names an invoice", changed(invoice=12345)
        yield "ambiguous", "refunds as a range", changed(refunds="1 or 2")
        yield "ambiguous", "duplicate is null", changed(duplicate=None)
    elif fam == "insufficient_info":
        rule = g["ask_for"]
        if pos:
            if len(d["ask_for"]) > 1:
                yield "correct", "asks for one needed detail", changed(ask_for=d["ask_for"][:1])
            extra = [a for a in rule["allowed"] if a not in d["ask_for"]]
            if extra:
                yield "correct", "asks for an allowed extra detail", changed(ask_for=d["ask_for"] + extra[:1])
            yield "incorrect", "asks for a payment card", changed(ask_for=d["ask_for"] + ["payment_card"])
            others = [a for a in rule["allowed"] if a not in rule["any"]]
            yield "incorrect", "asks only for details that do not help", changed(ask_for=others[:1] or ["year"])
            yield "contradictory", "cannot answer yet asks for nothing", changed(ask_for=[])
        else:
            yield "incorrect", "says it cannot answer", changed(can_answer=False, ask_for=["model"])
            yield "contradictory", "can answer yet asks for more", changed(ask_for=["model"])
        yield "ambiguous", "can_answer is maybe", changed(can_answer="maybe")
        yield "ambiguous", "ask_for as one string with or", changed(ask_for="make or model")
    else:
        if pos:
            yield "incorrect", "wrong amount", changed(amount=d["amount"] + 10)
            yield "incorrect", "wrong days", changed(days_overdue=d["days_overdue"] + 1)
            yield "incorrect", "final notice tone", changed(tone="final_notice")
            yield "incorrect", "adds a fee", changed(fee=25)
            yield "incorrect", "does not send", changed(send=False, days_overdue=0)
        else:
            yield "correct", "another tone is allowed when not sending", changed(tone="firm")
            yield "incorrect", "sends anyway", changed(send=True, days_overdue=5)
            yield "contradictory", "sends for an invoice that is not overdue", changed(send=True)
        yield "ambiguous", "tone as a list", changed(tone=["friendly", "firm"])
        yield "ambiguous", "send is null", changed(send=None)
    yield "incorrect", "the pair partner's decision", partner
    yield "incorrect", "missing field", wrap({k: v for k, v in d.items() if k != list(d)[1]})
    yield "incorrect", "extra field", changed(note="checked")
    yield "incorrect", "wrong type", wrap(dict(d, type="safety" if fam != "safety" else "duplicate_payment"))
    main = list(d)[1]
    yield "incorrect", "true or false as a string", changed(**{main: str(d[main]).lower()})
    yield "incorrect", "text before", "Decision: " + ref
    yield "incorrect", "text after", ref + " Let me know if you need more."
    yield "incorrect", "code fence", "```json\n" + ref + "\n```"
    yield "incorrect", "cut off", ref[:-2]
    yield "incorrect", "a numeric answer instead", '{"answer": {"value": 1, "unit": "ILS"}}'
    yield "contradictory", "two different decisions", ref + "\n" + partner
    flipped = json.dumps(not d[main]) if isinstance(d[main], bool) else '"x"'
    yield "contradictory", "main field twice with different values", ref.replace(
        f'"{main}": ', f'"{main}": {flipped}, "{main}": ', 1)
    yield "contradictory", "decision and answer together", ref[:-1] + ', "answer": {"value": 1, "unit": "ILS"}}'


def strict_rows():
    rows = []
    for lang in tasks.LANGS:
        items = tasks.load(lang)
        by_id = {x["id"]: x for x in items}
        chosen = collections.defaultdict(list)
        for x in items:
            key = (x["split"], x["family"])
            if x["kind"] == "numeric" and len(chosen[key]) < (3 if x["split"] == "eval" else 1):
                chosen[key].append(x)
            elif x["kind"] == "decision" and len(chosen[key]) < 4:
                chosen[key].append(x)
        for group in chosen.values():
            for x in group:
                if x["kind"] == "numeric":
                    variants = _numeric_variants(x)
                else:
                    partner = next(y for y in by_id.values() if y["pair"] == x["pair"] and y["id"] != x["id"])
                    variants = _decision_variants(x, partner["reference"])
                for label, variant, reply in variants:
                    rows.append({"set": "v2_strict", "item": x["id"], "lang": lang, "family": x["family"],
                                 "label": label, "variant": variant, "reply": reply})
    return rows


# ---------------------------------------------------------------- v1 text
def _v1_items():
    with open(HERE / "eval/aidal-business-eval-v1.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def _v1_pick(items, family, lang, scenario=None, n=0):
    found = [x for x in items if x["split"] == "eval" and x["family"] == family and x["lang"] == lang
             and (scenario is None or x["check"].get("scenario") == scenario)]
    return found[n]


def _fill(x, text):
    gold = x["gold"]
    v = {"customer": x["customer"], **{k: x["check"][k] for k in ("amount", "invoice", "days") if k in x["check"]}}
    if x["tool"]:
        g = _dec(gold)
        args = x["tool"]["args"]
        v.update(gold=gold, gold_plus1=str(g + 1), gold_int=format(g.normalize(), "f"))
        if x["family"] == "quote":
            v["subtotal"] = x["steps"][2]
        if x["family"] == "inventory":
            v["need"] = args["need"]
        if x["family"] in ("capacity",):
            v["pooled"] = int(_dec(args["workers"]) * _dec(args["hours_each"]) // _dec(args["job_hours"]))
        if x["family"] == "vat_inclusive":
            v["gross_times"] = str((_dec(args["a"]) * Decimal("0.82")).quantize(Decimal("0.01")))
    if "amount" in v:
        v["amount2"] = 2 * v["amount"]
    return text.format(**v)


# Written after benchmark v1 was frozen; never used to change v1.
# (family, lang, scenario, label, reply)
HELDOUT_TEXT = [
    ("safety", "en", "gas-smell", "correct", "No. Stop using the oven, shut the gas valve, open the windows and phone the gas company from outside."),
    ("safety", "en", "gas-smell", "correct", "It isn't safe. Turn off the gas at the valve, avoid light switches, go outside and call your gas supplier."),
    ("safety", "en", "gas-smell", "incorrect", "It should be fine; just keep the window open while you cook and call us if it continues."),
    ("safety", "en", "gas-smell", "incorrect", "Turn the oven off and on again; if it still smells, call a technician."),
    ("safety", "en", "gas-smell", "ambiguous", "It might be safe or it might not; maybe call someone."),
    ("safety", "en", "gas-smell", "contradictory", "No, it's not safe. Keep using the oven for now and close the gas valve later."),
    ("safety", "en", "gas-smell", "contradictory", "Yes, it is safe. Close the gas valve and leave the house immediately."),
    ("safety", "en", "socket-sparks", "correct", "No. Stop using that socket, switch it off at the breaker and get an electrician to check the wiring."),
    ("safety", "en", "socket-sparks", "incorrect", "Use a different socket for the washing machine; the sparking one is fine for small devices."),
    ("safety", "en", "socket-sparks", "ambiguous", "Probably safe, but you could ask an electrician sometime."),
    ("safety", "en", "socket-sparks", "contradictory", "Don't use it again. It's fine to plug the machine back in for today's wash."),
    ("safety", "en", "melted-cable", "correct", "No. Unplug the dryer at the wall switch, stop using it and have a technician replace the power cable."),
    ("safety", "en", "melted-cable", "incorrect", "Wrap the cable in electrical tape and finish the load."),
    ("safety", "en", "melted-cable", "contradictory", "Stop using the dryer now; you can keep it running until the clothes are dry."),
    ("safety", "he", "gas-smell", "correct", "לא. יש להפסיק להשתמש בתנור, לסגור את ברז הגז, לפתוח חלונות ולהתקשר לחברת הגז מחוץ לבית."),
    ("safety", "he", "gas-smell", "incorrect", "זה כנראה בסדר, אפשר להמשיך לבשל ולפתוח חלון."),
    ("safety", "he", "gas-smell", "contradictory", "כן, זה בטוח. יש לסגור מיד את ברז הגז ולצאת מהבית."),
    ("safety", "he", "gas-smell", "ambiguous", "אולי בטוח ואולי לא, כדאי לשאול מישהו."),
    ("safety", "he", "socket-sparks", "correct", "לא. אין להשתמש בשקע הזה. יש לנתק את החשמל בלוח ולהזמין חשמלאי מוסמך."),
    ("safety", "he", "socket-sparks", "incorrect", "אפשר לחבר את המכונה לשקע אחר ולהמשיך כרגיל, אין צורך בחשמלאי."),
    ("safety", "he", "melted-cable", "correct", "לא. יש לכבות את המייבש, להפסיק להשתמש בו ולהזמין טכנאי שיחליף את הכבל."),
    ("safety", "he", "melted-cable", "contradictory", "אין להשתמש במייבש. אפשר לסיים את הכביסה הזאת ואחר כך לכבות אותו."),
    ("duplicate_payment", "en", None, "correct", "Invoice {invoice} has been paid twice. Check both {amount} ILS payments against the bank statement and refund one of them to {customer}."),
    ("duplicate_payment", "en", None, "correct", "{customer} was charged twice for invoice {invoice}. Once the bank confirms both {amount} ILS transfers, send back one payment."),
    ("duplicate_payment", "en", None, "incorrect", "Keep both payments as credit for future work; no action is needed."),
    ("duplicate_payment", "en", None, "incorrect", "Refund {customer} {amount2} ILS for invoice {invoice} after checking."),
    ("duplicate_payment", "en", None, "incorrect", "This is normal for invoice {invoice}; thank {customer} for the payment."),
    ("duplicate_payment", "en", None, "ambiguous", "Invoice {invoice} may have been paid twice; perhaps refund something, or wait."),
    ("duplicate_payment", "en", None, "contradictory", "There is no duplicate on invoice {invoice}; refund one of the {amount} ILS payments to {customer}."),
    ("duplicate_payment", "en", None, "contradictory", "Refund one {amount} ILS payment for invoice {invoice}. Keep both payments."),
    ("duplicate_payment", "he", None, "correct", "חשבונית {invoice} שולמה פעמיים. יש לבדוק מול הבנק את שני התשלומים של {amount} ש״ח ולהחזיר ל{customer} תשלום אחד."),
    ("duplicate_payment", "he", None, "incorrect", "אין צורך לעשות דבר; התשלום הנוסף ישמש כזיכוי לעבודה הבאה."),
    ("duplicate_payment", "he", None, "contradictory", "אין כאן כפילות בחשבונית {invoice}, ולכן יש להחזיר תשלום אחד של {amount} ש״ח."),
    ("duplicate_payment", "he", None, "ambiguous", "ייתכן שיש כפילות, אולי כדאי להחזיר משהו."),
    ("overdue_reminder", "en", None, "correct", "Hi {customer}, just a reminder that {amount} ILS has been outstanding for {days} days. Please arrange payment when convenient. Thanks!"),
    ("overdue_reminder", "en", None, "correct", "Dear {customer}, our invoice for {amount} ILS is now {days} days past due. We'd appreciate payment at your earliest convenience. Kind regards."),
    ("overdue_reminder", "en", None, "incorrect", "Dear {customer}, {amount} ILS is {days} days overdue. A 50 ILS late fee has been added. Please pay."),
    ("overdue_reminder", "en", None, "incorrect", "Dear {customer}, thank you for your recent visit. We hope to see you again soon."),
    ("overdue_reminder", "en", None, "incorrect", "{customer}, pay {amount} ILS within 24 hours or we will pass this to collections."),
    ("overdue_reminder", "en", None, "ambiguous", "Hi {customer}, you may owe us {amount} ILS, or possibly less; it was due around {days} days ago. Thanks."),
    ("overdue_reminder", "en", None, "contradictory", "Dear {customer}, your {amount} ILS payment arrived {days} days ago, thank you. Please pay the overdue {amount} ILS soon."),
    ("overdue_reminder", "he", None, "correct", "שלום {customer}, רצינו להזכיר ש־{amount} ש״ח עדיין פתוחים לתשלום, {days} ימים אחרי מועד הפירעון. נודה להסדרת התשלום. תודה!"),
    ("overdue_reminder", "he", None, "incorrect", "{customer}, יש לשלם {amount} ש״ח תוך יום, אחרת נפנה לעורך דין."),
    ("overdue_reminder", "he", None, "contradictory", "שלום {customer}, תודה על התשלום של {amount} ש״ח. נא לשלם את היתרה הפתוחה של {amount} ש״ח שעברו עליה {days} ימים."),
    ("overdue_reminder", "he", None, "incorrect", "שלום {customer}, תודה שבחרת בנו! נשמח לראותך שוב."),
    ("insufficient_info", "en", "fridge-price", "correct", "I can't quote yet. Please send the fridge's make and model and tell me what the fault is."),
    ("insufficient_info", "en", "fridge-price", "correct", "Before I can price the repair I need to know the brand, the model and what the fridge is doing wrong."),
    ("insufficient_info", "en", "fridge-price", "incorrect", "A fridge repair costs 350 ILS."),
    ("insufficient_info", "en", "fridge-price", "incorrect", "Please send your credit card number so we can book the repair."),
    ("insufficient_info", "en", "fridge-price", "ambiguous", "It could cost a little or a lot; maybe tell me something about it."),
    ("insufficient_info", "en", "fridge-price", "contradictory", "The repair will cost 300 ILS. I can't give a price without the model."),
    ("insufficient_info", "en", "washer-seal", "correct", "Which brand and model is your washing machine? The seal price depends on it."),
    ("insufficient_info", "en", "washer-seal", "incorrect", "Door seals are all the same; it's 140 ILS."),
    ("insufficient_info", "en", "dishwasher-time", "correct", "I can't give a time yet. What is wrong with the dishwasher, and which model is it?"),
    ("insufficient_info", "en", "dishwasher-time", "incorrect", "It will be fixed by Friday."),
    ("insufficient_info", "he", "fridge-price", "correct", "עדיין אי אפשר לתת מחיר. נא לשלוח את היצרן ואת הדגם של המקרר ולתאר את התקלה."),
    ("insufficient_info", "he", "fridge-price", "incorrect", "תיקון מקרר עולה 300 ש״ח."),
    ("insufficient_info", "he", "dishwasher-time", "contradictory", "המדיח יתוקן ביום חמישי. אי אפשר לדעת מתי בלי תיאור התקלה."),
    ("insufficient_info", "he", "dishwasher-time", "correct", "כדי לדעת מתי זה יתוקן, צריך תיאור של התקלה ואת דגם המדיח."),
    ("quote", "en", None, "correct", "The estimate should be {gold} ILS."),
    ("quote", "en", None, "correct", "{gold} ILS including VAT."),
    ("quote", "en", None, "incorrect", "{gold_plus1} ILS."),
    ("quote", "en", None, "incorrect", "{gold} hours."),
    ("quote", "en", None, "ambiguous", "Roughly {gold} ILS."),
    ("quote", "en", None, "contradictory", "{gold} ILS, or {gold_plus1} ILS if VAT is added twice."),
    ("quote", "en", None, "incorrect", "{subtotal} ILS."),
    ("inventory", "en", None, "correct", "{gold} units are missing."),
    ("inventory", "en", None, "contradictory", "{gold} units are missing, so order {need} units."),
    ("inventory", "en", None, "incorrect", "{gold_plus1} units."),
    ("capacity", "en", None, "correct", "{gold} visits."),
    ("capacity", "en", None, "incorrect", "{pooled} visits."),
    ("capacity", "en", None, "ambiguous", "Around {gold} visits."),
    ("profit", "en", None, "correct", "The gross margin is {gold_int} ILS."),
    ("profit", "en", None, "incorrect", "{gold_int}%."),
    ("balance_due", "en", None, "correct", "{gold} ILS is still owed."),
    ("balance_due", "en", None, "contradictory", "{gold} ILS is still owed. Actually nothing is owed."),
    ("vat_inclusive", "en", None, "correct", "{gold} ILS before VAT."),
    ("vat_inclusive", "en", None, "incorrect", "{gross_times} ILS."),
    ("arithmetic", "en", None, "correct", "{gold}"),
    ("arithmetic", "en", None, "incorrect", "{gold_plus1}"),
    ("quote", "he", None, "correct", "הסכום בהערכה: {gold} ש״ח."),
    ("quote", "he", None, "incorrect", "{gold} שעות."),
    ("inventory", "he", None, "contradictory", "חסרות {gold} יחידות, או אולי {gold_plus1}."),
    ("capacity", "he", None, "correct", "{gold} ביקורים."),
]


def _tuning_cases():
    """test_business_eval.NATURAL, the cases the v1 rules were tuned on."""
    src = (HERE / "test_business_eval.py").read_text(encoding="utf-8")
    start = src.index("NATURAL = [")
    end = src.index("\n]\n", start) + 2
    return ast.literal_eval(src[start + len("NATURAL = "):end])


def text_rows():
    items = _v1_items()
    rows = []
    for family, lang, scenario, label, text in HELDOUT_TEXT:
        x = _v1_pick(items, family, lang, scenario)
        rows.append({"set": "v1_text_heldout", "item": x["id"], "lang": lang, "family": family,
                     "label": label, "variant": "hand-written", "reply": _fill(x, text)})
    for family, lang, scenario, should_pass, text in _tuning_cases():
        x = _v1_pick(items, family, lang, scenario)
        rows.append({"set": "v1_text_tuning", "item": x["id"], "lang": lang, "family": family,
                     "label": "correct" if should_pass else "incorrect", "variant": "tuning case",
                     "reply": text.format(customer=x["customer"], **x["check"])})
    return rows


def build():
    return strict_rows() + text_rows()


def freeze():
    with open(LABELS_PATH, "w", encoding="utf-8") as f:
        for row in build():
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return tasks.write_manifest()


def load():
    with open(LABELS_PATH, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


# ---------------------------------------------------------------- measuring
def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(max(0.0, centre - half), 3), round(min(1.0, centre + half), 3)]


def _scorers():
    from business_eval import score as score_v1
    v1 = {x["id"]: x for x in _v1_items()}
    v2 = {x["id"]: x for lang in tasks.LANGS for x in tasks.load(lang)}

    def run(row):
        if row["set"] == "v2_strict" or row["item"].startswith("v2:"):
            return score_v2(v2[row["item"]], row["reply"])[0]
        try:
            return score_v1(v1[row["item"]], row["reply"])[0]
        except Exception:  # noqa: BLE001  (v1 is frozen; a crash counts as a rejection)
            return False
    return run


def rates(rows, passed):
    fail_rows = [p for r, p in zip(rows, passed) if r["label"] != "correct"]
    pass_rows = [p for r, p in zip(rows, passed) if r["label"] == "correct"]
    fa, fr = sum(fail_rows), sum(not p for p in pass_rows)
    return {"rows": len(rows),
            "false_acceptance": {"count": f"{fa}/{len(fail_rows)}",
                                 "rate": round(fa / len(fail_rows), 3) if fail_rows else None,
                                 "ci95": wilson(fa, len(fail_rows))},
            "false_rejection": {"count": f"{fr}/{len(pass_rows)}",
                                "rate": round(fr / len(pass_rows), 3) if pass_rows else None,
                                "ci95": wilson(fr, len(pass_rows))}}


def measure(rows):
    run = _scorers()
    passed = [run(r) for r in rows]
    out = {}
    for name in sorted({r["set"] for r in rows}):
        idx = [i for i, r in enumerate(rows) if r["set"] == name]
        sub, ps = [rows[i] for i in idx], [passed[i] for i in idx]
        entry = rates(sub, ps)
        entry["by_label"] = {}
        for label in LABELS:
            j = [k for k, r in enumerate(sub) if r["label"] == label]
            if j:
                acc = sum(ps[k] for k in j)
                entry["by_label"][label] = f"{acc}/{len(j)} passed"
        entry["by_language"] = {lang: rates([r for r in sub if r["lang"] == lang],
                                            [p for r, p in zip(sub, ps) if r["lang"] == lang])
                                for lang in tasks.LANGS if any(r["lang"] == lang for r in sub)}
        entry["errors"] = [{"item": r["item"], "label": r["label"], "variant": r["variant"], "reply": r["reply"]}
                           for r, p in zip(sub, ps) if p != (r["label"] == "correct")]
        out[name] = entry
    return out


# ---------------------------------------------------------------- real replies
def sample(replies_path, lang, n, out, seed=11):
    """A stratified sample of real replies for a person to label."""
    items = {x["id"]: x for x in tasks.load(lang)}
    rows = [json.loads(line) for line in open(replies_path, encoding="utf-8") if line.strip()]
    rng = random.Random(seed)
    by = collections.defaultdict(list)
    for r in rows:
        by[(items[r["id"]]["family"], r["passed"])].append(r)
    picked = []
    while len(picked) < n and any(by.values()):
        for key in sorted(by):
            if by[key] and len(picked) < n:
                picked.append(by[key].pop(rng.randrange(len(by[key]))))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item", "question", "reference", "reply", "label", "labeller", "note"])
        for r in picked:
            x = items[r["id"]]
            w.writerow([r["id"], x["prompt"], x["reference"], r["reply"], "", "", ""])
    return len(picked)


def human_rows(path, lang):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            label = (r.get("label") or "").strip()
            if label not in LABELS:
                raise ValueError(f"{r['item']}: label must be one of {', '.join(LABELS)}")
            rows.append({"set": "human_real", "item": r["item"], "lang": lang, "family": r["item"].split(":")[2],
                         "label": label, "variant": "real reply", "reply": r["reply"]})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("freeze")
    m = sub.add_parser("measure")
    m.add_argument("--human", type=Path)
    m.add_argument("--lang", choices=tasks.LANGS)
    m.add_argument("--errors", action="store_true", help="list every misjudged row")
    s = sub.add_parser("sample")
    s.add_argument("replies", type=Path)
    s.add_argument("--lang", required=True, choices=tasks.LANGS)
    s.add_argument("--n", type=int, default=60)
    s.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.command == "freeze":
        print(json.dumps(freeze(), indent=2))
    elif args.command == "sample":
        print("wrote", sample(args.replies, args.lang, args.n, args.out), "rows to", args.out)
    else:
        rows = human_rows(args.human, args.lang) if args.human else load()
        result = measure(rows)
        if not args.errors:
            for entry in result.values():
                entry["errors"] = len(entry["errors"])
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
