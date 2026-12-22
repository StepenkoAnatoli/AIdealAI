"""Benchmark v1 is frozen for historical reproducibility (2026-12-22).

The benchmark's own files are pinned here; benchmark.py records the same hashes
in its reports. Change none of them. Fixes and new rules go into a new benchmark
version (benchmark v2: benchmark_v2.py and bench_v2_*.py). Not pinned: the model
code (train.TinyLM), which training may change. rescore.sh records its hash
beside each v1 result, and v2 reports include it.
"""
import hashlib
import unittest
from pathlib import Path

import benchmark

HERE = Path(__file__).resolve().parent
V1_FILES = {
    "benchmark.py": "0c426f449cd7bb43486b02c9974d048b94ed71f4653a92b4c091b2292c0471cb",
    "business_eval.py": "9f7c897a5463b94de0b1d91b40370b964f0c787445a27d989d5c5423ab296520",
    "business_tasks.py": "e0256b451bb10e4e3de9703f903eeeb53b7fdbfae212a320f08adad0672f1276",
    "business_templates.py": "06af10ff7e3f01eac4aa2fea8332fc36d7e8a017bc02bf6c88ef41a4f6e79b19",
    "tools.py": "1961f2c58b50ef595aa0b1c9e9d9f62d059439d9aa71b4e0632acac9c89ce61a",
    "generate.py": "96a8d651cfb947ab5298c460ec3add933d840c1bbeff956f87768242e1f10454",
    "eval/aidal-business-eval-v1.jsonl": "284fc16da3c97beb0b971f6f100be30be0663670724f65381dd847181a207b3a",
}


class FrozenV1Tests(unittest.TestCase):
    def test_v1_files_are_unchanged(self):
        changed = [name for name, digest in V1_FILES.items()
                   if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest]
        self.assertEqual(changed, [], "benchmark v1 is frozen; put changes in a new version")

    def test_v1_null_check_is_unchanged(self):
        report = benchmark.null_check(benchmark.bt.eval_set())
        for name, result in report.items():
            want = {"eval": "240/240", "seen": "72/72"} if name.startswith("reference") else \
                {"eval": "0/240", "seen": "0/72"}
            self.assertEqual(result, want, name)


if __name__ == "__main__":
    unittest.main()
