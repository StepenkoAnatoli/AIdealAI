#!/usr/bin/env bash
# Re-score v7-C (SFT), v8-A and v8-B on benchmarks v1 and v2 with their own
# checkpoints and tokenizers. CPU only. It reads the Modal volumes with
# "modal volume get" and starts no Modal containers, GPUs or training.
# See model/RESCORE.md.
#
#   bash model/rescore.sh            # all three runs
#   RUNS="aidal-v8-b:v8-b" bash model/rescore.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

RUNS=${RUNS:-"aidal-v7-c:v7-c-sft aidal-v8-a:v8-a aidal-v8-b:v8-b"}
OUT=${OUT:-model/build/rescore-$(date -u +%Y%m%d)}
CKPT=${CKPT:-model/build/checkpoints}
mkdir -p "$OUT" "$CKPT"

python3 -c "import torch, sentencepiece" || { echo "install CPU torch and sentencepiece first (see RESCORE.md)"; exit 1; }
command -v modal >/dev/null || { echo "install and authenticate the Modal CLI first (see RESCORE.md)"; exit 1; }
git rev-parse HEAD > "$OUT/commit.txt"

# Frozen benchmark files must match before anything runs.
python3 model/benchmark.py --null-check > "$OUT/v1-null-check.json"
python3 model/benchmark_v2.py null-check > "$OUT/v2-null-check.json"

names=()
for run in $RUNS; do
  volume=${run%%:*}; dir=${run#*:}; ck="$CKPT/$dir"
  names+=("$dir")
  mkdir -p "$ck" "$OUT/$dir"
  for f in aidal-best.pt tokenizer.model; do
    [ -s "$ck/$f" ] || modal volume get "$volume" "$dir/$f" "$ck/$f"
  done
  sha256sum "$ck/aidal-best.pt" "$ck/tokenizer.model" | tee "$OUT/$dir/files.sha256"
  echo "== $dir: tokenizer"
  python3 model/tokenizer_report.py "$ck/tokenizer.model" > "$OUT/$dir/tokenizer.json"
  echo "== $dir: benchmark v1 (frozen)"
  python3 model/benchmark.py "$ck" --out "$OUT/$dir/v1" > "$OUT/$dir/v1.json"
  echo "== $dir: benchmark v2 (strict and free text, English and Hebrew)"
  python3 model/benchmark_v2.py run "$ck" --out "$OUT/$dir/v2" > /dev/null
done

# Blind grading sheets for the free-text replies, one per language.
for lang in en he; do
  args=()
  for dir in "${names[@]}"; do args+=("$dir=$OUT/$dir/v2/freetext-$lang.replies.jsonl"); done
  python3 model/bench_v2_freetext.py sheet --lang "$lang" --out "$OUT/grading-$lang" "${args[@]}"
done
# A sample of real strict replies for a person to label, to measure scorer error.
last=${names[${#names[@]}-1]}
python3 model/bench_v2_labels.py sample "$OUT/$last/v2/strict-en.replies.jsonl" --lang en --n 60 \
  --out "$OUT/label-sample-en.csv"

python3 - "$OUT" "${names[@]}" <<'EOF'
import json, sys
from pathlib import Path
out, names = Path(sys.argv[1]), sys.argv[2:]
cell = lambda c: f"{c['passed']}/{c['total']}"
print(f"\n{'run':10} {'lang':4} {'v2 numeric (held out)':>22} {'v2 decision pairs':>18} {'v2 numeric (seen)':>18} {'v1 held out':>12}")
for name in names:
    v1 = json.loads((out / name / "v1.json").read_text())
    for lang in ("en", "he"):
        r = json.loads((out / name / "v2" / f"report-{lang}.json").read_text())["strict"]
        v1_lang = v1["eval"]["by_language"][lang]
        print(f"{name:10} {lang:4} {cell(r['eval']['numeric']):>22} {cell(r['eval']['decisions']['pairs']):>18} "
              f"{cell(r['seen']['numeric']):>18} {cell(v1_lang):>12}")
print("\nv1 and v2 are different benchmarks; do not compare their numbers. English and Hebrew are separate.")
EOF
echo "results in $OUT (no weights there); grading sheets in $OUT/grading-en and $OUT/grading-he"
