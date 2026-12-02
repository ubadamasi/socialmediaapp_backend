# Deploying Project Sentinel

One command from the operator's workstation (macOS or Linux) deploys the backend and the web console to an
environment. It needs SSH access to the target server, the web console's repository (a separate repository) at
`SENTINEL_WEB_REPO` in [`deploy.env`](deploy.env), and the environment's keys file (never committed). Staging is
BeeSoft's test environment, operated by BeeSoft; production's values come from NITDA ITD.

```bash
bash deploy/deploy.sh                       # staging: first install, and every update after
bash deploy/deploy.sh staging --keys        # also send the BeeSoft Social API client key and the email keys again
bash deploy/deploy.sh production            # NITDA production (once deploy/environments/production.env is filled in)
```

| Environment | Where | Front door | Settings |
|---|---|---|---|
| **staging** | **https://sentinel.beesoft.com.ng**, BeeSoft's server at Hetzner, Helsinki (Ubuntu, Docker), shared with the EFMS UAT stack. Test and demonstration only. | EFMS's Caddy (`efms`) | [`environments/staging.env`](environments/staging.env); keys from `.env.staging` (never committed): the `sentinel-staging` client key of the BeeSoft Social API and the email keys |
| **production** | A Linux VM with Docker on NITDA's infrastructure, in Nigeria; host, address and access from NITDA ITD. | Sentinel's own (`standalone`) | [`environments/production.env`](environments/production.env) (placeholders until ITD provides the values: `deploy.sh` refuses to run while any `<...>` is left); keys from `.env.production` (never committed): the `sentinel-production` client key of the BeeSoft Social API and NITDA's own email keys |

Neither file holds a secret. [`deploy.env`](deploy.env) says where the web console's repository is on the workstation,
and which other BeeSoft services' sites the staging front door may serve (`SENTINEL_EDGE_EXTRA_SITES`, below). Each
release's SBOMs (one CycloneDX file per image) are copied back to `compliance/evidence/releases/<version>/sbom/` after a
deploy (checklist C-04, D-09).

## What runs

```
browser ──HTTPS──▶ front door: staging, EFMS's Caddy (ports 80/443, Let's Encrypt, /opt/edge/sites.d/sentinel.caddy);
                      │        production, Sentinel's "edge" service (Caddy; TLS as SENTINEL_TLS says)
                      ▼  "edge" network
                   gateway (Caddy, sentinel-gateway:8080)
                      ├─ /api/ /health/ ─▶ api (gunicorn, Django)                       ─┐
                      ├─ /static/ ─▶ collected static files (read-only volume)          ├─▶ db (PostgreSQL 16)
                      ├─ /admin /api-auth ─▶ 404 (not public)                           │
                      └─ everything else ─▶ web (Next.js console)                      │
                   worker (Django-Q2: flows, alert emails, scheduled flows) ───────────┤
                   backup (nightly pg_dump into /opt/sentinel/backups, age-encrypted when set) ┘
                   migrate (one-off per release: migrations, cache table, static files, `check --deploy`)

worker, api ──HTTPS, client key──▶ BeeSoft Social API (https://social-api.beesoft.com.ng): news, social search, AI
```

The flows' only external service is the **BeeSoft Social API**, operated by BeeSoft (its own repository and kit; on
staging it sits behind the same front door, as `social-api.beesoft.com.ng`). Sentinel sends one client key per
deployment (`BEESOFT_SOCIAL_API_KEY`) and, optionally, model alias pins (`SENTINEL_AI_*`); the address is the
`compose.yaml` default. Alert emails still go out through Sentinel's own email settings.

The console and the API share one origin, so the browser needs no CORS. The API, worker, console, gateway, backup and
database containers run as non-root users with a read-only file system and no Linux capabilities (the database writes
only its data volume, its socket folder and temporary files); the production front door (it binds ports 80 and 443,
so it keeps that one capability) is the exception, with privilege escalation still blocked. Every container has a memory and CPU cap and
no swap beyond it (the worker a little), and is the kernel's first choice should the host run out of memory; the
defaults suit staging (a server shared with EFMS), and `SENTINEL_{DB,API,WORKER,WEB}_{MEMORY,CPUS}` raise them on a
dedicated VM.
Images are built one at a time and Node's heap is capped during the console's build. Nothing publishes a port: only the
gateway is reachable, and only from the front door. Request bodies are capped (10 MB) and buffered by the gateway.

Django's own admin (`/admin`) and the browsable API's login (`/api-auth`) are **not served publicly**: their password
forms have no rate limit, unlike the API's sign-in. Administration happens in the console; for anything else use
`bash dc.sh manage <command>` (`shell`, `changepassword`, `reset_mfa`, ...). Make other administrators in the console:
`createsuperuser` alone gives an account no role, which the API treats as a Viewer.

| Service   | Image (built on the server)              | Source |
|-----------|------------------------------------------|--------|
| api, worker, migrate | `sentinel-api:local`          | [`api/Dockerfile`](api/Dockerfile), [`api/entrypoint.sh`](api/entrypoint.sh) (`serve` / `worker` / `migrate` / `manage`) |
| web       | `sentinel-web:local`                     | `Dockerfile` in the web repository (`NEXT_PUBLIC_API_URL=https://<hostname>` at build time) |
| gateway   | `sentinel-gateway:local`                 | [`gateway/Caddyfile`](gateway/Caddyfile) |
| backup    | `sentinel-backup:local`                  | [`backup/sentinel-backup`](backup/sentinel-backup) |
| db        | `sentinel-db:local`                      | [`db/Dockerfile`](db/Dockerfile): `postgres:16.16-alpine`, run as `postgres` |
| edge (production only) | `sentinel-edge:local`       | [`edge/Dockerfile`](edge/Dockerfile), [`compose.standalone.yaml`](compose.standalone.yaml) |

Django runs with `project_sentinel.settings.production` ([`../project_sentinel/settings/production.py`](../project_sentinel/settings/production.py)):
`DEBUG` off, secrets required from the environment, PostgreSQL, a database cache shared by every process, HTTPS-only
cookies and HSTS, JSON-only API with a limit on unauthenticated calls, and Django-Q2 set so failed tasks are not
redelivered forever and missed schedules are skipped rather than replayed.

## How a deploy works

1. **`make_bundle.sh`** (workstation) packs both repositories into `dist/sentinel-<backend>-<web>[-dirty].tar.gz`: each
   working tree as git sees it (committed files, plus uncommitted changes and new files `.gitignore` allows; never
   `.env` or `.env.*` such as `.env.staging` (it refuses to bundle one), databases, `node_modules` or `.next`). `BUNDLE`
   inside records both commits. `-dirty` means uncommitted changes went in; commit first for a version you can
   reproduce.
2. **`deploy.sh [staging|production]`** (workstation) reads `environments/<name>.env` and uploads the bundle to
   `/opt/sentinel/bundles/`. The first time, and with `--keys`, it also sends the keys from the environment's keys
   file (`.env.staging` or `.env.production`; only `KEY_NAMES`: `BEESOFT_SOCIAL_API_KEY SENTINEL_AI_MODEL
   SENTINEL_AI_DISCOVERY_MODEL SENTINEL_AI_SENTIMENT_MODEL SENTINEL_AI_NARRATIVE_MODEL EMAIL_BACKEND RESEND_API_KEY
   DEFAULT_FROM_EMAIL ALERT_NOTIFICATION_EMAILS`) straight into a root-only file. The keys file is **authoritative**
   for those names: one it lacks is removed from the server's `sentinel.env` (`merge_keys`; `deploy.sh` lists them),
   so keep the email keys in it too; the server takes nothing else from the upload and refuses one that would set a
   setting it owns. `deploy.sh` refuses a keys file that is not owner-only (`chmod 600`), and refuses `--keys` when
   the file has no `BEESOFT_SOCIAL_API_KEY` (that would remove the server's and stop every flow) unless
   `--remove-missing` says so on purpose. `BEESOFT_SOCIAL_API_URL` is not sent. The first install also
   passes the environment's front door, TLS mode and backup public key (`SENTINEL_BACKUP_AGE_RECIPIENT`, so even the
   first backup is encrypted) to `setup.sh`. It then starts the server-side step detached (a dropped connection does not stop it; `deploy.sh --follow
   <log>` watches it again) and streams its log.
3. On the server, **`setup.sh`** (first time) or **`update.sh`** (every later time), one at a time (a lock refuses a
   second run): unpack (the replaced code goes to `/opt/sentinel/previous/`) → merge settings → build the images one
   by one while the running version keeps serving → run `migrate` (migrations, cache table, static files, `check
   --deploy`) while the running version keeps serving; **if it fails, the run stops and the running version is
   untouched** → restart every service on the new images → wait until each is healthy → write the release's SBOMs →
   check the administrator account → check the front door (staging) → wait until `https://<hostname>/login` and
   `/health/` answer. Settings a newer version needs (`FIELD_ENCRYPTION_KEY`, for example) are generated once.

Both scripts are idempotent: running one again repeats the release without losing settings, data or passwords.

### On the server

```
/opt/sentinel/backend      backend code; this kit is backend/deploy
/opt/sentinel/web          web console code
/opt/sentinel/BUNDLE       the commits deployed
/opt/sentinel/state/       root only: sentinel.env (settings + secrets), admin-credentials.txt, deploy-*.log,
                           releases/<version>/sbom/*.cdx.json, restore-tests.log
/opt/sentinel/tls/         production with SENTINEL_TLS=files: NITDA's certificate (fullchain.pem, privkey.pem)
/opt/sentinel/backups/     database dumps (14 days)
/opt/sentinel/bundles/     the last three bundles
/opt/sentinel/previous/    the code before the last update
/opt/edge/sites.d/         staging: the front door's site files (sentinel.caddy and the other BeeSoft services')
/opt/edge/sites.pending/   staging: site files other BeeSoft services' kits hand over (applied by ensure_edge)
/opt/edge/sites.applied    staging: digest of sites.d when the front door last loaded it
/opt/edge/rejected/        staging: handed-over site files that were refused
/opt/edge/backups/         staging: EFMS's files before the hook was added; sites.d before each change (last 10)
```

## Operating it (on the server, as root)

```bash
cd /opt/sentinel/backend/deploy
bash dc.sh ps                              # every service and its health
bash dc.sh logs -f api                     # also: worker, web, gateway, db, backup, migrate
bash dc.sh restart worker
bash dc.sh manage showmigrations           # any Django management command, in a one-off container
bash dc.sh exec backup sentinel-backup now # a database dump now
bash dc.sh admin-reset                     # a new administrator password (printed once, saved in state/)
bash dc.sh edge [--no-wait]                # staging: check/repair the front door hook (after an EFMS update) and
                                           # apply vetted site files handed over by other BeeSoft services
bash dc.sh retired-keys --check            # retired settings still in sentinel.env (0 expected; without --check:
                                           # removes them, as every update does)
bash dc.sh restore-test --key /root/age.key  # restore the newest backup into a scratch database and check it
bash dc.sh sbom                            # CycloneDX SBOMs of the running images (state/releases/<version>/sbom/)
bash dc.sh manage reset_mfa --email someone@example.org   # lost authenticator and recovery codes
bash dc.sh manage erase_author --platform twitter --handle someone --dry-run   # a data-subject request (NDPA)
bash update.sh                             # rebuild and restart the code in place (after editing sentinel.env)
```

**Settings.** `state/sentinel.env` holds everything ([`sentinel.env.example`](sentinel.env.example) explains each
value). Edit it on the server, then `bash update.sh`. The keys (`KEY_NAMES` above) are the exception: change them in the
environment's keys file on the workstation and run `bash deploy/deploy.sh <environment> --keys`, since that file
overrides them. A new client key comes from BeeSoft (its kit's `clients.sh issue sentinel-staging --into <keys file>`
writes it into the keys file without showing it); the old one is revoked on the BeeSoft Social API's side.

**Retired settings.** `update.sh` removes from `sentinel.env`, once the new version answers, the settings no release
reads any more (those of the direct provider integrations that the BeeSoft Social API replaced; C-02). The kit lists
them by the SHA-256 of their names (`RETIRED_KEY_DIGESTS` in [`lib.sh`](lib.sh)), so that it names no provider itself;
that is an identification, not a secret (marked `gitleaks:allow` for the secret scan). It is idempotent, and its output
names what it removed; `bash dc.sh retired-keys --check` names any left (none after a successful update). Both this and
the authoritative keys are tested by `bash deploy/tests/keys-test.sh` (on the workstation; no server, made-up values).

**Administrator.** `SENTINEL_ADMIN_EMAIL` (staging: `admin@beesoft.com.ng`), created on the first install with a
generated password, shown once on the terminal that ran `deploy.sh` (never written to a log) and kept in
`state/admin-credentials.txt` (root only). Every deploy repairs the account if it lost superuser, staff or the
Administrator role, without touching its password; an account deactivated or deleted on purpose is left alone. Change
the password from the console, or `bash dc.sh admin-reset` (a new password; also recreates or reactivates the account).

**Two-step sign-in.** Administrators (role level 40 and up, `MFA_REQUIRED_ROLE_LEVEL`) must use an authenticator app
(TOTP): at their first sign-in after this is deployed they scan a QR code and get ten one-time recovery codes; other
users may opt in from Account & security. A lost authenticator: another administrator resets it from the user's page
in the console, or `bash dc.sh manage reset_mfa --email <address>`. The authenticator secrets are encrypted in the
database with `FIELD_ENCRYPTION_KEY` (generated once in `sentinel.env`; keep it with the backups' key: a database
restored without it loses every enrolment, and users enrol again).

**Audit trail.** Every sign-in, two-step step, change (create, update, delete), export and download is recorded
(who, what, when, from where, outcome) and shown to administrators in the console (Audit Log, with CSV export). It is
append-only: on PostgreSQL a trigger refuses changes, deletions of rows younger than 365 days and truncation. Rows are
kept `AUDIT_RETENTION_DAYS` (400; never below 366) and purged daily at 02:30 UTC.

**Collected data.** `DATA_RETENTION_DAYS` (0, keep everything, until the NITDA Data Protection Officer sets the period)
deletes listening sessions and what they collected (posts, articles, reports, alerts) older than that, daily at 03:00
UTC. `erase_author` answers a data-subject request for one author (their posts, flags, enrichment and reports naming
them; `--suppress` also stops future collection; recorded in the audit trail).

**Backups.** The `backup` service writes `sentinel-<time>.dump` (`pg_dump` custom format, checked with `pg_restore
--list`) every night at 01:30 UTC and at start-up when the newest is older than a day, keeps 14 days, and turns
unhealthy when the newest is older than 26 hours. With `SENTINEL_BACKUP_AGE_RECIPIENT` set (an `age` public key), each
dump is encrypted to that key (`sentinel-<time>.dump.age`) before it touches the disk; the private key stays off the
server (with the backup custodian) and comes back only to restore. Production sets it, and copies
`/opt/sentinel/backups` to NITDA's backup storage. `bash dc.sh restore-test --key <file>` restores the newest dump into
a scratch database, compares row counts with the live one and logs the result in `state/restore-tests.log` (monthly,
and after every change to the backup set-up).

**Restore** a dump (stops the API and the worker for the duration):

```bash
cd /opt/sentinel/backend/deploy
bash dc.sh stop api worker gateway
bash dc.sh exec -T db sh -c 'dropdb -U sentinel --if-exists sentinel_restore && createdb -U sentinel sentinel_restore'
bash dc.sh exec -T db pg_restore -U sentinel -d sentinel_restore --no-owner < /opt/sentinel/backups/sentinel-<time>.dump
# an encrypted dump (.dump.age), decrypted in the backup image with the private key brought to the server for this:
#   bash dc.sh run --rm --no-deps -T --user 0 -v /root/age.key:/run/backup-key:ro --entrypoint age backup \
#     --decrypt --identity /run/backup-key /backups/sentinel-<time>.dump.age \
#     | bash dc.sh exec -T db pg_restore -U sentinel -d sentinel_restore --no-owner
bash dc.sh exec -T db psql -U sentinel -d postgres -c "alter database sentinel rename to sentinel_before_restore" \
                                                  -c "alter database sentinel_restore rename to sentinel"
bash dc.sh up -d && bash dc.sh ps          # drop sentinel_before_restore once all is well
```

**Rolling back** to the previous version: `bash deploy/deploy.sh` from an older checkout, or on the server
`bash /opt/sentinel/backend/deploy/update.sh /opt/sentinel/bundles/<older bundle>`. Migrations are not reversed.

**Rolling back across the move to the BeeSoft Social API** (to a release before it, such as the kit-only release below)
needs that release's provider keys, and the server no longer has them: every update since the cut-over removed them from
`sentinel.env` (retired settings, above). Roll back with `bash deploy/deploy.sh staging --keys` **from that release's
checkout**, whose `environments/staging.env` takes the keys from `.env`: in a worktree, put a copy of the workstation's
`.env` there first (`install -m 600 <backend repository>/.env .env`). The plain `update.sh <older bundle>` would start
it without them (it warns: "predates the BeeSoft Social API and needs the provider keys"), and its flows would fail.
This works only while the provider keys are still in the workstation's `.env`: they are deleted from it only after
staging has run on the BeeSoft Social API (step 5 below).

## The front door

**Production** (`SENTINEL_FRONT_DOOR=standalone`): Sentinel's own `edge` service ([`edge/Dockerfile`](edge/Dockerfile))
publishes ports 80 and 443 (`SENTINEL_HTTP_PUBLISH`, `SENTINEL_HTTPS_PUBLISH`) and forwards to the gateway. `SENTINEL_TLS`
picks the certificate: `auto` (Let's Encrypt; public DNS and ports 80/443 reachable), `files` (NITDA's certificate in
`/opt/sentinel/tls/fullchain.pem` and `privkey.pem`), `internal` (Caddy's own authority, internal access only) or `off`
(plain HTTP behind NITDA's load balancer, which terminates TLS and must send `X-Forwarded-Proto: https`). Nothing on the
host is touched; `bash dc.sh logs edge` shows it.

**Staging** (`efms`): the server's only Caddy on ports 80/443 belongs to the EFMS UAT stack (`/opt/efms`). Sentinel is served through it by
a small hook in two of EFMS's files, each line marked `sentinel-edge-hook`:

- `deploy/demo-host/Caddyfile` imports `/etc/caddy/sites.d/*.caddy`;
- `deploy/demo-host/compose.demo.yaml` mounts `/opt/edge/sites.d` there and puts EFMS's `caddy` on the `edge` network.

Sentinel's site file is `/opt/edge/sites.d/sentinel.caddy` (`sentinel.beesoft.com.ng → sentinel-gateway:8080`). The same
front door also serves other BeeSoft services on the host (the BeeSoft Social API, `social-api.beesoft.com.ng →
beesoft-social-api:8080`). Their kits never write `sites.d` and never touch `/opt/efms`: they hand their site file over
in `/opt/edge/sites.pending/` (written under a temporary name, then renamed into place), and Sentinel's `ensure_edge`,
under Sentinel's deploy lock, is the only writer of `sites.d`. Every deploy, and `bash dc.sh edge`, checks it all
(`ensure_edge` in [`lib.sh`](lib.sh)):

1. **Handed-over site files are vetted** (`edge_sites`). One is accepted only if it is exactly one site block, for one
   plain host listed in `SENTINEL_EDGE_EXTRA_SITES` ([`deploy.env`](deploy.env), part of this kit, reviewed like code),
   that holds nothing but `reverse_proxy` to that entry's own `alias:port` (optionally with
   `transport http { keepalive <time> }`) and `request_body { max_size <size> }`: one directive per line, whole-line
   comments only, held to the same characters as the directives (Caddy expands a `{$VAR}` placeholder even inside a
   comment, across lines). Global options, snippets, imports, placeholders, quotes, backslashes, control characters
   other than tab and line feed, any other directive or upstream, a symbolic link, a file over 4 KB or one named
   `sentinel.caddy` are refused: the reason is printed, the file is moved to `/opt/edge/rejected/` and never reaches
   EFMS's Caddy, and the run goes on with the other site files.
2. The complete new configuration (EFMS's Caddyfile with the import, the live site files, the accepted handed-over
   files over them, a freshly rendered `sentinel.caddy`) is staged and loaded in throwaway containers (no network),
   with the environment of the running Caddy and with the one compose would give a new one. If it does not load with
   the handed-over files, they are refused (as above) and it is tried again without them. If it does not load at all,
   nothing of EFMS's is touched and the deploy stops.
3. The hook is in place and the staged site files are exactly the ones the front door last loaded (their digest
   equals `/opt/edge/sites.applied`): nothing is done, not even a reload.
4. Otherwise `sites.d` is copied to `/opt/edge/backups/sites.d.<time>/` (the last 10 are kept), the changed site files
   are written and the hook added where missing (EFMS's files are copied to `/opt/edge/backups` first). A file that
   carries the marker but not the hook (edited by hand) is left alone and the deploy stops.
5. EFMS's Caddy gets a graceful reload, or, only when its container lacks the mount or the network, one recreate (a
   few seconds of downtime for EFMS; its certificates are kept). If it does not run steadily with the hook, or EFMS's
   own site stops answering, everything this run changed (EFMS's files and `sites.d`) is put back and EFMS's Caddy is
   brought back as it was (a reload when this run did not change EFMS's files). If the run carried handed-over files,
   they are refused (moved to `/opt/edge/rejected/`, each only if unchanged since it was read) and the run is tried
   once more without them, so a bad hand-over never blocks a Sentinel deploy; their kit hands them over again once
   the cause is found (the refusal names it). Without handed-over files, the run stops.
6. On success the digest of `sites.d` is recorded in `/opt/edge/sites.applied`, and each handed-over file that was
   applied is removed, but only if it is still byte for byte what was applied: one handed over again meanwhile stays
   for the next run.

Nothing runs unattended (no timer): a handed-over file is applied by the next Sentinel deploy, or at once by
`bash /opt/sentinel/backend/deploy/dc.sh edge --no-wait --no-hook-repair`, which the other service's kit runs when it
hands a file over (`--no-wait` skips the wait for Sentinel's own address). `--no-hook-repair` is the **reload-only
mode**: such a run changes nothing of EFMS's and never recreates its Caddy; when the hook is missing (after an EFMS
update) it stops before step 4, says so and leaves the handed-over files pending, and Sentinel's operator puts the
hook back with `bash dc.sh edge` (a change to EFMS's files, and possibly one recreate of its Caddy). Even so, the other
service's deploy may **reload** EFMS's Caddy: whenever its site file changed, and always on the first run after this
kit's upgrade (no `sites.applied` stamp yet). Sentinel's kit-only release (below) has the reload-only mode too.
`dc.sh edge` fails when it refused a handed-over file; a Sentinel deploy only reports it. To stop serving another
service's site: move its file from `sites.d` to `/opt/edge/backups/`, then `bash dc.sh edge --no-wait` (a validated
reload).

**After an EFMS update** (`/opt/efms` is replaced by its bundle) the hook is gone and Sentinel is unreachable until
`bash /opt/sentinel/backend/deploy/dc.sh edge` (or the next Sentinel deploy) puts it back. [`edge/efms-hook.patch`](edge/efms-hook.patch)
is the same change for the EFMS repository; once EFMS carries it, the hook is permanent.

**Rehearsal.** `bash deploy/tests/edge-rehearsal.sh [site file ...]` runs this whole path on the workstation against a
stand-in front door (a throwaway `caddy:2.11.9-alpine` container on an internal Docker network, a temporary folder for
`/opt/edge` and `/opt/efms`, a dummy EFMS Caddyfile): vetting, refusals, the fallback, the stamp, the rollback and a
file handed over again mid-run. No real host is involved. Each site file given is also vetted against the real
allowlist. Run it after any change to `ensure_edge`.

## Moving staging to the BeeSoft Social API (runbook)

Every step on the server needs explicit approval when it is reached, after the gates: the notice to NITDA's Desk
Officer has been sent (G0), `social-api.beesoft.com.ng` resolves to the host (DNS), and the read-only host checks are
done (G1). The service's side is in its own repository's `deploy/README.md`.

1. **Sentinel's kit-only release:** the generalised `ensure_edge` on the code before the move (console `cbbc1017`),
   so that the front door can take the service's site before Sentinel depends on it. It is built from the local
   branch `release/kit-only` (never pushed; at `63ef092`): backend `74d8d555`, `7fb7a20b` cherry-picked, and one
   commit, "Deploy kit: edge hand-over fixes for the kit-only release", with the front-door parts of the later kit
   fixes: the vetting of control characters and of comment lines (the same characters as directives), the rollback
   of a failed reload or recreate that refuses the handed-over files and tries once more without them, the
   reload-only mode (`dc.sh edge --no-hook-repair`, which the service's hand-over uses), and a stage that stays
   private (only the Caddyfile and site files it validates are readable to the validation container). It has none of
   the key transport (`merge_keys`, the BeeSoft Social API client key), the retired keys or the compose changes: those
   come with step 4. Its `deploy/tests/edge-rehearsal.sh` passed in full on that branch (133 passed, 0 failed, on
   2 December 2026), and its scripts are shellcheck-clean. Never from the working trees (they hold the move itself):
   from two worktrees, laid out under a folder of their own as the two repositories are, so that `deploy.env`'s
   `SENTINEL_WEB_REPO` (`../../../react_project/project-sentinel-web`) finds the console's without an edit:

   ```bash
   # in the backend repository
   R="$HOME/Code/release/kit-only"   # any new folder
   B="$R/python_project/project_sentinel/project_sentinel" W="$R/react_project/project-sentinel-web"
   git worktree add "$B" release/kit-only
   git -C ../../../react_project/project-sentinel-web worktree add --detach "$W" cbbc1017   # SENTINEL_WEB_REPO
   cd "$B" && bash deploy/tests/edge-rehearsal.sh | tail -n 1   # Docker on the workstation; 133 passed, 0 failed
   bash deploy/make_bundle.sh | tail -n 1              # sentinel-<backend>-cbbc1017.tar.gz: stop if it ends in -dirty
   bash deploy/deploy.sh staging                       # no --keys: the server keeps the provider keys it reads
   ```

   This release reads the provider keys, which staging still holds; it takes no keys file (staging is installed).
   Its SBOMs land in the worktree's `compliance/evidence/releases/<version>/`: copy them into this repository's. Keep
   both worktrees until step 5 is done: they are the rollback (above), then `git worktree remove` them.
2. **The BeeSoft Social API**, from its repository: `bash deploy/clients.sh issue sentinel-staging --into
   <this repository>/.env.staging`, then its `deploy.sh`. Its hand-over runs this kit's
   `dc.sh edge --no-wait --no-hook-repair` (the kit-only release has the reload-only mode): if the hook is missing it
   stops and the site stays pending, until Sentinel's operator puts the hook back with `bash dc.sh edge`, which also
   applies it. Pass: `curl -fsS https://social-api.beesoft.com.ng/healthz`.
3. **Staging's keys file**, `.env.staging` (`chmod 600`): the email keys (`EMAIL_BACKEND`, `RESEND_API_KEY`,
   `DEFAULT_FROM_EMAIL`, `ALERT_NOTIFICATION_EMAILS`, copied from `.env`) and the client key from step 2. A per-task
   model choice in the server's `sentinel.env` (read its names only: `sed -n 's/=.*//p' state/sentinel.env`)
   becomes a `SENTINEL_AI_*` pin here.
4. **The integration release**, from this repository with everything committed (the bundle's version must not end in
   `-dirty`): pause the flow schedules due within 30 minutes, then `bash deploy/deploy.sh staging --keys`. Pass: the
   front door serves both sites (one reload at most); the update ends with the retired settings removed.
5. **Checks.** On the server: the reachability check of Troubleshooting prints 200 (else the hairpin fallback there);
   `bash dc.sh retired-keys --check` reports 0; the console's system status shows the service healthy; EFMS's own
   site answers. Then one directed and one autonomous flow: results stored, `raw_result.ai.model` an alias
   (`bsa-ai-…`), "News: BeeSoft Social API" in the console, and none of the flow's search terms in the service's log.
   Only then delete the provider keys from the workstation's `.env`: the rollback across the move needs them until here.

## Troubleshooting

- **A deploy stops at "migrate failed"**: a migration or a `check --deploy` warning; the output is in the deploy log
  and the previous version is still running. **At "not healthy"**: `bash dc.sh ps -a`, then `bash dc.sh logs <service>`.
- **"another Sentinel deploy or chore is running"**: one is (see `state/deploy-*.log`), or one died; the lock is freed
  when its process ends.
- **The site answers 502**: the gateway is down (`bash dc.sh ps gateway`) or, on staging, the front door lost the hook
  (`bash dc.sh edge`); in production, `bash dc.sh logs edge`.
- **An administrator cannot complete two-step sign-in** (lost phone, no recovery codes): `bash dc.sh manage reset_mfa
  --email <address>`; they enrol again at their next sign-in.
- **Flows complete with no data, or the system status shows the BeeSoft Social API degraded or unconfigured**: the
  client key is missing or refused (`grep -c "^BEESOFT_SOCIAL_API_KEY='bsa_" state/sentinel.env` is 0 without one;
  on the workstation, `bash deploy/deploy.sh <environment> --keys`), the service is unreachable, or a daily limit is
  used up. The worker's log (`bash dc.sh logs worker`) has the service's error code and request id, which BeeSoft can
  trace.
  Reachability from the API container:
  `bash dc.sh exec api python -c "import urllib.request as u; print(u.urlopen('https://social-api.beesoft.com.ng/healthz', timeout=10).status)"`.
- **Staging cannot reach `https://social-api.beesoft.com.ng` from its own containers** (the hairpin through the
  host's public address fails; the check above times out while it works from outside): set
  `SENTINEL_BEESOFT_SOCIAL_API_INTERNAL='1'` in `state/sentinel.env`, then `bash update.sh`. `dc.sh` then layers
  [`compose.efms.yaml`](compose.efms.yaml): the `api` and `worker` containers join the `edge` network and call the
  service by its alias there, `http://beesoft-social-api:8080` (plain HTTP that never leaves the host; production
  settings accept `http://` only for such a single-label Docker alias or localhost). Remove the line (and
  `bash update.sh`) to go back. On `edge` they sit in the subnet whose `X-Forwarded-For` the service trusts, so they
  could claim any client address there: the service's per-client `allowed_ips` is no control against them while this
  is on. Production always uses the public HTTPS address (the setting is ignored with `SENTINEL_FRONT_DOOR=standalone`).
- **AI steps fail with "The requested model alias is not known"** (or another model error): the alias pinned with
  `SENTINEL_AI_MODEL` or `SENTINEL_AI_{DISCOVERY,SENTIMENT,NARRATIVE}_MODEL` is not offered (any more). Remove the pin
  from the keys file to use the service's default for this deployment, or pin a current alias after evaluating it
  (`manage.py evaluate_ai --model <alias>`), then, on the workstation, `bash deploy/deploy.sh <environment> --keys`.
- **A flow stays "running"**: a worker restart or the 3600 s timeout ended it mid-step. Terminate it from its session
  page in the console, or `bash dc.sh manage shell -c "from flows.models import FlowExecution as F; F.objects.get(id='<id>').fail('stopped by restart')"`.
