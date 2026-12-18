#!/usr/bin/env bash
# BASE, OASST and PRIOR are local inputs. See README.md for provenance.
set -euo pipefail
base=$(realpath "$1")
public=$(realpath "$2")
prior=$(realpath "$3")
cd "$(dirname "$0")/.."
mkdir -p build
cp "$prior" build/v6.java
export OPENBLAS_NUM_THREADS=1
bash native/build.sh host
cp build/v6.java src/ChatWeights.java
python3 dialogue/extend7.py
python3 dialogue/public_eval.py "$public"
bash dialogue/run.sh "$base" Collect train7 dev7 hebrew reason talk test external
python3 dialogue/fit.py
python3 dialogue/compare.py
bash dialogue/run.sh "$base" Sample >build/samples7.tsv
