"""Benchmark v2 is frozen for reproducibility (2026-12-22), as v1 is.

v2's own code and frozen data are pinned here; every v2 report records the
same hashes (eval/v2/MANIFEST.json and code_sha256). Change none of them.
Numeric reasoning moved to benchmark v3 (benchmark_v3.py, bench_v3_*.py);
v2's decision and free-text tracks stay current. v1's shared files
(business_tasks.py, tools.py, generate.py, ...) are pinned by
test_benchmark_v1_frozen.py. The model code (train.py) is not pinned.
"""
import hashlib
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2_FILES = {
    "benchmark_v2.py": "d26062d61deda1c06b32e7b4134e29f37544a60a65d6960b860699e5b164e9d1",
    "bench_v2_freetext.py": "abad67a4e6ab6913935cdf11ff85fec7c0acddd6c7042ed45d68ea8a4c2e0aea",
    "bench_v2_freetext_cases.py": "d444a9855884170b0d7ff49246cb7a7a086d4d7fc301edc5aa4f514b01412566",
    "bench_v2_generate.py": "61fb4635eda5f76e27b29480f158a13c0398b3cb1062984a77eb44808407ecdf",
    "bench_v2_labels.py": "1cf2bd3de5ea626f11be8100df52801c4460e3d921af72a27c90cbe3b2cf028c",
    "bench_v2_protocol.py": "c5f14ce641abad07a39597c19769f28059a323a6e2dd69a87e36b39c3a358d8b",
    "bench_v2_score.py": "2d9a518cb25b3c3019e0ddfa4fc98fec7ef9094d44d4d7a8b07a84b696840a46",
    "bench_v2_tasks.py": "0e6b69fed97036055562b4b10799671d274053253f0ea11c0fecc9dd403573e4",
    "bench_v2_templates.py": "00a0cd79114e5671eeb3bf0e8cbeabe944f475d82fb3a20cf024e85ff1f4988c",
    "eval/v2/MANIFEST.json": "4dd83e9ebf60156e7b485ed5280d4034c35dee9c1580476d96605c62aa99ef2b",
    "eval/v2/freetext-en.jsonl": "5ccd7c0c3ad2c157b85fbaec24c5b43bb48e1bcc17251e74fd13663048454ae5",
    "eval/v2/freetext-he.jsonl": "5cad3713d91d7e6b4c0146d8f13b7d54a1f0089dd8a6e9a43ee25d79b89909fd",
    "eval/v2/scorer-labels.jsonl": "0ff5a1b16e68844b1d25b73cf5c55bdce11027b0b629eca80d33235af3060886",
    "eval/v2/strict-en.jsonl": "1208c3f2a416ebcf691380dc6d2f12d1261688a538a2584ce9136f59976fe2b8",
    "eval/v2/strict-he.jsonl": "a5f059e95c09ee706ed127502838efa0999cdcb3972c843e34b678f2be6da10d",
}


class FrozenV2Tests(unittest.TestCase):
    def test_v2_files_are_unchanged(self):
        changed = [name for name, digest in V2_FILES.items()
                   if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest]
        self.assertEqual(changed, [], "benchmark v2 is frozen; put changes in a new version")

    def test_v2_null_check_still_passes(self):
        import benchmark_v2
        _, failed = benchmark_v2.null_check()
        self.assertEqual(failed, [])

    def test_v2_scorer_error_is_unchanged(self):
        import bench_v2_labels
        r = bench_v2_labels.measure(bench_v2_labels.load())["v2_strict"]
        self.assertEqual((r["rows"], r["false_acceptance"]["count"], r["false_rejection"]["count"]),
                         (3336, "0/2618", "0/718"))


if __name__ == "__main__":
    unittest.main()
