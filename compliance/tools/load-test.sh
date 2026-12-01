#!/usr/bin/env bash
# Load test (DSGF checklist C-05, D-03) with k6 in Docker; results in compliance/evidence/load/<date>_<vus>vu/.
#   bash compliance/tools/load-test.sh --target https://<host> --token-file FILE [--vus 50] [--duration 5m]
#        [--insecure] [--network NET] [--add-host HOST:IP]
# --token-file  an analyst's access token (it is passed to k6 only, never written to the results)
# --insecure    accept a certificate the machine does not trust (a local stack with TLS "internal")
# Load-test only a stack you own and have seeded (manage.py seed_load_data on a test stack), never production.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$(git -C "$HERE" rev-parse --show-toplevel)"
K6=grafana/k6:1.8.3
target="" token_file="" vus=50 duration=5m insecure=0 net=()
while [ $# -gt 0 ]; do
  case "$1" in
    --target) target="${2:?}"; shift ;;
    --token-file) token_file="${2:?}"; shift ;;
    --vus) vus="${2:?}"; shift ;;
    --duration) duration="${2:?}"; shift ;;
    --insecure) insecure=1 ;;
    --network) net+=(--network "${2:?}"); shift ;;
    --add-host) net+=(--add-host "${2:?}"); shift ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
  shift
done
[ -n "$target" ] && [ -s "$token_file" ] || { echo "--target and --token-file are required" >&2; exit 2; }
out="$BACKEND/compliance/evidence/load/$(date -u +%Y-%m-%d)_${vus}vu"
mkdir -p "$out" && chmod 777 "$out"
docker run --rm ${net[@]+"${net[@]}"} -v "$HERE/load:/scripts:ro" -v "$out:/out" \
  -e BASE_URL="$target" -e TOKEN="$(cat "$token_file")" -e VUS="$vus" -e DURATION="$duration" -e INSECURE="$insecure" \
  "$K6" run --quiet --summary-export /out/summary.json /scripts/sentinel.js 2>&1 | tee "$out/k6.txt" || true
echo "Results in ${out#"$BACKEND"/}"
