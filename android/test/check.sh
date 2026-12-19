#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/check
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/check src/{LocalAI,TrialWeights,ChatWeights,Weights,Outlook,GoalWeights,GoalAdapter,GoalWords,GoalExamples,Memory,Knowledge,Reasoning,Conversation,Economy,Generations,Horizon,Civilization}.java test/{Futures,PhoneModels,Scenarios,AdapterChecks,Systems,Lifetimes,LongRun,Remember,Checks,Exercise,Priorities,Learn,Ballots,Export,Replay}.java
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Checks
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.AdapterChecks
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Systems
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Scenarios > build/scenarios.csv
diff -u test/scenarios.csv build/scenarios.csv
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Remember
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Lifetimes > build/lifetimes.csv
diff -u test/lifetimes.csv build/lifetimes.csv
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.LongRun
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Learn
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Replay
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Futures
if [[ "$#" -gt 0 ]]; then
  bash native/build.sh host
  for weight in "$@"; do
    java -Djava.library.path="$PWD/build/host" -cp build/check io.github.stepenkoanatoli.aidealai.Exercise "$weight"
  done
  java -Djava.library.path="$PWD/build/host" -cp build/check io.github.stepenkoanatoli.aidealai.Priorities "$@"
fi
