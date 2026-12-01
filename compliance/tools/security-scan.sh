#!/usr/bin/env bash
# Secure-development evidence (DSGF checklist C-03, C-04): one repeatable run of every automated security check, from
# Docker images, written to compliance/evidence/security/<date>/ (summaries in summary.md).
#   bash compliance/tools/security-scan.sh [--sbom-dir DIR] [--dast-target URL [--dast-network NET]
#        [--dast-add-host HOST:IP] [--dast-openapi FILE --dast-token-file FILE]]
#
#   1. SAST, Python ......... Bandit over the backend (tests and migrations excluded)
#   2. SAST, multi-language . Semgrep (Django, Python, TypeScript, React, OWASP Top 10 rulesets) over both repositories
#   3. Dependencies ......... pip-audit over constraints.txt (every package of the API image); npm audit of the console
#   4. Images ............... Grype over the release SBOMs (CycloneDX), when --sbom-dir is given
#   5. Secrets .............. Gitleaks over exactly what a deploy ships (the bundle make_bundle.sh builds), not the
#                             local .env files, which never leave this machine
#   6. DAST ................. OWASP ZAP: baseline (spider + passive) scan of --dast-target; with --dast-openapi and
#                             --dast-token-file, also an active API scan of every OpenAPI operation, signed in with
#                             that bearer token. Run DAST against a release candidate you own (a local production-mode
#                             stack, or staging with the host owner's agreement), never against production.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$(git -C "$HERE" rev-parse --show-toplevel)"
# shellcheck source=../../deploy/deploy.env
source "$BACKEND/deploy/deploy.env"
WEB="$(cd "$BACKEND" && cd "$SENTINEL_WEB_REPO" && pwd)"
STAMP="$(date -u +%Y-%m-%d)"
OUT="$BACKEND/compliance/evidence/security/$STAMP"
DAST_TARGET="" SBOM_DIR="" DAST_NET="" DAST_HOST="" DAST_OPENAPI="" DAST_TOKEN_FILE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dast-target) DAST_TARGET="${2:?}"; shift ;;
    --dast-network) DAST_NET="${2:?}"; shift ;;
    --dast-add-host) DAST_HOST="${2:?}"; shift ;;
    --dast-openapi) DAST_OPENAPI="${2:?}"; shift ;;
    --dast-token-file) DAST_TOKEN_FILE="${2:?}"; shift ;;
    --sbom-dir) SBOM_DIR="${2:?}"; shift ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
  shift
done
mkdir -p "$OUT"
say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

say "1. Bandit (Python SAST)"
docker run --rm -v "$BACKEND:/src:ro" -v "$OUT:/out" python:3.13-slim sh -c \
  'pip install -q --disable-pip-version-check bandit==1.9.4 >/dev/null 2>&1 &&
   bandit -q -r /src -x "/src/*/tests,/src/*/migrations,/src/compliance,/src/deploy" -f json -o /out/bandit.json;
   bandit -q -r /src -x "/src/*/tests,/src/*/migrations,/src/compliance,/src/deploy" -f txt -o /out/bandit.txt; true'

say "2. Semgrep (Python, Django, TypeScript, React, OWASP Top 10)"
for repo in backend:"$BACKEND" web:"$WEB"; do
  name="${repo%%:*}" path="${repo#*:}"
  docker run --rm -v "$path:/src:ro" -v "$OUT:/out" semgrep/semgrep:1.186.0 semgrep scan --metrics=off \
    --config p/python --config p/django --config p/typescript --config p/react --config p/owasp-top-ten \
    --exclude node_modules --exclude .next --exclude "*/migrations/*" --exclude compliance --exclude "*.sqlite3" \
    --json --output "/out/semgrep-$name.json" /src >"$OUT/semgrep-$name.log" 2>&1 \
    || echo "semgrep failed for $name: see semgrep-$name.log" >&2
done

say "3. Dependency audit (pip-audit, npm audit)"
docker run --rm -v "$BACKEND:/src:ro" -v "$OUT:/out" python:3.13-slim sh -c \
  'pip install -q --disable-pip-version-check pip-audit==2.10.1 >/dev/null 2>&1 &&
   pip-audit --no-deps --disable-pip -r /src/constraints.txt -f json -o /out/pip-audit.json; true'
(cd "$WEB" && npm audit --omit=dev --json > "$OUT/npm-audit.json" 2>/dev/null) || true

if [ -n "$SBOM_DIR" ]; then
  say "4. Grype over the release SBOMs"
  for sbom in "$SBOM_DIR"/*.cdx.json; do
    # The vulnerability database is cached in the sentinel-grype-db volume (the first run downloads ~100 MB).
    docker run --rm -v "$SBOM_DIR:/sbom:ro" -v "$OUT:/out" -v sentinel-grype-db:/.cache/grype anchore/grype:v0.122.1 \
      "sbom:/sbom/$(basename "$sbom")" -o json --file "/out/grype-$(basename "$sbom" .cdx.json).json" \
      >>"$OUT/grype.log" 2>&1 || echo "grype failed for $(basename "$sbom"): see grype.log" >&2
  done
fi

say "5. Gitleaks over the shipped bundle"
bundle="$(bash "$BACKEND/deploy/make_bundle.sh" 2>/dev/null | tail -n 1)"
unpacked="$(mktemp -d)"
tar -xzf "$bundle" -C "$unpacked"
docker run --rm -v "$unpacked:/scan:ro" -v "$OUT:/out" zricethezav/gitleaks:v8.30.1 dir /scan \
  --report-format json --report-path /out/gitleaks.json --no-banner --exit-code 0 >/dev/null 2>&1 || true
rm -rf "$unpacked"

if [ -n "$DAST_TARGET" ]; then
  ZAP=ghcr.io/zaproxy/zaproxy:2.17.0
  zap_net=()
  [ -n "$DAST_NET" ] && zap_net+=(--network "$DAST_NET")
  [ -n "$DAST_HOST" ] && zap_net+=(--add-host "$DAST_HOST")
  chmod 777 "$OUT"   # the ZAP container writes its reports as its own user
  say "6a. OWASP ZAP baseline scan of $DAST_TARGET"
  docker run --rm ${zap_net[@]+"${zap_net[@]}"} -v "$OUT:/zap/wrk" "$ZAP" \
    zap-baseline.py -t "$DAST_TARGET" -j -J zap-baseline.json -r zap-baseline.html -I >"$OUT/zap-baseline.log" 2>&1 || true
  if [ -n "$DAST_OPENAPI" ] && [ -n "$DAST_TOKEN_FILE" ]; then
    say "6b. OWASP ZAP API scan (OpenAPI, signed in) of $DAST_TARGET"
    # The spec's server is replaced by the target; the token goes in every request (ZAP's replacer), never in a report.
    sed "s#^\([[:space:]]*- url:\).*#\1 ${DAST_TARGET%/}#" "$DAST_OPENAPI" > "$OUT/.openapi-target.yaml"
    token="$(cat "$DAST_TOKEN_FILE")"
    docker run --rm ${zap_net[@]+"${zap_net[@]}"} -v "$OUT:/zap/wrk" "$ZAP" \
      zap-api-scan.py -t /zap/wrk/.openapi-target.yaml -f openapi -J zap-api.json -r zap-api.html -I \
      -z "-config replacer.full_list(0).description=auth -config replacer.full_list(0).enabled=true \
          -config replacer.full_list(0).matchtype=REQ_HEADER -config replacer.full_list(0).matchstr=Authorization \
          -config replacer.full_list(0).regex=false -config replacer.full_list(0).replacement=Bearer\ $token" \
      >"$OUT/zap-api.log" 2>&1 || true
    rm -f "$OUT/.openapi-target.yaml"
    sed -i.bak "s/$token/[token]/g" "$OUT"/zap-api.* "$OUT"/zap-api.log 2>/dev/null || true
    rm -f "$OUT"/*.bak
  fi
fi

say "Summary"
python3 "$HERE/summarise_scans.py" "$OUT" | tee "$OUT/summary.md"
echo "Reports in ${OUT#"$BACKEND"/}"
