#!/usr/bin/env bash
set -eu
base=$(realpath "$1")
cd "$(dirname "$0")/.."
mkdir -p build/duel
javac -encoding UTF-8 -d build/duel src/{Weights,ChatWeights,TrialWeights,LocalAI}.java dialogue/Duel.java
java -Djava.library.path="$PWD/build/host" -cp build/duel io.github.stepenkoanatoli.aidealai.Duel "$base" "$2"
