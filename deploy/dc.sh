#!/usr/bin/env bash
# docker compose for Project Sentinel on the server, with the right file, project and settings; plus a few chores.
#   bash dc.sh ps                          what runs, and whether it is healthy
#   bash dc.sh logs -f api                 follow a service's log (db, migrate, api, worker, web, gateway, backup)
#   bash dc.sh restart worker
#   bash dc.sh exec backup sentinel-backup now        a database dump now
#   bash dc.sh manage <command> [args]     a Django management command in a one-off container
#   bash dc.sh edge [--no-wait] [--no-hook-repair]
#                                          staging: check the front door's hook and site files, put them back if missing,
#                                          and apply the vetted site files other BeeSoft services handed over; then wait
#                                          for Sentinel's address (not with --no-wait). Fails if it refused a handed-over
#                                          file. --no-hook-repair (another service's kit uses it): a reload at most; a
#                                          missing hook stops the run instead of changing EFMS's files
#   bash dc.sh retired-keys [--check]      remove the settings no release reads any more from sentinel.env (update.sh
#                                          does this after every update); --check only names them (status 1 if any)
#   bash dc.sh admin-reset                 a new administrator password (printed once, saved in state/)
#   bash dc.sh restore-test [--key FILE]   restore the newest backup into a scratch database and check it
#   bash dc.sh sbom                        CycloneDX SBOMs of the running images, in state/releases/<version>/sbom/
set -euo pipefail
# shellcheck source=lib.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lib.sh"
[ -f "$ENV_FILE" ] || die "no $ENV_FILE yet: run setup.sh first"
case "${1:-}" in
  manage)      shift; dc run --rm --no-deps -T migrate manage "$@" ;;
  edge)        shift
               wait=1 repair=""
               for a in "$@"; do
                 case "$a" in
                   --no-wait)        wait=0 ;;
                   --no-hook-repair) repair=--no-hook-repair ;;
                   *) die "usage: bash dc.sh edge [--no-wait] [--no-hook-repair]" ;;
                 esac
               done
               take_lock
               is_standalone && die "this server has its own front door (SENTINEL_FRONT_DOOR=standalone): bash dc.sh logs edge"
               ensure_edge ${repair:+"$repair"}
               if [ "$wait" = 1 ]; then wait_https; fi
               [ "$EDGE_REJECTED_COUNT" = 0 ] \
                 || die "$EDGE_REJECTED_COUNT handed-over site file(s) refused (reasons above; refused files go to $EDGE_REJECTED)" ;;
  retired-keys) shift
               case "${1:-}" in ""|--check) ;; *) die "usage: bash dc.sh retired-keys [--check]" ;; esac
               take_lock
               left="$(retired_keys_in)"
               if [ "${1:-}" = --check ]; then
                 echo "retired settings in $ENV_FILE: $(echo "$left" | wc -w | tr -d ' ')${left:+ ($left)}"
                 [ -z "$left" ] || die "remove them: bash dc.sh retired-keys (update.sh does it after every update)"
               else
                 drop_env_keys
                 echo "retired settings left in $ENV_FILE: $(retired_keys_in | wc -w | tr -d ' ')"
               fi ;;
  restore-test) shift; take_lock
               key=""; if [ "${1:-}" = "--key" ]; then key="${2:?--key needs the age private key file}"; fi
               restore_test "$key" ;;
  sbom)        take_lock; generate_sboms ;;
  admin-reset) take_lock
               mv "$STATE/admin-credentials.txt" "$STATE/admin-credentials.$(date -u +%Y%m%dT%H%M%SZ).old" 2>/dev/null || true
               ensure_admin
               sed -n 's/^\(email\|password\)=/  \1: /p' "$STATE/admin-credentials.txt" ;;
  *)           dc "$@" ;;
esac
