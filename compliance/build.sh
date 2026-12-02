#!/usr/bin/env bash
# Build the DSGF compliance pack: compliance/docs/*.md and compliance/notices/*.md ->
# compliance/dist/<engagement>_<Ref>_v<version>.docx and .pdf
# (compliance/README.md). Runs in a Docker tooling image (pandoc, LibreOffice, Graphviz); nothing to install here.
#   bash compliance/build.sh                       every document
#   bash compliance/build.sh --only B-03 A-09      some documents
#   bash compliance/build.sh --no-pdf              Word only (faster)
#   bash compliance/build.sh --copy-to DIR         also copy the built files to DIR (e.g. the submission folder)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMAGE=sentinel-docs-tools:1
copy_to="" args=()
while [ $# -gt 0 ]; do
  case "$1" in
    --copy-to) copy_to="${2:?--copy-to needs a folder}"; shift ;;
    --rebuild-tools) docker rmi -f "$IMAGE" >/dev/null 2>&1 || true ;;
    *) args+=("$1") ;;
  esac
  shift
done
docker image inspect "$IMAGE" >/dev/null 2>&1 || docker build -t "$IMAGE" "$HERE/tools"
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$HERE:/work/compliance" "$IMAGE" \
  python3 /work/compliance/tools/build.py ${args[@]+"${args[@]}"}
if [ -n "$copy_to" ]; then
  mkdir -p "$copy_to"
  cp "$HERE"/dist/*.docx "$HERE"/dist/*.pdf "$copy_to"/
  echo "copied to $copy_to"
fi
