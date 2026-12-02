#!/usr/bin/env bash
# Load a new version of Project Sentinel onto the server. Run as root (deploy/deploy.sh does this from the workstation):
#   bash /opt/sentinel/backend/deploy/update.sh /opt/sentinel/bundles/sentinel-<version>.tar.gz [--keys <file>]
#   bash /opt/sentinel/backend/deploy/update.sh [--keys <file>]      rebuild and restart the code already here
# The new images are built while the running version keeps serving; then migrate runs and the stack restarts on the
# new code. Settings, secrets, data, backups and the administrator's password are kept. The front door's hook is checked
# and put back if an EFMS update removed it. --keys: a keys file from deploy.sh (lib.sh merge_keys). Once the new version
# answers, settings no release reads any more are removed from sentinel.env (lib.sh drop_env_keys); rolling back to a
# release from before the BeeSoft Social API needs its keys sent again (deploy/README.md, Rolling back).
set -euo pipefail

main() {
  local bundle="" keys=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --keys)    keys="${2:?--keys needs a file}"; shift ;;
      -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
      -*)        echo "unknown option $1" >&2; exit 2 ;;
      *)         bundle="$1" ;;
    esac
    shift
  done
  # shellcheck source=lib.sh
  source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lib.sh"
  [ "$(id -u)" = 0 ] || die "run as root on the server"
  [ -f "$ENV_FILE" ] || die "no $ENV_FILE: run setup.sh first"
  take_lock   # held through the re-exec below (fd 9 is inherited)
  if [ -n "$bundle" ]; then
    unpack "$(cd "$(dirname "$bundle")" && pwd)/$(basename "$bundle")"
    # A release from before the BeeSoft Social API (a rollback across the cut-over) reads the provider keys, which this
    # kit removed once the cut-over answered (drop_env_keys): say so when neither sentinel.env nor this upload has one.
    if ! grep -q 'drop_env_keys' "$KIT/lib.sh" && [ -z "$(retired_keys_in "$ENV_FILE" ${keys:+"$keys"} || true)" ]; then
      echo "WARNING: $(bundle_version) predates the BeeSoft Social API and needs the provider keys, which neither \
$ENV_FILE nor this update holds: its flows fail until they are sent. On the workstation, from that release's checkout, \
whose keys file must still hold them: bash deploy/deploy.sh <environment> --keys (deploy/README.md, Rolling back)" >&2
    fi
    # The kit itself may have changed: run the rest from the new copy.
    exec bash "$KIT/update.sh" --after-unpack "$keys"
  fi
  after_unpack "$keys"
}

after_unpack() {
  local keys="${1:-}"
  if [ -n "$keys" ]; then
    [ -f "$keys" ] || die "no such keys file: $keys"
    merge_keys "$keys"
    rm -f "$keys"
    echo "keys merged from $keys (file removed)"
  fi
  ensure_generated_secrets   # a setting a newer version needs (e.g. FIELD_ENCRYPTION_KEY) is created once
  build_and_start
  generate_sboms
  ensure_admin
  if ! is_standalone; then ensure_edge; fi
  wait_https
  # Only now, with the new version answering: a failed update leaves the settings as they were.
  drop_env_keys
  warn_missing_keys
  keep_last_bundles
  local title   # the images this update replaced (untagged now); never another project's
  for title in "Sentinel API" "Sentinel web" "Sentinel gateway" "Sentinel backup" "Sentinel edge" "Sentinel database"; do
    docker image prune -f --filter "label=org.opencontainers.image.title=$title" >/dev/null 2>&1 || true
  done
  say "Project Sentinel is up ($(bundle_version)) at $(app_url)"
}

if [ "${1:-}" = "--after-unpack" ]; then
  # shellcheck source=lib.sh
  source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lib.sh"
  after_unpack "${2:-}"
else
  main "$@"
fi
