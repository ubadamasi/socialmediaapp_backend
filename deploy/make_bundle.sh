#!/usr/bin/env bash
# On the operator's workstation (macOS or Linux): pack the backend and the web console into
# dist/sentinel-<version>.tar.gz for the server.
#   bash deploy/make_bundle.sh            prints the bundle's path on its last line
# Each repository is packed as git sees its working tree: committed files plus uncommitted changes and new files that
# .gitignore does not exclude (so never .env, db.sqlite3, node_modules or .next). BUNDLE records both commits and whether
# either tree had uncommitted changes (the version then ends in -dirty). The bundle is refused if it would carry secrets
# or local data: any .env or .env.* file (.env.staging, .env.production, ...; only *.example templates pass), a
# database, keys or dependency folders.
set -euo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$(git -C "$KIT" rev-parse --show-toplevel)"
# shellcheck source=deploy.env
source "$KIT/deploy.env"
WEB="$(cd "$BACKEND" && cd "${SENTINEL_WEB_REPO:?set SENTINEL_WEB_REPO in deploy/deploy.env}" && git rev-parse --show-toplevel)"

# Never packed, whatever git says: tooling folders, documents and the compliance pack (documents and evidence; it
# stays in the repository), and the coding assistant's instruction files (CLAUDE.md), none of which the images use.
EXCLUDE='^(\.claude|\.qodo|\.vercel|\.idea|\.vscode|docs|dist|compliance)/|(^|/)\.DS_Store$|^CLAUDE(\.local)?\.md$'

files_of() {   # NUL-separated paths of the working tree as git sees it (deleted files left out)
  local repo="$1"
  git -C "$repo" ls-files -z -co --exclude-standard | while IFS= read -r -d '' f; do
    if { [ -e "$repo/$f" ] || [ -L "$repo/$f" ]; } && ! [[ "$f" =~ $EXCLUDE ]]; then printf '%s\0' "$f"; fi
  done
}

info() {       # commit and dirty flag of a repository
  local repo="$1" name="$2"
  echo "${name}_commit=$(git -C "$repo" rev-parse HEAD)"
  if [ -n "$(git -C "$repo" status --porcelain)" ]; then echo "${name}_dirty=yes"; else echo "${name}_dirty=no"; fi
}

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/sentinel/backend" "$WORK/sentinel/web" "$BACKEND/dist"
# Works with macOS's bsdtar and Linux's GNU tar: no extended attributes or macOS metadata in the archive, and every
# file owned by root in the bundle.
if tar --version 2>/dev/null | grep -q "GNU tar"; then
  TAR_COPY=(tar --no-xattrs --null -T - -cf -)
  TAR_BUNDLE=(tar --no-xattrs --owner=0 --group=0 --numeric-owner -czf)
else
  TAR_COPY=(tar --no-xattrs --no-mac-metadata --null -T - -cf -)
  TAR_BUNDLE=(tar --no-xattrs --no-mac-metadata --uid 0 --gid 0 --uname root --gname root -czf)
fi
( cd "$BACKEND" && files_of "$BACKEND" | COPYFILE_DISABLE=1 "${TAR_COPY[@]}" ) | tar -xf - -C "$WORK/sentinel/backend"
( cd "$WEB" && files_of "$WEB" | COPYFILE_DISABLE=1 "${TAR_COPY[@]}" ) | tar -xf - -C "$WORK/sentinel/web"
{ info "$BACKEND" backend; info "$WEB" web; echo "made=$(date -u +%FT%TZ)"; } > "$WORK/sentinel/BUNDLE"
# Git keeps only the executable bit, so local modes (some files here are owner-only) must not reach the server.
chmod -R u+rw,go-w,a+rX "$WORK/sentinel"

B="$(sed -n 's/^backend_commit=//p' "$WORK/sentinel/BUNDLE" | cut -c1-8)"
W="$(sed -n 's/^web_commit=//p' "$WORK/sentinel/BUNDLE" | cut -c1-8)"
VERSION="$B-$W"
grep -q '_dirty=yes' "$WORK/sentinel/BUNDLE" && VERSION="$VERSION-dirty"
OUT="$BACKEND/dist/sentinel-$VERSION.tar.gz"
COPYFILE_DISABLE=1 "${TAR_BUNDLE[@]}" "$OUT" -C "$WORK" sentinel

REFUSED="$(tar -tzf "$OUT" \
  | grep -E '(^|/)\.env(\.[^/]+)?$|\.sqlite3$|(^|/)(node_modules|\.next|venv|\.venv)/|\.(pem|key|jks)$|(^|/)id_(rsa|ed25519)' \
  | grep -Ev '(^|/)\.env(\.[^/]+)?\.example$' || true)"
if [ -n "$REFUSED" ]; then
  printf '%s\n' "$REFUSED" >&2
  rm -f "$OUT"; echo "refusing: the bundle would carry the files listed above" >&2; exit 1
fi
grep -q '_dirty=yes' "$WORK/sentinel/BUNDLE" && echo "note: uncommitted changes are included (version $VERSION)" >&2
echo "bundle: $(du -h "$OUT" | cut -f1), backend $B, web $W" >&2
echo "$OUT"
