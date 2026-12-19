#!/usr/bin/env bash
# A dependency directory keeps host-only test jars out of the APK.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${TEST_JARS:?Set to the absolute test dependency directory}"
: "${WEIGHTS:?Set to the absolute Qwen weights directory}"
: "${ANDROID_HOME:?Android SDK required}"
mkdir -p build/activity-tests build/screens
node package_library.cjs build/lessons.bin
jarpath=$(printf ':%s' "$TEST_JARS"/*.jar)
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/activity-tests \
  -cp "$ANDROID_HOME/platforms/android-35/android.jar$jarpath" \
  src/{Art,Chats,Outlook,GoalWeights,GoalAdapter,GoalWords,GoalExamples,Memory,Knowledge,Reasoning,Conversation,Economy,Generations,Horizon,Civilization,DashboardActivity,LocalAI,Evidence,TrialWeights,ChatWeights,MainActivity,Studio,Weights}.java test/AndroidCheck.java
java -Dscreens="$PWD/build/screens" -Xmx1200m -Djava.library.path="$PWD/build/host" \
  -Dweights="$WEIGHTS" -Drobolectric.dependency.dir="$TEST_JARS" -cp "build/activity-tests:$TEST_JARS/*" \
  org.junit.runner.JUnitCore io.github.stepenkoanatoli.aidealai.AndroidCheck
