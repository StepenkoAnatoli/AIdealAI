#!/usr/bin/env bash
set -euo pipefail
mkdir -p build/audit
python3 evidence/audit.py "$1"
javac -encoding UTF-8 -d build/audit src/{Evidence,Reasoning,Memory}.java evidence/Audit.java
java -Xmx256m -cp build/audit io.github.stepenkoanatoli.aidealai.Audit
