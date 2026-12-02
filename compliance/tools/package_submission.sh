#!/usr/bin/env bash
# Submissions to the Desk Officer, each as a folder and a zip, with only the evidence files the checklist asks for.
#   Submission 1 (the default): Stages A to C at version 1.0 (23 November 2026). Evidence: B-01 the OpenAPI file,
#     C-03 the scans of 2026-11-22, C-04 the SBOMs of the 2026-11-22 candidate.
#   Submission 2 (--submission 02): the reissue of Stages A to C at issue 1.1 (the move to the BeeSoft Social API),
#     superseding submission 1's documents. Notices/ N-01 (read first); Documents/ every A, B and C document at the
#     version in its front matter; Evidence: B-01 the current OpenAPI file, C-03 the scans of 2026-12-02 (Sentinel's
#     results and the BeeSoft Social API's counts only), C-04 the SBOMs of the 2026-12-02 candidate (if present).
#   bash compliance/tools/package_submission.sh [--submission 01|02] [destination folder]   (default ~/Documents/NITDA)
# Build the documents first (notice N-01 is built with them): bash compliance/build.sh
set -euo pipefail
C="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENG="NITDA-ITD-DSGF-ENG-NSMTAP-2026"

usage() { sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }
submission=01 dest_root=""
while [ $# -gt 0 ]; do
  case "$1" in
    --submission) [ $# -ge 2 ] || { echo "--submission needs 01 or 02" >&2; exit 2; }; submission="$2"; shift ;;
    --submission=*) submission="${1#*=}" ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "unknown option $1" >&2; usage >&2; exit 2 ;;
    *) [ -z "$dest_root" ] || { echo "one destination folder only ($dest_root, $1)" >&2; exit 2; }; dest_root="$1" ;;
  esac
  shift
done
case "$submission" in
  1|01) submission=01 ;;
  2|02) submission=02 ;;
  *) echo "unknown submission '$submission': 01 or 02" >&2; exit 2 ;;
esac
dest_root="${dest_root:-$HOME/Documents/NITDA}"

finish() {  # zip the folder and say where it is
  (cd "$(dirname "$DEST")" && rm -f "$NAME.zip" && zip -qr -X "$NAME.zip" "$NAME" -x '*.DS_Store')
  echo "$DEST"
  echo "$DEST.zip ($(du -h "$DEST.zip" | cut -f1); $(find "$DEST" -type f | wc -l | tr -d ' ') files)"
}

submission_01() {
  NAME="${ENG}_Submission-01"
  DEST="$dest_root/$NAME"
  SCANS="$C/evidence/security/2026-11-22"
  FINAL="$SCANS/after-base-image-refresh"

  rm -rf "$DEST" "$DEST.zip"
  E3="$DEST/Evidence/${ENG}_C-03_security-scans_v1.0" E4="$DEST/Evidence/${ENG}_C-04_sbom_v1.0"
  mkdir -p "$DEST/Documents" "$E3" "$E4"
  for ref in A-0{1..9} B-0{1..8} C-0{1..8}; do
    for ext in docx pdf; do
      f="$C/dist/${ENG}_${ref}_v1.0.$ext"
      [ -f "$f" ] || { echo "missing $f: run compliance/build.sh" >&2; exit 1; }
      cp "$f" "$DEST/Documents/"
    done
  done

  # the API specification as submitted on 23 November 2026 (the file changed with CL-48)
  git -C "$C/.." show 12c1f11:docs/openapi.yaml > "$DEST/Evidence/${ENG}_B-01_openapi_v1.0.yaml"
  E="$E3"
  cp "$SCANS"/{bandit,semgrep-backend,semgrep-web,pip-audit,npm-audit,gitleaks}.json "$E/"
  cp "$FINAL"/grype-sentinel-*.json "$FINAL"/zap-baseline.{json,html} "$FINAL"/zap-api.{json,html} "$FINAL"/dast-server-errors.md "$E/"
  python3 "$C/tools/summarise_scans.py" "$E" > "$E/summary.md"
  cp "$C/evidence/releases/2026-11-22-candidate/sbom/"*.cdx.json "$E4/"
  (cd "$E4" && shasum -a 256 ./*.cdx.json | sed 's# \./# #' > SHA256SUMS)

  cat > "$DEST/README.txt" <<'TXT'
NITDA Social Media Trends Analytics Platform (AI), Phase II
DSGF compliance, submission 1: Stages A to C (23 November 2026)
Engagement NITDA/ITD/DSGF-ENG/NSMTAP/2026

From: BeeSoft (Contractor). Project Manager: Ahmad Abbati Bako, +2347031015096, ahmadabbati@beesoft.com.ng
To:   Dr. Adamu Sani, Desk Officer, Information Technology Department

Documents/  A-01 to A-09, B-01 to B-08, C-01 to C-08, version 1.0, in Word and PDF.
Evidence/   ..._B-01_openapi_v1.0.yaml       API specification (OpenAPI 3.1.0)
            ..._C-03_security-scans_v1.0/    SAST, dependency, secrets, image and DAST results (summary.md first)
            ..._C-04_sbom_v1.0/              CycloneDX SBOMs of the six container images, with SHA256SUMS
            ("..." is NITDA-ITD-DSGF-ENG-NSMTAP-2026)

Further records the documents cite (the production-mode verification record, AI evaluation runs, load-test results,
earlier scan runs) are available on request.

Stage D (the Phase 3 Clearance pack) follows on completion of development; Stage E at go-live and close-out.
TXT
  finish
}

# The version in a Markdown file's YAML front matter (version: "1.1" -> 1.1)
front_matter_version() {
  awk 'NR == 1 { if ($0 != "---") exit; next }
       $0 == "---" { exit }
       /^version:/ { v = $0; sub(/^version:[ \t]*/, "", v); gsub(/["\047 \t\r]/, "", v); print v; exit }' "$1"
}

# The version of a ref, from its one Markdown source in a folder (docs/ or notices/); stops the script if unclear
version_of() {
  local folder="$1" ref="$2" sources v
  sources=("$folder/$ref"-*.md)
  if [ "${#sources[@]}" -ne 1 ] || [ ! -f "${sources[0]}" ]; then
    echo "expected exactly one source for $ref in $folder" >&2; exit 1
  fi
  v="$(front_matter_version "${sources[0]}")"
  [[ "$v" =~ ^[0-9]+\.[0-9]+$ ]] || { echo "no version in the front matter of ${sources[0]}" >&2; exit 1; }
  echo "$v"
}

# The built Word or PDF file of a ref at a version; stops the script if it is missing
built() {
  local f="$C/dist/${ENG}_$1_v$2.$3"
  [ -f "$f" ] || { echo "missing $f: run compliance/build.sh" >&2; exit 1; }
  echo "$f"
}

# A list wrapped to the README's width, the first line after one prefix and the others after another
indent_wrap() {
  printf '%s\n' "$1" | fold -s -w $((117 - ${#2})) |
    awk -v a="$2" -v b="$3" '{ sub(/ +$/, ""); print (NR == 1 ? a : b) $0 }'
}

submission_02() {
  NAME="${ENG}_Submission-02"
  DEST="$dest_root/$NAME"
  local scans="$C/evidence/security/2026-12-02" sboms="$C/evidence/releases/2026-12-02-candidate/sbom"
  local openapi="$C/../docs/openapi.yaml"
  local ref ext f v src files=() changed=() unchanged=() changed_all_11=1 sbom_files=()

  # Everything is checked before the destination is touched.
  for ref in A-0{1..9} B-0{1..8} C-0{1..8}; do
    v="$(version_of "$C/docs" "$ref")"
    src=("$C/docs/$ref"-*.md)
    for ext in docx pdf; do
      f="$(built "$ref" "$v" "$ext")"
      files+=("$f")
      [ ! "${src[0]}" -nt "$f" ] || echo "warning: $(basename "${src[0]}") is newer than $(basename "$f"): rebuild?" >&2
    done
    if [ "$v" = 1.0 ]; then
      unchanged+=("$ref")
    else
      changed+=("$ref$([ "$v" = 1.1 ] || echo " (v$v)")")
      [ "$v" = 1.1 ] || changed_all_11=0
    fi
  done
  local n01 b01 c03 c04
  n01="$(version_of "$C/notices" N-01)"
  b01="$(version_of "$C/docs" B-01)"
  c03="$(version_of "$C/docs" C-03)"
  c04="$(version_of "$C/docs" C-04)"
  built N-01 "$n01" docx >/dev/null
  built N-01 "$n01" pdf >/dev/null
  for f in "$openapi" \
      "$scans"/{bandit,semgrep-backend,semgrep-web,pip-audit,npm-audit,gitleaks,social-api-counts}.json; do
    [ -f "$f" ] || { echo "missing $f" >&2; exit 1; }
  done
  compgen -G "$scans/grype-sentinel-*.json" >/dev/null || { echo "missing $scans/grype-sentinel-*.json" >&2; exit 1; }
  if compgen -G "$sboms/*.cdx.json" >/dev/null; then
    sbom_files=("$sboms"/*.cdx.json)
  else
    echo "note: no SBOM in $sboms; the submission has no C-04 evidence folder" >&2
  fi

  rm -rf "$DEST" "$DEST.zip"
  trap 'echo "failed: $DEST removed" >&2; rm -rf "$DEST"' ERR
  local e3="$DEST/Evidence/${ENG}_C-03_security-scans_v$c03" e4="$DEST/Evidence/${ENG}_C-04_sbom_v$c04"
  mkdir -p "$DEST/Notices" "$DEST/Documents" "$e3"
  cp "$(built N-01 "$n01" docx)" "$(built N-01 "$n01" pdf)" "$DEST/Notices/"
  cp "${files[@]}" "$DEST/Documents/"

  cp "$openapi" "$DEST/Evidence/${ENG}_B-01_openapi_v$b01.yaml"
  # Sentinel's own results, and the BeeSoft Social API's counts only (its raw results stay in its repository)
  cp "$scans"/{bandit,semgrep-backend,semgrep-web,pip-audit,npm-audit,gitleaks,social-api-counts}.json \
    "$scans"/grype-sentinel-*.json "$e3/"
  python3 "$C/tools/summarise_scans.py" "$e3" > "$e3/summary.md"
  if [ "${#sbom_files[@]}" -gt 0 ]; then
    mkdir -p "$e4"
    cp "${sbom_files[@]}" "$e4/"
    (cd "$e4" && shasum -a 256 ./*.cdx.json | sed 's# \./# #' > SHA256SUMS)
  fi

  local versions_line unchanged_line openapi_version sbom_line=""
  if [ "$changed_all_11" = 1 ]; then
    versions_line="Version 1.1, superseding version 1.0: "
  else
    versions_line="Reissued, superseding version 1.0 (version 1.1 unless shown): "
  fi
  versions_line+="$(printf '%s, ' ${changed[@]+"${changed[@]}"})"
  unchanged_line="Unchanged, version 1.0 as in submission 1: $(printf '%s, ' ${unchanged[@]+"${unchanged[@]}"})"
  openapi_version="$(sed -n 's/^openapi:[[:space:]]*//p' "$openapi" | head -1)"
  if [ "${#sbom_files[@]}" -gt 0 ]; then
    sbom_line="$(printf '            %-33s%s' "..._C-04_sbom_v$c04/" \
      "CycloneDX SBOM of the API image of 2 December 2026, with SHA256SUMS")"
  fi

  {
    cat <<'TXT'
NITDA Social Media Trends Analytics Platform (AI), Phase II
DSGF compliance, submission 2: reissue of Stages A to C, issue 1.1 (2 December 2026)
Engagement NITDA/ITD/DSGF-ENG/NSMTAP/2026

From: BeeSoft (Contractor). Project Manager: Ahmad Abbati Bako, +2347031015096, ahmadabbati@beesoft.com.ng
To:   Dr. Adamu Sani, Desk Officer, Information Technology Department

This submission is a reissue of Stages A to C. It supersedes the documents of submission 1 (23 November 2026,
version 1.0): a document at version 1.1 replaces version 1.0 of the same Ref. Please read notice N-01 first.

TXT
    printf 'Notices/    %-33s%s\n' "..._N-01_v$n01" "Advance notice of the change, in Word and PDF: read first"
    printf 'Documents/  %s\n' "A-01 to A-09, B-01 to B-08, C-01 to C-08, in Word and PDF, at their current versions."
    [ "${#changed[@]}" -eq 0 ] || indent_wrap "${versions_line%, }" "            " "              "
    [ "${#unchanged[@]}" -eq 0 ] || indent_wrap "${unchanged_line%, }" "            " "              "
    printf 'Evidence/   %-33s%s\n' "..._B-01_openapi_v$b01.yaml" \
      "API specification (OpenAPI $openapi_version), as of 2 December 2026"
    printf '            %-33s%s\n' "..._C-03_security-scans_v$c03/" \
      "Scans of 2 December 2026: SAST, dependency, secrets and API image"
    printf '            %-33s%s\n' "" "results of the back end and console, and the BeeSoft Social API's"
    printf '            %-33s%s\n' "" "counts (summary.md first)"
    [ -z "$sbom_line" ] || printf '%s\n' "$sbom_line"
    cat <<'TXT'
            ("..." is NITDA-ITD-DSGF-ENG-NSMTAP-2026)

What changed. Sentinel no longer calls the news, social data, AI and enrichment providers itself: it calls one
BeeSoft service, the BeeSoft Social API, which BeeSoft runs on its server at Hetzner in Helsinki, Finland. The service
relays the requests to the providers listed in C-08 (P1 to P4) on BeeSoft's accounts and stores nothing; enrichment
stays off and the service refuses it. BeeSoft becomes NITDA's processor for the service, and the providers its
sub-processors. The change also removes the author's handle from post text before AI analysis (correcting version
1.0, which said handles never reached the AI provider), stops storing the providers' raw records with new posts and
articles, records the AI model alias and build with every result, and introduces eight neutral news categories. It is
implemented and verified locally and is not deployed: staging runs the earlier release until after notice N-01, and
production follows NITDA's decisions (the processor agreement, the DPO's decision on production data in transit
through Finland, ITD's outbound rule). C-02 records the change as CL-42 to CL-50.

The scan results and SBOMs of 22 November 2026, delivered with submission 1, remain the earlier run that C-03 and
C-04 cite; their DAST results and the SBOMs of the five images not rebuilt are still the latest. Further records the
documents cite (the verification records, AI evaluation runs, load-test results, earlier scan runs) are available on
request; the BeeSoft Social API's own scan results and SBOM stay in its repository, available on request.

Stage D (the Phase 3 Clearance pack) follows on completion of development; Stage E at go-live and close-out.
TXT
  } > "$DEST/README.txt"

  # Provider names must not reach the README or the evidence (C-08, D-06 and three other documents may name them)
  local repo="${BEESOFT_SOCIAL_API_REPO:-../../beesoft_social_api}" terms
  case "$repo" in /*) ;; *) repo="$C/../$repo" ;; esac
  terms="$repo/ops/legacy-terms.txt"
  if [ -f "$terms" ]; then
    local status=0
    grep -rliF -f <(grep -v -e '^[[:space:]]*$' -e '^#' "$terms") "$DEST/README.txt" "$DEST/Evidence" || status=$?
    case "$status" in
      1) ;;
      0) echo "the files above name a provider: not packaged ($DEST removed)" >&2; rm -rf "$DEST"; exit 1 ;;
      *) echo "could not check $DEST for provider names (grep failed)" >&2; exit 1 ;;
    esac
  else
    echo "note: no provider term list at $terms: README.txt and Evidence/ not checked for provider names" >&2
  fi
  trap - ERR
  finish
}

"submission_$submission"
