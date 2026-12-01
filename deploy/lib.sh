# Shared by setup.sh, update.sh and dc.sh on the server (sourced, not run).
#
# Layout on the server:
#   /opt/sentinel/backend      the backend's code; this kit is backend/deploy
#   /opt/sentinel/web          the web console's code
#   /opt/sentinel/BUNDLE       which commits these are (written by make_bundle.sh)
#   /opt/sentinel/state        root-only: sentinel.env (settings and secrets), admin-credentials.txt, deploy logs, lock
#   /opt/sentinel/backups      the database dumps (the backup service writes them)
#   /opt/sentinel/bundles      the uploaded bundles (the last three are kept)
#   /opt/sentinel/previous     the code of the version before the last update
#   /opt/edge/sites.d          the front door's per-project site files (sentinel.caddy is ours)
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
front_door() { local f; f="$(envval SENTINEL_FRONT_DOOR)"; echo "${f:-efms}"; }
is_standalone() { [ "$(front_door)" = standalone ]; }

dc() {
  local k unset_args=() files=(-f "$KIT/compose.yaml")
  for k in $(sed -n 's/^\([A-Za-z_][A-Za-z0-9_]*\)=.*/\1/p' "$ENV_FILE" 2>/dev/null); do unset_args+=(-u "$k"); done
  if is_standalone; then files+=(-f "$KIT/compose.standalone.yaml"); fi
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
# compose cannot carry.
merge_env() {
  ( umask 077; touch "$ENV_FILE" )
  python3 - "$ENV_FILE" "$@" <<'PY'
import os, re, sys
target, sources = sys.argv[1], sys.argv[2:]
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
for src in sources:
    values.update(read(src))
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
  local url i host tls curl_opts=(-fsS -o /dev/null --max-time 20)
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
  for i in $(seq 1 30); do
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
# leaves EFMS's own site unreachable, EFMS's files are restored and its Caddy brought back as it was.
# deploy/edge/efms-hook.patch is the same change for the EFMS repository, which makes it permanent.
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

# EFMS's own site answering over HTTPS (any HTTP status counts; no answer at all does not).
efms_answers() {
  local c="$1" host code i
  host="$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$c" | sed -n 's/^EFMS_HOSTNAME=//p')"
  [ -n "$host" ] || return 0
  for i in 1 2 3 4 5 6; do
    code="$(curl -ks -o /dev/null -w '%{http_code}' --max-time 10 "https://$host/" || true)"
    [ -n "$code" ] && [ "$code" != 000 ] && return 0
    sleep 5
  done
  return 1
}

# Wait for the front door to run steadily (not restarting) with the hook, up to 90 s; prints its id.
wait_edge_steady() {
  local c i
  for i in $(seq 1 45); do
    if c="$(edge_container)" && [ "$(docker inspect -f '{{.State.Running}} {{.RestartCount}}' "$c")" = "true 0" ] \
       && edge_container_hooked "$c"; then
      sleep 5
      [ "$(docker inspect -f '{{.State.Running}} {{.RestartCount}}' "$c" 2>/dev/null)" = "true 0" ] && { echo "$c"; return 0; }
    fi
    sleep 2
  done
  return 1
}

EDGE_RUN_BACKUP_CADDYFILE="" EDGE_RUN_BACKUP_COMPOSE="" EDGE_RUN_PREV_SITE=""

# Put back what this run changed: EFMS's two files (the Caddyfile in place, as it is bind-mounted), our site file, then
# EFMS's Caddy as compose now describes it.
edge_rollback() {
  echo "Rolling the front door back to how this run found it" >&2
  if [ -n "$EDGE_RUN_BACKUP_CADDYFILE" ]; then cat "$EDGE_RUN_BACKUP_CADDYFILE" > "$EFMS_CADDYFILE"; fi
  if [ -n "$EDGE_RUN_BACKUP_COMPOSE" ]; then cp -p "$EDGE_RUN_BACKUP_COMPOSE" "$EFMS_COMPOSE"; fi
  if [ -n "$EDGE_RUN_PREV_SITE" ]; then cp -p "$EDGE_RUN_PREV_SITE" "$EDGE_SITES/sentinel.caddy"; else rm -f "$EDGE_SITES/sentinel.caddy"; fi
  efms_dc up -d --no-deps caddy >&2 || true
  local c
  if c="$(edge_container)"; then docker exec "$c" caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 || true; fi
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

ensure_edge() {
  local c stage running_image resolved
  say "Front door: $(app_url) through the host's Caddy"
  [ -f "$EFMS_CADDYFILE" ] && [ -f "$EFMS_COMPOSE" ] && [ -f "$EFMS_DC" ] \
    || die "the EFMS front door is not where this kit expects it ($EFMS_DEPLOY); see deploy/README.md, 'The front door'"
  ensure_edge_network
  install -d -m 755 "$EDGE_SITES"
  install -d -m 700 "$EDGE_DIR/backups"
  c="$(edge_container)" || die "no single container publishes port 443"

  # 1. The complete new configuration, staged and validated; nothing of EFMS's is touched yet.
  stage="$(mktemp -d)"
  mkdir -p "$stage/sites.d"
  find "$EDGE_SITES" -maxdepth 1 -name '*.caddy' ! -name sentinel.caddy -exec cp -p {} "$stage/sites.d/" \;
  render_site > "$stage/sites.d/sentinel.caddy"
  cp "$EFMS_CADDYFILE" "$stage/Caddyfile"
  grep -Eq "$IMPORT_RE" "$stage/Caddyfile" || printf '\nimport /etc/caddy/sites.d/*.caddy\n' >> "$stage/Caddyfile"
  docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$c" | grep -v '^$' > "$stage/env.running"
  running_image="$(docker inspect -f '{{.Config.Image}}' "$c")"
  resolved="$(efms_caddy_resolved)" || die "could not read EFMS's compose configuration"
  printf '%s\n' "$resolved" | tail -n +2 > "$stage/env.compose"
  chmod -R a+rX "$stage"
  if ! edge_validate "$stage/env.running" "$running_image" "$stage/Caddyfile" "$stage/sites.d" \
     || ! edge_validate "$stage/env.compose" "$(printf '%s\n' "$resolved" | head -n 1)" "$stage/Caddyfile" "$stage/sites.d"; then
    rm -rf "$stage"
    die "the front door's configuration would not load with Sentinel's site (above); EFMS untouched"
  fi

  # 2. Already in place and unchanged: nothing to do.
  if edge_container_hooked "$c" && cmp -s "$stage/sites.d/sentinel.caddy" "$EDGE_SITES/sentinel.caddy"; then
    rm -rf "$stage"
    echo "front door already serves $(app_url) (unchanged)"
    return 0
  fi

  # 3. Apply: our site file, then the hook in EFMS's files where missing.
  EDGE_RUN_BACKUP_CADDYFILE="" EDGE_RUN_BACKUP_COMPOSE="" EDGE_RUN_PREV_SITE=""
  if [ -f "$EDGE_SITES/sentinel.caddy" ]; then
    EDGE_RUN_PREV_SITE="$EDGE_DIR/backups/sentinel.caddy.$(date -u +%Y%m%dT%H%M%SZ)"
    cp -p "$EDGE_SITES/sentinel.caddy" "$EDGE_RUN_PREV_SITE"
  fi
  install -m 644 "$stage/sites.d/sentinel.caddy" "$EDGE_SITES/sentinel.caddy"
  rm -rf "$stage"
  patch_efms_caddyfile
  patch_efms_compose

  # 4. Load it: a graceful reload when the container already has the mount and the network, else one recreate.
  if edge_container_hooked "$c"; then
    if ! docker exec "$c" caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 || ! efms_answers "$c"; then
      edge_rollback
      die "the front door did not take the new configuration; rolled back (docker logs $c)"
    fi
    echo "front door reloaded"
  else
    echo "Recreating EFMS's Caddy once with the hook (EFMS is unreachable for a few seconds; its certificates are kept)"
    if ! efms_dc up -d --no-deps caddy || ! c="$(wait_edge_steady)" || ! efms_answers "$c"; then
      edge_rollback
      die "EFMS's Caddy did not come back healthy with the hook; rolled back to its previous configuration"
    fi
    echo "front door recreated with the hook"
  fi
}
