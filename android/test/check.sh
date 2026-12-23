#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/check
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/check src/{Outlook,GoalWords,GoalExamples,Memory,Knowledge,Reasoning,Conversation,Economy,Generations,Horizon,Civilization}.java test/{Futures,Scenarios,AdapterChecks,Systems,Lifetimes,LongRun,Remember,Checks,Learn,Export,Replay}.java
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.Checks
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.AdapterChecks
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.Systems
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.Scenarios > build/scenarios.csv
diff -u test/scenarios.csv build/scenarios.csv
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.Remember
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.Lifetimes > build/lifetimes.csv
diff -u test/lifetimes.csv build/lifetimes.csv
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.LongRun
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.Learn
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.Replay
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidal.Futures
