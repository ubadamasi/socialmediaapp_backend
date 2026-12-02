---
ref: D-12
title: Operational Readiness Pack
item: "Operational readiness: deployment plan, rollback plan, RTO and RPO, BC/DR, monitoring, support agreement and SLA"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: Restricted
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "The BeeSoft Social API in scope (what runs, outbound rule, client key, processor agreement and transit decision as prerequisites, go/no-go criterion 12); runbooks for a service outage and for the AI capability degraded or a model retired; the client key in the key-compromise table; monitoring of the service, its limits and its status entry; exclusions, priorities and reporting as in A-08; the service contact is BeeSoft; values still to be supplied left to their owners instead of bracketed placeholders; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# Purpose and scope

This pack is BeeSoft's submission for checklist item D-12 (DSGF ref Ph3 E). It sets out how the platform is deployed,
rolled back, backed up, restored, monitored and supported in production, and what is done when something fails.

**Production** is NITDA's infrastructure in Nigeria: a Linux virtual machine (VM) with Docker, provided by NITDA ITD,
with Sentinel's own front door. Everything in this pack applies to production unless it says otherwise.

**Staging** (`https://sentinel.beesoft.com.ng`) is BeeSoft's server at Hetzner in Helsinki, Finland, shared with
other BeeSoft systems (BeeSoft's EFMS UAT stack and, once deployed, the BeeSoft Social API). It is used for development
testing and demonstration only, it holds no NITDA live data, and it is not part of the production service. Staging
and production use the same deploy kit, the same images and the same settings module
(`project_sentinel.settings.production`). Procedures in this pack were developed and checked with that
kit; where something has only been verified on a local production-mode stack, this pack says so.

**The BeeSoft Social API** is BeeSoft's service (C-08 P0) through which production reaches news, social data and AI:
one instance on BeeSoft's server at Hetzner in Helsinki, at `https://social-api.beesoft.com.ng`, serving staging and
production with separate client keys, rate limits and daily quotas. It stores nothing. BeeSoft operates it as NITDA's
processor and holds the accounts with the providers behind it (C-08, P1 to P4; C-02 CL-42 to CL-44). The move to it
is implemented and verified locally (1-2 December 2026); it is not yet deployed, and staging still runs the earlier
release, which calls the providers directly.

The kit itself (`deploy/` in the backend repository, described in `deploy/README.md`) is the technical reference.
D-07 Technical Documentation holds the full runbooks. The full support model is in A-08 Post-Deployment Support Model,
Service Levels and Warranty.

Status words used in this pack:

- **Implemented and verified**: in the kit or the code, and checked; the evidence is named.
- **Implemented**: in the kit or the code; not yet exercised on the production VM.
- **Proposed**: BeeSoft's proposal. It binds only when NITDA agrees it (in B-06 Software Requirements Specification,
  A-08 or a signed support agreement).
- **NITDA decision**: NITDA must decide or provide it.

| Checklist element (D-12) | Section of this pack | Status |
|:----------------------|:----------------------|:--------------------------|
| Deployment plan | Prerequisites from NITDA; Deployment plan | Implemented (deploy kit); production run planned after approval |
| Rollback plan | Rollback plan | Implemented; rehearsal on the production VM planned before go-live |
| RTO and RPO | Recovery objectives | Proposed: RTO 4 hours, RPO 24 hours |
| BC/DR | Backup and restore; Business continuity and disaster recovery | Backups and restore implemented and verified on a local production-mode stack; scenario procedures defined; DR exercise planned |
| Monitoring | Monitoring | Implemented (health checks, health and status endpoints); NITDA integration and uptime probe proposed |
| Support agreement and SLA (99.5% availability; P1 4 hours, P2 24 hours, P3 5 working days) | Support agreement and service levels; A-08 | Proposed; funding is a NITDA decision |
| Demonstrate a restore test | Backup and restore (Restore test) | Implemented and verified on a local production-mode stack on 22 November 2026; demonstration on the production VM planned |
| Desk Officer: confirm the Product Owner has funded support | Support agreement and service levels | NITDA decision (A-08) |
| Related: incidents notified within 24 hours (checklist Section 1, rule 7) | Incident management | Defined |
| Related: capacity, routine operations, contacts | Capacity and scaling; Operational calendar; Roles and contacts | Proposed |

# The service in production

## What runs

The platform runs as containers under Docker Compose on one VM (`deploy/compose.yaml`, with
`deploy/compose.standalone.yaml` added in production).

| Service | What it does | Health check (Docker) |
|:---------|:------------------------------------|:--------------------------|
| edge | Front door: ports 80 and 443, TLS (Caddy 2.11.9) | Caddy's local admin endpoint answers (every 15 s) |
| gateway | Routes `/api/` and `/health/` to the API, `/static/` to the static files, everything else to the console; refuses `/admin` and `/api-auth`; caps request bodies at 10 MB; adds security headers, including a Content-Security-Policy | `/gateway-health` answers (every 15 s) |
| web | The Next.js console | `/login` answers (every 15 s) |
| api | The Django API under gunicorn | `/health/` answers (every 30 s) |
| worker | Django-Q2: flows, alert emails, flow schedules, retention purges. Exactly one runs. | The Django-Q2 cluster reports itself (every 60 s) |
| db | PostgreSQL 16 | `pg_isready` (every 5 s) |
| backup | Nightly database dump, encrypted | The newest dump is younger than 26 hours (every 5 min) |
| migrate | Runs once per release: migrations, cache table, static files, Django's deployment checks | Runs to completion, then exits |

Traffic path: browser → edge (HTTPS) → gateway → api or web. The worker, the database and the backup service are not
reachable from outside. Only the edge publishes ports. The console and the API share one hostname, so the browser needs
no cross-origin access.

Outside the VM, the worker (flows) and the API (system status) call the BeeSoft Social API over HTTPS with the
production client key, and the worker sends alert emails to the email provider (Resend). Neither service calls the
platform.

## Scheduled jobs

Nigeria uses West Africa Time (WAT), one hour ahead of UTC, with no daylight saving.

| Job | UTC | WAT | Set by |
|:---------------------------------------|:------|:------|:------------------------|
| Audit seal: the new audit events are sealed into the hash chain (SHA-256, each seal chained to the previous one) | every 10 minutes | every 10 minutes | Django-Q2 schedule (migration) |
| Database backup | 01:30 | 02:30 | `SENTINEL_BACKUP_AT` |
| Audit-trail retention purge (events older than `AUDIT_RETENTION_DAYS` = 400; never below 366) | 02:30 | 03:30 | Django-Q2 schedule (migration) |
| Collected-data retention purge (`DATA_RETENTION_DAYS`; 0 keeps everything until the DPO sets the period) | 03:00 | 04:00 | Django-Q2 schedule (migration) |
| Flow schedules (daily, weekly, monthly) | as set | as set | Schedules page in the console |

Schedules missed while the worker is down are skipped, not replayed when it comes back.

## Where things are on the server

| Path | Contents |
|:------------------------------|:----------------------------------------------------------|
| `/opt/sentinel/backend` | Backend code; the deploy kit is `backend/deploy` |
| `/opt/sentinel/web` | Console code |
| `/opt/sentinel/BUNDLE` | The commits deployed (backend and console) |
| `/opt/sentinel/state/` | Root only: `sentinel.env` (settings and secrets), `admin-credentials.txt`, `deploy-*.log`, `releases/<version>/sbom/`, `restore-tests.log` |
| `/opt/sentinel/tls/` | NITDA's certificate files, when the TLS mode is `files` |
| `/opt/sentinel/backups/` | Database dumps (14 days) |
| `/opt/sentinel/bundles/` | The last three release bundles |
| `/opt/sentinel/previous/` | The code before the last update |

Day-to-day commands run on the server as root from `/opt/sentinel/backend/deploy` with `bash dc.sh ...` (for example
`bash dc.sh ps`, `bash dc.sh logs -f api`). Settings are changed by editing `state/sentinel.env` and running
`bash update.sh`.

# Prerequisites from NITDA

The first production deployment needs the items below. `deploy.sh` refuses to run while any `<...>` placeholder is
left in `deploy/environments/production.env`.

| # | Prerequisite | Detail | Owner | Status |
|:--|:---------------------|:--------------------------------------------------|:----------|:----------|
| 1 | Production VM | Linux with Docker Engine and Docker Compose v2, `python3` and `curl`; in Nigeria, in a data centre ITD names. Proposed minimum: 4 vCPU, 8 GB RAM, at least 100 GB of disk (to be confirmed from D-03 Performance and Load Test Report). Disk encryption at host level: the database volume relies on it for encryption at rest. | NITDA ITD | NITDA decision (B-02 Hosting Options and Data-Residency Record) |
| 2 | Deploy access | SSH key login for the deploy account. The kit runs as root on the server (`setup.sh` and `update.sh` refuse otherwise) and `deploy.sh` calls them over SSH without `sudo`. If NITDA's policy forbids direct root login, the kit needs a small change (use of `sudo`) through C-02 Change Log before go-live. | NITDA ITD | NITDA decision |
| 3 | Hostname and DNS | The production hostname, pointing to the VM or to NITDA's load balancer | NITDA ITD | Open |
| 4 | TLS mode | One of: `auto` (Let's Encrypt; public DNS and ports 80/443 reachable from the internet); `files` (NITDA's certificate, `fullchain.pem` and `privkey.pem`, placed in `/opt/sentinel/tls/` before the first install); `internal` (Caddy's own certificate authority; internal access only; browsers must trust it); `off` (behind NITDA's load balancer, which terminates TLS and sends `X-Forwarded-Proto: https`; trusted from private address ranges by default). In mode `off`, set `SENTINEL_NUM_PROXIES=3` in `sentinel.env` (the default, 2, counts the edge and the gateway; the load balancer adds a third proxy), so that the audit trail and the rate limits see the client's address, not the balancer's (B-01 open item O-5, closed on 22 November 2026). | NITDA ITD | NITDA decision |
| 5 | Inbound network | Port 443 (and 80, for the redirect to HTTPS and for `auto` certificates) from the user networks ITD chooses (NITDA network, VPN or internet) | NITDA ITD | NITDA decision |
| 6 | Outbound network at run time | HTTPS to `social-api.beesoft.com.ng` (the BeeSoft Social API, on BeeSoft's server at Hetzner, Helsinki: news, social data and AI; enrichment is refused by the service, so it needs no rule of its own) and to `api.resend.com` (email); Let's Encrypt in `auto` mode. BeeSoft gives ITD the service's address on request (B-02) | NITDA ITD | NITDA decision |
| 7 | Outbound network at deploy time | The kit builds the images on the VM at each release. It needs Docker Hub (base images and the SBOM tool), PyPI, the npm registry, the Alpine and Debian package repositories (security updates applied at every build, and `age`) and Google Fonts (the console's build downloads its fonts). Alternative: a NITDA proxy or mirror (ITD's decision). | NITDA ITD | Open |
| 8 | Time synchronisation | NTP on the VM. Two-step sign-in codes are time-based: a clock that drifts by more than about 30 seconds makes valid codes fail. | NITDA ITD | Open |
| 9 | Backup storage and recovery site | NITDA backup storage in Nigeria that copies `/opt/sentinel/backups` daily after the 01:30 UTC dump; retention 14 days (proposed in A-09; the DPO decides); versioned or write-once, so that an attacker on the VM cannot delete the copies. For data at Level 2 and above, the recovery site is in Nigeria in a different geopolitical zone from the VM, at a site ITD chooses (B-02, section 6.5). | NITDA ITD | NITDA decision |
| 10 | Backup key custodian | A named NITDA ITD officer who generates the backup encryption key pair, gives the public key for `SENTINEL_BACKUP_AGE_RECIPIENT` (needed in `deploy/environments/production.env` before the first install), keeps the private key offline, and keeps the escrow copy of `FIELD_ENCRYPTION_KEY` | NITDA | Open |
| 11 | Client key and email account | The `sentinel-production` client key of the BeeSoft Social API, issued by BeeSoft at the production gate: BeeSoft's kit writes it straight into `.env.production` without displaying it. Production reaches news, social data and AI through the service, on BeeSoft's accounts with the providers behind it (C-08, P1 to P4); NITDA holds no provider account (C-02 CL-44). NITDA's own Resend account, with the sender domain verified. Enrichment stays off until the DPO approves it in the DPIA: `ENRICHMENT_ENABLED` stops both the flows' enrichment step and the signal page's "Enrich Signal" action (refused with HTTP 409; defect KD-02 in C-01, fixed on 22 November 2026; C-02 CL-06 and CL-20), and the service refuses scraping for every client key. Keys go in `.env.production` on the deployer's workstation, never in a repository. Costs: A-06 (BOQ). | BeeSoft (client key); NITDA (email account) | Open |
| 12 | Email | `DEFAULT_FROM_EMAIL` on a NITDA domain verified in NITDA's Resend account; `ALERT_NOTIFICATION_EMAILS`: the recipients NITDA names | NITDA | Open |
| 13 | Platform administrator | `SENTINEL_ADMIN_EMAIL`: the address of NITDA's platform administrator | NITDA | Open |
| 14 | Data-protection settings | `DATA_RETENTION_DAYS` (proposal in A-09 Data Inventory, Classification and DPIA Screening and D-06 DPIA: 180 days); `ENRICHMENT_ENABLED` stays off until the DPO approves it in the DPIA | NITDA DPO | NITDA decision |
| 15 | Monitoring | NITDA's monitoring system and an external uptime probe; who receives the alerts | NITDA ITD | NITDA decision |
| 16 | Deployer workstation | The kit's deploy command runs on macOS or Linux (the bundle script works with either system's `tar`), with `git`, `bash`, `ssh` and both repositories checked out side by side (`deploy/deploy.env`). | BeeSoft, then NITDA ITD | Open |
| 17 | The BeeSoft Social API's terms and data transit | The NITDA–BeeSoft processor agreement for the service (sub-processor list, advance notice, no storage, audit, deletion and return); the DPO's decision on production data in transit through Finland (D-06 R15), or a BeeSoft Social API instance in Nigeria (B-02) | NITDA Procurement and Legal; NITDA DPO | NITDA decision |

# Deployment plan

## How a deployment works

One command from the deployer's workstation installs or updates both the backend and the console:

```
bash deploy/deploy.sh production
```

It runs these steps (`deploy/README.md`, "How a deploy works"):

1. Packs both repositories into a bundle, `sentinel-<backend commit>-<console commit>.tar.gz`. A `-dirty` suffix means
   uncommitted changes went in; production releases must not carry it.
2. Uploads the bundle. On the first install, and with `--keys`, it also sends the BeeSoft Social API client key, the
   email keys and any model alias pins from `.env.production` into a root-only file on the server (the file is
   authoritative for these names: one it lacks is removed from the server's settings). The first install also passes
   the front door, the TLS mode and the backup custodian's public key (`SENTINEL_BACKUP_AGE_RECIPIENT`) from
   `production.env` to the server, so even the first backup is encrypted.
3. Starts the server-side step detached from the SSH session (a dropped connection does not stop it) and streams its log
   (`/opt/sentinel/state/deploy-<time>.log`). `bash deploy/deploy.sh production --follow <log>` watches it again.
4. On the server, one run at a time (a lock refuses a second): unpack (the replaced code goes to
   `/opt/sentinel/previous/`) → merge settings → build the images one by one while the running version keeps serving →
   run `migrate` while the running version keeps serving (**if it fails, the run stops and the running version is
   untouched**) → restart every service on the new images → wait until each is healthy (up to 15 minutes) → write the
   release's SBOMs → check the administrator account → wait until `https://<hostname>/login` and `/health/` answer.
5. Copies the release's SBOMs back to `compliance/evidence/releases/<version>/sbom/` on the workstation (C-04 SBOM
   Report, D-09 Final SBOM).

Secrets generated on the server (the Django secret key, which also signs the sign-in tokens; the database password; the
field encryption key) are created once and never replaced by later deployments. Running the command again repeats the
release without losing settings, data or passwords.

## Before the first production deployment

| When | Step | Owner |
|:-----------|:---------------------------------------------------------------------|:-------------|
| T-15 working days | Prerequisites 1-17 confirmed in writing | NITDA ITD, BeeSoft |
| T-10 | `deploy/environments/production.env` filled in with ITD's values (SSH target, key file, hostname, administrator email, front door `standalone`, TLS mode, keys file); the backup public key follows at T-5 | BeeSoft |
| T-10 | The `sentinel-production` client key (written by BeeSoft's kit), NITDA's email keys, and any model alias pins decided in B-05 AI Governance (`SENTINEL_AI_MODEL` and, if used, `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL`, `SENTINEL_AI_NARRATIVE_MODEL`; without a pin the service uses the production client's default alias, `bsa-ai-1`), placed in `.env.production` on the deployer's workstation (never committed; the bundle script refuses to pack it) | BeeSoft; NITDA email account owner |
| T-5 | Release version fixed: committed in both repositories, the same version that passed UAT (C-06 User Acceptance Test Plan and Scripts) and the VAPT re-test (D-02 VAPT Scope and Readiness Statement) | BeeSoft |
| T-5 | Backup key pair generated offline by the custodian; public key handed over and entered in `production.env` (`SENTINEL_BACKUP_AGE_RECIPIENT`, a required value: `deploy.sh` refuses to run while its placeholder is left) | NITDA custodian; BeeSoft |
| T-5 | TLS certificate files in `/opt/sentinel/tls/` (mode `files` only) | NITDA ITD |
| T-1 | Go/no-go meeting (criteria below); decision recorded | Product Owner, Desk Officer, NITDA ITD, BeeSoft |

## Deployment steps (first installation)

1. On the deployer's workstation, check out the release commit in both repositories. Confirm that neither has
   uncommitted changes.
2. Run `bash deploy/deploy.sh production`. Keep the log. Its duration is measured at the rehearsal; most of it is the
   image builds.
3. The administrator password is shown once on the deployer's terminal (never in a log) and kept in
   `/opt/sentinel/state/admin-credentials.txt` (root only). Hand it to NITDA's platform administrator in person or by
   another agreed secure channel. The administrator signs in, enrols two-step sign-in (required for administrators)
   and changes the password at once.
4. On the server, add the production settings to `/opt/sentinel/state/sentinel.env`, then run
   `bash /opt/sentinel/backend/deploy/update.sh` (the backup public key is already there, set by step 2):
   - `DATA_RETENTION_DAYS` (the DPO's period), with `ENRICHMENT_ENABLED` left off;
   - `SENTINEL_NUM_PROXIES=3` if the TLS mode is `off` (prerequisite 4);
   - container sizes, gunicorn processes and flow workers (see *Capacity and scaling*).
5. Give the custodian the escrow copy of `FIELD_ENCRYPTION_KEY` from `sentinel.env` (see *Backup and restore*).
6. Check: `bash dc.sh ps` shows all seven long-running services healthy (db, api, worker, web, gateway, backup, edge).
7. Take a backup (`bash dc.sh exec backup sentinel-backup now`); confirm that every dump, including the one taken when
   the backup service started, ends in `.dump.age`; confirm NITDA's backup storage picks it up.
8. The custodian runs the restore test with BeeSoft (`bash dc.sh restore-test --key <key file>`; see *Restore test*).
9. Run the smoke tests in E-01 Go-Live Plan and Deployment Record.
10. Complete the deployment record (E-01) and send it to the Desk Officer.

## Later releases

The same command (`bash deploy/deploy.sh production`) updates the platform. BeeSoft runs the first installation (E-01);
who runs later releases (BeeSoft with ITD's approval, or ITD with BeeSoft's support) is set in A-08.
Every release follows E-05 Change and Release Management, Annual VAPT Re-test and SBOM Refresh. Points specific to
operations:

- **Pre-release backup.** Take one immediately before the deployment (`bash dc.sh exec backup sentinel-backup now`);
  the kit does not do it automatically. It is the restore point if the release must be rolled back with its data.
- **Window.** Agree a window with the Product Owner (proposed: a weekday after 18:00 WAT). Check the Schedules page:
  flows running when the worker restarts are stopped and stay marked "running"; they are ended from their session page
  and re-run.
- **Interruption.** The images are built while the old version serves; users see an interruption only while the
  services restart (its length is measured at the rehearsal).
- **Settings only.** A change to `sentinel.env` alone is applied with `bash update.sh` on the server.

## Go/no-go criteria

The go-live decision is taken at the T-1 meeting. It is "go" only when every criterion is met; otherwise a new date is
set.

| # | Criterion | Evidence | Owner |
|:--|:----------------------------------------------|:----------------------------------|:------------|
| 1 | Signed DS Clearance Certificate | Certificate (D-13 Phase 3 Clearance Pack Index and Cover Letter) | Director, ITD |
| 2 | Deployment Approval (Go-Live Gate) signed by ITD | Approval reference (E-01) | ITD |
| 3 | VAPT: critical and high findings fixed and re-tested | Re-test report (D-02) | BeeSoft, testing organisation |
| 4 | Signed UAT sign-off | D-04 | Product Owner |
| 5 | Release version committed (no `-dirty`) and the same as the one tested; SBOMs produced | Bundle name; `compliance/evidence/releases/<version>/sbom/` | BeeSoft |
| 6 | DPO decisions applied as settings (retention period; enrichment off unless approved); DPIA status known | D-06 DPIA; settings check in E-01 | NITDA DPO, BeeSoft |
| 7 | Backups encrypted, copied to NITDA storage, restore test passed on the production VM | `restore-tests.log` line; storage listing | BeeSoft, NITDA ITD, custodian |
| 8 | Monitoring and uptime probe active; alert recipients confirmed | Probe dashboard; test alert | NITDA ITD, BeeSoft |
| 9 | Support in place: contacts, on-call rota, hypercare (E-03 Hypercare Plan and Weekly Status Template); support funded (A-08) | Signed support terms | Product Owner, BeeSoft |
| 10 | Knowledge transfer done; administrators trained | D-10 Knowledge-Transfer Plan, D-11 User Manual and Training | ITD, BeeSoft |
| 11 | No open P1 or P2 defects; known-issues list agreed | Defect log (C-05 Test Report) | Product Owner |
| 12 | Hosting decision, platform-access position (B-04) and cross-border transfer basis recorded by NITDA: for production data in transit through the BeeSoft Social API in Finland (the DPO's decision, D-06 R15), for the providers behind it and for the email provider; the NITDA–BeeSoft processor agreement for the service signed | B-02, B-04, C-08, D-06 | NITDA |
| 13 | Rollback ready: pre-release backup taken (later releases); previous bundle on the server | Deployment record | BeeSoft |

# Rollback plan

## When to roll back

| Situation after a release | Action |
|:--------------------------------------------------------|:----------------------------------------|
| A P1 caused by the release (see *Support agreement and service levels*) that cannot be fixed or worked around within 60 minutes | Roll back the code |
| A smoke test of a core function fails (sign-in, two-step sign-in, flows, reports, audit trail) and no fix is ready within 60 minutes | Roll back the code |
| Data is being damaged | Stop the API and the worker first (`bash dc.sh stop api worker gateway`), then roll back the code and restore the pre-release backup |
| A minor defect with a workaround | No rollback; fix in a later release (E-05) |

The BeeSoft technical lead proposes a rollback; NITDA ITD's on-duty officer agrees it. The Product Owner and
the Desk Officer are told at once.

For the **first installation** there is no earlier version. If go-live fails, users are not given access, the release
is fixed, and go-live is re-scheduled.

## Code rollback (bundle-based)

The server keeps the last three bundles in `/opt/sentinel/bundles/` and the code before the last update in
`/opt/sentinel/previous/`. Either command rolls back:

```
# on the server, as root
bash /opt/sentinel/backend/deploy/update.sh /opt/sentinel/bundles/sentinel-<previous version>.tar.gz

# or from the deployer's workstation, with the previous release checked out
bash deploy/deploy.sh production
```

A rollback is a deployment of the older version: the same build, migrate gate, health waits, SBOMs and HTTPS check.
The images of the replaced version were removed after the last update, so they are rebuilt (Docker's build cache may
shorten this).

## Migrations are not reversed

Database migrations are never reversed. The older code runs against the newer database schema.

- That is safe when the release's migrations only add (new tables, new optional columns).
- It is not safe when a release removes or renames columns, or adds required columns. The older code then needs the
  pre-release database as well: restore the pre-release backup (see *Full restore*). Data written since that backup is
  lost.
- The release checklist in E-05 marks each release "rollback-safe" or "needs restore", so this is known before the
  release, not discovered during a rollback.

## Timings

| Step | Target | Measured |
|:----------------------------------------------|:------------------|:--------------------|
| Decision to roll back, from confirmation of the problem | 60 minutes | — |
| Code rollback (rebuild, migrate, restart, checks) | 60 minutes | At the rehearsal |
| Database restore, when needed | 60 minutes | At the rehearsal (restore test on test data: 1 second; 9 seconds for 200,000 posts) |
| Smoke tests and hand-back | 30 minutes | — |
| Total | within the RTO of 4 hours | — |

A rollback is rehearsed on the production VM before go-live, together with the restore demonstration. After any
rollback: an incident record, a C-02 entry, the root cause, and the fix through E-05.

# Recovery objectives

| Objective | Proposed value | How it is met |
|:------------------|:------------------|:--------------------------------------------------------------|
| RTO (recovery time) | 4 hours | VM-loss procedure below: new VM, install with the kit, restore the latest backup. The same target as P1. |
| RPO (data loss) | 24 hours | Nightly encrypted dump at 01:30 UTC, copied to NITDA's backup storage. When the VM survives (for example database corruption), the worst case is the data written since the last good dump: 24 hours. When the whole VM is lost, only the copy on NITDA's storage is left: with the copy at 03:30 UTC, a VM lost just before 03:30 loses everything since the previous day's 01:30 dump, about 26 hours. BeeSoft therefore proposes that NITDA's storage copies each dump as soon as it is written, so that the 24-hour RPO holds on VM loss too. The backup service reports itself unhealthy when the newest dump is older than 26 hours, so a missed dump is seen the same day. |

The values are proposed for the SRS (B-06), where NITDA sets the targets.

**Option: RPO of 1 hour.** If NITDA requires it, PostgreSQL's write-ahead log can be archived continuously (encrypted)
to NITDA's backup storage, with a nightly base backup. This bounds data loss to minutes. It is a change to the
database service and the backup tooling, adds storage, and changes the restore procedure. It would go through C-02 and
E-05 with its cost in the BOQ (A-06). BeeSoft recommends it only if NITDA's requirement is below 24 hours.

What the objectives do not cover:

- Data not collected during an outage of the BeeSoft Social API or of a provider behind it cannot be restored from
  backups; flows are re-run when the service returns (see *Service outage*).
- One VM is a single point of failure. A full VM loss recovered within 4 hours uses more than one month's downtime
  allowance at 99.5% (3 hours 36 minutes in a 30-day month). Outages of NITDA's infrastructure are therefore excluded
  from the availability measure (A-08). A standby VM at the recovery site would shorten recovery; whether to have one
  is a NITDA decision (B-01, open item O-7; B-02).

# Backup and restore

## What is backed up

| Item | Where it lives | How it is protected | Kept |
|:-----------------------|:------------------------|:-----------------------------------------------|:------------------|
| Database: all application data, including users, roles, two-step enrolments (encrypted), audit trail and seals, stored reports | Docker volume `sentinel_db-data` | Nightly `pg_dump`, checked, encrypted with `age`, written to `/opt/sentinel/backups`; copied to NITDA's backup storage | 14 days on the VM; 14 days on NITDA storage (proposed in A-09) |
| `FIELD_ENCRYPTION_KEY` (encrypts the two-step secrets in the database) | `/opt/sentinel/state/sentinel.env` | Escrow copy with the backup key custodian | Until replaced |
| Backup private key | Offline, with the custodian | Two sealed copies in separate places the custodian chooses | Until replaced |
| Other secrets in `sentinel.env` (Django secret key, database password) | `/opt/sentinel/state/sentinel.env` | Not backed up; a rebuilt server generates new ones (everyone signs in again) | — |
| The BeeSoft Social API client key and the email keys | `.env.production` on the deployer's workstation (the service holds only the client key's hash; the email account is NITDA's) | Re-sent with `deploy.sh production --keys` | — |
| Code and deploy kit | NITDA repository (D-08 Source Code and Asset Deposit Plan); last three bundles on the VM | Rebuilt from the release commit | — |
| SBOMs, deploy logs, restore-test log | `/opt/sentinel/state/releases`, `deploy-*.log`, `restore-tests.log` | SBOMs also in `compliance/evidence/releases/`; NITDA's file backup of these paths, not of the settings file (proposed) | — |
| TLS certificate (`files` mode) | `/opt/sentinel/tls/` | NITDA holds the originals | — |
| Container logs | Docker's log files | Not backed up; Docker keeps at most 20 MB × 10 files per container and overwrites the oldest. Forwarding to NITDA's log platform is proposed under *Monitoring*. | — |

## How the nightly backup works

Implemented and verified (local production-mode stack, 22 November 2026):

1. At 01:30 UTC (02:30 WAT) the backup service runs `pg_dump` in PostgreSQL's custom format. It also takes one at
   start-up when the newest is older than a day. `bash dc.sh exec backup sentinel-backup now` takes one on demand.
2. The dump is checked with `pg_restore --list` before it is kept.
3. With `SENTINEL_BACKUP_AGE_RECIPIENT` set, the dump is encrypted to that `age` public key (X25519) before it is
   stored, and the plain copy is removed: `sentinel-<UTC time>.dump.age`. Only the holder of the private key can
   restore it. In production the value is set at the first install (from `deploy/environments/production.env`, passed
   by `deploy.sh` to `setup.sh --backup-recipient`), so even the first dump is encrypted (go/no-go criterion 7).
4. Dumps older than 14 days are deleted (`SENTINEL_BACKUP_KEEP_DAYS`).
5. The service turns unhealthy when the newest dump is older than 26 hours (`SENTINEL_BACKUP_MAX_AGE_HOURS`).
6. NITDA's backup storage copies `/opt/sentinel/backups` daily (proposed: as soon as each dump is written, so that the
   RPO of 24 hours holds on VM loss; a copy at 03:30 UTC gives about 26 hours) (NITDA mechanism; not part of the kit).

## Key custody

- The custodian, a NITDA ITD officer named by ITD, generates the key pair on an offline machine
  (`age-keygen -o sentinel-backup.key`) and gives BeeSoft only the public key (`age1...`) for
  `SENTINEL_BACKUP_AGE_RECIPIENT` in `deploy/environments/production.env`, before the first install. BeeSoft has no
  access to the private key and keeps no copy of it (A-08).
- The private key comes to the server only for a restore or a restore test. The custodian places it there, preferably
  in a memory-backed location such as `/run`, runs or witnesses the step that needs it, and deletes it straight after.
- The custodian also keeps the escrow copy of `FIELD_ENCRYPTION_KEY`. A database restored without it loses every
  two-step enrolment: users enrol again, and administrators cannot finish signing in until they do.
- If the custodian changes, the handover is recorded. If the private key may have been exposed, see *Key compromise*.

## Restore test

`bash /opt/sentinel/backend/deploy/dc.sh restore-test --key <private key file>` (implemented in `deploy/lib.sh`):

1. Restores the newest dump (decrypting it with the key when it is encrypted) into a scratch database,
   `sentinel_restore_test`.
2. Prints the row counts of seven tables (`admin_users`, `listening_sessions`, `social_posts`, `news_articles`,
   `signals`, `alerts`, `audit_events`) beside the live counts. Live counts can be higher: rows added since the backup.
3. Fails if any of these tables is missing from the restored database.
4. Drops the scratch database and appends a line to `/opt/sentinel/state/restore-tests.log`:
   `<UTC time> restore-test OK backup=<file> seconds=<n>`.

The live service keeps running during the test. The operator compares the printed counts and records the result.

| When | Who |
|:----------------------------------------------------------|:-------------------------------|
| Monthly (proposed: first Tuesday of the month) | The custodian with BeeSoft (NITDA ITD alone after handover) |
| After any change to the backup set-up | The custodian with BeeSoft |
| Before go-live, as the demonstration the checklist asks for, witnessed by ITSA&G on a date agreed with ITD | The custodian, BeeSoft, ITSA&G reviewer |
| Annually, as a full restore onto a separate VM (DR exercise) | The custodian, NITDA ITD, BeeSoft |

Evidence so far: on 22 November 2026, on a local production-mode stack, an `age`-encrypted dump was written, the
restore test passed with the key (row counts matched, including 12 audit events) and was refused without the key. On
the same stack, rebuilt after the image scans (22-23 November 2026) and holding synthetic test data, the restore test
restored a dump of 200,000 posts (and 5,576 audit events) in 9 s, every count equal to the live database
(`compliance/evidence/verification/2026-11-22_production-mode-stack.md`, section 8). It has not yet run on the
production VM.

Record of restore tests (kept with the monthly service report):

| Date | Backup file | Seconds | Counts checked (yes/no) | Result (OK/failed) | Done by | Witness |
|:---------|:----------------|:--------|:--------------|:--------|:---------|:---------|
|  |  |  |  |  |  |  |

## Full restore

A full restore replaces the live database. It stops the API, the worker and the gateway for its duration (a P1
outage). From `deploy/README.md`, "Restore":

```
cd /opt/sentinel/backend/deploy
bash dc.sh stop api worker gateway
bash dc.sh exec -T db sh -c 'dropdb -U sentinel --if-exists sentinel_restore && createdb -U sentinel sentinel_restore'
# plain dump:
bash dc.sh exec -T db pg_restore -U sentinel -d sentinel_restore --no-owner < /opt/sentinel/backups/sentinel-<time>.dump
# encrypted dump (.dump.age), decrypted in the backup image with the private key brought to the server:
bash dc.sh run --rm --no-deps -T --user 0 -v /root/age.key:/run/backup-key:ro --entrypoint age backup \
  --decrypt --identity /run/backup-key /backups/sentinel-<time>.dump.age \
  | bash dc.sh exec -T db pg_restore -U sentinel -d sentinel_restore --no-owner
bash dc.sh exec -T db psql -U sentinel -d postgres -c "alter database sentinel rename to sentinel_before_restore" \
                                                  -c "alter database sentinel_restore rename to sentinel"
bash dc.sh up -d && bash dc.sh ps
```

Then: run the smoke tests (E-01); run `bash dc.sh manage verify_audit_chain`, which must report the restored chain
intact; the custodian deletes the private key from the server; tell users that data after the backup time is lost and
which flows to re-run; record the incident. The restored chain's latest seal hash is older than the one last recorded
outside the platform, because seals made after the backup are lost with the data: record the new hash with a note of
the restore. Drop `sentinel_before_restore` only when all is well (it is kept for analysis until then).

Expected duration: measured at the rehearsal.

# Business continuity and disaster recovery

## Scenarios

| Scenario | Effect | How it is detected | Target |
|:-------------------|:------------------------------|:---------------------------------------|:-------------------------|
| VM loss | Total outage | Uptime probe; NITDA infrastructure alarms | RTO 4 hours, RPO 24 hours if the dump is copied off the VM as soon as it is written (about 26 hours with a copy at 03:30 UTC) |
| Database corruption | Outage or wrong data | `/api/v1/system/health/` returns 503; database errors in the API log | RTO 4 hours, RPO 24 hours |
| Service outage: the BeeSoft Social API, or a provider behind it (news, or one social platform) | Degraded: no or partial new data | The status entry `beesoft_social_api` and the service's liveness check; flows ending with no data; errors with the service's error code in the worker log | Service stays available; data gap recovered by re-running flows; an outage of the service itself is restored by BeeSoft within the P2 target (A-08 section 4.5) |
| AI capability degraded (provider outage or model retired) | Degraded: no AI results | AI steps fail with the service's error code in the worker log (for example `upstream_error`, reason `model_unavailable`); the status entry shows the AI capability degraded | Workaround or configuration change within the P2 target |
| Key compromise | Security incident | Unusual use of the client key in the BeeSoft Social API's metadata log (BeeSoft) or of the email key in the email provider's sending log; audit trail; NITDA security | Contained within the P1 target |
| Ransomware or host compromise | Total outage and security incident | NITDA security tools; encrypted files; failing services | Rebuild on a clean VM; RTO 4 hours from release of the clean VM |

Every scenario is logged as an incident (see *Incident management*). Security scenarios are notified to NITDA within 24
hours.

## VM loss

**Trigger.** The VM or its disk is lost or unusable and cannot be repaired within the RTO.

| Step | Who | Target time from declaration |
|:-----------------------------------------------------------------|:------------------|:----------|
| 1. Declare P1; inform NITDA ITD, the Product Owner and the Desk Officer | BeeSoft / NITDA ITD | 0:15 |
| 2. Replacement VM ready (same prerequisites as the original; same hostname; DNS updated if its address changes) | NITDA ITD | 1:00 |
| 3. First install of the last release (from the deployment record) with `bash deploy/deploy.sh production`, which also sends the client key, the email keys and the model alias pins from `.env.production`. New secrets are generated; the new administrator password is not used after the restore. | BeeSoft | 2:00 (to be confirmed at the rehearsal) |
| 4. Put the escrowed `FIELD_ENCRYPTION_KEY` into `/opt/sentinel/state/sentinel.env` | Custodian, with BeeSoft | 2:15 |
| 5. Copy the newest backup from NITDA's backup storage into `/opt/sentinel/backups/`; restore it (*Full restore*); the custodian supplies the private key for the decryption step | BeeSoft, custodian | 2:45 |
| 6. Re-apply the production settings recorded in the last deployment record (retention, proxy count, sizes; the backup recipient comes from `production.env` and the model alias pins from `.env.production` at step 3); `bash update.sh` | BeeSoft | 3:30 |
| 7. The custodian deletes the private key from the VM; smoke tests (E-01); a backup now; tell users | Custodian, BeeSoft, NITDA administrator | 4:00 |

Notes:

- Users sign in with their existing passwords and two-step codes (when the escrowed key was restored). The new Django
  secret key means everyone signs in again.
- `state/admin-credentials.txt` on the new VM holds the password generated at install, which the restore replaced.
  Leave the file in place (see *Operational cautions*).
- Scheduled flows missed during the outage are not replayed; operators re-run the ones that matter.

## Database corruption

**Trigger.** Database errors, wrong or missing data, a failed restore test of a recent dump, or a host crash during
writes.

1. Stop writes: `bash dc.sh stop api worker gateway` (P1 outage).
2. Keep the damaged database for analysis (the restore procedure renames it `sentinel_before_restore`).
3. Restore the newest good dump (*Full restore*). If it is also bad, the one before.
4. Check, re-run the flows of the lost period as needed, record the gap in the incident record, and find the cause
   (disk, memory, host crash).

If only a small part is damaged, restoring into a scratch database and copying rows back may avoid losing a day. That
is decided case by case with NITDA ITD.

## Service outage (degraded mode)

News, social data and AI come through the BeeSoft Social API (BeeSoft's service, C-08 P0), and through it from the
providers behind it (C-08, P1 to P4). The flows are built to continue when a source fails: the step writes the failure
to the worker's log, with the service's error code and request ID (which BeeSoft can trace in the service's log), and
the flow goes on with what it has. A run that collects nothing still ends "completed", with no error on the session
page (verified locally with the service stopped, 2 December 2026). The checks and steps are in D-07, runbook R-08.

| What is unavailable | What the platform does | What operators do |
|:--------------------|:------------------------------------------------|:------------------------------------------|
| The BeeSoft Social API itself (down or unreachable, or the client key missing or refused) | A call that cannot reach the service is retried twice (after 5 s, then 10 s); then every step that needs the service fails, and flows end "completed" with no new data. Without a client key, flows fail at their first step. The status entry shows `unavailable`, `unhealthy` (key refused) or `unconfigured`. | NITDA ITD checks reachability from the API container and logs a P2 ticket with BeeSoft (A-08); BeeSoft restores the service on its server. Pause schedules if the outage is long; re-run flows when it is back |
| The news provider behind the service (C-08 P3) | Autonomous flows log the news-ingestion error and continue with no articles (and so few or no discovered signals). Directed flows (analyst keywords) are not affected. | Run directed flows; re-run autonomous flows when news returns |
| One social platform (X or Instagram) through the social data provider behind the service (C-08 P2) | The social-listening step logs the failure for that platform and continues with the other platform's posts | Tell analysts their sessions are partial; re-run the affected flows later. What can be collected later depends on the provider's search window. |
| The social data provider entirely | Flows complete with no posts | Pause schedules if the outage is long; re-run flows later |
| The production client's limits in the service used up (error code `rate_limited`, reason `client_quota` or `daily_quota`) | A `client_quota` refusal that asks for a wait of 30 s or less is retried twice (after 5 s, then 10 s, or the longer wait asked); otherwise flows complete with partial or no data until the limit allows again (daily quotas start again each UTC day) | Lower the load (fewer keywords per flow, fewer schedules at the same time) or ask BeeSoft to review the client's limits (D-07 R-08) |
| A problem with BeeSoft's account at a provider (credit used up, plan limit) | The service answers with an upstream error for that capability; flows complete with no data from it | BeeSoft, as account holder, restores the account |
| Resend (email) | Alerts are still created and shown on the Alerts page; their emails fail and are not re-sent | Analysts watch the Alerts page during the outage |

The platform itself stays available, so an outage of the service or of a provider behind it counts as degraded service
(P2 or P3), not downtime. The BeeSoft Social API is BeeSoft's service: its outages, its limits for the production client
and BeeSoft's provider accounts count toward the service levels; only an outage of a provider behind it may be
excluded, which BeeSoft shows from the service's logs (A-08 section 4.5). The status endpoint
(`/api/v1/system/status/`) shows one entry for the service, `beesoft_social_api`, from one request to the service's own
status, which calls no provider: whether it is configured and reachable, each capability's state and the service's
version.

## AI capability degraded or model retired

AI runs through the BeeSoft Social API's AI capability, which passes the platform's prompts and response schemas to the
AI provider behind it (C-08 P1). BeeSoft operates the service and holds the AI provider account, so BeeSoft's support
deals with both (A-08); the checks and steps are in D-07, runbooks R-08 and R-09.

**Outage.** When the AI capability is degraded (the provider fails, or answers too slowly: the service ends an AI
request after 300 s, and the platform waits 330 s), the AI steps fail for the affected signals and log the error; the
flow continues. Posts are still collected. Keyword-watchlist alerts are still raised (they do not use the AI). Signal
discovery in autonomous flows falls back to keywords taken from the news titles. Sentiment, emotion, AI content flags
and narratives are missing for the sessions run during the outage; they are not filled in later. Operators re-run the
flows they need when the service returns. The status entry `beesoft_social_api` shows the AI capability's state.

**Model retired.** The AI provider retires models. The platform names a model only by the service's alias (`bsa-ai-1`,
the default for every client; B-05 names the model behind each alias). Aliases are immutable: an alias never points to
another model, and a new model gets a new alias. When the model behind an alias is no longer available, the AI steps
fail (error code `upstream_error`, reason `model_unavailable`); an alias the service does not offer is refused
(`invalid_request`, reason `unknown_model`). BeeSoft, as holder of the AI provider account, checks the provider's
deprecation notices every month so that a successor is evaluated under a new alias before a retirement date. The last
case: on 1 December 2026 the AI provider shut down the model the platform had used until 22 November 2026; on
22 November 2026 BeeSoft had changed the default to its successor, after evaluating both (results in
`compliance/evidence/ai-eval/`), so that the change was a decision and not a side effect. That successor is alias
`bsa-ai-1`, evaluated again through the service on 2 December 2026, with the same label as before for every seed post.
The alias in use is set by `SENTINEL_AI_MODEL` (empty: the production client's default in the service) and, per task
if needed, `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL` and `SENTINEL_AI_NARRATIVE_MODEL`; the
production client's default alias is BeeSoft's setting in the service. Procedure for any later change:

1. The alias settings at go-live are those decided in B-05 AI Governance and are written in the deployment record
   (E-01).
2. Before any change of alias (in the platform, or of the production client's default in the service) or of a prompt,
   BeeSoft evaluates the candidate through the service with the evaluation harness
   (`python manage.py evaluate_ai --model <candidate alias> --repeat 2 --baseline <previous results.json>`) and submits
   the result (E-05; B-05). The evaluation sets are synthetic.
3. The change goes through E-05: a normal change, or an emergency change when the model has already stopped working. A
   change of alias is a model change: notified in advance (C-08 section 6.1) and logged (C-02).
4. In the platform: set the pin in `.env.production` and run `bash deploy/deploy.sh production --keys` (a release that
   also sends the settings; the pins are among the keys file's names, so an edit in `sentinel.env` alone would be
   overwritten). A change of the production client's default alias is made by BeeSoft in the service.

Moving the AI capability to another provider behind the service is a change of which provider serves a capability:
it needs advance notice (C-08 section 6.1) and a C-02 entry.

## Key compromise

Any suspected exposure of a key or a password is a security incident: NITDA is told within 24 hours, and NITDA's DPO
decides whether it is a personal-data breach.

| What was exposed | Risk | Containment and recovery |
|:-------------------------|:------------------------------|:----------------------------------------------------------|
| The BeeSoft Social API client key | Use of the production client's capabilities and quotas, counted in NITDA's monthly usage statement (A-06); searches made in NITDA's name | BeeSoft revokes the client's key in the service, which refuses it from then on, and issues the client's key with its kit straight into `.env.production`; BeeSoft runs `bash deploy/deploy.sh production --keys`; BeeSoft checks the service's metadata log for the client's use. The platform holds no provider key: BeeSoft's provider keys stay in the service on BeeSoft's server (C-08) |
| The Resend key | Emails sent in NITDA's name | NITDA's account owner revokes the key in Resend and creates another; BeeSoft puts it in `.env.production` and runs `bash deploy/deploy.sh production --keys`; Resend's sending log is checked |
| `DJANGO_SECRET_KEY` (signs the sign-in tokens) | Forged sign-in tokens | Replace it in `sentinel.env` and run `bash update.sh`: everyone is signed out; review the audit trail |
| `FIELD_ENCRYPTION_KEY`, together with a copy of the database | Two-step secrets readable | Set a new key, then reset two-step sign-in for every enrolled user (`bash dc.sh manage reset_mfa --email <address>`); users enrol again. Old secrets cannot be read with the new key, so the resets are required. New escrow copy to the custodian. |
| The database password | Database access for someone already on the host | Treat as host compromise (below); change the role's password in PostgreSQL with `psql`'s `\password` command and in `sentinel.env` together, then `bash update.sh` |
| The backup private key | Backups readable by whoever also has the files | New key pair; new public key in `SENTINEL_BACKUP_AGE_RECIPIENT`; a backup now. Older dumps stay readable with the old key: NITDA decides when to delete them, weighing recovery needs. |
| A user's password or authenticator | Access with that user's rights | Deactivate the account in the console (access stops at once: tokens of deactivated users are refused); reset two-step sign-in; set a new password (`bash dc.sh manage changepassword <email>`); review the audit trail filtered on that user |
| An administrator account | Changes to users, roles, settings visible in the console | As for a user, and review user and role changes in the audit trail since the suspected time |
| The deployer's SSH key or workstation | Root access to the VM; the client key and the email key in `.env.production` | NITDA ITD removes the SSH key from the VM and reviews the VM's access logs; the client key and the email key in `.env.production` are handled as in the first two rows |

## Ransomware or host compromise

1. **Isolate.** NITDA's network team isolates the VM. It is not powered off before NITDA security decides (memory
   evidence).
2. **Notify.** P1 and security incident: NITDA within 24 hours (in practice at once); NITDA's DPO assesses the
   personal-data breach (the 72-hour NDPC notification is NITDA's).
3. **Never restore onto the compromised VM.** Build a new VM from a clean NITDA template; deploy the release from the
   NITDA repository (D-08), checking that the commits match the last deployment record.
4. **Restore** the newest backup from NITDA's backup storage that is older than the compromise. The dumps on the VM are
   encrypted to an offline key, so an attacker on the VM cannot read them, but can delete them; that is why the
   storage copies must be versioned or write-once (prerequisite 9). With 14 days' retention, a compromise found more
   than 14 days after it began leaves no clean backup; NITDA weighs this when it sets the retention (A-09).
5. **New secrets.** The new install generates a new Django secret key and database password. If the attacker could read
   `sentinel.env`, also set a new `FIELD_ENCRYPTION_KEY` (all users re-enrol two-step sign-in), handle the client key
   and the email key as in *Key compromise*, issue new SSH keys, and ask every user to set a new password.
6. **After.** NITDA security's forensic report; lessons; C-02 entries for any resulting change.

RTO: 4 hours from the moment NITDA security releases a clean VM. RPO: the last backup taken before the compromise.

# Monitoring

## What the platform provides

Implemented:

| Check | What it tells | Access |
|:----------------------------|:--------------------------------------------------------|:--------------------|
| Container health checks (every service; table under *What runs*) | Each service is up and answering. `bash dc.sh ps` shows them. | Server (root) |
| `GET /health/` | The API process answers. It does not query the database. | Public, no sign-in |
| `GET /api/v1/system/health/` | The database answers: 200 "healthy", or 503 "unhealthy". The best target for an uptime probe. | Public, no sign-in |
| `GET /api/v1/system/status/` | Database (with latency), cache, task queue (pending tasks, active workers), and one entry for the BeeSoft Social API, `beesoft_social_api`: `unconfigured`, `unhealthy` (key refused), `unavailable` (not reachable), `healthy` or `degraded`, with each capability's state and the service's version, from one request to the service's own status (no provider is called) | Administrators |
| `GET /api/v1/system/status/detailed/` | The above, plus Python, Django and platform versions, debug flag, host uptime | Administrators |
| `GET /api/v1/system/metrics/` | CPU, memory, disk (as seen from the API container), database size and connections | Administrators |
| Backup freshness | The backup service's health (unhealthy after 26 hours); `ls -lt /opt/sentinel/backups`; `restore-tests.log` | Server |
| Audit trail | Every sign-in step, every change, every export and download; Audit Log page with filters (actor, action, outcome, target, dates) and CSV export | Administrators |
| Audit-trail hash chain | `bash dc.sh manage verify_audit_chain` recomputes every seal and reports any event changed, removed or inserted after sealing (events removed by the retention purge are reported as purged); it exits with an error and "AUDIT CHAIN BROKEN" when the chain fails, and prints the latest seal hash | Server (root) |
| Flows | Status and step errors per flow on the Flows and Sessions pages | Operators, analysts |
| Logs | `bash dc.sh logs <service>`. The API access log has the client address, request line, status, size and duration in milliseconds; never headers or bodies. The worker's log has, for each failed call to the BeeSoft Social API, the service's error code and reason and the request ID, never a provider's name. | Server |
| The BeeSoft Social API (BeeSoft's service; once deployed) | `https://social-api.beesoft.com.ng/healthz` answers publicly, without a key, and calls no provider (liveness only); on BeeSoft's server the container's health check probes it every 30 s | Public; BeeSoft (server) |

Limits to know:

- **The console's System page is not a monitoring tool today.** It shows fixed sample values to every role and does
  not read the status endpoints (defect KD-03 in C-01 Monthly Progress Report No. 1, to be fixed before UAT). Until it
  is fixed, use the endpoints above. On the server, the status can also be read without a sign-in token:
  `bash dc.sh manage shell -c "from system.services import ServiceHealthService as S; print(S.get_all_service_status())"`.
- Docker marks a container unhealthy but does not restart it for that reason. It restarts containers that exit. An
  unhealthy container therefore needs an alert (below).
- Unauthenticated calls, including health checks, are limited to 30 per minute per client address. Keep any probe or
  load-balancer health check from one address at one call every 10 seconds or slower.

## First-line checks (NITDA ITD)

NITDA ITD runs first-line operations (A-08). When the probe or a user reports a problem, on the server as root:

1. `cd /opt/sentinel/backend/deploy && bash dc.sh ps`: which service is not running or not healthy.
2. `bash dc.sh logs --tail 200 <service>`: the last lines of its log.
3. `bash dc.sh restart <service>` for a service that is stuck; then `bash dc.sh ps` again.
4. Backup freshness: `ls -lt /opt/sentinel/backups | head`.
5. If the problem stays, log a ticket with the priority and call BeeSoft (A-08); a P1 by telephone. For flows that
   complete with no data, or the BeeSoft Social API shown other than `healthy`, D-07 runbook R-08 gives the checks
   (the client key, reachability from the API container, the error code and request ID in the worker's log).

`deploy/README.md` (*Troubleshooting*) lists the known symptoms: a release stopped at "migrate failed", a 502 from the
site, flows that complete with no data (the BeeSoft Social API unreachable, its client key missing or refused, or a
daily limit used up), AI steps failing because a model alias is not offered, a flow left "running".

## Proposed additions at go-live

These are not in the kit. They are proposed for NITDA's agreement, and set up by NITDA ITD with BeeSoft's help.

1. **External uptime probe** (tool and location chosen by ITD): every minute, `GET https://<production hostname>/login`
   (the console) and `GET https://<production hostname>/api/v1/system/health/` (the API and its database): the availability measure
   (see *Availability*). `/health/` shows only that the API process answers, so it is not used for availability. Alert
   after two failures in a row. The probe also warns 30 and 14 days before the certificate expires. Its history is the
   source of the availability figure.
2. **Host checks in NITDA's monitoring**: disk use of `/` and Docker's data directory (warning 70%, critical
   85%), memory, CPU, Docker running, any container unhealthy for more than 5 minutes, clock synchronised, age of the
   newest backup on NITDA's storage (alert above 26 hours).
3. **Log forwarding** to NITDA's log platform or SIEM, if NITDA has one, so that logs are kept beyond Docker's size
   limit. This changes the logging configuration and goes through C-02.
4. **Security monitoring** by NITDA's security operations, fed by the host logs and, on request, the audit trail
   export.
5. **The BeeSoft Social API**: its status entry `beesoft_social_api` (administrator token) or its public liveness check
   every 5 minutes; alert when the entry is not `healthy` or the liveness check fails twice in a row (D-07 section
   5.13). Which tool watches the public liveness check on BeeSoft's side is BeeSoft's decision.

## Thresholds and routing

| Signal | Warning | Critical | Goes to | Priority |
|:------------------------------|:--------------|:--------------|:------------------------------|:---------|
| Uptime probe fails | 2 checks | 5 minutes | BeeSoft on-call; NITDA ITD on-duty | P1 |
| A container unhealthy | 5 minutes | 15 minutes | BeeSoft | P1 for edge, gateway, api, db; P2 otherwise |
| Newest backup older than 26 hours | — | Yes | BeeSoft; custodian | P2 |
| Audit chain reported broken | — | Yes | NITDA security; Desk Officer; BeeSoft | P1 (security incident) |
| Disk use | 70% | 85% | NITDA ITD; BeeSoft | P3; P2 at critical |
| Certificate expiry (`files` mode) | 30 days | 14 days | NITDA ITD | P3; P2 at critical |
| Flow failures, or flows ending with no data | more than 20% of a day's flows | all flows | BeeSoft | P3; P2 at critical |
| The BeeSoft Social API not `healthy`, or the production client refused for its limits (`rate_limited` in the worker's log) | Status entry not `healthy` | Liveness check failing twice in a row; flows refused for the limits | BeeSoft; NITDA ITD on-duty | P2 (A-08 section 4.5) |
| Failed or refused sign-ins | Set with NITDA security | Set with NITDA security | Platform administrators; NITDA security | Review |

## Audit-trail review

Weekly, by a NITDA platform administrator (by BeeSoft and the administrator together during hypercare). In the Audit
Log page, filter and look at:

- outcome "failure" and "denied" (failed sign-ins, refused actions);
- sign-ins at unusual hours or from unusual addresses;
- two-step resets (`user.reset_mfa`) and enrolments;
- changes to users and roles;
- exports and downloads (who took which data);
- data-protection actions (`data.erase_author`, `data.retention_purge`).

The reviewer records the date, the period covered and anything followed up. Events are kept 400 days; the database
refuses changes to them and deletion of rows younger than 365 days.

Monthly, the chain of seals is verified: `bash dc.sh manage verify_audit_chain` (add `--seal` to seal the pending
events, those older than a minute, first). The latest seal hash it prints is written in the monthly service report,
outside the platform, so that even a rewrite of the whole chain would be detected at the next check. A broken chain is
handled under *Broken audit chain* in *Incident management*.

# Incident management

## Kinds of incident

| Kind | Meaning |
|:---------------------|:------------------------------------------------------------------------------|
| Service incident | An unplanned interruption or degradation of the platform |
| Security incident | An actual or suspected breach of confidentiality, integrity or availability: unauthorised access, malware, exposed keys, data leaks |
| Supply-chain incident | A compromise of, or a critical vulnerability in, a component or provider the platform depends on, including the BeeSoft Social API and the providers behind it (the SBOM lists the components) |
| Personal-data breach | A security incident that affects personal data (NDPA 2023 s.40) |

## Process

Detect → log (ID, time, reporter, description) → set the priority (P1-P3) → notify → contain → recover → close →
review.

## Notification

| Event | Who notifies | Whom | When |
|:-------------------------------------|:--------------|:------------------------------------|:-----------------------------|
| Security or supply-chain incident affecting the solution, including the BeeSoft Social API and BeeSoft's server that runs it | BeeSoft | Desk Officer, Product Owner, NITDA's security contact | Within 24 hours of BeeSoft becoming aware (checklist Section 1, rule 7), in practice as soon as it is confirmed |
| Personal-data breach likely to put individuals' rights at risk | NITDA, as controller, with BeeSoft's facts | Nigeria Data Protection Commission (NDPC) | Within 72 hours of NITDA becoming aware (NDPA 2023 s.40) |
| High risk to the people concerned | NITDA | The people concerned, or a public communication | "Immediately" (NDPA s.40); NITDA's decision |
| P1 service incident | BeeSoft | NITDA ITD on-duty officer, Product Owner | Within 30 minutes of detection (proposed) |
| Outage of the BeeSoft Social API, or of a provider behind it, affecting flows | BeeSoft | Analysts (users) | Same day |

BeeSoft acts as NITDA's processor, for the platform's support and for the BeeSoft Social API (C-02 CL-44). The NDPA
sets no deadline for a processor to tell its controller; the checklist's 24
hours is BeeSoft's outer limit, so that NITDA keeps most of its 72 hours. Information can be given in stages. NITDA
records every breach (NDPA s.40); BeeSoft keeps its own incident log.

First notice (fields): time detected; who detected it; what happened; systems and data affected; categories and rough
numbers of people and records; likely consequences; measures taken and planned; contact; time of the next update.

## Broken audit chain

When `verify_audit_chain` reports "AUDIT CHAIN BROKEN", audit events were changed, removed or inserted after they
were sealed, or the chain itself was altered. The application cannot change or delete audit events, and the database
refuses updates (other than detaching a deleted user's account), early deletions and truncation. A broken chain therefore points to direct, privileged access to the
database or the host (for example, the triggers switched off, or events inserted with a back-dated time).

1. Treat it as a P1 security incident: NITDA is told within 24 hours (in practice at once); NITDA security leads.
2. Keep the evidence: save the command's full output; take a database dump now
   (`bash dc.sh exec backup sentinel-backup now`); ask NITDA ITD to hold the older copies on the backup storage until
   the investigation ends (the VM keeps only 14 days).
3. Find what changed: the output names the first broken seal and the time range of its events; restore backups from
   before and after that range into a scratch database and compare the events.
4. Treat the host as compromised until shown otherwise (*Ransomware or host compromise*).
5. Record the outcome, the new latest seal hash, and any change that follows (C-02).

## Review

P1 incidents and every security incident get a written review within 5 working days (proposed): timeline, cause,
what worked, what changes (through E-05, recorded in C-02).

## Supply chain

Each release has CycloneDX SBOMs for its six images. BeeSoft scans them and the dependency locks at every release and
monthly (pip-audit, npm audit, Grype), and follows the security advisories of the main components (Django, Django REST
framework, Next.js, Node.js, Python, PostgreSQL, Caddy). The same scan script also covers the BeeSoft Social API's
repository and image (counts in C-03; its raw results stay with BeeSoft, available on request). Patches follow A-08
(section 7.1): monthly maintenance releases; out of cycle, from the day a fix is available, critical vulnerabilities within 72 hours (proposed) and high
within 14 days (proposed). A critical vulnerability in a component in production is a supply-chain incident: NITDA is
told within 24 hours, and the fix goes out within the patch times above: by the emergency route (E-05) if the
vulnerability is under active attack (A-08 section 4.6), otherwise as an out-of-cycle standard change. On 22 November 2026 the first dependency
scans found advisories against Django, Django REST framework and the console's packages; they were fixed the same day
by upgrades (C-03 Secure Development Evidence).

# Support agreement and service levels

The checklist's targets are 99.5% availability; P1 4 hours, P2 24 hours, P3 5 working days. A-08 sets the full support
model: ownership, support tiers (NITDA ITD runs the first line; BeeSoft the second and third), hours and channels,
response targets, clock rules, exclusions, warranty, service credits and budget. This section summarises what
operations need; where it and A-08 differ, A-08 (and the signed support agreement) governs.

## Availability

As A-08 (section 4.1) proposes:

- **Available**: the console sign-in page and the health endpoint answer correctly at the front door of production,
  checked by an external probe every minute (proposed). The health endpoint probed is
  `/api/v1/system/health/`, which checks the database (`/health/` shows only that the API process answers; see
  *Proposed additions at go-live*). Downtime starts at the first of two failed probes in a row and ends at the first
  successful probe.
- **Formula**: availability = (minutes in the month - excluded minutes - downtime minutes) ÷ (minutes in the month -
  excluded minutes) × 100.
- **Allowance**: 99.5% allows 216 minutes (3 hours 36 minutes) of downtime in a 30-day month and 223 minutes in a
  31-day month.
- **Exclusions** (A-08, section 4.5): third-party services (the providers behind the BeeSoft Social API, C-08, P1 to
  P4; Resend; the platforms' APIs); a social platform withdrawing access; NITDA's infrastructure (VMs, storage,
  network, DNS, firewall, load balancer, TLS certificates NITDA supplies, power, backup storage); planned maintenance
  notified 5 working days ahead (proposed); changes made outside change control by others; users' devices and internet
  access; force majeure. The BeeSoft Social API itself is BeeSoft's service, not a third party: its outages, its limits
  for the production client and BeeSoft's provider accounts are not excluded (proposed in A-08). During an outage of the
  service or of a provider behind it the console, the stored data and the reports stay available, and failed flows can
  be run again.

## Priorities

NITDA sets the priority when it logs the ticket; the parties may change it by agreement. The targets are resolution
targets (service restored, by a fix or by a workaround that removes the business impact), as A-08 proposes; response
targets are P1 30 minutes, P2 2 hours and P3 1 working day (proposed in A-08). The clock starts when the ticket is
logged or a monitoring alert is raised, whichever is earlier; P1 and P2 run 24 hours a day (proposed); P3 runs in
working days.

| Priority | Definition (A-08) | Examples on this platform | Resolution target |
|:----------|:------------------------------|:----------------------------------------------------|:----------|
| P1 Critical | The platform is down or unusable for all users; or a security incident or personal-data breach is confirmed or suspected; or data is being lost or corrupted | Console or API not answering at the front door; no user can sign in; database down or corrupt; the audit trail stops recording or its chain is reported broken; unauthorised access to accounts or data; a defect sends personal data to the wrong recipient | 4 hours |
| P2 High | A major function fails or is badly degraded for many users, with no acceptable workaround | Flows fail at the same step for every session, for example because the BeeSoft Social API is down or refuses the production client; scheduled flows do not start; alerts are not created or alert emails are not sent; reports or exports fail; the nightly backup fails or a restore test fails; administrators cannot complete two-step sign-in; response times well above the SRS targets | 24 hours |
| P3 Medium or low | A function fails for some users or cases and a workaround exists, or the issue is cosmetic | One report format wrong; a chart mislabelled; a filter misbehaving; one user's problem, such as a lost authenticator; a documentation error | 5 working days |

Requests for new features or changed behaviour are change requests (E-05), not incidents. Every P1 gets a root-cause
report within 5 working days (proposed in A-08).

## Reporting

BeeSoft sends a monthly service report to the Product Owner and the Desk Officer early in the following month, on a day
set in the support agreement (contents in A-08, section 8): availability with the downtime log and exclusions claimed;
incidents against the targets; changes and releases with their SBOMs; security patches and scan results; backups,
restore tests and the audit-chain verification with the latest seal hash; the AI alias in use and its build, and drift
results; use and cost of the data and AI services, from BeeSoft's monthly usage statement for the production client
key, and of email; any outage of the BeeSoft Social API, and any provider outage behind it claimed as an exclusion;
capacity; data-protection counts. A service review meeting is held every quarter. During hypercare a status
report also goes out weekly (E-03).

## Funding

The checklist asks the Desk Officer to confirm that the Product Owner has funded support. The owner, the recurrent
budget and the support term are NITDA decisions recorded under A-08.

# Capacity and scaling

## Container sizes

Every Sentinel container has a memory cap (no swap beyond it, except a little for the worker) and a CPU cap.
The defaults suit staging, a server shared with another system. Production raises them in `sentinel.env`. The proposed
values follow the kit's own guidance for a 4 vCPU, 8 GB VM; D-03 confirms or corrects them.

| Service | Settings | Default (staging) | Proposed (production) |
|:----------|:----------------------------------------------|:----------------------|:----------------------|
| db | `SENTINEL_DB_MEMORY`, `SENTINEL_DB_CPUS` | 512 MB, 1.0 CPU | 2 GB, 1.5 CPUs |
| api | `SENTINEL_API_MEMORY`, `SENTINEL_API_CPUS` | 768 MB, 1.0 CPU | 2 GB, 2.0 CPUs |
| worker | `SENTINEL_WORKER_MEMORY`, `SENTINEL_WORKER_MEMORY_SWAP`, `SENTINEL_WORKER_CPUS` | 1 GB (1.5 GB with swap), 1.0 CPU | 2 GB (2.5 GB with swap), 1.0 CPU |
| web | `SENTINEL_WEB_MEMORY`, `SENTINEL_WEB_CPUS` | 384 MB, 0.5 CPU | unchanged unless D-03 shows a need |
| gateway, backup, edge, migrate | fixed in the compose files | 128 MB / 256 MB / 256 MB / 768 MB; 0.5 / 0.5 / 0.5 / 1.0 CPU | unchanged |

`SENTINEL_WORKER_MEMORY_SWAP` is the worker's memory plus swap: when `SENTINEL_WORKER_MEMORY` is raised, raise it above
the new value, or the worker does not start.

## Web requests

gunicorn runs `SENTINEL_WEB_CONCURRENCY` processes (default 2; proposed 4) with `SENTINEL_WEB_THREADS` threads each
(default 4), so up to 16 requests at once with the proposed values. `SENTINEL_REQUEST_TIMEOUT` (180 seconds) bounds a
request; PDF reports are generated inside the request.

## Flows

`Q_CLUSTER_WORKERS` (default 2) is the number of flows that can run at once; alert emails share these workers. Other
flows wait in the database queue. A flow running longer than `Q_CLUSTER_TIMEOUT` (3600 seconds) is stopped;
`Q_CLUSTER_RETRY` (4200) must stay above it. There is exactly one worker container. Raising the number of workers
raises memory use and the number of parallel calls to the BeeSoft Social API.

## Data growth

The database grows with the posts and articles collected. The retention purge bounds it once the DPO sets
`DATA_RETENTION_DAYS`. B-02 (section 6.2) estimates roughly 50 GB at the planning figure of 100,000 posts a day kept
180 days; D-03 replaces the estimate with measurements. Watch the database size (metrics endpoint) and the backup
size: 14 dumps stay on the VM. As the database grows, the VM can keep fewer dumps (`SENTINEL_BACKUP_KEEP_DAYS`) while
NITDA's storage keeps the agreed period, or the disk is enlarged.

## Service limits

News, social data and AI come through the BeeSoft Social API, whose limits for the production client are BeeSoft's
settings in the service (C-08). As configured in the service's kit on 2 December 2026 (not yet deployed):

- Rate limits per hour: news 240, social 1,200 and AI 1,200 requests; daily quotas, per UTC day: 12,000 requests and
  120 million characters of AI prompts (each prompt with its response schema). News and social calls count one request
  per provider page; each of the platform's calls uses one. Over a limit the service refuses the call (HTTP 429,
  `rate_limited`) and the flow gets no data from it, after two retries when the service asks for a wait of 30 s or less
  (reason `client_quota`). The limits are kept in the service's memory and start again at zero when it restarts.
- Time budgets per request: news 45 s, social 35 s, AI 300 s; past its budget a request ends with an error. The
  platform waits 30 s longer (75 s for news and social, 330 s for AI).
- One instance with one worker serves staging and production; it runs at most 4 AI generations at a time for all its
  clients together (a request that finds every slot taken gets `busy`, which the platform retries twice), takes at most
  16 requests in flight from one client and 40 from all clients together (`busy`, also retried), and refuses a request body that takes longer than
  30 s to arrive.
- The providers' own limits behind the service are BeeSoft's concern, as account holder (C-08). BeeSoft bills their use
  monthly, with a usage statement per client key (A-06).
- Resend: 10 requests per second per team; the free plan allows 100 emails a day (paid plans have no daily limit).

## Scaling path

The platform scales up on one VM: a bigger VM and higher caps. Spreading it over several machines (a separate database
server, more API instances) is a design change (B-01, C-02).

## Capacity triggers

Reported monthly in the service report and reviewed every quarter (A-08). Action is needed when: CPU above 70% for an
hour or more; memory near a cap or containers killed for memory; disk above 70%; flows waiting more than 30 minutes
(proposed) in the queue; API response times above the D-03 targets; flows often refused for the production client's
limits in the BeeSoft Social API.

# Operational calendar

| When | Task | Owner | Evidence |
|:----------|:---------------------------------------------------------------|:----------------------|:--------------------|
| Daily | Service health: probe history, `bash dc.sh ps` | BeeSoft in hypercare, then NITDA ITD | Probe history |
| Daily | Last night's encrypted backup exists and reached NITDA storage | NITDA ITD | Storage listing |
| Daily | Failed or stuck flows and step errors | Operator lead | Flows page |
| Daily | New alerts reviewed (acknowledge, resolve, dismiss) | Analysts | Alerts page |
| Weekly | Audit-trail review | NITDA platform administrator | Review record |
| Weekly | Disk, memory, CPU and database-size trend | NITDA ITD, BeeSoft | Metrics |
| Weekly | Errors from the BeeSoft Social API in the worker's log (outages, limits) | BeeSoft | Worker log |
| Weekly | Retention purges ran (02:30 and 03:00 UTC) | BeeSoft | Worker log; audit events |
| Weekly | Security advisories for the components in the SBOM | BeeSoft | Advisory log |
| Monthly | Restore test | The custodian with BeeSoft | `restore-tests.log` |
| Monthly | AI provider's model deprecation notices checked by BeeSoft, as holder of the AI provider account (C-08 P1); retirement dates in the risk log (A-08) | BeeSoft | Risk log |
| Monthly | AI drift run against the last accepted baseline, through the BeeSoft Social API, for the alias in use (B-05 section 9) | BeeSoft | `compliance/evidence/ai-eval/` |
| Monthly | Audit chain verified (`bash dc.sh manage verify_audit_chain`); latest seal hash written in the service report | BeeSoft, NITDA platform administrator | Service report |
| Monthly | Maintenance release (A-08, section 7.1): security updates of dependencies and base images (every build fetches the newest build of each pinned base image and applies the distributions' security updates; a newer release of Caddy, PostgreSQL, Python or Node.js is a change to its pin), then redeploy (E-05) | BeeSoft | Deployment record; SBOM |
| Monthly | Dependency and image scans (pip-audit, npm audit, Grype on the current SBOMs) | BeeSoft | `compliance/evidence/security/<date>/` |
| Monthly | Host operating-system patching | NITDA ITD | NITDA record |
| Monthly | Memory of the API container (`docker stats`, against its cap): the API's processes run until the next release, as workers are not recycled (CL-38); a steady climb is reported, and `SENTINEL_MAX_REQUESTS` can turn recycling back on | BeeSoft | Service report |
| Monthly | Use of the data and AI services against A-06, from BeeSoft's usage statement for the production client key | BeeSoft; Product Owner | Service report |
| Monthly | Service report | BeeSoft | Report |
| Quarterly | Access review: platform users and roles, administrators, SSH keys on the VM, members of NITDA's email account | Product Owner, NITDA ITD | Signed review |
| Quarterly | Provider and platform terms reviewed (B-04 Social Platform API Access Plan; C-08 Sub-contractor and Fourth-Party Provider Disclosure) | BeeSoft (the providers behind the BeeSoft Social API, as account holder); NITDA (email account, platform agreements) | Note to the Product Owner |
| Quarterly | Capacity review: disk, database size, memory and CPU against the caps | BeeSoft; NITDA ITD | Service review minutes |
| Quarterly | Service review meeting | Product Owner, NITDA ITD, Desk Officer, BeeSoft | Minutes |
| Quarterly | Desk exercise of one BC/DR scenario | BeeSoft, NITDA ITD | Minutes |
| Annually | VAPT re-test by a licensed testing organisation (E-05) | The Contractor or NITDA, as A-08 and Procurement decide, commissions it; BeeSoft supports and fixes | Report |
| Annually | SBOM refresh and resubmission to ITD (E-05; D-09) | BeeSoft | SBOMs and vulnerability summary |
| Annually | DPIA review (D-06) | NITDA DPO, with BeeSoft's inputs | Review record |
| Annually | Full DR exercise: restore onto a separate VM, smoke tests, RTO measured | BeeSoft, NITDA ITD | DR report |
| Annually | Review of this pack and of the support terms (A-08) | BeeSoft, Product Owner | Updated documents |
| Annually | Software class review (NITDA's testing framework reviews classes annually) | NITDA | Class record |
| On event | Release (E-05); model alias or prompt change (AI re-evaluation first); advance notice of a change to the BeeSoft Social API, such as a change of the provider behind a capability or of where the service runs (C-08 section 6.1); significant change (certification renewal); incident | as assigned | C-02; deployment record |

# Roles and contacts

| Role | Organisation | Name | Contact | Responsibility here |
|:------------------------------|:----------|:------------------|:------------------|:--------------------------------------------|
| Product Owner | NITDA ITD | Engr. Usman Badamasi | | Owns the service; approves changes and rollbacks of consequence; funds support |
| Desk Officer | NITDA ITD | Dr. Adamu Sani | | Single channel for submissions and incident notices |
| Infrastructure (VM, network, backup storage, monitoring) | NITDA ITD | | | Prerequisites; on-duty officer for P1 |
| Security operations | NITDA | | | Receives security notices; leads forensics |
| Data Protection Officer | NITDA | | | Breach assessment; NDPC notification; DPIA |
| Backup key custodian | NITDA | | | Backup private key; `FIELD_ENCRYPTION_KEY` escrow |
| Platform administrators | NITDA | | | Users and roles; audit-trail review |
| Email account owner | NITDA | | | NITDA's Resend account, its key and its sending domain |
| Project Manager | BeeSoft | Ahmad Abbati Bako | +2347031015096; ahmadabbati@beesoft.com.ng | Single BeeSoft contact; reports |
| Support desk and on-call | BeeSoft | | | Incidents; daily checks in hypercare |
| Technical lead | BeeSoft | | | Deployments, rollbacks, restores |
| BeeSoft Social API (service contact) | BeeSoft | | Through the support desk | Operates the service on BeeSoft's server; holds the accounts with the providers behind it (C-08, P1 to P4); issues and revokes client keys; sets the production client's limits and default alias; restores the service in an outage; monthly usage statement |
| Escalation | BeeSoft | | | Commercial and resourcing escalation |

Names and contacts left blank are supplied by their organisation before go-live (*Inputs needed*). Escalation on the
NITDA side follows the checklist: Desk Officer, then the Product Owner, then the Director, ITD. BeeSoft's side: support
engineer, technical lead, Project Manager, then BeeSoft's escalation contact.

# Operational cautions

Things the kit does that every operator must know:

- **Do not delete `state/admin-credentials.txt`.** The kit uses it to know that the administrator account exists.
  Without it, the next deployment sets a new password on that account. To reset the administrator's password on
  purpose, use `bash dc.sh admin-reset`.
- **Never change `FIELD_ENCRYPTION_KEY`** except under *Key compromise*: every two-step enrolment would become
  unreadable.
- **Changing `DJANGO_SECRET_KEY` signs everyone out.**
- **`seed_load_data` is for test stacks only.** It adds synthetic data that dashboards and reports would count.
- **No load tests or DAST scans against production in service**; they run on a release-candidate stack (E-05).
- **One deployment or chore at a time.** A lock refuses a second; it is freed when the first ends.
- **Base images are pinned to a release** (for example `caddy:2.11.9-alpine`, `postgres:16.16-alpine`). Each build
  fetches the newest build of that release and applies security updates; moving to a newer release is a change to
  the pin, made in a maintenance release (E-05).
- **A flow left "running"** after a worker restart or the timeout is ended from its session page (Terminate). The
  stale-flow clean-up ends every such flow at once, marking each flow still running 2 hours after it started (twice
  the worker's time limit) as failed:
  `bash dc.sh manage shell -c "from flows.engine.state import FlowStateManager as F; print(F.cleanup_stale_executions(2))"`.
  A flow that fails with an unexpected error is marked failed (defect KD-08 in C-01, fixed on 22 November 2026). The
  Flows page's "Stop Flow" only stops following the flow in the browser (defect KD-05): use Terminate on the session's
  page.
- **Enrichment stays off in production** until the DPO approves it (see *Prerequisites from NITDA*, item 11):
  `ENRICHMENT_ENABLED` stays off, and the BeeSoft Social API refuses scraping for every client key.
- **The client key, the email keys and the model alias pins are changed only in `.env.production`** on the deployer's
  workstation, followed by `bash deploy/deploy.sh production --keys`: that file is authoritative for their names, and an
  edit to them in `sentinel.env` is overwritten at the next upload.

# Inputs needed

**From NITDA ITD**

- The data centre of the production VM; its disk size (at least 100 GB proposed, to be confirmed from D-03 Performance
  and Load Test Report).
- Decision on root SSH access for the deploy account, or approval of the `sudo` change.
- The production hostname; the TLS mode; the user networks (NITDA network, VPN or internet).
- The outbound rule from the production VM to `social-api.beesoft.com.ng` (HTTPS) and to the email API; outbound
  access at deploy time, or a NITDA proxy or mirror.
- Backup storage: copy mechanism and time (as soon as each dump is written, proposed); retention (14 days proposed in
  A-09; the DPO decides); versioning or write-once; the recovery site and its zone; whether NITDA's file backup covers
  the state paths (not the settings file).
- The backup key custodian, and where the sealed private-key copies are kept.
- The monitoring system, the uptime probe (tool and location), the log platform if any, the security operations team
  and NITDA's security contact for incident notices.
- The rollback decision maker on the NITDA side.

**From NITDA (other owners)**

- The email account owner, the sender domain and the alert recipients.
- The platform administrator and email address.
- DPO decisions: retention period, enrichment, DPIA status, and production data in transit through Finland
  (D-06 R15).
- Procurement and Legal: the NITDA–BeeSoft processor agreement for the BeeSoft Social API.
- With BeeSoft: the model alias settings at go-live (B-05).
- The restore demonstration date and the ITSA&G witness.

**From A-08 (to be agreed there)**

- Who runs later releases: BeeSoft with ITD's approval, or ITD with BeeSoft's support.
- The probe interval (1 minute proposed) and the maintenance notice (5 working days proposed).
- Response targets (P1 30 minutes, P2 2 hours, P3 1 working day, proposed in A-08); the P1 and P2 clock (24 hours a
  day, proposed); the root-cause report (5 working days, proposed in A-08); the day of the monthly service report.
- Patch times (72 hours and 14 days, proposed).
- Who commissions the yearly VAPT: the Contractor or NITDA.
- Whether the BeeSoft Social API's outages, its limits for the production client and BeeSoft's provider accounts count
  toward the service levels, as proposed (A-08 section 4.5).

**From BeeSoft, or set at the rehearsal**

- The `sentinel-production` client key, issued at the production gate.
- Durations measured at the rehearsal: first install, update, rollback, full restore, restart interruption, VM rebuild.
- Agreement of the proposed release window (a weekday after 18:00 WAT) and restore-test day (first Tuesday of the
  month).
- Agreement of the proposed P1 notification time (30 minutes), flow queue wait (30 minutes), incident review period
  (5 working days) and worker swap limit (2.5 GB); the failed sign-in thresholds, set with NITDA security.
- Agreement of the monthly AI drift run (B-05 section 9).
- The names and contacts left blank in *Roles and contacts*: NITDA's for its rows; BeeSoft's support desk and on-call
  rota (with the P1 telephone number), technical lead and escalation contact.
