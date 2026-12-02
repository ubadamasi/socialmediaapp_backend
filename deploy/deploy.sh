#!/usr/bin/env bash
# On the Mac: deploy Project Sentinel (backend + web console) to an environment, in one command.
#   bash deploy/deploy.sh [staging|production]          install the first time, update every time after
#   bash deploy/deploy.sh [staging|production] --keys   also send the BeeSoft Social API client key and the email keys
#                                                       (always sent the first time); use it after changing one
#   bash deploy/deploy.sh [staging|production] --follow <log>   watch a server-side run again
# Environments are deploy/environments/<name>.env (staging is the default). It makes the bundle (make_bundle.sh),
# uploads it, runs setup.sh or update.sh on the server, then copies the release's SBOMs back into
# compliance/evidence/releases/<version>/sbom/. The server-side run is detached from this connection and logged to
# /opt/sentinel/state/deploy-<time>.log, so a dropped connection does not stop it.
set -euo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$(git -C "$KIT" rev-parse --show-toplevel)"

say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
die() { printf '\033[31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

ENVIRONMENT=staging
case "${1:-}" in
  staging|production) ENVIRONMENT="$1"; shift ;;
esac
ENV_SETTINGS="$KIT/environments/$ENVIRONMENT.env"
[ -f "$ENV_SETTINGS" ] || die "no $ENV_SETTINGS"
if grep -Eq '^[A-Z_]+=.*<[^>]+>' "$ENV_SETTINGS"; then
  die "$ENV_SETTINGS still has placeholders (<...>): fill them in with the values NITDA ITD provides"
fi
# shellcheck source=environments/staging.env
source "$ENV_SETTINGS"
SSH=(ssh -i "$SENTINEL_SSH_KEY" -o IdentitiesOnly=yes -o BatchMode=yes -o ServerAliveInterval=30 "$SENTINEL_SSH")
SCP=(scp -q -i "$SENTINEL_SSH_KEY" -o IdentitiesOnly=yes -o BatchMode=yes)
KEYS_FILE="$BACKEND/${SENTINEL_KEYS_FILE:-.env}"

# The keys the server takes from the keys file; nothing else from that file leaves the Mac. The list is authoritative:
# a name on it that the keys file lacks is removed from the server's sentinel.env (lib.sh merge_keys), so a pin or key
# deleted here is deleted there. The service's address is not on it: compose.yaml has the default, and the rare
# exception (deploy/README.md) is set in the server's sentinel.env.
KEY_NAMES="BEESOFT_SOCIAL_API_KEY SENTINEL_AI_MODEL SENTINEL_AI_DISCOVERY_MODEL SENTINEL_AI_SENTIMENT_MODEL SENTINEL_AI_NARRATIVE_MODEL EMAIL_BACKEND RESEND_API_KEY DEFAULT_FROM_EMAIL ALERT_NOTIFICATION_EMAILS"

# Follow a detached server-side run to its end; its exit status becomes ours.
follow() {
  local log="$1"
  "${SSH[@]}" "for i in \$(seq 1 30); do [ -f '$log' ] && break; sleep 1; done
    [ -f '$log' ] || { echo 'no such log: $log' >&2; exit 2; }
    while [ ! -f '$log.rc' ]; do sleep 2; done & w=\$!
    tail -n +1 -F --pid=\$w '$log' 2>/dev/null
    exit \$(cat '$log.rc' 2>/dev/null || echo 1)"
}

main() {
  local send_keys=0
  case "${1:-}" in
    --keys)   send_keys=1 ;;
    --follow) follow "${2:?--follow needs the log path}"; exit ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    "") ;;
    *) die "unknown option $1" ;;
  esac

  say "Bundle ($ENVIRONMENT: $SENTINEL_HOSTNAME)"
  local bundle name version
  bundle="$(bash "$KIT/make_bundle.sh" | tail -n 1)"
  name="$(basename "$bundle")"
  version="${name#sentinel-}" version="${version%.tar.gz}"

  say "Upload to $SENTINEL_SSH"
  local first=0
  "${SSH[@]}" "test -f /opt/sentinel/state/sentinel.env" || first=1
  "${SSH[@]}" "install -d -m 755 /opt/sentinel/bundles"
  "${SCP[@]}" "$bundle" "$SENTINEL_SSH:/opt/sentinel/bundles/$name"

  local keys_arg=""
  if [ "$first" = 1 ] || [ "$send_keys" = 1 ]; then
    [ -f "$KEYS_FILE" ] || die "no $KEYS_FILE to take the keys from (SENTINEL_KEYS_FILE in $ENV_SETTINGS)"
    local pattern n absent=""
    pattern="^($(echo "$KEY_NAMES" | tr ' ' '|'))="
    grep -Eq "^BEESOFT_SOCIAL_API_KEY=['\"]?bsa_" "$KEYS_FILE" \
      || echo "WARNING: $(basename "$KEYS_FILE") has no BEESOFT_SOCIAL_API_KEY (bsa_...): flows will fail until one is sent" >&2
    # The first line tells the server which names this upload is authoritative for (lib.sh merge_keys).
    { echo "# sentinel-keys: $KEY_NAMES"; grep -E "$pattern" "$KEYS_FILE" || true; } \
      | "${SSH[@]}" "install -d -m 700 /opt/sentinel/state && umask 077 && cat > /opt/sentinel/state/keys.upload"
    echo "keys sent from $(basename "$KEYS_FILE"): $({ grep -Eo "$pattern" "$KEYS_FILE" || true; } | tr -d '=' | tr '\n' ' ')"
    for n in $KEY_NAMES; do grep -q "^$n=" "$KEYS_FILE" || absent="$absent $n"; done
    [ -z "$absent" ] || echo "not in $(basename "$KEYS_FILE"), so removed on the server if set there:$absent"
    keys_arg="--keys /opt/sentinel/state/keys.upload"
  fi

  local cmd log
  if [ "$first" = 1 ]; then
    say "First install on the server"
    local recipient_arg=""
    [ -z "${SENTINEL_BACKUP_AGE_RECIPIENT:-}" ] || recipient_arg="--backup-recipient $SENTINEL_BACKUP_AGE_RECIPIENT"
    cmd="tar --no-same-owner -xzf /opt/sentinel/bundles/$name -C /opt && bash /opt/sentinel/backend/deploy/setup.sh $SENTINEL_HOSTNAME --admin-email $SENTINEL_ADMIN_EMAIL --front-door ${SENTINEL_FRONT_DOOR:-efms} --tls ${SENTINEL_TLS:-auto} $recipient_arg $keys_arg"
  else
    say "Update on the server"
    cmd="bash /opt/sentinel/backend/deploy/update.sh /opt/sentinel/bundles/$name $keys_arg"
  fi
  log="/opt/sentinel/state/deploy-$(date -u +%Y%m%dT%H%M%SZ).log"
  echo "server-side log: $log   (if this connection drops: bash deploy/deploy.sh $ENVIRONMENT --follow $log)"
  # Fully detached (setsid, no inherited stdio), so this SSH session returns at once and its loss stops nothing.
  "${SSH[@]}" "install -d -m 700 /opt/sentinel/state && umask 077 && { nohup setsid bash -c '($cmd) > $log 2>&1; echo \$? > $log.rc' >/dev/null 2>&1 </dev/null & }"
  follow "$log"

  # The release's SBOMs, as evidence (checklist C-04): compliance/evidence/releases/<version>/sbom/.
  local evidence="$BACKEND/compliance/evidence/releases/$version"
  mkdir -p "$evidence"
  if "${SCP[@]}" -r "$SENTINEL_SSH:/opt/sentinel/state/releases/$version/sbom" "$evidence/" 2>/dev/null; then
    echo "SBOMs copied to ${evidence#"$BACKEND"/}/sbom/"
  else
    echo "WARNING: no SBOMs to copy for $version (bash dc.sh sbom on the server makes them)" >&2
  fi

  if [ "$first" = 1 ]; then
    # Shown here once, never written to a log; it stays in the server's root-only state/admin-credentials.txt.
    say "Administrator (shown once; on the server in /opt/sentinel/state/admin-credentials.txt)"
    "${SSH[@]}" "sed -n 's/^\\(url\\|email\\|password\\)=/  \\1: /p' /opt/sentinel/state/admin-credentials.txt"
  fi
}

main "$@"
