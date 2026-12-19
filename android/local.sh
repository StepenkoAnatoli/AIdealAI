#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! "${1:-}" =~ ^(0[.]6B|1[.]7B|4B|8B)$ ]]; then
  echo 'Run bash android/local.sh 1.7B (or 0.6B, 4B, 8B). First run downloads the selected model.'
  exit 2
fi
bash native/build.sh host
mkdir -p build/classes
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/classes \
  src/{LocalAI,ChatWeights,Economy,Generations,Civilization,Weights}.java desktop/Console.java test/Exercise.java
exec java -Djava.library.path="$PWD/build/host" -cp build/classes io.github.stepenkoanatoli.aidealai.Console "$1"
