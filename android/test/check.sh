#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/check
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/check src/{LocalAI,Weights,Civilization}.java test/{Checks,Exercise,Priorities,Learn,Ballots,Export,Replay}.java
java -cp build/check io.github.stepenkoanatoli.aidealai.Checks
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Learn
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Replay
if [[ "$#" -gt 0 ]]; then
  bash native/build.sh host
  for weight in "$@"; do
    java -Djava.library.path="$PWD/build/host" -cp build/check io.github.stepenkoanatoli.aidealai.Exercise "$weight"
  done
  java -Djava.library.path="$PWD/build/host" -cp build/check io.github.stepenkoanatoli.aidealai.Priorities "$@"
fi
