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
