#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/check
node package_library.cjs build/lessons.bin
node -e 'for(const r of require("../search/questions.json").questions)console.log([r.q,...r.lessons].join("\t"))' >build/queries.tsv
javac -encoding UTF-8 -d build/check src/{Knowledge,Reasoning,Conversation}.java test/Tools.java
java -Xmx180m -cp build/check io.github.stepenkoanatoli.aidealai.Tools
if [[ -n "${APK:-}" ]]; then
  javac -encoding UTF-8 -cp build/check -d build/check test/Packaged.java
  javac -encoding UTF-8 -cp build/check -d build/check src/Evidence.java test/EvidenceChecks.java
  java -cp build/check io.github.stepenkoanatoli.aidealai.EvidenceChecks "$APK"
  java -Xmx32m -cp build/check io.github.stepenkoanatoli.aidealai.Packaged "$APK"
fi
bash test/signer.sh
node --test test/package_library.test.cjs
