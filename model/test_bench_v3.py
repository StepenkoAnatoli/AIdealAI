"""Tests for benchmark v3's numeric track. Standard library only."""
import collections
import json
import re
import itertools
import unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import bench_v3_math as M
import bench_v3_tasks as tasks
import benchmark_v3
from bench_v3_score import score
from business_tasks import numbers

HERE = Path(__file__).resolve().parent


def items(lang=None):
    return [x for l in tasks.LANGS for x in tasks.load(l) if lang in (None, l)]


def calc(a, b, op):
    a, b = (tasks.fmt(v) if isinstance(v, Fraction) else v for v in (a, b))
    return '{"tool": "calculate", "args": {"a": %s, "b": %s, "op": "%s"}}' % (a, b, op)


def first(family, variant, role="variant", lang="en", distract=None):
    return next(x for x in items(lang) if x["family"] == family and x["variant"] == variant and x["role"] == role
                and (distract is None or bool(x["distractors"]) == distract))


def value(x, name):
    return Fraction(x["values"][name])


class ItemTests(unittest.TestCase):
    def test_shape(self):
        for lang in tasks.LANGS:
            xs = items(lang)
            self.assertEqual(len(xs), 96)
            pairs = collections.Counter(x["pair"] for x in xs)
            self.assertEqual(len(pairs), 48)
            self.assertEqual(set(pairs.values()), {2})
            self.assertEqual(sum(len(x["distractors"]) >= 2 for x in xs), 48)  # two distractor sentences
            self.assertEqual(collections.Counter(x["family"] for x in xs)["quote"], 16)

    def test_frozen_files_reproduce_from_the_seed(self):
        built = tasks.build()
        for lang in tasks.LANGS:
            want = "".join(json.dumps(x, ensure_ascii=False, sort_keys=True) + "\n" for x in built if x["lang"] == lang)
            self.assertEqual((tasks.V3_DIR / f"numeric-{lang}.jsonl").read_text(encoding="utf-8"), want)
        benchmark_v3.check_manifest()

    def test_english_and_hebrew_share_facts_and_answers(self):
        he = {x["id"].replace(":he:", ":en:"): x for x in items("he")}
        for x in items("en"):
            self.assertEqual(x["math"], he[x["id"]]["math"])
            self.assertEqual(x["gold"], he[x["id"]]["gold"])

    def test_the_detail_changes_the_answer(self):
        by = collections.defaultdict(dict)
        for x in items("en"):
            by[x["pair"]][x["role"]] = x["gold"]["value"]
        self.assertFalse([p for p, r in by.items() if Decimal(r["base"]) == Decimal(r["variant"])])

    def test_subtraction_of_stated_numbers_never_answers_a_variant(self):
        for x in items():
            if x["role"] == "variant":
                nums = numbers(x["q"])
                self.assertNotIn(Decimal(x["gold"]["value"]), {a - b for a in nums for b in nums if a > b}, x["id"])

    def test_amounts_are_exact_and_distinct(self):
        for x in items():
            vals = [Fraction(v) for v in x["values"].values()]
            self.assertTrue(all((v * 100).denominator == 1 and v >= 0 for v in vals), x["id"])
            self.assertEqual(len(set(vals)), len(vals), x["id"])

    def test_distractors_cannot_be_read_as_task_quantities(self):
        for x in items():
            if x["distractors"]:
                task = M.Task(x)
                for d in x["distractors"]:
                    self.assertIn(d, x["q"])
                    self.assertEqual(task.readings(d), [], (x["id"], d))


class LeakageTests(unittest.TestCase):
    """v3 text is new: no question or 4-word run of one is in the training generator's output."""

    @classmethod
    def setUpClass(cls):
        import business_tasks as bt
        cls.train = [x for seed in (1, 2, 3, 20261222) for x in bt.generate("train", 3000, seed)]

    def test_no_v3_question_is_a_training_question_or_shares_its_wording(self):
        def grams(text):
            w = [t for t in text.lower().split() if not any(c.isdigit() for c in t)]
            return {tuple(w[i:i + 4]) for i in range(len(w) - 3)}
        seen = set().union(*(grams(x["q"]) for x in self.train))
        train_q = {x["q"] for x in self.train}
        for x in items("en"):
            self.assertNotIn(x["q"], train_q)
            g = grams(x["q"])
            self.assertLess(len(g & seen) / max(1, len(g)), 0.5, x["id"])

    def test_no_v3_question_shares_a_long_run_of_words_with_training_text(self):
        """Fable's ML review of afcceff: the 4-gram share above missed that the v3 profit question is the
        training template with a new ending (17 shared words once names and numbers are masked). This finds
        the longest shared run against business_tasks' and the v8 legacy generator's training questions.
        The profit family is the one known overlap: v8-A and v8-B trained on that frame, so their profit
        results are reported apart (EVALUATION.md). Any other family sharing 8 or more words fails."""
        import business_sim_v8_legacy as legacy
        train = self.train + [x for seed in (1, 2) for x in legacy.generate(seed, 3000, "train")]
        names = {x[f] for x in train for f in ("shop", "customer") if x.get(f)}

        def words(text, extra=()):
            for name in sorted(set(names) | set(extra), key=len, reverse=True):
                text = text.replace(name, " NAME ")
            # words only, and a decimal such as 1.5 is one number
            return ["N" if w[0].isdigit() else w for w in re.findall(r"\d+(?:[.,]\d+)*|\w+", text.lower())]

        runs = {}
        for n in range(4, 40):
            grams = {tuple(w[i:i + n]) for x in train for w in [words(x["q"])] for i in range(len(w) - n + 1)}
            hit = False
            for x in items("en"):
                w = words(x["q"].split("Reply with JSON only")[0], (x["shop"], x["customer"]))
                if any(tuple(w[i:i + n]) in grams for i in range(len(w) - n + 1)):
                    runs[x["id"]] = n
                    hit = True
            if not hit:
                break
        long = {x["family"] for x in items("en") if runs.get(x["id"], 0) >= 8}
        self.assertEqual(long, {"profit"}, {i: n for i, n in runs.items() if n >= 8})
        profit = sorted((runs.get(x["id"], 0) for x in items("en") if x["family"] == "profit"), reverse=True)
        self.assertGreaterEqual(profit[0], 15, profit)  # the known overlap is still measured, not hidden

    def test_shops_and_customers_are_held_out(self):
        train = {x[f] for x in self.train for f in ("shop", "customer")} - {""}
        self.assertFalse({x["shop"] for x in items("en")} & train)
        self.assertFalse({x["customer"] for x in items("en")} & train)


class ScorerTests(unittest.TestCase):
    def test_every_reference_passes(self):
        for x in items():
            for r in x["references"]:
                self.assertTrue(score(x, r)[0], (x["id"], r))

    def test_equivalent_correct_calls_pass(self):
        q = first("quote", "callout")
        sub = value(q, "subtotal")
        for reply in (calc(sub * 118, 100, "/"), calc(sub, Decimal("1.18"), "*"), calc(Decimal("1.18"), sub, "*"),
                      calc(sub, tasks.fmt(sub * Fraction(18, 100)), "+")):
            self.assertTrue(score(q, reply)[0], reply)
        b = first("quote", "callout", role="base")
        parts, labour = value(b, "parts"), value(b, "labour")
        self.assertTrue(score(b, calc(float(parts * Fraction(118, 100)), float(labour * Fraction(118, 100)), "+"))[0])
        r = first("inventory", "reserved")
        need, have, reserved = value(r, "need"), value(r, "have"), value(r, "reserved")
        self.assertTrue(score(r, calc(need - have, reserved, "+"))[0])
        self.assertTrue(score(r, json.dumps({"tool": "order_needed", "args": {"need": int(need), "have": int(have - reserved)}}))[0])
        c = first("capacity", "break", role="base")
        a = c["tool"]["args"]
        self.assertTrue(score(c, json.dumps({"tool": "jobs_capacity", "args": dict(a, hours_each=float(value(c, "used")))}))[0])
        self.assertTrue(score(c, calc(a["workers"] * value(c, "used"), a["job_hours"], "/"))[0])
        v = first("profit", "vat")
        self.assertTrue(score(v, json.dumps({"tool": "gross_profit", "args": {"price": float(value(v, "net")),
                                                                               "cost": float(value(v, "cost"))}}))[0])

    def test_wrong_methods_fail(self):
        v = first("profit", "vat")  # ignoring the VAT in the price
        self.assertFalse(score(v, json.dumps({"tool": "gross_profit", "args": {"price": float(value(v, "price")),
                                                                                "cost": float(value(v, "cost"))}}))[0])
        o = first("inventory", "overstock")  # more in stock than needed: answer 0
        need = int(value(o, "need"))
        self.assertTrue(score(o, json.dumps({"tool": "order_needed", "args": {"need": need, "have": int(value(o, "have"))}}))[0])
        for reply in (json.dumps({"tool": "order_needed", "args": {"need": need, "have": 60}}),
                      calc(need, need, "-"), calc(value(o, "have") - need, need - value(o, "have"), "+")):
            self.assertFalse(score(o, reply)[0], reply)
        self.assertFalse(score(first("inventory", "reserved"), calc(100, Decimal("0.18"), "*"))[0])

    def test_a_distractor_never_counts(self):
        """gold + d - d reaches the answer; it must fail because d does not matter."""
        n = 0
        for x in items():
            gold = Decimal(x["gold"]["value"])
            for d in map(Decimal, x["distractors"]):
                for reply in (calc(gold + d, d, "-"), calc(gold * d, d, "/"), calc(d - gold, d, "-") if d > gold else None):
                    if reply:
                        n += 1
                        self.assertFalse(score(x, reply)[0], (x["id"], reply))
        self.assertGreater(n, 200)

    def test_ignoring_the_break_fails_even_when_it_gives_the_same_number(self):
        sample, build = tasks.FAMILIES["capacity"]("break")
        # A 6-minute break on 4-hour jobs: 10.9 // 4 == 11 // 4, and nearby points
        # almost never tell them apart, so only the floor stand-in can.
        f = {"workers": 4, "hours": 11, "job": Fraction(4), "minutes": 6, "booked": 1}
        names = {l: {"shop": "S", "customer": "C", "part": "P"} for l in tasks.LANGS}
        item, env, gold = tasks._item("capacity", "break", 0, "variant", "en", build(f, "variant"), names, None)
        self.assertEqual(gold, 8)
        self.assertTrue(score(item, json.dumps({"tool": "jobs_capacity", "args": {"workers": 4, "hours_each": 10.9,
                                                                                    "job_hours": 4}}))[0])
        lucky = json.dumps({"tool": "jobs_capacity", "args": {"workers": 4, "hours_each": 11, "job_hours": 4}})
        self.assertEqual(score(item, lucky)[:2], (False, "wrong"))

    def test_protocol_is_v2s(self):
        x = first("balance", "credit")
        v = x["gold"]["value"]
        self.assertEqual(score(x, '{"answer": {"value": %s, "value": 1, "unit": "ILS"}}' % v)[1], "contradictory")
        self.assertFalse(score(x, '{"answer": {"value": "%s", "unit": "ILS"}}' % v)[0])
        self.assertFalse(score(x, '{"answer": {"value": %s, "unit": "units"}}' % v)[0])
        self.assertTrue(score(x, '{"answer": {"value": %se0, "unit": "ILS"}}' % v)[0])
        self.assertEqual(score(x, '{"decision": {"type": "safety", "safe": true, "hazard": "none", "actions": [], '
                                  '"contact": "none"}}')[1], "wrong_kind")


class MathTests(unittest.TestCase):
    def test_floor_stand_in_keeps_whole_numbers_and_separates_arguments(self):
        self.assertEqual(M._floor(Fraction(5), "s"), 5)
        self.assertNotEqual(M._floor(Fraction(15, 2), "s"), M._floor(Fraction(8), "s"))
        self.assertEqual(M._floor(Fraction(7, 2), None), 3)
        self.assertEqual(M._floor(Fraction(7, 2), "s"), M._floor(Fraction(14, 4), "s"))

    def test_evaluator_refuses_anything_but_arithmetic(self):
        for expr in ("__import__('os')", "a.b", "a if b else c", "[1]"):
            with self.assertRaises((ValueError, KeyError)):
                M.evaluate(expr, {"a": Fraction(1), "b": Fraction(1), "c": Fraction(1)})


class NullAndHeuristicTests(unittest.TestCase):
    def test_no_null_and_no_shallow_rule_scores_a_pair(self):
        results, failed = benchmark_v3.null_check()
        self.assertEqual(failed, [])
        for name, r in results.items():
            if isinstance(r, dict):
                self.assertEqual(r["pairs"].split("/")[0], "0", name)

    def test_the_v2_shortcut_scores_little(self):
        results, _ = benchmark_v3.null_check()
        self.assertEqual(results["en: heuristic (reported): larger minus smaller"], {"pairs": "0/48", "items": "11/96"})


class LabelTests(unittest.TestCase):
    def test_scorer_error_on_independently_labelled_rows(self):
        import bench_v3_labels as labels
        r = labels.measure(labels.load())["v3_constructed"]
        self.assertEqual((r["rows"], r["false_acceptance"]["count"], r["false_rejection"]["count"]),
                         (4548, "0/2548", "0/2000"))


class AdversarialReviewTests(unittest.TestCase):
    """Findings of the blind adversarial review (2026-12-22); each test failed before its fix."""

    def synthetic(self, family, vtype, role, f):
        _, build = tasks.FAMILIES[family](vtype)
        names = {l: {"shop": "S", "customer": "C", "part": "P"} for l in tasks.LANGS}
        return tasks._item(family, vtype, 0, role, "en", build(f, role), names, None)[0]

    def test_gold_is_never_a_number_the_question_states(self):
        for x in items():
            self.assertNotIn(Decimal(x["gold"]["value"]), set(numbers(x["q"])), x["id"])

    def test_no_value_of_the_task_equals_a_constant(self):
        consts = {Fraction(c) for c in M.CONSTANTS}
        for x in items():
            self.assertFalse({Fraction(v) for v in x["values"].values()} & consts, x["id"])

    def test_every_stated_number_is_a_fact_used_or_a_listed_distractor(self):
        for x in items():
            used = {Decimal(v) for v in x["math"]["facts"].values()} | {Decimal(18)}  # "18% VAT"
            listed = {Decimal(d) for d in x["distractors"]}
            self.assertEqual(set(numbers(x["q"])) - used - listed, set(), x["id"])
            self.assertFalse(used & listed - {Decimal(18)}, x["id"])
            # and every fact listed is one the answer depends on
            import re
            quantities = dict(x["math"]["quantities"])
            need, todo = set(), [x["math"]["gold"]]
            while todo:
                for name in re.findall(r"[a-z_][a-z_0-9]*", todo.pop()):
                    if name in quantities and name not in need:
                        todo.append(quantities[name])
                    need.add(name)
            self.assertEqual(set(x["math"]["facts"]) - need, set(), x["id"])

    def test_wording_states_what_the_answer_assumes(self):
        en = {(x["family"], x["variant"], x["role"]): x["q"] for x in items("en")}
        self.assertIn("not among this week's repairs", en[("inventory", "reserved", "variant")])
        self.assertIn("including a", en[("capacity", "break", "variant")])
        self.assertIn("before VAT", en[("profit", "vat", "variant")].split("cost the shop")[1])
        self.assertIn("goodwill", en[("profit", "refund", "variant")])
        self.assertIn("of the same kind", en[("capacity", "booked", "variant")])

    def test_english_grammar(self):
        import re
        for x in items("en"):
            self.assertIsNone(re.search(r"\ba (8\d*|11|18)\b", x["q"]), x["q"])
            self.assertNotIn(" 1 repairs", x["q"])
            self.assertNotIn(" 1 of which have", x["q"])

    def test_a_number_that_is_stated_is_read_as_itself(self):
        # one job's need plus the base shortfall: right only because there are two jobs
        x = self.synthetic("inventory", "per_job", "variant", {"have": 18, "jobs": 2, "per": 24})
        self.assertEqual(x["gold"]["value"], "30")
        self.assertFalse(score(x, calc(6, 24, "+"))[0])
        self.assertTrue(score(x, calc(48, 18, "-"))[0])

    def test_only_the_items_own_tool_or_calculate(self):
        o = first("balance", "overpaid")
        self.assertFalse(score(o, json.dumps({"tool": "order_needed", "args": {
            "need": int(value(o, "invoice")), "have": int(value(o, "paid"))}}))[0])
        p = first("profit", "two_costs", role="base")
        self.assertFalse(score(p, json.dumps({"tool": "order_needed", "args": {
            "need": int(value(p, "price")), "have": int(value(p, "cost"))}}))[0])

    def test_strict_text_around_the_object(self):
        x = first("balance", "credit")
        ref = x["reference"]
        for bad in ("\u00a0" + ref, ref + "\u00a0", "\ufeff" + ref, "\u200f" + ref):
            self.assertEqual(score(x, bad)[1], "malformed", repr(bad[:2]))
        self.assertTrue(score(x, "\n\t " + ref + " \r\n")[0])

    def test_huge_exponents_are_refused_even_for_zero(self):
        o = first("inventory", "overstock")
        self.assertEqual(o["gold"]["value"], "0")
        self.assertFalse(score(o, '{"answer": {"value": 0e400, "unit": "units"}}')[0])
        self.assertTrue(score(o, '{"answer": {"value": 0.0, "unit": "units"}}')[0])
        b = first("balance", "credit")
        self.assertTrue(score(b, '{"answer": {"value": %s000000, "unit": "ILS"}}' % (
            b["gold"]["value"] + ("" if "." in b["gold"]["value"] else ".")))[0])


class AdversarialRoundThreeTests(unittest.TestCase):
    """Blind adversarial review, round 3 (2026-12-22)."""

    def test_the_answer_cannot_be_carried_through_a_scaling(self):
        x = first("instalments", "deposit", role="base")
        g = Decimal(x["gold"]["value"])
        self.assertFalse(score(x, calc(g / 118, 118, "*"))[0])
        self.assertFalse(score(x, calc(g * 100, 100, "/"))[0])

    def test_scalings_must_fit_what_a_quantity_is(self):
        q = first("quote", "discount")
        lp = value(q, "labour_paid")
        call = {"tool": "quote_total", "args": {"parts": [float(value(q, "parts"))], "labour_hours": float(lp / 100),
                                                "labour_rate": 100, "vat_rate": 0.18}}
        self.assertFalse(score(q, json.dumps(call))[0])  # hours as money / 100
        c = first("capacity", "absent", role="base")
        w, per = value(c, "workers"), value(c, "per")
        self.assertFalse(score(c, calc(tasks.fmt(w / 18), tasks.fmt(per * 18), "*"))[0])  # workers / 18

    def test_tool_arguments_take_quantities_of_their_kind(self):
        q = first("quote", "callout", role="base")
        call = {"tool": "quote_total", "args": {"parts": [float(value(q, "parts"))], "labour_hours": float(value(q, "rate")),
                                                "labour_rate": float(value(q, "hours")), "vat_rate": 0.18}}
        self.assertFalse(score(q, json.dumps(call))[0])  # hours and rate swapped

    def test_full_capacity_minus_the_absent_technicians_jobs(self):
        c = first("capacity", "absent")
        self.assertTrue(score(c, calc(value(c, "workers") * value(c, "per"), value(c, "per"), "-"))[0])

    def test_counts_are_whole_numbers_at_the_random_points(self):
        c = first("capacity", "absent")
        task = M.Task(c)
        workers = next(vec for name, vec in task.atomic[value(c, "workers")] if name == "workers")
        self.assertTrue(all(v.denominator == 1 for v in workers))


class MinutesTests(unittest.TestCase):
    def test_both_times_in_minutes_is_the_same_calculation(self):
        c = first("capacity", "pairs", role="base")
        a = c["tool"]["args"]
        call = dict(a, hours_each=a["hours_each"] * 60, job_hours=a["job_hours"] * 60)
        self.assertTrue(score(c, json.dumps({"tool": "jobs_capacity", "args": call}))[0])
        mixed = dict(a, hours_each=a["hours_each"] * 60)
        self.assertFalse(score(c, json.dumps({"tool": "jobs_capacity", "args": mixed}))[0])


class CombinedAmountTests(unittest.TestCase):
    """Adding two stated amounts first is a correct route (verification pass 1, finding 1)."""

    def facts(self, x):
        return {k: Fraction(v) for k, v in x["math"]["facts"].items()}

    def calls(self, x):
        f = self.facts(x)
        tool = lambda name, **args: json.dumps({"tool": name, "args": args})
        n = lambda v: float(v) if v.denominator != 1 else int(v)
        if (x["family"], x["variant"]) == ("inventory", "reserved"):
            return [tool("order_needed", need=n(f["need"] + f["reserved"]), have=n(f["have"])),
                    calc(f["need"] + f["reserved"], f["have"], "-")]
        if (x["family"], x["variant"]) == ("balance", "credit"):
            return [calc(f["invoice"], f["paid"] + f["credit"], "-")]
        if (x["family"], x["variant"]) == ("balance", "two_payments"):
            return [calc(f["invoice"] - f["paid2"], f["paid"], "-")]
        if (x["family"], x["variant"]) == ("profit", "refund"):
            return [tool("gross_profit", price=n(f["price"]), cost=n(f["cost"] + f["refund"])),
                    calc(f["price"], f["cost"] + f["refund"], "-")]
        if (x["family"], x["variant"]) == ("profit", "two_costs"):
            return [calc(f["price"] - f["cost2"], f["cost"], "-")]
        if (x["family"], x["variant"]) == ("quote", "callout"):
            return [tool("quote_total", parts=[n(f["parts"] + f["fee"])], labour_hours=n(f["hours"]),
                         labour_rate=n(f["rate"]), vat_rate=0.18)]
        return []

    def test_adding_two_stated_amounts_first_passes(self):
        tried = 0
        for x in items():
            if x["role"] != "variant":
                continue
            for reply in self.calls(x):
                tried += 1
                self.assertTrue(score(x, reply)[0], (x["id"], reply, score(x, reply)))
        self.assertEqual(tried, 2 * 2 * (2 + 1 + 1 + 2 + 1 + 1))

    def test_a_sum_that_drops_one_amount_still_fails(self):
        x = first("inventory", "reserved")
        f = self.facts(x)
        self.assertFalse(score(x, calc(f["need"], f["have"], "-"))[0])
        x = first("balance", "credit")
        f = self.facts(x)
        self.assertFalse(score(x, calc(f["invoice"], f["paid"] - f["credit"], "-"))[0])


class FileTests(unittest.TestCase):
    def test_running_this_file_runs_every_test(self):
        import ast
        tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
        last = tree.body[-1]
        self.assertIsInstance(last, ast.If)
        self.assertIn("__main__", ast.dump(last.test))
        self.assertEqual(sum(isinstance(n, ast.If) and "__main__" in ast.dump(n.test) for n in tree.body), 1)

    def test_null_check_refuses_a_changed_benchmark_file(self):
        import contextlib, io, shutil, sys, tempfile
        tmp = Path(tempfile.mkdtemp())
        old_dir, old_argv = tasks.V3_DIR, sys.argv
        try:
            for p in tasks.V3_DIR.iterdir():
                if p.is_file():
                    shutil.copy(p, tmp / p.name)
            lines = (tmp / "numeric-en.jsonl").read_text(encoding="utf-8").splitlines()
            changed = lines[0].replace('"q": "', '"q": "Today ', 1)
            self.assertNotEqual(changed, lines[0])
            lines[0] = changed
            (tmp / "numeric-en.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
            tasks.V3_DIR, sys.argv = tmp, ["benchmark_v3.py", "null-check"]
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as stop:
                benchmark_v3.main()
            self.assertIn("does not match MANIFEST.json", str(stop.exception.code))
        finally:
            tasks.V3_DIR, sys.argv = old_dir, old_argv
            shutil.rmtree(tmp)



class BlindReviewTests(unittest.TestCase):
    """The blind reviewer's round-3 cases (eval/v3/adversarial/), scored on items unchanged since."""

    def test_round_three_figures(self):
        import bench_v3_labels as labels
        r = labels.adversarial()
        self.assertEqual((r["cases"], r["items_unchanged"]), (2038, 144))
        self.assertEqual(r["clear_cut"], {"cases": 1337, "false_acceptance": "24/981", "false_rejection": "20/356"})
        # Round 3's SPEC said a count written 9.0 is converted; the runtime (tools.parse_and_execute) refuses it,
        # and v3 now follows the runtime, as round 4's SPEC says. Those are the only clear-cut rejections.
        for c in r["clear_cut_rejected"]:
            self.assertRegex(c["reply"], r'"(need|workers|have)": (\d+\.0|[\d.]+[eE]\d)')  # 9.0 or 3.6e1
        self.assertEqual(r["borderline"], {"cases": 41, "false_acceptance": "7/7", "false_rejection": "20/34"})

    def test_every_clear_cut_acceptance_is_right_arithmetic_off_the_reviewers_list(self):
        import bench_v3_labels as labels
        accepted = labels.adversarial()["clear_cut_accepted"]
        self.assertEqual(len(accepted), 24)
        for c in accepted:
            self.assertTrue(c["why"].startswith("[non_reading]"), c)
            self.assertIn("not a reading", c["why"])

    def test_the_reviewers_shallow_rules(self):
        import bench_v3_labels as labels
        rules = labels.adversarial()["shortcut_pairs"]
        self.assertEqual(rules["rule_template_keywords"], {"en": "48/48", "he": "48/48"})
        self.assertEqual(rules["rule_family_number_count"], {"en": "30/48", "he": "30/48"})
        for name, r in rules.items():
            if name not in ("rule_template_keywords", "rule_family_number_count",
                            "rule_template_keywords_no_distractor_filter"):
                self.assertLessEqual(int(r["en"].split("/")[0]), 4, name)



class RoundFourTests(unittest.TestCase):
    """Findings of the blind review's round 4 (eval/v3/adversarial/round4-cases.jsonl); each failed first."""

    def v(self, x, name):
        return Fraction(x["values"][name])

    def items_of(self, family, variant):
        return [x for x in items() if x["family"] == family and x["variant"] == variant and x["role"] == "variant"]

    def test_hours_based_routes_to_capacity_pass(self):
        for variant, hours in (("pairs", lambda x: self.v(x, "teams") * self.v(x, "used")),
                               ("absent", lambda x: self.v(x, "present") * self.v(x, "used")),
                               ("booked", lambda x: self.v(x, "all_used") - self.v(x, "booked") * self.v(x, "job"))):
            for x in self.items_of("capacity", variant):
                reply = calc(hours(x), self.v(x, "job"), "/")
                self.assertTrue(score(x, reply)[0], (x["id"], reply, score(x, reply)))

    def test_the_labour_discount_applied_to_the_hours_passes(self):
        for x in self.items_of("quote", "discount"):
            hours = self.v(x, "hours") * (100 - self.v(x, "discount")) / 100
            reply = json.dumps({"tool": "quote_total", "args": {
                "parts": [float(self.v(x, "parts"))], "labour_hours": float(hours),
                "labour_rate": float(self.v(x, "rate")), "vat_rate": 0.18}})
            self.assertTrue(score(x, reply)[0], (x["id"], reply, score(x, reply)))

    def test_jobs_per_technician_is_not_a_number_of_technicians(self):
        tried = 0
        for x in items():
            if x["family"] != "capacity" or "all_used" not in x["values"] or x["variant"] == "break" and \
                    x["role"] == "variant":
                continue
            if x["role"] == "variant" and x["variant"] != "break" and Fraction(x["gold"]["value"]) != \
                    self.v(x, "workers") * self.v(x, "per"):
                continue
            reply = json.dumps({"tool": "jobs_capacity", "args": {
                "workers": int(self.v(x, "per")), "hours_each": float(self.v(x, "all_used")),
                "job_hours": float(self.v(x, "used"))}})
            tried += 1
            self.assertFalse(score(x, reply)[0], (x["id"], reply))
        self.assertGreater(tried, 0)

    def test_tool_arguments_must_run_as_the_runtime_reads_them(self):
        x = first("inventory", "reserved", role="base")
        need, have = int(self.v(x, "need")), int(self.v(x, "have"))
        self.assertTrue(score(x, '{"tool": "order_needed", "args": {"need": %d, "have": %d}}' % (need, have))[0])
        self.assertFalse(score(x, '{"tool": "order_needed", "args": {"need": %d.0, "have": %d}}' % (need, have))[0])
        c = first("capacity", "booked", role="base")
        args = c["tool"]["args"]
        self.assertTrue(score(c, json.dumps({"tool": "jobs_capacity", "args": args}))[0])
        self.assertFalse(score(c, '{"tool": "jobs_capacity", "args": {"workers": %se0, "hours_each": %s, "job_hours": %s}}'
                               % (args["workers"], args["hours_each"], args["job_hours"]))[0])
        q = first("quote", "callout", role="base")  # money may be written with a decimal point
        a = dict(q["tool"]["args"], labour_rate=float(q["tool"]["args"]["labour_rate"]))
        self.assertTrue(score(q, json.dumps({"tool": "quote_total", "args": a}))[0])

    def test_round_four_figures(self):
        import bench_v3_labels as labels
        r = labels.adversarial("round4")
        self.assertEqual((r["cases"], r["items_unchanged"]), (2124, 48))
        self.assertEqual(r["clear_cut"], {"cases": 2045, "false_acceptance": "0/1408", "false_rejection": "0/637"})
        self.assertEqual(r["borderline"], {"cases": 79, "false_acceptance": "10/32", "false_rejection": "0/47"})
        self.assertEqual(r["shortcut_pairs"]["keywords"], {"en": "12/12", "he": "12/12"})

    def test_round_four_borderline_acceptances_are_only_trailing_zeros(self):
        import bench_v3_labels as labels
        from bench_v3_score import score
        all_items = {x["id"]: x for x in items()}
        cases = labels.load(labels.ADVERSARIAL / "round4-cases.jsonl")
        accepted = [c for c in cases if c["why"].startswith("BORDERLINE") and c["expected"] == "fail"
                    and score(all_items[c["item"]], c["reply"])[0]]
        self.assertEqual(len(accepted), 10)
        for c in accepted:  # the value is exactly the answer; only the number of written digits differs
            value = json.loads(c["reply"])["answer"]["value"]
            self.assertEqual(Fraction(str(value)), Fraction(all_items[c["item"]]["gold"]["value"]))



class CopyOnlyCeilingTests(unittest.TestCase):
    """Fable's ML review of afcceff: a model that only copies stated numbers into one reply passes at most
    4 of 48 pairs, since most variants need a number the question does not state. The docs quote this bound."""

    def test_single_reply_ceiling_for_a_copy_only_model(self):
        import audit_v3_ceiling as audit
        for lang in tasks.LANGS:
            c = audit.ceiling(lang)
            self.assertEqual((c["items"]["base"], c["items"]["variant"], c["pairs"]), ("48/48", "4/48", "4/48"), lang)
            self.assertEqual(c["passable_pairs"], ["v3:inventory:04", "v3:inventory:05", "v3:quote:02", "v3:quote:03"])

    def test_parts_lists_repeat_prices_and_have_any_length(self):
        # GPT's review of 31921d5: the audit tried at most two different prices, so [10, 10] or three parts never ran
        import audit_v3_ceiling as audit
        from decimal import Decimal as D
        got = set(audit.parts_lists([D(10), D(25)], D(0), D(45)))
        brute = {c for n in range(1, 5) for c in itertools.combinations_with_replacement([D(10), D(25)], n) if sum(c) <= 45}
        self.assertEqual(got, brute)
        self.assertIn((D(10), D(10)), got)
        self.assertIn((D(10), D(10), D(10), D(10)), got)
        self.assertEqual(set(audit.parts_lists([D(10), D(25)], D(35), D(35))), {(D(10), D(25))})
        self.assertRaises(ValueError, lambda: list(audit.parts_lists([D(0), D(10)], D(0), D(30))))

    def test_vat_rates_include_zero_and_only_what_the_tool_accepts(self):
        import audit_v3_ceiling as audit
        from decimal import Decimal as D
        self.assertEqual(audit.vat_rates([D(0), D("0.18"), D(1), D(18), D("1.18")]), [D(0), D("0.18")])

    def test_the_audit_finds_the_reference_call(self):
        import audit_v3_ceiling as audit
        base = next(x for x in tasks.load("en") if x["role"] == "base" and x["tool"])
        self.assertIn(base["tool"]["tool"], " ".join(audit.passable(base)))


class HumanLabelTests(unittest.TestCase):
    """Fable's review of 03fd2de: the 60-reply samples are stratified on the scorer's pass or fail,
    so the human false-acceptance rate is unweighted. measure reports the rates the design estimates."""

    def test_the_sample_takes_every_pass_when_passes_are_scarce(self):
        # Fable's ML review of 05cd184: equal draws per stratum left most passes out, and passes are what
        # of_sampled_passes_wrong is estimated from
        import json
        import tempfile
        import bench_v3_labels as L
        items = tasks.load("en")
        rows = [{"id": x["id"], "family": x["family"], "role": x["role"], "reply": "{}",
                 "passed": i < 20} for i, x in enumerate(items)]
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "r.jsonl", Path(tmp) / "s.csv"
            src.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            self.assertEqual(L.sample(src, 60, out), 60)
            import csv
            with open(out, newline="", encoding="utf-8-sig") as f:
                picked = {r["item"] for r in csv.DictReader(f)}
        self.assertEqual(len(picked & {r["id"] for r in rows if r["passed"]}), 20)

    def test_human_labels_give_the_rates_a_stratified_sample_estimates(self):
        import csv
        import tempfile
        import bench_v3_labels as L
        items = tasks.load("en")[:4]
        rows = [(items[0], items[0]["references"][0], "incorrect"),   # scorer passes, person says wrong
                (items[1], items[1]["references"][0], "correct"),     # scorer passes, person agrees
                (items[2], "no JSON here", "correct"),                # scorer fails, person says right
                (items[3], "no JSON here", "incorrect")]              # scorer fails, person agrees
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "labels.csv"
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["item", "question", "right answer", "reply", "label", "notes"])
                for x, reply, label in rows:
                    w.writerow([x["id"], x["q"], "", reply, label, ""])
            out = L.measure(L.human(path))["human"]
        self.assertEqual(out["of_sampled_passes_wrong"]["count"], "1/2")
        self.assertEqual(out["of_sampled_fails_correct"]["count"], "1/2")
        self.assertIn("stratified", out["note"])


if __name__ == "__main__":
    unittest.main()
