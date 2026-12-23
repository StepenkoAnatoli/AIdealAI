#!/usr/bin/env bash
# Re-score v7-C (SFT), v8-A and v8-B on benchmarks v1, v2 and v3 with their own
# checkpoints and tokenizers. CPU only. It reads the Modal volumes with
# "modal volume get" and starts no Modal containers, GPUs or training.
# See model/RESCORE.md.
#
#   bash model/rescore.sh            # all three runs
#   RUNS="aidal-v8-b:v8-b" bash model/rescore.sh
set -euo pipefail
# Work from this script's own repository, wherever it is called from. Relative OUT and CKPT are taken from
# the repository root.
cd "$(dirname "$0")/.."
cd "$(git rev-parse --show-toplevel)"
# The results must come from the commit recorded in commit.txt, not from uncommitted or untracked code.
# (RESCORE_ALLOW_DIRTY=1 is for this script's own tests; rescore_check.py refuses such results anyway.)
if [ -n "$(git status --porcelain -- model)" ] && [ "${RESCORE_ALLOW_DIRTY:-}" != 1 ]; then
  echo "model/ has uncommitted or untracked files; commit or stash them first:"; git status --porcelain -- model
  exit 1
fi

RUNS=${RUNS:-"aidal-v7-c:v7-c-sft aidal-v8-a:v8-a aidal-v8-b:v8-b"}
OUT=${OUT:-model/build/rescore-$(date -u +%Y%m%d)}
CKPT=${CKPT:-model/build/checkpoints}
# A re-run must not reshuffle grading sheets that graders may already hold.
if ls "$OUT"/grading-*/key.json >/dev/null 2>&1; then
  echo "$OUT has grading keys from an earlier run; set OUT to a new folder (e.g. OUT=$OUT-2)"; exit 1
fi
mkdir -p "$OUT" "$CKPT"
sha256() { if command -v sha256sum >/dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }

python3 -c "import torch, sentencepiece" || { echo "install CPU torch and sentencepiece first (see RESCORE.md)"; exit 1; }
# The runs used torch 2.8.0 and sentencepiece 0.2.1; greedy replies are compared exactly, so other versions
# can differ on near ties.
python3 -c "
import sys, torch, sentencepiece
have = (torch.__version__.split('+')[0], sentencepiece.__version__)
if have != ('2.8.0', '0.2.1'):
    sys.exit(f'torch 2.8.0 and sentencepiece 0.2.1 are needed (the versions the runs used); found torch {have[0]}, '
             f'sentencepiece {have[1]}. See RESCORE.md step 3.')
" || exit 1
command -v modal >/dev/null || { echo "install and authenticate the Modal CLI first (see RESCORE.md)"; exit 1; }
git rev-parse HEAD > "$OUT/commit.txt"
# v1 pins its own files but not the model code; v2 reports hash it too.
sha256 model/train.py model/generate.py > "$OUT/code.sha256"

# Frozen benchmark files must match before anything runs.
python3 model/benchmark.py --null-check > "$OUT/v1-null-check.json"
python3 model/benchmark_v2.py null-check > "$OUT/v2-null-check.json"
python3 model/benchmark_v3.py null-check > "$OUT/v3-null-check.json"

names=()
for run in $RUNS; do
  volume=${run%%:*}; dir=${run#*:}; ck="$CKPT/$dir"
  names+=("$dir")
  mkdir -p "$ck" "$OUT/$dir"
  for f in aidal-best.pt tokenizer.model; do
    if [ ! -s "$ck/$f" ]; then  # download beside it, so a cut-off copy is never used
      rm -f "$ck/$f.part"
      modal volume get "$volume" "$dir/$f" "$ck/$f.part"
      mv "$ck/$f.part" "$ck/$f"
    fi
  done
  sha256 "$ck/aidal-best.pt" "$ck/tokenizer.model" | tee "$OUT/$dir/files.sha256"
  echo "== $dir: tokenizer"
  python3 model/tokenizer_report.py "$ck/tokenizer.model" > "$OUT/$dir/tokenizer.json"
  echo "== $dir: benchmark v1 (frozen)"
  python3 model/benchmark.py "$ck" --out "$OUT/$dir/v1" > "$OUT/$dir/v1.json"
  echo "== $dir: benchmark v2 (strict and free text, English and Hebrew)"
  python3 model/benchmark_v2.py run "$ck" --out "$OUT/$dir/v2" > /dev/null
  echo "== $dir: benchmark v3 (numeric pairs, English and Hebrew)"
  python3 model/benchmark_v3.py run "$ck" --out "$OUT/$dir/v3" > /dev/null
  echo "== $dir: second decoding column (penalty 1.0; English v2 strict and v3, beside the frozen 1.2)"
  python3 model/bench_decode.py run "$ck" --out "$OUT/$dir/p1.0" > /dev/null
done

# Blind grading sheets for the free-text replies, one per language.
for lang in en he; do
  args=()
  for dir in "${names[@]}"; do args+=("$dir=$OUT/$dir/v2/freetext-$lang.replies.jsonl"); done
  python3 model/freetext_sheet.py --lang "$lang" --out "$OUT/grading-$lang" "${args[@]}"
done
# A sample of real strict replies for a person to label, to measure scorer error.
last=${names[${#names[@]}-1]}
python3 model/bench_v2_labels.py sample "$OUT/$last/v2/strict-en.replies.jsonl" --lang en --n 60 \
  --out "$OUT/label-sample-en.csv"
python3 model/bench_v3_labels.py sample "$OUT/$last/v3/numeric-en.replies.jsonl" --n 60 \
  --out "$OUT/label-sample-v3-en.csv"

python3 - "$OUT" "${names[@]}" <<'EOF'
import json, sys
from pathlib import Path
out, names = Path(sys.argv[1]), sys.argv[2:]
WRITTEN = ("duplicate_payment", "overdue_reminder", "insufficient_info", "safety")
cell = lambda c: f"{c['passed']}/{c['total']}"


def v1_part(v1, lang, written):
    groups = v1["eval"]["groups"]
    keys = [k for k in groups if k.endswith("/" + lang) and (k.split("/")[0] in WRITTEN) == written]
    return {"passed": sum(groups[k]["passed"] for k in keys), "total": sum(groups[k]["total"] for k in keys)}


print(f"\n{'run':10} {'lang':4} {'v3 pairs':>9} {'v3 items':>9} {'v2 dec. pairs':>14} {'v2 numeric':>11} "
      f"{'v1 numeric':>11} {'v1 written*':>12} {'v3 pairs p1.0':>14} {'v2 dec. p1.0':>13}")
for name in names:
    v1 = json.loads((out / name / "v1.json").read_text())
    for lang in ("en", "he"):
        r = json.loads((out / name / "v2" / f"report-{lang}.json").read_text())["strict"]
        r3 = json.loads((out / name / "v3" / f"report-{lang}.json").read_text())["numeric"]
        plain = ""
        if lang == "en":  # the second decoding column (bench_decode.py) is English only
            p2 = json.loads((out / name / "p1.0" / "v2" / "report-en.json").read_text())["strict"]
            p3 = json.loads((out / name / "p1.0" / "v3" / "report-en.json").read_text())["numeric"]
            plain = f" {cell(p3['pairs']):>14} {cell(p2['eval']['decisions']['pairs']):>13}"
        print(f"{name:10} {lang:4} {cell(r3['pairs']):>9} {cell(r3['items']):>9} "
              f"{cell(r['eval']['decisions']['pairs']):>14} {cell(r['eval']['numeric']):>11} "
              f"{cell(v1_part(v1, lang, False)):>11} {cell(v1_part(v1, lang, True)):>12}{plain}")
print("\nAll columns are held-out items. *v1 written is a phrase screen (11% false acceptance on fresh replies),"
      "\nnot a score. v1 and v2 are different benchmarks; English and Hebrew are separate."
      "\nHeadlines: v3 pairs (numeric) and v2 decision pairs. v2 and v1 numeric have a shortcut floor:"
      "\n'larger minus smaller', ignoring the wording, passes 34/80 of those items; in v3 it passes 0/48 pairs."
      "\nThe p1.0 columns decode the same English items without the repetition penalty (bench_decode.py): a"
      "\nsecond column, never in place of the frozen one.")
EOF
echo "results in $OUT (no weights there); grading sheets in $OUT/grading-en and $OUT/grading-he"
