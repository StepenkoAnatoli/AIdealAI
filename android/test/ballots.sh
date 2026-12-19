#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/ballots
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/ballots src/{LocalAI,ChatWeights,Weights,Economy,Generations,Civilization}.java test/Ballots.java
if [[ $# -gt 0 ]]; then bash native/build.sh host >&2; fi
java -Djava.library.path="$PWD/build/host" -cp build/ballots io.github.stepenkoanatoli.aidealai.Ballots "${WORLDS:-20}" "$@"
