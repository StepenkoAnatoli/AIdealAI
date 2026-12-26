"""Regression tests for the business task generator (PR #19 repair, 2026-12-22).

Each test pins a problem confirmed in model/business_sim.py at 2907ede:
evaluation questions that repeat training questions, Hebrew rows that were
English, a wrong scheduling formula, unbalanced families and unrecorded
provenance. The tests read item text where they can, so they also run against
an adapter of the old generator and fail there.
"""
import collections
import re
import unittest
from decimal import Decimal

import business_tasks as bt
from tools import execute

HEBREW = re.compile(r"[\u0590-\u05FF]")
LETTER = re.compile(r"[A-Za-z\u0590-\u05FF]")
NUMBER = re.compile(r"\d+(?:\.\d+)?")


def hebrew_share(text):
    letters = LETTER.findall(text)
    return sum(bool(HEBREW.match(c)) for c in letters) / max(1, len(letters))


def strip_names(item, text):
    for name in (item["shop"], item["customer"]):
        if name:
            text = text.replace(name, " ")
    return text


def signature(item, text):
    """The template behind a question: names and numbers removed."""
    text = NUMBER.sub("N", strip_names(item, text))
    return " ".join(re.sub(r"[^\w\s]", " ", text.casefold()).split())


def words(item, text):
    return " ".join(re.sub(r"[^\w\s]", " ", strip_names(item, text).casefold()).split())


class HoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train = [x for seed in (1, 2, 3, 20261222) for x in bt.generate("train", 3000, seed)]
        cls.eval = bt.eval_set()
        cls.heldout = [x for x in cls.eval if x["split"] == "eval"]

    def test_eval_templates_never_appear_in_training(self):
        seen = {signature(x, x["q"]) for x in self.train}
        leaked = [x["q"] for x in self.heldout if signature(x, x["q"]) in seen]
        self.assertEqual(leaked, [], f"{len(leaked)}/{len(self.heldout)} eval templates in training")

    def test_eval_questions_and_answers_differ_from_training_without_names(self):
        seen_q = {words(x, x["q"]) for x in self.train}
        seen_a = {words(x, x["answer"]) for x in self.train}
        self.assertEqual([x["q"] for x in self.heldout if words(x, x["q"]) in seen_q], [])
        self.assertEqual([x["answer"] for x in self.heldout if words(x, x["answer"]) in seen_a
                          and not x["answer"].lstrip().startswith("{")], [])

    def test_eval_question_word_overlap_with_training_is_low(self):
        def grams(item):
            w = signature(item, item["q"]).split()
            return {tuple(w[i:i + 4]) for i in range(len(w) - 3)}
        seen = set().union(*(grams(x) for x in self.train))
        worst = max(len(grams(x) & seen) / max(1, len(grams(x))) for x in self.heldout)
        self.assertLess(worst, 0.5)

    def test_eval_shops_and_customers_are_held_out(self):
        for field in ("shop", "customer"):
            train = {x[field] for x in self.train} - {""}  # arithmetic has no names
            held = {x[field] for x in self.heldout} - {""}
            self.assertFalse(train & held, field)

    def test_eval_holds_out_whole_rules(self):
        train_families = {x["family"] for x in self.train}
        rules = {x["family"] for x in self.heldout} - train_families
        self.assertGreaterEqual(len(rules), 3, "no task family is reserved for evaluation")

    def test_held_out_numbers_differ_from_all_training_data(self):
        """Held-out facts (the numbers in a question) never equal those of a
        training question of the same family, new generator or v8 data."""
        import business_sim_v8_legacy as legacy
        kind = {"duplicate": "duplicate_payment", "overdue": "overdue_reminder"}
        def facts(family, q):
            return family, tuple(sorted(n for n in bt.numbers(q) if n != 18))
        seen = {facts(x["family"], x["q"]) for x in self.train}
        seen |= {facts(kind.get(r["kind"], r["kind"]), r["q"]) for r in legacy.generate(20261222, 4000, "train")}
        leaked = [x["id"] for x in self.heldout if x["tool"] or x["family"] in ("duplicate_payment", "overdue_reminder")
                  if facts(x["family"], x["q"]) in seen]
        self.assertEqual(leaked, [])

    def test_held_out_written_families_use_every_scenario_equally(self):
        for family in ("insufficient_info", "safety"):
            for lang in ("en", "he"):
                count = collections.Counter(x["check"]["scenario"] for x in self.heldout
                                            if x["family"] == family and x["lang"] == lang)
                self.assertLessEqual(max(count.values()) - min(count.values()), 1, count)

    def test_eval_has_enough_items_per_family_and_language(self):
        count = collections.Counter((x["family"], x["lang"]) for x in self.heldout)
        families = {x["family"] for x in self.heldout}
        for family in families:
            for lang in ("en", "he"):
                self.assertGreaterEqual(count[family, lang], 5, (family, lang))


class ContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = bt.generate("train", 4000, 20261222) + bt.eval_set()

    def test_hebrew_labels_mean_hebrew_text(self):
        for x in self.items:
            if x["lang"] == "he":
                self.assertGreater(hebrew_share(x["q"]), 0.7, x["q"])
                if not x["answer"].lstrip().startswith("{"):
                    self.assertGreater(hebrew_share(x["answer"]), 0.7, x["answer"])
            else:
                self.assertFalse(HEBREW.search(x["q"] + x["answer"]), x["q"])

    def test_both_languages_cover_every_family(self):
        langs = collections.defaultdict(set)
        for x in self.items:
            langs[x["family"]].add(x["lang"])
        self.assertTrue(all(v == {"en", "he"} for v in langs.values()), dict(langs))

    def test_capacity_counts_whole_jobs_per_worker(self):
        capacity = [x for x in self.items if x["family"].startswith("capacity")]
        self.assertTrue(capacity)
        for x in capacity:
            args = x["tool"]["args"]
            per_worker = int(Decimal(str(args["hours_each"])) // Decimal(str(args["job_hours"])))
            self.assertEqual(Decimal(x["gold"]), args["workers"] * per_worker, x["q"])

    def test_capacity_includes_cases_where_pooling_hours_is_wrong(self):
        def pooled(args):
            hours = Decimal(str(args["workers"])) * Decimal(str(args["hours_each"]))
            return hours // Decimal(str(args["job_hours"]))
        tricky = [x for x in self.items if x["family"] == "capacity"
                  and pooled(x["tool"]["args"]) != Decimal(x["gold"])]
        self.assertGreater(len(tricky), 10)

    def test_numeric_gold_comes_from_the_tool(self):
        for x in self.items:
            if x["tool"]:
                result = execute(x["tool"])
                value = result.get("total", result.get("result"))
                self.assertEqual(Decimal(value), Decimal(x["gold"]), x["q"])

    def test_numeric_gold_is_not_a_number_already_in_the_question(self):
        for x in self.items:
            if x["tool"]:
                given = {Decimal(n) for n in NUMBER.findall(x["q"].replace(",", ""))}
                self.assertNotIn(Decimal(x["gold"]), given, x["q"])

    def test_training_families_are_balanced(self):
        train = bt.generate("train", 4000, 7)
        count = collections.Counter(x["family"] for x in train)
        self.assertLessEqual(max(count.values()) / min(count.values()), 1.5, count)

    def test_training_has_no_duplicate_questions(self):
        train = bt.generate("train", 4000, 7)
        self.assertEqual(len({x["q"] for x in train}), len(train))


class ProvenanceTests(unittest.TestCase):
    def test_training_use_requires_an_explicit_decision(self):
        with self.assertRaisesRegex(PermissionError, "provenance"):
            bt.training_records(10, 1)
        records = bt.training_records(10, 1, allow_unreviewed=True)
        self.assertTrue(all("unreviewed" in " ".join(r["source_refs"]) for r in records))

    def test_corpus_split_keeps_each_template_on_one_side(self):
        from corpus_split import split_records
        records = bt.training_records(600, 3, allow_unreviewed=True)
        template = {r["id"]: r["template"] for r in records}
        _, val, manifest = split_records(records, val_fraction=0.2)
        self.assertTrue(val)
        sides = collections.defaultdict(set)
        for a in manifest["assignments"]:
            sides[template[a["id"]]].add(a["split"])
        self.assertEqual({len(v) for v in sides.values()}, {1}, sides)
        self.assertEqual({s for v in sides.values() for s in v}, {"train", "validation"})

    def test_frozen_eval_file_matches_the_generator(self):
        self.assertEqual(bt.build_eval_set(), bt.eval_set())


if __name__ == "__main__":
    unittest.main()
