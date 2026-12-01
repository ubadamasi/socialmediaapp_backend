#!/usr/bin/env bash
# Submission 1 to the Desk Officer (Stages A to C): the documents and only the evidence files the checklist asks for
# (B-01 the OpenAPI file; C-03 scan results; C-04 the SBOMs), as a folder and a zip.
#   bash compliance/tools/package_submission.sh [destination folder]      (default ~/Documents/NITDA)
# Build the documents first: bash compliance/build.sh
set -euo pipefail
C="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NAME="NITDA-ITD-DSGF-ENG-NSMTAP-2026_Submission-01"
DEST="${1:-$HOME/Documents/NITDA}/$NAME"
SCANS="$C/evidence/security/2026-11-22"
FINAL="$SCANS/after-base-image-refresh"

rm -rf "$DEST" "$DEST.zip"
ENG="NITDA-ITD-DSGF-ENG-NSMTAP-2026"
E3="$DEST/Evidence/${ENG}_C-03_security-scans_v1.0" E4="$DEST/Evidence/${ENG}_C-04_sbom_v1.0"
mkdir -p "$DEST/Documents" "$E3" "$E4"
for ref in A-0{1..9} B-0{1..8} C-0{1..8}; do
  for ext in docx pdf; do
    f="$C/dist/NITDA-ITD-DSGF-ENG-NSMTAP-2026_${ref}_v1.0.$ext"
    [ -f "$f" ] || { echo "missing $f: run compliance/build.sh" >&2; exit 1; }
    cp "$f" "$DEST/Documents/"
  done
done

cp "$C/../docs/openapi.yaml" "$DEST/Evidence/${ENG}_B-01_openapi_v1.0.yaml"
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

(cd "$(dirname "$DEST")" && rm -f "$NAME.zip" && zip -qr -X "$NAME.zip" "$NAME" -x '*.DS_Store')
echo "$DEST"
echo "$DEST.zip ($(du -h "$DEST.zip" | cut -f1); $(find "$DEST" -type f | wc -l | tr -d ' ') files)"
