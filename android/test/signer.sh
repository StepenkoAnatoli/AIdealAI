#!/usr/bin/env bash
# Fable's engineering review: an interrupted first build left a password without a keystore, and every
# later build then failed in apksigner. Runs without the Android SDK: keytool is replaced by a stub.
set -euo pipefail
cd "$(dirname "$0")/.."
source signer.sh
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin"
printf '#!/bin/sh\nwhile [ "$1" != "-keystore" ]; do shift; done; echo key > "$2"\n' > "$tmp/bin/keytool"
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
echo "signer checks passed"
