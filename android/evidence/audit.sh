#!/usr/bin/env bash
set -euo pipefail
# The inputs folder is resolved first, so a relative path works from anywhere; then work from android/.
inputs=$(cd "${1:?usage: bash android/evidence/audit.sh INPUTS_FOLDER}" && pwd)
cd "$(dirname "$0")/.."
mkdir -p build/audit
python3 evidence/audit.py "$inputs"
javac -encoding UTF-8 -d build/audit src/{Evidence,Reasoning,Memory}.java evidence/Audit.java
java -Xmx256m -cp build/audit io.github.stepenkoanatoli.aidealai.Audit
