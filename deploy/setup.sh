#!/usr/bin/env bash
# Set up Project Sentinel on the server, the first time. Run as root (deploy/deploy.sh does all of this from the Mac):
#   bash /opt/sentinel/backend/deploy/setup.sh <hostname> --admin-email <email> [--keys <file>]
#        [--front-door efms|standalone] [--tls auto|files|internal|off] [--backup-recipient age1...]
# --keys        a KEY=value file (provider and email keys); merged into state/sentinel.env, then deleted
# --front-door  efms (default; staging: through the host's existing Caddy) or standalone (NITDA's VM: own front door)
# --tls         standalone only: auto (Let's Encrypt), files (certificate in /opt/sentinel/tls), internal, or off
#               (behind NITDA's load balancer); deploy/edge/Dockerfile explains each
# --backup-recipient  an age public key: every backup, from the very first, is encrypted to it (the private key
#               stays with the backup custodian, off the server)
# Idempotent: a re-run keeps the secrets, the data and the administrator's password, takes new --keys, rebuilds and
# restarts. Needs Docker with Compose v2 and python3; the front door is EFMS's Caddy (deploy/README.md).
set -euo pipefail

main() {
  local host="" email="" keys="" door="" tls="" recipient=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --admin-email) email="${2:?--admin-email needs an address}"; shift ;;
      --keys)        keys="${2:?--keys needs a file}"; shift ;;
      --front-door)  door="${2:?--front-door needs efms or standalone}"; shift ;;
      --tls)         tls="${2:?--tls needs auto, files, internal or off}"; shift ;;
      --backup-recipient) recipient="${2:?--backup-recipient needs an age public key}"; shift ;;
      -h|--help)     sed -n '2,7p' "$0"; exit 0 ;;
      -*)            echo "unknown option $1" >&2; exit 2 ;;
      *)             host="$1" ;;
    esac
    shift
  done
  # shellcheck source=lib.sh
  source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lib.sh"
  [ "$(id -u)" = 0 ] || die "run as root on the server"
  take_lock
  docker compose version >/dev/null 2>&1 || die "Docker Compose v2 is not available"
  command -v python3 >/dev/null || die "python3 is needed (apt-get install -y python3)"

  [ -n "$host" ] || host="$(envval SENTINEL_HOSTNAME)"
  [[ "$host" =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$ ]] \
    || die "usage: bash setup.sh <hostname> --admin-email <email> [--keys <file>]"
  local existing
  existing="$(envval SENTINEL_HOSTNAME)"
  [ -z "$existing" ] || [ "$existing" = "$host" ] || die "this server is set up for $existing, not $host"
  [ -n "$email" ] || email="$(envval SENTINEL_ADMIN_EMAIL)"
  [ -n "$email" ] || die "--admin-email is needed the first time"
  [ -n "$door" ] || door="$(envval SENTINEL_FRONT_DOOR)"
  door="${door:-efms}"
  [[ "$door" =~ ^(efms|standalone)$ ]] || die "--front-door must be efms or standalone"
  [ -n "$tls" ] || tls="$(envval SENTINEL_TLS)"
  tls="${tls:-auto}"
  [[ "$tls" =~ ^(auto|files|internal|off)$ ]] || die "--tls must be auto, files, internal or off"
  [ -z "$recipient" ] || [[ "$recipient" =~ ^age1[0-9a-z]{58}$ ]] || die "--backup-recipient must be an age public key (age1...)"
  if [ "$door" = standalone ] && [ "$tls" = files ]; then
    [ -s /opt/sentinel/tls/fullchain.pem ] && [ -s /opt/sentinel/tls/privkey.pem ] \
      || die "--tls files: put the certificate in /opt/sentinel/tls/fullchain.pem and privkey.pem first"
  fi

  say "Settings and secrets ($ENV_FILE)"
  install -d -m 700 "$STATE"
  install -d -m 755 "$BUNDLES"
  install -d -m 750 -o 70 -g 70 "$BACKUPS"   # the backup service runs as postgres (uid 70)
  write_settings "$host" "$email" "$keys" "$door" "$tls" "$recipient"

  build_and_start
  generate_sboms
  ensure_admin
  if ! is_standalone; then ensure_edge; fi
  wait_https
  keep_last_bundles
  print_done
}

# New secrets only where none exist yet; a --keys file is merged last and then removed.
write_settings() {
  local host="$1" email="$2" keys="$3" door="$4" tls="$5" recipient="$6" fresh
  fresh="$(mktemp)"
  {
    echo "SENTINEL_HOSTNAME=$host"
    echo "SENTINEL_ADMIN_EMAIL=$email"
    echo "SENTINEL_FRONT_DOOR=$door"
    echo "SENTINEL_TLS=$tls"
    [ -z "$recipient" ] || echo "SENTINEL_BACKUP_AGE_RECIPIENT=$recipient"
    [ -n "$(envval SENTINEL_BACKUP_PATH)" ] || echo "SENTINEL_BACKUP_PATH=$BACKUPS"
    [ -n "$(envval SENTINEL_EDGE_NETWORK)" ] || echo "SENTINEL_EDGE_NETWORK=edge"
  } > "$fresh"
  if [ -n "$keys" ]; then
    [ -f "$keys" ] || die "no such keys file: $keys"
    merge_env "$fresh" "$keys"
    rm -f "$keys"
    echo "keys merged from $keys (file removed)"
  else
    merge_env "$fresh"
  fi
  rm -f "$fresh"
  ensure_generated_secrets
  chmod 600 "$ENV_FILE"
  local k missing=""
  for k in NEWSDATA_API_KEY APIDIRECT_API_KEY GEMINI_API_KEY APIFY_API_KEY; do
    [ -n "$(envval "$k")" ] || missing="$missing $k"
  done
  [ -z "$missing" ] || echo "WARNING: not set:$missing (flows fail at the first call to that provider; deploy.sh --keys)" >&2
}

print_done() {
  local at
  at="$(envval SENTINEL_BACKUP_AT)"
  say "Project Sentinel is up ($(bundle_version))"
  cat <<EOF
  App:            $(app_url)
  Administrator:  $(envval SENTINEL_ADMIN_EMAIL)   (password: $STATE/admin-credentials.txt, root only)
  Settings:       $ENV_FILE   (root only)
  Backups:        $BACKUPS   (nightly at ${at:-01:30} UTC)
  Operate:        bash $KIT/dc.sh ps | logs -f api | ...   (deploy/README.md)
EOF
}

main "$@"
