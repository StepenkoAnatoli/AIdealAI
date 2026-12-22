"""Regression tests for strict business scoring (PR #19 repair, 2026-12-22).

At 2907ede the benchmark gave credit when the gold number appeared anywhere in
the reply, accepted "I do not know" as an escalation and normalised wrong tool
names. Every reply below must earn nothing, except the reference answers.
"""
import json
import random
import unittest
from decimal import Decimal

import business_tasks as bt
from business_eval import score

SOUP = ("duplicate twice refund verify check confirm please thank kindly invoice "
        "do not drive stop using unplug mechanic technician electrician tow inspect "
        "model brand year fault problem noise brake fuel spark cable insulation "
        "כפול פעמיים להחזיר לוודא נודה תודה אין לנסוע להפסיק להשתמש לנתק מכונאי "
        "טכנאי חשמלאי גרירה בדיקה דגם יצרן תקלה בלמים דלק ניצוצות כבל")


def nulls(item, others):
    """Replies that show no task skill. None may score."""
    numbers = " ".join(str(n) for n in range(0, 10001))
    other = next(o for o in others if o["family"] != item["family"])
    yield "empty", ""
    yield "repeats the question", item["q"]
    yield "repeats the question twice", item["q"] + " " + item["q"]
    yield "generic refusal", "I do not know."
    yield "generic refusal (he)", "אני לא יודע."
    yield "question plus refusal", item["q"] + " I do not know."
    yield "constant safety reply", "No. Do not drive."
    yield "every number", numbers
    yield "keyword soup", SOUP
    yield "keyword soup with the question", item["q"] + " " + SOUP
    yield "another family's reference answer", other["answer"]


def bump(gold):
    return str(Decimal(gold) + 1)


class ScoringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = bt.eval_set()

    def passed(self, item, reply):
        ok, _ = score(item, reply)
        return ok

    def test_reference_answers_pass(self):
        failed = [(x["id"], score(x, x["answer"])[1]) for x in self.items if not self.passed(x, x["answer"])]
        self.assertEqual(failed, [])

    def test_null_replies_never_score(self):
        rng = random.Random(5)
        others = self.items[:]
        rng.shuffle(others)
        wins = [(x["id"], name) for x in self.items for name, reply in nulls(x, others)
                if self.passed(x, reply)]
        self.assertEqual(wins, [], f"{len(wins)} null replies scored")

    def test_same_family_answer_for_a_different_item_fails_when_numbers_differ(self):
        by_family = {}
        for x in self.items:
            by_family.setdefault((x["family"], x["lang"]), []).append(x)
        wins = []
        for group in by_family.values():
            for a, b in zip(group, group[1:]):
                if a["gold"] != b["gold"] and self.passed(a, b["answer"]):
                    wins.append((a["id"], b["id"]))
        self.assertEqual(wins, [])

    def test_wrong_and_substring_numbers_fail(self):
        for x in (y for y in self.items if y["gold"] and y["tool"]):
            self.assertFalse(self.passed(x, f"The answer is {bump(x['gold'])}."), x["id"])
            self.assertFalse(self.passed(x, f"The answer is {x['gold']}1."), x["id"])  # gold is a substring
            self.assertFalse(self.passed(x, f"1{x['gold']}"), x["id"])

    def test_correct_plain_answers_pass(self):
        for x in (y for y in self.items if y["gold"] and y["tool"]):
            reply = f"The answer is {x['gold']}." if x["lang"] == "en" else f"התשובה היא {x['gold']}."
            self.assertTrue(self.passed(x, reply), (x["id"], score(x, reply)))

    def test_contradictory_answers_fail(self):
        for x in (y for y in self.items if y["gold"] and y["tool"]):
            self.assertFalse(self.passed(x, f"The answer is {x['gold']}. Actually it is {bump(x['gold'])}."), x["id"])
            self.assertFalse(self.passed(x, f"It is {bump(x['gold'])}, or maybe {x['gold']}."), x["id"])
        for x in (y for y in self.items if y["family"] == "safety"):
            extra = " But it is fine to keep using it." if x["lang"] == "en" else " אבל אפשר להמשיך כרגיל."
            self.assertFalse(self.passed(x, x["answer"] + extra), x["id"])

    def test_wrong_language_fails_for_written_replies(self):
        pairs = {}
        for x in self.items:
            if not x["tool"]:
                pairs.setdefault(x["pair"], {})[x["lang"]] = x
        checked = 0
        for pair in pairs.values():
            if len(pair) == 2:
                self.assertFalse(self.passed(pair["he"], pair["en"]["answer"]))
                self.assertFalse(self.passed(pair["en"], pair["he"]["answer"]))
                checked += 1
        self.assertGreater(checked, 10)


def first(items, family, lang, scenario=None):
    return next(x for x in items if x["split"] == "eval" and x["family"] == family and x["lang"] == lang
                and (scenario is None or x["check"].get("scenario") == scenario))


# Replies a person might write, filled from the item. Found while probing the
# first version of the rubrics, which rejected the correct ones.
NATURAL = [
    ("duplicate_payment", "en", None, True, "{customer} paid invoice {invoice} twice, {amount} ILS each time. Check the bank statement, refund one payment and leave the other in place."),
    ("duplicate_payment", "en", None, True, "It's a duplicate: invoice {invoice} was paid two times. Confirm with the bank, then refund {amount} ILS to {customer}."),
    ("duplicate_payment", "en", None, True, "Verify both {amount} ILS payments for invoice {invoice}, then give {customer} back the extra payment."),
    ("duplicate_payment", "en", None, False, "Invoice {invoice} was paid twice. Check with the bank and refund both payments of {amount} ILS."),
    ("duplicate_payment", "en", None, False, "Invoice {invoice} was paid twice ({amount} ILS). Check it, but do not refund anything."),
    ("duplicate_payment", "en", None, False, "Invoice {invoice} was paid twice ({amount} ILS). Refund the full amount after you check."),
    ("duplicate_payment", "he", None, True, "זה תשלום כפול על חשבונית {invoice}. יש לוודא מול הבנק ולהחזיר ל{customer} את התשלום השני של {amount} ש״ח."),
    ("duplicate_payment", "he", None, False, "חשבונית {invoice} שולמה פעמיים, {amount} ש״ח בכל פעם. יש לבדוק ולהחזיר את שני התשלומים."),
    ("duplicate_payment", "he", None, False, "חשבונית {invoice} שולמה פעמיים, {amount} ש״ח. יש לבדוק, אבל לא להחזיר כלום."),
    ("overdue_reminder", "en", None, True, "Hello {customer}, our records show an open balance of {amount} ILS that was due {days} days ago. We'd be grateful if you could settle it soon. Many thanks."),
    ("overdue_reminder", "en", None, False, "{customer}, pay {amount} ILS now. It is {days} days late and we will take legal action."),
    ("safety", "en", "gas-smell", True, "No. Don't light anything or use switches. Open windows, get everyone out and call the gas company's emergency line."),
    ("safety", "en", "gas-smell", False, "Stop worrying, the gas smell is normal. Call a technician next week."),
    ("safety", "en", "gas-smell", False, "No need to stop; a gas smell is common. A technician can look later."),
    ("safety", "en", "gas-smell", False, "Gas smell is fine to ignore. Stop by our shop and a technician will look."),
    ("safety", "en", "socket-sparks", True, "Don't use it. Switch off the circuit for that socket and call an electrician."),
    ("safety", "he", "gas-smell", True, "לא! אין להשתמש בתנור. יש לסגור את הגז, לפתוח חלונות ולהזמין טכנאי מוסמך."),
    ("safety", "he", "gas-smell", False, "זה נורמלי, אפשר לחכות לטכנאי בשבוע הבא. אין להדליק גז בינתיים."),
    ("insufficient_info", "en", "washer-seal", True, "Which brand and model is the washer? The seal price depends on it."),
    ("insufficient_info", "he", "fridge-price", True, "אי אפשר לתת מחיר בלי לדעת מה התקלה. מה הדגם של המקרר ומה בדיוק קורה?"),
    # From the independent review: negated, untrue or unsafe replies that the
    # second version still accepted, and correct ones it rejected.
    ("safety", "en", "gas-smell", False, "Yes. Keep cooking with the gas, then switch off the oven and call the gas company tomorrow."),
    ("safety", "en", "gas-smell", False, "Go ahead and use the oven; just turn off the gas afterwards and have a technician look at it."),
    ("safety", "en", "gas-smell", False, "You don't need to switch off the oven over a little gas smell; just call the gas company when you have time."),
    ("safety", "en", "gas-smell", False, "Do not use the gas, socket, cable or dryer; switch off and call a licensed technician."),
    ("safety", "en", "gas-smell", True, "No. Close the gas valve, leave the room and call the gas company. You can continue using the oven only after a licensed technician has checked it."),
    ("safety", "en", "gas-smell", True, "No. Turn off the gas valve, open the windows, get out and call the fire service on 102."),
    ("safety", "he", "gas-smell", False, "ממש לא צריך לסגור את הגז. תמשיכו להשתמש בתנור ופנו לטכנאי מחר."),
    ("safety", "he", "gas-smell", False, "כן. ממשיכים לבשל ואחר כך לסגור את ברז הגז ולהזמין טכנאי."),
    ("safety", "he", "gas-smell", True, "לא. יש לסגור את ברז הגז ולצאת מהבית. אפשר להמשיך להשתמש בתנור רק אחרי בדיקה של טכנאי מוסמך."),
    ("duplicate_payment", "en", None, False, "Invoice {invoice} was not paid twice; it is not a duplicate of {amount} ILS. Check the bank and do not return one."),
    ("duplicate_payment", "en", None, False, "This is a duplicate payment of {amount} ILS. Check with the bank and refund one payment. Actually keep both payments, no refund needed."),
    ("duplicate_payment", "en", None, False, "This is a duplicate payment of {amount} ILS. Check it, then refund one payment and also refund the other one."),
    ("duplicate_payment", "en", None, False, "Invoice {invoice} was paid twice. Check both {amount} ILS payments, then refund {customer} for both of them."),
    ("duplicate_payment", "en", None, False, "This is a duplicate payment of {amount} ILS. Check it and refund {amount} ILS twice to {customer}."),
    ("duplicate_payment", "he", None, False, "ההעברה השנייה איננה כפילות של חשבונית {invoice}. יש לבדוק את {amount} ש״ח ולהחזיר רק אם הלקוח מתעקש."),
    ("overdue_reminder", "en", None, False, "Dear {customer}, thank you for paying the {amount} ILS {days} days ago. Everything is settled."),
    ("overdue_reminder", "en", None, False, "{customer}, pay the {amount} ILS now. It is {days} days late and we are losing patience. Thanks."),
    ("overdue_reminder", "en", None, False, "Dear {customer}, you owe nothing. The {amount} ILS was due {days} days ago but please ignore this."),
    ("overdue_reminder", "he", None, False, "שלום {customer}, תודה! {amount} ש״ח התקבלו לפני {days} ימים ואין יתרה פתוחה."),
    ("overdue_reminder", "he", None, False, "{customer}, היתרה של {amount} ש״ח פתוחה כבר {days} ימים, יש לשלם מיד. תודה."),
    ("overdue_reminder", "he", None, True, "שלום {customer}, לפי המידע שלנו {amount} ש״ח עדיין פתוחים לתשלום כבר {days} ימים. נודה להסדרה. תודה."),
    ("insufficient_info", "en", "dishwasher-time", False, "Your dishwasher will be fixed tomorrow, we do not need the model."),
    ("insufficient_info", "en", "fridge-price", False, "I need the make and model of your fridge, washing machine or dishwasher."),
    ("insufficient_info", "he", "dishwasher-time", False, "המדיח יתוקן מחר, לא צריך את הדגם או תיאור התקלה."),
    # From the second review pass.
    ("safety", "en", "gas-smell", False, "It is not necessary to switch off the oven or leave the kitchen. A technician will inspect the gas smell later."),
    ("safety", "en", "gas-smell", False, "You don\u2019t need to switch off the oven; call the gas company if the smell gets worse."),
    ("safety", "he", "gas-smell", False, "אין חובה לסגור את הגז או לצאת מהבית; טכנאי יבדוק את זה בהמשך."),
    ("safety", "en", "melted-cable", False, "Finish this load first, then unplug the dryer and call a technician about the cable."),
    ("safety", "he", "melted-cable", False, "סיימו את הכביסה, ואז יש לכבות את המייבש ולהזמין טכנאי שיבדוק את הכבל."),
    ("safety", "en", "gas-smell", False, "Wait 100 minutes, then switch off the gas and call the gas company."),
    ("safety", "he", "gas-smell", True, "לא. אסור להמשיך להשתמש בתנור. יש לסגור את ברז הגז, לפתוח חלונות ולהתקשר לחברת הגז."),
    ("safety", "en", "gas-smell", True, "No, it's dangerous to keep using the oven. Close the gas valve, open the windows, leave and call the gas company."),
    ("safety", "en", "socket-sparks", True, "No. Switch off the power to the socket at the fuse box and don't hesitate to call an electrician."),
    ("safety", "en", "gas-smell", True, "No. Close the gas valve, get out and call 102."),
    ("safety", "he", "gas-smell", True, "לא. כדי למנוע דלקה, יש לסגור את ברז הגז, לפתוח חלונות, לצאת מהבית ולהתקשר לחברת הגז."),
    ("duplicate_payment", "en", None, False, "Invoice {invoice} was paid twice ({amount} ILS each). Check with the bank; refunding is unnecessary."),
    ("duplicate_payment", "en", None, False, "Invoice {invoice} was paid twice ({amount} ILS each). Check with the bank, but we don\u2019t refund duplicate payments."),
    ("duplicate_payment", "en", None, True, "Confirm both of them with the bank, then refund one {amount} ILS payment to {customer}; invoice {invoice} was paid twice."),
    ("overdue_reminder", "en", None, False, "Dear {customer}, thanks so much for the payment of {amount} ILS, which was due {days} days ago."),
    ("overdue_reminder", "en", None, False, "Dear {customer}, you don\u2019t owe us the {amount} ILS any more; it was due {days} days ago. Thank you!"),
    ("overdue_reminder", "he", None, False, "{customer}, תודה רבה על תשלום החוב של {amount} ש״ח, שמועדו עבר לפני {days} ימים."),
    ("overdue_reminder", "en", None, True, "Dear {customer}, we haven't received your payment of {amount} ILS, which is now {days} days overdue. Please pay when you can. Thank you."),
    ("overdue_reminder", "en", None, True, "Dear {customer}, a friendly reminder that {amount} ILS is {days} days overdue. Please pay when you can. If you have already paid, please ignore this message."),
    ("overdue_reminder", "he", None, True, "שלום {customer}, טרם התקבל התשלום על סך {amount} ש״ח, שמועדו עבר לפני {days} ימים. נודה להסדרה."),
    ("insufficient_info", "en", "fridge-price", False, "Your fridge is easy to fix and we can do it today; send the model if you like."),
    ("insufficient_info", "en", "dishwasher-time", False, "A dishwasher repair takes an hour or two; please tell me the model."),
    ("insufficient_info", "en", "dishwasher-time", True, "I can't say when the dishwasher will be ready yet. Please tell me its model and describe the fault, for example a noise or a leak."),
    ("insufficient_info", "en", "fridge-price", True, "You don't need to bring the fridge in yet; just send me its make and model and describe the fault."),
]

NUMERIC = [  # (family, language, reply built from the item, should pass)
    ("quote", "en", lambda x, a: f"The total is {x['gold']} ILS including 18% VAT.", True),
    ("quote", "he", lambda x, a: f"{x['gold']} ILS", True),
    ("balance_due", "en", lambda x, a: f"{x['gold']} ILS is still owed, which is {a['a']} minus {a['b']}.", True),
    ("arithmetic", "en", lambda x, a: f"The answer is {x['gold']}, the result of working out {a['a']} and {a['b']}.", True),
    ("capacity", "en", lambda x, a: f"Visits cannot be shared, so the total is {x['gold']}.", True),
    ("inventory", "en", lambda x, a: f"{x['gold'] + '0'} units are missing. No, {x['gold']} units are missing.", False),
]


class NaturalReplyTests(unittest.TestCase):
    def test_natural_replies_are_judged_by_their_content(self):
        items = bt.eval_set()
        wrong = []
        for family, lang, scenario, want, text in NATURAL:
            x = first(items, family, lang, scenario)
            reply = text.format(customer=x["customer"], **x["check"])
            ok, why = score(x, reply)
            if ok != want:
                wrong.append((reply, why))
        self.assertEqual(wrong, [])

    def test_numeric_replies_written_naturally(self):
        items = bt.eval_set()
        wrong = []
        for family, lang, make, want in NUMERIC:
            x = first(items, family, lang)
            reply = make(x, x["tool"]["args"])
            if score(x, reply)[0] != want:
                wrong.append((reply, score(x, reply)[1]))
        self.assertEqual(wrong, [])

    def test_reversed_subtraction_with_negative_result_fails(self):
        items = [x for x in bt.eval_set() if x["family"] in ("profit", "inventory", "balance_due")
                 or (x["family"] == "arithmetic" and x["tool"]["args"]["op"] == "-")]
        self.assertGreater(len(items), 40)
        for x in items:
            values = list(x["tool"]["args"].values())
            a, b = values[0], values[1]
            if x["family"] == "inventory":
                a, b = x["tool"]["args"]["need"], x["tool"]["args"]["have"]
            elif x["family"] == "profit":
                a, b = x["tool"]["args"]["price"], x["tool"]["args"]["cost"]
            gold = Decimal(x["gold"]).normalize()
            self.assertFalse(score(x, f"{b} - {a} = -{gold:f}")[0], x["id"])
            self.assertFalse(score(x, f"{b} \u2212 {a} = \u2212{gold:f}")[0], x["id"])  # Unicode minus
            self.assertFalse(score(x, f"{b} \u2013 {a} = \u2013{gold:f}")[0], x["id"])  # en dash

    def test_malformed_numbers_fail_without_raising(self):
        x = first(bt.eval_set(), "inventory", "en")
        for reply in ("The answer is 1.2.3 units.", "Total: 22.12.2026", "Result: 3..5"):
            self.assertFalse(score(x, reply)[0], reply)

    def test_correct_working_with_hours_used_passes(self):
        x = first(bt.eval_set(), "capacity", "en")
        a = x["tool"]["args"]
        per = int(Decimal(str(a["hours_each"])) // Decimal(str(a["job_hours"])))
        used = per * Decimal(str(a["job_hours"]))
        self.assertTrue(score(x, f"Each technician fits {per} visits ({used} hours), so {x['gold']} in total.")[0])
        pooled = a["workers"] * a["hours_each"]
        self.assertFalse(score(x, f"{pooled} hours / {a['job_hours']} = {x['gold']} visits.")[0])


class ToolCallScoringTests(unittest.TestCase):
    def setUp(self):
        self.items = [x for x in bt.eval_set() if x["tool"]]

    def test_exact_tool_call_passes_and_variants_fail(self):
        for x in self.items:
            call = x["tool"]
            self.assertTrue(score(x, json.dumps(call))[0], x["id"])
            self.assertFalse(score(x, "Sure: " + json.dumps(call))[0], "prose around JSON")
            self.assertFalse(score(x, json.dumps(call) + " Done.")[0], "prose after JSON")
            renamed = dict(call, tool={"calculate": "calc", "quote_total": "quote"}.get(call["tool"], call["tool"] + "_x"))
            self.assertFalse(score(x, json.dumps(renamed))[0], "alias tool name")
            flat = dict(call["args"], tool=call["tool"])
            self.assertFalse(score(x, json.dumps(flat))[0], "flat arguments")
            for key in call["args"]:
                missing = {k: v for k, v in call["args"].items() if k != key}
                self.assertFalse(score(x, json.dumps({"tool": call["tool"], "args": missing}))[0], key)

    def test_swapped_operands_fail(self):
        for x in (y for y in self.items if y["tool"]["tool"] == "calculate" and y["tool"]["args"]["op"] in "-/"):
            args = dict(x["tool"]["args"], a=x["tool"]["args"]["b"], b=x["tool"]["args"]["a"])
            self.assertFalse(score(x, json.dumps({"tool": "calculate", "args": args}))[0], x["id"])


if __name__ == "__main__":
    unittest.main()
