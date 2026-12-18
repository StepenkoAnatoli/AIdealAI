#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/check
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/check src/{LocalAI,Weights,Civilization}.java test/{Checks,Exercise,Priorities}.java
java -cp build/check io.github.stepenkoanatoli.aidealai.Checks
if [[ "$#" -gt 0 ]]; then
  bash native/build.sh host
  for weight in "$@"; do
    java -Djava.library.path="$PWD/build/host" -cp build/check io.github.stepenkoanatoli.aidealai.Exercise "$weight"
  done
  java -Djava.library.path="$PWD/build/host" -cp build/check io.github.stepenkoanatoli.aidealai.Priorities "$@"
fi
