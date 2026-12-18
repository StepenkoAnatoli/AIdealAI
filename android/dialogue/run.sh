#!/usr/bin/env bash
set -euo pipefail
base="${1:?Give the path to the verified Qwen3 0.6B file}"
[[ "$base" = /* ]] || base="$PWD/$base"
shift
cd "$(dirname "$0")/.."
mkdir -p build/dialogue
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/dialogue src/{Weights,ChatWeights,LocalAI}.java dialogue/{Collect,Sample,Probe}.java
java -Djava.library.path="$PWD/build/host" -cp build/dialogue "io.github.stepenkoanatoli.aidealai.$1" "$base" "${@:2}"
