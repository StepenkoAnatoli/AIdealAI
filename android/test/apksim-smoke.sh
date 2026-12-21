#!/usr/bin/env bash
# Android smoke test without an emulator or KVM, via Google's apksim/droidsim
# (hidden in the Android CLI, Dec 2026; experimental, no Play services/camera).
# Installs the APK, launches MainActivity, asserts it is RESUMED and visible,
# taps once, and asserts it is still resumed (no crash).
#
#   curl -fsSL https://dl.google.com/android/cli/latest/linux_x86_64/install.sh | bash
#   bash android/test/apksim-smoke.sh [path-to.apk]
set -euo pipefail
APK="${1:-android/releases/AIdealAI-1.0.1.apk}"
PKG="io.github.stepenkoanatoli.aidealai"
PORT="${APKSIM_PORT:-5585}"
ADB="${ADB:-adb}"
export ANDROID_CLI_APKSIM=1

android --no-metrics apksim -- adbd --port "$PORT" --headless --instance aidal-smoke &
SIM_PID=$!
trap 'kill $SIM_PID 2>/dev/null || true' EXIT
for _ in $(seq 1 30); do
  "$ADB" connect "127.0.0.1:$PORT" >/dev/null 2>&1 && break
  sleep 2
done
A=("$ADB" -s "127.0.0.1:$PORT")
"${A[@]}" install -r "$APK"
"${A[@]}" shell am start -n "$PKG/.MainActivity"
sleep 8
"${A[@]}" shell dumpsys activity activities | grep -q "mResumedActivity.*$PKG/.MainActivity.*RESUMED"
"${A[@]}" shell input tap 540 1200
sleep 3
"${A[@]}" shell dumpsys activity activities | grep -q "mResumedActivity.*$PKG/.MainActivity.*RESUMED"
echo "apksim smoke: PASS ($PKG resumed, visible, survived tap)"
