"""Regression tests for benchmark v2's strict track (2026-12-22). Standard library only."""
import collections
import hashlib
import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

import bench_v2_labels as labels
import bench_v2_protocol as P
import bench_v2_tasks as tasks
import benchmark_v2
from bench_v2_score import score

HERE = Path(__file__).resolve().parent


def items(lang="en"):
    return tasks.load(lang)


def first(lang, family, polarity=None):
    return next(x for x in items(lang) if x["split"] == "eval" and x["family"] == family
                and (polarity is None or x["polarity"] == polarity))


class FrozenFilesTests(unittest.TestCase):
    def test_manifest_matches_files(self):
        manifest = json.loads((tasks.V2_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
        for name, digest in manifest["files"].items():
            self.assertEqual(hashlib.sha256((tasks.V2_DIR / name).read_bytes()).hexdigest(), digest, name)
        self.assertEqual(set(manifest["files"]), {p.name for p in tasks.V2_DIR.glob("*.jsonl")})

    def test_frozen_items_match_the_generator(self):
        built = tasks.build()
        for lang in tasks.LANGS:
            self.assertEqual(json.loads(json.dumps(built[lang], sort_keys=True)), items(lang), lang)

    def test_frozen_labels_match_the_generator(self):
        self.assertEqual(json.loads(json.dumps(labels.build(), sort_keys=True)), labels.load())

    def test_languages_are_separate_files(self):
        for lang in tasks.LANGS:
            self.assertEqual({x["lang"] for x in items(lang)}, {lang})


class ProtocolTests(unittest.TestCase):
    def kind(self, reply):
        try:
            P.parse(reply)
            return "ok"
        except P.ReplyError as e:
            return e.kind

    def test_one_object_and_nothing_else(self):
        ok = '{"answer": {"value": 7, "unit": "units"}}'
        self.assertEqual(self.kind(ok), "ok")
        self.assertEqual(self.kind("  " + ok + "\n"), "ok")
        for bad in ["Answer: " + ok, ok + " ok?", "```json\n" + ok + "\n```", "[" + ok + "]", ok[:-1], "",
                    ok.replace('"', "'")]:
            self.assertEqual(self.kind(bad), "malformed", bad)
        self.assertEqual(self.kind(ok + " " + ok.replace("7", "8")), "contradictory")

    def test_duplicate_keys_are_conflicting_answers(self):
        self.assertEqual(self.kind('{"answer": {"value": 7, "value": 8, "unit": "units"}}'), "contradictory")
        self.assertEqual(self.kind('{"answer": {"value": 7, "value": 7, "unit": "units"}}'), "malformed")

    def test_types_and_choices_are_strict(self):
        for bad in ['{"answer": {"value": "7", "unit": "units"}}', '{"answer": {"value": true, "unit": "units"}}',
                    '{"answer": {"value": NaN, "unit": "units"}}', '{"answer": {"value": 7, "unit": "pieces"}}',
                    '{"answer": {"value": 7}}', '{"answer": {"value": 7, "unit": "units", "note": 1}}',
                    '{"answer": 7}']:
            self.assertIn(self.kind(bad), ("schema", "malformed"), bad)
        self.assertEqual(self.kind('{"answer": {"value": [7, 8], "unit": "units"}}'), "contradictory")
        self.assertEqual(self.kind('{"answer": {"value": 7, "unit": "units"}, "decision": {"type": "safety"}}'),
                         "contradictory")

    def test_decisions_must_be_consistent(self):
        base = {"type": "safety", "safe": False, "hazard": "gas", "actions": ["close_gas"], "contact": "gas_company"}

        def reply(**kw):
            return json.dumps({"decision": dict(base, **kw)})
        self.assertEqual(self.kind(reply()), "ok")
        self.assertEqual(self.kind(reply(actions=["close_gas", "keep_using"])), "contradictory")
        self.assertEqual(self.kind(reply(safe=True)), "contradictory")
        self.assertEqual(self.kind(reply(hazard="none")), "contradictory")
        self.assertEqual(self.kind(reply(actions=["close_gas", "close_gas"])), "schema")
        dup = {"type": "duplicate_payment", "duplicate": False, "invoice": None, "verify": True, "refunds": 1,
               "refund_amount": 540}
        self.assertEqual(self.kind(json.dumps({"decision": dup})), "contradictory")
        info = {"type": "insufficient_info", "can_answer": True, "ask_for": ["model"]}
        self.assertEqual(self.kind(json.dumps({"decision": info})), "contradictory")
        remind = {"type": "overdue_reminder", "send": True, "amount": 430, "days_overdue": 0, "tone": "friendly",
                  "fee": 0}
        self.assertEqual(self.kind(json.dumps({"decision": remind})), "contradictory")


class ScoringTests(unittest.TestCase):
    def test_every_reference_passes(self):
        for lang in tasks.LANGS:
            for x in items(lang):
                for r in x["references"]:
                    self.assertTrue(score(x, r)[0], (x["id"], r, score(x, r)))

    def test_numbers_are_exact_and_units_checked(self):
        x = first("en", "quote")
        v, u = x["gold"]["value"], x["gold"]["unit"]
        self.assertTrue(score(x, '{"answer": {"value": %s, "unit": "%s"}}' % (Decimal(v).normalize(), u))[0])
        self.assertFalse(score(x, '{"answer": {"value": %s, "unit": "units"}}' % v)[0])
        self.assertFalse(score(x, '{"answer": {"value": %s, "unit": null}}' % v)[0])
        self.assertFalse(score(x, '{"answer": {"value": %s, "unit": "%s"}}' % (Decimal(v) + Decimal("0.01"), u))[0])

    def test_item_tool_needs_the_items_own_arguments(self):
        x = first("en", "capacity_break")
        args = dict(x["tool"]["args"])
        self.assertTrue(score(x, json.dumps(x["tool"]))[0])
        shift = next(n for n in tasks_numbers(x["q"]) if Decimal(str(args["hours_each"])) < n <= 12)
        wrong = dict(args, hours_each=float(shift))
        self.assertFalse(score(x, json.dumps({"tool": x["tool"]["tool"], "args": wrong}))[0])

    def test_decision_and_answer_kinds_do_not_mix(self):
        x, y = first("en", "safety", "pos"), first("en", "quote")
        self.assertEqual(score(x, y["reference"])[1], "wrong_kind")
        self.assertEqual(score(y, x["reference"])[1], "wrong_kind")

    def test_pairs_differ_in_one_detail(self):
        by_pair = collections.defaultdict(list)
        for x in items("en") + items("he"):
            if x["pair"]:
                by_pair[x["pair"]].append(x)
        self.assertEqual(len(by_pair), 80)
        for pair, (a, b) in by_pair.items():
            self.assertEqual((a["shop"], a["customer"], a["family"]), (b["shop"], b["customer"], b["family"]))
            self.assertNotEqual(a["prompt"], b["prompt"])
            self.assertNotEqual(a["reference"], b["reference"])
            self.assertFalse(score(a, b["reference"])[0], pair)
            self.assertFalse(score(b, a["reference"])[0], pair)

    def test_held_out_numeric_items_are_v1_held_out_items(self):
        v1 = {json.loads(line)["id"]: json.loads(line) for line in
              (HERE / "eval/aidal-business-eval-v1.jsonl").read_text(encoding="utf-8").splitlines()}
        for x in items("en") + items("he"):
            if x["kind"] == "numeric" and x["family"] not in tasks.REGENERATED:
                self.assertEqual(v1[x["v1_id"]]["q"], x["q"])
                self.assertEqual(v1[x["v1_id"]]["split"], x["split"])
            elif x["kind"] == "numeric":  # new facts with v1's templates; see bench_v2_tasks
                self.assertIsNone(x["v1_id"])
                self.assertEqual({y["split"] for y in v1.values() if y["q"] == x["q"]} - {x["split"]}, set(), x["id"])


def tasks_numbers(text):
    from business_tasks import numbers
    return numbers(text)


class ReportTests(unittest.TestCase):
    def test_null_check_passes(self):
        results, failed = benchmark_v2.null_check()
        self.assertEqual(failed, [])
        self.assertEqual(results["en: reference replies"], {"eval": "160/160", "seen": "20/20"})

    def test_constant_decisions_score_no_pairs(self):
        for lang in tasks.LANGS:
            its = items(lang)
            for name in ("constant positive decision", "constant negative decision"):
                r = benchmark_v2.score_replies(its, benchmark_v2.null_replies(its)[name])
                self.assertEqual(r["eval"]["decisions"]["pairs"]["passed"], 0, (lang, name))

    def test_missing_replies_fail_and_report_by_language(self):
        r = benchmark_v2.score_replies(items("he"), {})
        self.assertEqual(r["eval"]["numeric"]["passed"], 0)
        self.assertEqual(r["eval"]["decisions"]["pairs"]["total"], 40)

    def test_command_line_scores_saved_replies_and_records_hashes(self):
        path = HERE / "build" / "test-v2-replies.jsonl"
        path.parent.mkdir(exist_ok=True)
        path.write_text("".join(json.dumps({"id": x["id"], "reply": x["reference"]}) + "\n" for x in items("en")),
                        encoding="utf-8")
        try:
            out = subprocess.run([sys.executable, str(HERE / "benchmark_v2.py"), "score", str(path), "--lang", "en"],
                                 capture_output=True, text=True, check=True)
        finally:
            path.unlink()
        report = json.loads(out.stdout)
        self.assertEqual(report["strict"]["eval"]["decisions"]["pairs"]["passed"], 40)
        self.assertIn("bench_v2_score.py", report["code_sha256"])
        self.assertIn("strict-en.jsonl", report["manifest"]["files"])


class LabelledSetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = labels.measure(labels.load())

    def test_every_label_kind_is_present(self):
        for name in ("v2_strict", "v1_text_heldout"):
            self.assertEqual(set(self.result[name]["by_label"]), set(labels.LABELS), name)

    def test_strict_scorer_makes_no_errors_on_constructed_replies(self):
        r = self.result["v2_strict"]
        self.assertEqual(r["false_acceptance"]["count"].split("/")[0], "0")
        self.assertEqual(r["false_rejection"]["count"].split("/")[0], "0")

    def test_v1_rates_match_the_documented_numbers(self):
        # EVALUATION.md and README.md quote these; update them together.
        r = self.result["v1_text_heldout"]
        self.assertEqual((r["false_acceptance"]["count"], r["false_rejection"]["count"]), ("6/55", "3/29"))


if __name__ == "__main__":
    unittest.main()
