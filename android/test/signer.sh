#!/usr/bin/env bash
# Fable's engineering review: an interrupted first build left a password without a keystore, and every
# later build then failed in apksigner. Runs without the Android SDK: keytool is replaced by a stub.
set -euo pipefail
cd "$(dirname "$0")/.."
source signer.sh
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin"
# Like the real keytool, the stub refuses a keystore file that already exists (it cannot open it with a new password).
printf '#!/bin/sh\nwhile [ "$1" != "-keystore" ]; do shift; done; if [ -e "$2" ]; then echo "keytool error: keystore exists" >&2; exit 1; fi; echo key > "$2"\n' > "$tmp/bin/keytool"
chmod +x "$tmp/bin/keytool"
PATH="$tmp/bin:$PATH"
fail() { echo "signer test failed: $*" >&2; exit 1; }
ensure_signer "$tmp/a" >/dev/null && [[ -s "$tmp/a/aidealai.p12" && -s "$tmp/a/password" ]] || fail "first run"
before=$(cat "$tmp/a/password"); ensure_signer "$tmp/a" >/dev/null
[[ "$(cat "$tmp/a/password")" == "$before" ]] || fail "an existing signer was replaced"
mkdir -p "$tmp/b"; echo stale > "$tmp/b/password"
ensure_signer "$tmp/b" >/dev/null && [[ -s "$tmp/b/aidealai.p12" && "$(cat "$tmp/b/password")" != stale ]] || fail "half-made signer"
mkdir -p "$tmp/c"; echo key > "$tmp/c/aidealai.p12"
if ensure_signer "$tmp/c" 2>/dev/null; then fail "a keystore without its password was accepted"; fi
[[ -e "$tmp/c/aidealai.p12" ]] || fail "a keystore was deleted"
# GPT's review: a build cut off after keytool wrote the temporary keystore but before the rename
mkdir -p "$tmp/d"; echo stale > "$tmp/d/password"; echo half > "$tmp/d/aidealai.p12.part"
ensure_signer "$tmp/d" >/dev/null 2>&1 && [[ "$(cat "$tmp/d/aidealai.p12")" == key && ! -e "$tmp/d/aidealai.p12.part" ]] || fail "left-over temporary keystore with a password"
mkdir -p "$tmp/e"; echo half > "$tmp/e/aidealai.p12.part"
ensure_signer "$tmp/e" >/dev/null 2>&1 && [[ "$(cat "$tmp/e/aidealai.p12")" == key && ! -e "$tmp/e/aidealai.p12.part" ]] || fail "left-over temporary keystore alone"
# A keytool failure must stop the function even where the caller has turned set -e off
mkdir -p "$tmp/f"; printf '#!/bin/sh\nexit 1\n' > "$tmp/bin/keytool"
if ensure_signer "$tmp/f" >/dev/null 2>&1; then fail "a failed keytool was reported as success"; fi
[[ ! -e "$tmp/f/aidealai.p12" ]] || fail "a failed keytool left a keystore"
echo "signer checks passed"
