---
ref: D-07
title: "Technical Documentation: Architecture, API, Data Flows, Deployment Manual and Runbooks"
item: Technical documentation (architecture, API specifications, data flows, deployment manual and runbooks)
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: Restricted
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Outbound destinations, settings templates and reference (the BeeSoft Social API client key and model alias pins; no provider key or model setting any more), system status entry, checks 15 to 18, monitoring, runbooks R-08 (BeeSoft Social API outage, limits or client key) and R-09 (AI alias withdrawn or changed); values to supply written in angle brackets and their owners listed in section 7; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document is the Contractor's technical documentation for checklist item D-07 (DSGF reference Ph3 D): the architecture, the API specifications, the data flows, the deployment manual and the runbooks of Project Sentinel, the NITDA Social Media Trends Analytics Platform (AI). It is written for NITDA ITD's operations staff and for BeeSoft's support engineers.

The architecture and the API are described in full in B-01 and in the OpenAPI file `docs/openapi.yaml`. This document summarises them (§2 to §4) and gives the procedures to install, update, roll back and operate the platform on NITDA's production VM (§5), and the runbooks for the events operators must handle (§6). This is version 1.1 (2 December 2026). It describes the release that reaches news, social data and AI through one BeeSoft service, the BeeSoft Social API (C-02 CL-42 to CL-50): implemented and verified locally, not yet deployed (staging still runs the earlier release; B-01 §1). The final version follows the first installation on NITDA's VM, so that every procedure is confirmed on the target environment.

| Checklist element | Where |
|:-------------------------|:-------------------------------------------------------------|
| Architecture | §2 (summary); B-01 §3 to §5 and §8 |
| API specifications | §3 (summary); `docs/openapi.yaml`; B-01 §10 |
| Data flows | §4 (summary); B-01 §6; data inventory A-09; DPIA D-06 |
| Deployment manual | §5 |
| Runbooks | §6 (R-01 to R-18) |

Related documents: A-09 Data Inventory, Classification and DPIA Screening; B-01 High-Level and Low-Level Design; B-02 Hosting Options and Data-Residency Record; B-03 Security Design and Threat Model; B-05 AI Governance; B-06 Software Requirements Specification; C-02 Change Log; C-04 SBOM Report; C-08 Sub-contractor and Fourth-Party Provider Disclosure; D-06 DPIA; D-08 Source Code and Asset Deposit Plan; D-12 Operational Readiness Pack.

**Conventions.**

- Production is NITDA's VM in Nigeria. Staging is BeeSoft's server (https://sentinel.beesoft.com.ng), for testing and demonstration only. Steps that apply to staging only are marked "staging".
- Commands on the server run as root, in the deploy kit's folder, unless stated: `cd /opt/sentinel/backend/deploy`.
- Commands on the deployer's workstation run in the backend repository's root folder.
- `bash dc.sh <arguments>` is Docker Compose for the stack, with the right files, project name and settings.
- Times are UTC. Nigeria is UTC+1 (West Africa Time, WAT).
- Values that differ per installation or per event are written in angle brackets, as in the deploy kit's own files (for example `<production hostname>`); §7 lists who supplies each.

# 2. Architecture summary

![Figure 1. Containers in production](c4-containers.png){width=100%}

Sentinel runs as one Docker Compose project, `sentinel`, on one Linux VM. The containers are:

| Container | Role |
|:-----------|:------------------------------------------------------------------------------|
| edge | Front door (Caddy): publishes ports 80 and 443, terminates TLS (§5.9), forwards to the gateway |
| gateway | Caddy: routes `/api/` and `/health/` to the API, `/static/` to the static files, everything else to the console; refuses `/admin` and `/api-auth`; adds the security headers, including the Content-Security-Policy; caps request bodies at 10 MB |
| web | The Next.js console (Node.js 22) |
| api | Django and Django REST framework under gunicorn |
| worker | Django-Q2 cluster: flows, alert emails, scheduled flows, audit sealing, retention purges |
| migrate | One-off per release: database migrations, cache table, static files, Django's deployment checks |
| db | PostgreSQL 16 (image `sentinel-db`, run as the `postgres` user); data in the volume `sentinel_db-data` |
| backup | Nightly `pg_dump`, encrypted with `age` in production from the first dump, 14 days kept |

The console and the API share one hostname. Only the edge publishes ports; the database is reachable only inside the stack. For news, social data and AI the worker (and the api, for the system status) calls one external service over HTTPS, the BeeSoft Social API, operated by BeeSoft (B-01 §7); alert emails go to Resend. Settings and secrets are in one root-only file on the server, `/opt/sentinel/state/sentinel.env`. Images are built on the VM from a release bundle that contains both repositories. Each release gets a CycloneDX SBOM per image.

A release is identified by the commits of both repositories: `cat /opt/sentinel/BUNDLE` shows `backend_commit`, `web_commit`, whether either tree had uncommitted changes, and when the bundle was made. The short form, `<backend>-<web>` (8 characters each, with `-dirty` when uncommitted changes went in), is `SENTINEL_VERSION` and the label of every image.

![Figure 2. Production deployment](deployment-production.png){width=100%}

# 3. API specification summary

- **Base address**: `https://<production hostname>/api/v1/`.
- **Specification**: `docs/openapi.yaml` (OpenAPI 3.1.0, 94 paths: every implemented route), delivered with B-01; a copy is in the console's repository. Conventions (versioning, formats, errors, pagination, rate limits) are in B-01 §10.
- **Authentication**: JWT bearer tokens from `POST /api/v1/auth/token/`, with the two-step sign-in for administrators (B-03). Access tokens last 1 hour, refresh tokens 1 day. Sign-out (`POST /api/v1/auth/logout/`) revokes the refresh token on the server and is recorded in the audit trail.
- **Endpoints operators use**:

| Endpoint | Access | Returns |
|:----------------------------------|:-------------------|:-----------------------------------------------------------|
| `/health/` | None | `{"status": "healthy", "version": "1.0.0"}` when the API process answers (liveness only, with a fixed version string; no database check; used by the container health check) |
| `/api/v1/system/health/` | None (rate-limited: 30 a minute per client address) | Database check; HTTP 503 when the database is unhealthy. Use it for external monitoring and availability probes |
| `/api/v1/system/status/` | Administrator | Database, cache, task queue, and one entry for the BeeSoft Social API, `beesoft_social_api`: `unconfigured` (address or client key not set), `unhealthy` (client key or address refused), `unavailable` (not reachable), `healthy` or `degraded` (an enabled capability failing), from one request to the service's `/v1/status`, which calls no provider; its message gives each capability's state and the service's version (for example "ai ok; news ok; scraping disabled; social ok; version 1.0.0") |
| `/api/v1/system/status/detailed/` | Administrator | The same, with software versions and host uptime |
| `/api/v1/system/metrics/` | Administrator | CPU, memory and disk as seen from the API container; database size and connections |
| `/api/v1/audit/events/`, `.../export/` | Administrator | The audit trail, filtered; CSV export |
| `/api/v1/flows/statistics/` | Viewer | Flow counts by status |

Since 22 November 2026 the specification describes every implemented route, including the two-step sign-in, sign-out, the audit trail and the administrator's two-step reset; its servers are NITDA's production (the host name is a variable) and BeeSoft's staging, and it states the rate limits. Lists return 20 items a page; `page_size` sets up to 100 (the audit list up to 200).

The console's System page does not yet read these endpoints: it shows fixed sample values (known defect KD-03, C-01). Until it is corrected, operators use the endpoints above and the commands of §5.12, never the System page, to judge the platform's state.

# 4. Data-flow summary

The data flows are described in B-01 §6, and the data inventory in A-09. In short:

| Flow | What moves | Stores | External calls |
|:--------------------|:--------------------------------------------------------------|:------------------------|:----------------------------|
| Sign-in | Email and password, then a TOTP or recovery code; tokens back | Users, two-step tables, audit trail | None |
| Flow run (worker) | News articles in; AI signals; public X and Instagram posts in; AI sentiment, emotion, flags and narratives | Sessions, articles, posts, signals, analysis results, flags, alerts | The BeeSoft Social API: news, social search and AI (post text and platform only, never author handles); the providers behind it: C-08 |
| Enrichment | Author profiles and threads | Enrichment results | Switched off (`ENRICHMENT_ENABLED`, which holds both the flows' step and the signal-level "Enrich Signal" action), and refused by the BeeSoft Social API for every client key (§5.3) |
| Alerting | Alert metadata (no post text, no author) | Flags, alerts | Resend (email) |
| Reports and exports | Reports and exports to the analyst's browser | Reports; audit trail records each download and export | None |
| Retention and erasure | Deletion of expired or requested data | All collected data; audit trail | None |
| Backup | Encrypted dump of the whole database | `/opt/sentinel/backups`; NITDA backup storage | None |

Performance (since 22 November 2026; load test in D-03): the dashboard and analytics aggregates are computed in the database and kept in the shared cache for `DASHBOARD_CACHE_SECONDS` (60 seconds; the same figures for every user); posts and articles are indexed by time (migration `listening/0005_performance_indexes`, applied by `migrate`); the most-engaged posts (`/api/v1/posts/top_engaged/`) are ranked in the database; the sessions list counts posts and articles in one query (B-01 §11.9).

\newpage

# 5. Deployment manual

## 5.1 Responsibilities

| Party | Responsibility |
|:-----------------------------|:-------------------------------------------------------------------------------|
| NITDA ITD | The VM and its operating system, Docker, network, firewall, DNS, TLS choice and certificates, disk encryption, time synchronisation, host monitoring, backup storage, SSH access policy |
| NITDA backup custodian (named by NITDA) | The backup encryption key pair; the public key to the deployer before the first installation; the private key offline; presence at restores and restore tests |
| NITDA Product Owner, DPO | Alert recipients; retention period; approval or refusal of enrichment (DPIA) |
| NITDA platform administrators | User accounts and roles; review of the audit trail |
| BeeSoft | The deploy kit and releases; installation and updates with NITDA ITD; support under the agreement in D-12. As NITDA's processor for it, BeeSoft also operates the BeeSoft Social API, issues its client keys and holds the provider accounts behind it (C-08) |

## 5.2 Prerequisites

| Item | Requirement | Owner |
|:-----------------------|:-----------------------------------------------------------------------------------------|:-------------|
| VM | One x86-64 Linux VM in NITDA's infrastructure in Nigeria (B-02), dedicated to Sentinel; a current long-term-support distribution with `bash`, `python3`, `curl` and the GNU core, find and util-linux tools (staging runs Ubuntu 26.04 LTS) | NITDA ITD |
| Size (proposal) | 4 vCPU, 8 GB RAM, 100 GB SSD; container caps as in §5.3 | NITDA ITD |
| Disk encryption | Encryption at rest of the VM's disks by the hypervisor or the operating system | NITDA ITD |
| Docker | Docker Engine 25 or later (the compose file uses health-check start intervals) and the Compose v2 plugin (`docker compose version`) | NITDA ITD |
| Time | NTP synchronisation. The containers work in UTC; the TOTP codes and the audit seals rely on a correct clock | NITDA ITD |
| DNS | A record for the production hostname pointing to the VM, or to the load balancer in TLS mode `off` | NITDA ITD |
| TLS | Choice of mode `auto`, `files`, `internal` or `off` (§5.9); for `files`, the certificate chain and key | NITDA ITD |
| Inbound traffic | TCP 80 and 443 only, from the users' networks (and from the internet in mode `auto`, for certificate validation). SSH (TCP 22) only from NITDA's management network or bastion, as ITD decides | NITDA ITD |
| Outbound traffic | HTTPS (TCP 443) to the destinations in the table below; DNS; NTP. The kit as built expects direct access; if ITD requires an outbound proxy, BeeSoft adapts the kit before the installation | NITDA ITD |
| SSH access | Key-based login as root for the deployer: the kit's scripts run as root. If NITDA's access policy does not allow root login, BeeSoft adapts `deploy.sh` before the installation | NITDA ITD |
| Backup storage | NITDA storage that receives a copy of `/opt/sentinel/backups` every day after 02:00 UTC | NITDA ITD |
| Backup key | An `age` key pair: private key kept offline by the backup custodian; public key in `production.env` as `SENTINEL_BACKUP_AGE_RECIPIENT` before the first installation, so that every backup, the first included, is encrypted | NITDA |
| BeeSoft Social API | The client key `sentinel-production`, issued by BeeSoft at the production gate, after NITDA's decisions: the NITDA–BeeSoft processor agreement (Procurement and Legal), the DPO's decision on production data in transit through Finland, and ITD's outbound rule to `social-api.beesoft.com.ng` (B-01 §13 O-11). NITDA holds no account with the providers behind the service: they are BeeSoft's sub-processors, on BeeSoft's accounts (C-08). The service refuses enrichment for every client until the DPIA approves it | NITDA (decisions); BeeSoft (client key) |
| Email account | NITDA's own Resend account with a verified sending domain under a NITDA domain | NITDA (A-06); BeeSoft assists |
| People | The bootstrap administrator's email address; the alert recipients | NITDA |
| Deployer workstation | macOS or Linux with `git`, `ssh`, `scp` and `tar` (`make_bundle.sh` works with the `tar` of either), and both repositories cloned from NITDA's repository (D-08) | BeeSoft, NITDA |

Outbound destinations:

| Destination | Purpose | When |
|:-------------------------------------------------------------|:-----------------------------------|:--------------------------|
| `social-api.beesoft.com.ng` | The BeeSoft Social API (BeeSoft's server at Hetzner, Helsinki, Finland): news, social data and AI. It replaces the providers' own hosts, which the VM never contacts | Always |
| `api.resend.com` | Alert email | Always |
| `acme-v02.api.letsencrypt.org` | Certificates | TLS mode `auto` |
| `registry-1.docker.io`, `auth.docker.io`, `production.cloudflare.docker.com` | Base images; the SBOM scanner image | Each installation and update |
| `pypi.org`, `files.pythonhosted.org` | Python packages | Each installation and update |
| `registry.npmjs.org` | Console packages | Each installation and update |
| `dl-cdn.alpinelinux.org` | Alpine security updates for the gateway, edge and backup images, and the backup image's `age` package | Each installation and update |
| `deb.debian.org` | Debian security updates for the API and console images | Each installation and update |
| `fonts.googleapis.com`, `fonts.gstatic.com` | The console's fonts, fetched when the console is built | Each installation and update |

The host names are confirmed in the installation test on NITDA's VM. If NITDA prefers its own mirrors of the registries, BeeSoft adapts the Dockerfiles. The address of the BeeSoft Social API is given to ITD for the outbound rule; production requests to it, and their answers, pass through Finland in transit (B-02, D-06).

**Proposed sizing.** On a 4 vCPU, 8 GB VM the container caps of §5.3 (c), with the fixed caps of the gateway (128 MB, 0.5 CPU), backup (256 MB, 0.5 CPU) and edge (256 MB, 0.5 CPU), add up to about 7 GB of memory; the one-off `migrate` step has its own fixed cap (768 MB, 1 CPU) while it runs during a release. Caps are upper limits, not reservations; normal use is well below them. During an update the images are built on the VM while the running version keeps serving; the console's build needs up to about 2 GB more while it runs. Disk: about 15 GB for images and build cache, up to 200 MB of logs per container, 14 days of backups, and the database itself, whose growth depends on the volumes in the SRS (B-06). The 100 GB proposal is reviewed after the first month of production use (R-07, R-17).

## 5.3 Settings to prepare

**(a) `deploy/environments/production.env`**, on the deployer's workstation. It holds no secret. Each `<...>` value below is replaced by the value NITDA supplies (§7); `deploy.sh` refuses to run while any `<...>` placeholder of the delivered file is left, the backup public key included.

```
SENTINEL_SSH="root@<production VM host name>"
SENTINEL_SSH_KEY="$HOME/.ssh/<key for the NITDA VM>"
SENTINEL_HOSTNAME="<production hostname>"
SENTINEL_ADMIN_EMAIL="<NITDA platform administrator email>"
SENTINEL_FRONT_DOOR=standalone
SENTINEL_TLS=<auto, files, internal or off>
SENTINEL_KEYS_FILE=.env.production
SENTINEL_BACKUP_AGE_RECIPIENT="<age public key of the backup custodian>"
```

At the first installation `deploy.sh` passes the backup public key to `setup.sh` (`--backup-recipient`), which writes it into the server's settings, so the backup service encrypts every dump, the first included.

Commit the completed file to NITDA's repository, so that the release is not marked `-dirty`.

**(b) `.env.production`**, on the deployer's workstation, in the backend repository's root. Git ignores it; it is never committed, and it must be readable by its owner only (`chmod 600 .env.production`: `deploy.sh` refuses it otherwise). `deploy.sh` sends only the variables named here (`BEESOFT_SOCIAL_API_KEY`, the four `SENTINEL_AI_*` settings, `EMAIL_BACKEND`, `RESEND_API_KEY`, `DEFAULT_FROM_EMAIL`, `ALERT_NOTIFICATION_EMAILS`), and only at the first installation or with `--keys`. Write comments on their own lines, never after a value.

```
# The BeeSoft Social API: production's client key (sentinel-production). BeeSoft writes it
# into this file with its kit's clients.sh, which never displays it.
BEESOFT_SOCIAL_API_KEY=<written by BeeSoft>
# Optional: pin the AI model to one of the service's aliases. Empty: the client's default in
# the service (bsa-ai-1). Per task, if needed: SENTINEL_AI_DISCOVERY_MODEL,
# SENTINEL_AI_SENTIMENT_MODEL, SENTINEL_AI_NARRATIVE_MODEL (R-09)
SENTINEL_AI_MODEL=
# NITDA's own email account
EMAIL_BACKEND=anymail.backends.resend.EmailBackend
RESEND_API_KEY=<NITDA Resend key>
DEFAULT_FROM_EMAIL=Sentinel Alerts <alerts@your-verified-domain>
ALERT_NOTIFICATION_EMAILS=<alert recipients, comma-separated>
```

In `DEFAULT_FROM_EMAIL`, `your-verified-domain` stands for NITDA's verified sending domain.

Sentinel holds no provider key: news, social data and AI come through the BeeSoft Social API, whose address (`https://social-api.beesoft.com.ng`) is the default of `deploy/compose.yaml` and is not sent. The keys file is authoritative for the names `deploy.sh` sends: a name it lacks is removed from the server's settings file, so keep the email settings in it too; `--keys` refuses a keys file without `BEESOFT_SOCIAL_API_KEY` unless `--remove-missing` says its removal is meant. The setup script warns when the client key or the Resend key is missing.

Enrichment stays off in two places until the NITDA DPO approves it in the DPIA (D-06): `ENRICHMENT_ENABLED` (off) holds both the flow's enrichment step and the signal-level "Enrich" action, and the BeeSoft Social API refuses scraping for every client key (C-08 P4). The system status reports scraping as "disabled"; a capability that is not enabled does not count towards the status, which is "healthy" when news, social and AI work.

**(c) Server settings after the first installation**, in `/opt/sentinel/state/sentinel.env` (§5.4 step 5). Values in single quotes, one per line; a value may not contain a single quote or a line break.

```
SENTINEL_DB_MEMORY='2g'
SENTINEL_DB_CPUS='1.5'
SENTINEL_API_MEMORY='2g'
SENTINEL_API_CPUS='2.0'
SENTINEL_WEB_CONCURRENCY='4'
SENTINEL_WORKER_MEMORY='2g'
SENTINEL_WORKER_MEMORY_SWAP='2560m'
```

`SENTINEL_WORKER_MEMORY_SWAP` (the worker's memory plus swap) must stay above `SENTINEL_WORKER_MEMORY`: whenever the worker's memory is raised, raise it too. With the default (1536m) and a 2 GB worker, Docker refuses to start the worker. In TLS mode `off` (behind NITDA's load balancer) also set `SENTINEL_NUM_PROXIES='3'` (§5.9). `ENRICHMENT_ENABLED` stays unset (off) and `DATA_RETENTION_DAYS` at 0 until the DPO decides (R-13). The backup public key is already in the settings from the installation (§5.3 a).

## 5.4 First installation

1. **NITDA ITD prepares the VM** (§5.2): operating system, Docker Engine and the Compose plugin, `python3`, firewall, DNS, NTP, disk encryption, SSH access for the deployer. For TLS mode `files`, place the certificate before the installation:

    ```
    install -d -m 700 /opt/sentinel/tls
    install -m 644 <fullchain file> /opt/sentinel/tls/fullchain.pem
    install -m 600 <private key file> /opt/sentinel/tls/privkey.pem
    ```

2. **The backup custodian creates the backup key pair** on a machine that is not the VM, with `age` installed: `age-keygen -o sentinel-backup-key.txt`. The command prints the public key (`age1...`); give it to the deployer, who enters it in `production.env` (`SENTINEL_BACKUP_AGE_RECIPIENT`, §5.3 a) before the installation. Keep the key file offline, in two separate places under NITDA's custody.

3. **The deployer prepares the workstation**: clone both repositories from NITDA's repository (D-08 §4), complete `production.env` (the backup public key included) and `.env.production` (§5.3; the client key is written into it by BeeSoft at the production gate), and check the access:

    ```
    ssh -i ~/.ssh/<key for the NITDA VM> root@<production VM host name> 'docker compose version && python3 --version'
    ```

4. **The deployer installs**, from the backend repository's root:

    ```
    bash deploy/deploy.sh production
    ```

    The script makes the bundle, uploads it, sends the keys and starts the server-side installation, whose log it streams: settings and secrets (the Django secret, the database password and the field-encryption key are generated on the server; the backup public key comes from `production.env`), image builds, migrations, start of every service, wait until all are healthy (up to 15 minutes), SBOMs, creation of the administrator account, and a final check that `https://<production hostname>/login` and `/health/` answer. If the connection drops, the installation continues; follow it again with the command the script printed (`bash deploy/deploy.sh production --follow /opt/sentinel/state/deploy-<time>.log`). At the end, the administrator's initial password is shown once on the deployer's terminal; it is never written to a log, and it is kept on the server in `/opt/sentinel/state/admin-credentials.txt` (root only). The deployer gives it to the NITDA administrator through a secure channel that NITDA ITD designates, and keeps no other copy.

5. **The deployer sets the production settings** (§5.3 c) on the server, then applies them:

    ```
    vi /opt/sentinel/state/sentinel.env
    bash /opt/sentinel/backend/deploy/update.sh
    ```

6. **The deployer checks that the first backup is encrypted.** The backup service writes a dump at its first start, already encrypted to the custodian's public key, which the installation set (§5.3 a):

    ```
    ls -l /opt/sentinel/backups/
    ```

    Every file ends in `.dump.age`. A file ending in `.dump` alone means the key was not set: stop, set `SENTINEL_BACKUP_AGE_RECIPIENT` in `/opt/sentinel/state/sentinel.env`, run `bash /opt/sentinel/backend/deploy/update.sh`, take a new dump (`bash dc.sh exec backup sentinel-backup now`) and delete the plain file.

7. **Restore test** with the custodian (R-06). The private key comes to the VM only for the test and is removed afterwards.

8. **NITDA ITD sets up the daily copy** of `/opt/sentinel/backups/*.dump.age` to NITDA's backup storage, after 02:00 UTC, by the method NITDA ITD chooses.

9. **The NITDA administrator signs in** at `https://<production hostname>/login` with the bootstrap account, enrols in two-step sign-in (scan the QR code; keep the 10 recovery codes safe), changes the password (Account & security), and creates named accounts for staff with the least role each needs. The bootstrap account is kept for emergencies. Do not delete `/opt/sentinel/state/admin-credentials.txt`: its presence tells later deployments not to reset the account's password (after the change, the file holds only the initial password, which no longer works).

10. **Checks** (§5.5), and an installation record: release version, date, people, results. The record is part of the deployment record of E-01.

Production installation takes place only after the DS Clearance Certificate and the Go-Live Gate (E-01).

## 5.5 Checks after an installation or update

| # | Check | Command or action | Expected |
|:--|:--------------------------|:--------------------------------------------------------------|:------------------------------------------|
| 1 | Services | `bash dc.sh ps` | db, api, worker, web, gateway, backup, edge: running, healthy |
| 2 | Release | `cat /opt/sentinel/BUNDLE` | The approved commits; no `_dirty=yes` |
| 3 | Console and API | Open `https://<production hostname>/login`; `curl -fsS https://<production hostname>/health/` | Sign-in page; `{"status":"healthy","version":"1.0.0"}` |
| 4 | Database | `curl -fsS https://<production hostname>/api/v1/system/health/` | `"status":"healthy"` |
| 5 | Security headers | `curl -sI https://<production hostname>/login` | `Strict-Transport-Security`, `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff` present |
| 6 | Hidden paths | `curl -s -o /dev/null -w '%{http_code}\n' https://<production hostname>/admin/` | `404` |
| 7 | Certificate | The `openssl` command of R-16 | Issuer as the TLS mode; valid dates |
| 8 | Two-step sign-in | Administrator signs in | A code is requested |
| 9 | Backups | `ls -l /opt/sentinel/backups/` | Files end in `.dump.age` |
| 10 | Restore test | `tail -n 1 /opt/sentinel/state/restore-tests.log` | `restore-test OK` |
| 11 | Audit trail | `bash dc.sh manage verify_audit_chain --seal` | `Audit chain intact.` |
| 12 | Flow | A directed flow with one keyword, X only | Completed; posts collected; sentiment results |
| 13 | Email | `bash dc.sh manage sendtestemail <address>` | The message arrives |
| 14 | SBOMs | `ls /opt/sentinel/state/releases/*/sbom/` | For the running version: six `.cdx.json` files and `GENERATED` |
| 15 | Enrichment off | `grep "^ENRICHMENT_ENABLED=" /opt/sentinel/state/sentinel.env`; the system status (check 17) | `ENRICHMENT_ENABLED` absent or `'False'`; the status message reports `scraping disabled` |
| 16 | Open ports | NITDA network team scans the VM from outside | 80 and 443 only (22 from the management network only) |
| 17 | BeeSoft Social API | Reachability: `bash dc.sh exec api python -c "import urllib.request as u; print(u.urlopen('https://social-api.beesoft.com.ng/healthz', timeout=10).status)"`; then `/api/v1/system/status/` as an administrator (§3) | `200`; the entry `beesoft_social_api` is `healthy`, its message names each capability (news, social and AI `ok`, or `unknown` before their first use; scraping `disabled`) and the service's version |
| 18 | Retired settings | `bash dc.sh retired-keys --check` | `retired settings in /opt/sentinel/state/sentinel.env: 0` |

Checks 1 to 4, 11, 12 and 17 are repeated after every update; check 7 after any TLS change; check 18 after an update from a release that called the providers directly, as on staging (every update removes, once the new version answers, the provider settings no release reads any more).

## 5.6 Updating to a new release

1. The release has been through NITDA's change and release management (E-05; changes submitted to ITD 5 working days ahead) and is committed and tagged in NITDA's repository.
2. Take a backup on the server, because migrations are not reversed: `bash dc.sh exec backup sentinel-backup now`.
3. On the workstation, from a clean checkout of the release tag (both repositories): `bash deploy/deploy.sh production`. Add `--keys` only when `.env.production` changed.
4. The update builds the new images while the running version keeps serving, runs the migrations (a failure stops the update and leaves the running version untouched: R-03), restarts every service (users see a short interruption while the services restart; its length is measured in the installation test), waits until all are healthy, writes the SBOMs and checks HTTPS. The SBOMs are copied back to `compliance/evidence/releases/<version>/sbom/` on the workstation (C-04).
5. Run the checks of §5.5 and enter the release in the change log (C-02).

## 5.7 Rollback

- **On the server** (preferred): `ls -t /opt/sentinel/bundles/` lists the last three bundles, newest first; `cat /opt/sentinel/previous/BUNDLE` shows the release that ran before the last update. Then:

    ```
    bash /opt/sentinel/backend/deploy/update.sh /opt/sentinel/bundles/sentinel-<previous version>.tar.gz
    ```

- **From the workstation**: check out the previous release tag in both repositories and run `bash deploy/deploy.sh production`.
- **Migrations are not reversed.** If the newer release changed the database in a way the older code cannot use, restore the backup taken before the update (R-05). Data recorded since that backup is then lost.
- Run the checks of §5.5 and record the rollback in the change log (C-02) and, if it followed an incident, in the incident record.

## 5.8 Changing settings

1. Edit `/opt/sentinel/state/sentinel.env` (values in single quotes, one per line).
2. Apply: `bash /opt/sentinel/backend/deploy/update.sh` (rebuilds and restarts the release in place; settings, data and passwords are kept).

The variables of §5.3 (b) (the BeeSoft Social API client key, the model alias pins and the email settings) are the exception: change them in `.env.production` on the workstation and send them with `bash deploy/deploy.sh production --keys`. That file is authoritative for them: it overwrites them on the server, and a name it lacks is removed there.

Never change these generated values: `DJANGO_SECRET_KEY` (it also signs the tokens: everyone is signed out), `POSTGRES_PASSWORD` (the database keeps the password it was created with; the API could no longer connect) and `FIELD_ENCRYPTION_KEY` (the two-step secrets could no longer be read; every user would have to enrol again). The backup custodian keeps a copy of `FIELD_ENCRYPTION_KEY` with the backup key, because a database restored onto a new server needs it (R-05).

## 5.9 TLS modes

| Mode | Prepare | Renewal | Notes |
|:----------|:--------------------------------------------------|:------------------------------------|:---------------------------------------------|
| `auto` | Public DNS for the hostname; inbound 80 and 443 from the internet; outbound to Let's Encrypt | Automatic, by the edge | Certificates are kept in the volume `sentinel_edge-data` |
| `files` | `/opt/sentinel/tls/fullchain.pem` and `privkey.pem` from NITDA's PKI | NITDA replaces the files before expiry, then `bash dc.sh restart edge` (R-16) | The edge reads the files at start |
| `internal` | Client devices trust Caddy's root certificate (R-16 shows how to export it) | Automatic | For access from NITDA's internal network only |
| `off` | NITDA's load balancer terminates TLS, forwards plain HTTP to port 80 and sends `X-Forwarded-Proto: https` and `X-Forwarded-For`; its address must be in `SENTINEL_TRUSTED_PROXIES` (default: private address ranges). Set `SENTINEL_NUM_PROXIES='3'` in the settings file | On the balancer | The balancer, the edge and the gateway each add an `X-Forwarded-For` entry; with `SENTINEL_NUM_PROXIES` left at 2, the audit trail and the rate limits would see the balancer's address instead of the client's (B-01, item O-5, closed) |

To change the mode later: set `SENTINEL_TLS` (and, for `files`, the files; to or from `off`, `SENTINEL_NUM_PROXIES`: 3 in mode `off`, otherwise 2) and run `bash /opt/sentinel/backend/deploy/update.sh`, then repeat checks 3 to 7 of §5.5.

## 5.10 Settings reference

The settings file is `/opt/sentinel/state/sentinel.env`; `deploy/sentinel.env.example` explains each value. Defaults in brackets.

**Written by the installation**

| Setting | Meaning |
|:-------------------------------|:------------------------------------------------------------------------------|
| `SENTINEL_HOSTNAME` | Public name of the console and the API |
| `SENTINEL_ADMIN_EMAIL` | The bootstrap administrator account, created once and repaired by each deploy if it lost its rights |
| `SENTINEL_FRONT_DOOR` | `standalone` in production (own edge); `efms` on staging |
| `SENTINEL_TLS` | `auto`, `files`, `internal` or `off` (§5.9) |
| `SENTINEL_VERSION` | The release, set by every update |
| `DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`, `FIELD_ENCRYPTION_KEY` | Generated once on the server; never changed (§5.8) |
| `SENTINEL_BACKUP_PATH` | Folder of the dumps (`/opt/sentinel/backups`) |
| `SENTINEL_EDGE_NETWORK` | Docker network shared with the front door (`edge`) |

**BeeSoft Social API and email** (sent with `deploy.sh --keys`, except the two marked "not sent")

| Setting | Meaning |
|:-------------------------------|:------------------------------------------------------------------------------|
| `BEESOFT_SOCIAL_API_KEY` | This deployment's client key for the BeeSoft Social API (`sentinel-production`; `sentinel-staging` on staging), issued by BeeSoft. Without it, flows fail at their first call to the service and the system status shows it `unconfigured` |
| `SENTINEL_AI_MODEL` | The AI model for every task, as one of the service's aliases (for example `bsa-ai-1`). Empty: no model is sent and the service uses the client's default for the task (`bsa-ai-1`) |
| `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL`, `SENTINEL_AI_NARRATIVE_MODEL` | Optional alias per task (empty: `SENTINEL_AI_MODEL`). A pin is changed only after evaluation and notice (R-09) |
| `BEESOFT_SOCIAL_API_URL` (not sent) | The service's address (`https://social-api.beesoft.com.ng`, the default of `deploy/compose.yaml`). The production settings refuse an address that is not `https://`, except localhost or a Docker network alias |
| `SENTINEL_BEESOFT_SOCIAL_API_INTERNAL` (not sent) | Staging only, ignored in production: `1` lets the api and the worker call the service by its alias over the shared `edge` network when the server's containers cannot reach its public address (B-01 §8.2) |
| `EMAIL_BACKEND` | `anymail.backends.resend.EmailBackend` (default: the console backend, which only writes emails to the worker's log) |
| `RESEND_API_KEY`, `DEFAULT_FROM_EMAIL` | Resend key; sender on a verified domain |
| `ALERT_NOTIFICATION_EMAILS` | Comma-separated recipients of alerts that no watchlist addresses |

**Application**

| Setting | Meaning |
|:-------------------------------|:------------------------------------------------------------------------------|
| `ENRICHMENT_ENABLED` | Author profiling: the flows' enrichment step and the signal-level "Enrich Signal" action (False); True only after DPIA approval |
| `DATA_RETENTION_DAYS` | Days collected data is kept (0: kept until the DPO sets a period; proposal 180) |
| `AUDIT_RETENTION_DAYS` | Days audit events are kept (400; never below 366) |
| `MFA_REQUIRED_ROLE_LEVEL` | Role level from which two-step sign-in is required (40 = Administrator; 10 = everyone) |
| `MFA_ISSUER` | Issuer name shown in authenticator apps (`NITDA-SMTAP`) |
| `JWT_ACCESS_TOKEN_LIFETIME_HOURS`, `JWT_REFRESH_TOKEN_LIFETIME_DAYS` | Token lifetimes (1 hour; 1 day) |
| `SENTINEL_ANON_RATE` | Unauthenticated calls per client address, token refresh included (30/min) |
| `SENTINEL_AUTH_RATE`, `SENTINEL_MFA_RATE` | Sign-in (and sign-out) requests, and two-step sign-in requests, per client address (10/min each) |
| `SENTINEL_NUM_PROXIES` | Proxies that each add an `X-Forwarded-For` entry before the API, so that the audit trail and the rate limits see the client's address (2: edge and gateway; 3 behind NITDA's load balancer in TLS mode `off`, §5.9) |
| `SENTINEL_SSL_REDIRECT`, `SENTINEL_HSTS_SECONDS` | HTTP to HTTPS redirect (True); HSTS lifetime in seconds (31536000, one year). Keep both |
| `CORS_EXTRA_ORIGINS` | Extra browser origins allowed to call the API, comma-separated (none: the console and the API share one origin) |
| `DASHBOARD_CACHE_SECONDS` | Seconds the dashboard and analytics aggregates are kept in the shared cache, the same figures for every user (60; 0 turns the cache off). A longer value lightens the database under many users; the figures can then be up to that many seconds old (R-17) |
| `SENTINEL_LOG_LEVEL` | Log level of the API and the worker (INFO) |
| `SENTINEL_WEB_CONCURRENCY`, `SENTINEL_WEB_THREADS`, `SENTINEL_REQUEST_TIMEOUT` | gunicorn processes (2), threads each (4), request timeout in seconds (180; reports are generated inside the request) |
| `SENTINEL_KEEPALIVE`, `SENTINEL_MAX_REQUESTS` | Seconds gunicorn keeps an idle connection from the gateway (75; keep it above the gateway's 60); requests after which a worker is recycled (0: never, because a recycled worker drops requests waiting on its connections; CL-38) |
| `Q_CLUSTER_WORKERS` | Worker processes: flows that can run at once; alert emails share them (2) |
| `Q_CLUSTER_TIMEOUT`, `Q_CLUSTER_RETRY` | Seconds a task may run (3600); seconds before a task whose worker died is handed out again (4200; must stay above the timeout) |
| `Q_CLUSTER_MAX_ATTEMPTS` | Attempts per task (1) |

**Resources and backups**

| Setting | Meaning |
|:-------------------------------|:------------------------------------------------------------------------------|
| `SENTINEL_DB_MEMORY`, `SENTINEL_DB_CPUS` | Database cap (512m; 1.0) |
| `SENTINEL_API_MEMORY`, `SENTINEL_API_CPUS` | API cap (768m; 1.0) |
| `SENTINEL_WORKER_MEMORY`, `SENTINEL_WORKER_MEMORY_SWAP`, `SENTINEL_WORKER_CPUS` | Worker cap (1g; memory plus swap 1536m, which must stay above the memory: raise it whenever the memory is raised, or the worker does not start; 1.0) |
| `SENTINEL_WEB_MEMORY`, `SENTINEL_WEB_CPUS` | Console cap (384m; 0.5) |
| `SENTINEL_BACKUP_AT`, `SENTINEL_BACKUP_KEEP_DAYS`, `SENTINEL_BACKUP_MAX_AGE_HOURS` | Nightly dump time in UTC (01:30); days kept (14); age at which the backup service turns unhealthy (26) |
| `SENTINEL_BACKUP_AGE_RECIPIENT` | `age` public key; every dump is encrypted to it (required in production; written by the first installation from `production.env`, so the first dump is encrypted too) |

**Front door (production)**

| Setting | Meaning |
|:-------------------------------|:------------------------------------------------------------------------------|
| `SENTINEL_HTTP_PUBLISH`, `SENTINEL_HTTPS_PUBLISH` | Published ports (`80:80`, `443:443`); may name a host address first (`address:host-port:container-port`) |
| `SENTINEL_TLS_DIR` | Folder of the certificate files in mode `files` (`/opt/sentinel/tls`) |
| `SENTINEL_TRUSTED_PROXIES` | Addresses the edge trusts for forwarded headers in mode `off` (private ranges) |

Every setting the code reads is passed to the containers by `deploy/compose.yaml`, so a value set in the settings file takes effect at the next `update.sh` (since 22 November 2026 this includes the rate limits, the two-step issuer, the HTTPS redirect, HSTS, the extra CORS origins, the dashboard cache and the proxy count). The exception is the timeouts of the calls to the BeeSoft Social API (75 s for news and social search, 330 s for AI, 210 s for scraping): they follow the service's contract, so `deploy/compose.yaml` passes no timeout setting and the containers use the code's values (B-01 §7.1).

## 5.11 Files and folders on the server

| Path | Content |
|:---------------------------------------|:---------------------------------------------------------------------------------|
| `/opt/sentinel/backend/`, `/opt/sentinel/web/` | The running release's code; the deploy kit is `backend/deploy/` |
| `/opt/sentinel/BUNDLE` | The commits of the running release |
| `/opt/sentinel/state/` | Root only: `sentinel.env`, `admin-credentials.txt`, `deploy-<time>.log`, `releases/<version>/sbom/`, `restore-tests.log`, the deploy lock |
| `/opt/sentinel/tls/` | Mode `files`: `fullchain.pem`, `privkey.pem` |
| `/opt/sentinel/backups/` | Dumps, `sentinel-<time>.dump.age` (14 days) |
| `/opt/sentinel/bundles/` | The last three release bundles |
| `/opt/sentinel/previous/` | The code of the release before the last update |
| Docker volumes `sentinel_db-data`, `sentinel_static`, `sentinel_edge-data`, `sentinel_edge-config` | Database; static files; edge certificates and state |
| `/var/lib/docker/containers/` | Container logs, at most 10 files of 20 MB per container |

## 5.12 Everyday commands

```
cd /opt/sentinel/backend/deploy
bash dc.sh ps                                  # every service and its health
bash dc.sh logs -f api                         # also worker, web, gateway, edge, db, backup, migrate
bash dc.sh logs --since 24h worker             # one day of a service's log
bash dc.sh restart worker                      # restart one service
bash dc.sh manage showmigrations               # any Django management command, in a one-off container
bash dc.sh manage qinfo                        # the worker cluster's state
bash dc.sh exec backup sentinel-backup now     # a database dump now
bash dc.sh restore-test --key /root/age.key    # restore test (R-06)
bash dc.sh manage verify_audit_chain --seal    # audit chain check (R-18)
bash dc.sh sbom                                # SBOMs of the running images (R-14)
bash dc.sh admin-reset                         # new password for the bootstrap administrator (printed once)
bash dc.sh retired-keys --check                # provider settings no release reads any more (0 expected)
bash /opt/sentinel/backend/deploy/update.sh    # apply settings: rebuild and restart in place
```

Django's own admin (`/admin`) and the browsable API's login are not served. Administration happens in the console; anything else through `bash dc.sh manage <command>`.

## 5.13 Monitoring

The platform does not send alerts about its own health. NITDA's monitoring tool, chosen by NITDA ITD, watches it:

| What | How | Threshold | Runbook |
|:------------------------------|:-------------------------------------------------------------|:-------------------------|:-----------|
| Availability | HTTPS check of `https://<production hostname>/api/v1/system/health/` every minute | 2 failures in a row | R-01, R-02 |
| Certificate | Expiry date of the certificate served on port 443 | Under 21 days | R-16 |
| Container health | `docker ps --filter health=unhealthy --format '{{.Names}}'` every 5 minutes | Any container listed | R-01, R-04 |
| Backups | Health of the backup container; age of the newest copy in NITDA's backup storage | Over 26 hours | R-04 |
| Disk | Host disk use | Over 80% | R-07 |
| Memory and CPU | Host metrics; `docker stats --no-stream` | Sustained over 85% | R-17 |
| Out-of-memory events | Kernel log entries "Out of memory" (R-17) | Any | R-17 |
| Audit chain | Monthly check (R-18); the number of unsealed events it reports | Broken chain; unsealed events older than an hour | R-18, R-01 |
| Flows | Console Flows page; `/api/v1/flows/statistics/` | Rising failures | R-08, R-09, R-10 |
| BeeSoft Social API | Entry `beesoft_social_api` of `/api/v1/system/status/` (administrator token), or the service's public liveness check `https://social-api.beesoft.com.ng/healthz` (no key; makes no provider call), every 5 minutes | Not `healthy`; liveness failing twice in a row | R-08 |
| Restore test | Monthly (R-06) | Failure | R-05, R-06 |

## 5.14 Scheduled jobs

| Job | When (UTC) | WAT | Runs in |
|:-----------------------------------|:-----------------------------------------------|:----------|:---------------------|
| Audit seal | Every 10 minutes | | Worker (Django-Q2 schedule "Audit seal") |
| Database backup | 01:30 daily, and at start-up when the newest dump is older than a day | 02:30 | Backup container |
| Audit retention purge | 02:30 daily | 03:30 | Worker |
| Collected-data purge | 03:00 daily (deletes nothing while `DATA_RETENTION_DAYS` is 0) | 04:00 | Worker |
| User flow schedules | As configured in the console (UTC) | | Worker |
| Restore test | Monthly, and after any change to the backup set-up (R-06) | | Operator |
| Audit chain verification | Monthly (R-18) | | Operator |
| SBOMs | Each release (automatic); yearly refresh (E-05) | | Deploy kit |
| AI evaluation | Before any change of model alias or prompt (B-05) | | BeeSoft |

Schedules missed while the worker was down are skipped, not replayed.

\newpage

# 6. Runbooks

Each runbook gives the trigger, the checks, the steps and the verification. Priorities follow the support agreement in D-12 (P1 4 hours, P2 24 hours, P3 5 working days); the column below is a proposal. A security or supply-chain incident is notified to NITDA within 24 hours.

| Ref | Runbook | Typical priority |
|:------|:------------------------------------------------------------|:------------------|
| R-01 | Service down | P1 |
| R-02 | The site answers 502 | P1 |
| R-03 | Deploy failed at "migrate" or "not healthy" | P2 (the previous version keeps serving) |
| R-04 | Backup unhealthy | P2 |
| R-05 | Restore a backup (plain or encrypted; new server) | P1 |
| R-06 | Restore test | Monthly |
| R-07 | Disk full | P1 when services stop; P2 above 85% |
| R-08 | BeeSoft Social API outage, limits or client key | P2 (the console and the stored data stay available) |
| R-09 | AI alias withdrawn or changed | P2 |
| R-10 | Flow stuck "running" | P3 (P2 when schedules are blocked) |
| R-11 | Administrator lost the two-step device | P2 (P1 when no administrator can sign in) |
| R-12 | Data-subject erasure request | As the DPO directs |
| R-13 | Retention change | Planned change |
| R-14 | SBOM generation | Each release, yearly |
| R-15 | Audit export for an investigation | As the incident |
| R-16 | Certificate renewal problems | P1 when expired; P2 before |
| R-17 | Scaling resources | P3 (planned change) |
| R-18 | Audit chain verification and broken chain | Monthly; P1 when broken |

## R-01 Service down

**Trigger.** External monitoring reports the availability check failing; users report the site unreachable; `bash dc.sh ps` shows a service exited or unhealthy.

**Checks.**

1. `bash dc.sh ps -a`: which service is down or unhealthy.
2. `bash dc.sh logs --tail 200 <service>`: the cause (configuration error, database unreachable, out of memory).
3. `systemctl status docker`: is Docker running? After a reboot, the services start by themselves when Docker starts.
4. `df -h /` and `df -h /var/lib/docker`: a full disk stops the database (R-07).
5. `journalctl -k --since "1 hour ago" | grep -i "out of memory"`: a container killed for memory (R-17).

**Steps.**

1. Docker stopped: `systemctl start docker`; check that it starts at boot (`systemctl is-enabled docker`).
2. One service down: `bash dc.sh restart <service>`. If the api or web is unhealthy, the gateway does not start until they are healthy.
3. Several services down: `bash dc.sh up -d` (not after a failed deploy: R-03).
4. Database down: read its log; never delete the volume `sentinel_db-data`. If the database cannot start, restore (R-05).
5. Not solved within 30 minutes: escalate to BeeSoft as P1.

**Verification.** `bash dc.sh ps` all healthy; checks 3 and 4 of §5.5; record the incident (start, end, cause) for the availability report (D-12).

## R-02 The site answers 502

**Trigger.** Browsers show "502 Bad Gateway".

**Checks.**

1. `bash dc.sh ps gateway api web`: a 502 from the edge means the gateway is down; a 502 from the gateway means the API or the console is down.
2. `bash dc.sh logs --tail 100 edge gateway`.
3. Staging only: the front door belongs to the EFMS stack; an EFMS update removes Sentinel's hook.

**Steps.**

1. Production: bring the failed service back (R-01). `bash dc.sh up -d` starts what is missing.
2. Staging only: `bash dc.sh edge` checks the front door's hook and site file and puts them back.

**Verification.** `https://<production hostname>/login` and `/health/` answer.

## R-03 Deploy failed at "migrate" or "not healthy"

**Trigger.** `deploy.sh` stops with "migrate failed (output above); the running version is untouched", or with "not healthy after 900s".

**Checks.**

1. The deploy log: `ls -t /opt/sentinel/state/deploy-*.log | head -n 1`, then read it.
2. "migrate failed": a migration error, or a warning of Django's deployment checks (`check --deploy` stops on any warning).
3. "not healthy": `bash dc.sh ps -a`, then `bash dc.sh logs <service>`.
4. "another Sentinel deploy or chore is running": one is running (see the newest deploy log), or one died; the lock is freed when its process ends.

**Steps.**

1. After "migrate failed", the previous version keeps serving, but the code on disk and the image tags are already the new release's. Until the fix or the rollback, restart a service only with `bash dc.sh restart <service>`, never with `bash dc.sh up -d`, which would start the new images without their migrations.
2. A settings warning: correct `/opt/sentinel/state/sentinel.env`, then deploy again.
3. A migration error: BeeSoft corrects the release; deploy again. On PostgreSQL the failing migration is rolled back; migrations completed before it stay applied.
4. If the fix takes time: roll back to the previous bundle (§5.7) so that the code, the images and the running services agree again.
5. "not healthy": fix the service (R-01, R-17), then `bash /opt/sentinel/backend/deploy/update.sh`.

**Verification.** `cat /opt/sentinel/BUNDLE` shows the intended release; `bash dc.sh manage showmigrations | grep '\[ \]'` lists nothing; checks of §5.5.

## R-04 Backup unhealthy

**Trigger.** `bash dc.sh ps` shows `backup` unhealthy: the newest dump is older than 26 hours. Or NITDA's copy in the backup storage is older than 26 hours.

**Checks.**

1. `bash dc.sh logs --tail 100 backup`: "the dump failed" and the reason.
2. `ls -lt /opt/sentinel/backups/ | head`: the newest file and its time.
3. `df -h /opt/sentinel/backups`: space.
4. The folder belongs to the container's `postgres` user (uid 70): `ls -ld /opt/sentinel/backups`.
5. `SENTINEL_BACKUP_AGE_RECIPIENT` is a valid `age` public key (starts with `age1`).
6. The database is healthy (`bash dc.sh ps db`).

**Steps.**

1. Correct the cause (space: R-07; ownership: `chown 70:70 /opt/sentinel/backups`; key: correct the setting and run `update.sh`).
2. `bash dc.sh exec backup sentinel-backup now`.
3. NITDA's copy is late: check NITDA's copy job.

**Verification.** A new `.dump.age` file; the backup service is healthy within 10 minutes (it checks every 5 minutes); optionally a restore test (R-06).

## R-05 Restore a backup

**Trigger.** Data loss or corruption; a failed release that the older code cannot run on; a new server after the loss of the VM. The decision to restore is taken with the NITDA Product Owner, because data recorded after the backup is lost.

**Checks.**

1. Choose the dump: `ls -lt /opt/sentinel/backups/` (or NITDA's backup storage).
2. Encrypted dump: the custodian brings the private key; it is placed at `/root/age.key` (mode 600) for the restore only.
3. The current `FIELD_ENCRYPTION_KEY` is the one the backup was made with (on the same server it has not changed). Otherwise the restored two-step enrolments cannot be read and users enrol again.
4. If the current database can still be read, take a dump of it first (`bash dc.sh exec backup sentinel-backup now`) and keep it apart.
5. Announce the downtime.

**Steps (same server).**

```
cd /opt/sentinel/backend/deploy
bash dc.sh stop api worker gateway backup
bash dc.sh exec -T db sh -c 'dropdb -U sentinel --if-exists sentinel_restore && createdb -U sentinel sentinel_restore'
```

Plain dump:

```
bash dc.sh exec -T db pg_restore -U sentinel -d sentinel_restore --no-owner < /opt/sentinel/backups/sentinel-<time>.dump
```

Encrypted dump, decrypted in the backup image with the key brought for the restore:

```
bash dc.sh run --rm --no-deps -T --user 0 -v /root/age.key:/run/backup-key:ro --entrypoint age backup \
  --decrypt --identity /run/backup-key /backups/sentinel-<time>.dump.age \
  | bash dc.sh exec -T db pg_restore -U sentinel -d sentinel_restore --no-owner
```

Then switch the databases and start again:

```
bash dc.sh exec -T db psql -U sentinel -d postgres -c "alter database sentinel rename to sentinel_before_restore" \
                                                  -c "alter database sentinel_restore rename to sentinel"
bash dc.sh up -d && bash dc.sh ps
shred -u /root/age.key
```

After the checks, list the erasures made after the backup's time, which the restored database no longer contains, and apply them again with `erase_author` (R-12):

```
bash dc.sh exec -T db psql -U sentinel -d sentinel_before_restore -c \
  "select occurred_at, target_id, details from audit_events where action = 'data.erase_author' and occurred_at > '<backup time>' order by occurred_at"
```

When everything is confirmed, drop the old database: `bash dc.sh exec -T db dropdb -U sentinel sentinel_before_restore`.

**Steps (new server, after the loss of the VM).**

1. NITDA ITD provides a VM as in §5.2; install the same release with `deploy.sh production` (§5.4 steps 3 to 5).
2. Before restoring, set `FIELD_ENCRYPTION_KEY` in `/opt/sentinel/state/sentinel.env` to the custodian's copy of the old value, and run `bash /opt/sentinel/backend/deploy/update.sh`.
3. Bring the dump from NITDA's backup storage into `/opt/sentinel/backups/` and restore it as above.
4. Apply again the erasures made after the backup, from the DPO's register of requests (the old audit trail is lost with the old server).
5. Sign in again: tokens signed with the old server's secret no longer work.

**Verification.** Checks 1 to 4 and 8 of §5.5; record counts look right (`bash dc.sh manage shell -c "from listening.models import SocialPost; print(SocialPost.objects.count())"`); `bash dc.sh manage verify_audit_chain` reports the chain intact up to the backup (the last seal hash recorded outside the platform may be newer: record the restore and the new latest hash, R-18); incident record with the backup used, the data-loss window and the time taken (for RTO and RPO in D-12).

## R-06 Restore test

**Trigger.** Monthly; after any change to the backup set-up; before the Go-Live Gate (D-12 asks for a demonstrated restore).

**Checks.** A recent backup exists (`ls -lt /opt/sentinel/backups/ | head -n 3`); the custodian is present with the private key.

**Steps.**

```
install -m 600 <custodian's key file> /root/age.key
cd /opt/sentinel/backend/deploy
bash dc.sh restore-test --key /root/age.key
shred -u /root/age.key
```

The test restores the newest dump into a scratch database, prints the row counts of seven key tables (`admin_users`, `listening_sessions`, `social_posts`, `news_articles`, `signals`, `alerts`, `audit_events`) in the live and the restored database side by side, drops the scratch database and writes one line to `/opt/sentinel/state/restore-tests.log`. It fails only if a table is missing from the restored database; comparing the counts is the operator's check (live counts can be higher: rows added since the backup; restored counts should not be). The live service is not interrupted.

**Verification.** The operator compares the two columns of counts; the output ends with "Restored and checked in" and the seconds taken; `tail -n 1 /opt/sentinel/state/restore-tests.log` shows `restore-test OK`, the dump's name and the seconds taken. Record it, with the counts, in the monthly operations report (D-12).

## R-07 Disk full

**Trigger.** Disk use above 80% (monitoring); services failing to write; the database refusing writes.

**Checks.**

1. `df -h / /var/lib/docker /opt/sentinel`.
2. `docker system df`: images, build cache, volumes.
3. `du -sh /opt/sentinel/backups /opt/sentinel/bundles /opt/sentinel/state`.
4. Database size: `bash dc.sh exec -T db psql -U sentinel -d sentinel -c "select pg_size_pretty(pg_database_size('sentinel'))"`.

**Steps.**

1. Build cache and unused images: `docker builder prune -f` and `docker image prune -f` (the next update rebuilds what it needs).
2. Old release bundles beyond the last three are removed by each update; older deploy logs in `/opt/sentinel/state/` can be deleted.
3. Backups: once NITDA's storage holds the copies, `SENTINEL_BACKUP_KEEP_DAYS` can be lowered (then `update.sh`).
4. Collected data grows until the DPO sets the retention period (R-13).
5. Extend the disk (NITDA ITD), then check with `df -h`.
6. Never run `docker volume prune` or `docker system prune --volumes`, and never delete the volume `sentinel_db-data`.

**Verification.** Disk use below 70%; `bash dc.sh ps` all healthy; backup healthy (R-04).

## R-08 BeeSoft Social API outage, limits or client key

**Trigger.** Flows complete with few or no articles or posts; AI results are missing (signals come only from news titles, source `news_extracted`); a flow fails at its first step because the service is not configured; the system status shows `beesoft_social_api` other than `healthy`; or monitoring reports the service's liveness check failing (§5.13).

**Checks.**

1. `/api/v1/system/status/` (Administrator): `unconfigured` (no address or client key), `unhealthy` (client key or address refused), `unavailable` (not reachable, or no proper answer) or `degraded` (the message names the capability that fails).
2. The worker's warnings: `bash dc.sh logs --since 24h worker | grep -E "WARNING|ERROR" | tail -n 50`. Each failed call names the BeeSoft Social API, the capability, the error code and reason (for example `rate_limited/daily_quota` or `upstream_unavailable`), the HTTP status and the request ID, which BeeSoft can trace in the service's log. The messages never name a provider.
3. The client key is present: `grep -c "^BEESOFT_SOCIAL_API_KEY='bsa_" /opt/sentinel/state/sentinel.env` prints `1`.
4. Reachability from the API container: check 17 of §5.5. If it times out while the address answers from elsewhere, check the VM's outbound rule to `social-api.beesoft.com.ng` (NITDA ITD).

**Steps.**

1. Client key missing (`unconfigured`): BeeSoft writes the `sentinel-production` client key into `.env.production` on the workstation with its kit's `clients.sh`, which never displays it; then `bash deploy/deploy.sh production --keys`. Key or address refused (`unhealthy`): BeeSoft checks the client's registration in the service (key, allowed addresses).
2. Limits reached (`rate_limited`, reason `client_quota` or `daily_quota`): the client's rate limits per capability and its daily quotas of requests (news and social counted in provider pages, one per call of the platform) and AI prompt characters (prompt and response schema) are set per client key in the service (C-08); daily quotas start again each UTC day. A `client_quota` or `busy` refusal that asks for a wait of 30 s or less has already been retried twice by the platform before it is logged as a failed call. Lower the load (fewer keywords per flow, fewer schedules at the same time) or ask BeeSoft for the client's usage and, if needed, a review of its limits (recorded in C-02). `upstream_rate_limited` is a provider's own limit behind the service: BeeSoft's matter.
3. Service outage (`unavailable`, `upstream_unavailable`, `upstream_timeout`, liveness failing): report it to BeeSoft (D-12) with the request IDs from the worker's log. BeeSoft operates the service and holds the provider accounts behind it. Each call that cannot reach the service is retried twice (after 5 s, then 10 s); the flows then record the failed calls and go on, so the console and the stored data stay available. Pause schedules if the outage is long, and re-run the flows that matter when the service is back: data not collected during an outage is not filled in later.

**Verification.** The status entry is `healthy`; a directed flow with one keyword collects posts and has sentiment results; no new warnings in the worker's log.

## R-09 AI alias withdrawn or changed

**Trigger.** AI steps fail with `invalid_request/unknown_model` (HTTP 422: the alias pinned in a `SENTINEL_AI_*` setting is not offered) or `upstream_error/model_unavailable` (HTTP 502: the model behind the alias is no longer available); signals come only from news titles (source `news_extracted`); sentiment or narrative results are missing; or BeeSoft gives notice of a new alias, of the withdrawal of the model behind an alias, or of a change of the client's default (C-08 §6.1). Aliases are immutable: an alias never points to another model, and a new model gets a new alias (B-05 names the model behind each). Since 22 November 2026 the default model is the one now behind `bsa-ai-1`, chosen after evaluation ahead of the AI provider's shutdown, on 1 December 2026, of the model used before.

**Checks.**

1. The alias in use: `grep "^SENTINEL_AI" /opt/sentinel/state/sentinel.env` (absent or empty: the client's default in the service, `bsa-ai-1`).
2. The worker's log for the error and its request ID: `bash dc.sh logs --since 24h worker | grep -E "unknown_model|model_unavailable"`.
3. The alias and build that answered recent analyses (each result records them; a new build under the same alias means the provider now serves another version of the model, which is a reason to evaluate):

    ```
    bash dc.sh manage shell -c "from analysis.models import AnalysisResult as A; print(list(A.objects.order_by('-created_at').values_list('raw_result__ai', flat=True)[:5]))"
    ```

**Steps.**

1. BeeSoft evaluates the candidate alias through the BeeSoft Social API on a BeeSoft workstation, not on the production VM (whose file system is read-only): `python manage.py evaluate_ai --model <candidate alias> --repeat 2`. It compares the results with the targets in B-05 and adds them to `compliance/evidence/ai-eval/<date>_<alias>/`.
2. BeeSoft notifies NITDA in writing before the change (C-08 §6.1; change log, C-02).
3. Pin the alias, for all tasks or per task (`SENTINEL_AI_MODEL`, or `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL`, `SENTINEL_AI_NARRATIVE_MODEL`), or remove a pin that is no longer offered to use the client's default: in `.env.production` on the workstation, then `bash deploy/deploy.sh production --keys` (§5.8). A change of the client's default in the service is made by BeeSoft, after the same evaluation and notice.

**Verification.** A directed flow completes with AI signals, sentiment and narrative results; the results record the intended alias and its build (check 3); no model errors in the worker's log; the change is recorded in C-02 and B-05.

## R-10 Flow stuck "running"

**Trigger.** A session stays "running" with no progress for over an hour (the worker stops a task after 3,600 s), or after a worker restart. (A flow that fails with an unexpected error is marked "failed" by the runner since 22 November 2026: known defect KD-08, C-01, closed.)

**Checks.**

1. The flow's ID and current step: its session page in the console, or `GET /api/v1/flows/{id}/progress/`.
2. `bash dc.sh ps worker` and `bash dc.sh manage qinfo`: is the worker running and busy?
3. `bash dc.sh logs --since 2h worker | grep <flow id>`: the last step and any error.

**Steps.**

1. Terminate it from the session page, or `POST /api/v1/flows/{id}/terminate/`: the Operator who started the flow (or owns its schedule), or an Administrator, because below Administrator users see only their own flows. A queued flow is removed from the queue; a running one stops at the next step boundary. The "Stop Flow" button of the Flows page does not terminate the flow on the server (known defect KD-05, C-01).
2. If the worker is no longer running it, mark it failed:

    ```
    bash dc.sh manage shell -c "from flows.models import FlowExecution as F; F.objects.get(id='<flow id>').fail('stopped by restart')"
    ```

3. Several stuck flows: list them first:

    ```
    bash dc.sh manage shell -c "from flows.models import FlowExecution as F; print(list(F.objects.filter(status='running').values_list('id', 'started_at', 'current_step')))"
    ```

    Then mark as failed, at once, every flow still running more than 2 hours after it started (twice the worker's time limit, so no flow that is still being worked on is touched); each keeps the step it was on, and the command prints how many it marked:

    ```
    bash dc.sh manage shell -c "from flows.engine.state import FlowStateManager as M; print(M.cleanup_stale_executions(timeout_hours=2))"
    ```

    Or repeat step 2 for each flow.
4. Start the flow again if needed (a new session).

**Verification.** The flow shows "failed" or "cancelled"; new flows and schedules start (a schedule with the default overlap policy skips its runs while an execution of it is still pending or running).

## R-11 Administrator lost the two-step device

**Trigger.** An administrator cannot complete the two-step sign-in (lost or replaced phone, no recovery codes). Five wrong codes lock the step for 15 minutes: after a lock, waiting is enough.

**Checks.**

1. Confirm the person's identity through NITDA's process, out of band (in person, or a known telephone number). A reset request can be an attack.
2. In the Audit Log, look for recent failed sign-in or two-step attempts on the account.

**Steps.**

1. Another administrator: Users → the user → reset two-step sign-in (`POST /api/v1/users/{id}/reset_mfa/`).
2. If no other administrator can sign in, on the server: `bash dc.sh manage reset_mfa --email <administrator email>`.
3. The user signs in, enrols again (new QR code, 10 new recovery codes) and keeps the recovery codes safe.

**Verification.** The audit trail shows the reset and the new enrolment; the user signs in with a code. Record the request reference.

## R-12 Data-subject erasure request

**Trigger.** The NITDA DPO decides to act on a request to erase data about, or to object to the processing of, a social-media author (NDPA 2023). The DPO decides whether an exception applies.

**Checks.**

1. The DPO's written decision: request reference, platform (`twitter` or `instagram`), handle, and whether future collection must stop.
2. Dry run, which changes nothing:

    ```
    bash dc.sh manage erase_author --platform twitter --handle <handle> --dry-run
    ```

**Steps.**

```
bash dc.sh manage erase_author --platform twitter --handle <handle> \
  --suppress --reason "<request reference>" --requested-by "<DPO email>"
```

Repeat for each platform the request covers. The command deletes the author's posts and the flags on them, enrichment results about the author, and stored reports whose content names the handle. With `--suppress`, social listening skips the author's posts from then on: they are neither stored nor passed to a run's later steps, so their text never reaches the AI provider. It records the counts in the audit trail.

Limits to tell the DPO: the data stays in the backups until they age out (14 days), and is erased again after any restore (R-05); short post extracts kept as examples in signal summaries, and model-written evidence in narrative results, are not removed by the command (B-01, item O-6). The BeeSoft Social API stores nothing, so it holds no copy to erase; the providers' own retention behind it is unchanged (C-08).

**Verification.** A second dry run reports 0 for each kind; the audit trail shows `data.erase_author`; reply to the DPO with the counts and the date.

## R-13 Retention change

**Trigger.** The NITDA DPO sets or changes the retention period of collected data (proposal in A-09 and D-06: 180 days), or the audit retention.

**Checks.** The DPO's written decision and its reference.

**Steps.**

1. Take a backup: `bash dc.sh exec backup sentinel-backup now`.
2. Set `DATA_RETENTION_DAYS='<days>'` (or `AUDIT_RETENTION_DAYS`, never below 366) in `/opt/sentinel/state/sentinel.env`.
3. See what the new period would delete; the one-off container already reads the new value: `bash dc.sh manage purge_collected_data --dry-run`.
4. Apply: `bash /opt/sentinel/backend/deploy/update.sh`. The purge then runs daily at 03:00 UTC; to run it at once: `bash dc.sh manage purge_collected_data`.

Sessions still pending or running are never purged. Deleted data stays in the backups for 14 days. Setting the value back to 0 stops the purge.

**Verification.** The audit trail shows `data.retention_purge` with the counts; a dry run the next day reports only newly expired data; the DPO's reference is recorded in the change log (C-02).

## R-14 SBOM generation

**Trigger.** Every release (automatic); a request from ITSA&G (C-04, D-09); the yearly refresh (E-05).

**Steps.**

1. Each installation and update writes one CycloneDX file per image (`sentinel-api`, `-web`, `-gateway`, `-backup`, `-edge`, `-db`) into `/opt/sentinel/state/releases/<version>/sbom/`, using Syft 1.57.2 run without network access; `deploy.sh` copies them to `compliance/evidence/releases/<version>/sbom/` on the workstation.
2. On request, for the running images: `bash dc.sh sbom`.
3. Vulnerability review, on the workstation: `bash compliance/tools/security-scan.sh --sbom-dir compliance/evidence/releases/<version>/sbom` (Grype), summarised in C-04.

The VM needs access to Docker Hub to fetch the Syft image; without it, the SBOM step prints a warning and the release goes ahead without SBOMs.

**Verification.** Six `.cdx.json` files and `GENERATED`; each file has `"bomFormat": "CycloneDX"`.

## R-15 Audit export for an investigation

**Trigger.** A security incident; an investigation by NITDA; a request from the DPO.

**Steps.**

1. Check the chain first (R-18), so that the export comes from a verified trail; note the latest seal hash.
2. An Administrator exports from the console: Audit Log → filters (actor, action, outcome, target, dates) → Export CSV. Through the API: `GET /api/v1/audit/events/export/?date_from=<YYYY-MM-DD>&date_to=<YYYY-MM-DD>&actor=<email>` with an administrator's token. One export holds at most 100,000 rows: split longer periods by date. The export is itself recorded in the audit trail.
3. If the console is unavailable, export on the server (not recorded in the audit trail: note it in the incident record):

    ```
    bash dc.sh exec -T db psql -U sentinel -d sentinel -c "COPY (select occurred_at, actor_email, action, outcome, method, path, status_code, target_type, target_id, ip_address, user_agent, details from audit_events where occurred_at >= '<start date>' and occurred_at < '<end date>' order by occurred_at, id) TO STDOUT WITH (FORMAT csv, HEADER)" > /root/audit-<case>.csv
    ```

    This file is not protected against spreadsheet formulas: open it as text.
4. Container logs of the period, if still kept (at most 200 MB per container): `bash dc.sh logs --since <start> --until <end> api gateway edge worker > /root/logs-<case>.txt`.
5. Record a SHA-256 checksum of each file (`sha256sum /root/audit-<case>.csv`), hand the files over under NITDA's evidence procedure, then delete them from the VM.
6. Notify NITDA within 24 hours of a security incident; a personal-data breach is reported by NITDA as controller to the NDPC within 72 hours.

**Verification.** The number of rows matches the console's count for the same filters; checksums recorded in the incident record.

## R-16 Certificate renewal problems

**Trigger.** A certificate warning in browsers; monitoring shows fewer than 21 days to expiry.

**Checks.** `echo | openssl s_client -connect <production hostname>:443 -servername <production hostname> 2>/dev/null | openssl x509 -noout -issuer -dates`, and the TLS mode (`grep SENTINEL_TLS /opt/sentinel/state/sentinel.env`).

**Steps by mode.**

- `auto`: `bash dc.sh logs --since 48h edge | grep -iE "certificate|acme|challenge|error"`. Usual causes: DNS no longer points to the VM; ports 80 or 443 closed to the internet; outbound access to Let's Encrypt blocked. Correct the cause, then `bash dc.sh restart edge`. Repeated failed attempts can reach Let's Encrypt's rate limits: correct first, restart once.
- `files`: NITDA provides the renewed certificate and key; install them as in §5.4 step 1, then `bash dc.sh restart edge`.
- `internal`: renewal is automatic. If devices do not trust the site, export Caddy's root certificate and distribute it through NITDA's device management: `bash dc.sh exec edge cat /data/caddy/pki/authorities/local/root.crt > /root/sentinel-internal-root.crt`.
- `off`: the certificate is on NITDA's load balancer (NITDA network team).

**Verification.** The `openssl` check shows the new dates; the browser shows no warning; check 7 of §5.5.

## R-17 Scaling resources

**Trigger.** CPU or memory above 85% for long periods; out-of-memory kills; slow pages; flows waiting in the queue; more users or posts than planned (B-06).

**Checks.**

1. `docker stats --no-stream`: use against each cap.
2. `bash dc.sh manage qinfo`: are both workers always busy?
3. `/api/v1/system/metrics/` (Administrator), and the database size (R-07).
4. `journalctl -k | grep -i "out of memory"`: which container hit its cap.

**Steps.**

1. Within the VM: raise the caps in `/opt/sentinel/state/sentinel.env` (`SENTINEL_{DB,API,WORKER,WEB}_{MEMORY,CPUS}`; when raising `SENTINEL_WORKER_MEMORY`, raise `SENTINEL_WORKER_MEMORY_SWAP` above it, or the worker does not start); more API capacity: `SENTINEL_WEB_CONCURRENCY` (processes) and `SENTINEL_WEB_THREADS`; more flows at once: `Q_CLUSTER_WORKERS` (each worker needs memory: raise the worker's cap with it). Then `bash /opt/sentinel/backend/deploy/update.sh`.
2. Slow dashboard or analytics pages with many users while the database is busy: the aggregates are computed once and kept for `DASHBOARD_CACHE_SECONDS` (60), the same for every user. A longer value (for example `'300'`) lightens the database, at the cost of figures up to that many seconds old; `'0'` turns the cache off (only for diagnosis). Then `bash /opt/sentinel/backend/deploy/update.sh`, and record the change in C-02.
3. Beyond the VM: NITDA ITD adds vCPU, memory or disk, then raise the caps as above.
4. The kit runs on one VM with exactly one worker container; spreading the stack over several VMs is a design change (C-02).

**Verification.** `docker stats` shows headroom; no new out-of-memory events; page and flow times back to normal. Record the change in C-02.

## R-18 Audit chain verification and broken chain

**Trigger.** Monthly (first working day); before an audit export for an investigation (R-15); after a restore (R-05); whenever tampering is suspected.

**Checks and steps (monthly).**

1. Run the check, sealing pending events first:

    ```
    bash dc.sh manage verify_audit_chain --seal
    ```

    It prints the number of seals, how many were verified and over how many events, how many are beyond the retention period (purged), how many events are not yet sealed, and the latest seal hash; then "Audit chain intact." (exit status 0).
2. Record the date, the number of seals and the latest seal hash outside the platform, in the monthly operations report (D-12), signed by the operator.
3. Check that last month's recorded hash is still in the chain:

    ```
    bash dc.sh exec -T db psql -U sentinel -d sentinel -tAc "select id, sealed_at from audit_seals where hash = '<last month's hash>'"
    ```

    One row is expected. No row means the chain was rewritten, or the database was restored from a backup older than that seal (R-05).
4. Events "not yet sealed" should be only those of the last few minutes. A large number means the worker or its "Audit seal" schedule is not running (R-01).

**If the check reports "AUDIT CHAIN BROKEN"** (exit status 1; the message names the first broken seal and its time range, and whether events or a seal were changed):

1. Treat it as a security incident: NITDA's incident process; BeeSoft notifies NITDA within 24 hours.
2. Preserve the evidence; change nothing in the database. Export the audit trail of the affected range (R-15) and the seals:

    ```
    bash dc.sh exec -T db psql -U sentinel -d sentinel -c "COPY (select * from audit_seals order by id) TO STDOUT WITH (FORMAT csv, HEADER)" > /root/audit-seals-<date>.csv
    ```

3. Take a database dump (`bash dc.sh exec backup sentinel-backup now`) and keep it, with the older dumps, outside the 14-day rotation.
4. Find what changed: restore older dumps into a scratch database (as in R-05, without the renaming) and compare the events of the broken seal's range.
5. Review who could change the database: root access to the VM, the database password in `/opt/sentinel/state/sentinel.env`, the host's logs.
6. Before blaming tampering, rule out a large backward step of the host clock (more than a minute): an event created with an earlier time can fall inside a range already sealed. Check the time-synchronisation history (`journalctl -u systemd-timesyncd` or the NTP service in use).
7. Do not try to repair the chain: the broken seal is evidence. New events go on being sealed, but the check stops at the first broken seal, so it cannot vouch for later seals until BeeSoft provides a way to verify from a given seal onwards (a change to the platform, if needed).

**Verification.** The monthly record holds the date and the hash; after an incident, the incident record holds the findings and the evidence checksums.

\newpage

# 7. Inputs needed

| Value | From | Used in |
|:-----------------------------------------------------|:---------------------------|:------------------------------|
| `<production hostname>` | NITDA ITD (B-02) | §3, §5 |
| `<production VM host name>`, `<key for the NITDA VM>` | NITDA ITD | §5.3, §5.4 |
| `<NITDA platform administrator email>` | NITDA | §5.3 |
| `<auto, files, internal or off>` (TLS mode); `<fullchain file>`, `<private key file>` | NITDA ITD | §5.3, §5.4, §5.9 |
| The management network or bastion for SSH; whether root SSH login is allowed; an outbound proxy or registry mirrors, if NITDA uses them; the outbound rule to `social-api.beesoft.com.ng` | NITDA ITD | §5.2 |
| The backup custodian (name, role) | NITDA | §5.1 |
| `<age public key of the backup custodian>` | NITDA backup custodian | §5.3 |
| The method of the daily backup copy; the secure channel for the initial password | NITDA ITD | §5.4 |
| `<written by BeeSoft>`: the `sentinel-production` client key of the BeeSoft Social API (written only into `.env.production`, never into a document) | BeeSoft, at the production gate, after NITDA's decisions of §5.2 | §5.3 |
| `<NITDA Resend key>` (entered only in `.env.production`, never in a document); NITDA's verified sending domain; `<alert recipients, comma-separated>` | NITDA | §5.3 |
| The monitoring tool | NITDA ITD | §5.13 |
| `<address>` for the test email | NITDA | §5.5 |
| `<days>` of retention | NITDA DPO | R-13 |
| `<handle>`, `<request reference>`, `<DPO email>` | NITDA DPO, per request | R-12 |
| `<candidate alias>` | BeeSoft, per change | R-09 |
| `<flow id>`, `<administrator email>`, `<email>` (the actor filtered on), `<case>`, `<start date>`, `<end date>`, `<start>`, `<end>`, `<YYYY-MM-DD>`, `<backup time>`, `<time>`, `<previous version>`, `<last month's hash>`, `<date>` | The operator, per event | §5.7, R-05 to R-18 |
| `<custodian's key file>` (brought only for a restore or restore test) | NITDA backup custodian | R-05, R-06 |
| A way to verify the audit chain from a given seal onwards, if needed | BeeSoft | R-18 |
