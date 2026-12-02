#!/usr/bin/env bash
# Tests of how the kit carries keys and settings (lib.sh merge_keys, drop_env_keys, warn_missing_keys; deploy.sh
# KEY_NAMES; compose.yaml's environment), against a temporary sentinel.env. No server, no secrets: every value is made
# up. Needs python3; the compose check also needs Docker Compose (skipped without it).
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
# An upload exactly as deploy.sh builds it from a keys file on the Mac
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
# the keys file on the Mac (values made up)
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
RETIRED_KEY_DIGESTS="$real_digests"

section "4. warn_missing_keys"
fresh_env
run warn1 warn_missing_keys
check "no warning with the client key and the email key set" sh -c "[ '$RC' = 0 ] && [ ! -s '$T/warn1.out' ]"
printf "SENTINEL_HOSTNAME='sentinel.example.test'\nEMAIL_BACKEND='anymail.backends.resend.EmailBackend'\n" > "$ENV_FILE"
run warn2 warn_missing_keys
check "warns about a missing client key, by name" grep -q 'WARNING: BEESOFT_SOCIAL_API_KEY is not set' "$T/warn2.out"
check "warns about a missing email key" grep -q 'WARNING: RESEND_API_KEY is not set' "$T/warn2.out"
check "a warning, not a stop" test "$RC" = 0

section "5. compose.yaml: the environment the API and the worker get"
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
else
  echo "  (skipped: no Docker Compose)"
fi

printf '\n%s passed, %s failed\n' "$PASS" "$FAIL"
[ "$FAIL" = 0 ]
