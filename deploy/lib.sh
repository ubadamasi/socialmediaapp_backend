# Shared by setup.sh, update.sh and dc.sh on the server (sourced, not run).
# shellcheck shell=bash
#
# Layout on the server:
#   /opt/sentinel/backend      the backend's code; this kit is backend/deploy
#   /opt/sentinel/web          the web console's code
#   /opt/sentinel/BUNDLE       which commits these are (written by make_bundle.sh)
#   /opt/sentinel/state        root-only: sentinel.env (settings and secrets), admin-credentials.txt, deploy logs, lock
#   /opt/sentinel/backups      the database dumps (the backup service writes them)
#   /opt/sentinel/bundles      the uploaded bundles (the last three are kept)
#   /opt/sentinel/previous     the code of the version before the last update
#   /opt/edge/sites.d          the front door's per-project site files (sentinel.caddy is ours; ensure_edge writes them all)
#   /opt/edge/sites.pending    site files other BeeSoft services' kits hand over; ensure_edge vets and applies them
#   /opt/edge/sites.applied    the digest of sites.d at the front door's last successful load
#   /opt/edge/rejected         handed-over site files that were refused (each with the time it was refused)
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$(dirname "$KIT")"
ROOT="$(dirname "$BACKEND")"
STATE="$ROOT/state"
ENV_FILE="$STATE/sentinel.env"
BACKUPS="$ROOT/backups"
BUNDLES="$ROOT/bundles"
PROJECT=sentinel

# The front door: the host's only Caddy on ports 80/443 belongs to the EFMS UAT stack (/opt/efms). With the hook it
# imports every /opt/edge/sites.d/*.caddy and sits on the shared "edge" network (ensure_edge; deploy/README.md).
EDGE_DIR="${SENTINEL_EDGE_DIR:-/opt/edge}"
EDGE_SITES="$EDGE_DIR/sites.d"
EDGE_PENDING="$EDGE_DIR/sites.pending"
EDGE_STAMP="$EDGE_DIR/sites.applied"
EDGE_REJECTED="$EDGE_DIR/rejected"
# The other BeeSoft services the front door may serve, "host=docker-alias:port" each: SENTINEL_EDGE_EXTRA_SITES in
# deploy.env, which is part of this kit (a service's own kit cannot widen it).
EDGE_EXTRA_SITES="$(sed -n 's/^SENTINEL_EDGE_EXTRA_SITES=//p' "$KIT/deploy.env" 2>/dev/null | tail -n 1 | tr -d "\"'")"
EFMS_DEPLOY="${SENTINEL_EFMS_DEPLOY:-/opt/efms/deploy}"
EFMS_CADDYFILE="$EFMS_DEPLOY/demo-host/Caddyfile"
EFMS_COMPOSE="$EFMS_DEPLOY/demo-host/compose.demo.yaml"
EFMS_DC="$EFMS_DEPLOY/uat-host/dc.sh"
HOOK_MARK="sentinel-edge-hook"
IMPORT_RE='^[[:space:]]*import[[:space:]]+/etc/caddy/sites\.d/'

say()  { printf '\n\033[1m== %s\033[0m\n' "$*"; }
die()  { printf '\033[31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

# One deploy or chore at a time (fd 9 stays open, and so locked, across update.sh's re-exec of itself).
take_lock() {
  install -d -m 700 "$STATE"
  exec 9>"$STATE/deploy.lock"
  flock -n 9 || die "another Sentinel deploy or chore is running (see $STATE/deploy-*.log)"
}

# A value from sentinel.env: stored in single quotes, read without them (a trailing "# comment" is ignored).
envval() {
  [ -f "$ENV_FILE" ] || return 0
  sed -n "s/^$1=//p" "$ENV_FILE" | tail -n 1 \
    | sed -e "s/^'\([^']*\)'[[:space:]]*\(#.*\)\{0,1\}\$/\1/" -e 's/^"\([^"]*\)"[[:space:]]*\(#.*\)\{0,1\}$/\1/'
}

# docker compose for the stack. sentinel.env is authoritative: a variable of the same name in the caller's shell (which
# compose would otherwise prefer, even when empty) is removed first.
# The front door: "efms" (staging: the host's existing Caddy, through the hook below) or "standalone" (production on
# NITDA's own VM: the stack's edge service, compose.standalone.yaml).
# On staging only, SENTINEL_BEESOFT_SOCIAL_API_INTERNAL=1 layers compose.efms.yaml: the API and the worker join the
# "edge" network and call the BeeSoft Social API by its alias there (the fallback when the host's containers cannot
# reach its public address; deploy/README.md, Troubleshooting). Production always uses the public address.
front_door() { local f; f="$(envval SENTINEL_FRONT_DOOR)"; echo "${f:-efms}"; }
is_standalone() { [ "$(front_door)" = standalone ]; }

dc() {
  local k unset_args=() files=(-f "$KIT/compose.yaml")
  for k in $(sed -n 's/^\([A-Za-z_][A-Za-z0-9_]*\)=.*/\1/p' "$ENV_FILE" 2>/dev/null); do unset_args+=(-u "$k"); done
  if is_standalone; then
    files+=(-f "$KIT/compose.standalone.yaml")
  elif [ "$(envval SENTINEL_BEESOFT_SOCIAL_API_INTERNAL)" = 1 ]; then
    files+=(-f "$KIT/compose.efms.yaml")
  fi
  env "${unset_args[@]}" docker compose -p "$PROJECT" --project-directory "$KIT" --env-file "$ENV_FILE" \
    "${files[@]}" "$@"
}

# EFMS's own compose wrapper, run from EFMS's deploy folder, as EFMS's operators run it: its settings file is
# authoritative (a variable of the same name in this shell is removed first).
efms_dc() {
  local k unset_args=()
  for k in $(sed -n 's/^\([A-Za-z_][A-Za-z0-9_]*\)=.*/\1/p' "$EFMS_DEPLOY/uat-host/state/uat.env" 2>/dev/null); do
    unset_args+=(-u "$k")
  done
  ( cd "$EFMS_DEPLOY" && env "${unset_args[@]}" bash "$EFMS_DC" "$@" )
}

secret() { python3 -c "import secrets; print(secrets.token_urlsafe($1))"; }

# Merge settings into sentinel.env: the current file, then every KEY=value line of the files given (later wins; a value
# may be quoted and followed by a # comment). Values are stored in single quotes, the file root-only. Refuses values
# compose cannot carry. First removed from the current file, and named in the output: the settings named in
# MERGE_DROP_NAMES, and those whose name's sha256 (hex) is in MERGE_DROP_DIGESTS. With MERGE_ONLY_NAMES, only those
# names are taken from the files (any other is ignored, and named); a file that sets a name in MERGE_REFUSE_NAMES is
# refused, and nothing changes. All four are space-separated lists.
merge_env() {
  ( umask 077; touch "$ENV_FILE" )
  python3 - "$ENV_FILE" "$@" <<'PY'
import hashlib, os, re, sys
target, sources = sys.argv[1], sys.argv[2:]
drop_names = set(os.environ.get("MERGE_DROP_NAMES", "").split())
drop_digests = set(os.environ.get("MERGE_DROP_DIGESTS", "").split())
only_names = set(os.environ.get("MERGE_ONLY_NAMES", "").split())
refuse_names = set(os.environ.get("MERGE_REFUSE_NAMES", "").split())
line_re = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$")
quoted_re = re.compile(r"""^(['"])(.*?)\1\s*(?:#.*)?$""")
def read(path):
    out = {}
    with open(path) as f:
        for raw in f:
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            m = line_re.match(raw.rstrip("\n"))
            if not m:
                continue
            key, value = m.groups()
            q = quoted_re.match(value)
            if q:
                value = q.group(2)
            else:
                value = re.sub(r"\s+#.*$", "", value)
            out[key] = value
    return out
values = read(target)
incoming = {}
for src in sources:
    incoming.update(read(src))
claimed = sorted(k for k in incoming if k in refuse_names)
if claimed:
    sys.exit(f"ERROR: {', '.join(os.path.basename(s) for s in sources)} sets {' '.join(claimed)}, which this server "
             "owns (edit sentinel.env for those); nothing merged")
if only_names:
    ignored = sorted(k for k in incoming if k not in only_names)
    incoming = {k: v for k, v in incoming.items() if k in only_names}
    if ignored:
        print(f"ignored (not named in its sentinel-keys line): {' '.join(ignored)}")
removed = [k for k in sorted(values) if k in drop_names or hashlib.sha256(k.encode()).hexdigest() in drop_digests]
for key in removed:
    del values[key]
if removed:
    print(f"removed from {os.path.basename(target)}: {' '.join(removed)}")
values.update(incoming)
for key, value in values.items():
    if "'" in value or "\n" in value:
        sys.exit(f"{key}: values may not contain single quotes or line breaks")
tmp = target + ".tmp"
with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
    f.write("# Project Sentinel production settings (deploy/sentinel.env.example explains each). Root only.\n")
    for key in sorted(values):
        f.write(f"{key}='{values[key]}'\n")
os.replace(tmp, target)
PY
}

# Secrets generated on the server, once, and never replaced afterwards: DJANGO_SECRET_KEY (also signs the JWTs),
# POSTGRES_PASSWORD, and FIELD_ENCRYPTION_KEY, which encrypts the MFA secrets in the database (they can only be read
# with the key they were stored under).
ensure_generated_secrets() {
  local fresh
  fresh="$(mktemp)"
  {
    [ -n "$(envval DJANGO_SECRET_KEY)" ] || echo "DJANGO_SECRET_KEY=$(secret 50)"
    [ -n "$(envval POSTGRES_PASSWORD)" ] || echo "POSTGRES_PASSWORD=$(secret 32)"
    [ -n "$(envval FIELD_ENCRYPTION_KEY)" ] \
      || echo "FIELD_ENCRYPTION_KEY=$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')"
  } > "$fresh"
  if [ -s "$fresh" ]; then
    merge_env "$fresh"
    echo "generated: $(cut -d= -f1 "$fresh" | tr '\n' ' ')"
  fi
  rm -f "$fresh"
}

# The keys deploy.sh sends (--keys, and the first install): its upload begins with "# sentinel-keys: NAME ...", the
# names it is authoritative for (deploy.sh KEY_NAMES). Only those names are taken from it (any other line is ignored,
# and named); each of them the upload lacks is removed from sentinel.env, so a key deleted from the keys file on the
# workstation is deleted here too. A file without that line (one made by hand) is merged as it is. Either way, an
# upload that names or sets a setting this server generates or setup.sh owns is refused whole: those can never be
# claimed so.
SERVER_OWNED_KEYS="DJANGO_SECRET_KEY POSTGRES_PASSWORD FIELD_ENCRYPTION_KEY SENTINEL_HOSTNAME SENTINEL_ADMIN_EMAIL
  SENTINEL_FRONT_DOOR SENTINEL_TLS SENTINEL_VERSION SENTINEL_BACKUP_PATH SENTINEL_BACKUP_AGE_RECIPIENT SENTINEL_EDGE_NETWORK"
merge_keys() {   # merge_keys <keys file>
  local file="$1" names n owned absent=""
  names="$(sed -n '1s/^# sentinel-keys:[[:space:]]*//p' "$file")"
  if head -n 1 "$file" | grep -q '^# sentinel-keys:' && [ -z "$names" ]; then
    die "$file: its sentinel-keys line names no setting; nothing merged"
  fi
  for n in $names; do
    [[ "$n" =~ ^[A-Z][A-Z0-9_]*$ ]] || die "$file: '$n' in its sentinel-keys line is not a setting name; nothing merged"
    for owned in $SERVER_OWNED_KEYS; do
      [ "$n" != "$owned" ] || die "$file claims $n, which this server owns; nothing merged"
    done
    grep -q "^$n=" "$file" || absent="$absent $n"
  done
  MERGE_DROP_NAMES="$absent" MERGE_ONLY_NAMES="$names" MERGE_REFUSE_NAMES="$SERVER_OWNED_KEYS" merge_env "$file"
}

# Settings no release reads any more (retired with the move to the BeeSoft Social API, C-02), removed from sentinel.env
# by update.sh once the new version answers (and by dc.sh retired-keys): idempotent, and the output names what it
# removed. They are listed by the sha256 of their names, so that this kit itself names no provider: an identification,
# not a secret (the names are in older releases), hence "gitleaks:allow" for the secret scanner on each line.
RETIRED_KEY_DIGESTS=""
RETIRED_KEY_DIGESTS+=" 94ff79ffc764c8f8fb9af199b05992dad5c05096e82e2a4a937fb31e31d7fd70"   # gitleaks:allow
RETIRED_KEY_DIGESTS+=" b50dfdac64bbd2d2445be174d3110eb72d49e2ad1b508f3fcc63bb6c7ac36a61"   # gitleaks:allow
RETIRED_KEY_DIGESTS+=" 005ffd75c2faf18a9a2c8ec654c99e1d7bea6f13162953832729bd51580808de"   # gitleaks:allow
RETIRED_KEY_DIGESTS+=" ee468853c853c95a43a320201e91a71cc6c2948954b152c7d57d4b1a0f6a43c5"   # gitleaks:allow
RETIRED_KEY_DIGESTS+=" 28a0dcb8978121f1930065e82eaebad323767c14f552076be6f10a3babac0592"   # gitleaks:allow
RETIRED_KEY_DIGESTS+=" 1fb34fa95a5b1d589715bdb336ec05ffd0f68a16ee4798aa138f8d26ef251938"   # gitleaks:allow
RETIRED_KEY_DIGESTS+=" 06bca1e6bb896d1807b2ddf044905c35de6b462a0475206eb28a2b6d7ef552ac"   # gitleaks:allow
RETIRED_KEY_DIGESTS+=" 1bd386f99391d32e942fedb1400713639ee788f3980003aaa2cb6adcf85d9cff"   # gitleaks:allow
drop_env_keys() {
  MERGE_DROP_DIGESTS="$RETIRED_KEY_DIGESTS" merge_env
}

# The retired settings set in the files given (sentinel.env when none): their names, space-separated, on one line.
retired_keys_in() {
  [ $# -gt 0 ] || set -- "$ENV_FILE"
  python3 - "$RETIRED_KEY_DIGESTS" "$@" <<'PY'
import hashlib, re, sys
retired, found = set(sys.argv[1].split()), set()
for path in sys.argv[2:]:
    try:
        with open(path) as f:
            for line in f:
                m = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
                if m and hashlib.sha256(m.group(1).encode()).hexdigest() in retired:
                    found.add(m.group(1))
    except FileNotFoundError:
        pass
print(" ".join(sorted(found)))
PY
}

# What the flows and the alert emails need from the keys file: a warning, not a stop (deploy.sh --keys sends them).
warn_missing_keys() {
  [ -n "$(envval BEESOFT_SOCIAL_API_KEY)" ] || echo "WARNING: BEESOFT_SOCIAL_API_KEY is not set: flows fail at their \
first call to the BeeSoft Social API (put the client key in the keys file; deploy.sh --keys)" >&2
  case "$(envval EMAIL_BACKEND)" in
    *resend*) [ -n "$(envval RESEND_API_KEY)" ] \
                || echo "WARNING: RESEND_API_KEY is not set: alert emails cannot be sent (deploy.sh --keys)" >&2 ;;
    ""|*console*) echo "note: EMAIL_BACKEND is the console backend: alert emails reach only the worker's log" >&2 ;;
  esac
}

set_env() {   # set_env KEY value: one setting in sentinel.env
  local tmp
  tmp="$(mktemp)"
  printf '%s=%s\n' "$1" "$2" > "$tmp"
  merge_env "$tmp"
  rm -f "$tmp"
}

# Wait until every long-running service reports healthy, or give up after $1 seconds.
services() { if is_standalone; then echo "db api worker web gateway backup edge"; else echo "db api worker web gateway backup"; fi; }
wait_healthy() {
  local limit="${1:-900}" start now svc state bad SERVICES
  SERVICES="$(services)"
  start=$(date +%s)
  while :; do
    bad=""
    for svc in $SERVICES; do
      state="$(docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' \
               "$(dc ps -q "$svc" 2>/dev/null | head -n 1)" 2>/dev/null || echo missing)"
      [ "$state" = healthy ] || bad="$bad $svc:${state:-missing}"
    done
    [ -z "$bad" ] && { echo "all healthy: $SERVICES"; return 0; }
    now=$(date +%s)
    if [ $((now - start)) -ge "$limit" ]; then
      dc ps -a
      die "not healthy after ${limit}s:$bad (see: bash $KIT/dc.sh logs <service>)"
    fi
    printf '  waiting:%s\n' "$bad"
    sleep 10
  done
}

app_url() { echo "https://$(envval SENTINEL_HOSTNAME)"; }

# The host port of a Docker publish setting ("[address:]host-port:container-port"), or of the default when unset.
published_port() {
  local spec="${1:-$2}"
  spec="${spec%:*}"
  echo "${spec##*:}"
}

# Wait for the public address to answer over HTTPS, the console and the API both (the front door gets the
# certificate on the first request; that can take a minute).
wait_https() {
  local url host tls curl_opts=(-fsS -o /dev/null --max-time 20)
  url="$(app_url)" host="$(envval SENTINEL_HOSTNAME)" tls="$(envval SENTINEL_TLS)"
  if is_standalone; then
    # Checked on this server itself (its own front door, on the ports SENTINEL_HTTP(S)_PUBLISH give it), so neither
    # public DNS nor the network path matters here.
    local http_port https_port
    http_port="$(published_port "$(envval SENTINEL_HTTP_PUBLISH)" 80:80)"
    https_port="$(published_port "$(envval SENTINEL_HTTPS_PUBLISH)" 443:443)"
    case "${tls:-auto}" in
      off)      url="http://$host" curl_opts+=(--connect-to "$host:80:127.0.0.1:$http_port" -H "X-Forwarded-Proto: https") ;;
      internal) curl_opts+=(-k --connect-to "$host:443:127.0.0.1:$https_port") ;;
      *)        curl_opts+=(--connect-to "$host:443:127.0.0.1:$https_port") ;;
    esac
  fi
  for _ in $(seq 1 30); do
    if curl "${curl_opts[@]}" "$url/login" && curl "${curl_opts[@]}" "$url/health/"; then
      echo "$url answers (console and API)"
      return 0
    fi
    sleep 10
  done
  die "$url does not answer. Check: bash $KIT/dc.sh logs gateway; and the front door's log ($(is_standalone && echo 'bash dc.sh logs edge' || echo 'docker logs <the container publishing 443>'))"
}

# The version string of the code in place: both commits, and "-dirty" when either tree had uncommitted changes.
bundle_version() {
  local b="$ROOT/BUNDLE" bc wc dirty=""
  [ -f "$b" ] || { echo dev; return; }
  bc="$(sed -n 's/^backend_commit=//p' "$b" | cut -c1-8)"
  wc="$(sed -n 's/^web_commit=//p' "$b" | cut -c1-8)"
  if grep -q '_dirty=yes' "$b"; then dirty="-dirty"; fi
  echo "${bc}-${wc}${dirty}"
}

# Replace the code with the bundle's. State, backups and the edge files are outside the code and stay as they are;
# the replaced code is kept in previous/ until the next update.
unpack() {
  local bundle="$1" new="$ROOT/.unpack" d
  [ -f "$bundle" ] || die "no such bundle: $bundle"
  say "Unpacking $(basename "$bundle")"
  rm -rf "$new" && mkdir -p "$new"
  tar --no-same-owner -xzf "$bundle" -C "$new"   # files owned by root, never by uids in the archive
  [ -f "$new/sentinel/backend/deploy/compose.yaml" ] && [ -f "$new/sentinel/web/package.json" ] && [ -f "$new/sentinel/BUNDLE" ] \
    || die "$bundle does not look like a Sentinel bundle (make it with deploy/make_bundle.sh)"
  rm -rf "$ROOT/previous" && mkdir -p "$ROOT/previous"
  for d in backend web BUNDLE; do
    if [ -e "$ROOT/$d" ]; then mv "$ROOT/$d" "$ROOT/previous/$d"; fi
    mv "$new/sentinel/$d" "$ROOT/$d"
  done
  rm -rf "$new"
  echo "Code replaced ($(bundle_version)); the previous version is in $ROOT/previous"
}

# A CycloneDX SBOM of every image of this release (checklist C-04/D-09), in state/releases/<version>/sbom/, made by
# Syft from each image saved to a tar file: the Syft container gets no network and no Docker socket.
SYFT_IMAGE="anchore/syft:v1.57.2"
generate_sboms() {
  local version out tmp entry name image
  version="$(bundle_version)" out="$STATE/releases/$(bundle_version)/sbom" tmp="$ROOT/.sbom"
  say "SBOMs (CycloneDX) for $version"
  install -d -m 700 "$out" && rm -rf "$tmp" && install -d -m 700 "$tmp"
  docker pull -q "$SYFT_IMAGE" >/dev/null || { echo "WARNING: could not pull $SYFT_IMAGE; no SBOM this release" >&2; return 0; }
  for entry in api:sentinel-api:local web:sentinel-web:local gateway:sentinel-gateway:local \
               backup:sentinel-backup:local edge:sentinel-edge:local db:sentinel-db:local; do
    name="${entry%%:*}" image="${entry#*:}"
    docker image inspect "$image" >/dev/null 2>&1 || continue
    docker save "$image" -o "$tmp/$name.tar"
    if docker run --rm --network none --memory 1g -v "$tmp:/in:ro" -v "$out:/out" "$SYFT_IMAGE" \
         "docker-archive:/in/$name.tar" -o "cyclonedx-json=/out/sentinel-$name.cdx.json" -q; then
      echo "  sentinel-$name.cdx.json"
    else
      echo "WARNING: SBOM for $image failed" >&2
    fi
    rm -f "$tmp/$name.tar"
  done
  rm -rf "$tmp"
  date -u +%FT%TZ > "$out/GENERATED"
}

# Restore the newest backup into a scratch database, compare row counts with the live one, drop it, and log the
# result and the time it took (checklist D-12: a demonstrated restore). An encrypted backup needs the age private key:
#   bash dc.sh restore-test [--key /path/to/backup-key.txt]
restore_test() {
  local key="${1:-}" latest db=sentinel_restore_test start took table live restored mismatches=0 log="$STATE/restore-tests.log"
  latest="$(ls -1t "$BACKUPS"/sentinel-*.dump "$BACKUPS"/sentinel-*.dump.age 2>/dev/null | head -n 1 || true)"
  [ -n "$latest" ] || die "no backup in $BACKUPS yet (bash dc.sh exec backup sentinel-backup now)"
  say "Restore test of $(basename "$latest")"
  start=$(date +%s)
  dc exec -T db sh -c "dropdb -U sentinel --if-exists $db && createdb -U sentinel $db"
  if [[ "$latest" == *.age ]]; then
    [ -n "$key" ] && [ -f "$key" ] || die "$(basename "$latest") is encrypted: give the age private key (--key FILE)"
    dc run --rm --no-deps -T --user 0 -v "$key:/run/backup-key:ro" --entrypoint age backup \
      --decrypt --identity /run/backup-key "/backups/$(basename "$latest")" \
      | dc exec -T db pg_restore -U sentinel -d "$db" --no-owner --no-privileges
  else
    dc exec -T db pg_restore -U sentinel -d "$db" --no-owner --no-privileges < "$latest"
  fi
  took=$(( $(date +%s) - start ))
  for table in admin_users listening_sessions social_posts news_articles signals alerts audit_events; do
    live="$(dc exec -T db psql -XAt -U sentinel -d sentinel -c "select count(*) from $table" 2>/dev/null || echo ?)"
    restored="$(dc exec -T db psql -XAt -U sentinel -d "$db" -c "select count(*) from $table" 2>/dev/null || echo ?)"
    printf '  %-20s live %-8s restored %s\n' "$table" "$live" "$restored"
    [ "$restored" != "?" ] || mismatches=$((mismatches + 1))
  done
  dc exec -T db dropdb -U sentinel "$db"
  [ "$mismatches" = 0 ] || die "the restored database is missing tables (above)"
  printf '%s restore-test OK backup=%s seconds=%s\n' "$(date -u +%FT%TZ)" "$(basename "$latest")" "$took" >> "$log"
  echo "Restored and checked in ${took}s (live counts can be higher: rows added since the backup). Logged in $log"
}

keep_last_bundles() {
  [ -d "$BUNDLES" ] || return 0
  find "$BUNDLES" -maxdepth 1 -name 'sentinel-*.tar.gz' -printf '%T@ %p\n' | sort -rn | tail -n +4 | cut -d' ' -f2- \
    | xargs -r rm -f
}

ensure_edge_network() {
  local net
  net="$(edge_network)"
  docker network inspect "$net" >/dev/null 2>&1 || { docker network create "$net" >/dev/null && echo "network $net created"; }
}

# Build the images one at a time (the server is shared), migrate while the running version keeps serving, then
# restart on the new images. A failed migration stops here with the running version untouched.
build_and_start() {
  set_env SENTINEL_VERSION "$(bundle_version)"
  ensure_edge_network
  say "Building the images ($(bundle_version)); the running version keeps serving meanwhile"
  # --pull: each release builds on the newest patch build of every pinned base image, never a stale local copy
  dc build --pull migrate          # sentinel-api: the API, the worker and the migrate step
  dc build --pull web
  dc build --pull gateway backup db
  if is_standalone; then dc build --pull edge; fi
  say "Migrating (the running version keeps serving)"
  dc up -d --wait db
  dc run --rm -T migrate || die "migrate failed (output above); the running version is untouched"
  say "Starting the new version"
  dc up -d --remove-orphans
  wait_healthy 900
}

# The administrator account. First run: a new password, set once, kept in state/admin-credentials.txt (root only) and
# printed once. Later runs: the account is repaired (superuser, staff, Administrator role) if it exists and is active;
# its password, a deliberate deactivation, or its deletion are left alone. The password goes into the container
# through the environment, never a command line.
ensure_admin() {
  local email cred="$STATE/admin-credentials.txt" pw
  email="$(envval SENTINEL_ADMIN_EMAIL)"
  [ -n "$email" ] || die "SENTINEL_ADMIN_EMAIL is not set in $ENV_FILE (setup.sh --admin-email)"
  if [ -f "$cred" ]; then
    dc run --rm --no-deps -T migrate manage ensure_admin --email "$email" --repair
    return
  fi
  say "Creating the administrator account $email"
  pw="$(secret 18)"
  SENTINEL_ADMIN_PASSWORD="$pw" dc run --rm --no-deps -T -e SENTINEL_ADMIN_PASSWORD migrate \
    manage ensure_admin --email "$email" --reset-password
  ( umask 077; printf 'url=%s\nemail=%s\npassword=%s\ncreated=%s\n' "$(app_url)" "$email" "$pw" "$(date -u +%FT%TZ)" > "$cred" )
  # Never into a log: deploy.sh shows it once on the operator's terminal; it stays in the root-only file.
  echo "Administrator $email: password saved in $cred (root only)"
}

# ---------------------------------------------------------------------------------------------------------------------
# The front door (the EFMS stack's Caddy). The hook, in two of EFMS's files, each change marked "sentinel-edge-hook":
#   demo-host/Caddyfile          import /etc/caddy/sites.d/*.caddy
#   demo-host/compose.demo.yaml  the caddy service mounts /opt/edge/sites.d there and joins the "edge" network
# An EFMS update replaces /opt/efms with its bundle and so drops the hook: every Sentinel deploy (and dc.sh edge) checks
# and puts it back. Nothing of EFMS's is touched before the complete new configuration has been validated in a
# throwaway container, against both the environment of the running Caddy and the one compose would give a new one;
# EFMS's Caddy is recreated only when its container lacks the mount or the network; and if a reload or the recreate
# leaves EFMS's own site unreachable, EFMS's files and sites.d are restored and its Caddy brought back as it was.
# deploy/edge/efms-hook.patch is the same change for the EFMS repository, which makes it permanent.
#
# Other BeeSoft services on the host (the BeeSoft Social API) never write sites.d: their kits hand a site file over in
# /opt/edge/sites.pending, and ensure_edge, under Sentinel's deploy lock, is the only writer of sites.d. A handed-over
# file is applied only if edge_sites accepts it (one site block for a host on EDGE_EXTRA_SITES, nothing but a proxy to
# that host's own upstream) and the complete configuration loads with it, and the front door runs steadily with it;
# otherwise it is moved to /opt/edge/rejected and the run goes on without it. The front door is reloaded only when the
# site files differ from the digest recorded at its last successful load (sites.applied). Nothing runs unattended: a
# Sentinel deploy, or dc.sh edge, applies them. The other service's kit runs `dc.sh edge --no-wait --no-hook-repair`:
# at most a reload of EFMS's Caddy; a missing hook stops that run (putting it back is Sentinel's operator's call).
# ---------------------------------------------------------------------------------------------------------------------

edge_network() { local n; n="$(envval SENTINEL_EDGE_NETWORK)"; echo "${n:-edge}"; }

# The container publishing port 443 on this host (the front door).
edge_container() {
  local ids
  ids="$(docker ps -q --filter publish=443)"
  [ -n "$ids" ] && [ "$(printf '%s\n' "$ids" | wc -l)" -eq 1 ] || return 1
  echo "$ids"
}

edge_container_hooked() {
  local c="$1" net
  net="$(edge_network)"
  docker inspect -f '{{range .Mounts}}{{.Destination}} {{end}}' "$c" | grep -qw /etc/caddy/sites.d \
    && docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' "$c" | grep -qw "$net" \
    && docker exec "$c" grep -Eq "$IMPORT_RE" /etc/caddy/Caddyfile
}

# What compose would give a new EFMS Caddy: "<image>" on the first line, then its environment as KEY=value lines;
# with --check, succeed only if that container would have the sites.d mount and the edge network.
efms_caddy_resolved() {
  efms_dc config --format json | python3 -c '
import json, sys
svc = json.load(sys.stdin)["services"]["caddy"]
if len(sys.argv) > 1:
    mounts = [v.get("target") for v in svc.get("volumes", [])]
    sys.exit(0 if "/etc/caddy/sites.d" in mounts and sys.argv[2] in (svc.get("networks") or {}) else 1)
print(svc["image"])
env = svc.get("environment") or {}
for k, v in (env.items() if isinstance(env, dict) else (e.split("=", 1) for e in env)):
    print(k + "=" + ("" if v is None else str(v)))
' "$@"
}

render_site() {
  local host
  host="$(envval SENTINEL_HOSTNAME)"
  cat <<EOF
# Project Sentinel: https://$host -> the sentinel stack's gateway, on the shared "$(edge_network)" network.
# Written by $KIT/lib.sh on every deploy: change that, not this file.
$host {
	reverse_proxy sentinel-gateway:8080
}
EOF
}

# edge_validate <env file> <image> <Caddyfile> <sites dir>: does that configuration load?
edge_validate() {
  local out rc=0
  out="$(docker run --rm --network none --env-file "$1" -v "$3:/etc/caddy/Caddyfile:ro" -v "$4:/etc/caddy/sites.d:ro" \
         "$2" caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile 2>&1)" || rc=$?
  [ "$rc" = 0 ] || printf '%s\n' "$out" | tail -n 5 >&2
  return "$rc"
}

# Site files handed over by other BeeSoft services' kits, vetted before they come near EFMS's Caddy (Caddy's own
# validation checks syntax, not intent). Accepted: exactly one site block, for one plain host on EDGE_EXTRA_SITES, that
# holds only `reverse_proxy <that host's alias:port>` (optionally with `transport http { keepalive <time> }`) and
# `request_body { max_size <size> }`, one directive per line, brace on the same line; whole-line comments, held to the
# same characters as the rest (Caddy expands a {$VAR} placeholder even in a comment). Anything else is refused: global
# options, snippets, imports, placeholders, quotes, other directives, other upstreams.
#   edge_sites vet <file>                      "ok", or the reason (and a failure status)
#   edge_sites pending <dir> <copies dir>      per *.caddy file of <dir>: "accept <name> <sha256>" (what was read is
#                                              copied into <copies dir>) or "reject <name> <sha256|-> <reason>"
#   edge_sites digest <file|dir>               sha256 of a regular file ("-" if it is none), or of a folder's *.caddy
#                                              files, names and contents
#   edge_sites clear <dir> <name:sha256>...    remove each file still byte for byte what was read; a newer one stays
#   edge_sites reject <dir> <to dir> <name> <sha256>   move the file to <to dir>, unless it changed since it was read
# clear and reject first rename the file to a private name, atomically, so a kit handing over a newer file meanwhile
# (written, then renamed into place) never loses it.
edge_sites() {
  python3 - "$EDGE_EXTRA_SITES" "$@" <<'PY'
import hashlib, os, re, stat, sys, time

allow_spec, mode, args = sys.argv[1], sys.argv[2], sys.argv[3:]
MAX_BYTES = 4096
LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
HOST_RE = re.compile(rf"(?=.{{1,253}}\Z){LABEL}(?:\.{LABEL})+")
UPSTREAM_RE = re.compile(r"([a-z][a-z0-9-]{0,62}):([1-9][0-9]{0,4})")
NAME_RE = re.compile(r"[a-z0-9][a-z0-9-]{0,62}\.caddy")
SIZE_RE = re.compile(r"[1-9][0-9]{0,8}(?:[KMG]i?B)?", re.IGNORECASE)
KEEPALIVE_RE = re.compile(r"[1-9][0-9]{0,3}[sm]|off")


def allowed_sites():
    sites = {}
    for entry in allow_spec.split():
        host, sep, upstream = entry.partition("=")
        m = UPSTREAM_RE.fullmatch(upstream)
        if not sep or not HOST_RE.fullmatch(host) or not m or m.group(1) == "localhost" or int(m.group(2)) > 65535:
            sys.exit(f"SENTINEL_EDGE_EXTRA_SITES (deploy/deploy.env): '{entry}' is not host=docker-alias:port")
        sites[host] = upstream
    return sites


def shown(token):  # a piece of a refused file, safe to print in a log
    return re.sub(r"[^A-Za-z0-9_.:{}()/*-]", "?", token)[:48]


def vet(data, sites):
    """None when the site file is acceptable, else why not."""
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        return "not plain ASCII text"
    # Only tabs and line feeds: str.split() below would take some other control characters (0x0b, 0x0c, 0x1c-0x1f)
    # for spaces, and Caddy's own reading of them differs.
    control = re.search(r"[\x00-\x08\x0b-\x1f\x7f]", text)
    if control:
        return f"line {text.count(chr(10), 0, control.start()) + 1}: control character 0x{ord(control.group()):02x} " \
               "(only tabs and line feeds are allowed; no carriage returns)"
    state, host, seen = "top", None, set()
    for no, raw in enumerate(text.split("\n"), 1):
        line = raw.strip(" \t")
        at = f"line {no}"
        # Comment lines too: Caddy replaces {$VAR[:default]} in the file's raw text, comments included, before reading
        # it, from the '{$' to the next '}' however many lines on, so a comment could swallow lines vetted below.
        if any(c in line for c in "\"'`\\$<>|;"):
            return f"{at}: quotes, backslashes, placeholders and heredocs are not allowed (not even in a comment)"
        if not line or line.startswith("#"):
            continue
        t = line.split()
        if state in ("top", "done"):
            if t[0] == "{":
                return f"{at}: a global options block is not allowed"
            if state == "done":
                return f"{at}: only one site block per file"
            if t[0] == "import":
                return f"{at}: an import is not allowed"
            if len(t) != 2 or t[1] != "{":
                return f"{at}: expected '<host> {{' (one plain host name, the brace on the same line)"
            if not HOST_RE.fullmatch(t[0]):
                return f"{at}: '{shown(t[0])}' is not a plain host name"
            if t[0] not in sites:
                return f"{at}: {t[0]} is not on the allowlist (SENTINEL_EDGE_EXTRA_SITES in deploy/deploy.env)"
            host, state = t[0], "site"
        elif state == "site":
            if t == ["}"]:
                if "reverse_proxy" not in seen:
                    return f"{at}: the site block has no reverse_proxy"
                state = "done"
            elif t[0] in ("reverse_proxy", "request_body") and t[0] in seen:
                return f"{at}: {t[0]} appears twice"
            elif t == ["request_body", "{"]:
                seen.add("request_body")
                state = "request_body"
            elif t[0] == "reverse_proxy" and len(t) in (2, 3) and t[2:] in ([], ["{"]):
                if t[1] != sites[host]:
                    return f"{at}: {host} may only be proxied to {sites[host]}, not to '{shown(t[1])}'"
                seen.add("reverse_proxy")
                state = "reverse_proxy" if len(t) == 3 else "site"
            elif t[0] in ("reverse_proxy", "request_body"):
                return f"{at}: expected 'reverse_proxy {sites[host]}' or 'request_body {{', and nothing else on the line"
            else:
                return f"{at}: '{shown(t[0])}' is not allowed here (only reverse_proxy and request_body)"
        elif state == "request_body":
            if t == ["}"] and "max_size" in seen:
                state = "site"
            elif t[0] == "max_size" and len(t) == 2 and "max_size" not in seen and SIZE_RE.fullmatch(t[1]):
                seen.add("max_size")
            else:
                return f"{at}: request_body holds exactly one 'max_size <size>', nothing else"
        elif state == "reverse_proxy":
            if t == ["}"]:
                state = "site"
            elif t == ["transport", "http", "{"] and "transport" not in seen:
                seen.add("transport")
                state = "transport"
            else:
                return f"{at}: reverse_proxy may only hold 'transport http {{ keepalive <time> }}'"
        elif state == "transport":
            if t == ["}"] and "keepalive" in seen:
                state = "reverse_proxy"
            elif t[0] == "keepalive" and len(t) == 2 and "keepalive" not in seen and KEEPALIVE_RE.fullmatch(t[1]):
                seen.add("keepalive")
            else:
                return f"{at}: transport http holds exactly one 'keepalive <time>', nothing else"
    if state == "top":
        return "no site block"
    if state != "done":
        return "the site block is not closed (unbalanced braces)"
    return None


def read_regular(path):
    """The file's bytes (at most MAX_BYTES + 1), or None if it is not a regular file (a symbolic link, say)."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return None
        return f.read(MAX_BYTES + 1)


def digest_of(path):
    data = read_regular(path)
    return "-" if data is None else hashlib.sha256(data).hexdigest()


def digest_dir(path):
    h = hashlib.sha256()
    names = sorted(os.listdir(path)) if os.path.isdir(path) else []
    for name in names:
        p = os.path.join(path, name)
        if name.endswith(".caddy") and os.path.isfile(p):
            with open(p, "rb") as f:
                h.update(f"{name}\0{hashlib.sha256(f.read()).hexdigest()}\n".encode())
    return h.hexdigest()


def claim(directory, name):
    """Rename <name> to a private name (atomic); None if it is gone."""
    path, private = os.path.join(directory, name), os.path.join(directory, f".{name}.claimed.{os.getpid()}")
    try:
        os.rename(path, private)
    except FileNotFoundError:
        return None
    return private


def put_back(directory, name, private):
    try:
        os.link(private, os.path.join(directory, name))  # never over a newer file handed over meanwhile
        print(f"{name} changed during this run: left in {directory} for the next run")
    except FileExistsError:
        print(f"{name} changed during this run: the newest one is left in {directory} for the next run")
    os.unlink(private)


if mode == "vet":
    data = read_regular(args[0])
    reason = ("not a regular file" if data is None else
              f"larger than {MAX_BYTES} bytes" if len(data) > MAX_BYTES else vet(data, allowed_sites()))
    print(reason or "ok")
    sys.exit(1 if reason else 0)
elif mode == "pending":
    src, out = args
    sites = allowed_sites()
    for name in sorted(os.listdir(src)) if os.path.isdir(src) else []:
        if not name.endswith(".caddy"):
            continue  # a kit's file being written (it is renamed into place when complete), or a claimed one
        if not NAME_RE.fullmatch(name):
            print(f"WARNING: {src}/{shown(name)} ignored: a site file's name is lower-case letters, digits and "
                  "hyphens, then .caddy", file=sys.stderr)
            continue
        data = read_regular(os.path.join(src, name))
        digest = "-" if data is None else hashlib.sha256(data).hexdigest()
        if name == "sentinel.caddy":
            reason = "sentinel.caddy is Project Sentinel's own site file and comes only from its kit"
        elif data is None:
            reason = "not a regular file (a symbolic link?)"
        elif len(data) > MAX_BYTES:
            reason = f"larger than {MAX_BYTES} bytes"
        else:
            reason = vet(data, sites)
        if reason:
            print(f"reject {name} {digest} {reason}")
            continue
        with open(os.open(os.path.join(out, name), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644), "wb") as f:
            f.write(data)
        print(f"accept {name} {digest}")
elif mode == "digest":
    path = args[0]
    print(digest_dir(path) if os.path.isdir(path) and not os.path.islink(path) else digest_of(path))
elif mode == "clear":
    directory = args[0]
    for item in args[1:]:
        name, _, wanted = item.partition(":")
        private = claim(directory, name)
        if private is None:
            continue
        if digest_of(private) == wanted:
            os.unlink(private)
            print(f"{name} applied: removed from {directory}")
        else:
            put_back(directory, name, private)
elif mode == "reject":
    directory, to, name, wanted = args
    private = claim(directory, name)
    if private is None:
        sys.exit(0)
    if digest_of(private) == wanted:
        os.makedirs(to, mode=0o700, exist_ok=True)
        dest = os.path.join(to, f"{name}.{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.{os.getpid()}")
        os.rename(private, dest)
        print(f"  moved to {dest}; it never reached the front door")
    else:
        put_back(directory, name, private)
else:
    sys.exit(f"edge_sites: unknown mode {mode}")
PY
}

# A refused handed-over file: the reason, then out of the way (unless it changed since it was read).
edge_reject_pending() {   # <name> <sha256 as read> <reason>
  EDGE_REJECTED_COUNT=$((EDGE_REJECTED_COUNT + 1))
  printf '\033[31mREFUSED %s: %s\033[0m\n' "$EDGE_PENDING/$1" "$3" >&2
  edge_sites reject "$EDGE_PENDING" "$EDGE_REJECTED" "$1" "$2" >&2
}

# After a rollback of a run that carried handed-over files: they are refused, and ensure_edge tries once more without
# them (if the fault was EFMS's own, that run says so; their kit hands them over again once it is fixed).
edge_refuse_after_rollback() {   # <accepted "name:sha256 ...">
  local n
  echo "The front door did not run steadily with this run's handed-over site file(s): refusing them" >&2
  for n in $1; do
    edge_reject_pending "${n%%:*}" "${n#*:}" "the front door did not run steadily with it (rolled back; see above)"
  done
  EDGE_RETRY=1
}

# The candidate in <stage>: sites.d (the live site files except ours, the accepted handed-over ones over them, and
# Sentinel's own freshly rendered) and EFMS's Caddyfile with the import. <accepted>: "name:sha256 ..." whose copies,
# as read, are in <stage>/pending.
edge_stage() {   # <stage> <accepted>
  local stage="$1" n
  rm -rf "$stage/sites.d" && mkdir -p "$stage/sites.d"
  find "$EDGE_SITES" -maxdepth 1 -name '*.caddy' ! -name sentinel.caddy -exec cp -p {} "$stage/sites.d/" \;
  for n in $2; do cp "$stage/pending/${n%%:*}" "$stage/sites.d/${n%%:*}"; done
  render_site > "$stage/sites.d/sentinel.caddy"
  cp "$EFMS_CADDYFILE" "$stage/Caddyfile"
  grep -Eq "$IMPORT_RE" "$stage/Caddyfile" || printf '\nimport /etc/caddy/sites.d/*.caddy\n' >> "$stage/Caddyfile"
  # Only what the validation containers mount: the stage itself stays private (mktemp's 0700), and with it the copies
  # of EFMS's Caddy environment (env.running, env.compose), which only the docker client reads.
  chmod -R a+rX "$stage/Caddyfile" "$stage/sites.d"
}

# Does the staged configuration load, with the running Caddy's environment and with the one compose would give a new one?
edge_validate_stage() {   # <stage> <running image> <compose's image>
  edge_validate "$1/env.running" "$2" "$1/Caddyfile" "$1/sites.d" \
    && edge_validate "$1/env.compose" "$3" "$1/Caddyfile" "$1/sites.d"
}

edge_prune_backups() {   # the last 10 copies of sites.d are kept
  find "$EDGE_DIR/backups" -maxdepth 1 -type d -name 'sites.d.*' | sort -r | tail -n +11 \
    | while IFS= read -r d; do rm -rf "$d"; done
}

# EFMS's own site answering over HTTPS (any HTTP status counts; no answer at all does not).
efms_answers() {
  local c="$1" host code
  host="$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$c" | sed -n 's/^EFMS_HOSTNAME=//p')"
  [ -n "$host" ] || return 0
  for _ in 1 2 3 4 5 6; do
    code="$(curl -ks -o /dev/null -w '%{http_code}' --max-time 10 "https://$host/" || true)"
    [ -n "$code" ] && [ "$code" != 000 ] && return 0
    sleep 5
  done
  return 1
}

# Wait for the front door to run steadily (not restarting) with the hook, up to 90 s; prints its id.
wait_edge_steady() {
  local c
  for _ in $(seq 1 45); do
    if c="$(edge_container)" && [ "$(docker inspect -f '{{.State.Running}} {{.RestartCount}}' "$c")" = "true 0" ] \
       && edge_container_hooked "$c"; then
      sleep 5
      [ "$(docker inspect -f '{{.State.Running}} {{.RestartCount}}' "$c" 2>/dev/null)" = "true 0" ] && { echo "$c"; return 0; }
    fi
    sleep 2
  done
  return 1
}

EDGE_RUN_BACKUP_CADDYFILE="" EDGE_RUN_BACKUP_COMPOSE="" EDGE_RUN_PREV_SITES="" EDGE_REJECTED_COUNT=0 EDGE_RETRY=0

# Put back what this run changed: EFMS's two files (the Caddyfile in place, as it is bind-mounted), the site files
# (sites.d exactly as this run found it), then EFMS's Caddy: brought back as compose now describes it only when this
# run changed EFMS's files or it is not running, else just reloaded. The stamp is left alone.
edge_rollback() {
  local c
  echo "Rolling the front door back to how this run found it" >&2
  if [ -n "$EDGE_RUN_BACKUP_CADDYFILE" ]; then cat "$EDGE_RUN_BACKUP_CADDYFILE" > "$EFMS_CADDYFILE"; fi
  if [ -n "$EDGE_RUN_BACKUP_COMPOSE" ]; then cp -p "$EDGE_RUN_BACKUP_COMPOSE" "$EFMS_COMPOSE"; fi
  if [ -n "$EDGE_RUN_PREV_SITES" ]; then
    find "$EDGE_SITES" -maxdepth 1 -name '*.caddy' -exec rm -f {} +
    find "$EDGE_RUN_PREV_SITES" -maxdepth 1 -name '*.caddy' -exec cp -p {} "$EDGE_SITES/" \;
  fi
  if [ -n "$EDGE_RUN_BACKUP_CADDYFILE$EDGE_RUN_BACKUP_COMPOSE" ] || ! edge_container >/dev/null; then
    efms_dc up -d --no-deps caddy >&2 || true
  fi
  if c="$(edge_container)"; then docker exec "$c" caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 || true; fi
}

# The hook in EFMS's own files (read only): the import in its Caddyfile, and the mount and network in its compose files.
efms_files_hooked() {
  grep -Eq "$IMPORT_RE" "$EFMS_CADDYFILE" && efms_caddy_resolved --check "$(edge_network)"
}

patch_efms_caddyfile() {
  if grep -Eq "$IMPORT_RE" "$EFMS_CADDYFILE"; then return 0; fi
  grep -q "$HOOK_MARK" "$EFMS_CADDYFILE" \
    && die "EFMS's Caddyfile carries the $HOOK_MARK marker but no import of /etc/caddy/sites.d: changed by hand? Left alone."
  EDGE_RUN_BACKUP_CADDYFILE="$EDGE_DIR/backups/Caddyfile.$(date -u +%Y%m%dT%H%M%SZ)"
  cp -p "$EFMS_CADDYFILE" "$EDGE_RUN_BACKUP_CADDYFILE"
  # Appended in place (>>): the file is bind-mounted into the running container, which must keep seeing the same file.
  printf '\n# %s: the sites of other projects on this host, one file each (Project Sentinel: /opt/edge/sites.d/sentinel.caddy)\nimport /etc/caddy/sites.d/*.caddy\n' \
    "$HOOK_MARK" >> "$EFMS_CADDYFILE"
  echo "EFMS Caddyfile: import of $EDGE_SITES added"
}

patch_efms_compose() {
  local net
  net="$(edge_network)"
  if efms_caddy_resolved --check "$net"; then return 0; fi
  grep -q "$HOOK_MARK" "$EFMS_COMPOSE" \
    && die "EFMS's compose.demo.yaml carries the $HOOK_MARK marker but its caddy lacks the sites.d mount or the $net network: changed by hand? Left alone."
  EDGE_RUN_BACKUP_COMPOSE="$EDGE_DIR/backups/compose.demo.yaml.$(date -u +%Y%m%dT%H%M%SZ)"
  cp -p "$EFMS_COMPOSE" "$EDGE_RUN_BACKUP_COMPOSE"
  python3 - "$EFMS_COMPOSE" "$EDGE_SITES" "$net" "$HOOK_MARK" <<'PY' || { edge_rollback; die "could not patch $EFMS_COMPOSE (restored)"; }
import sys
path, sites, net, mark = sys.argv[1:]
lines = open(path).read().split("\n")
try:
    start = lines.index("  caddy:")
except ValueError:
    sys.exit("no '  caddy:' service in " + path)
end = next((i for i in range(start + 1, len(lines)) if lines[i] and not lines[i].startswith("   ")), len(lines))
block = lines[start:end]
vol = next((i for i, l in enumerate(block) if l == "    volumes:"), None)
if vol is None:
    sys.exit("the caddy service has no 'volumes:' list")
last = vol
while last + 1 < len(block) and block[last + 1].startswith("      - "):
    last += 1
if any(l.startswith("    networks:") for l in block) or any(l == "networks:" for l in lines):
    sys.exit("networks are already declared; add the hook by hand (deploy/edge/efms-hook.patch)")
block.insert(last + 1, f"      - {sites}:/etc/caddy/sites.d:ro   # {mark}")
while block and block[-1] == "":
    block.pop()
block += [f"    networks: [default, {net}]   # {mark}: other projects' gateways (Project Sentinel)", ""]
lines[start:end] = block
text = "\n".join(lines).rstrip("\n") + "\n"
text += f"\n# {mark}: the network the front door shares with other projects' gateways\nnetworks:\n  {net}:\n    external: true\n    name: {net}\n"
open(path, "w").write(text)
PY
  if ! efms_dc config -q || ! efms_caddy_resolved --check "$net"; then
    edge_rollback
    die "EFMS's compose files do not take the hook as expected; restored"
  fi
  echo "EFMS compose.demo.yaml: caddy mounts $EDGE_SITES and joins the $net network"
}

# ensure_edge [--no-hook-repair]
# --no-hook-repair: the reload-only mode, for a run on another BeeSoft service's behalf (its kit's hand-over runs dc.sh
# edge with it). Nothing of EFMS's is changed and its Caddy is never recreated: when the hook is missing from EFMS's
# files or its running Caddy, the run stops before step 4 and leaves the handed-over files pending.
# If loading the new configuration fails (step 5) while it carries handed-over files, the run rolls back, refuses them
# (moved to rejected/, each only if unchanged since it was read) and tries once more without them, so a bad hand-over
# never blocks a Sentinel deploy.
ensure_edge() {
  local mode="${1:-}"
  case "$mode" in ""|--no-hook-repair) ;; *) die "ensure_edge: unknown option $mode" ;; esac
  EDGE_REJECTED_COUNT=0 EDGE_RETRY=0
  edge_run "$mode"
  if [ "$EDGE_RETRY" = 1 ]; then
    EDGE_RETRY=2
    echo "Trying the front door again without the refused handed-over site file(s)" >&2
    edge_run "$mode"
  fi
}

edge_run() {
  local mode="$1" c stage running_image resolved verdict name digest reason accepted="" n f staged
  say "Front door: $(app_url) through the host's Caddy${mode:+ ($mode: a reload at most)}"
  [ -f "$EFMS_CADDYFILE" ] && [ -f "$EFMS_COMPOSE" ] && [ -f "$EFMS_DC" ] \
    || die "the EFMS front door is not where this kit expects it ($EFMS_DEPLOY); see deploy/README.md, 'The front door'"
  ensure_edge_network
  install -d -m 755 "$EDGE_SITES" "$EDGE_PENDING"
  install -d -m 700 "$EDGE_DIR/backups"
  c="$(edge_container)" || die "no single container publishes port 443"
  stage="$(mktemp -d)"
  mkdir -p "$stage/pending"

  # 1. Site files handed over by other BeeSoft services' kits: vetted; a copy of each accepted one, as read, is what
  #    this run applies.
  edge_sites pending "$EDGE_PENDING" "$stage/pending" > "$stage/pending.txt" \
    || { rm -rf "$stage"; die "could not vet the site files in $EDGE_PENDING (above); EFMS untouched"; }
  while read -r verdict name digest reason; do
    case "$verdict" in
      accept) accepted="$accepted $name:$digest"; echo "handed-over site file accepted: $name" ;;
      reject) edge_reject_pending "$name" "$digest" "$reason" ;;
    esac
  done < "$stage/pending.txt"

  # 2. The complete new configuration, staged and validated; nothing of EFMS's is touched yet. If it does not load
  #    with the handed-over files, they are refused and the run goes on without them.
  docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$c" | grep -v '^$' > "$stage/env.running"
  running_image="$(docker inspect -f '{{.Config.Image}}' "$c")"
  resolved="$(efms_caddy_resolved)" || { rm -rf "$stage"; die "could not read EFMS's compose configuration"; }
  printf '%s\n' "$resolved" | tail -n +2 > "$stage/env.compose"
  edge_stage "$stage" "$accepted"
  if ! edge_validate_stage "$stage" "$running_image" "$(printf '%s\n' "$resolved" | head -n 1)"; then
    if [ -z "$accepted" ]; then
      rm -rf "$stage"
      die "the front door's configuration would not load with Sentinel's site (above); EFMS untouched"
    fi
    echo "The configuration does not load with the handed-over site file(s); trying without them" >&2
    edge_stage "$stage" ""
    if ! edge_validate_stage "$stage" "$running_image" "$(printf '%s\n' "$resolved" | head -n 1)"; then
      rm -rf "$stage"
      die "the front door's configuration would not load even without the handed-over site files (above); EFMS untouched"
    fi
    for n in $accepted; do
      edge_reject_pending "${n%%:*}" "${n#*:}" "the front door's configuration does not load with it (Caddy's message above)"
    done
    accepted=""
  fi

  # 3. Nothing to do when the hook is in place and the staged site files are exactly the ones the front door loaded
  #    last time (the stamp); handed-over files identical to them are done with.
  staged="$(edge_sites digest "$stage/sites.d")"
  if edge_container_hooked "$c" && [ "$staged" = "$(edge_sites digest "$EDGE_SITES")" ] \
     && [ "$staged" = "$(cat "$EDGE_STAMP" 2>/dev/null || true)" ]; then
    rm -rf "$stage"
    # shellcheck disable=SC2086  # "name:sha256" words
    [ -z "$accepted" ] || edge_sites clear "$EDGE_PENDING" $accepted
    echo "front door already serves $(app_url) and the other site files (unchanged)"
    return 0
  fi
  if [ "$mode" = --no-hook-repair ] && ! { edge_container_hooked "$c" && efms_files_hooked; }; then
    rm -rf "$stage"
    die "the front door's hook is missing (an EFMS update?): nothing changed, the handed-over files stay pending. \
Putting the hook back is a change to EFMS's files (and may recreate its Caddy): Project Sentinel's operator runs \
bash $KIT/dc.sh edge"
  fi

  # 4. Apply: the site files (sites.d copied first, for the rollback), then the hook in EFMS's files where missing.
  EDGE_RUN_BACKUP_CADDYFILE="" EDGE_RUN_BACKUP_COMPOSE=""
  EDGE_RUN_PREV_SITES="$(mktemp -d "$EDGE_DIR/backups/sites.d.$(date -u +%Y%m%dT%H%M%SZ).XXXXXX")"
  find "$EDGE_SITES" -maxdepth 1 -name '*.caddy' -exec cp -p {} "$EDGE_RUN_PREV_SITES/" \;
  for f in "$stage/sites.d"/*.caddy; do
    cmp -s "$f" "$EDGE_SITES/${f##*/}" || { install -m 644 "$f" "$EDGE_SITES/${f##*/}"; echo "site file written: ${f##*/}"; }
  done
  rm -rf "$stage"
  patch_efms_caddyfile
  patch_efms_compose

  # 5. Load it: a graceful reload when the container already has the mount and the network, else one recreate. On
  #    failure everything is rolled back; handed-over files in this run are then refused and the run tried once more
  #    without them (ensure_edge).
  if edge_container_hooked "$c"; then
    if ! docker exec "$c" caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 || ! efms_answers "$c"; then
      edge_rollback
      if [ -n "$accepted" ] && [ "$EDGE_RETRY" = 0 ]; then edge_refuse_after_rollback "$accepted"; return 0; fi
      die "the front door did not take the new configuration; rolled back (docker logs $c)"
    fi
    echo "front door reloaded"
  else
    echo "Recreating EFMS's Caddy once with the hook (EFMS is unreachable for a few seconds; its certificates are kept)"
    if ! efms_dc up -d --no-deps caddy || ! c="$(wait_edge_steady)" || ! efms_answers "$c"; then
      edge_rollback
      if [ -n "$accepted" ] && [ "$EDGE_RETRY" = 0 ]; then edge_refuse_after_rollback "$accepted"; return 0; fi
      die "EFMS's Caddy did not come back healthy with the hook; rolled back to its previous configuration"
    fi
    echo "front door recreated with the hook"
  fi

  # 6. Recorded: the stamp of what the front door now serves; then the handed-over files applied (each only if it is
  #    still what was applied: one handed over meanwhile stays for the next run).
  edge_sites digest "$EDGE_SITES" > "$EDGE_STAMP.tmp" && mv "$EDGE_STAMP.tmp" "$EDGE_STAMP"
  # shellcheck disable=SC2086  # "name:sha256" words
  [ -z "$accepted" ] || edge_sites clear "$EDGE_PENDING" $accepted
  edge_prune_backups
}
