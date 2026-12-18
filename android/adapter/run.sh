#!/usr/bin/env bash
# Usage: bash android/adapter/run.sh /absolute/path/Qwen3-0.6B-Q4_K_M.gguf [train|score|cold]
set -euo pipefail
base="${1:?Pass the path to the 0.6B base}"
mode="${2:-score}"
[[ "$base" == /* ]] || base="$PWD/$base"
cd "$(dirname "$0")/.."
bash native/build.sh host
mkdir -p build/adapter
compile=(java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/adapter)
"${compile[@]}" src/{LocalAI,Weights}.java adapter/Extract.java
run=(java -Djava.library.path="$PWD/build/host" -cp build/adapter)
extract=io.github.stepenkoanatoli.aidealai.Extract
case "$mode" in
    train)
        "${run[@]}" "$extract" "$base" adapter/train.tsv build/train.bin
        OPENBLAS_NUM_THREADS=1 python3 adapter/train.py
        ;;
    score|cold) ;;
    *) echo "Use train, score or cold"; exit 2 ;;
esac
"${compile[@]}" src/Goal{Adapter,Weights}.java adapter/Score.java
"${run[@]}" "-Dcold=$([[ $mode == cold ]] && echo true || echo false)" "$extract" "$base" adapter/test.tsv "build/$mode.bin"
"${run[@]}" io.github.stepenkoanatoli.aidealai.Score "build/$mode.bin" > "build/$mode.csv"
