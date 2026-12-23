#!/usr/bin/env bash
# Fable's engineering review: an interrupted first build left a password without a keystore, and every
# later build then failed in apksigner. Runs without the Android SDK: keytool is replaced by a stub.
set -euo pipefail
cd "$(dirname "$0")/.."
source signer.sh
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin"
# A stub keytool that, like the real one, refuses to create over an existing file, and whose -list
# succeeds only for a keystore it made with the same password and alias.
cat > "$tmp/bin/keytool" <<'STUB'
#!/usr/bin/env bash
mode=$1; shift
while (($#)); do
    case $1 in
        -keystore) store=$2; shift ;;
        -storepass:file) pass=$(cat "$2"); shift ;;
        -alias) alias=$2; shift ;;
    esac
    shift
done
if [[ $mode == -genkeypair ]]; then
    [[ -e $store ]] && { echo "keytool error: keystore exists" >&2; exit 1; }
    echo "key:$alias:$pass" > "$store"
elif [[ $mode == -list ]]; then
    [[ -f $store && "$(cat "$store")" == "key:$alias:$pass" ]] || { echo "keytool error: wrong password or alias" >&2; exit 1; }
else
    exit 2
fi
STUB
chmod +x "$tmp/bin/keytool"
PATH="$tmp/bin:$PATH"
fail() { echo "signer test failed: $*" >&2; exit 1; }
ensure_signer "$tmp/a" >/dev/null && [[ -s "$tmp/a/aidealai.p12" && -s "$tmp/a/password" ]] || fail "first run"
before=$(cat "$tmp/a/password"); ensure_signer "$tmp/a" >/dev/null
[[ "$(cat "$tmp/a/password")" == "$before" ]] || fail "an existing signer was replaced"
mkdir -p "$tmp/b"; echo stale > "$tmp/b/password"
ensure_signer "$tmp/b" >/dev/null && [[ -s "$tmp/b/aidealai.p12" && "$(cat "$tmp/b/password")" != stale ]] || fail "half-made signer"
mkdir -p "$tmp/c"; echo junk > "$tmp/c/aidealai.p12"
if ensure_signer "$tmp/c" 2>/dev/null; then fail "a keystore without its password was accepted"; fi
[[ -e "$tmp/c/aidealai.p12" ]] || fail "a keystore was deleted"
# GPT's review: a build cut off after keytool wrote the temporary keystore but before the rename
mkdir -p "$tmp/d"; echo stale > "$tmp/d/password"; echo half > "$tmp/d/aidealai.p12.part"
ensure_signer "$tmp/d" >/dev/null 2>&1 && [[ "$(cat "$tmp/d/aidealai.p12")" == "key:aidealai:$(cat "$tmp/d/password")" && ! -e "$tmp/d/aidealai.p12.part" ]] || fail "left-over temporary keystore with a password"
mkdir -p "$tmp/e"; echo half > "$tmp/e/aidealai.p12.part"
ensure_signer "$tmp/e" >/dev/null 2>&1 && [[ "$(cat "$tmp/e/aidealai.p12")" == "key:aidealai:$(cat "$tmp/e/password")" && ! -e "$tmp/e/aidealai.p12.part" ]] || fail "left-over temporary keystore alone"
# GPT's review of 2c8f79d: an existing keystore was used without checking it opens with the stored
# password under the alias apksigner signs with. A mismatch fails, and nothing is deleted.
ensure_signer "$tmp/a" >/dev/null || fail "a valid signer was refused"
cp "$tmp/a/password" "$tmp/a/password.good"; echo wrong > "$tmp/a/password"
if ensure_signer "$tmp/a" 2>/dev/null; then fail "a keystore that the password does not open was accepted"; fi
[[ -e "$tmp/a/aidealai.p12" && "$(cat "$tmp/a/password")" == wrong ]] || fail "a refused signer was changed"
mv "$tmp/a/password.good" "$tmp/a/password"
mkdir -p "$tmp/g"; echo pw > "$tmp/g/password"; echo "key:other:pw" > "$tmp/g/aidealai.p12"
if ensure_signer "$tmp/g" 2>/dev/null; then fail "a keystore without the aidealai alias was accepted"; fi
# A keytool failure must stop the function even where the caller has turned set -e off
mkdir -p "$tmp/f"; printf '#!/bin/sh\nexit 1\n' > "$tmp/bin/keytool"
if ensure_signer "$tmp/f" >/dev/null 2>&1; then fail "a failed keytool was reported as success"; fi
[[ ! -e "$tmp/f/aidealai.p12" ]] || fail "a failed keytool left a keystore"
echo "signer checks passed"
