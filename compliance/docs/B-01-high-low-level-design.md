---
ref: B-01
title: High-Level and Low-Level Design
item: High-level and low-level design (C4 diagrams, data flows, integration map, technology stack mapped to the ATSC, API specification)
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# 1. Purpose and scope

This document is the Contractor's design pack for checklist item B-01 (DSGF reference Ph2 B). It describes Project Sentinel, the NITDA Social Media Trends Analytics Platform (AI), as built on 22 November 2026. It covers the system context, the containers and the components (C4 model), the data flows, the integration map, the deployment views, the declared technology stack and the API specification. It then gives the low-level design: data model, flow engine, provider registry, alerting, two-step sign-in and audit, retention and scheduling.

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

Related documents: A-09 Data Inventory, Classification and DPIA Screening; B-02 Hosting Options and Data-Residency Record; B-03 Security Design and Threat Model; B-05 AI Governance; B-06 Software Requirements Specification; C-04 SBOM Report; D-06 DPIA; D-07 Technical Documentation (deployment manual and runbooks); D-12 Operational Readiness Pack.

Status words follow the convention of the whole pack: **implemented and verified** (with the evidence), **implemented** (not yet verified in production), **planned** (owner, date) and **NITDA decision**.

Sources: the backend repository (`project_sentinel`), the web console repository (`project-sentinel-web`), the deploy kit (`deploy/`), the settings modules (`project_sentinel/settings/base.py` and `production.py`) and the verification run of 22 November 2026 on a local production-mode stack (test and security evidence: C-05, D-05).

# 2. System overview

## 2.1 What the platform does

Sentinel monitors public digital discourse in Nigeria for NITDA. It ingests news, uses AI to find the topics people discuss, collects public social-media posts that match those topics, and analyses the posts for sentiment, emotion, narratives and harmful content. Analysts review the resulting alerts, dashboards and reports. Each monitoring run is a **Sentinel Flow**, executed by a background worker.

- **Autonomous flow**: news ingestion (NewsData.io) → AI signal discovery (Gemini: keywords, hashtags, topics) → social listening (API Direct: X and Instagram posts that match the signals) → sentiment, emotion and content flags (Gemini) → narrative analysis (Gemini) → enrichment (optional; switched off, §2.4).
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
| System (`system/`) | Health, service status, metrics |
| Integrations (`integrations/`) | Provider interfaces, registry, providers, AI prompts and schemas, AI evaluation harness |
| Web console (`project-sentinel-web`) | Dashboard, Sessions, Flows, Schedules, Signals, Alerts, Analytics, Reports, Deep Trace, Users, Audit Log, System, Account & security |

## 2.4 Scope boundaries as built

- **Platforms**: X and Instagram only (`SocialPost.platform`). Facebook, YouTube and TikTok are Phase II scope, subject to platform access (B-04).
- **Deep Trace** (author-network analysis) is a Phase II capability. Its console page is a preview with static sample data. It is not connected to collected data. The page carries no on-screen "preview" label; its sample data names real public figures with illustrative "threat levels"; its "Add Target" form is inactive; and its avatars load from DiceBear in the viewer's browser. The page is kept as it is in the Phase I console. BeeSoft recommends changing it before further demonstrations; the decision is BeeSoft's and the Product Owner's (D-06, M5).
- **Enrichment** (author profiles, follower counts and threads, scraped through Apify; the back end of Deep Trace) is high-risk profiling under the NDPA 2023. It is switched off platform-wide (`ENRICHMENT_ENABLED`, default off) until the NITDA DPO approves it in the DPIA (D-06). The switch holds both the flow's enrichment step and the signal-level "Enrich" action (§13, item O-2, closed). Production should also hold no Apify key until the DPIA approves enrichment (D-07 §5.3).
- **AI**: Sentinel trains no model. It calls the Google Gemini API with prompts kept in the repository (B-05).

## 2.5 Design principles

1. One origin: the console and the API share one hostname, so the browser needs no cross-origin access.
2. One way in: only the front door publishes ports; everything else is reachable only inside the stack.
3. Long work in the background: flows, emails and purges run in the worker, so the API stays responsive.
4. Replaceable providers: every external service sits behind an interface and a registry (§11.3).
5. Data minimisation by design: the AI never receives author handles; alert emails carry no post text and no author.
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
| NewsData.io | External system | News search | Search terms and country `ng` out; articles back | Implemented |
| API Direct | External system | Search of public X and Instagram posts | Keywords and hashtags out; public posts back | Implemented |
| Google Gemini Developer API | External system | AI analysis | Article extracts, post text and platform out; JSON results back | Implemented |
| Apify | External system | Profile and thread scraping for enrichment | Author handles and post URLs out; profiles and threads back | Off (§2.4) |
| Resend | External system | Alert email delivery | Recipient addresses and alert metadata out | Implemented |
| Alert recipients | Person | Receive alert emails | Severity, flag type, date, count, alert ID | Implemented |
| Let's Encrypt | External system | TLS certificate for the edge (TLS mode `auto` only) | Hostname | Production option |
| NITDA ITD infrastructure | External system | VM, DNS, network, TLS option, backup storage | Hosting; backup copies | NITDA decision (B-02) |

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

**Networks and volumes.** All services share the project's internal network. Only the gateway joins the external network `edge`, where the front door reaches it as `sentinel-gateway:8080`. The database is never on the `edge` network. Volumes: `db-data` (database), `static` (Django static files, written by `migrate`, read-only for the gateway), `edge-data` and `edge-config` (edge certificates and state). Host folders: `/opt/sentinel/backups` (dumps) and, in TLS mode `files`, `/opt/sentinel/tls` (read-only).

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
| core | Enumerations (flow status and type, platform, flag type, severity band, module, action, role level) and constants | none | none |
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
| system | Health, service status, host metrics | none | `/api/v1/system/`, `/health/` |
| integrations | Provider interfaces, registry, providers, prompts, output schemas, evaluation harness | none | none |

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
| `signals.tasks.enrich_signal_posts` | `POST /api/v1/signals/{id}/enrich/` (Analyst and above), only while `ENRICHMENT_ENABLED` is on; otherwise the API refuses the request (HTTP 409) | Scrapes author profiles and threads through Apify; a task queued before the switch was turned off does nothing |
| `audit.tasks.seal_pending_events` | Schedule "Audit seal", every 10 minutes | Seals the audit events recorded since the last seal into the hash chain (§11.6) |
| `audit.tasks.purge_expired_events` | Daily schedule, 02:30 UTC | Deletes audit events older than the audit retention (at least 366 days) |
| `listening.retention.purge_expired_collections` | Daily schedule, 03:00 UTC | Deletes collected data older than `DATA_RETENTION_DAYS` (0: nothing) |

Worker settings in production: 2 worker processes (`Q_CLUSTER_WORKERS`); one task taken from the queue at a time; at most as many tasks held as there are workers; 3,600 s time limit per task; a task whose worker process died comes back after 4,200 s; one attempt per task; failed tasks are recorded, not redelivered; schedules missed while the worker was down are skipped, not replayed.

## 5.4 Web console

The console is a Next.js 16 application (React 19), built into a standalone Node.js server. It uses the App Router: the sign-in page in `(auth)`, and every signed-in page under `(dashboard)`, whose layout checks the session and redirects to the sign-in page when it is invalid. One HTTP client (axios) adds the bearer token, refreshes it when the API answers 401 or 403, and returns the user to the sign-in page when the refresh fails. State is kept in zustand stores; forms use react-hook-form with zod validation; charts use recharts; the flow view uses three.js. The console hides functions the user's role lacks, using the role and permissions in the token's claims. The API enforces every check on the server regardless. Sign-out asks the API to revoke the refresh token, then discards the tokens. Known console defects of Phase I are listed in C-01 and planned for the Phase II backlog, to be fixed before UAT; among them, the System page shows fixed sample values and calls no API, so it is not used for monitoring (KD-03): availability probes use `/api/v1/system/health/` (§10.2).

\newpage

# 6. Data flows

This section describes how data moves through the platform. The data inventory, classification and personal-data assessment are in A-09 and D-06.

![Figure 4. Data flows](data-flow.png){width=100%}

## 6.1 Overview

| Ref | Data flow | Trigger | Main stores | External calls |
|:-----|:-----------------------------------|:-------------------------------|:-----------------------------|:-------------------------|
| DF1 | Sign-in | User | `admin_users`, MFA tables, `audit_events`, token tables | none |
| DF2 | Flow initiation | Operator, or a schedule | `listening_sessions`, `flow_executions`, task queue | none |
| DF3 | Flow execution (six steps) | Worker | Collection and results tables | NewsData.io, API Direct, Gemini (Apify off) |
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

Each step receives the shared `FlowContext`, reads the database, calls providers through the registry (§11.3), writes its results and returns the context. The table lists the steps in order. The directed flow starts at social listening.

| Step | Inputs | Processing | Outputs (tables) | External call: data out → data back | On failure |
|:--------------|:-----------------|:-------------------------------------|:------------------|:-----------------------------|:-------------------|
| 1. `news_ingestion` (autonomous) | Configuration: categories, keywords, country `ng`, up to 50 articles | One call per category and per keyword; without either, the latest Nigerian news; duplicates removed by article ID | `news_articles` (new articles only) | NewsData.io: category or search term, country, page size up to 10 → articles (title, description, content, source, URL, date, category, keywords, image URL, raw record) | Each failed call is recorded in the context and the step continues; a missing key fails the flow |
| 2. `signal_discovery` (autonomous) | The first 20 articles: title, description, content | Gemini proposes up to 20 keywords, 10 hashtags and topics with relevance; malformed terms are dropped; the top 10 keywords and top 10 hashtags become signals (source `ai_discovered`) | `analysis_results` (signal discovery), `signals` | Gemini: titles and content extracts of up to 500 characters → JSON | AI failure: up to 10 capitalised words from news titles become signals (source `news_extracted`); the failure is recorded |
| 3. `social_listening` (both) | Discovered signals; configured keywords and hashtags (stored as manual signals) | For each term, X search and Instagram search; duplicates removed; posts by suppressed authors neither stored nor passed to the later steps, so their text never reaches the AI provider; each new post matched against active keyword watchlists | `social_posts`, `signals`, `content_flags`, `alerts` | API Direct: one search term per call → public posts (post URL used as ID, text, author handle and display name, time, engagement counts, hashtags, mentions, language, raw record) | Each failed call is recorded and the step continues; a missing key fails the flow |
| 4. `sentiment_analysis` (both) | Up to 500 posts of the session, grouped by signal, up to 50 per signal | Gemini in requests of 10 posts; per post: sentiment and confidence, aspects, emotion vector (anger, joy, sadness, surprise), content-flag probabilities (hate speech, harassment, incitement), a short reason; results paired with posts by post number; per-signal and session aggregates; flags at probability 0.5 or more become content flags | `signals` (sentiment, emotion, breakdowns, post count), `analysis_results` (sentiment), `content_flags`, `alerts` | Gemini: post number, platform and text (never the author handle) → JSON | A failed signal is recorded and skipped; the step continues |
| 5. `narrative_analysis` (both) | Up to 20 article extracts (500 characters) and up to 50 posts | Gemini identifies dominant narratives, themes with prevalence and supporting evidence, entities with mention counts, and a summary | `analysis_results` (narrative) | Gemini: extracts, post platform and text → JSON | A failed result is stored with the error; the step continues |
| 6. `enrichment` (both; optional) | Posts of the session | Runs only when `ENRICHMENT_ENABLED` is on and the flow allows it: profiles of up to 5 authors whose post engagement is at least 100; threads of up to 3 posts with at least 10 replies; influence score 0-1 | `enrichment_results` | Apify: author handle or post URL → profile or thread | Optional step: failures never fail the flow. Switched off platform-wide |

## 6.5 DF4: alerting

1. Social listening matches each new post against the active keyword watchlists (case-insensitive substrings and regular expressions). A match creates a content flag of source `keyword`.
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
| Settings and secrets | `/opt/sentinel/state/sentinel.env`, root only (mode 0600) | Provider keys sent once over SSH |
| Browser and platform | Access token in the browser's storage | HTTPS (TLS at the edge, or at NITDA's load balancer in mode `off`), HSTS |
| Platform and providers | Provider-side, per the providers' terms (§7) | HTTPS |

\newpage

# 7. Integration map

![Figure 5. Integration map](integration-map.png){width=100%}

## 7.1 External services: interface and authentication

| Service | Purpose | Protocol and interface | Authentication | Status |
|:---------------|:------------------|:-----------------------------------------------------|:--------------------|:----------------|
| NewsData.io | News ingestion | HTTPS REST through the `newsdataapi` client 0.1.29 (latest news, news search) | API key, which the client sends in the request URL | Implemented |
| API Direct | X and Instagram post search | HTTPS `GET https://apidirect.io/v1/twitter/posts` and `/v1/instagram/posts` with httpx 0.28.1 | API key in the `X-API-Key` header | Implemented |
| Google Gemini Developer API | Signal discovery, sentiment, emotion, flags, narratives | HTTPS through the `google-genai` client 1.56.0; JSON output constrained by a response schema | API key | Implemented; model set by `GEMINI_MODEL` (code default `gemini-3.5-flash-lite`), with optional per-task models (§11.4) |
| Apify | Enrichment: profiles and threads | HTTPS through `apify-client` 2.3.0; runs of the actors `apidojo/twitter-user-scraper`, `apidojo/twitter-scraper`, `apify/instagram-profile-scraper`, `apify/instagram-post-scraper` | API token | Off (`ENRICHMENT_ENABLED`); §13 O-4 |
| Resend | Alert email | HTTPS API through `django-anymail` 13.0 | API key | Implemented; production needs NITDA's account and a verified sending domain |
| Let's Encrypt | Edge certificate (TLS mode `auto`) | ACME, managed by Caddy; validation on ports 80 and 443 | ACME account managed by Caddy | Production option |
| NITDA load balancer | TLS termination in TLS mode `off` | HTTP to the edge with `X-Forwarded-Proto: https` | Network trust (private address ranges) | Production option; needs `SENTINEL_NUM_PROXIES` = 3 (§13 O-5, closed) |

## 7.2 External services: data and failure handling

| Service | Data sent | Data received | Failure handling and limits |
|:---------------|:------------------------------------|:------------------------------------|:-------------------------------------------------|
| NewsData.io | Category or search term, country `ng`, page size (up to 10) | Articles and their fields; raw record kept | Client errors become integration errors; each failed call is recorded in the flow context and the step continues; a missing key fails the flow. In production its client's log is silenced because its messages carry the request URL with the key. The free plan is labelled for testing and personal projects; production needs a paid plan (A-06). Its terms require attribution: the console's dashboard news card shows "Powered by NewsData.io API"; PDF reports that list news articles do not yet (A-05 F-07, open) |
| API Direct | One search term per call; one page; sort order (X) | Public posts with author handle and display name, engagement counts, hashtags, mentions | HTTP 429 raises a rate-limit error (no automatic retry); other HTTP errors raise an API error; 30 s timeout; each failure recorded, step continues. Provider limits: 5,000 requests per hour per address and 10 concurrent requests per endpoint |
| Google Gemini | Prompts with article titles and extracts (up to 500 characters each); post number, platform and text; never author handles | JSON matching the schema | 120 s timeout per request; up to 3 retries with exponential back-off (2, 4, 8 s) on HTTP 429 or `RESOURCE_EXHAUSTED`; other errors raise; each step has its own fallback (§6.4). Paid tier: prompts and responses are not used to improve Google's products; kept 55 days for abuse monitoring. No data-residency commitment (B-02) |
| Apify | Author handle or post URL | Profile (counts, verification, bio, location, website) or thread (replies and their authors) | Per-item failures logged; the flow step is optional. Processing primarily in the EU and the US |
| Resend | Recipient addresses (watchlist list, or `ALERT_NOTIFICATION_EMAILS`); subject and body with alert metadata only | Acceptance of the message | A failed send is recorded as a failed task and not retried; the alert is not marked as emailed, so the next band rise sends again. Account data stored in the US. API limit: 10 requests per second per team |

The system status endpoint (`/api/v1/system/status/`, Administrators) reports each provider as configured or not configured (key present). It makes no call to the provider.

**Model lifecycle.** Google shuts down `gemini-2.5-flash` on 1 December 2026 and then routes its requests to `gemini-3.5-flash-lite`, at the same price ($0.30 input, $2.50 output per million tokens). On 22 November 2026, after evaluating the candidate models with the platform's evaluation harness (B-05; results in `compliance/evidence/ai-eval/`), BeeSoft changed the code default to `gemini-3.5-flash-lite`, so the change is made deliberately rather than by Google's routing. Staging used `gemini-2.5-flash` until then. The model is a setting (`GEMINI_MODEL`, and optionally one model per task); a later change of model is a configuration change, evaluated first and notified to NITDA before it is made (§13 O-3; D-07 runbook R-09).

**Platform terms.** Collection through a third-party data API does not remove the platforms' own terms. X makes content available to a government end user only on an Enterprise plan and prohibits surveillance and monitoring uses without its written approval; Meta prohibits automated collection and surveillance uses. Written platform confirmations are checklist item B-04.

## 7.3 Provider abstraction

Each capability has an interface in `integrations/base/`, and the active provider per capability is chosen in `settings.PROVIDER_CONFIG`: `news` = `newsdata`, `social` = `apidirect`, `ai` = `gemini`, `scraping` = `apify`. Flow steps ask the registry for "the news provider" or "the AI provider" and receive normalised data classes. A provider can therefore be replaced (for example, an official platform API as the B-04 fallback) without changing the flow steps (§11.3).

\newpage

# 8. Deployment views

## 8.1 Production: NITDA Linux VM with Sentinel's own front door

![Figure 6. Production deployment on NITDA's VM](deployment-production.png){width=100%}

Production is one Linux VM in NITDA's infrastructure in Nigeria (B-02), running Docker Engine with the Compose v2 plugin. The deploy kit runs `compose.yaml` and `compose.standalone.yaml` together (`SENTINEL_FRONT_DOOR=standalone`). The `edge` service publishes ports 80 and 443 and forwards to the gateway. Nothing else on the host is changed.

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

![Figure 7. Staging deployment on BeeSoft's server](deployment-staging.png){width=100%}

Staging runs on BeeSoft's infrastructure: a Hetzner Cloud server in Helsinki, Finland (location hel1), Ubuntu 26.04 LTS, 2 vCPU, about 4 GB RAM and a 75 GB disk, shared with BeeSoft's EFMS UAT stack. Its address is https://sentinel.beesoft.com.ng. It is for development testing and demonstration only. It is not for operational use and holds no NITDA live data. It uses BeeSoft's provider accounts.

The server's only front door on ports 80 and 443 is the EFMS stack's Caddy, which holds the Let's Encrypt certificates. Sentinel is served through it by a small hook in two EFMS files: the Caddyfile imports `/etc/caddy/sites.d/*.caddy`, and EFMS's Caddy mounts `/opt/edge/sites.d` and joins the `edge` network. Sentinel's site file sends `sentinel.beesoft.com.ng` to `sentinel-gateway:8080`. Every deploy validates the complete new configuration in throwaway containers before it touches EFMS, and puts everything back if EFMS's own site stops answering.

## 8.3 Staging and production compared

| Aspect | Staging | Production |
|:------------------|:---------------------------------------------|:---------------------------------------------|
| Owner and location | BeeSoft; Hetzner Cloud, Helsinki, Finland | NITDA; NITDA ITD VM in Nigeria |
| Purpose | Development testing, demonstration | Operational use, after clearance and the Go-Live Gate |
| Data | Test data only | NITDA's live data |
| Front door | EFMS's Caddy (shared), Let's Encrypt | Sentinel's `edge`; TLS mode chosen by NITDA |
| Provider accounts and keys | BeeSoft's | NITDA's own |
| Container sizes | Defaults (shared server) | Raised for a dedicated VM |
| Backup encryption | Optional | Required, from the first backup (`SENTINEL_BACKUP_AGE_RECIPIENT` in `production.env`) |
| Deploy command | `bash deploy/deploy.sh staging` | `bash deploy/deploy.sh production` |
| Code, images, settings module | Same deploy kit, same images, `project_sentinel.settings.production` | Same |

## 8.4 Release and deployment process (summary)

The deployment manual is in D-07. In short:

1. `deploy/make_bundle.sh`, on the deployer's workstation (macOS or Linux; it works with the `tar` of either), packs both repositories into one archive. It includes committed files and changes that git does not ignore; never `.env` files, databases, `node_modules` or build output. The file `BUNDLE` records both commits; a version ending in `-dirty` contains uncommitted changes. The script refuses a bundle that would carry secrets or local data.
2. `deploy/deploy.sh <environment>` uploads the bundle over SSH. The first time, or with `--keys`, it also sends the named provider and email keys into a root-only file. The first time it also passes the front door, the TLS mode and the backup public key to `setup.sh`, so that the first backup is already encrypted. It starts the server-side step detached from the connection and streams its log.
3. On the server, `setup.sh` (first time) or `update.sh` (every later time), one at a time under a lock: unpack (the replaced code is kept in `previous/`) → merge settings, generating missing secrets once → build the images one by one while the running version keeps serving → run `migrate`; **if it fails, the run stops and the running version is untouched** → restart every service on the new images → wait until each is healthy → write the release's SBOMs → check the administrator account → (staging) check the front-door hook → wait until `/login` and `/health/` answer over HTTPS.
4. The SBOMs are copied back to the workstation, into `compliance/evidence/releases/<version>/sbom/` (C-04).

Rollback re-runs `update.sh` with one of the last three bundles. Migrations are not reversed.

\newpage

# 9. Technology stack and ATSC mapping

The approved technology standards catalogue (ATSC) is not public, and ITD has not yet shared it with BeeSoft. Each component is therefore declared below with its version, its licence and its category. The column "ATSC mapping" gives the category; the ATSC entry is added once ITD shares the catalogue. Versions are those pinned in the repositories on 22 November 2026: `requirements.txt` and the frozen lock `constraints.txt` (Python), `package-lock.json` (console) and the Dockerfiles. Base-image tags such as `python:3.13-slim-bookworm` move to the latest patch release when an image is rebuilt; the exact version of every package in every image of a release is in that release's SBOM (C-04).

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
| newsdataapi | 0.1.29 | MIT | NewsData.io client | Integration client: pending |
| httpx | 0.28.1 | BSD-3-Clause | HTTP client (API Direct) | Integration client: pending |
| google-genai | 1.56.0 | Apache-2.0 | Gemini client | AI service client: pending |
| pydantic | 2.12.5 | MIT | Schemas for structured AI output | Data validation library: pending |
| apify-client | 2.3.0 | Apache-2.0 | Apify client | Integration client: pending |
| reportlab | 4.4.3 | BSD-style (ReportLab open-source licence) | PDF reports | Document generation: pending |
| psutil | 7.2.1 | BSD-3-Clause | Host metrics | Monitoring library: pending |
| pyotp | 2.12.1 | MIT | TOTP (two-step sign-in) | Identity and authentication library: pending |
| segno | 1.6.6 | BSD-3-Clause | QR codes for enrolment | Utility library: pending |
| cryptography | 50.0.2 | Apache-2.0 or BSD-3-Clause | Fernet field encryption | Cryptographic library: pending |

The lock `constraints.txt` pins 52 packages in total (these and their transitive dependencies, for example asgiref, sqlparse, PyJWT, requests and urllib3). The image installs exactly these versions.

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
| Google Gemini Developer API | Model `gemini-3.5-flash-lite` (code default since 22 November 2026; `gemini-2.5-flash` before, shut down on 1 December 2026); paid tier | AI analysis | AI service (SaaS): pending; residency: B-02 |
| NewsData.io API | Plan chosen by NITDA | News ingestion | Data service (SaaS): pending |
| API Direct | Pay per request | Social data (X, Instagram) | Data service (SaaS): pending; platform terms: B-04 |
| Apify | Only if the DPIA approves enrichment | Enrichment scraping | Data service (SaaS): pending |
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

The API is specified in OpenAPI 3.1.0 in `docs/openapi.yaml` (version 1.0.0 of the specification, 94 paths, 17 tags; updated on 22 November 2026 to describe every implemented route). Its servers are NITDA's production (the host name is a variable, assigned by NITDA ITD), BeeSoft's staging and the development server; it states the rate limits of §10.2. The file is delivered with this document, and an identical copy is kept in the console's repository for its developers. The DAST scan of C-03 uses the same file to drive an authenticated scan of every operation.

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
| `news_articles` | article ID (unique), title, description, content, source, URL, publication time, category, keywords, image URL, raw record | N:1 session | Rarely (public figures) | With its session |
| `social_posts` | post ID (unique per platform and session), platform, text, author ID, handle and display name, time, URL, engagement, hashtags, mentions, raw record (with API Direct the post ID is the post URL, the author ID is empty and, for X, the display name repeats the handle) | N:1 session; optional N:1 signal | **Yes** (handles, display names; text may reveal sensitive data) | With its session; erasure on request |
| `signals` | keyword, hashtag, source, status, relevance, sentiment and confidence and breakdown, dominant emotion and breakdown, post count, metadata | N:1 session; 1:N posts | Indirect (aggregates; example extracts, §13 O-6) | With its session |
| `analysis_results` | type (signal discovery, sentiment, narrative), sentiment and emotion aggregates, narratives, themes, entities, discovered keywords, hashtags and topics, summary, raw result (with the provider and model that produced it) | N:1 session | Derived | With its session |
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

## 11.3 Provider registry

- **Interfaces** (`integrations/base/`): `NewsProviderInterface` (`fetch_latest`, `fetch_by_query`), `SocialListeningProviderInterface` (`search_twitter`, `search_instagram`), `AIAnalysisProviderInterface` (`discover_signals`, `analyze_sentiment`, `analyze_narrative`) and `ScrapingProviderInterface` (`scrape_profile`, `scrape_thread`). All inherit `BaseProvider`: a `ProviderConfig` (API key, optional base URL, timeout 30 s, retries 3, extra options), `_validate_config()`, `health_check()` and `from_settings()`, which reads the provider's key from the settings and refuses to build the provider without it.
- **Normalised data classes**: `NewsArticleData`; `SocialPostData` with `EngagementMetrics`; `SignalDiscoveryResult` with topics; `SentimentResult` with aspects, emotions, flags and `post_index`; `NarrativeResult` with themes and entities; `ScrapedProfileData`; `ScrapedThreadData` with replies.
- **Registry** (`integrations/registry.py`): `ProviderRegistry` is a single shared object. `IntegrationsConfig.ready()` registers the providers at start-up (`newsdata`, `apidirect`, `gemini`, `apify`). `get_news_provider()`, `get_social_provider()`, `get_ai_provider()` and `get_scraping_provider()` resolve the name from `PROVIDER_CONFIG`, build the provider once per process and cache it. An unknown name raises `ProviderNotFoundError`.
- **Errors** (`integrations/exceptions.py`): `IntegrationError`, `ProviderConfigurationError`, `ProviderNotFoundError`, `RateLimitError`, `APIResponseError`.

To add or replace a provider: implement the interface; register it in `integrations/apps.py`; select it in `PROVIDER_CONFIG`; add its key to the settings, to the containers' environment in `deploy/compose.yaml` and to the key list of `deploy/deploy.sh`; disclose the provider (C-08) and notify the change (C-02).

## 11.4 AI processing

Governance, model documentation and evaluation are in B-05. The design points are:

- **Prompts** are in `integrations/ai/prompts.py`, versioned in git. The sentiment prompt carries a neutrality instruction, added on 22 November 2026 after the first fairness evaluation.
- **Structured output**: each request sets a JSON response schema (pydantic models in `integrations/ai/schemas.py`) with value ranges of 0 to 1.
- **Sentiment in requests of 10 posts**. Each post is numbered; each answer carries the post number; answers are paired with posts by that number, never by list position. Answers with a missing, out-of-range or repeated number are dropped, so a skipped post can never shift results onto another author's post.
- **Clean-up of discovered terms**: entries holding several terms are split; duplicates are removed regardless of case; a hashtag must be one word of 2 to 40 Latin letters (accented letters included, as in Yoruba, Igbo and Hausa), digits or underscores; a keyword at most 60 characters and 8 words. Anything else is treated as a malformed answer and dropped, so it never becomes a signal or a wasted search.
- **Minimisation**: the prompt for posts carries the post number, the platform and the text only. The author's handle is never sent (verified by an automated test).
- **Flag threshold**: a content-flag probability of 0.5 or more becomes a content flag (`AI_FLAG_THRESHOLD`).
- **Model selection**: each task asks the provider for its model (`GeminiProvider.model_for(task)`): `GEMINI_DISCOVERY_MODEL`, `GEMINI_SENTIMENT_MODEL` or `GEMINI_NARRATIVE_MODEL` when set, otherwise `GEMINI_MODEL`, otherwise the code default `gemini-3.5-flash-lite` (since 22 November 2026; chosen with the evaluation harness, B-05). A per-task model lets NITDA use, for example, a more consistent model for sentiment only.
- **Traceability**: every stored AI result (signal discovery, sentiment, narrative) records in its raw result the provider, the model and the task that produced it, so an analysis can always be attributed to a model after models change.
- **Evaluation harness**: `python manage.py evaluate_ai` measures accuracy, fairness (counterfactual variants), output quality, repeatability and drift on fixed evaluation sets in `integrations/evaluation/data/` (B-05, C-05).

## 11.5 Alerting pipeline and severity

There are two ways a content flag is raised:

- **Keyword flag**: at ingestion, `flag_post_with_keywords` matches the post's text against every active watchlist (keywords as case-insensitive substrings; regular expressions with case-insensitive search; an invalid expression is ignored). One flag per matching watchlist, with the matched terms.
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

- **Settings modules**: `development` (SQLite, debug, browsable API; the default of `manage.py`), `testing` (SQLite test database, tasks run inline) and `production` (used by every container in staging and production). `production` refuses to start without `DJANGO_SECRET_KEY`, `FIELD_ENCRYPTION_KEY`, `SENTINEL_HOSTNAME` and the database password. It sets debug off, allowed hosts to the hostname, secure and HTTP-only cookies, HSTS, `X-Frame-Options: DENY`, the shared database cache, JSON-only rendering, the rate limits, the proxy count (`SENTINEL_NUM_PROXIES`), the dashboard cache and the worker settings of §5.3. Every setting it reads is passed to the containers by `deploy/compose.yaml` (since 22 November 2026 also the rate limits, the two-step issuer, HSTS, the HTTPS redirect, the extra CORS origins, the dashboard cache and the proxy count). The full settings reference is in D-07.
- **Logging**: every process logs to standard output, collected by Docker (20 MB × 10 files per container). Level `SENTINEL_LOG_LEVEL` (INFO). The HTTP client libraries log at WARNING only, because their request lines can carry provider keys; the NewsData.io client is silenced. gunicorn's access log records the client address, the request line, status, size and duration, never headers, so tokens never reach the logs.
- **Errors**: provider failures are raised as `IntegrationError` and handled per step (§6.4); flow failures as `FlowExecutionError` with the step; API errors follow §10.2.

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
| Provider interfaces and a registry | Providers can be replaced without changing the flow steps | Each adapter must normalise its provider's data |
| Synchronous report generation | Simple; reports are small | Long reports are bounded by the 180 s request timeout |
| Enrichment off by default | Author profiling is high-risk processing under the NDPA 2023 | Deep Trace remains a preview until the DPIA decides |
| AI through an API; no training | No training data or model weights to hold | Dependence on the provider's model lifecycle (§7.2) |

# 13. Open items and known limitations

| Ref | Item | Owner | Target |
|:-----|:----------------------------------------------------------------------------------|:------------------|:-----------------|
| O-1 | **Closed on 22 November 2026.** The OpenAPI file lacked implemented endpoints and some responses. It now describes every implemented route (94 paths), the two-step answers, the rate limits and the real servers (§10.4). Since the same day every list accepts `page_size` (up to 100; the audit list up to 200), as the file describes. | BeeSoft | Done |
| O-2 | **Closed on 22 November 2026.** The signal-level enrichment action (`POST /api/v1/signals/{id}/enrich/`, the console's Enrich button on a signal) did not check `ENRICHMENT_ENABLED`. It now does: the API refuses the request while the switch is off (HTTP 409), and a task queued earlier does nothing (automated tests, C-05). As a second safeguard, production keeps `APIFY_API_KEY` empty until the DPIA approves enrichment (D-07 §5.3) | BeeSoft | Done |
| O-3 | The default model changed on 22 November 2026 from `gemini-2.5-flash` (shut down by Google on 1 December 2026) to `gemini-3.5-flash-lite`, after evaluation. The change is entered in the change log as CL-09 (C-02). None of the evaluated models meets every proposed fairness target; sentiment is used only in aggregates and alerts are always reviewed by analysts; further mitigations are planned in B-05 | BeeSoft | — |
| O-4 | The Apify actor `apidojo/twitter-scraper` no longer exists; X thread enrichment would fail if enrichment were switched on | BeeSoft | Before any approval of enrichment |
| O-5 | **Closed on 22 November 2026.** With TLS mode `off`, NITDA's load balancer adds a third proxy in front of the API, which counted two. The proxy count is now a setting, `SENTINEL_NUM_PROXIES` (2 by default); in mode `off` it is set to 3, so that the audit trail and the rate limits see the client's address rather than the balancer's (D-07 §5.9) | BeeSoft | Done |
| O-6 | `erase_author` does not remove short post extracts (up to 200 characters, without the author's handle) kept as examples in signal sentiment and emotion summaries, nor model-written supporting evidence in narrative results | BeeSoft | — |
| O-7 | One VM, no standby; disaster-recovery arrangement | NITDA decision (B-02, D-12) | — |
| O-8 | Platform terms for X and Instagram data obtained through a third-party API | NITDA and BeeSoft (B-04) | — |
| O-9 | Residency and transfer basis for Gemini, Resend and API Direct | NITDA decision (B-02, D-06) | — |

# 14. Inputs needed from NITDA

- NITDA ITD (ITSA&G): the ATSC catalogue (§9).
- NITDA ITD: the distribution and version of the VM operating system (§9.1).
- NITDA ITD: the Docker Engine and Compose plugin versions on NITDA's VM (§9.1).
- NITDA (A-06): the NewsData.io and Resend plans to be bought (§9.4).
- NITDA DPO (D-06): whether the DPIA approves enrichment, and so the use of Apify (§9.4).
- NITDA: target dates for open items O-7, O-8 and O-9 (§13).
- NITDA ITD (B-02) and NITDA's backup custodian: the production hostname, TLS mode and backup storage, and the backup
  custodian's `age` public key (§8.1; placeholders in `deploy/environments/production.env`).
