#!/usr/bin/env bash
# Tests of how the kit carries keys and settings (lib.sh merge_keys, drop_env_keys, retired_keys_in, warn_missing_keys,
# dc(); deploy.sh KEY_NAMES and check_keys_file; compose.yaml's environment, and compose.efms.yaml), against a temporary
# sentinel.env. No server, no secrets: every value is made up. Needs python3; the compose checks also need Docker
# Compose (skipped without it).
#   bash deploy/tests/keys-test.sh
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
TESTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KIT_DIR="$(dirname "$TESTS")"
T="$(mktemp -d "${TMPDIR:-/tmp}/keys-test.XXXXXX")"
trap 'rm -rf "$T"' EXIT
PASS=0 FAIL=0 RC=0

ok()    { PASS=$((PASS + 1)); printf '  \033[32mok\033[0m    %s\n' "$1"; }
bad()   { FAIL=$((FAIL + 1)); printf '  \033[31mFAIL\033[0m  %s\n' "$1"; }
check() { local what="$1"; shift; if "$@"; then ok "$what"; else bad "$what"; fi; }
section() { printf '\n\033[1m%s\033[0m\n' "$*"; }

# shellcheck source=../lib.sh
source "$KIT_DIR/lib.sh"
STATE="$T/state" ENV_FILE="$T/state/sentinel.env"
mkdir -p "$STATE"
KEY_NAMES="$(sed -n 's/^KEY_NAMES="\(.*\)"$/\1/p' "$KIT_DIR/deploy.sh")"

has()    { grep -q "^$1='$2'\$" "$ENV_FILE"; }
absent() { ! grep -q "^$1=" "$ENV_FILE"; }
mode600() { [ "$(python3 -c 'import os, sys; print(oct(os.stat(sys.argv[1]).st_mode & 0o777))' "$ENV_FILE")" = 0o600 ]; }
# A function of lib.sh as the server runs it (errexit on), in a subshell; status in RC, output in $T/<name>.out
run() {
  local name="$1"; shift
  RC=0
  ( "$@" ) > "$T/$name.out" 2>&1 &
  wait $! || RC=$?
}
fresh_env() {
  cat > "$ENV_FILE" <<'EOF'
DJANGO_SECRET_KEY='made-up-secret'
SENTINEL_HOSTNAME='sentinel.example.test'
BEESOFT_SOCIAL_API_KEY='bsa_old'
SENTINEL_AI_MODEL='bsa-ai-1'
EMAIL_BACKEND='anymail.backends.resend.EmailBackend'
RESEND_API_KEY='made-up-resend'
UNRELATED_SETTING='kept'
EOF
  chmod 600 "$ENV_FILE"
}
# An upload exactly as deploy.sh builds it from a keys file on the workstation
upload_from() {   # upload_from <keys file> > upload
  local pattern
  pattern="^($(echo "$KEY_NAMES" | tr ' ' '|'))="
  echo "# sentinel-keys: $KEY_NAMES"
  grep -E "$pattern" "$1" || true
}

section "1. deploy.sh KEY_NAMES"
check "KEY_NAMES read from deploy.sh" test -n "$KEY_NAMES"
for n in BEESOFT_SOCIAL_API_KEY SENTINEL_AI_MODEL SENTINEL_AI_DISCOVERY_MODEL SENTINEL_AI_SENTIMENT_MODEL \
         SENTINEL_AI_NARRATIVE_MODEL EMAIL_BACKEND RESEND_API_KEY DEFAULT_FROM_EMAIL ALERT_NOTIFICATION_EMAILS; do
  check "sends $n" grep -qw "$n" <<< "$KEY_NAMES"
done
check "does not send BEESOFT_SOCIAL_API_URL (compose.yaml has the default)" sh -c "! echo '$KEY_NAMES' | grep -qw BEESOFT_SOCIAL_API_URL"
check "has 9 names" test "$(echo "$KEY_NAMES" | wc -w | tr -d ' ')" = 9
owned=""
for n in $KEY_NAMES; do for o in $SERVER_OWNED_KEYS; do [ "$n" != "$o" ] || owned="$owned $n"; done; done
check "names no setting the server owns" test -z "$owned"
# shellcheck disable=SC2016  # the literal line of deploy.sh
check "deploy.sh writes the line merge_keys reads" grep -qF 'echo "# sentinel-keys: $KEY_NAMES"' "$KIT_DIR/deploy.sh"

section "2. merge_keys: the upload is authoritative for KEY_NAMES"
fresh_env
cat > "$T/keys-file" <<'EOF'
# the keys file on the workstation (values made up)
BEESOFT_SOCIAL_API_KEY='bsa_new'   # issued by clients.sh
EMAIL_BACKEND="anymail.backends.resend.EmailBackend"
DEFAULT_FROM_EMAIL='Sentinel Alerts <alerts@example.test>'
LOCAL_ONLY_SETTING=never-sent
EOF
upload_from "$T/keys-file" > "$T/upload"
check "the upload carries only KEY_NAMES" sh -c "! grep -q LOCAL_ONLY_SETTING '$T/upload'"
run merge merge_keys "$T/upload"
check "merge_keys succeeds" test "$RC" = 0
check "a sent key replaces the old value (quotes and comment stripped)" has BEESOFT_SOCIAL_API_KEY bsa_new
check "a sent value with double quotes is kept" has EMAIL_BACKEND anymail.backends.resend.EmailBackend
check "a new key is added" has DEFAULT_FROM_EMAIL 'Sentinel Alerts <alerts@example.test>'
check "a listed key the upload lacks is removed (a pin)" absent SENTINEL_AI_MODEL
check "a listed key the upload lacks is removed (email)" absent RESEND_API_KEY
check "the removal names the keys" grep -q 'removed from sentinel.env: RESEND_API_KEY SENTINEL_AI_MODEL' "$T/merge.out"
check "an unlisted setting is kept" has UNRELATED_SETTING kept
check "server-owned settings are kept" sh -c "grep -q \"^DJANGO_SECRET_KEY='made-up-secret'\" '$ENV_FILE' && grep -q '^SENTINEL_HOSTNAME=' '$ENV_FILE'"
check "sentinel.env stays mode 0600" mode600
check "no value is printed" sh -c "! grep -q -e bsa_new -e made-up '$T/merge.out'"

fresh_env
printf "BEESOFT_SOCIAL_API_KEY='bsa_by_hand'\n" > "$T/by-hand"
run byhand merge_keys "$T/by-hand"
check "a file without the sentinel-keys line is merged as it is" sh -c "[ '$RC' = 0 ] && grep -q \"^BEESOFT_SOCIAL_API_KEY='bsa_by_hand'\" '$ENV_FILE' && grep -q '^SENTINEL_AI_MODEL=' '$ENV_FILE'"

fresh_env
cp "$ENV_FILE" "$T/before"
printf "# sentinel-keys: BEESOFT_SOCIAL_API_KEY DJANGO_SECRET_KEY\nBEESOFT_SOCIAL_API_KEY='bsa_x'\n" > "$T/owned"
run owned merge_keys "$T/owned"
check "an upload claiming a server-owned setting is refused, nothing merged" \
  sh -c "[ '$RC' != 0 ] && grep -q 'which this server owns' '$T/owned.out' && cmp -s '$ENV_FILE' '$T/before'"
printf "# sentinel-keys: BEESOFT_SOCIAL_API_KEY bad-name\nBEESOFT_SOCIAL_API_KEY='bsa_x'\n" > "$T/badname"
run badname merge_keys "$T/badname"
check "an upload with a malformed name is refused, nothing merged" sh -c "[ '$RC' != 0 ] && cmp -s '$ENV_FILE' '$T/before'"

fresh_env
cp "$ENV_FILE" "$T/before"
printf "# sentinel-keys: %s\nBEESOFT_SOCIAL_API_KEY='bsa_x'\nDJANGO_SECRET_KEY='overwritten'\n" "$KEY_NAMES" > "$T/body-owned"
run bodyowned merge_keys "$T/body-owned"
check "a body line setting a server-owned setting is refused, nothing merged" \
  sh -c "[ '$RC' != 0 ] && grep -q 'DJANGO_SECRET_KEY, which this server owns' '$T/bodyowned.out' && cmp -s '$ENV_FILE' '$T/before'"
printf "BEESOFT_SOCIAL_API_KEY='bsa_x'\nSENTINEL_HOSTNAME='elsewhere.example.test'\n" > "$T/byhand-owned"
run byhandowned merge_keys "$T/byhand-owned"
check "... also in a file made by hand (no sentinel-keys line)" sh -c "[ '$RC' != 0 ] && cmp -s '$ENV_FILE' '$T/before'"
printf "# sentinel-keys:\nBEESOFT_SOCIAL_API_KEY='bsa_x'\n" > "$T/nonames"
run nonames merge_keys "$T/nonames"
check "a sentinel-keys line naming nothing is refused, nothing merged" sh -c "[ '$RC' != 0 ] && cmp -s '$ENV_FILE' '$T/before'"
printf "# sentinel-keys: BEESOFT_SOCIAL_API_KEY\nBEESOFT_SOCIAL_API_KEY='bsa_new'\nUNRELATED_SETTING='changed'\nSMUGGLED='x'\n" > "$T/body-extra"
run bodyextra merge_keys "$T/body-extra"
check "only the names of the sentinel-keys line are taken" \
  sh -c "[ '$RC' = 0 ] && grep -q \"^BEESOFT_SOCIAL_API_KEY='bsa_new'\" '$ENV_FILE' && grep -q \"^UNRELATED_SETTING='kept'\" '$ENV_FILE' && ! grep -q '^SMUGGLED=' '$ENV_FILE'"
check "... and the others are named as ignored" grep -q 'ignored (not named in its sentinel-keys line): SMUGGLED UNRELATED_SETTING' "$T/bodyextra.out"

section "3. drop_env_keys: retired settings, identified by the sha256 of their names"
count=0 malformed=0
for d in $RETIRED_KEY_DIGESTS; do count=$((count + 1)); [[ "$d" =~ ^[0-9a-f]{64}$ ]] || malformed=$((malformed + 1)); done
check "RETIRED_KEY_DIGESTS: 8 sha256 digests" sh -c "[ $count = 8 ] && [ $malformed = 0 ]"
live="$KEY_NAMES $SERVER_OWNED_KEYS $(sed -n 's/.*\${\([A-Z_][A-Z0-9_]*\)[:?}-].*/\1/p' "$KIT_DIR/compose.yaml" "$KIT_DIR/compose.standalone.yaml" | sort -u | tr '\n' ' ')"
# shellcheck disable=SC2086  # one argument per name
clash="$(python3 - "$RETIRED_KEY_DIGESTS" $live <<'PY'
import hashlib, sys
retired = set(sys.argv[1].split())
print(" ".join(n for n in sys.argv[2:] if hashlib.sha256(n.encode()).hexdigest() in retired))
PY
)"
check "no setting compose.yaml, KEY_NAMES or the server uses is retired" test -z "$clash"
real_digests="$RETIRED_KEY_DIGESTS"
RETIRED_KEY_DIGESTS="$(python3 -c 'import hashlib; print(" ".join(hashlib.sha256(n.encode()).hexdigest() for n in ("OLD_ONE_KEY", "OLD_TWO_MODEL")))')"
fresh_env
printf "OLD_ONE_KEY='made-up'\nOLD_TWO_MODEL='made-up'\n" >> "$ENV_FILE"
run drop1 drop_env_keys
check "retired settings are removed" sh -c "[ '$RC' = 0 ] && ! grep -q -e '^OLD_ONE_KEY=' -e '^OLD_TWO_MODEL=' '$ENV_FILE'"
check "and named in the output" grep -q 'removed from sentinel.env: OLD_ONE_KEY OLD_TWO_MODEL' "$T/drop1.out"
check "everything else is kept" sh -c "grep -q \"^BEESOFT_SOCIAL_API_KEY='bsa_old'\" '$ENV_FILE' && grep -q '^UNRELATED_SETTING=' '$ENV_FILE' && grep -q '^DJANGO_SECRET_KEY=' '$ENV_FILE'"
check "sentinel.env stays mode 0600" mode600
cp "$ENV_FILE" "$T/after-drop"
run drop2 drop_env_keys
check "a second run changes nothing and says nothing (idempotent)" sh -c "[ '$RC' = 0 ] && cmp -s '$ENV_FILE' '$T/after-drop' && [ ! -s '$T/drop2.out' ]"
check "retired_keys_in: none left in sentinel.env" test -z "$(retired_keys_in)"
printf "export OLD_TWO_MODEL=x\nOLD_ONE_KEY=''\nOTHER=1\n" > "$T/upload-old"
check "retired_keys_in: names them in the files given (dc.sh retired-keys, update.sh's rollback warning)" \
  test "$(retired_keys_in "$ENV_FILE" "$T/upload-old" "$T/no-such-file")" = "OLD_ONE_KEY OLD_TWO_MODEL"
RETIRED_KEY_DIGESTS="$real_digests"
check "the digests are on lines marked for the secret scanner (gitleaks:allow), one each" \
  test "$(grep -c '^RETIRED_KEY_DIGESTS+=" [0-9a-f]\{64\}" *# gitleaks:allow$' "$KIT_DIR/lib.sh")" = 8

section "4. warn_missing_keys"
fresh_env
run warn1 warn_missing_keys
check "no warning with the client key and the email key set" sh -c "[ '$RC' = 0 ] && [ ! -s '$T/warn1.out' ]"
printf "SENTINEL_HOSTNAME='sentinel.example.test'\nEMAIL_BACKEND='anymail.backends.resend.EmailBackend'\n" > "$ENV_FILE"
run warn2 warn_missing_keys
check "warns about a missing client key, by name" grep -q 'WARNING: BEESOFT_SOCIAL_API_KEY is not set' "$T/warn2.out"
check "warns about a missing email key" grep -q 'WARNING: RESEND_API_KEY is not set' "$T/warn2.out"
check "a warning, not a stop" test "$RC" = 0

section "5. deploy.sh check_keys_file: the keys file before --keys sends it"
eval "$(sed -n '/^check_keys_file() {/,/^}/p' "$KIT_DIR/deploy.sh")"
check "check_keys_file read from deploy.sh" sh -c "$(declare -f check_keys_file) >/dev/null"
keysfile() {   # keysfile <mode> [line...]: a keys file on the workstation
  rm -f "$T/keys.mac"; printf '%s\n' "${@:2}" > "$T/keys.mac"; chmod "$1" "$T/keys.mac"
}
keysfile 600 "BEESOFT_SOCIAL_API_KEY='bsa_made_up'" "EMAIL_BACKEND=x"
run kf1 check_keys_file "$T/keys.mac" 0 0
check "owner-only, with the client key: accepted, silently" sh -c "[ '$RC' = 0 ] && [ ! -s '$T/kf1.out' ]"
keysfile 644 "BEESOFT_SOCIAL_API_KEY='bsa_made_up'"
run kf2 check_keys_file "$T/keys.mac" 0 0
check "readable by others (0644): refused" sh -c "[ '$RC' != 0 ] && grep -q 'not owner-only' '$T/kf2.out'"
keysfile 640 "BEESOFT_SOCIAL_API_KEY='bsa_made_up'"
run kf3 check_keys_file "$T/keys.mac" 0 0
check "readable by the group (0640): refused" test "$RC" != 0
keysfile 600 "EMAIL_BACKEND=x"
run kf4 check_keys_file "$T/keys.mac" 0 0
check "no client key: --keys refused (it would remove the server's)" sh -c "[ '$RC' != 0 ] && grep -q -- '--remove-missing' '$T/kf4.out'"
keysfile 600 "BEESOFT_SOCIAL_API_KEY=''"
run kf5 check_keys_file "$T/keys.mac" 0 0
check "an empty client key: refused too" test "$RC" != 0
keysfile 600 "EMAIL_BACKEND=x"
run kf6 check_keys_file "$T/keys.mac" 0 1
check "no client key with --remove-missing: allowed, with a warning" sh -c "[ '$RC' = 0 ] && grep -q 'WARNING' '$T/kf6.out'"
run kf7 check_keys_file "$T/keys.mac" 1 0
check "no client key on the first install: allowed, with a warning" sh -c "[ '$RC' = 0 ] && grep -q 'WARNING' '$T/kf7.out'"
run kf8 check_keys_file "$T/no-such-keys-file" 0 0
check "no keys file: refused" test "$RC" != 0
check "deploy.sh checks the keys file before the bundle and the upload" python3 - "$KIT_DIR/deploy.sh" <<'PY'
import sys
text = open(sys.argv[1]).read()
main = text[text.index("main() {"):]
assert main.index("check_keys_file \"$KEYS_FILE\"") < main.index("make_bundle.sh") < main.index('"${SCP[@]}"')
PY

section "6. compose.yaml: the environment the API and the worker get"
if docker compose version >/dev/null 2>&1; then
  printf "SENTINEL_HOSTNAME='sentinel.example.test'\nDJANGO_SECRET_KEY='x'\nFIELD_ENCRYPTION_KEY='x'\nPOSTGRES_PASSWORD='x'\nBEESOFT_SOCIAL_API_KEY='bsa_made_up'\nSENTINEL_AI_SENTIMENT_MODEL='bsa-ai-2'\n" > "$T/compose.env"
  # As dc() runs it, sentinel.env authoritative: here with no variable of this shell at all
  compose_config() {
    env -i HOME="$HOME" PATH="$PATH" docker compose -p keys-test --project-directory "$KIT_DIR" \
      --env-file "$T/compose.env" -f "$KIT_DIR/compose.yaml" config --format json
  }
  compose_config > "$T/config.json" 2> "$T/config.err" || { bad "docker compose config failed"; cat "$T/config.err"; }
  envof() {   # envof <service> <name>: the value compose gives it ("<unset>" if none)
    python3 -c 'import json, sys; e = json.load(open(sys.argv[1]))["services"][sys.argv[2]]["environment"]; print(e.get(sys.argv[3], "<unset>"))' \
      "$T/config.json" "$1" "$2" 2>/dev/null || echo "<no config>"
  }
  for svc in api worker migrate; do
    check "$svc: BEESOFT_SOCIAL_API_URL defaults to https://social-api.beesoft.com.ng" test "$(envof "$svc" BEESOFT_SOCIAL_API_URL)" = https://social-api.beesoft.com.ng
    check "$svc: BEESOFT_SOCIAL_API_KEY from sentinel.env" test "$(envof "$svc" BEESOFT_SOCIAL_API_KEY)" = bsa_made_up
    check "$svc: a pin from sentinel.env, the others empty" \
      sh -c "[ '$(envof "$svc" SENTINEL_AI_SENTIMENT_MODEL)' = bsa-ai-2 ] && [ -z '$(envof "$svc" SENTINEL_AI_MODEL)' ]"
  done
  check "no timeout is passed (they are fixed in the code)" sh -c "! grep -q 'BEESOFT_SOCIAL_API_[A-Z_]*TIMEOUT' '$T/config.json'"
  printf "BEESOFT_SOCIAL_API_URL='http://beesoft-social-api:8080'\n" >> "$T/compose.env"
  compose_config > "$T/config.json" 2>/dev/null
  check "a BEESOFT_SOCIAL_API_URL in sentinel.env overrides the default" test "$(envof api BEESOFT_SOCIAL_API_URL)" = http://beesoft-social-api:8080
  netsof() {   # netsof <service>: its networks, space-separated
    python3 -c 'import json, sys; print(" ".join(sorted(json.load(open(sys.argv[1]))["services"][sys.argv[2]].get("networks") or {})))' \
      "$T/config.json" "$1" 2>/dev/null || echo "<no config>"
  }
  check "without the overlay, the API and the worker stay off the edge network" \
    sh -c "[ '$(netsof api)' = default ] && [ '$(netsof worker)' = default ]"

  section "7. compose.efms.yaml: the hairpin fallback (SENTINEL_BEESOFT_SOCIAL_API_INTERNAL=1)"
  sed -i.bak '/^BEESOFT_SOCIAL_API_URL=/d' "$T/compose.env" && rm -f "$T/compose.env.bak"
  env -i HOME="$HOME" PATH="$PATH" docker compose -p keys-test --project-directory "$KIT_DIR" --env-file "$T/compose.env" \
    -f "$KIT_DIR/compose.yaml" -f "$KIT_DIR/compose.efms.yaml" config --format json > "$T/config.json" 2> "$T/config.err" \
    || { bad "docker compose config with compose.efms.yaml failed"; cat "$T/config.err"; }
  for svc in api worker; do
    check "$svc: on the default and edge networks" test "$(netsof "$svc")" = "default edge"
    check "$svc: calls the service by its edge alias" test "$(envof "$svc" BEESOFT_SOCIAL_API_URL)" = http://beesoft-social-api:8080
    check "$svc: keeps its client key" test "$(envof "$svc" BEESOFT_SOCIAL_API_KEY)" = bsa_made_up
  done
  check "migrate, web, db and backup stay off the edge network" \
    sh -c "[ '$(netsof migrate)' = default ] && [ '$(netsof web)' = default ] && [ '$(netsof db)' = default ] && [ '$(netsof backup)' = default ]"
else
  echo "  (skipped: no Docker Compose)"
fi

section "8. dc(): which compose files it layers"
mkdir -p "$T/bin"
printf '#!/bin/sh\nprintf "%%s\\n" "$@"\n' > "$T/bin/docker" && chmod +x "$T/bin/docker"   # prints its arguments
dc_files() {   # the -f files dc() passes to docker compose, for the sentinel.env given on stdin
  cat > "$ENV_FILE"
  ( PATH="$T/bin:$PATH"; dc config ) | grep -A1 -x -- -f | grep -v -x -e -f -e -- | xargs -n1 basename | tr '\n' ' '
}
check "staging: compose.yaml only" test "$(printf "SENTINEL_FRONT_DOOR='efms'\n" | dc_files)" = "compose.yaml "
check "staging with SENTINEL_BEESOFT_SOCIAL_API_INTERNAL=1: and compose.efms.yaml" \
  test "$(printf "SENTINEL_FRONT_DOOR='efms'\nSENTINEL_BEESOFT_SOCIAL_API_INTERNAL='1'\n" | dc_files)" = "compose.yaml compose.efms.yaml "
check "production (standalone): compose.standalone.yaml, never compose.efms.yaml" \
  test "$(printf "SENTINEL_FRONT_DOOR='standalone'\nSENTINEL_BEESOFT_SOCIAL_API_INTERNAL='1'\n" | dc_files)" = "compose.yaml compose.standalone.yaml "

printf '\n%s passed, %s failed\n' "$PASS" "$FAIL"
[ "$FAIL" = 0 ]
