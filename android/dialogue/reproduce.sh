#!/usr/bin/env bash
# BASE, OASST and PRIOR are local inputs. See README.md for provenance.
set -euo pipefail
base=$(realpath "$1")
public=$(realpath "$2")
prior=$(realpath "$3")
cd "$(dirname "$0")/.."
mkdir -p build
cp "$prior" build/v5.java
export OPENBLAS_NUM_THREADS=1
bash native/build.sh host
python3 dialogue/expand.py
python3 dialogue/public_eval.py "$public"
bash dialogue/run.sh "$base" Collect train6 dev test external
python3 dialogue/fit.py
python3 dialogue/compare.py
bash dialogue/run.sh "$base" Sample >build/samples6.tsv
