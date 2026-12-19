#!/usr/bin/env bash
# Build a signed, multi-architecture APK with the official Android SDK.
set -euo pipefail
cd "$(dirname "$0")"
tools="${BUILD_TOOLS:-${ANDROID_HOME:-}/build-tools/35.0.0}"
android_jar="${ANDROID_JAR:-${ANDROID_HOME:-}/platforms/android-35/android.jar}"
keys="${AIDEAL_KEYS:-$HOME/.aidealai-android}"
out="${AIDEAL_OUT:-$PWD/build}"
test -x "$tools/aapt2" && test -f "$android_jar" || { echo 'Set ANDROID_HOME to an SDK with platform 35 and build tools 35.0.0.' >&2; exit 1; }
mkdir -p "$out"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/assets" "$tmp/compiled" "$tmp/dex"
python3 package_app.py "$tmp/assets/app.html"
node package_library.cjs "$tmp/assets/lessons.bin"
python3 evidence/build.py "$tmp/assets/atlas.html"
if [[ -n "${AIDEAL_NATIVE_APK:-}" ]]; then
  echo "bda20bdee3b5ce51eeb81d7235dc08d3ec1e6f509bb1a95cffbdcdd6323d4bbb  $AIDEAL_NATIVE_APK" | sha256sum -c -
  for file in llama-license.txt json-license.txt; do
    unzip -p "$AIDEAL_NATIVE_APK" "assets/$file" > "$tmp/assets/$file"
  done
fi
targets=(arm64 arm32 x86_64)
suffix=""
rename=()
case "${1:-release}" in
  release) ;;
  preview|emulator)
    rename=(--rename-manifest-package io.github.stepenkoanatoli.aidealai.v8)
    if [[ "$1" == emulator ]]; then targets=(x86_64); suffix="-x86_64"; fi ;;
  *) echo "Choose release, preview or emulator" >&2; exit 2 ;;
esac
for target in "${targets[@]}"; do
  case "$target" in
    arm64) abi=arm64-v8a ;;
    arm32) abi=armeabi-v7a ;;
    x86_64) abi=x86_64 ;;
  esac
  mkdir -p "$tmp/lib/$abi"
  if [[ -n "${AIDEAL_NATIVE_APK:-}" ]]; then
    unzip -p "$AIDEAL_NATIVE_APK" "lib/$abi/libaideal.so" > "$tmp/lib/$abi/libaideal.so"
  else
    bash native/build.sh "$target"
    cp "build/$target/libaideal-stripped.so" "$tmp/lib/$abi/libaideal.so"
    cp build/*-license.txt "$tmp/assets/"
  fi
done
"$tools/aapt2" compile --dir res -o "$tmp/resources.zip"
"$tools/aapt2" link "${rename[@]}" -I "$android_jar" --manifest AndroidManifest.xml -A "$tmp/assets" \
    -o "$tmp/app.apk" "$tmp/resources.zip"
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -source 8 -target 8 -g:none \
    -bootclasspath "$android_jar:$tools/core-lambda-stubs.jar" -d "$tmp/compiled" src/{MainActivity,DashboardActivity,Weights,LocalAI,Evidence,TrialWeights,ChatWeights,Outlook,GoalWeights,GoalAdapter,GoalWords,GoalExamples,Memory,Knowledge,Reasoning,Conversation,Economy,Generations,Horizon,Civilization,Art,Studio,Chats}.java
"$tools/d8" --release --min-api 26 --lib "$android_jar" --output "$tmp/dex" "$tmp"/compiled/io/github/stepenkoanatoli/aidealai/*.class
(cd "$tmp/dex" && zip -q -X -0 ../app.apk classes.dex)
(cd "$tmp" && zip -q -X -9 app.apk lib/*/libaideal.so)
"$tools/zipalign" -f 4 "$tmp/app.apk" "$tmp/aligned.apk"

# Create a unique local signer once. Never ship these files as application assets.
if [[ ! -e "$keys/aidealai.p12" && ! -e "$keys/password" ]]; then
    (
        umask 077
        mkdir -p "$keys"
        python3 -c 'import secrets; print(secrets.token_hex(32))' > "$keys/password"
        keytool -genkeypair -noprompt -keystore "$keys/aidealai.p12" -storetype PKCS12 \
            -storepass:file "$keys/password" -alias aidealai -keyalg RSA -keysize 3072 \
            -validity 10950 -dname "CN=AIdealAI Android App"
    )
fi
apk="$out/AIdealAI-0.008${suffix}.apk"
"$tools/apksigner" sign --ks "$keys/aidealai.p12" --ks-key-alias aidealai \
    --ks-pass "file:$keys/password" --v4-signing-enabled false --out "$apk" "$tmp/aligned.apk"
"$tools/apksigner" verify --verbose --print-certs "$apk"
"$tools/zipalign" -c 4 "$apk"
"$tools/aapt2" dump badging "$apk" | sed -n '1,12p'
sha256sum "$apk"
