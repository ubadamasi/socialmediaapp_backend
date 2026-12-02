#!/usr/bin/env bash
# Offline rehearsal of the staging front door's site-file handling (lib.sh: ensure_edge, edge_sites). It never touches a
# real host: a temporary folder stands in for /opt/edge and /opt/efms (with a dummy EFMS Caddyfile), and a throwaway
# Caddy container on an internal Docker network (no outside traffic; certificates from Caddy's own authority, never
# ACME) stands in for EFMS's Caddy. Only EFMS's compose wrapper and the lookup of the container on port 443 are stubbed:
# the vetting, the staging, both validations (throwaway containers, --network none), the reload, the rollback, the
# retry without refused hand-overs, the reload-only mode (--no-hook-repair), the stamp and the clean-up of handed-over
# files are the kit's own code, run with errexit as a deploy runs them.
#   bash deploy/tests/edge-rehearsal.sh [site file ...]
# Each site file given is also vetted against the kit's real allowlist (deploy.env), e.g. one the BeeSoft Social API
# kit rendered. Needs Docker (caddy:2.11.9-alpine, the front door's version) and python3. Exit status 0: all passed.
# shellcheck source-path=SCRIPTDIR disable=SC2317  # the stubs below are called by lib.sh's functions
set -euo pipefail
TESTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMAGE=caddy:2.11.9-alpine
T="$(mktemp -d "${TMPDIR:-/tmp}/edge-rehearsal.XXXXXX")"
T="$(cd "$T" && pwd -P)"   # Docker Desktop mounts the real path
NET="sentinel-edge-rehearsal-$$"
CID="" RC=0
TALLY="$T/tally"   # one line per result: many cases run at the end of a pipeline (a subshell), so counters would be lost
: > "$TALLY"

cleanup() {
  if [ -n "$CID" ]; then command docker rm -f "$CID" >/dev/null 2>&1 || true; fi
  command docker network rm "$NET" >/dev/null 2>&1 || true
  rm -rf "$T"
}
trap cleanup EXIT

ok()    { echo ok >> "$TALLY"; printf '  \033[32mok\033[0m    %s\n' "$1"; }
bad()   { echo FAIL >> "$TALLY"; printf '  \033[31mFAIL\033[0m  %s\n' "$1"; }
check() { local what="$1"; shift; if "$@"; then ok "$what"; else bad "$what"; fi; }
section() { printf '\n\033[1m%s\033[0m\n' "$*"; }
check_rc() {   # check_rc <run> <what>: the run succeeded (else its log is shown)
  if [ "$RC" = 0 ]; then ok "$2"; else bad "$2 (status $RC)"; sed 's/^/        | /' "$T/$1.log"; fi
}

# --- The kit, pointed at the temporary server -----------------------------------------------------------------------
export SENTINEL_EDGE_DIR="$T/edge" SENTINEL_EFMS_DEPLOY="$T/efms/deploy"
# shellcheck source=../lib.sh
source "$TESTS/../lib.sh"
REAL_EXTRA_SITES="$EDGE_EXTRA_SITES"
STATE="$T/state" ENV_FILE="$T/state/sentinel.env"
export TMPDIR="$T/tmp"
EDGE_EXTRA_SITES="social-api.rehearsal.test=beesoft-social-api:8080 other.rehearsal.test=other-service:9000"
mkdir -p "$STATE" "$TMPDIR" "$EDGE_SITES" "$EDGE_PENDING" "$(dirname "$EFMS_CADDYFILE")" "$(dirname "$EFMS_DC")"
printf "SENTINEL_HOSTNAME='sentinel.rehearsal.test'\nSENTINEL_EDGE_NETWORK='%s'\n" "$NET" > "$ENV_FILE"
cat > "$EFMS_CADDYFILE" <<'EOF'
# The rehearsal's stand-in for EFMS's demo-host/Caddyfile, already carrying the hook.
{
	local_certs
	skip_install_trust
}

{$EFMS_HOSTNAME} {
	respond "EFMS" 200
}

# sentinel-edge-hook: the sites of other projects on this host, one file each
import /etc/caddy/sites.d/*.caddy
EOF
echo "services: {}" > "$EFMS_COMPOSE"
echo "# stub" > "$EFMS_DC"
cp "$EFMS_CADDYFILE" "$T/efms-caddyfile.before"

# --- Stubs: the stand-in front door instead of the host's, EFMS's compose wrapper, and a count of reloads -----------
edge_container() { echo "$CID"; }
COMPOSE_HOOKED=1   # 0: EFMS's compose files as an EFMS update leaves them (no sites.d mount, no edge network)
efms_dc() {
  if [ "$*" = "config --format json" ]; then
    printf '{"services":{"caddy":{"image":"%s","environment":{"EFMS_HOSTNAME":"efms.rehearsal.test"},' "$IMAGE"
    if [ "$COMPOSE_HOOKED" = 1 ]; then
      printf '"volumes":[{"target":"/etc/caddy/sites.d"}],"networks":{"%s":null}}}}\n' "$NET"
    else
      printf '"volumes":[],"networks":{"default":null}}}}\n'
    fi
  else
    echo "efms_dc $*" >> "$T/efms_dc.log"
  fi
}
docker() {
  if [ "${1:-}" = exec ] && [ "${3:-}" = caddy ] && [ "${4:-}" = reload ]; then echo reload >> "$T/reloads"; fi
  command docker "$@"
}
caddy_up() { command docker exec "$1" wget -q -O /dev/null http://127.0.0.1:2019/config/; }
efms_answers() { caddy_up "$1"; }

reloads() { if [ -f "$T/reloads" ]; then wc -l < "$T/reloads" | tr -d ' '; else echo 0; fi; }
served()  { command docker exec "$CID" wget -q -O - http://127.0.0.1:2019/config/ | grep -q "\"$1\""; }
upstreams_of() {   # upstreams_of <host>: the upstreams the front door's routes for that host dial, space-separated
  command docker exec "$CID" wget -q -O - http://127.0.0.1:2019/config/ | python3 -c '
import json, sys
dials = set()
def walk(o):
    if isinstance(o, dict):
        dials.update([o["dial"]] if "dial" in o else [])
        o = list(o.values())
    for v in o if isinstance(o, list) else []:
        walk(v)
for server in json.load(sys.stdin)["apps"]["http"]["servers"].values():
    for route in server.get("routes", []):
        if any(sys.argv[1] in m.get("host", []) for m in route.get("match", [])):
            walk(route.get("handle", []))
print(" ".join(sorted(dials)))' "$1"
}
logged()  { grep -q -- "$2" "$T/$1.log"; }
stamp_matches() { [ "$(cat "$EDGE_STAMP")" = "$(edge_sites digest "$EDGE_SITES")" ]; }
efms_untouched() { cmp -s "$EFMS_CADDYFILE" "$T/efms-caddyfile.before"; }
# ensure_edge as a deploy runs it (errexit on), in a subshell of its own; its status in RC, its output in $T/<name>.log
run_edge() {   # run_edge <name> [--no-hook-repair]
  local name="$1"; shift
  RC=0
  ( ensure_edge "$@" ) > "$T/$name.log" 2>&1 &
  wait $! || RC=$?
}
compose_calls() { { grep '^efms_dc up' "$T/efms_dc.log" 2>/dev/null || true; } | wc -l | tr -d ' '; }

bsa_site() {   # bsa_site <host> <max_size>: the shape of the BeeSoft Social API kit's site file
  cat <<EOF
# BeeSoft Social API: https://$1 (written by its kit, applied by the ensure_edge of Project Sentinel)
$1 {
	request_body {
		max_size $2
	}
	reverse_proxy beesoft-social-api:8080 {
		transport http {
			keepalive 60s
		}
	}
}
EOF
}
# A pair that, before comments were held to the same characters, passed the vetting file by file and still sent one
# allowed host's traffic to another's upstream: Caddy expands {$VAR[:default]} in the raw text, comments included, from
# the '{$' to the next '}' over line breaks, and carries a block left open at the end of one imported file into the next.
# Loaded together they route social-api.rehearsal.test to other-service:9000, and other.rehearsal.test disappears.
cross_host_t() { printf 'social-api.rehearsal.test {\n\t# {$X\n\treverse_proxy beesoft-social-api:8080\n\t# }\n\t# {$W\n}\n'; }
cross_host_u() { printf '# {$Y\nother.rehearsal.test {\n\t# :\n\treverse_proxy other-service:9000\n\t# }\n# }\n}\n'; }
handover() {   # handover <name> < site file: as a kit does it, written under a temporary name, then renamed into place
  cat > "$EDGE_PENDING/.$1.tmp"
  mv "$EDGE_PENDING/.$1.tmp" "$EDGE_PENDING/$1"
}

# --- 1. Vetting (edge_sites vet) ------------------------------------------------------------------------------------
vet_case() {   # vet_case accept|refuse <what> < site file
  local f="$T/vet.caddy" out rc=0
  cat > "$f"
  out="$(edge_sites vet "$f" 2>&1)" || rc=$?
  if [ "$1" = accept ]; then
    if [ "$rc" = 0 ]; then ok "accepted: $2"; else bad "accepted: $2 (refused: $out)"; fi
  else
    if [ "$rc" != 0 ]; then ok "refused: $2 -> $out"; else bad "refused: $2 (accepted)"; fi
  fi
}
site() { printf 'social-api.rehearsal.test {\n%s\n}\n' "$1"; }

section "1. Vetting a handed-over site file (allowlist: $EDGE_EXTRA_SITES)"
bsa_site social-api.rehearsal.test 2MB | vet_case accept "the BeeSoft Social API shape (request_body, reverse_proxy, keepalive)"
printf 'other.rehearsal.test {\n\treverse_proxy other-service:9000\n}\n' | vet_case accept "a bare reverse_proxy"
printf '# a comment\n\nother.rehearsal.test {\n\t# another\n\treverse_proxy other-service:9000\n\n}\n# end\n' \
  | vet_case accept "whole-line comments and blank lines"
bsa_site social-api.rehearsal.test 2MB | sed '$d' | vet_case refuse "malformed: the site block is not closed"
printf 'social-api.rehearsal.test\n{\n\treverse_proxy beesoft-social-api:8080\n}\n' | vet_case refuse "malformed: brace on the next line"
printf '}\n' | vet_case refuse "malformed: a stray closing brace"
: | vet_case refuse "malformed: empty"
{ printf '{\n\tadmin 0.0.0.0:2019\n}\n'; bsa_site social-api.rehearsal.test 2MB; } | vet_case refuse "a global options block"
{ bsa_site social-api.rehearsal.test 2MB; printf 'other.rehearsal.test {\n\treverse_proxy other-service:9000\n}\n'; } \
  | vet_case refuse "two site blocks"
site $'\treverse_proxy beesoft-social-api:8080\n\theader X-Leak {env.SECRET}' | vet_case refuse "extra directive: header with a placeholder"
site $'\treverse_proxy beesoft-social-api:8080\n\tlog' | vet_case refuse "extra directive: log"
site $'\trespond "hello" 200' | vet_case refuse "extra directive: respond"
site $'\treverse_proxy beesoft-social-api:8080 {\n\t\theader_up Host evil\n\t}' | vet_case refuse "extra subdirective in reverse_proxy"
site $'\treverse_proxy beesoft-social-api:8080 {\n\t\ttransport fastcgi {\n\t\t\tkeepalive 60s\n\t\t}\n\t}' \
  | vet_case refuse "a transport other than http"
site $'\treverse_proxy beesoft-social-api:8080 {\n\t\ttransport http {\n\t\t\tkeepalive 60s\n\t\t\ttls\n\t\t}\n\t}' \
  | vet_case refuse "extra transport option"
site $'\treverse_proxy beesoft-social-api:8080\n\treverse_proxy beesoft-social-api:8080' | vet_case refuse "reverse_proxy twice"
site $'\trequest_body {\n\t\tmax_size 2MB\n\t}' | vet_case refuse "no reverse_proxy"
site $'\treverse_proxy {$UPSTREAM}' | vet_case refuse "a placeholder upstream"
# Comments are held to the same characters: Caddy expands {$VAR[:default]} before it reads comments, across lines.
site $'\t# {$NOPE\n\treverse_proxy beesoft-social-api:8080\n\t# }' \
  | vet_case refuse "a placeholder begun in a comment ('# {\$NOPE' ... '# }' would swallow the reverse_proxy)"
cross_host_t | vet_case refuse "cross-host pair, first file (its proxy and closing brace swallowed by comments)"
cross_host_u | vet_case refuse "cross-host pair, second file (continues the first file's open block)"
for c in '"' "'" '`' '\' '<<EOF' '|' ';' '>'; do
  site "$(printf '\t# a comment with %s in it\n\treverse_proxy beesoft-social-api:8080' "$c")" \
    | vet_case refuse "$c in a comment"
done
site $'\treverse_proxy localhost:2019' | vet_case refuse "an upstream other than the host's own (Caddy's admin API)"
site $'\treverse_proxy other-service:9000' | vet_case refuse "another allowed host's upstream"
site $'\treverse_proxy beesoft-social-api:8080 # trailing comment' | vet_case refuse "a comment after a directive"
bsa_site evil.rehearsal.test 2MB | vet_case refuse "a host not on the allowlist"
bsa_site social-api.rehearsal.test 2MB | sed 's/^social-api.rehearsal.test {/social-api.rehearsal.test, other.rehearsal.test {/' \
  | vet_case refuse "two addresses in one block"
bsa_site social-api.rehearsal.test 2MB | sed 's/^social-api.rehearsal.test {/*.rehearsal.test {/' | vet_case refuse "a wildcard address"
bsa_site social-api.rehearsal.test 2MB | sed 's|^social-api.rehearsal.test {|https://social-api.rehearsal.test {|' \
  | vet_case refuse "an address with a scheme"
printf 'import /etc/caddy/Caddyfile\n' | vet_case refuse "an import"
printf '(common) {\n\treverse_proxy beesoft-social-api:8080\n}\n' | vet_case refuse "a snippet"
bsa_site social-api.rehearsal.test 2MB | awk '{ printf "%s\r\n", $0 }' | vet_case refuse "CRLF line endings"
bsa_site social-api.rehearsal.test 2MB | sed "s/max_size 2MB/max_size 2$(printf '\320\234')B/" | vet_case refuse "non-ASCII text"
bsa_site social-api.rehearsal.test 2XB | vet_case refuse "a malformed size"
# Control characters: Python's str.split() takes 0x0b, 0x0c and 0x1c-0x1f for spaces, Caddy does not; only TAB and LF pass.
for byte in 001 010 013 014 034 035 036 037 177; do
  bsa_site social-api.rehearsal.test 2MB | sed "s/max_size 2MB/max_size$(printf '%b' "\\0$byte")2MB/" \
    | vet_case refuse "control character \\$byte (octal) between a directive and its value"
done
bsa_site social-api.rehearsal.test 2MB | sed "s/^social-api.rehearsal.test {/social-api.rehearsal.test$(printf '\034'){/" \
  | vet_case refuse "control character 0x1c before the site block's brace"
{ bsa_site social-api.rehearsal.test 2MB; printf '\0'; } | vet_case refuse "a NUL byte"

section "2. The kit's real allowlist (deploy.env: $REAL_EXTRA_SITES)"
saved="$EDGE_EXTRA_SITES"
EDGE_EXTRA_SITES="$REAL_EXTRA_SITES"
check "deploy.env sets SENTINEL_EDGE_EXTRA_SITES" test -n "$REAL_EXTRA_SITES"
bsa_site social-api.beesoft.com.ng 2MB | vet_case accept "the BeeSoft Social API site file for social-api.beesoft.com.ng"
bsa_site social-api.rehearsal.test 2MB | vet_case refuse "the rehearsal's host"
for extra in "$@"; do vet_case accept "given file $extra" < "$extra"; done
EDGE_EXTRA_SITES="social-api.beesoft.com.ng"
bsa_site social-api.beesoft.com.ng 2MB | vet_case refuse "an allowlist entry without host=alias:port refuses everything"
EDGE_EXTRA_SITES="social-api.beesoft.com.ng=localhost:2019"
bsa_site social-api.beesoft.com.ng 2MB | vet_case refuse "an allowlist entry for localhost refuses everything"
EDGE_EXTRA_SITES="$saved"

section "3. Reading the hand-over folder (edge_sites pending)"
P="$T/p" C="$T/p-copies"
mkdir -p "$P" "$C"
bsa_site social-api.rehearsal.test 2MB > "$P/good.caddy"
bsa_site social-api.rehearsal.test 2MB > "$P/sentinel.caddy"
ln -s "$P/good.caddy" "$P/link.caddy"
{ bsa_site social-api.rehearsal.test 2MB; for _ in $(seq 1 120); do echo "# padding padding padding padding"; done; } > "$P/big.caddy"
bsa_site social-api.rehearsal.test 2MB > "$P/Bad_Name.caddy"
bsa_site social-api.rehearsal.test 2MB > "$P/.half-written.caddy.tmp"
edge_sites pending "$P" "$C" > "$T/pending.out" 2> "$T/pending.err"
check "a valid file is accepted and copied as read" \
  sh -c "grep -q '^accept good.caddy ' '$T/pending.out' && cmp -s '$P/good.caddy' '$C/good.caddy'"
check "a handed-over sentinel.caddy is refused" grep -q '^reject sentinel.caddy .* Project Sentinel' "$T/pending.out"
check "a symbolic link is refused" grep -q '^reject link.caddy - not a regular file' "$T/pending.out"
check "a file over 4096 bytes is refused" grep -q '^reject big.caddy .* larger than 4096' "$T/pending.out"
check "a badly named file is ignored, with a warning" \
  sh -c "! grep -q Bad_Name '$T/pending.out' && grep -q 'Bad_Name.caddy ignored' '$T/pending.err'"
check "a file still being written (not .caddy) is ignored" sh -c "! grep -q half-written '$T/pending.out'"
check "only the accepted file is copied" test "$(find "$C" -type f | wc -l | tr -d ' ')" = 1
P2="$T/p2" C2="$T/p2-copies"
mkdir -p "$P2" "$C2"
cross_host_t > "$P2/t.caddy"
cross_host_u > "$P2/u.caddy"
edge_sites pending "$P2" "$C2" > "$T/pending2.out"
check "the cross-host pair: both files refused, neither copied" sh -c "grep -q '^reject t.caddy .*(not even in a comment)' \
  '$T/pending2.out' && grep -q '^reject u.caddy .*(not even in a comment)' '$T/pending2.out' && [ -z \"\$(ls -A '$C2')\" ]"

section "4. edge_prune_backups keeps the last 10 copies of sites.d"
mkdir -p "$EDGE_DIR/backups"
for i in $(seq 10 21); do mkdir -p "$EDGE_DIR/backups/sites.d.20260101T0000${i}Z.x"; done
edge_prune_backups
check "10 left, the newest" sh -c "[ \$(find '$EDGE_DIR/backups' -maxdepth 1 -name 'sites.d.*' | wc -l) -eq 10 ] \
  && [ -d '$EDGE_DIR/backups/sites.d.20260101T000021Z.x' ] && [ ! -d '$EDGE_DIR/backups/sites.d.20260101T000011Z.x' ]"
rm -rf "$EDGE_DIR/backups"

section "5. edge_stage widens only what the validation containers mount (under umask 077, as deploy.sh runs it)"
S="$(umask 077 && mktemp -d)"
( umask 077
  mkdir -p "$S/pending"
  printf 'EFMS_HOSTNAME=efms.rehearsal.test\n' > "$S/env.running"
  printf 'EFMS_HOSTNAME=efms.rehearsal.test\n' > "$S/env.compose"
  printf 'other.rehearsal.test {\n\treverse_proxy other-service:9000\n}\n' > "$S/pending/other.caddy"
  edge_stage "$S" "other.caddy:-" )
mode_of() { ls -ld "$1" | cut -c1-10; }
check "the stage folder stays private (drwx------)" test "$(mode_of "$S")" = drwx------
check "the copies of EFMS's Caddy environment stay owner-only (-rw-------)" \
  sh -c "[ \"\$(ls -l '$S/env.running' | cut -c1-10)\" = -rw------- ] && [ \"\$(ls -l '$S/env.compose' | cut -c1-10)\" = -rw------- ]"
check "the Caddyfile and sites.d (with the accepted and the rendered site files) are readable to all" \
  sh -c "[ -f '$S/sites.d/other.caddy' ] && [ -f '$S/sites.d/sentinel.caddy' ] && [ -z \"\$(find '$S/Caddyfile' '$S/sites.d' \
  \( -type f ! -perm -004 \) -o \( -type d ! -perm -005 \))\" ]"
rm -rf "$S"

# --- 6. ensure_edge against the stand-in front door ---------------------------------------------------------------
section "6. ensure_edge against a stand-in front door ($IMAGE on internal network $NET)"
command docker image inspect "$IMAGE" >/dev/null 2>&1 || command docker pull -q "$IMAGE" >/dev/null
command docker network create --internal "$NET" >/dev/null
CID="$(command docker run -d --name "$NET-caddy" --network "$NET" -e EFMS_HOSTNAME=efms.rehearsal.test \
  -v "$EFMS_CADDYFILE:/etc/caddy/Caddyfile:ro" -v "$EDGE_SITES:/etc/caddy/sites.d:ro" "$IMAGE")"
for _ in $(seq 1 30); do caddy_up "$CID" 2>/dev/null && break; sleep 1; done
check "the stand-in front door runs, with the hook" edge_container_hooked "$CID"

echo "  a. first run (no stamp yet): a valid handed-over file"
bsa_site social-api.rehearsal.test 2MB > "$T/v1.caddy"
handover beesoft-social-api.caddy < "$T/v1.caddy"
run_edge a
check_rc a "a: ensure_edge succeeds"
check "a: the file is applied as handed over" cmp -s "$EDGE_SITES/beesoft-social-api.caddy" "$T/v1.caddy"
check "a: Sentinel's own site file is written" grep -q '^sentinel.rehearsal.test {' "$EDGE_SITES/sentinel.caddy"
check "a: the handed-over file is removed" test ! -e "$EDGE_PENDING/beesoft-social-api.caddy"
check "a: the stamp records what is served" stamp_matches
check "a: one graceful reload" test "$(reloads)" = 1
check "a: the front door serves the BeeSoft Social API's host" served social-api.rehearsal.test
check "a: and Sentinel's" served sentinel.rehearsal.test
check "a: sites.d was copied first (for the rollback)" sh -c "ls -d '$EDGE_DIR'/backups/sites.d.* >/dev/null 2>&1"

echo "  b. again, nothing changed"
run_edge b
check_rc b "b: succeeds"
check "b: unchanged stamp: no reload" test "$(reloads)" = 1
check "b: says unchanged" logged b "(unchanged)"

echo "  c. a handed-over file with an extra directive"
{ bsa_site social-api.rehearsal.test 2MB | sed '$d'; printf '\theader X-Leak {env.SECRET}\n}\n'; } | handover beesoft-social-api.caddy
run_edge c
check_rc c "c: ensure_edge still succeeds (Sentinel's deploy is not blocked)"
check "c: the refusal and its reason are shown" logged c "REFUSED .*beesoft-social-api.caddy: line .*'header' is not allowed"
check "c: the file is moved to rejected/" sh -c "ls '$EDGE_REJECTED'/beesoft-social-api.caddy.* >/dev/null 2>&1 && [ ! -e '$EDGE_PENDING/beesoft-social-api.caddy' ]"
check "c: the live site file is unchanged" cmp -s "$EDGE_SITES/beesoft-social-api.caddy" "$T/v1.caddy"
check "c: no reload" test "$(reloads)" = 1
check "c: the stamp still matches" stamp_matches

echo "  d. a file the vetting accepts but Caddy does not load (a second site for the same host)"
bsa_site social-api.rehearsal.test 2MB | handover duplicate.caddy
run_edge d
check_rc d "d: ensure_edge succeeds without it"
check "d: Caddy's reason and the fallback are shown" sh -c "grep -q 'ambiguous site definition' '$T/d.log' && grep -q 'trying without them' '$T/d.log'"
check "d: it is refused and moved to rejected/" sh -c "ls '$EDGE_REJECTED'/duplicate.caddy.* >/dev/null 2>&1 && [ ! -e '$EDGE_PENDING/duplicate.caddy' ]"
check "d: it never reaches sites.d" test ! -e "$EDGE_SITES/duplicate.caddy"
check "d: no reload" test "$(reloads)" = 1

echo "  e. race: the file is handed over again while the run applies the previous one"
bsa_site social-api.rehearsal.test 3MB > "$T/v2.caddy"
bsa_site social-api.rehearsal.test 4MB > "$T/v3.caddy"
handover beesoft-social-api.caddy < "$T/v2.caddy"
efms_answers() { handover beesoft-social-api.caddy < "$T/v3.caddy"; caddy_up "$1"; }
run_edge e
efms_answers() { caddy_up "$1"; }
check_rc e "e: succeeds"
check "e: the version read is the one applied" cmp -s "$EDGE_SITES/beesoft-social-api.caddy" "$T/v2.caddy"
check "e: the newer hand-over is not deleted" cmp -s "$EDGE_PENDING/beesoft-social-api.caddy" "$T/v3.caddy"
check "e: says so" logged e "changed during this run"
check "e: the stamp matches what is served" stamp_matches
check "e: one more reload" test "$(reloads)" = 2
run_edge e2
check "e: the next run applies the newer one and removes it" \
  sh -c "[ '$RC' = 0 ] && cmp -s '$EDGE_SITES/beesoft-social-api.caddy' '$T/v3.caddy' && [ ! -e '$EDGE_PENDING/beesoft-social-api.caddy' ]"
check "e: with one reload" test "$(reloads)" = 3

echo "  f. the stamp differs from the site files (changed outside a run): reloaded"
echo "edited-by-hand" > "$EDGE_STAMP"
run_edge f
check "f: succeeds with a reload" sh -c "[ '$RC' = 0 ] && [ \$(wc -l < '$T/reloads') -eq 4 ]"
check "f: the stamp is recorded again" stamp_matches

echo "  g. the front door fails after the reload with a handed-over file: rolled back, the file refused, tried again"
before="$(edge_sites digest "$EDGE_SITES")" stamp_before="$(cat "$EDGE_STAMP")"
printf 'other.rehearsal.test {\n\treverse_proxy other-service:9000\n}\n' > "$T/other.caddy"
handover other.caddy < "$T/other.caddy"
efms_answers() { return 1; }
run_edge g
efms_answers() { caddy_up "$1"; }
check_rc g "g: ensure_edge still succeeds (Sentinel's deploy is not blocked by the hand-over)"
check "g: it rolled back, refused the file and tried again without it" sh -c "grep -q 'Rolling the front door back' '$T/g.log' \
  && grep -q 'REFUSED .*other.caddy: the front door did not run steadily with it' '$T/g.log' && grep -q 'Trying the front door again' '$T/g.log'"
check "g: the file is moved to rejected/" sh -c "ls '$EDGE_REJECTED'/other.caddy.* >/dev/null 2>&1 && [ ! -e '$EDGE_PENDING/other.caddy' ]"
check "g: sites.d is exactly as before" test "$(edge_sites digest "$EDGE_SITES")" = "$before"
check "g: the stamp is unchanged" test "$(cat "$EDGE_STAMP")" = "$stamp_before"
check "g: the front door was reloaded back (2 reloads; the second try had nothing to change)" test "$(reloads)" = 6
check "g: and no longer serves the new host" sh -c "! docker exec '$CID' wget -q -O - http://127.0.0.1:2019/config/ | grep -q other.rehearsal.test"
check "g: EFMS's Caddy was not recreated by the rollback (no compose call: a reload sufficed)" test "$(compose_calls)" = 0
handover other.caddy < "$T/other.caddy"
run_edge g2
check "g: handed over again, the next run applies it" sh -c "[ '$RC' = 0 ] && cmp -s '$EDGE_SITES/other.caddy' '$T/other.caddy' && [ ! -e '$EDGE_PENDING/other.caddy' ]"
check "g: served" served other.rehearsal.test

echo "  g3. the front door fails after a reload of Sentinel's own change (no hand-over): rolled back, the run stops"
echo "edited-by-hand" > "$EDGE_STAMP"
before="$(edge_sites digest "$EDGE_SITES")"
efms_answers() { return 1; }
run_edge g3
efms_answers() { caddy_up "$1"; }
check "g3: ensure_edge fails and says it rolled back" sh -c "[ '$RC' != 0 ] && grep -q 'rolled back' '$T/g3.log' && ! grep -q 'Trying the front door again' '$T/g3.log'"
check "g3: sites.d is exactly as before, the stamp untouched" \
  sh -c "[ '$(edge_sites digest "$EDGE_SITES")' = '$before' ] && [ \"\$(cat '$EDGE_STAMP')\" = edited-by-hand ]"
run_edge g4
check "g3: the next run succeeds and records the stamp" sh -c "[ '$RC' = 0 ] && [ \"\$(cat '$EDGE_STAMP')\" = '$before' ]"

echo "  i. reload-only mode (--no-hook-repair, as another service's kit runs dc.sh edge)"
reloads_before="$(reloads)"
bsa_site social-api.rehearsal.test 5MB > "$T/v5.caddy"
handover beesoft-social-api.caddy < "$T/v5.caddy"
run_edge i1 --no-hook-repair
check_rc i1 "i1: the hook in place: applied with a reload"
check "i1: the file is live and no longer pending" \
  sh -c "cmp -s '$EDGE_SITES/beesoft-social-api.caddy' '$T/v5.caddy' && [ ! -e '$EDGE_PENDING/beesoft-social-api.caddy' ]"
check "i1: one reload" test "$(reloads)" = $((reloads_before + 1))
cp "$EFMS_CADDYFILE" "$T/caddyfile.hooked"
grep -v -e 'import /etc/caddy/sites.d' -e 'sentinel-edge-hook' "$T/caddyfile.hooked" > "$T/caddyfile.unhooked"
cat "$T/caddyfile.unhooked" > "$EFMS_CADDYFILE"   # in place, as an EFMS update leaves it (the stand-in keeps its config)
bsa_site social-api.rehearsal.test 6MB > "$T/v6.caddy"
handover beesoft-social-api.caddy < "$T/v6.caddy"
before="$(edge_sites digest "$EDGE_SITES")"
run_edge i2 --no-hook-repair
check "i2: the hook missing from EFMS's Caddyfile: the run stops, saying so" \
  sh -c "[ '$RC' != 0 ] && grep -q \"hook is missing\" '$T/i2.log'"
check "i2: EFMS's Caddyfile is left as it was (no hook added)" cmp -s "$EFMS_CADDYFILE" "$T/caddyfile.unhooked"
check "i2: sites.d unchanged, no reload, the hand-over still pending" \
  sh -c "[ '$(edge_sites digest "$EDGE_SITES")' = '$before' ] && [ '$(reloads)' = $((reloads_before + 1)) ] && cmp -s '$EDGE_PENDING/beesoft-social-api.caddy' '$T/v6.caddy'"
cat "$T/caddyfile.hooked" > "$EFMS_CADDYFILE"
COMPOSE_HOOKED=0
run_edge i3 --no-hook-repair
COMPOSE_HOOKED=1
check "i3: the hook missing from EFMS's compose files: the run stops too, nothing changed" \
  sh -c "[ '$RC' != 0 ] && grep -q \"hook is missing\" '$T/i3.log' && [ '$(edge_sites digest "$EDGE_SITES")' = '$before' ] && [ '$(reloads)' = $((reloads_before + 1)) ]"
run_edge i4 --no-hook-repair
check "i4: the hook back: the pending file is applied" \
  sh -c "[ '$RC' = 0 ] && cmp -s '$EDGE_SITES/beesoft-social-api.caddy' '$T/v6.caddy' && [ ! -e '$EDGE_PENDING/beesoft-social-api.caddy' ]"
run_edge i5 --bogus
check "i5: an unknown option is refused" test "$RC" != 0

echo "  j. the cross-host pair handed over together, each in place of a live file (placeholders begun in comments)"
reloads_before="$(reloads)" before="$(edge_sites digest "$EDGE_SITES")"
rejected_before="$(find "$EDGE_REJECTED" -type f | wc -l | tr -d ' ')"
cross_host_t | handover beesoft-social-api.caddy
cross_host_u | handover other.caddy
run_edge j
check_rc j "j: ensure_edge succeeds without them"
check "j: both refused by the vetting, with the reason" sh -c "grep -q 'REFUSED .*beesoft-social-api.caddy: .*(not even in a comment)' \
  '$T/j.log' && grep -q 'REFUSED .*other.caddy: .*(not even in a comment)' '$T/j.log'"
check "j: both moved to rejected/" sh -c "[ \$(find '$EDGE_REJECTED' -type f | wc -l) -eq $((rejected_before + 2)) ] \
  && [ ! -e '$EDGE_PENDING/beesoft-social-api.caddy' ] && [ ! -e '$EDGE_PENDING/other.caddy' ]"
check "j: sites.d unchanged, no reload" sh -c "[ '$(edge_sites digest "$EDGE_SITES")' = '$before' ] && [ '$(reloads)' = '$reloads_before' ]"
own_upstreams() {
  [ "$(upstreams_of social-api.rehearsal.test)" = beesoft-social-api:8080 ] \
    && [ "$(upstreams_of other.rehearsal.test)" = other-service:9000 ]
}
check "j: the front door still sends each host to its own upstream only" own_upstreams

echo "  h. throughout"
check "h: EFMS's Caddyfile was never changed by the kit" efms_untouched
check "h: EFMS's Caddy was never recreated (no compose call at all)" test "$(compose_calls)" = 0
check "h: the stand-in front door still runs" caddy_up "$CID"

PASS="$(grep -c '^ok$' "$TALLY" || true)"
FAIL="$(grep -c '^FAIL$' "$TALLY" || true)"
printf '\n%s passed, %s failed\n' "$PASS" "$FAIL"
[ "$FAIL" = 0 ] && [ "$PASS" -gt 0 ]
