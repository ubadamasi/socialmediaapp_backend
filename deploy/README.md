# Deploying Project Sentinel

One command from the Mac deploys the backend and the web console to an environment:

```bash
bash deploy/deploy.sh                       # staging: first install, and every update after
bash deploy/deploy.sh staging --keys        # also refresh the provider/email keys (after rotating one)
bash deploy/deploy.sh production            # NITDA production (once deploy/environments/production.env is filled in)
```

| Environment | Where | Front door | Settings |
|---|---|---|---|
| **staging** | **https://sentinel.beesoft.com.ng**, BeeSoft's Hetzner server `95.217.152.157` (Ubuntu, Docker), shared with the EFMS UAT stack. Test and demonstration only. | EFMS's Caddy (`efms`) | [`environments/staging.env`](environments/staging.env); keys from the backend's `.env` |
| **production** | A Linux VM with Docker on NITDA's infrastructure, in Nigeria; host, address and access from NITDA ITD. | Sentinel's own (`standalone`) | [`environments/production.env`](environments/production.env) (placeholders until ITD provides the values: `deploy.sh` refuses to run while any `<...>` is left); keys from `.env.production` (never committed), NITDA's own accounts |

Neither file holds a secret. [`deploy.env`](deploy.env) only says where the web console's repository is on the Mac.
Each release's SBOMs (one CycloneDX file per image) are copied back to `compliance/evidence/releases/<version>/sbom/`
after a deploy (checklist C-04, D-09).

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
```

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
`bash dc.sh manage <command>` (`shell`, `changepassword`, `createsuperuser`, ...).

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

1. **`make_bundle.sh`** (Mac) packs both repositories into `dist/sentinel-<backend>-<web>[-dirty].tar.gz`: each working
   tree as git sees it (committed files, plus uncommitted changes and new files `.gitignore` allows; never `.env`,
   databases, `node_modules` or `.next`). `BUNDLE` inside records both commits. `-dirty` means uncommitted changes
   went in; commit first for a version you can reproduce.
2. **`deploy.sh [staging|production]`** (Mac) reads `environments/<name>.env` and uploads the bundle to
   `/opt/sentinel/bundles/`. The first time, and with `--keys`, it also sends the provider and email keys from the
   environment's keys file (`.env` or `.env.production`; only `NEWSDATA_API_KEY APIDIRECT_API_KEY GEMINI_API_KEY
   GEMINI_MODEL GEMINI_DISCOVERY_MODEL GEMINI_SENTIMENT_MODEL GEMINI_NARRATIVE_MODEL APIFY_API_KEY EMAIL_BACKEND
   RESEND_API_KEY DEFAULT_FROM_EMAIL ALERT_NOTIFICATION_EMAILS`) straight into a root-only file. The first install also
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
/opt/edge/sites.d/         staging: the front door's per-project site files (sentinel.caddy)
/opt/edge/backups/         staging: EFMS's files as they were before the hook was added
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
bash dc.sh edge                            # staging: check/repair the front door hook (after an EFMS update)
bash dc.sh restore-test --key /root/age.key  # restore the newest backup into a scratch database and check it
bash dc.sh sbom                            # CycloneDX SBOMs of the running images (state/releases/<version>/sbom/)
bash dc.sh manage reset_mfa --email someone@example.org   # lost authenticator and recovery codes
bash dc.sh manage erase_author --platform twitter --handle someone --dry-run   # a data-subject request (NDPA)
bash update.sh                             # rebuild and restart the code in place (after editing sentinel.env)
```

**Settings.** `state/sentinel.env` holds everything ([`sentinel.env.example`](sentinel.env.example) explains each value).
Edit it on the server, then `bash update.sh`. To rotate a provider key: change it in the backend's local `.env` and run
`bash deploy/deploy.sh --keys`.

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

Sentinel's site file is `/opt/edge/sites.d/sentinel.caddy` (`sentinel.beesoft.com.ng → sentinel-gateway:8080`).
Every deploy checks the hook (`ensure_edge` in [`lib.sh`](lib.sh)):

1. The complete new configuration (EFMS's Caddyfile with the import, every site file, the new `sentinel.caddy`) is
   staged and loaded in throwaway containers, with the environment of the running Caddy and with the one compose would
   give a new one. If either fails, nothing of EFMS's is touched.
2. Nothing changed and the hook is in place: nothing is done.
3. Otherwise the site file is written and the hook added where missing (EFMS's files are copied to `/opt/edge/backups`
   first). A file that carries the marker but not the hook (edited by hand) is left alone and the deploy stops.
4. EFMS's Caddy gets a graceful reload, or, only when its container lacks the mount or the network, one recreate (a
   few seconds of downtime for EFMS; its certificates are kept). If it does not run steadily with the hook, or EFMS's
   own site stops answering, everything this run changed is put back and EFMS's Caddy is brought back as it was.

**After an EFMS update** (`/opt/efms` is replaced by its bundle) the hook is gone and Sentinel is unreachable until
`bash /opt/sentinel/backend/deploy/dc.sh edge` (or the next Sentinel deploy) puts it back. [`edge/efms-hook.patch`](edge/efms-hook.patch)
is the same change for the EFMS repository; once EFMS carries it, the hook is permanent.

## Troubleshooting

- **A deploy stops at "migrate failed"**: a migration or a `check --deploy` warning; the output is in the deploy log
  and the previous version is still running. **At "not healthy"**: `bash dc.sh ps -a`, then `bash dc.sh logs <service>`.
- **"another Sentinel deploy or chore is running"**: one is (see `state/deploy-*.log`), or one died; the lock is freed
  when its process ends.
- **The site answers 502**: the gateway is down (`bash dc.sh ps gateway`) or, on staging, the front door lost the hook
  (`bash dc.sh edge`); in production, `bash dc.sh logs edge`.
- **An administrator cannot complete two-step sign-in** (lost phone, no recovery codes): `bash dc.sh manage reset_mfa
  --email <address>`; they enrol again at their next sign-in.
- **Flows complete with no data**: a provider key is missing or exhausted. `grep -c . state/sentinel.env` and the
  worker's log (`bash dc.sh logs worker`).
- **AI steps fail with "404 ... model is no longer available"** (Google retired the model): set `GEMINI_MODEL` in
  `state/sentinel.env` to a current one (the error names a replacement), then `bash update.sh`.
- **A flow stays "running"**: a worker restart or the 3600 s timeout ended it mid-step. Terminate it from its session
  page in the console, or `bash dc.sh manage shell -c "from flows.models import FlowExecution as F; F.objects.get(id='<id>').fail('stopped by restart')"`.
