"""Regression tests for dataset problems found in the PR #19 audit (2026-12-22).

They pin what was found so that a new duplicate, an unlisted overlap between
Aidal's training prompts and a benchmark, or a new import of the defective v8
generator fails here.
"""
import ast
import collections
import json
import re
import subprocess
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
    return names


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

    def test_legacy_generator_carries_its_defect_notice(self):
        text = (HERE / "business_sim_v8_legacy.py").read_text(encoding="utf-8")
        for words in ("Do not use for evaluation", "mechanics * hours // job", "English"):
            self.assertIn(words, text)


if __name__ == "__main__":
    unittest.main()
