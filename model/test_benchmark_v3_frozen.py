"""Benchmark v3 is frozen for reproducibility (23 December 2026), as v1 and v2 are.

Fable's review of #29 (L2): the documents called v3's scorer frozen, but nothing pinned it, so an edit to
bench_v3_score.py passed every check. v3's own code and data are pinned here, at the commit the re-scoring
uses; change none of them, put changes in a new version. The files v3 shares with v1 and v2 are pinned by
their own freeze tests; train.py (TinyLM) is not pinned, as in v2.
"""
import hashlib
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3_FILES = {
    "benchmark_v3.py": "93c16c3ff4192d75b4366ad56425e0340c455e307a50a02e7a31cfa657e51265",
    "bench_v3_math.py": "3f3dc40d327899a3ebc73ac3d8a2b1af6684fe55d90a82ab8a2d94f9dacdab9d",
    "bench_v3_score.py": "1cfbf0a77aa29ad57eb827e371b58034b93ba0bc3971f613ce79ec0979f7cb16",
    "bench_v3_tasks.py": "a5e86e3102caf36889ba43d1d5a946939251f7a4629f8aab0dde67e1cbe2e689",
    "bench_v3_templates.py": "cbf04d823f0eee6a1800b74db57a92d9eab2c1705c5d2d29b86e2eeb7ff264ca",
    "bench_v3_labels.py": "7571cbb1933bccbb69f19613aff26a8decf75bd2e7d84d4225e758bb25b521b2",
    "eval/v3/MANIFEST.json": "45e27a6f21cc781211309781c458213b86ed5fed8fb9df806751bba592aed746",
    "eval/v3/adversarial/README.md": "5ddef9d07398cd7c76afae922692c3e480457762e6a23abaa338a03b5af09c2f",
    "eval/v3/adversarial/__pycache__/shortcuts.cpython-313.pyc": "89876e7ef84ca191b2598c3e7f88a7ef25b69e1efbeb812c8108d317fd1f4c9d",
    "eval/v3/adversarial/round3-cases.jsonl": "a4283a1d601a4efaefe1b6181550ba766c375aad5a4b97e02a1abc219326863f",
    "eval/v3/adversarial/round4-SPEC.md": "e6e0e78f4be882cf644eb6a86bd7c01f342906689c512302e2b9585f33ff5303",
    "eval/v3/adversarial/round4-cases.jsonl": "be908219cdaaf195fa51c2b7936cca0543b77949a9e91c68a4210b74c6c2999d",
    "eval/v3/adversarial/round4-shortcuts.py": "ec5ddee4a078b399383f8c33008494c84ad36391e4eef403ec3f507a016cbc25",
    "eval/v3/adversarial/shortcuts.py": "15b786a78a13c5c5212a8566f03f31cdea277ee9f141ed3ae74e20de9fc1c88e",
    "eval/v3/numeric-en.jsonl": "b3039648f9f96a8301f7e513dd0e32a0846b035cd52618918d4ea19e5a7a3ec6",
    "eval/v3/numeric-he.jsonl": "9c50b5bc2d9ecab351bfc5584b882a7d4d45b6205c9a9e08354ae005a1d0eb84",
    "eval/v3/scorer-labels.jsonl": "fc33b607faaf8297c0b69371ff668bf35962dc5912623c07750a9b6832af9b38",
}


class FrozenV3Tests(unittest.TestCase):
    def test_v3_files_are_unchanged(self):
        changed = [name for name, digest in V3_FILES.items()
                   if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest]
        self.assertEqual(changed, [], "benchmark v3 is frozen; put changes in a new version")

    def test_every_v3_data_file_is_pinned(self):
        present = {str(p.relative_to(HERE)) for p in (HERE / "eval/v3").rglob("*")
                   if p.is_file() and "__pycache__" not in p.parts}  # Python's cache of adversarial/shortcuts.py
        self.assertEqual(present - set(V3_FILES), set())

    def test_v3_null_check_still_passes(self):
        import benchmark_v3
        _, failed = benchmark_v3.null_check()
        self.assertEqual(failed, [])


if __name__ == "__main__":
    unittest.main()
