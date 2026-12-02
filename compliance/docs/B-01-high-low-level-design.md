---
ref: B-01
title: High-Level and Low-Level Design
item: High-level and low-level design (C4 diagrams, data flows, integration map, technology stack mapped to the ATSC, API specification)
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "System context, data flows (neutral overview figure), integration map, deployment views, technology stack and low-level design describe the BeeSoft Social API and Sentinel's client of it (operations, client key, timeouts, retries, error mapping, model aliases, provenance); provider libraries removed; correction on author handles in AI requests; stored raw records; open items O-2 to O-4 and O-9 updated, O-10 to O-12 added; settings modules (no testing module); the OpenAPI file checked against the code (§10.1); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document is the Contractor's design pack for checklist item B-01 (DSGF reference Ph2 B). It describes Project Sentinel, the NITDA Social Media Trends Analytics Platform (AI), as built on 2 December 2026. It covers the system context, the containers and the components (C4 model), the data flows, the integration map, the deployment views, the declared technology stack and the API specification. It then gives the low-level design: data model, flow engine, integration client and services, alerting, two-step sign-in and audit, retention and scheduling.

Since issue 1.1 (2 December 2026), Sentinel reaches news, social data and AI analysis through one BeeSoft service, the **BeeSoft Social API** (C-02 CL-42 to CL-50), and no longer calls the providers behind it (C-08, P1 to P4) or holds their keys. The change is implemented and verified locally (1 to 2 December 2026); it is not yet deployed: staging still runs the earlier release, which calls the providers directly, until the integration release is deployed after advance notice N-01 (C-08 §6.1) (§13, O-10). Production uses the service only after NITDA's decisions (§13, O-11).

The platform was delivered in Phase I. BeeSoft, the Phase II contractor, hardens and extends it in Phase II. Production runs on NITDA's infrastructure in Nigeria, on a Linux virtual machine (VM) provided by NITDA ITD (B-02). Staging runs on BeeSoft's infrastructure and is used for development testing and demonstration only. Staging holds no NITDA live data and is not production.

The checklist asks the Contractor to "submit the design pack; declare every component and version". The table maps the elements of the item to this document.

| Checklist element | Where in this document |
|:------------------------------|:-------------------------------------------------------------|
| C4 diagrams | §3 system context, §4 containers, §5 components |
| Data flows | §6 (data inventory and classification: A-09; DPIA: D-06) |
| Integration map | §7 |
| Technology stack mapped to the ATSC | §9 |
| Every component and version declared | §9; full component lists per release in the SBOMs (C-04) |
| API specification (OpenAPI) | §10; the OpenAPI 3 file `docs/openapi.yaml` is delivered with this document |
| High-level design | §2 to §8 |
| Low-level design | §11 |
| Design decisions, limits and open items | §12, §13 |

Related documents: A-09 Data Inventory, Classification and DPIA Screening; B-02 Hosting Options and Data-Residency Record; B-03 Security Design and Threat Model; B-05 AI Governance; B-06 Software Requirements Specification; C-02 Change Log; C-04 SBOM Report; C-08 Sub-contractor and Fourth-Party Provider Disclosure (the BeeSoft Social API and the providers behind it, P0 to P4); D-06 DPIA; D-07 Technical Documentation (deployment manual and runbooks); D-12 Operational Readiness Pack.

Status words follow the convention of the whole pack: **implemented and verified** (with the evidence), **implemented** (not yet verified in production), **planned** (owner, date) and **NITDA decision**.

Sources: the backend repository (`project_sentinel`, branch `refactor/beesoft-social-api`), the web console repository (`project-sentinel-web`), the deploy kit (`deploy/`), the settings modules (`project_sentinel/settings/base.py` and `production.py`), the BeeSoft Social API's contract (its `docs/openapi.json`, release 1.0.0), the verification run of 22 November 2026 on a local production-mode stack (test and security evidence: C-05, D-05) and the verification of the move to the BeeSoft Social API of 1 to 2 December 2026 (`compliance/evidence/verification/2026-12-02_beesoft-social-api.md`).

# 2. System overview

## 2.1 What the platform does

Sentinel monitors public digital discourse in Nigeria for NITDA. It ingests news, uses AI to find the topics people discuss, collects public social-media posts that match those topics, and analyses the posts for sentiment, emotion, narratives and harmful content. Analysts review the resulting alerts, dashboards and reports. Each monitoring run is a **Sentinel Flow**, executed by a background worker.

- **Autonomous flow**: news ingestion → AI signal discovery (keywords, hashtags, topics) → social listening (X and Instagram posts that match the signals) → sentiment, emotion and content flags (AI) → narrative analysis (AI) → enrichment (optional; switched off, §2.4). Every external step goes through the BeeSoft Social API: its news, social and AI capabilities (behind them, the news provider, the social data provider and the AI provider: C-08 P3, P2 and P1).
- **Directed flow**: the same from social listening onwards, with keywords and hashtags supplied by an analyst.
- Flows can be scheduled (daily, weekly or monthly) and cancelled while they run. Each run is a `FlowExecution` linked one-to-one to a `ListeningSession`.

## 2.2 Users and roles

All users are NITDA staff. There are no citizen-facing functions. Access is role-based, with four roles ordered by level.

| Role (level) | What the role does |
|:-----------------|:-----------------------------------------------------------------------------|
| Viewer (10) | Reads dashboards, sessions, signals, posts, alerts and analytics |
| Analyst (20) | Viewer, plus alert triage (acknowledge, resolve, dismiss), report generation, export and download, signal enrichment requests |
| Operator (30) | Analyst, plus starting, scheduling and cancelling flows, managing sessions and signals, keyword watchlists |
| Administrator (40) | Operator, plus user and role management, the audit log and system status; two-step sign-in is required |

The full role matrix (module × action) is in B-03.

## 2.3 Modules

| Module (code) | Function |
|:----------------------------|:---------------------------------------------------------------------------|
| Sentinel Flows (`flows/`) | Flow engine, flow steps, execution tracking, schedules |
| Listening (`listening/`) | Listening sessions, news articles, social posts, author suppressions, retention and erasure |
| Signals (`signals/`) | Keywords and hashtags (manual, AI-discovered, news-extracted) with sentiment and emotion |
| Analysis, Enrichment (`analysis/`, `enrichment/`) | AI results; author profile and thread enrichment results |
| Alerts (`alerts/`) | Content flags, alerts with severity 0-100, keyword watchlists, alert emails |
| Reporting (`reporting/`) | Dashboard aggregates, analytics, PDF and CSV reports and exports |
| Users and access (`users/`, `mfa/`) | Accounts, roles, permissions, two-step sign-in |
| Audit (`audit/`) | Append-only audit trail with a tamper-evident hash chain, administrator view and CSV export |
| System (`system/`) | Health, service status (including the BeeSoft Social API), metrics |
| Integrations (`integrations/`) | Client of the BeeSoft Social API, service interfaces and services (news, social, AI, scraping), AI prompts and schemas, AI evaluation harness |
| Web console (`project-sentinel-web`) | Dashboard, Sessions, Flows, Schedules, Signals, Alerts, Analytics, Reports, Deep Trace, Users, Audit Log, System, Account & security |

## 2.4 Scope boundaries as built

- **Platforms**: X and Instagram only (`SocialPost.platform`). Facebook, YouTube and TikTok are Phase II scope, subject to platform access (B-04).
- **Deep Trace** (author-network analysis) is a Phase II capability. Its console page is a preview with static sample data. It is not connected to collected data. The page carries no on-screen "preview" label; its sample data names real public figures with illustrative "threat levels"; its "Add Target" form is inactive; and its avatars load from DiceBear in the viewer's browser. The page is kept as it is in the Phase I console. BeeSoft recommends changing it before further demonstrations; the decision is BeeSoft's and the Product Owner's (D-06, M5).
- **Enrichment** (author profiles, follower counts and threads, scraped by the enrichment provider, C-08 P4, through the BeeSoft Social API; the back end of Deep Trace) is high-risk profiling under the NDPA 2023. It is switched off platform-wide (`ENRICHMENT_ENABLED`, default off) until the NITDA DPO approves it in the DPIA (D-06). The switch holds both the flow's enrichment step and the signal-level "Enrich" action (§13, item O-2, closed). In addition, the BeeSoft Social API refuses scraping for every client (switched off in the service and granted to no client key), so no Sentinel deployment can reach the enrichment provider until the DPIA approves enrichment.
- **AI**: Sentinel trains no model. It sends its prompts, kept in the repository, and its response schemas to the BeeSoft Social API's AI capability, which runs them on the AI provider's model (C-08 P1) named by an immutable model alias (`bsa-ai-1`; B-05).

## 2.5 Design principles

1. One origin: the console and the API share one hostname, so the browser needs no cross-origin access.
2. One way in: only the front door publishes ports; everything else is reachable only inside the stack.
3. Long work in the background: flows, emails and purges run in the worker, so the API stays responsive.
4. One integration service: news, social data, AI and scraping go through one client of the BeeSoft Social API, behind service interfaces (§11.3). Sentinel holds one client key per environment and no provider key; the providers behind the service can change without a change to Sentinel, with advance notice to NITDA (C-08 §6.1).
5. Data minimisation by design: AI requests carry post text and platform only, never the author's handle (fully so since CL-45; see the correction in §11.4); alert emails carry no post text and no author.
6. Human review: AI output never acts on a person. Flags become alerts that analysts review.
7. Secure defaults: secrets only from the environment, read-only containers, JSON-only API, deployment checks that stop a release on any warning.
8. Everything as code: compose files, Dockerfiles, proxy configurations and scripts are in the repository.

\newpage

# 3. C4 level 1: system context

![Figure 1. System context](c4-context.png){width=100%}

| Element | Type | Interaction with Sentinel | Data exchanged | Status |
|:----------------|:----------|:--------------------------|:----------------------------------|:----------------|
| NITDA staff (Viewer, Analyst, Operator) | Person | Use the web console over HTTPS | Sessions, signals, posts, alerts, reports | Implemented |
| NITDA administrators | Person | Manage users, roles, audit and system; two-step sign-in | Accounts, roles, audit events | Implemented and verified (17-check sign-in test, D-05) |
| BeeSoft Social API (BeeSoft's integration service; one instance on BeeSoft's server at Hetzner, Helsinki; stores nothing) | External system | News search, search of public X and Instagram posts, AI analysis by model alias; scraping for enrichment refused for every client. The providers behind it are BeeSoft's sub-processors on BeeSoft's accounts (C-08, P1 to P4) | Search terms and country, article extracts, post text and platform out; articles, public posts (with handles and display names) and JSON results back (§7) | Implemented and verified locally; not yet deployed (§1) |
| Resend | External system | Alert email delivery | Recipient addresses and alert metadata out | Implemented |
| Alert recipients | Person | Receive alert emails | Severity, flag type, date, count, alert ID | Implemented |
| Let's Encrypt | External system | TLS certificate for the edge (TLS mode `auto` only) | Hostname | Production option |
| NITDA ITD infrastructure | External system | VM, DNS, network, TLS option, backup storage | Hosting; backup copies | NITDA decision (B-02) |

Sentinel has no connection to the providers behind the BeeSoft Social API. Phase I, and staging until the integration release is deployed, called them directly (C-08, P1 to P4).

Images and packages are downloaded at build time from Docker Hub, PyPI, the npm registry and the Alpine and Debian package repositories (security updates are applied at every build), and the console's fonts from Google Fonts. Nothing from the platform is sent to them. The Deep Trace preview page (§2.4) makes the viewer's browser load its sample avatars from DiceBear, which receives the viewer's IP address and the sample names in the image addresses; no collected data is sent.

# 4. C4 level 2: containers

![Figure 2. Containers in production](c4-containers.png){width=100%}

The stack is one Docker Compose project, `sentinel`, defined in `deploy/compose.yaml`. Production adds `deploy/compose.standalone.yaml`, which brings Sentinel's own front door (`edge`).

| Container | Image and base | Responsibility | Listens on | Memory and CPU cap (default) |
|:----------|:---------------------|:-----------------------------------------------------|:------------|:----------------|
| edge (production only) | `sentinel-edge` on `caddy:2.11.9-alpine` | Front door: TLS, HTTP to HTTPS redirect, forwards to the gateway | 80, 443 (published) | 256 MB, 0.5 CPU |
| gateway | `sentinel-gateway` on `caddy:2.11.9-alpine` | Routing, security headers, 10 MB body cap, static files; refuses `/admin` and `/api-auth` | 8080 (network `edge`) | 128 MB, 0.5 CPU |
| web | `sentinel-web` on `node:22-bookworm-slim` | Next.js 16.4.6 standalone server for the console | 3000 | 384 MB, 0.5 CPU |
| api | `sentinel-api` on `python:3.13-slim-bookworm` | Django and Django REST framework under gunicorn 23.0.0 (gthread, 2 processes × 4 threads, 180 s request timeout, 75 s keep-alive, workers not recycled: CL-38) | 8000 | 768 MB, 1 CPU |
| worker | `sentinel-api` | Django-Q2 1.9.0 cluster: flows, alert emails, scheduled flows, signal enrichment requests, audit sealing, retention purges | none | 1 GB (swap to 1.5 GB), 1 CPU |
| migrate | `sentinel-api` | One-off per release: migrations, cache table, static files, `check --deploy` (any warning stops the release) | none | 768 MB, 1 CPU |
| db | `sentinel-db` on `postgres:16.16-alpine` | PostgreSQL 16, run as `postgres`; data in volume `db-data` | 5432 (internal only) | 512 MB, 1 CPU |
| backup | `sentinel-backup` on `postgres:16.16-alpine` with `age` | Nightly `pg_dump` at 01:30 UTC, integrity check, optional `age` encryption, 14 days kept | none | 256 MB, 0.5 CPU |

The default caps suit staging. Production raises them with the `SENTINEL_{DB,API,WORKER,WEB}_{MEMORY,CPUS}` settings (§8.1, D-07). The worker's limit of memory plus swap, `SENTINEL_WORKER_MEMORY_SWAP`, must stay above its memory: when `SENTINEL_WORKER_MEMORY` is raised, it is raised too, or the worker does not start.

**Hardening.** The containers Sentinel builds and runs (gateway, web, api, worker, migrate, backup, db) run as non-root users and have a read-only root file system (writable `/tmp` only; the database also writes its data volume and its socket folder), `no-new-privileges`, all Linux capabilities dropped, a memory and CPU cap with no swap beyond the memory cap (the worker has a small allowance) and a raised out-of-memory score, so the kernel stops them before anything else on the host. The production edge is the exception, by necessity. The `db` container runs PostgreSQL as the `postgres` user from the start, so it needs no capabilities (the official image's root step and its `gosu` helper are not used, and `gosu` is removed). The `edge` container writes its certificate store and drops every capability except binding to ports below 1024 (80 and 443); it has `no-new-privileges` and memory and CPU caps. Every container logs to Docker's json-file driver, capped at 20 MB × 10 files. All long-running services restart automatically (`unless-stopped`).

**Health checks.**

| Service | Check | Interval |
|:----------|:---------------------------------------------------------------|:---------|
| db | `pg_isready` | 5 s |
| api | `GET /health/` on port 8000 inside the container returns 200 | 30 s |
| worker | Django-Q2 reports a running cluster | 60 s |
| web | `GET /login` returns 200 | 15 s |
| gateway | `GET /gateway-health` returns 200 | 15 s |
| backup | newest dump younger than 26 hours | 5 min |
| edge | Caddy's local admin endpoint answers | 15 s |

**Networks and volumes.** All services share the project's internal network. Only the gateway joins the external network `edge`, where the front door reaches it as `sentinel-gateway:8080`. (On staging only, a fallback setting also puts the api and the worker on `edge` to reach the BeeSoft Social API there; §8.2.) The database is never on the `edge` network. The api and the worker call the BeeSoft Social API over outbound HTTPS (§7). Volumes: `db-data` (database), `static` (Django static files, written by `migrate`, read-only for the gateway), `edge-data` and `edge-config` (edge certificates and state). Host folders: `/opt/sentinel/backups` (dumps) and, in TLS mode `files`, `/opt/sentinel/tls` (read-only).

**Request routing in the gateway** (`deploy/gateway/Caddyfile`):

| Path | Destination |
|:-----------------------------|:---------------------------------------------------------------|
| `/api/*`, `/health/` | api:8000; request bodies read in full first, up to 10 MB |
| `/static/*` | the `static` volume |
| `/admin`, `/api-auth` | 404: Django's own admin and the browsable API's login are not served |
| `/gateway-health` | 200, for the container health check |
| everything else | web:3000 (the console) |

The gateway adds `Strict-Transport-Security` (one year, subdomains), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, a `Permissions-Policy` that denies camera, microphone and location, and a `Content-Security-Policy`. The policy allows scripts, styles, fonts and API calls from the site's own origin only (inline scripts and styles are allowed, because Next.js inlines its page data), images from the site (and `data:` and `blob:` addresses) and from DiceBear (`https://api.dicebear.com`), which serves the Deep Trace preview's sample avatars, and no framing, plugins, foreign form targets or base-URL changes. Its `connect-src 'self'` means a script injected into a page cannot send the console's tokens to another site. The gateway removes the `Server` and `X-Powered-By` headers and compresses responses.

\newpage

# 5. C4 level 3: components of the API and the worker

![Figure 3. Components of the API and the worker](c4-components.png){width=100%}

## 5.1 Django applications

| App | Responsibility | Main tables | API prefix |
|:-------------|:--------------------------------------------------------|:----------------------------|:------------------------|
| core | Enumerations (flow status and type, platform, flag type, severity band, module, action, role level) | none | none |
| common | `BaseModel` (UUID key, created and updated times), exceptions, field encryption (`common/crypto.py`), CSV safety (`common/csvsafe.py`) | none | none |
| users | Accounts (email as user name), roles, module permissions, role assignment, sign-in with role claims, sign-out, DRF permission classes | `admin_users`, `roles`, `module_permissions`, `user_roles` | `/api/v1/auth/token/`, `/auth/logout/`, `/users/`, `/roles/`, `/user-roles/` |
| mfa | Authenticator (TOTP) devices, recovery codes, the second sign-in step, administrator reset | `mfa_totp_devices`, `mfa_recovery_codes` | `/api/v1/auth/mfa/` |
| audit | Audit events, recording middleware, administrator API, CSV export, tamper-evidence seals (hash chain), retention purge | `audit_events`, `audit_seals` | `/api/v1/audit/events/` |
| flows | Flow engine, steps, runner, schedules; initiate, terminate and progress API | `flow_executions`, `flow_schedules` | `/api/v1/flows/` |
| listening | Sessions, news articles, social posts, author suppressions, retention and erasure | `listening_sessions`, `news_articles`, `social_posts`, `author_suppressions` | `/api/v1/sessions/`, `/news/`, `/posts/` |
| signals | Signals with sentiment and emotion; signal-level enrichment task | `signals` | `/api/v1/signals/` |
| analysis | AI results: signal discovery, sentiment, narrative | `analysis_results` | read through sessions, flow progress and dashboard |
| enrichment | Profile and thread enrichment results | `enrichment_results` | read through flow progress |
| alerts | Keyword watchlists, content flags, alerts, severity, email notification | `keyword_watchlists`, `content_flags`, `alerts` | `/api/v1/alerts/` |
| reporting | Dashboard aggregates, analytics, report generation, PDF and CSV | `reporting_report` | `/api/v1/dashboard/` |
| system | Health, service status (database, cache, task queue, BeeSoft Social API), host metrics | none | `/api/v1/system/`, `/health/` |
| integrations | Client of the BeeSoft Social API, service interfaces and services, prompts, output schemas, evaluation harness | none | none |

## 5.2 Request processing in the API

Each API request passes Django's middleware in this order: security (HTTPS redirect, HSTS, no-sniff, referrer policy), CORS, sessions, common, CSRF, authentication, messages, clickjacking protection, then `AuditMiddleware`. The audit middleware runs last, so it sees the user that Django REST framework authenticated from the token and the response status (§11.6).

Django REST framework settings (production):

| Setting | Value |
|:-----------------------------|:------------------------------------------------------------------|
| Authentication | JWT bearer tokens only (simplejwt) |
| Default permission | Authenticated; each view adds role-level or module × action checks |
| Rendering | JSON only (the browsable API is off) |
| Filtering | django-filter fields, `search`, `ordering` query parameters |
| Pagination | Page numbers, 20 items per page (audit list: 50, up to 200) |
| Rate limits | Sign-in 10 per minute (sign-out shares this limit); two-step endpoints 10 per minute; other unauthenticated calls 30 per minute; per client address; set by `SENTINEL_AUTH_RATE`, `SENTINEL_MFA_RATE` and `SENTINEL_ANON_RATE` |
| Client address | The entry `SENTINEL_NUM_PROXIES` proxies from the end of `X-Forwarded-For`: 2 by default (edge and gateway each add one); 3 behind NITDA's load balancer in TLS mode `off` (§8.1) |
| Object-level access | Below Administrator, sessions, flow runs, schedules and reports are filtered to the user's own; report generation and session export check session ownership |

## 5.3 Worker tasks

The worker is a Django-Q2 cluster. Its queue is a table in PostgreSQL (the ORM broker), so the stack needs no separate message broker.

| Task | Queued by | What it does |
|:----------------------------------------------|:------------------------------|:---------------------------------------------|
| `flows.tasks_runner.execute_flow` | Flow initiation (API or schedule) | Runs one flow execution (§11.2) |
| `flows.tasks_runner.run_scheduled_flow` | The Django-Q2 schedule paired with a flow schedule | Creates the session and execution, then queues `execute_flow` |
| `alerts.notifications.send_alert_email` | `alerts.services` when an alert is created or its severity band rises (score 40 or more) | Sends the alert email through the configured email backend (Resend) |
| `signals.tasks.enrich_signal_posts` | `POST /api/v1/signals/{id}/enrich/` (Analyst and above), only while `ENRICHMENT_ENABLED` is on; otherwise the API refuses the request (HTTP 409) | Asks the BeeSoft Social API for author profiles and threads (refused for every client: §2.4); a task queued before the switch was turned off does nothing |
| `audit.tasks.seal_pending_events` | Schedule "Audit seal", every 10 minutes | Seals the audit events recorded since the last seal into the hash chain (§11.6) |
| `audit.tasks.purge_expired_events` | Daily schedule, 02:30 UTC | Deletes audit events older than the audit retention (at least 366 days) |
| `listening.retention.purge_expired_collections` | Daily schedule, 03:00 UTC | Deletes collected data older than `DATA_RETENTION_DAYS` (0: nothing) |

Worker settings in production: 2 worker processes (`Q_CLUSTER_WORKERS`); one task taken from the queue at a time; at most as many tasks held as there are workers; 3,600 s time limit per task; a task whose worker process died comes back after 4,200 s; one attempt per task; failed tasks are recorded, not redelivered; schedules missed while the worker was down are skipped, not replayed.

## 5.4 Web console

The console is a Next.js 16 application (React 19), built into a standalone Node.js server. It uses the App Router: the sign-in page in `(auth)`, and every signed-in page under `(dashboard)`, whose layout checks the session and redirects to the sign-in page when it is invalid. One HTTP client (axios) adds the bearer token, refreshes it when the API answers 401 or 403, and returns the user to the sign-in page when the refresh fails. State is kept in zustand stores; forms use react-hook-form with zod validation; charts use recharts; the flow view uses three.js. The console hides functions the user's role lacks, using the role and permissions in the token's claims. The API enforces every check on the server regardless. Sign-out asks the API to revoke the refresh token, then discards the tokens. Known console defects of Phase I are listed in C-01 and planned for the Phase II backlog, to be fixed before UAT; among them, the System page shows fixed sample values and calls no API, so it is not used for monitoring (KD-03): availability probes use `/api/v1/system/health/` (§10.2).

\newpage

# 6. Data flows

This section describes how data moves through the platform. The data inventory, classification and personal-data assessment are in A-09 and D-06.

![Figure 4. Data flows](data-flow-overview.png){width=100%}

Figure 4 shows the flows through the BeeSoft Social API; the providers behind it, and where each processes data, are disclosed in C-08 and shown in the data-flow figure of A-09 and D-06.

## 6.1 Overview

| Ref | Data flow | Trigger | Main stores | External calls |
|:-----|:-----------------------------------|:-------------------------------|:-----------------------------|:-------------------------|
| DF1 | Sign-in | User | `admin_users`, MFA tables, `audit_events`, token tables | none |
| DF2 | Flow initiation | Operator, or a schedule | `listening_sessions`, `flow_executions`, task queue | none |
| DF3 | Flow execution (six steps) | Worker | Collection and results tables | BeeSoft Social API: news, social data, AI (scraping refused) |
| DF4 | Alerting | Flow steps | `content_flags`, `alerts` | Resend |
| DF5 | Reporting and export | Analyst | `reporting_report`, `audit_events` | none |
| DF6 | Retention and erasure | Schedule, or administrator command | All collected data; `audit_events` | none |
| DF7 | Backup | Backup service | Dump files | Copy to NITDA backup storage (NITDA) |

## 6.2 DF1: sign-in (summary; details in B-03)

1. The user sends email and password to `POST /api/v1/auth/token/` (limited to 10 attempts per minute per client).
2. A user with a confirmed authenticator gets a short-lived challenge (5 minutes) and must send a code from the authenticator, or an unused recovery code, to `POST /api/v1/auth/mfa/verify/`.
3. A user whose role requires two-step sign-in (Administrator) and who has no authenticator gets a setup challenge. They enrol (`/auth/mfa/setup/`, then `/auth/mfa/setup/confirm/` with the first code) and receive 10 one-time recovery codes.
4. Only then does the API issue the token pair: an access token (1 hour) and a refresh token (1 day, rotated, and blacklisted after rotation). The access token carries the user's role, role level and permissions for the console.
5. Every step, successful or not, is recorded in the audit trail.
6. Sign-out (`POST /api/v1/auth/logout/`) revokes the refresh token on the server and is recorded in the audit trail. A password change revokes every refresh token of the user, so every session, the current one included, ends when its access token expires (at most 1 hour). There is no inactivity time-out yet (planned, B-03).

## 6.3 DF2: flow initiation

1. An Operator or Administrator starts a flow from the console (`POST /api/v1/flows/initiate/`) with the flow type and its configuration. A flow schedule does the same when it fires (§11.8).
2. The API checks the configuration: an autonomous flow needs news categories or news keywords; a directed flow needs keywords or hashtags.
3. In one database transaction it creates the `ListeningSession` and the `FlowExecution` (status `pending`, number of steps).
4. It queues `execute_flow` in the Django-Q2 queue and stores the task ID on the execution.
5. The worker picks the task up. `execute_flow` refuses any execution that is not `pending`, so a flow never runs twice.

Flow configuration keys (code defaults in brackets): `news_categories`, `news_keywords`, `country` (`ng`), `max_news_articles` (50), `keywords`, `hashtags`, `platforms` (`twitter`, `instagram`), `max_posts_per_keyword` (100), `enable_enrichment` (true, but without effect while `ENRICHMENT_ENABLED` is off), `max_profile_enrichments` (5), `max_thread_enrichments` (3).

## 6.4 DF3: flow steps

Each step receives the shared `FlowContext`, reads the database, calls the BeeSoft Social API through the integration services (§11.3), writes its results and returns the context. The table lists the steps in order. The directed flow starts at social listening.

| Step | Inputs | Processing | Outputs (tables) | External call: data out → data back | On failure |
|:--------------|:-----------------|:-------------------------------------|:------------------|:-----------------------------|:-------------------|
| 1. `news_ingestion` (autonomous) | Configuration: categories (eight neutral values, CL-48), keywords, country `ng`, up to 50 articles (`max_news_articles`), at most 10 per call | One call per category and per keyword; without either, the latest Nigerian news; duplicates removed by article ID | `news_articles` (new articles only) | BeeSoft Social API `POST /v1/news/latest` (country, category, limit) or `POST /v1/news/search` (search term, limit) → articles (title, description, content, source, URL, date, category, keywords, image URL). Stored raw data: the service name and the request ID only (CL-45) | Each failed call is recorded in the context and the step continues; a deployment without the service's address or client key fails the flow |
| 2. `signal_discovery` (autonomous) | The first 20 articles: title, description, content (the description when an article has no full text, CL-49) | The AI proposes up to 20 keywords, 10 hashtags and topics with relevance; malformed terms are dropped; the top 10 keywords and top 10 hashtags become signals (source `ai_discovered`) | `analysis_results` (signal discovery, with the model alias and build that answered), `signals` | BeeSoft Social API `POST /v1/ai/generate` (task `discovery`): titles and content extracts of up to 500 characters, with the response schema → JSON | AI failure: up to 10 capitalised words from news titles become signals (source `news_extracted`); the failure is recorded |
| 3. `social_listening` (both) | Discovered signals; configured keywords and hashtags (stored as manual signals) | For each term, X search and Instagram search; duplicates removed; posts by suppressed authors neither stored nor passed to the later steps, so their text never reaches the AI provider; each new post matched against active keyword watchlists | `social_posts`, `signals`, `content_flags`, `alerts` | BeeSoft Social API `POST /v1/social/search`: platform, one search term, sort order, one page → public posts (post URL used as ID, text, author handle and display name, time, engagement counts, hashtags, mentions, language). The service removes the social data provider's "@author on X" title from the text (CL-45). Stored raw data: the service name and the request ID only | Each failed call is recorded and the step continues; a deployment without the service's address or client key fails the flow |
| 4. `sentiment_analysis` (both) | Up to 500 posts of the session, grouped by signal, up to 50 per signal | AI in requests of 10 posts; per post: sentiment and confidence, aspects, emotion vector (anger, joy, sadness, surprise), content-flag probabilities (hate speech, harassment, incitement), a short reason; results paired with posts by post number; per-signal and session aggregates; flags at probability 0.5 or more become content flags | `signals` (sentiment, emotion, breakdowns, post count), `analysis_results` (sentiment), `content_flags`, `alerts` | BeeSoft Social API `POST /v1/ai/generate` (task `sentiment`): post number, platform and text, never the author handle (a leading "@author on X" line in posts stored earlier is dropped first) → JSON | A failed signal is recorded and skipped; the step continues |
| 5. `narrative_analysis` (both) | Up to 20 article extracts (500 characters) and up to 50 posts | The AI identifies dominant narratives, themes with prevalence and supporting evidence, entities with mention counts, and a summary | `analysis_results` (narrative) | BeeSoft Social API `POST /v1/ai/generate` (task `narrative`): extracts, post platform and text → JSON | A failed result is stored with the error; the step continues |
| 6. `enrichment` (both; optional) | Posts of the session | Runs only when `ENRICHMENT_ENABLED` is on and the flow allows it: profiles of up to 5 authors whose post engagement is at least 100; threads of up to 3 posts with at least 10 replies; influence score 0-1 | `enrichment_results` | BeeSoft Social API `POST /v1/scraping/profile` or `/v1/scraping/thread`: author handle or post URL → profile or thread. The service refuses both for every client (HTTP 403 `capability_disabled`) | Optional step: failures never fail the flow. Switched off platform-wide |

With the service unreachable, each call is retried twice (after 5 s, then 10 s) before it fails; the step then goes on as for any failed call (§7.2; verified locally on 2 December 2026: an autonomous run with the service stopped ended "completed" with no data).

## 6.5 DF4: alerting

1. Social listening matches each new post against the active keyword watchlists (case-insensitive substrings and regular expressions; since CL-45 an entry written as "@handle" also matches the post's author). A match creates a content flag of source `keyword`.
2. Sentiment analysis turns each AI flag probability of 0.5 or more into a content flag of source `ai` (hate speech, harassment or incitement).
3. Each content flag gets a severity score from 0 to 100 (§11.5) and is attached to an alert bucket: one alert per signal, flag type and day (UTC). The alert's severity is the highest of its flags.
4. When an alert is created or its severity band rises, and its score is 40 or more, the worker sends an email. It carries severity, flag type, date, number of flags, the signal keyword or session name and the alert ID. It never carries post text or the author.
5. Analysts acknowledge, resolve or dismiss alerts in the console. Each action is recorded in the audit trail.

## 6.6 DF5: reporting and export

- Dashboards and analytics are read-only aggregate queries over stored data, computed in the database and cached for `DASHBOARD_CACHE_SECONDS` (60 seconds in production; the same figures for every user) (§11.9).
- A report (`POST /api/v1/dashboard/reports/generate/`, Analyst and above) is generated inside the request and its content stored as JSON in `reporting_report`. Below Administrator, a user can report only on their own sessions. On download, the content is rendered as PDF (ReportLab; text escaped) or CSV (cells starting with `=`, `+`, `-`, `@`, tab or carriage return are neutralised), or returned as JSON.
- A session export (`GET /api/v1/dashboard/session/{id}/export/`) returns CSV or JSON, with the same ownership rule.
- The audit export (`GET /api/v1/audit/events/export/`, Administrators) returns at most 100,000 rows as CSV.
- Every download and export is recorded in the audit trail.

## 6.7 DF6: retention and erasure

- **Collected data**, daily at 03:00 UTC: listening sessions older than `DATA_RETENTION_DAYS` (except those pending or running) are deleted with everything collected in them (articles, posts and their flags, signals, analysis and enrichment results, the flow record); reports and alerts of the same age are deleted too. The purge is recorded in the audit trail. With the value 0, the default, nothing is deleted until the NITDA DPO sets the period (proposal in A-09 and D-06: 180 days).
- **Audit events**, daily at 02:30 UTC: events older than `AUDIT_RETENTION_DAYS` (400; never below 366) are deleted. A database trigger refuses to delete any row younger than 365 days. The seals of the hash chain are kept for good; the chain check reports events removed by this purge as purged, not as tampering (§11.6).
- **Erasure and objection**: the administrator command `erase_author` removes one author's posts and the flags on them, enrichment about them and stored reports that name them; with `--suppress`, social listening skips their posts from then on (§11.7).

## 6.8 DF7: backup

Every night at 01:30 UTC, and at start-up when the newest dump is older than a day, the backup service dumps the whole database with `pg_dump` (custom format), checks the dump with `pg_restore --list`, and, when `SENTINEL_BACKUP_AGE_RECIPIENT` is set, encrypts it with `age` to a public key whose private key is kept off the server. In production the key is required and is given at the first installation (`setup.sh --backup-recipient`, passed by `deploy.sh` from `deploy/environments/production.env`), so every dump, the first included, is encrypted. Dumps are kept 14 days in `/opt/sentinel/backups`. NITDA copies that folder to its backup storage. A restore test (`dc.sh restore-test`) restores the newest dump into a scratch database and prints the row counts of seven key tables, live and restored side by side, for the operator to compare; it fails if a table is missing (passed on 22 November 2026 on test data; C-05, D-12).

## 6.9 Data at rest and in transit

| Data | At rest | In transit |
|:------------------------------|:------------------------------------------------------|:------------------------------------|
| Database (all tables) | PostgreSQL volume on the VM; disk encryption by the host (NITDA VM requirement) | Only inside the stack's internal network |
| Authenticator (TOTP) secrets | Fernet (AES-128-CBC with HMAC-SHA256), key `FIELD_ENCRYPTION_KEY` | Shown once to the user during enrolment |
| Passwords; recovery codes | PBKDF2-SHA256 hashes; salted SHA-256 hashes | Over HTTPS only |
| Backups | `age` (X25519) encryption to an offline key (production, from the first backup) | Copy to NITDA storage by NITDA's method |
| Settings and secrets | `/opt/sentinel/state/sentinel.env`, root only (mode 0600) | The BeeSoft Social API client key and the email keys sent over SSH (first installation, or `deploy.sh --keys`) |
| Browser and platform | Access token in the browser's storage | HTTPS (TLS at the edge, or at NITDA's load balancer in mode `off`), HSTS |
| Platform and the BeeSoft Social API | Nothing stored by the service: no database, cache or payload logs; its logs hold metadata only (§7.2) | HTTPS to `social-api.beesoft.com.ng`; TLS ends in the front door on BeeSoft's server, which reaches the service over the host's Docker network |
| The BeeSoft Social API and the providers behind it | Provider-side, per the providers' terms (C-08, P1 to P4) | HTTPS, from BeeSoft's server |

\newpage

# 7. Integration map

![Figure 5. Integration map](integration-map.png){width=100%}

## 7.1 External services: interface and authentication

| Service | Purpose | Protocol and interface | Authentication | Status |
|:---------------|:------------------|:-----------------------------------------------------|:--------------------|:----------------|
| BeeSoft Social API (BeeSoft's service, release 1.0.0, contract v1) | News, X and Instagram post search, AI analysis (signal discovery, sentiment, emotion, flags, narratives); scraping for enrichment (refused) | HTTPS to `https://social-api.beesoft.com.ng` (setting `BEESOFT_SOCIAL_API_URL`; the production settings refuse an address that is not `https://`, except localhost or a Docker network alias); JSON bodies sent by `POST`, so search terms and text never appear in URLs or proxy logs; one error envelope with neutral codes; operations in the table below. The contract is the service's `docs/openapi.json` and its examples, which are copied into `integrations/tests/contract/`, where a test flags any drift | One client key per environment (`BEESOFT_SOCIAL_API_KEY`; clients `sentinel-staging` and `sentinel-production`), issued by BeeSoft and sent as `Authorization: Bearer`; every request also carries a new `X-Request-ID`, which the service echoes and logs | Implemented and verified locally; not yet deployed (§1) |
| Resend | Alert email | HTTPS API through `django-anymail` 13.0 | API key | Implemented; production needs NITDA's account and a verified sending domain |
| Let's Encrypt | Edge certificate (TLS mode `auto`) | ACME, managed by Caddy; validation on ports 80 and 443 | ACME account managed by Caddy | Production option |
| NITDA load balancer | TLS termination in TLS mode `off` | HTTP to the edge with `X-Forwarded-Proto: https` | Network trust (private address ranges) | Production option; needs `SENTINEL_NUM_PROXIES` = 3 (§13 O-5, closed) |

**Operations of the BeeSoft Social API as Sentinel uses them.** Sentinel's timeout for each call is the service's own time budget plus 30 seconds, so the service always answers first, with its own error if need be. The containers use the code's values (the deploy kit passes no timeout setting), which change only together with the service's contract.

| Operation | Called by | What Sentinel sends | What comes back | Timeout (service's budget) |
|:----------------------------|:----------------------------|:--------------------------------------------|:------------------------------------|:---------------|
| `POST /v1/news/latest` | `NewsService.fetch_latest` (news ingestion: per category, or the latest news) | `country` (lower-case ISO code; empty means `ng`), `category` (one of the eight neutral values, CL-48), `keywords` (at most 10), `limit` (the contract allows 1 to 100; Sentinel asks for at most 10, one page of the news provider) | Articles, their count, whether the list was cut, the retrieval time | 75 s (45 s) |
| `POST /v1/news/search` | `NewsService.fetch_by_query` (news ingestion: per news keyword) | `query` (1 to 512 characters), `limit`; `country` and `category` only when given (the flow sends no country, so the search covers every country, as before); no date range | As above | 75 s (45 s) |
| `POST /v1/social/search` | `SocialService.search_twitter`, `search_instagram` (social listening) | `platform` (`twitter` or `instagram`), `query` (1 to 256 characters), `sort` (ignored for Instagram), `pages` (1 to 10; the flow asks for 1) | Public posts, their count, the retrieval time | 75 s (35 s) |
| `POST /v1/ai/generate` | `AIAnalysisService` (signal discovery, sentiment, narrative; the evaluation harness) | `task` (`discovery`, `sentiment` or `narrative`), `prompt`, `response_schema` (Sentinel's JSON schema), and `model` (an alias) only when one is chosen (§11.4) | The JSON answer, `model{alias, build}`, token and timing counts | 330 s (300 s) |
| `GET /v1/status` | The system status (`/api/v1/system/status/`) and the services' health check | Nothing | The service's version, the client ID and, per capability, whether it is configured and enabled for this client, and its state (`ok`, `degraded`, `unconfigured`, `disabled`, `unknown`) | 5 s, one attempt |
| `GET /v1/ai/models` | Not called by Sentinel's code (the contract test reads its example) | Nothing | The aliases offered to the client and its defaults per task | — |
| `POST /v1/scraping/profile`, `POST /v1/scraping/thread` | `ScrapingService` (enrichment step, "Enrich Signal"), only while `ENRICHMENT_ENABLED` is on | `platform` and `username`; or `platform`, `post_url` and `max_replies` | Refused for every client: HTTP 403 `capability_disabled` (§2.4) | 210 s (180 s) |

The service rejects unknown request fields, so Sentinel leaves out every field it has no value for, and refuses to send a request the service would reject (an empty query, a date range, an unknown category, a country that is not a two-letter code). The service's other paths (`GET /healthz`, a public liveness check) are not called by Sentinel.

## 7.2 External services: data and failure handling

| Service | Data sent | Data received | Failure handling and limits |
|:---------------|:------------------------------------|:------------------------------------|:-------------------------------------------------|
| BeeSoft Social API | Search terms and country; article titles and extracts (up to 500 characters each); post number, platform and text, never the author's handle or Sentinel's IDs; Sentinel's response schemas; the model alias when one is chosen | Articles; public posts with author handle and display name, engagement counts, hashtags, mentions, language; JSON results with the alias and build that answered. Sentinel stores, as each article's and post's raw data, only the service name and the request ID (CL-45) | Errors are mapped as in the table below; each failed call is recorded in the flow context and the step continues (§6.4); without the address or the client key, the steps that need the service fail. Limits are set per client key in the service: a rate limit per capability and daily quotas of requests (news and social data counted in provider pages) and of AI prompt characters (the prompt plus the response schema), and at most 16 requests in flight (HTTP 429 when reached; C-08). The service stores nothing (no database, cache or payload logs; responses carry `Cache-Control: no-store`) and logs metadata only (time, request ID, client ID, method, path, status, durations, capability, upstream status, item counts, error code), rotated at 20 MB × 5 files. BeeSoft holds the news licence and is responsible for the attribution its plan requires: the console's dashboard shows "News: BeeSoft Social API" (CL-47; BeeSoft to confirm that its plan permits this wording) |
| Resend | Recipient addresses (watchlist list, or `ALERT_NOTIFICATION_EMAILS`); subject and body with alert metadata only | Acceptance of the message | A failed send is recorded as a failed task and not retried; the alert is not marked as emailed, so the next band rise sends again. Account data stored in the US. API limit: 10 requests per second per team |

**Error mapping and retries** (`integrations/client.py`, `integrations/exceptions.py`). Sentinel maps the error envelope's `code` first, then the HTTP status:

| The BeeSoft Social API answers | Sentinel raises | Retried by Sentinel |
|:-----------------------------------------------------------|:-------------------------------|:--------------------|
| Nothing: the connection fails or is not made within 5 s | `ServiceUnavailableError` | Yes: after 5 s, then 10 s (three attempts in all) |
| HTTP 502, 503 or 504 without the service's error envelope (the front door's answer while the service is down or restarting) | `ServiceUnavailableError` (504: `ServiceTimeoutError`) | Yes: after 5 s, then 10 s |
| No answer within the timeout (75, 330 or 210 s) | `ServiceTimeoutError` | No |
| 401 `unauthorized`; 403 `forbidden` (client key or address refused) | `ServiceAuthError` | No |
| 403 `capability_disabled` (capability not granted to the client key, or switched off) | `CapabilityDisabledError` | No |
| 429 `rate_limited` (the client's rate limit, requests in flight or daily quota) or `upstream_rate_limited` | `RateLimitError`, with the seconds to wait from `Retry-After` | Only reason `client_quota` with a `Retry-After` of 30 s or less: after the longer of `Retry-After` and 5 s, then 10 s. Never `daily_quota` or `upstream_rate_limited` |
| 400, 413, 422 `invalid_request` (for example reason `unknown_model`) or `payload_too_large`; 404 `not_found`; 500 `internal_error`; 502 `upstream_error` | `APIResponseError` | No |
| 503 `upstream_unavailable` | `ServiceUnavailableError` | Only reason `busy` (every AI slot taken) with a `Retry-After` of 30 s or less, as above |
| 504 `upstream_timeout` (the service's time budget was exceeded) | `ServiceTimeoutError` | No |
| Address or client key not set, or the address is not an HTTP(S) URL | `ServiceConfigurationError` (no call is made) | — |

Apart from those two short refusals, which the service gives before it calls any provider, an answer that carries the service's envelope is never retried by Sentinel: the service handles any retry towards a provider within its own time budget. The service counts an AI request against the client's limits before it waits for an AI slot, so a retried `busy` is counted again (at most twice more per call, with no extra provider call). All these errors derive from `IntegrationError`. Their message is Sentinel's own fixed wording: it names the BeeSoft Social API, the capability, the contract's error code and reason, the HTTP status and the request ID, which BeeSoft can trace in the service's log; it never names a provider and never repeats the service's own text, which goes only to the error's detail and Sentinel's log. The client never logs request or response bodies, search terms or the client key.

The system status endpoint (`/api/v1/system/status/`, Administrators) reports the service as one entry, `beesoft_social_api`, from one request to its `GET /v1/status` (which calls no provider): `unconfigured` (address or client key not set), `unhealthy` (client key or address refused), `unavailable` (not reachable, or no proper answer), `healthy` (every capability enabled for this deployment is working, or not yet used since the service started) or `degraded` (an enabled capability failing). Its message lists the state of each capability and the service's version. Flow errors and the system status never name a provider.

**Model lifecycle.** Sentinel names an AI model only by the BeeSoft Social API's model alias (§11.4). Aliases are immutable: an alias never points to another model, and a new model gets a new alias; B-05 and C-08 name the model behind each alias. Each answer also returns a build fingerprint, which changes when the provider serves another version under the same alias. On 22 November 2026, ahead of the AI provider's shutdown (on 1 December 2026) of the model then in use, BeeSoft changed the default model after evaluating the candidates with the platform's evaluation harness (B-05; results in `compliance/evidence/ai-eval/`; C-02 CL-09). That model is the one behind `bsa-ai-1`, the default for every client of the service; staging used the earlier model until 22 November 2026. A change of alias, in Sentinel's settings or of a client's default in the service, is a model change: evaluated first (`evaluate_ai --model`), notified to NITDA before it is made (C-08 §6.1) and logged (C-02) (§13 O-3; D-07 runbook R-09).

**Platform terms.** Collection through a third-party data API, now behind the BeeSoft Social API (the social data provider, C-08 P2), does not remove the platforms' own terms. X makes content available to a government end user only on an Enterprise plan and prohibits surveillance and monitoring uses without its written approval; Meta prohibits automated collection and surveillance uses. Written platform confirmations are checklist item B-04.

## 7.3 Provider abstraction

Each capability keeps its interface in `integrations/base/` (news, social listening, AI analysis, scraping). Flow steps ask `ProviderRegistry` for "the news provider" or "the AI provider" and receive normalised data classes, as before. Since CL-42 every interface is implemented by a service over the one client of the BeeSoft Social API (`integrations/services/`, `integrations/ai/analysis.py`), so there is no provider to choose in Sentinel: the provider setting and the provider SDKs were removed. Which provider serves a capability is decided inside the BeeSoft Social API by BeeSoft, with advance notice to NITDA (C-08 §6.1). A replacement there (for example, an official platform API as the B-04 fallback) needs no change to Sentinel's flow steps while the service's contract holds (§11.3).

\newpage

# 8. Deployment views

## 8.1 Production: NITDA Linux VM with Sentinel's own front door

![Figure 6. Production deployment on NITDA's VM](deployment-production.png){width=100%}

Production is one Linux VM in NITDA's infrastructure in Nigeria (B-02), running Docker Engine with the Compose v2 plugin. The deploy kit runs `compose.yaml` and `compose.standalone.yaml` together (`SENTINEL_FRONT_DOOR=standalone`). The `edge` service publishes ports 80 and 443 and forwards to the gateway. Nothing else on the host is changed.

Production reaches news, social data and AI only through the BeeSoft Social API, at `https://social-api.beesoft.com.ng` (outbound HTTPS from the VM; the outbound rule is ITD's decision), with its own client key (`sentinel-production`, issued by BeeSoft at the production gate). The service runs on BeeSoft's server at Hetzner, Helsinki, so production requests and their answers pass through Finland in transit; the service stores nothing (§6.9; transfer basis and residency: B-02, D-06). Alert emails go from the VM to Resend on NITDA's own account.

The TLS mode is chosen by NITDA (`SENTINEL_TLS`):

| Mode | Certificate | Needs |
|:----------|:-----------------------------------------|:------------------------------------------------------------|
| `auto` | Let's Encrypt, renewed automatically by the edge | Public DNS for the hostname; ports 80 and 443 reachable from the internet; outbound HTTPS to Let's Encrypt |
| `files` | NITDA's certificate in `/opt/sentinel/tls/fullchain.pem` and `privkey.pem` | NITDA's PKI; files replaced before expiry |
| `internal` | Caddy's own certificate authority | Internal access only; client devices trust Caddy's root certificate |
| `off` | None on the VM: NITDA's load balancer terminates TLS | The balancer sends `X-Forwarded-Proto: https`; `SENTINEL_NUM_PROXIES` set to 3, so that the audit trail and the rate limits see the client's address, not the balancer's (§13 O-5) |

Host layout (all under `/opt/sentinel`, created by the kit):

| Path | Content |
|:-----------------------|:---------------------------------------------------------------------------|
| `backend/`, `web/` | The code of the running release (the deploy kit is `backend/deploy/`) |
| `BUNDLE` | The commits of both repositories in the running release |
| `state/` | Root only: `sentinel.env` (settings and secrets), `admin-credentials.txt`, deploy logs, `releases/<version>/sbom/`, `restore-tests.log` |
| `tls/` | TLS mode `files` only: NITDA's certificate and key |
| `backups/` | Database dumps (14 days) |
| `bundles/` | The last three uploaded release bundles |
| `previous/` | The code of the release before the last update |

Status: `deploy/environments/production.env` holds placeholders until NITDA ITD provides the host, address and access, and NITDA's backup custodian provides the backup public key (`SENTINEL_BACKUP_AGE_RECIPIENT`); `deploy.sh` refuses to run while any placeholder remains. Deployment to production takes place only after the DS Clearance Certificate and the Go-Live Gate (E-01).

**Resilience.** One VM, no standby. Services restart automatically and report their health; backups are nightly and restore-tested. The availability target (99.5% a month), RTO and RPO are in D-12. A disaster-recovery site is a NITDA decision (B-02, D-12).

**Proposed sizing** (D-07 §5.2): 4 vCPU, 8 GB RAM, 100 GB SSD, with the container caps raised accordingly (database 2 GB, API 2 GB with 4 gunicorn processes, worker 2 GB).

## 8.2 Staging: BeeSoft's shared server

![Figure 7. Staging deployment on BeeSoft's server, with the BeeSoft Social API (to be deployed)](deployment-staging.png){width=100%}

Staging runs on BeeSoft's infrastructure: a Hetzner Cloud server in Helsinki, Finland (location hel1), Ubuntu 26.04 LTS, 2 vCPU, about 4 GB RAM and a 75 GB disk, shared with BeeSoft's EFMS UAT stack. Its address is https://sentinel.beesoft.com.ng. It is for development testing and demonstration only. It is not for operational use and holds no NITDA live data. Staging still runs the earlier release, which calls the providers directly on BeeSoft's accounts (C-08, P1 to P4). From the integration release (not yet deployed; §1), staging reaches them only through the BeeSoft Social API, with the `sentinel-staging` client key.

The server's only front door on ports 80 and 443 is the EFMS stack's Caddy, which holds the Let's Encrypt certificates. Sentinel is served through it by a small hook in two EFMS files: the Caddyfile imports `/etc/caddy/sites.d/*.caddy`, and EFMS's Caddy mounts `/opt/edge/sites.d` and joins the `edge` network. Sentinel's site file sends `sentinel.beesoft.com.ng` to `sentinel-gateway:8080`. Every deploy validates the complete new configuration in throwaway containers before it touches EFMS, and puts everything back if EFMS's own site stops answering.

**The BeeSoft Social API on the same server** (to be deployed; C-02 CL-43; Figure 7). The service is to run as one instance in its own Docker Compose project, `beesoft-social`, installed with its own kit, on the `edge` network as `beesoft-social-api:8080` (no published port). It serves staging and NITDA production, each with its own client key, capabilities, rate limits and daily quotas, and stores nothing. Its site file (`social-api.beesoft.com.ng` to `beesoft-social-api:8080`) reaches the shared front door through Sentinel's kit: the service's kit hands it over in `/opt/edge/sites.pending/`, and Sentinel's deploy accepts it only if it holds exactly one site block for an allow-listed host bound to one upstream, with no placeholder, quote or backslash, not even in a comment; anything else is refused into `/opt/edge/rejected/`. Staging's api and worker call the service at its public HTTPS address; if the server's containers cannot reach that address through the host's own public address, a staging-only fallback (`SENTINEL_BEESOFT_SOCIAL_API_INTERNAL`) lets them call it by its alias over the `edge` network, in plain HTTP that never leaves the host. Production always uses the public HTTPS address. TLS ends in the front door on this server, so BeeSoft staff with root access to it can technically see data in transit, staging's and production's (D-06).

## 8.3 Staging and production compared

| Aspect | Staging | Production |
|:------------------|:---------------------------------------------|:---------------------------------------------|
| Owner and location | BeeSoft; Hetzner Cloud, Helsinki, Finland | NITDA; NITDA ITD VM in Nigeria |
| Purpose | Development testing, demonstration | Operational use, after clearance and the Go-Live Gate |
| Data | Test data only | NITDA's live data |
| Front door | EFMS's Caddy (shared), Let's Encrypt | Sentinel's `edge`; TLS mode chosen by NITDA |
| News, social data and AI | From the integration release: the BeeSoft Social API, client key `sentinel-staging` (until then the earlier release calls the providers directly, on BeeSoft's accounts) | The BeeSoft Social API, client key `sentinel-production` (issued at the production gate); the providers behind it on BeeSoft's accounts (C-02 CL-44); NITDA holds no provider account |
| Email account | BeeSoft's | NITDA's own |
| Container sizes | Defaults (shared server) | Raised for a dedicated VM |
| Backup encryption | Optional | Required, from the first backup (`SENTINEL_BACKUP_AGE_RECIPIENT` in `production.env`) |
| Deploy command | `bash deploy/deploy.sh staging` | `bash deploy/deploy.sh production` |
| Code, images, settings module | Same deploy kit, same images, `project_sentinel.settings.production` | Same |

## 8.4 Release and deployment process (summary)

The deployment manual is in D-07. In short:

1. `deploy/make_bundle.sh`, on the deployer's workstation (macOS or Linux; it works with the `tar` of either), packs both repositories into one archive. It includes committed files and changes that git does not ignore; never `.env` files, databases, `node_modules` or build output. The file `BUNDLE` records both commits; a version ending in `-dirty` contains uncommitted changes. The script refuses a bundle that would carry secrets or local data.
2. `deploy/deploy.sh <environment>` uploads the bundle over SSH. The first time, or with `--keys`, it also sends the BeeSoft Social API client key, any model alias pins (`SENTINEL_AI_*`) and the email keys from the environment's keys file into a root-only file. The keys file is authoritative for these names: one it lacks is removed from the server's settings, and `--keys` refuses a keys file without the client key unless its removal is meant. The first time it also passes the front door, the TLS mode and the backup public key to `setup.sh`, so that the first backup is already encrypted. It starts the server-side step detached from the connection and streams its log.
3. On the server, `setup.sh` (first time) or `update.sh` (every later time), one at a time under a lock: unpack (the replaced code is kept in `previous/`) → merge settings, generating missing secrets once → build the images one by one while the running version keeps serving → run `migrate`; **if it fails, the run stops and the running version is untouched** → restart every service on the new images → wait until each is healthy → write the release's SBOMs → check the administrator account → (staging) check the front-door hook and apply vetted site files handed over by other BeeSoft services → wait until `/login` and `/health/` answer over HTTPS → (update) remove from the settings file the provider settings no release reads any more → warn if the client key or the email key is missing (CL-50).
4. The SBOMs are copied back to the workstation, into `compliance/evidence/releases/<version>/sbom/` (C-04).

Rollback re-runs `update.sh` with one of the last three bundles. Migrations are not reversed.

\newpage

# 9. Technology stack and ATSC mapping

The approved technology standards catalogue (ATSC) is not public, and ITD has not yet shared it with BeeSoft. Each component is therefore declared below with its version, its licence and its category. The column "ATSC mapping" gives the category; the ATSC entry is added once ITD shares the catalogue. Versions are those pinned in the repositories on 2 December 2026: `requirements.txt` and the frozen lock `constraints.txt` (Python; refrozen from the api image that day), `package-lock.json` (console) and the Dockerfiles. Base-image tags such as `python:3.13-slim-bookworm` move to the latest patch release when an image is rebuilt; the exact version of every package in every image of a release is in that release's SBOM (C-04).

## 9.1 Runtime platform and infrastructure

| Component | Version | Licence | Role in Sentinel | ATSC mapping |
|:----------------------|:--------------------------|:------------------|:-----------------------------------|:-----------------------------|
| Linux (VM operating system) | Distribution and version chosen by ITD | Distribution licences | Host of the stack | Operating system: ATSC entry pending |
| Docker Engine | 25 or later | Apache-2.0 | Container runtime | Container runtime: pending |
| Docker Compose plugin | v2 | Apache-2.0 | Runs the stack on one host | Container orchestration: pending |
| Debian 12 "bookworm" (slim) | Base of the api and web images | Debian free-software licences | Container base system | Operating system (container base): pending |
| Alpine Linux | Base of the Caddy and PostgreSQL images | Various open-source licences | Container base system | Operating system (container base): pending |
| Python | 3.13 | PSF-2.0 | API and worker runtime | Language runtime: pending |
| Node.js | 22 | MIT | Console server runtime | Language runtime: pending |
| PostgreSQL | 16 | PostgreSQL Licence | Database | Database (relational): pending |
| Caddy | 2.11.9 | Apache-2.0 | Gateway and edge (reverse proxy, TLS) | Web server and reverse proxy: pending |
| gunicorn | 23.0.0 | MIT | WSGI HTTP server for the API | Application server: pending |
| age | Alpine package (version in the SBOM) | BSD-3-Clause | Backup encryption | Cryptographic tool: pending |

## 9.2 Backend libraries (direct dependencies, `requirements.txt`)

| Component | Version | Licence | Role in Sentinel | ATSC mapping |
|:----------------------|:-----------|:------------------------|:-----------------------------------|:-----------------------------|
| Django | 6.0.10 | BSD-3-Clause | Web framework | Web application framework: pending |
| djangorestframework | 3.18.3 | BSD-3-Clause | REST API framework | API framework: pending |
| djangorestframework-simplejwt | 5.5.1 | MIT | JWT authentication | Identity and authentication library: pending |
| django-cors-headers | 4.9.0 | MIT | Cross-origin policy | Web security library: pending |
| django-filter | 25.2 | BSD-3-Clause | List filtering | Framework extension: pending |
| python-decouple | 3.8 | MIT | Settings from the environment | Configuration library: pending |
| django-q2 | 1.9.0 | MIT | Task queue and scheduler | Job scheduling and queuing: pending |
| django-anymail | 13.0 | BSD-3-Clause | Email through Resend | Messaging integration: pending |
| psycopg (binary) | 3.3.2 | LGPL-3.0 | PostgreSQL driver | Database driver: pending |
| httpx | 0.28.1 | BSD-3-Clause | HTTP client of the BeeSoft Social API (`integrations/client.py`) | Integration client: pending |
| pydantic | 2.12.5 | MIT | Schemas for structured AI output | Data validation library: pending |
| reportlab | 4.4.3 | BSD-style (ReportLab open-source licence) | PDF reports | Document generation: pending |
| psutil | 7.2.1 | BSD-3-Clause | Host metrics | Monitoring library: pending |
| pyotp | 2.12.1 | MIT | TOTP (two-step sign-in) | Identity and authentication library: pending |
| segno | 1.6.6 | BSD-3-Clause | QR codes for enrolment | Utility library: pending |
| cryptography | 50.0.2 | Apache-2.0 or BSD-3-Clause | Fernet field encryption | Cryptographic library: pending |

The lock `constraints.txt` pins 38 packages in total (these and their transitive dependencies, for example asgiref, sqlparse, PyJWT, requests and urllib3). The image installs exactly these versions. The three provider client libraries of the direct integration and their dependencies (14 pins) were removed on 2 December 2026 with the move to the BeeSoft Social API (C-02 CL-42, CL-50); the lock pinned 52 packages before.

## 9.3 Web console libraries (`package-lock.json`)

| Component | Version | Licence | Role in Sentinel | ATSC mapping |
|:----------------------|:-----------|:-------------|:-----------------------------------|:-----------------------------|
| Next.js | 16.4.6 | MIT | Web application framework and server | Front-end framework: pending |
| React, React DOM | 19.2.3 | MIT | User-interface library | Front-end library: pending |
| axios | 1.21.1 | MIT | HTTP client | Front-end library: pending |
| zustand | 5.0.9 | MIT | State management | Front-end library: pending |
| zod | 4.6.7 | MIT | Input validation | Front-end library: pending |
| react-hook-form, @hookform/resolvers | 7.69.0, 5.2.2 | MIT | Forms | Front-end library: pending |
| recharts | 3.6.0 | MIT | Charts | Data visualisation: pending |
| Radix UI primitives (e.g. dialog 1.1.15, select 2.2.6, tabs 1.1.13) | per package | MIT | Accessible UI components | Front-end library: pending |
| three, @react-three/fiber, @react-three/drei | 0.182.0, 9.5.0, 10.7.7 | MIT | 3-D flow view | Data visualisation: pending |
| framer-motion | 12.23.26 | MIT | Animation | Front-end library: pending |
| date-fns | 4.1.0 | MIT | Dates | Utility library: pending |
| lucide-react | 0.562.0 | ISC | Icons | Front-end library: pending |
| next-themes, clsx, tailwind-merge, class-variance-authority | 0.4.6, 2.1.1, 3.4.0, 0.7.1 | MIT (class-variance-authority: Apache-2.0) | Styling helpers | Front-end library: pending |
| Tailwind CSS (build only) | 4.1.18 | MIT | Styling | Build tool: pending |
| TypeScript (build only) | 5.9.3 | Apache-2.0 | Language | Programming language: pending |
| ESLint, eslint-config-next (development only) | 9.39.2, 16.4.6 | MIT | Code checks | Development tool: pending |

The console's lock lists 645 packages in total. The full list, with licences, is in the SBOM of the `web` image (C-04). On 22 November 2026, after the dependency scans, Django was raised from 6.0 to 6.0.10, Django REST framework from 3.16.1 to 3.18.3 (a re-scan found 3.17.2 still affected), Next.js from 16.1.1 to 16.4.6, and axios, zod and transitive console packages to fixed versions (C-03).

## 9.4 External services (declared; not installed)

| Service | Version or plan | Role | ATSC mapping |
|:----------------------|:------------------------------------|:-----------------------------------|:-----------------------------|
| BeeSoft Social API | Release 1.0.0 (contract v1), operated by BeeSoft; client keys per environment; AI model alias `bsa-ai-1` by default (B-05 names the model) | News, social data (X, Instagram), AI analysis; enrichment refused | Integration service (BeeSoft-operated): pending; providers behind it: C-08 P1 to P4; residency and transit: B-02; platform terms: B-04 |
| Resend | Plan chosen by NITDA | Alert email | Messaging service (SaaS): pending |
| Let's Encrypt | ACME | Certificates (TLS mode `auto`) | Certificate authority: pending |

## 9.5 Development and verification tools (not deployed)

| Tool | Version | Licence | Use |
|:--------------------|:-----------|:-----------------|:----------------------------------------------|
| Syft | 1.57.2 | Apache-2.0 | CycloneDX SBOM per image per release |
| Grype | 0.122.1 | Apache-2.0 | Vulnerability scan of the SBOMs |
| Bandit | 1.9.4 | Apache-2.0 | Python static analysis |
| Semgrep | 1.186.0 | LGPL-2.1 | Static analysis (Python, Django, TypeScript, React, OWASP Top 10 rules) |
| pip-audit | 2.10.1 | Apache-2.0 | Python dependency audit |
| npm audit | with npm | Artistic-2.0 | Console dependency audit |
| Gitleaks | 8.30.1 | MIT | Secrets scan of the shipped bundle |
| OWASP ZAP | 2.17.0 | Apache-2.0 | Dynamic testing (baseline and authenticated API scan) |
| k6 | 1.8.3 | AGPL-3.0 | Load testing |
| pandoc, LibreOffice, Graphviz | Debian 13 packages | GPL-2.0-or-later, MPL-2.0, EPL-1.0 | Building this document pack |

\newpage

# 10. API specification

## 10.1 The specification file

The API is specified in OpenAPI 3.1.0 in `docs/openapi.yaml` (version 1.0.0 of the specification, 94 paths, 17 tags; updated on 22 November 2026 to describe every implemented route, and on 2 December 2026 for the eight neutral news categories and the `beesoft_social_api` entry of the system status, then checked against the code's routes and serializers the same day). Its servers are NITDA's production (the host name is a variable, assigned by NITDA ITD), BeeSoft's staging and the development server; it states the rate limits of §10.2. The file is delivered with this document, and a copy is kept in the console's repository for its developers (that copy does not yet carry the corrections of 2 December 2026). The DAST scan of C-03 uses the same file to drive an authenticated scan of every operation.

## 10.2 Conventions

| Aspect | Design |
|:---------------------------|:---------------------------------------------------------------------------------|
| Base path and versioning | `/api/v1/`; the version is in the path. An incompatible change would be published as `/api/v2/` beside v1 |
| Transport | HTTPS only; plain HTTP is redirected; HSTS for one year |
| Format | JSON (`application/json`, UTF-8). Downloads: PDF, CSV (`text/csv; charset=utf-8`) or JSON |
| Authentication | `POST /api/v1/auth/token/` returns an access token (1 hour) and a refresh token (1 day), or a two-step challenge (§6.2); `POST /api/v1/auth/token/refresh/` rotates them; `POST /api/v1/auth/logout/` revokes the refresh token; header `Authorization: Bearer <access token>` |
| Authorisation | Role level and module × action permission checked on the server for every request; refused requests get 403 |
| Identifiers | UUIDs for domain objects (sessions, flows, schedules, signals, posts, articles, alerts, reports, roles, audit events); integers for user accounts |
| Dates and times | ISO 8601, UTC; schedule times are UTC |
| Lists | `?page=n`; 20 items per page, `page_size` up to 100; body `{count, next, previous, results}`. The audit list: 50 per page, `page_size` up to 200 |
| Filtering, search, ordering | Query parameters per resource (django-filter fields, `search`, `ordering`) |
| Errors | HTTP status codes. Body `{"detail": "..."}` for authentication, permission, not-found and rate-limit errors; `{"<field>": ["message"]}` for validation errors; some actions return `{"error": "..."}` |
| Rate limits | Sign-in 10 per minute (sign-out shares this limit), two-step endpoints 10 per minute, other unauthenticated calls 30 per minute, per client address; HTTP 429 with `Retry-After` |
| Health | `/health/` (no authentication; liveness of the API process only, with a fixed version string; used by the container health check); `/api/v1/system/health/` (no authentication; includes a database check; 503 when unhealthy; the endpoint for availability probes; counts against the 30 per minute unauthenticated limit) |

## 10.3 Endpoint groups

| Group | Paths | Examples | Minimum role |
|:----------------------------|:-----|:--------------------------------------------------------------|:-------------------------------|
| Authentication | 3 | `/auth/token/`, `/auth/token/refresh/`, `/auth/logout/` | None (rate-limited) |
| Two-step sign-in | 6 | `/auth/mfa/verify/`, `/auth/mfa/setup/`, `/auth/mfa/setup/confirm/`, `/auth/mfa/status/`, `/auth/mfa/recovery-codes/`, `/auth/mfa/disable/` | Sign-in steps: a challenge token (rate-limited); status, recovery codes and disabling: any signed-in user |
| Users | 6 | `/users/`, `/users/{id}/`, `/users/me/`, `/users/change_password/`, `/users/{id}/reset_mfa/` | Administrator; own profile and password: any signed-in user |
| Roles and assignments | 8 | `/roles/`, `/roles/{id}/permissions/`, `/user-roles/assign_role/` | Administrator |
| Flows | 6 | `/flows/initiate/`, `/flows/{id}/terminate/`, `/flows/{id}/progress/` | View: Viewer; initiate and terminate: Operator |
| Flow schedules | 6 | `/flows/schedules/`, `/flows/schedules/{id}/pause/`, `/flows/schedules/{id}/run_now/` | View: Viewer; manage: Operator |
| News, posts, sessions | 17 | `/news/`, `/posts/top_engaged/`, `/posts/by-session/{session_id}/`, `/posts/by-signal/{signal_id}/`, `/sessions/{id}/posts/` | Viewer |
| Signals | 9 | `/signals/`, `/signals/{id}/archive/`, `/signals/{id}/enrich/` | View: Viewer; enrich: Analyst; archive and activate: Operator |
| Alerts and watchlists | 9 | `/alerts/{id}/acknowledge/`, `/alerts/stats/`, `/alerts/watchlists/` | View: Viewer; triage: Analyst; watchlists: Operator |
| Dashboard, reports, analytics | 16 | `/dashboard/overview/`, `/dashboard/reports/generate/`, `/dashboard/analytics/authors/` | View: Viewer; generate, export, download: Analyst |
| Audit | 3 | `/audit/events/`, `/audit/events/{id}/`, `/audit/events/export/` | Administrator |
| System | 4 | `/system/status/`, `/system/metrics/`, `/system/health/` | Administrator (`/system/health/`: none) |
| Health | 1 | `/health/` | None |

Paths are relative to `/api/v1/`, except `/health/`.

## 10.4 Completeness of the specification

Since 22 November 2026 `docs/openapi.yaml` describes every implemented route (94 paths), including those it lacked before: the two-step sign-in endpoints under `/api/v1/auth/mfa/`, sign-out (`/api/v1/auth/logout/`), the administrator reset `/api/v1/users/{id}/reset_mfa/`, the audit trail (`/api/v1/audit/events/`, `/{id}/` and `/export/`) and the posts by session and by signal. It describes the two-step answers of `/api/v1/auth/token/`, states the rate limits and the HTTP 429 answer, and names the real servers (§10.1). Every list accepts `page_size` (up to 100; the audit list up to 200).

\newpage

# 11. Low-level design

## 11.1 Data model

![Figure 8. Data model](data-model.png){width=100%}

Most domain tables inherit `BaseModel`: a UUID primary key and indexed `created_at` and `updated_at` time stamps. User accounts, two-step sign-in tables and author suppressions use integer keys; audit events use a UUID key and their own `occurred_at` time.

| Table (model) | Key fields | Relations | Personal data | Retention class |
|:--------------------------|:----------------------------------------------|:------------------------------|:---------------|:-----------------|
| `admin_users` (AdminUser) | email (unique, the user name), names, password hash, active flag, staff and superuser flags, last login, last login IP | creator; roles through `user_roles` | Yes (staff) | Account lifetime |
| `roles`, `module_permissions`, `user_roles` | role code, name, level; module, list of actions; user, role, primary flag, active flag, assigned by | role 1:N permissions; user N:M role | Indirect | Configuration |
| `mfa_totp_devices`, `mfa_recovery_codes` | encrypted TOTP secret, confirmation time, last used step, failed attempts, lock time; salt, code hash, used time | 1:1 and 1:N with the user | Yes (staff) | Until reset |
| `audit_events` (AuditEvent) | occurred_at, actor, actor email, action, outcome, method, path, status code, target type and ID, IP address, user agent, details | actor (kept as email if the user is deleted) | Yes (staff) | 400 days (at least 366) |
| `audit_seals` (AuditSeal) | sealed_at, first and last event time, last event ID, number of events, digest, previous hash, hash (unique) | each seal chained to the previous one by hash | No | Kept for good |
| `listening_sessions` | name, description, flow type, status, configuration, start and end times, error | created by a user; 1:1 flow execution | Indirect | `DATA_RETENTION_DAYS` |
| `flow_executions` | flow type, status, current step, completed steps with times, progress, configuration, Django-Q2 task ID, error and error step | 1:1 session; optional schedule; initiated by a user | Indirect | With its session |
| `flow_schedules` | name, flow type, configuration, frequency, time of day (UTC), weekday or day of month, active flag, overlap policy, paired Django-Q2 schedule ID, last and next run | 1:N executions | No | Until deleted |
| `news_articles` | article ID (unique), title, description, content (empty when the source gives no full text), source, URL, publication time, category (one of the eight neutral values for new articles, CL-48; flow configurations and schedules holding older values are mapped to them when a flow runs), keywords, image URL, raw data (since CL-45 only the service name and the request ID; articles stored earlier keep the provider's record, §13 O-12) | N:1 session | Rarely (public figures) | With its session |
| `social_posts` | post ID (unique per platform and session), platform, text, author ID, handle and display name, time, URL, engagement, hashtags, mentions, raw data (since CL-45 only the service name and the request ID; posts stored earlier keep the provider's full record, which can include the author's follower count and an Instagram location tag, and their text still begins with the "@author on X" line, §13 O-12). With the social data provider (C-08 P2) the post ID is the post URL, the author ID is empty when the provider gives none and, for X, the display name repeats the handle | N:1 session; optional N:1 signal | **Yes** (handles, display names; text may reveal sensitive data) | With its session; erasure on request |
| `signals` | keyword, hashtag, source, status, relevance, sentiment and confidence and breakdown, dominant emotion and breakdown, post count, metadata | N:1 session; 1:N posts | Indirect (aggregates; example extracts, §13 O-6) | With its session |
| `analysis_results` | type (signal discovery, sentiment, narrative), sentiment and emotion aggregates, narratives, themes, entities, discovered keywords, hashtags and topics, summary, raw result (with the service, task, model alias and build that produced it, CL-46; §11.4) | N:1 session | Derived | With its session |
| `enrichment_results` | type (profile, thread), platform, target (handle or URL), profile or thread data, counts, verification, influence score, raw result | N:1 session; optional N:1 post | **Yes** (profiling) | With its session; feature off |
| `keyword_watchlists` | name, keywords, regular expressions, flag type, base severity, active flag, notification emails | 1:N flags | Staff emails | Until deleted |
| `content_flags` | flag type, source (AI or keyword), confidence, severity, matched terms, metadata (AI reason) | N:1 post; optional N:1 watchlist; N:M alerts | Linked to a post | With its post |
| `alerts` | signal, session, flag type, severity, bucket date, flag count, status, acknowledged and resolved by and when, resolution note, last emailed band | N:M flags; optional signal and session | Indirect | `DATA_RETENTION_DAYS` |
| `reporting_report` | name, template, format, status, configuration, content (JSON), error | optional session; created by a user | Possibly (report content) | `DATA_RETENTION_DAYS`; erasure on request |
| `author_suppressions` | platform, handle (lower case), reason, time | none | Yes (handle) | Kept while the objection stands |
| Django-Q2 tables, cache table, JWT outstanding and blacklisted tokens | queue entries, task results, schedules; cache entries; token records | none | Token records name the user | Managed by the libraries |

Uniqueness rules enforced by the database: `audit_seals.hash`; `news_articles.article_id`; (`post_id`, `platform`, `listening_session`) on posts; (`signal`, `flag_type`, `bucket_date`) on alerts; (`platform`, `handle`) on suppressions; (`user`, `role`) on role assignments; (`role`, `module`) on module permissions.

Indexes for the time-ordered lists and the aggregates (migration `listening/0005_performance_indexes`, 22 November 2026): `social_posts` by publication time, newest first, and by creation time; `news_articles` by creation time.

## 11.2 Flow engine

The engine is in `flows/engine/`.

- **`FlowContext`** (a dataclass) carries data between steps: the execution, session and user IDs; the flow configuration; lists of news articles, discovered signals, social posts and enrichment results; sentiment and narrative results; and a list of errors (`add_error(step, message, details)`).
- **`FlowStep`** declares a step: `name`, `execute` (a function from context to context), `description`, `optional` (default false) and `depends_on` (names of steps that must have completed).
- **`BaseFlow`** holds the ordered steps (`_setup_steps()` in each flow) and runs them in `execute(context)`. `AutonomousSentinelFlow` has six steps; `DirectedSentinelFlow` has the last four (from social listening). Each flow also validates its configuration (`validate_context`).

`BaseFlow.execute` works as follows:

1. Load the `FlowExecution`. If its status is not `pending`, stop: a flow never runs twice. Otherwise mark the execution and its session `running` with the start time.
2. For each step, in order:
   a. ask `FlowStateManager.is_terminated()` whether the execution has been cancelled or failed from outside; if so, stop before the step;
   b. check that every step in `depends_on` has completed;
   c. record the step as the current step and run it;
   d. on success, add `{step, completed_at}` to the completed steps and update the progress (completed ÷ total × 100);
   e. on error, record it in the context. An optional step is then treated as completed and the flow continues. A required step marks the execution and its session `failed`, with the step and the message, and the flow stops.
3. Re-read the status. Unless the execution was terminated meanwhile, mark it and its session `completed`.

Statuses (`core.enums.FlowStatus`): `pending` → `running` → `completed`, `failed` or `cancelled`. The last three are terminal.

**`FlowStateManager`** (`flows/engine/state.py`) provides: `can_initiate` (no active flow on the session), `can_cancel` (only pending or running flows), `get_progress_summary` (status, steps, progress, times, error), `terminate_flow` (removes the queued Django-Q2 task if it is still waiting; marks the execution `cancelled` with the reason and the step it was on, so a running flow stops at the next step boundary), `is_terminated` (status `cancelled` or `failed`), `cleanup_stale_executions(timeout_hours)` (marks executions still running after the given time as failed, with the step they were on; not scheduled: an operator runs it, D-07 runbook R-10), and statistics.

A step that is running when its flow is terminated finishes its current work; the flow then stops before the next step. A flow stopped by the worker's 3,600 s time limit or by a worker restart stays `running` until it is terminated or marked failed by the stale-flow clean-up (D-07 runbook R-10). A flow that fails with an unexpected error outside a step is marked `failed` by the runner's error handler. Both paths have called the execution's `fail` method correctly since 22 November 2026 (known defect KD-08, C-01, closed; automated test, C-05).

To add a step: write a module in `flows/tasks/` with `execute_step(context) -> context`, and add a `FlowStep` to the relevant flow's `_setup_steps()`. A new step that calls a new external service is a change to integrations and is notified to NITDA before it is implemented (C-02).

## 11.3 Integration client and services

- **Client** (`integrations/client.py`): `SocialApiClient`, built on httpx, one per process (`get_client()`, rebuilt when the settings change). It reads `BEESOFT_SOCIAL_API_URL` and `BEESOFT_SOCIAL_API_KEY` and raises `ServiceConfigurationError` when either is missing. Every call sends the client key as `Authorization: Bearer`, a new `X-Request-ID` and `User-Agent: project-sentinel/<version>`; `POST` bodies are JSON without empty fields. Timeouts: 75 s for news and social search (`BEESOFT_SOCIAL_API_TIMEOUT`), 330 s for AI, 210 s for scraping, 5 s for the status request; 5 s to connect. Retries, error mapping and logging: §7.2.
- **Interfaces** (`integrations/base/`): `NewsProviderInterface` (`fetch_latest`, `fetch_by_query`), `SocialListeningProviderInterface` (`search_twitter`, `search_instagram`), `AIAnalysisProviderInterface` (`discover_signals`, `analyze_sentiment`, `analyze_narrative`) and `ScrapingProviderInterface` (`scrape_profile`, `scrape_thread`). All inherit `BaseProvider`, which binds a service to the client; its `health_check()` asks the service's `GET /v1/status` whether the capability is enabled for this deployment and working.
- **Services** (since CL-42): `NewsService`, `SocialService` and `ScrapingService` (`integrations/services/`) and `AIAnalysisService` (`integrations/ai/analysis.py`) implement the interfaces over the client (operations in §7.1). `NewsService` holds the eight neutral news categories, the map from older stored values (for example `business` to `economy`) and the country rule (lower case; empty means `ng`), and asks for at most 10 articles a request (one page of the news provider). Each article and post keeps as raw data only the service name and the request ID.
- **Normalised data classes**: `NewsArticleData`; `SocialPostData` with `EngagementMetrics`; `SignalDiscoveryResult` with topics; `SentimentResult` with aspects, emotions, flags and `post_index`; `NarrativeResult` with themes and entities; `ScrapedProfileData`; `ScrapedThreadData` with replies. They are unchanged by the move to the BeeSoft Social API, so the flow steps are too.
- **Registry** (`integrations/registry.py`): `ProviderRegistry().get_news_provider()`, `get_social_provider()`, `get_ai_provider()` and `get_scraping_provider()` each return a new service bound to the process's client (a new AI service per step, because it records which model answered). They raise `ServiceConfigurationError` when the service is not configured.
- **Errors** (`integrations/exceptions.py`): `SocialApiError` (a subclass of `IntegrationError`) and its subclasses `ServiceConfigurationError`, `ServiceAuthError`, `CapabilityDisabledError`, `RateLimitError`, `APIResponseError`, `ServiceUnavailableError` and `ServiceTimeoutError` (§7.2).
- **Contract tests** (`integrations/tests/`): the service's published request and response examples are copied into `integrations/tests/contract/`; tests parse every example with the services and check that Sentinel sends only the fields the examples use (the service rejects any other). No test can reach a real service: `manage.py test` forces the address and key empty, and tests answer through a stub transport (`integrations/testing.py`).

To add or change a capability: change the BeeSoft Social API's contract first (its `docs/openapi.json` and examples, in its own repository), copy the examples into `integrations/tests/contract/`, then adapt the client and the services here. Sentinel never calls a provider directly and installs no provider SDK. A change of the provider behind a capability, or of where the service runs, is made in the service by BeeSoft, disclosed in C-08 and notified in advance (C-08 §6.1; C-02).

## 11.4 AI processing

Governance, model documentation and evaluation are in B-05. The design points are:

- **Prompts** are in `integrations/ai/prompts.py`, versioned in git and unchanged byte for byte by the move to the BeeSoft Social API. The sentiment prompt carries a neutrality instruction, added on 22 November 2026 after the first fairness evaluation.
- **Structured output**: each request to the BeeSoft Social API (`POST /v1/ai/generate`) carries the task, the prompt and a JSON response schema (pydantic models in `integrations/ai/schemas.py`, with value ranges of 0 to 1). The service passes the prompt through unchanged, runs it on the model named by the alias, and returns the answer with the alias and build that produced it. The prompts, the schemas and the clean-up of the answers stay in Sentinel; the service only runs the model.
- **Sentiment in requests of 10 posts**. Each post is numbered; each answer carries the post number; answers are paired with posts by that number, never by list position. Answers with a missing, out-of-range or repeated number are dropped, so a skipped post can never shift results onto another author's post.
- **Clean-up of discovered terms**: entries holding several terms are split; duplicates are removed regardless of case; a hashtag must be one word of 2 to 40 Latin letters (accented letters included, as in Yoruba, Igbo and Hausa), digits or underscores; a keyword at most 60 characters and 8 words. Anything else is treated as a malformed answer and dropped, so it never becomes a signal or a wasted search.
- **Minimisation**: the prompt for posts carries the post number, the platform and the text only: never the author's handle, display name or Sentinel's IDs (verified by automated tests). A leading "@handle on X" (or Instagram) line is dropped from the text before any AI request.
- **Correction (CL-45).** Until 2 December 2026 the social data provider (C-08 P2) returned each post with an invented title of the form "@author on X" (or Instagram), which Sentinel stored at the start of the post text. So the author's handle reached the AI provider inside the post text, although version 1.0 of this document said it was never sent (the prompt had carried no separate author field since 22 November 2026). Now the BeeSoft Social API always removes that title, and Sentinel drops such a leading line before any AI request, which also covers posts stored earlier (implemented and verified locally: 0 of 427 posts collected through the service began with an author line). Staging runs the earlier release, with the earlier behaviour, until the integration release is deployed (§1).
- **Flag threshold**: a content-flag probability of 0.5 or more becomes a content flag (`AI_FLAG_THRESHOLD`).
- **Model selection** (`AIAnalysisService.model_for(task)`): Sentinel names a model only by one of the BeeSoft Social API's immutable aliases (`bsa-ai-1`, `bsa-ai-2`; B-05 names the model behind each). First match wins: the alias given to `evaluate_ai --model`; `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL` or `SENTINEL_AI_NARRATIVE_MODEL`; `SENTINEL_AI_MODEL`. All are empty by default; then no model is sent and the service uses the client's default for the task (`bsa-ai-1` for every client, the default model since 22 November 2026, chosen with the evaluation harness, B-05). The service refuses an unknown alias (HTTP 422, reason `unknown_model`). A per-task alias lets NITDA use, for example, a more consistent model for sentiment only. A change of alias, in Sentinel or of a client's default in the service, is a model change: evaluated, notified (C-08 §6.1) and logged (C-02).
- **Traceability**: every stored AI result (signal discovery, sentiment, narrative) records in its raw result `"ai": {"service": "beesoft-social-api", "task", "model": <alias>, "build": <12-character fingerprint>}`, plus the list of models when more than one answered in one step (CL-46). The build changes when the provider serves another version under the same alias, so an analysis can always be attributed to a model after models change (verified locally: every analysis result of the end-to-end runs recorded `bsa-ai-1` and its build).
- **Evaluation harness**: `python manage.py evaluate_ai` measures accuracy, fairness (counterfactual variants), output quality, repeatability and drift on fixed evaluation sets in `integrations/evaluation/data/` (B-05, C-05). Since 2 December 2026 it runs through the BeeSoft Social API and evaluates an alias (`--model <alias>` for a candidate, before it is pinned); its report names the service, the alias and the build; results are in `compliance/evidence/ai-eval/<date>_<alias>/`.

## 11.5 Alerting pipeline and severity

There are two ways a content flag is raised:

- **Keyword flag**: at ingestion, `flag_post_with_keywords` matches the post's text against every active watchlist (keywords as case-insensitive substrings; regular expressions with case-insensitive search; an invalid expression is ignored). Since CL-45 a keyword written as "@handle" also matches the post's author (case-insensitive), so a watched account's own posts are flagged now that the author's handle is no longer part of the text. One flag per matching watchlist, with the matched terms.
- **AI flag**: in the sentiment step, `flag_ai_post` creates a flag for each of hate speech, harassment and incitement whose probability is 0.5 or more, with the model's short reason (up to 500 characters).

**Severity** (`alerts/severity.py`), a score from 0 to 100:

- AI flag: base weight × (0.5 + 0.5 × confidence), with base weights incitement 80, hate speech 65, harassment 55;
- keyword flag: the watchlist's base severity (default 50);
- plus 1 point per 100 engagements on the post, at most 20;
- plus 5 points per other flag type already on the post, at most 15;
- capped at 100.

| Band | Score | Email |
|:-----------|:---------|:----------------------------------------------|
| Low | 0-39 | None |
| Medium | 40-59 | When the alert reaches the band |
| High | 60-79 | When the alert reaches the band |
| Critical | 80-100 | When the alert reaches the band |

**Alerts.** `materialize_alert` finds or creates the alert for (signal, flag type, today's UTC date), which the database keeps unique, adds the flag, updates the flag count and raises the alert's severity to the flag's when higher. When the alert's score is 40 or more and its band is higher than the band last emailed, it queues `send_alert_email`. The email goes to the union of the watchlists' notification lists for keyword alerts, otherwise to `ALERT_NOTIFICATION_EMAILS`. After a successful send, the alert records the band, so an email is sent again only when the band rises. Because the band is recorded only after the send, several flags that join the same alert before then can each queue an email (known defect KD-09, C-01; the fix records the band when the email is queued).

**Lifecycle**: `new` → `acknowledged` → `resolved` or `dismissed`, by Analysts and above, with the user and time recorded and an optional resolution note. Operators and Administrators manage watchlists.

## 11.6 Two-step sign-in and audit (summary; details in B-03)

**Two-step sign-in.** TOTP (RFC 6238), 6-digit codes from an authenticator app, issuer name `NITDA-SMTAP`. Required for every Administrator (`MFA_REQUIRED_ROLE_LEVEL` = 40) and superuser; optional for others (Account & security page). A code is accepted for the current 30-second step or one step either side, and only once (replays refused). Five wrong codes in a row lock the step for 15 minutes. Ten one-time recovery codes are issued at enrolment and kept only as salted SHA-256 hashes. Challenge tokens are signed, expire after 5 minutes and stop working when the user's password changes. The authenticator secret is encrypted with `FIELD_ENCRYPTION_KEY`. Another administrator, or the `reset_mfa` command on the server, can reset a user who lost the device; the user then enrols again.

**Audit trail.** `AuditMiddleware` records every API request that changes data (POST, PUT, PATCH, DELETE) and every download or export. Sign-in, two-step and sign-out steps are recorded by their views with more detail (the email tried, the step). Administrator commands (`erase_author`, `reset_mfa`) and the retention purge record their own events. Each event holds: time, actor and actor email, action (`<resource>.<action>`, for example `flows.initiate`), outcome (success; denied for 401 and 403; failure for other errors), method, path, status code, target type and ID, client IP address (as the edge saw it), user agent and details. Recording never breaks the request it describes. The model refuses updates and deletions. On PostgreSQL, a trigger refuses UPDATE (except detaching a deleted user), DELETE of rows younger than 365 days, and TRUNCATE (verified on 22 November 2026). Administrators view and filter the trail in the console and export it as CSV; the export is itself recorded.

**Tamper evidence (hash chain).** Every 10 minutes the worker seals the events recorded since the last seal (`audit/seals.py`; schedule "Audit seal"). A seal covers the events older than one minute, in order of time and ID (at most 50,000 per seal). Its digest is a SHA-256 hash over a canonical JSON form of each event (every recorded field; the actor's email rather than the actor link, which is cleared when a user is deleted). Its hash is SHA-256 over the previous seal's hash, the digest, the position of the last event and the number of events, so each seal is chained to the one before it (the first to a fixed starting value). Seals are stored in `audit_seals`, which is append-only in the model and protected on PostgreSQL by a trigger that refuses UPDATE, DELETE and TRUNCATE. A database lock lets only one sealing run work at a time, so the chain cannot fork. The command `manage.py verify_audit_chain` (with `--seal`, it first seals pending events) recomputes every link and digest from the events: an event changed, removed or inserted after it was sealed breaks its seal, and a changed seal breaks every later link. The command exits with an error at the first broken seal and names it. Events removed by the retention purge are reported as purged, not as tampering. The command prints the latest seal hash, which operators record outside the platform each month, so that even a rewrite of the whole chain would be detected (D-07 runbook R-18). Tested on PostgreSQL on 22 November 2026: the triggers refused changes to events and seals, and a change to a sealed event made by a superuser with the trigger disabled was reported by the check as a broken seal (C-05).

## 11.7 Retention, erasure and suppression

| Job | Code | Schedule | What it deletes | Record |
|:------------------------|:------------------------------------------------|:------------------|:-----------------------------------------------|:-----------------------|
| Collected data | `listening.retention.purge_expired_collections`; command `purge_collected_data` (option `--dry-run`) | Daily 03:00 UTC | Sessions older than `DATA_RETENTION_DAYS` (not pending or running) with their articles, posts, flags, signals, analysis and enrichment results and flow record; reports and alerts of the same age. Value 0: nothing | Audit event `data.retention_purge` with counts |
| Audit events | `audit.tasks.purge_expired_events`; command `purge_audit_events` | Daily 02:30 UTC | Events older than `AUDIT_RETENTION_DAYS`, never fewer than 366 days; seals are never deleted | Log line; the trigger refuses rows younger than 365 days; the chain check reports purged seals |
| Erasure of one author | `listening.retention.erase_author`; command `erase_author` with `--platform` and `--handle` (options `--suppress`, `--reason`, `--requested-by`, `--dry-run`) | On request | The author's posts (and the flags on them), enrichment results about the author, stored reports whose content names the handle | Audit event `data.erase_author` with counts, suppression flag and reason |
| Suppression | `author_suppressions` | Each social-listening run | Posts by suppressed authors are never stored, and are left out of the run's later steps, so their text never reaches the AI provider | Set by `erase_author --suppress` |
| Backups | `backup` service | Daily 01:30 UTC | Dumps older than 14 days | Service log |

Deleted data stays in the backups until those age out (14 days). After any restore, erasures made after the backup's date must be applied again (D-07 runbook R-05).

## 11.8 Scheduling

- **Flow schedules** (`FlowSchedule`): a flow type and configuration (the same shape as a manual flow) plus a cadence in UTC: daily at a time; weekly on a weekday (0 = Monday) at a time; or monthly on day 1 to 28 at a time. Each active schedule has a paired Django-Q2 schedule (function `run_scheduled_flow`, type daily, weekly or monthly, repeating) whose next run Sentinel computes. Pausing a schedule removes the pair; resuming recreates it. Overlap policy: `skip_if_running` (default: a fire is skipped while an execution from the same schedule is pending or running) or `queue_anyway`. `run_now` fires once at once. Each fire creates a new session named after the schedule and the time, and records the last and next run times for the console.
- **System schedules**, created by migrations: "Audit seal" (every 10 minutes), the audit purge (daily, 02:30 UTC) and the collected-data purge (daily, 03:00 UTC). The database backup runs in its own container at 01:30 UTC, outside Django-Q2.
- **Missed schedules** (worker down) are skipped, not replayed. All times are UTC; Nigeria is UTC+1 (WAT).

## 11.9 Reporting

Report templates: session summary (needs a session), signal analysis (a signal), sentiment report (a session) and trend report (a number of days). Formats: JSON, CSV and PDF. A report is generated synchronously inside the request (bounded by the 180 s request timeout), stored as JSON content and rendered on download. PDF rendering escapes all text taken from collected data, so post text cannot inject markup. CSV output neutralises formula cells. Dashboard and analytics endpoints compute aggregates (keywords, platforms, engagement, top authors, timeline, trending signals, sentiment trends) in `reporting/aggregators.py`.

**Performance** (changed on 22 November 2026, after the first load test; results in D-03): the aggregates are computed in the database (counts and sums in SQL, no longer post by post in Python) and each result is kept in the shared cache for `DASHBOARD_CACHE_SECONDS` (60 seconds in production; 0 turns the cache off), the same for every user, so many analysts opening the dashboard at once cost one computation a minute. The most-engaged posts (`GET /api/v1/posts/top_engaged/`) are ranked in SQL on PostgreSQL instead of loading the whole period into Python. The sessions list counts each session's posts and articles within the page's own query. Posts and articles are indexed by time (§11.1).

## 11.10 Configuration, logging and error handling

- **Settings modules**: `development` (SQLite, debug, browsable API; the default of `manage.py`, also used by the automated tests) and `production` (used by every container in staging and production). `production` refuses to start without `DJANGO_SECRET_KEY`, `FIELD_ENCRYPTION_KEY`, `SENTINEL_HOSTNAME` and the database password. It sets debug off, allowed hosts to the hostname, secure and HTTP-only cookies, HSTS, `X-Frame-Options: DENY`, the shared database cache, JSON-only rendering, the rate limits, the proxy count (`SENTINEL_NUM_PROXIES`), the dashboard cache and the worker settings of §5.3. It refuses a `BEESOFT_SOCIAL_API_URL` that is not `https://` (plain `http://` only for localhost or a single-label Docker network alias), because the client key travels with every request. Every setting it reads is passed to the containers by `deploy/compose.yaml` (since 22 November 2026 also the rate limits, the two-step issuer, HSTS, the HTTPS redirect, the extra CORS origins, the dashboard cache and the proxy count; since 2 December 2026 the BeeSoft Social API's address, defaulting to `https://social-api.beesoft.com.ng`, its client key and the model alias pins), except the BeeSoft Social API timeouts, which follow the service's contract (§7.1). The full settings reference is in D-07.
- **Logging**: every process logs to standard output, collected by Docker (20 MB × 10 files per container). Level `SENTINEL_LOG_LEVEL` (INFO). The HTTP client libraries (httpx, httpcore, urllib3, requests) log at WARNING only, so their request lines never reach the logs. Sentinel's client of the BeeSoft Social API logs the method, path, status, error code and reason and the request ID of a failed call: never request or response bodies, search terms or the client key. gunicorn's access log records the client address, the request line, status, size and duration, never headers, so tokens never reach the logs.
- **Errors**: failures of the BeeSoft Social API are raised as subclasses of `IntegrationError` with fixed, neutral messages that never name a provider (§7.2), and handled per step (§6.4); flow failures as `FlowExecutionError` with the step; API errors follow §10.2.

\newpage

# 12. Design decisions

| Decision | Reason | Consequence |
|:-------------------------------------|:---------------------------------------------|:---------------------------------------------|
| One VM with Docker Compose | NITDA provides a VM; the whole stack is one kit that NITDA ITD can operate | No horizontal scaling or automatic failover; availability through restart, backups and restore (D-12) |
| Django-Q2 with the PostgreSQL queue | No message broker to run and secure | Queue throughput bounded by the database; adequate for flows that take minutes |
| Shared database cache | Worker statistics and the cached dashboard aggregates shared by every API process without Redis | A small load on the database |
| Images built on the server from the bundle | One artefact carries code and kit; no image registry needed | The VM needs build-time access to Docker Hub, PyPI, npm, Alpine mirrors and Google Fonts (or NITDA mirrors); builds use the VM's resources |
| Console and API on one origin | No cross-origin access for the browser | The console is built for one hostname (`NEXT_PUBLIC_API_URL`) |
| JWT bearer tokens | Stateless API; no CSRF exposure on the API | Tokens live in the browser's storage; mitigations in B-03 |
| One integration service, the BeeSoft Social API, behind the service interfaces (since CL-42) | Sentinel holds one client key per environment and no provider key; one contract, neutral errors and one status entry; the providers behind it can change without a change to Sentinel's code or flow steps | Every flow depends on BeeSoft's service and on BeeSoft's server in Helsinki, through which production data passes in transit (C-08 P0; D-06); BeeSoft is NITDA's processor for the service, which needs a processor agreement before production (§13 O-11); a change of the provider behind a capability is notified in advance (C-08 §6.1) |
| Synchronous report generation | Simple; reports are small | Long reports are bounded by the 180 s request timeout |
| Enrichment off by default | Author profiling is high-risk processing under the NDPA 2023 | Deep Trace remains a preview until the DPIA decides; the BeeSoft Social API also refuses scraping for every client |
| AI through an API; no training | No training data or model weights to hold | Dependence on the provider's model lifecycle, managed through immutable model aliases and evaluation before any change (§7.2, §11.4) |

# 13. Open items and known limitations

| Ref | Item | Owner | Target |
|:-----|:----------------------------------------------------------------------------------|:------------------|:-----------------|
| O-1 | **Closed on 22 November 2026.** The OpenAPI file lacked implemented endpoints and some responses. It now describes every implemented route (94 paths), the two-step answers, the rate limits and the real servers (§10.4). Since the same day every list accepts `page_size` (up to 100; the audit list up to 200), as the file describes. | BeeSoft | Done |
| O-2 | **Closed on 22 November 2026.** The signal-level enrichment action (`POST /api/v1/signals/{id}/enrich/`, the console's Enrich button on a signal) did not check `ENRICHMENT_ENABLED`. It now does: the API refuses the request while the switch is off (HTTP 409), and a task queued earlier does nothing (automated tests, C-05). As a second safeguard, since CL-42 Sentinel holds no key of the enrichment provider, and the BeeSoft Social API refuses scraping for every client key until the DPIA approves enrichment (§2.4) | BeeSoft | Done |
| O-3 | The default model changed on 22 November 2026, after evaluation, ahead of the AI provider's shutdown (on 1 December 2026) of the model then in use; the change is entered in the change log as CL-09 (C-02). Since CL-46 that model is reached as alias `bsa-ai-1` (B-05 names it). Evaluated through the BeeSoft Social API on 2 December 2026 against the baseline of 22 November 2026: accuracy 98.8% (macro-F1 0.988), the same label as the baseline for 80 of 80 seed posts (PSI 0.000), repeatability 100%, no systematic flip; but three of five fairness dimensions are below the proposed target on the largest gap between group means (target at most 0.10): ethnicity 0.223, state 0.162, party 0.106. None of the evaluated models meets every proposed fairness target; sentiment is used only in aggregates and alerts are always reviewed by analysts; further mitigations are planned in B-05 | BeeSoft | — |
| O-4 | The enrichment provider's X thread scraper that the BeeSoft Social API would use (C-08 P4) no longer exists; X thread enrichment would fail if enrichment were switched on | BeeSoft | Before any approval of enrichment |
| O-5 | **Closed on 22 November 2026.** With TLS mode `off`, NITDA's load balancer adds a third proxy in front of the API, which counted two. The proxy count is now a setting, `SENTINEL_NUM_PROXIES` (2 by default); in mode `off` it is set to 3, so that the audit trail and the rate limits see the client's address rather than the balancer's (D-07 §5.9) | BeeSoft | Done |
| O-6 | `erase_author` does not remove short post extracts (up to 200 characters, without the author's handle) kept as examples in signal sentiment and emotion summaries, nor model-written supporting evidence in narrative results | BeeSoft | — |
| O-7 | One VM, no standby; disaster-recovery arrangement | NITDA decision (B-02, D-12) | — |
| O-8 | Platform terms for X and Instagram data obtained through a third-party API | NITDA and BeeSoft (B-04) | — |
| O-9 | Residency and transfer basis for the BeeSoft Social API (Finland, in transit), the providers behind it (C-08, P1 to P3) and Resend; the DPO's decision on production data in transit through Finland (alternative to record: an instance of the service in Nigeria) | NITDA decision (B-02, D-06) | — |
| O-10 | Deployment of the move to the BeeSoft Social API (implemented and verified locally, §1): advance notice N-01 to the Desk Officer; DNS for `social-api.beesoft.com.ng`; read-only checks on BeeSoft's server; then a staging release of the deploy kit alone, the service's deployment, and Sentinel's integration release to staging. Each step needs BeeSoft's explicit go-ahead | BeeSoft | After notice N-01 |
| O-11 | Before production uses the BeeSoft Social API: the NITDA–BeeSoft processor agreement (Procurement and Legal); the DPO's decision on transit through Finland (O-9); ITD's outbound rule from the production VM to `social-api.beesoft.com.ng` (HTTPS); then the `sentinel-production` client key, issued by BeeSoft at the production gate | NITDA decision; BeeSoft (client key) | Before the Go-Live Gate |
| O-12 | Records stored before CL-45 keep the provider's raw record (articles and posts; for posts it can include the author's follower count and an Instagram location tag), and posts keep the "@author on X" line at the start of their text; older error texts, AI provenance and category values are also unchanged. `manage.py scrub_integration_history` replaces the stored values (dry run on a copy of the development database: 23,822 values to change); it does not change post text. Not applied anywhere; `--apply` only on request, after a backup | BeeSoft (applied only on request) | — |

# 14. Inputs needed from NITDA

- NITDA ITD (ITSA&G): the ATSC catalogue (§9).
- NITDA ITD: the distribution and version of the VM operating system (§9.1).
- NITDA ITD: the Docker Engine and Compose plugin versions on NITDA's VM (§9.1).
- NITDA (A-06): the Resend plan to be bought (§9.4). The news, social data and AI plans are BeeSoft's, as account holder behind the BeeSoft Social API (C-08).
- NITDA DPO (D-06): whether the DPIA approves enrichment, and so whether the BeeSoft Social API may ever grant scraping to the production client (§2.4).
- NITDA Procurement and Legal, the DPO and ITD: the decisions of open item O-11 (processor agreement, transit through Finland, outbound rule) (§8.1, §13).
- NITDA: target dates for open items O-7, O-8, O-9 and O-11 (§13).
- NITDA ITD (B-02) and NITDA's backup custodian: the production hostname, TLS mode and backup storage, and the backup
  custodian's `age` public key (§8.1; placeholders in `deploy/environments/production.env`).
