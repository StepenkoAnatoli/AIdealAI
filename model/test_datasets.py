"""Regression tests for dataset problems found in the PR #19 audit (2026-12-22).

They pin what was found so that a new duplicate, an unlisted overlap between
Aidal's training prompts and a benchmark, or a new import of the defective v8
generator fails here.
"""
import ast
import collections
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def norm(text):
    return " ".join(re.sub(r"[^\w\s]", " ", text.casefold()).split())


def core_prompts():
    rows = json.loads(subprocess.check_output(["node", str(HERE / "build-corpus.cjs"), "--core-only"]))
    return rows, {norm(r["text"].split("\n")[0][len("User: "):]) for r in rows}


def imports(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant) \
                and isinstance(node.args[0].value, str) \
                and (getattr(node.func, "attr", None) == "import_module" or getattr(node.func, "id", None) == "__import__"):
            names.add(node.args[0].value)  # importlib.import_module("x") and __import__("x") import x too
    return names


EVAL_TEXT = ("eval-cases.jsonl", "aidal-business-eval", "golden.json", "scorer-labels", "adversarial")


def reaches_eval_text(path):
    """True if a script names the benchmark folder or files in a string, whole or as a path part."""
    if path.suffix != ".py":
        text = path.read_text(encoding="utf-8")
        return bool(re.search(r"['\"`](?:\.?/?model/)?eval['\"`/]", text)) or any(m in text for m in EVAL_TEXT)
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            v = node.value
            if v.strip("/") == "eval" or re.search(r"(^|/)eval/", v) or any(m in v for m in EVAL_TEXT):
                return True
    return False

BENCHMARK_SIDE = {"benchmark.py", "benchmark_v2.py", "benchmark_v3.py", "template_review.py", "tokenizer_report.py",
                  "rescore_check.py", "freetext_sheet.py", "human_labels.py", "audit_v3_ceiling.py",
                  "audit_v8_benchmark.py", "business_templates.py", "business_tasks.py", "business_eval.py",
                  "bench_decode.py",  # the second decoding column: it scores benchmark items, writes no training text
                  "check_v9_overlap.py"}  # reads the benchmark files to find them in a corpus; writes no training text


UNREVIEWED = {"business_templates", "business_tasks", "bench_v2_templates", "bench_v2_tasks",
              "bench_v2_freetext_cases", "bench_v2_freetext", "bench_v2_labels", "bench_v3_templates",
              "bench_v3_tasks", "bench_v3_labels"}


BENCHMARK_MODULES = {f"bench_v2_{n}.py" for n in ("templates", "tasks", "protocol", "score", "labels", "generate",
                                                   "freetext", "freetext_cases")} \
                  | {f"bench_v3_{n}.py" for n in ("math", "templates", "tasks", "score", "labels")}


def is_benchmark_side(name):
    """Benchmark, review and test files; a new bench_v*_ file is checked until it is listed here."""
    return name in BENCHMARK_SIDE or name in BENCHMARK_MODULES or name.startswith("test_")


def training_entry_points():
    """Every script that is not part of a benchmark, the review gate or a test."""
    return [p for p in sorted(HERE.glob("*.py")) + sorted(HERE.glob("*.cjs")) if not is_benchmark_side(p.name)]


def local_imports(path, seen=None):
    """The repository modules a script imports, directly or through other repository modules."""
    seen = set() if seen is None else seen
    for name in imports(path):
        name = name.split(".")[0]
        if name not in seen and (HERE / f"{name}.py").exists():
            seen.add(name)
            local_imports(HERE / f"{name}.py", seen)
    return seen


def reaches_unreviewed(path):
    """The unreviewed modules a Python script reaches, directly or through another module."""
    return UNREVIEWED & local_imports(path)


def calls_the_gate(path):
    """True if a Python script calls approved_for_training and uses what it returns; a mention is not a call,
    and neither is a call whose result is thrown away or that asks about nothing (Fable's review of #29)."""
    if path.suffix != ".py":
        return False
    tree = ast.parse(path.read_text(encoding="utf-8"))
    ignored = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and id(node) not in ignored:
            f = node.func
            empty = node.args and isinstance(node.args[0], (ast.List, ast.Tuple)) and not node.args[0].elts
            if (getattr(f, "id", None) == "approved_for_training" or getattr(f, "attr", None) == "approved_for_training") \
                    and node.args and not empty:
                return True
    return False



class DatasetTests(unittest.TestCase):
    def test_core_dialogue_duplicates_are_only_the_documented_ones(self):
        rows, _ = core_prompts()
        count = collections.Counter(r["text"] for r in rows)
        repeated = sorted(t.split("\n")[0] for t, n in count.items() if n > 1)
        self.assertEqual(repeated, ["User: What are your principles?", "User: Who are you?"])

    def test_model_ab_overlap_with_aidal_training_is_declared(self):
        _, prompts = core_prompts()
        spec = json.loads((ROOT / "general/model-ab.json").read_text(encoding="utf-8"))
        overlap = {q["id"] for q in spec["questions"] if norm(q["q"]) in prompts}
        self.assertEqual(overlap, set(spec["aidal_training_overlap"]["exact"]))

    def test_business_eval_prompts_are_not_aidal_training_prompts(self):
        import business_tasks as bt
        _, prompts = core_prompts()
        self.assertEqual([x["id"] for x in bt.eval_set() if norm(x["q"]) in prompts], [])

    def test_benchmark_and_new_generator_never_import_the_v8_generator(self):
        for name in ("benchmark.py", "business_tasks.py", "business_eval.py", "business_templates.py"):
            self.assertFalse({"business_sim", "business_sim_v8_legacy"} & imports(HERE / name), name)

    def test_task_generator_is_not_a_simulation_engine(self):
        for name in ("business_tasks.py", "business_eval.py", "business_templates.py"):
            allowed = {"collections", "decimal", "hashlib", "json", "random", "re", "sys",
                       "pathlib", "tools", "business_templates", "business_tasks", "argparse"}
            self.assertLessEqual(imports(HERE / name), allowed, name)

    def test_template_review_sheet_is_current(self):
        import business_tasks as bt
        sheet = (HERE / "eval/TEMPLATES-REVIEW.md").read_text(encoding="utf-8")
        self.assertEqual(sheet, bt.review_sheet() + "\n", "run: python business_tasks.py review-sheet > eval/TEMPLATES-REVIEW.md")

    def test_v2_task_generator_is_not_a_simulation_engine(self):
        allowed = {"bench_v2_templates", "business_templates", "business_tasks", "tools", "bench_v2_protocol",
                   "hashlib", "json", "random", "sys", "pathlib", "decimal", "collections", "math", "csv", "ast",
                   "argparse", "re", "bench_v2_tasks", "bench_v2_score", "business_eval"}
        for name in ("bench_v2_tasks.py", "bench_v2_protocol.py", "bench_v2_score.py", "bench_v2_templates.py",
                     "bench_v2_labels.py"):
            self.assertLessEqual(imports(HERE / name), allowed, name)

    def test_no_training_script_uses_unreviewed_benchmark_text(self):
        """Claude-written templates stay out of training until approved in review/.

        Every script that is not a benchmark, review or test module counts as a
        possible training entry point, so a new v9.py is checked too. One may use
        the text only if it calls template_review.approved_for_training."""
        others = training_entry_points()
        self.assertIn("train.py", {p.name for p in others})
        self.assertIn("business_sim_v8_legacy.py", {p.name for p in others})  # v8 training text
        for path in others:
            text = path.read_text(encoding="utf-8")
            if calls_the_gate(path):
                continue
            if path.suffix == ".py":
                self.assertFalse(reaches_unreviewed(path), path.name)
            self.assertFalse(reaches_eval_text(path), path.name)
            for marker in ("allow_unreviewed", "training_records", "eval/v2", "eval/v3", "review/templates"):
                self.assertNotIn(marker, text, path.name)

    def test_only_a_real_call_to_the_gate_counts(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "a.py").write_text("# approved_for_training is not called here\nimport bench_v2_tasks\n")
            (tmp / "b.py").write_text("from template_review import approved_for_training\n"
                                      "ok = approved_for_training(['k'])\n")
            self.assertFalse(calls_the_gate(tmp / "a.py"))
            self.assertTrue(calls_the_gate(tmp / "b.py"))
        finally:
            shutil.rmtree(tmp)

    def test_benchmark_text_reached_through_another_module_is_caught(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            for name, code in (("v9.py", "import benchmark_v3\nrows = benchmark_v3.tasks.load('en')\n"),
                               ("v10.py", "import benchmark_v2\n"), ("v11.py", "import benchmark\n"),
                               ("v12.py", "import template_review\nrows = template_review._rows()\n")):
                (tmp / name).write_text(code)
                self.assertTrue(reaches_unreviewed(tmp / name), name)
        finally:
            shutil.rmtree(tmp)

    def test_the_three_ways_around_the_check_are_caught(self):
        # Fable's review of #29 (L3): an import through importlib, a benchmark path built from parts, and a
        # call to the gate whose result is thrown away all got past this check
        tmp = Path(tempfile.mkdtemp())
        try:
            cases = {"v9.py": "import importlib\nt = importlib.import_module('bench_v3_tasks')\n",
                     "v10.py": "from pathlib import Path\np = Path('model') / 'eval' / 'v3'\n",
                     "v11.py": "rows = open('model/eval/aidal-business-eval-v1.jsonl').read()\n",
                     "v12.py": "from template_review import approved_for_training\napproved_for_training([])\n"
                               "import bench_v2_tasks\n"}
            for name, code in cases.items():
                (tmp / name).write_text(code)
            self.assertTrue(reaches_unreviewed(tmp / "v9.py"))
            self.assertTrue(reaches_eval_text(tmp / "v10.py"))
            self.assertTrue(reaches_eval_text(tmp / "v11.py"))
            self.assertFalse(calls_the_gate(tmp / "v12.py"))
        finally:
            shutil.rmtree(tmp)

    def test_a_new_file_with_a_benchmark_prefix_is_still_checked(self):
        self.assertFalse(is_benchmark_side("bench_v3_train.py"))
        self.assertFalse(is_benchmark_side("bench_v2_finetune.py"))
        self.assertTrue(is_benchmark_side("bench_v3_tasks.py"))

    def test_golden_set_has_no_duplicate_questions(self):
        golden = json.loads((ROOT / "general/golden.json").read_text(encoding="utf-8"))["questions"]
        keys = [(norm(q["q"]), q["lang"]) for q in golden]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(golden), 125)

    def test_legacy_generator_carries_its_defect_notice(self):
        text = (HERE / "business_sim_v8_legacy.py").read_text(encoding="utf-8")
        for words in ("Do not use for evaluation", "mechanics * hours // job", "English"):
            self.assertIn(words, text)


if __name__ == "__main__":
    unittest.main()
