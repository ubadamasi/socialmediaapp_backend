#!/usr/bin/env bash
# Secure-development evidence (DSGF checklist C-03, C-04): one repeatable run of every automated security check, from
# Docker images, written to compliance/evidence/security/<date>/ (summaries in summary.md).
#   bash compliance/tools/security-scan.sh [--sbom-dir DIR] [--dast-target URL [--dast-network NET]
#        [--dast-add-host HOST:IP] [--dast-openapi FILE --dast-token-file FILE]]
#        [--social-api DIR] [--social-api-image IMAGE] [--no-social-api]
#
#   1. SAST, Python ......... Bandit over the backend (tests and migrations excluded)
#   2. SAST, multi-language . Semgrep (Django, Python, TypeScript, React, OWASP Top 10 rulesets) over both repositories
#   3. Dependencies ......... pip-audit over constraints.txt (every package of the API image); npm audit of the console
#   4. Images ............... Grype over the release SBOMs (CycloneDX), when --sbom-dir is given
#   5. Secrets .............. Gitleaks over exactly what a deploy ships (the bundle make_bundle.sh builds), not the
#                             local .env files, which never leave this machine; --redact, so a report never holds
#                             what it found (a known non-secret is marked "gitleaks:allow" on its line)
#   6. DAST ................. OWASP ZAP: baseline (spider + passive) scan of --dast-target; with --dast-openapi and
#                             --dast-token-file, also an active API scan of every OpenAPI operation, signed in with
#                             that bearer token. Run DAST against a release candidate you own (a local production-mode
#                             stack, or staging with the host owner's agreement), never against production.
#   7. BeeSoft Social API ... the service Sentinel calls (its repository: --social-api DIR, absolute or relative to the
#                             backend's root; default $BEESOFT_SOCIAL_API_REPO, else ../../beesoft_social_api), as git
#                             sees its working tree:
#                             Bandit, Semgrep, pip-audit (constraints.txt, the image's lock, and requirements.txt),
#                             Gitleaks (working tree, and its git history), then a Syft SBOM of its image (--social-api-image, default
#                             beesoft-social-api:local; build it with the service's deploy/local.sh) and Grype over it.
#                             Its raw results name its packages and the providers behind it, so they stay in its own
#                             repository: evidence/security/<date>/ (with its own summary.md) and the SBOM in
#                             evidence/releases/<image version>/sbom/ (git-ignored there). This folder gets its counts
#                             only (social-api-counts.json, and a section of summary.md). --no-social-api skips it.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$(git -C "$HERE" rev-parse --show-toplevel)"
# shellcheck source=../../deploy/deploy.env
source "$BACKEND/deploy/deploy.env"
WEB="$(cd "$BACKEND" && cd "$SENTINEL_WEB_REPO" && pwd)"
STAMP="$(date -u +%Y-%m-%d)"
OUT="$BACKEND/compliance/evidence/security/$STAMP"
DAST_TARGET="" SBOM_DIR="" DAST_NET="" DAST_HOST="" DAST_OPENAPI="" DAST_TOKEN_FILE=""
SOCIAL_API="${BEESOFT_SOCIAL_API_REPO:-../../beesoft_social_api}" SOCIAL_API_SET="" SOCIAL_API_IMAGE="beesoft-social-api:local"
while [ $# -gt 0 ]; do
  case "$1" in
    --dast-target) DAST_TARGET="${2:?}"; shift ;;
    --dast-network) DAST_NET="${2:?}"; shift ;;
    --dast-add-host) DAST_HOST="${2:?}"; shift ;;
    --dast-openapi) DAST_OPENAPI="${2:?}"; shift ;;
    --dast-token-file) DAST_TOKEN_FILE="${2:?}"; shift ;;
    --sbom-dir) SBOM_DIR="${2:?}"; shift ;;
    --social-api) SOCIAL_API="${2:?}" SOCIAL_API_SET=1; shift ;;
    --social-api-image) SOCIAL_API_IMAGE="${2:?}"; shift ;;
    --no-social-api) SOCIAL_API="" ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
  shift
done
if [ -n "$SOCIAL_API" ]; then
  if [ -d "$(cd "$BACKEND" && cd "$SOCIAL_API" 2>/dev/null && pwd)" ]; then
    SOCIAL_API="$(cd "$BACKEND" && cd "$SOCIAL_API" && git rev-parse --show-toplevel)"
  elif [ -n "$SOCIAL_API_SET" ]; then
    echo "no BeeSoft Social API repository at $SOCIAL_API" >&2; exit 2
  else
    echo "note: no BeeSoft Social API repository at $SOCIAL_API (--social-api DIR); it is not scanned" >&2
    SOCIAL_API=""
  fi
fi
mkdir -p "$OUT"
rm -f "$OUT/social-api-counts.json"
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
docker run --rm -v "$unpacked:/scan:ro" -v "$OUT:/out" zricethezav/gitleaks:v8.30.1 dir /scan --redact \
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

if [ -n "$SOCIAL_API" ]; then
  BSA_OUT="$SOCIAL_API/evidence/security/$STAMP"
  mkdir -p "$BSA_OUT"
  # What git sees of its working tree (committed files, changes and new files .gitignore does not exclude): never
  # its .env, venv, client keys (deploy/keys) or deploy/local.env. Earlier scan results and bundles stay out too.
  bsa_tree="$(mktemp -d)"
  BSA_SKIP='^(evidence|dist)/|(^|/)\.DS_Store$'
  git -C "$SOCIAL_API" ls-files -z -co --exclude-standard | while IFS= read -r -d '' f; do
    if { [ -f "$SOCIAL_API/$f" ] || [ -L "$SOCIAL_API/$f" ]; } && ! [[ "$f" =~ $BSA_SKIP ]]; then printf '%s\0' "$f"; fi
  done | (cd "$SOCIAL_API" && COPYFILE_DISABLE=1 tar --null -T - -cf -) | tar -xf - -C "$bsa_tree"

  say "7a. BeeSoft Social API: Bandit (Python SAST)"
  docker run --rm -v "$bsa_tree:/src:ro" -v "$BSA_OUT:/out" python:3.13-slim sh -c \
    'pip install -q --disable-pip-version-check bandit==1.9.4 >/dev/null 2>&1 &&
     bandit -q -r /src -x "/src/tests,/src/deploy" -f json -o /out/bandit.json;
     bandit -q -r /src -x "/src/tests,/src/deploy" -f txt -o /out/bandit.txt; true'

  say "7b. BeeSoft Social API: Semgrep (Python, OWASP Top 10)"
  docker run --rm -v "$bsa_tree:/src:ro" -v "$BSA_OUT:/out" semgrep/semgrep:1.186.0 semgrep scan --metrics=off \
    --config p/python --config p/owasp-top-ten \
    --json --output /out/semgrep-social-api.json /src >"$BSA_OUT/semgrep-social-api.log" 2>&1 \
    || echo "semgrep failed for the BeeSoft Social API: see its semgrep-social-api.log" >&2

  say "7c. BeeSoft Social API: dependency audit (pip-audit: constraints.txt, requirements.txt)"
  docker run --rm -v "$bsa_tree:/src:ro" -v "$BSA_OUT:/out" python:3.13-slim sh -c \
    'pip install -q --disable-pip-version-check pip-audit==2.10.1 >/dev/null 2>&1 &&
     pip-audit --no-deps --disable-pip -r /src/constraints.txt -f json -o /out/pip-audit.json;
     pip-audit --no-deps --disable-pip -r /src/requirements.txt -f json -o /out/pip-audit-requirements.json; true'

  say "7d. BeeSoft Social API: Gitleaks (working tree, and every commit of its history)"
  # --redact: a finding's report never holds the secret itself (these results may be committed there)
  docker run --rm -v "$bsa_tree:/scan:ro" -v "$BSA_OUT:/out" zricethezav/gitleaks:v8.30.1 dir /scan --redact \
    --report-format json --report-path /out/gitleaks-working-tree.json --no-banner --exit-code 0 >/dev/null 2>&1 || true
  rm -rf "$bsa_tree"
  # The history (git log -p of every commit), read from a copy of its .git folder only: never its untracked files.
  bsa_git="$(mktemp -d)"
  git clone -q --bare --no-local "$SOCIAL_API" "$bsa_git/repo.git"
  docker run --rm -v "$bsa_git/repo.git:/repo.git:ro" -v "$BSA_OUT:/out" zricethezav/gitleaks:v8.30.1 git /repo.git \
    --redact --report-format json --report-path /out/gitleaks-history.json --no-banner --no-color --exit-code 0 \
    >"$BSA_OUT/gitleaks-history.log" 2>&1 || echo "gitleaks failed over the BeeSoft Social API's history: see its gitleaks-history.log" >&2
  rm -rf "$bsa_git"

  say "7e. BeeSoft Social API: SBOM (Syft) and Grype of $SOCIAL_API_IMAGE"
  rm -f "$BSA_OUT/sbom.json" "$BSA_OUT"/grype-*.json
  if docker image inspect "$SOCIAL_API_IMAGE" >/dev/null 2>&1; then
    image_id="$(docker image inspect -f '{{.Id}}' "$SOCIAL_API_IMAGE")"
    version="$(docker image inspect -f '{{index .Config.Labels "org.opencontainers.image.version"}}' "$SOCIAL_API_IMAGE" \
      2>/dev/null || true)"
    [[ "$version" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || version="image-$(echo "${image_id#sha256:}" | cut -c1-12)"
    sbom_dir="$SOCIAL_API/evidence/releases/$version/sbom" sbom_tmp="$(mktemp -d)"
    mkdir -p "$sbom_dir"
    # As the deploy kits make them: Syft reads the saved image, with no network and no Docker socket.
    docker save "$SOCIAL_API_IMAGE" -o "$sbom_tmp/image.tar"
    if docker run --rm --network none --memory 1g -v "$sbom_tmp:/in:ro" -v "$sbom_dir:/out" anchore/syft:v1.57.2 \
         docker-archive:/in/image.tar -o cyclonedx-json=/out/beesoft-social-api.cdx.json -q; then
      date -u +%FT%TZ > "$sbom_dir/GENERATED"
      python3 - "$sbom_dir/beesoft-social-api.cdx.json" "$SOCIAL_API_IMAGE" "$version" "$image_id" \
        "${sbom_dir#"$SOCIAL_API"/}/beesoft-social-api.cdx.json" > "$BSA_OUT/sbom.json" <<'PY'
import hashlib, json, sys
path, image, version, image_id, shown = sys.argv[1:]
raw = open(path, "rb").read()
components = [c for c in json.loads(raw).get("components", []) if c.get("type") != "file"]
print(json.dumps({"image": image, "version": version, "image_id": image_id, "path": shown,
                  "sha256": hashlib.sha256(raw).hexdigest(), "packages": len(components)}, indent=2))
PY
      docker run --rm -v "$sbom_dir:/sbom:ro" -v "$BSA_OUT:/out" -v sentinel-grype-db:/.cache/grype anchore/grype:v0.122.1 \
        sbom:/sbom/beesoft-social-api.cdx.json -o json --file /out/grype-beesoft-social-api.json \
        >"$BSA_OUT/grype.log" 2>&1 || echo "grype failed for the BeeSoft Social API: see its grype.log" >&2
    else
      echo "WARNING: the SBOM of $SOCIAL_API_IMAGE failed; no Grype scan of it" >&2
    fi
    rm -rf "$sbom_tmp"
  else
    echo "WARNING: no image $SOCIAL_API_IMAGE (build it: bash deploy/local.sh up in the BeeSoft Social API repository);" \
      "no SBOM or Grype scan of it" >&2
  fi

  python3 "$HERE/summarise_scans.py" --title "BeeSoft Social API" "$BSA_OUT" > "$BSA_OUT/summary.md"
  python3 "$HERE/summarise_scans.py" --counts "$BSA_OUT" > "$OUT/social-api-counts.json"
  echo "BeeSoft Social API reports in $BSA_OUT (its own repository; counts only here)"
fi

say "Summary"
python3 "$HERE/summarise_scans.py" "$OUT" | tee "$OUT/summary.md"
echo "Reports in ${OUT#"$BACKEND"/}"
