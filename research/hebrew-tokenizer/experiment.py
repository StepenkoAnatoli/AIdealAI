"""Bilingual tokenizer measurement for research/hebrew-tokenizer-and-data.md.

Measurement only: trains SentencePiece tokenizers with model/train.py's
recipe on mixes of English (the repo's Hebrew-free lessons) and Hebrew
(FineWeb-2 heb_Hebr test shard, ODC-By 1.0), and measures held-out cost.
No model is trained.

  curl -L -o fw2_heb_test.parquet \
    https://huggingface.co/datasets/HuggingFaceFW/fineweb-2/resolve/main/data/heb_Hebr/test/000_00000.parquet
  pip install pyarrow sentencepiece
  python research/hebrew-tokenizer/experiment.py fw2_heb_test.parquet
"""
import json
import pathlib
import random
import re
import sys
import tempfile

import pyarrow.parquet as pq
import sentencepiece as spm

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "model"))
import bench_v2_tasks as tasks  # noqa: E402

rng = random.Random(1)
en_files = sorted(p for p in (REPO / "knowledge").rglob("*.md")
                  if not re.search("[\u0590-\u05FF]", p.read_text(encoding="utf-8")))
rng.shuffle(en_files)
en_held = "\n".join(p.read_text(encoding="utf-8") for p in en_files[:80])
en_train = "\n".join(p.read_text(encoding="utf-8") for p in en_files[80:])
he_docs = [t for t in pq.read_table(sys.argv[1], columns=["text"]).column("text").to_pylist()]
rng.shuffle(he_docs)
he_held = "\n".join(he_docs[:1500])
he_pool = "\n".join(he_docs[1500:])
print("chars: en train", len(en_train), "en held", len(en_held), "he pool", len(he_pool), "he held", len(he_held))

HE = re.compile("[\u0590-\u05FF]")


def words(text):
    return len(text.split())


def measure(sp, text):
    ids = sp.encode(text)
    return {"tokens_per_word": round(len(ids) / words(text), 3),
            "byte_share": round(sum(sp.is_byte(i) for i in ids) / len(ids), 3)}


def fit(sp, lang):
    P = "User: {q}\nAidal:"
    items = tasks.load(lang)
    n = [len(sp.encode(P.format(q=x["prompt"]))) + len(sp.encode(x["reference"])) for x in items]
    return f"{sum(k <= 256 for k in n)}/{len(n)}"


results = []
for vocab in (6000, 8000, 12000, 16000):
    for share in (0.0, 0.25, 0.5):
        # Same total training size; Hebrew takes `share` of the characters.
        total = len(en_train)
        he_part = he_pool[: int(total * share)]
        en_part = en_train[: total - len(he_part)]
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp) / "train.txt"
            src.write_text(en_part + "\n" + he_part, encoding="utf-8")
            # every line kept: the default max_sentence_length (4,192 bytes) silently drops long ones
            spm.SentencePieceTrainer.train(input=str(src), model_prefix=f"{tmp}/t", vocab_size=vocab,
                                           max_sentence_length=max(4192, 1 + max(len(l.encode("utf-8")) for l in
                                                                                src.read_text(encoding="utf-8").split("\n"))),
                                           model_type="bpe", character_coverage=0.9995, byte_fallback=True,
                                           user_defined_symbols=["<|end|>"],
                                           input_sentence_size=2_000_000, shuffle_input_sentence=True)
            sp = spm.SentencePieceProcessor(model_file=f"{tmp}/t.model")
            row = {"vocab": vocab, "hebrew_share": share, "embedding_params": vocab * 320,
                   "en": measure(sp, en_held), "he": measure(sp, he_held),
                   "v2_strict_en_fit_256": fit(sp, "en"), "v2_strict_he_fit_256": fit(sp, "he")}
        results.append(row)
        print(json.dumps(row), flush=True)
(pathlib.Path(__file__).parent / "results.json").write_text(json.dumps(results, indent=1))
