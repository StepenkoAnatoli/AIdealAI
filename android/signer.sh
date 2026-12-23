# Sourced by build.sh: make the local signer once, and recover from a first run cut off half way.
# Never ship these files as application assets.
ensure_signer() {
    local keys="$1"
    if [[ -e "$keys/password" && ! -e "$keys/aidealai.p12" ]]; then
        # An interrupted first build wrote the password but no keystore; no key exists yet, so start again.
        echo "removing $keys/password, left by an interrupted first build (it has no keystore)"
        rm -f "$keys/password"
    fi
    if [[ -e "$keys/aidealai.p12" && ! -e "$keys/password" ]]; then
        echo "$keys/aidealai.p12 has no password file. Restore $keys/password, or remove $keys to make a new" \
             "signer (phones with the old app then need to uninstall it first)." >&2
        return 1
    fi
    if [[ -e "$keys/aidealai.p12" ]]; then
        # An existing signer must open with its password under the alias apksigner uses. Nothing is
        # deleted when it does not: the key may be the only one that can update installed apps.
        if ! keytool -list -keystore "$keys/aidealai.p12" -storetype PKCS12 -storepass:file "$keys/password" \
                -alias aidealai >/dev/null 2>&1; then
            echo "$keys/aidealai.p12 does not open with $keys/password under the alias aidealai. Restore the" \
                 "matching password, or remove $keys to make a new signer (phones with the old app then need" \
                 "to uninstall it first)." >&2
            return 1
        fi
        return 0
    fi
    if [[ ! -e "$keys/aidealai.p12" ]]; then
        (
            umask 077
            mkdir -p "$keys"
            # a temporary keystore from a cut-off build is never used: keytool would refuse it
            rm -f "$keys/aidealai.p12.part"
            python3 -c 'import secrets; print(secrets.token_hex(32))' > "$keys/password" || exit 1
            keytool -genkeypair -noprompt -keystore "$keys/aidealai.p12.part" -storetype PKCS12 \
                -storepass:file "$keys/password" -alias aidealai -keyalg RSA -keysize 3072 \
                -validity 10950 -dname "CN=AIdealAI Android App" || { rm -f "$keys/aidealai.p12.part"; exit 1; }
            mv "$keys/aidealai.p12.part" "$keys/aidealai.p12"
        ) || return 1
    fi
}
