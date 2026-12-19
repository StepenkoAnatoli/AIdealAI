#!/usr/bin/env bash
set -euo pipefail
base=$(realpath "$1")
sources=$(realpath "$2")
cd "$(dirname "$0")/.."
mkdir -p build/dialogue
cp src/ChatWeights.java build/v7.java
python3 dialogue/extend7.py
python3 dialogue/public_eval.py "$sources/oasst.gz"
python3 dialogue/extend8.py "$sources"
javac -encoding UTF-8 -d build/dialogue src/{Weights,ChatWeights,LocalAI}.java dialogue/{Collect,Sample,Probe}.java
args=(-Dthreads=1 -Dcorpus=train8 -Djava.library.path="$PWD/build/host" -cp build/dialogue)
runner=io.github.stepenkoanatoli.aidealai.Collect
count=$(wc -l < build/train8.tsv)
pids=()
for i in 0 1 2 3;do
 java "${args[@]}" -Dpart=$i -Dstart=$((count*i/4)) -Dend=$((count*(i+1)/4)) "$runner" "$base" train8 >build/part$i.log 2>&1 &
 pids+=($!)
done
java "${args[@]}" "$runner" "$base" dev7 hebrew reason test talk external >build/dev8.log 2>&1
for pid in "${pids[@]}";do wait "$pid";done
python3 - <<'PY'
from pathlib import Path
with open('build/chat-train8.bin','wb') as out:
 for i in range(4):
    data=Path('build/chat-train8%d.bin'%i).read_bytes()
    n=4+4*int.from_bytes(data[:4],'big')
    if not i: head=data[:n];out.write(head)
    assert head==data[:n]
    out.write(data[n:])
PY
export OPENBLAS_NUM_THREADS=1 PRIOR=v7.java TRAIN=train8 RUN=8
python3 dialogue/fit.py
python3 dialogue/compare.py
