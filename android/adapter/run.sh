#!/usr/bin/env bash
# Usage: bash android/adapter/run.sh /absolute/path/Qwen3-0.6B-Q4_K_M.gguf [train|score|cold|fresh|contrast]
set -euo pipefail
base="${1:?Pass the path to the 0.6B base}"
mode="${2:-score}"
[[ "$base" == /* ]] || base="$PWD/$base"
cd "$(dirname "$0")/.."
bash native/build.sh host
mkdir -p build/adapter
compile=(java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/adapter)
"${compile[@]}" src/{LocalAI,ChatWeights,Weights}.java adapter/Extract.java
run=(java -Djava.library.path="$PWD/build/host" -cp build/adapter)
extract=io.github.stepenkoanatoli.aidealai.Extract
case "$mode" in
    train)
        "${run[@]}" "$extract" "$base" adapter/train5.tsv build/train5.bin
        OPENBLAS_NUM_THREADS=1 python3 adapter/fit5.py
        ;;
    score|cold|fresh|contrast) ;;
    *) echo "Use train, score, fresh, contrast or cold"; exit 2 ;;
esac
split=test
if [[ "$mode" == fresh || "$mode" == contrast ]]; then split="$mode"; fi
"${compile[@]}" src/Goal{Adapter,Weights}.java adapter/Score.java
"${run[@]}" "-Dcold=$([[ $mode == cold ]] && echo true || echo false)" "$extract" "$base" "adapter/$split.tsv" "build/$mode.bin"
"${run[@]}" io.github.stepenkoanatoli.aidealai.Score "build/$mode.bin" "adapter/$split.tsv" > "build/$mode.csv"
