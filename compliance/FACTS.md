# Fact base for the DSGF compliance pack

Verified facts about the platform and the engagement, as of **2 December 2026** (issue 1.1; issue 1.0 was of
22 November 2026), for whoever drafts or reviews the documents in `compliance/docs/`. Every document must agree with
this file; when the code changes, update this file first. Sources are the code in this repository (branch
`refactor/beesoft-social-api`) and the web console's repository, the BeeSoft Social API's repository
(`beesoft_social_api`: README, deploy kit, CHANGELOG, `ops/`), the deploy kit (`deploy/`), test and scan evidence
(`compliance/evidence/`), the checklist (`compliance/research/dsgf-checklist-v1.0.txt`) and the research notes
(`compliance/research/references.md`, with sources and dates). It names the providers and models
behind the BeeSoft Social API, which C-08 discloses; other documents name them only where §13 allows.

## 1. The engagement

| Item | Fact |
|---|---|
| Engagement reference | NITDA/ITD/DSGF-ENG/NSMTAP/2026 (file names use `NITDA-ITD-DSGF-ENG-NSMTAP-2026_<Ref>_v<version>`) |
| Project | NITDA Social Media Trends Analytics Platform (AI) Development, **Phase II** (ToR June 2026; six-month agile delivery). The checklist's title says "Phase I"; its project field says Phase II. |
| Contractor | **BeeSoft** (Phase II contractor). Project Manager: §12. Contract number and start date: not yet supplied by BeeSoft (left out of the documents until then; §12). |
| Phase I assets | Today's platform, "Project Sentinel" (backend `project_sentinel`, web console `project-sentinel-web`), delivered in Phase I: X (Twitter) and Instagram integrated; news ingestion; AI signal discovery, sentiment, emotion, narrative; alerts; reports. |
| Product Owner | Engr. Usman Badamasi (Head, Digital Solutions Management, ITD) |
| NITDA Desk Officer | Dr. Adamu Sani, Information Technology Department (single channel for every submission) |
| Reviewers | ITSA&G Division, ITD (architecture review 15 working days; Go-Live Gate 10 working days); NITDA DPO (classification, DPIA); Procurement and Legal; Director, ITD (DSGF Gate Owner) |
| DSGF position | Phase 1 Conceptualisation passed; Phase 2 Pre-Clearance granted with conditions (closed during development); Phase 3 Clearance due before deployment |
| Checklist | v1.0, 20 November 2026, ITSA&G Division. 45 items: A-01..A-09, B-01..B-08, C-01..C-08, D-01..D-13, E-01..E-07 |
| Submission rule | Editable (Word) and PDF, named with engagement reference, item Ref and version; only through the Desk Officer |
| Incidents | Security or supply-chain incidents notified to NITDA within 24 hours |
| Changes | Any change to scope, design, hosting, data categories or integrations notified in writing before implementation. The move to the BeeSoft Social API (C-02 CL-42 to CL-50): advance notice N-01 of 2 December 2026 (C-08 §6.1), to be sent to the Desk Officer before implementation on staging (not yet sent) |

## 2. Environments

| | Staging | Production |
|---|---|---|
| Owner / location | BeeSoft's infrastructure: Hetzner Cloud server (Helsinki, Finland; hel1), Ubuntu 26.04 LTS, 2 vCPU, ~4 GB RAM, 75 GB disk, shared with BeeSoft's EFMS UAT stack (and, once deployed, the BeeSoft Social API) | NITDA's infrastructure, in Nigeria: Linux VM(s) with Docker, provided by NITDA ITD |
| Address | https://sentinel.beesoft.com.ng | `[production hostname from NITDA]` |
| Purpose | Development testing and demonstration; **not for operational use or NITDA's live data** | Operational use, after the DS Clearance Certificate and the Go-Live Gate |
| Front door | EFMS's Caddy (shared), Let's Encrypt | Sentinel's own edge (Caddy); TLS: Let's Encrypt, NITDA certificate files, internal CA, or behind NITDA's load balancer |
| Deploy | `bash deploy/deploy.sh staging` | `bash deploy/deploy.sh production` (placeholders in `deploy/environments/production.env` until ITD provides host, address, access) |
| Keys | From the integration release: the BeeSoft Social API client key `sentinel-staging` (issued by BeeSoft at the staging deploy; `.env.staging`) and BeeSoft's email (Resend) keys. Until then staging runs the earlier release on BeeSoft's provider keys | The BeeSoft Social API client key `sentinel-production` (issued by BeeSoft at the production gate; `.env.production`) and NITDA's own email (Resend) account. Since CL-44 production holds no provider account of its own: news, social data and AI come through the BeeSoft Social API on BeeSoft's accounts (v1.0's "NITDA's own provider accounts" is superseded) |
| BeeSoft Social API (§4, §6.1) | One instance (not yet deployed), on BeeSoft's Hetzner server in Helsinki (this staging server), at https://social-api.beesoft.com.ng; stateless | The same instance. Staging and production each have their own client key, capabilities, rate limits and daily quotas |

Same deploy kit, images and settings module (`project_sentinel.settings.production`) in both. The move to the BeeSoft
Social API is implemented and verified locally (§10); nothing is deployed yet: staging still runs the earlier release,
which calls the providers directly, until the integration release is deployed after notice N-01 and the rollout gates
(§10).

## 3. What the platform does (modules)

- **Sentinel Flows** (`flows/`): multi-step pipelines run by a background worker (Django-Q2).
  - *Autonomous flow*: news ingestion through the BeeSoft Social API (news provider, C-08 P3: NewsData.io) → AI signal
    discovery through the BeeSoft Social API (AI provider, P1: Gemini; keywords, hashtags, topics) → social listening
    through the BeeSoft Social API (social data provider, P2: API Direct; X and Instagram posts matching the signals)
    → sentiment, emotion and content flags (AI through the BeeSoft Social API, P1) → narrative analysis (the same) →
    enrichment (optional; off, and refused by the BeeSoft Social API; see §6.1 and §8).
  - *Directed flow*: the same from analyst-supplied keywords and hashtags.
  - Flows can be scheduled (daily/weekly/monthly; `FlowSchedule`), cancelled mid-run, and each run is a
    `FlowExecution` linked one-to-one to a `ListeningSession`.
  - News categories (CL-48): eight neutral values (politics, economy, security, social, technology, sports,
    entertainment, other); economy, security and social now filter (before, they were silently ignored). Older stored
    values are mapped (business → economy; crime → security; science → technology; health, education, environment,
    lifestyle, food, tourism → social; top, world, domestic → other). Country: lower-case ISO alpha-2; empty means
    `ng`. Articles without full text use the description (CL-49).
  - News volume: one news request per category and per keyword (one for the latest news when a flow has neither),
    each asking for `max_news_articles` (default 50) divided among them, **but never more than 10 articles**
    (`MAX_ARTICLES_PER_REQUEST`, since the code review of 2 Dec 2026: one page of the news provider, as before the
    move). A default run with neither categories nor keywords ingests at most 10 articles, not 50.
- **Integration** (`integrations/`): the client of the BeeSoft Social API (§4, §6.1); the AI prompts, response schemas
  and the clean-up of answers. Flow errors and the system status name the BeeSoft Social API, never a provider
  (fixed neutral wording; the service's own text goes only to the log).
- **Signals** (`signals/`): keywords/hashtags (manual, AI-discovered, news-extracted) with sentiment and emotion.
- **Alerts** (`alerts/`): content flags (AI: hate speech, harassment, incitement at probability ≥ 0.5; keyword
  watchlists with regex; since CL-45 an entry written as "@handle" also matches the post's author) grouped per signal,
  flag type and day into alerts with a severity 0-100; analysts acknowledge, resolve or dismiss; emails (Resend) for
  severity ≥ 40, re-sent only when the severity band rises. Emails carry severity, flag type, date, count, signal
  keyword or session name and the alert ID: **no post text, no author**.
- **Reporting** (`reporting/`): dashboard aggregates, analytics (keywords, platforms, engagement, authors, timeline),
  PDF and CSV reports and exports.
- **Users and access** (`users/`, `mfa/`): accounts, roles, two-step sign-in. **Audit** (`audit/`). **System** (`system/`):
  health and metrics.
- **Web console** (Next.js): Dashboard, Sessions, Flows, Schedules, Signals, Alerts, Analytics, Reports, Deep Trace,
  Users, Audit Log, System, Account & security. The dashboard's news attribution reads "News: BeeSoft Social API"
  (CL-47; it read "Powered by NewsData.io API" before).
- **Deep Trace** (author-network analysis): a **Phase II** capability. The console page is a **preview with static
  sample data** (`lib/mock/data/deep-trace.ts` in the console), not connected to collected data; it carries no on-screen
  "preview" label, its sample data names real public figures with illustrative "threat levels", it has an inactive
  "Add Target" form, and its avatars load from DiceBear in the viewer's browser. Kept as is in the Phase I console
  (BeeSoft's decision); a change before further demonstrations is recommended. Its back end (enrichment) is switched off
  platform-wide (§8) and refused by the BeeSoft Social API for every client (§6.1).
- **Known console defects (Phase I, open; C-01 KD list)**: the System page shows fixed sample values (it calls no API;
  not for monitoring); the dashboard's sentiment breakdown (22/35/43) and trend figures are fixed and "Platform
  Coverage" is an estimate; "Stop Flow" only clears the browser (Terminate on the session page cancels the run); the
  top-bar time range does nothing; lists show 20 items (only the audit list pages); the Signals platform filter does
  nothing; the "Engagement" figure is the relevance score ×100 twice; the alerts "Past 7 days" filter returns one day;
  alert emails can be sent twice. Sentiment is shown per post in the console as an indication; reporting uses aggregates.

## 4. Architecture and technology (versions as built)

Containers (Docker Compose, `deploy/compose.yaml`; production adds `deploy/compose.standalone.yaml`):

| Container | Image / base | Role |
|---|---|---|
| edge (production only) | `sentinel-edge` on caddy 2.11.9-alpine | Front door: TLS, ports 80/443 |
| gateway | `sentinel-gateway` on caddy 2.11.9-alpine | Routes `/api/`, `/health/` to api, `/static/` to files, the rest to web; blocks `/admin`, `/api-auth`; 10 MB body cap; security headers |
| web | `sentinel-web` on node 22 (bookworm-slim) | Next.js 16.4.6, React 19.2.3 console |
| api | `sentinel-api` on python 3.13-slim-bookworm | Django 6.0.10, DRF 3.18.3, simplejwt 5.5.1, gunicorn 23.0.0 (gthread, 2 workers × 4 threads) |
| worker | `sentinel-api` | Django-Q2 1.9.0 (flows, alert emails, schedules, retention purges) |
| migrate | `sentinel-api` | One-off per release: migrations, cache table, static files, `check --deploy` |
| db | `sentinel-db` on postgres:16.16-alpine | PostgreSQL 16 (psycopg 3.3.2); runs as `postgres`, no capabilities |
| backup | `sentinel-backup` on postgres:16.16-alpine + age | Nightly `pg_dump`, optional age encryption, 14 days kept |

Other libraries: httpx 0.28.1 (the BeeSoft Social API client), django-anymail 13.0 (Resend), reportlab 4.4.3 (PDF),
pyotp 2.12.1 and segno 1.6.6 (TOTP and QR), cryptography 50.0.2 (Fernet), pydantic 2.12.5 (AI response schemas),
psutil 7.2.1, django-filter 25.2, django-cors-headers 4.9.0, python-decouple 3.8. Removed on 2 Dec 2026 with the move to
the BeeSoft Social API (CL-42, CL-50): google-genai, newsdataapi and apify-client with their dependencies (14 pins);
`constraints.txt` refrozen from the api image on 2 Dec 2026 (38 packages). Console: axios 1.21,
zustand 5, zod 4.6, react-hook-form 7, recharts 3, radix-ui, tailwind, three.js. Full component lists: the SBOMs.
Security patches applied 22 Nov 2026 after the dependency scans: Django 6.0 → 6.0.10 and DRF 3.16.1 → 3.18.3 (pip-audit:
26 Django advisories (51 entries in the pre-patch report) and 5 DRF advisories, all fixed in these versions; the re-scan found DRF 3.17.2, the first
upgrade, still affected by 3, two of them unauthenticated denial of service, hence 3.18.3); console: Next.js 16.1.1 → 16.4.6, axios,
zod and transitive packages (npm audit: 1 critical, 7 high, 3 moderate → 0).

Hardening: the api, worker, migrate, web, gateway, backup and db containers run as non-root users with read-only root
file systems (writable `/tmp` only; the database also writes its data volume and its socket folder) and no Linux
capabilities (the database since CL-36: before, it started as root with Docker's default capabilities); the production
edge (writable certificate store; keeps only NET_BIND_SERVICE to bind 80/443) is the exception. Every container has `no-new-privileges` and a memory and CPU cap (staging defaults;
`SENTINEL_{DB,API,WORKER,WEB}_{MEMORY,CPUS}` for production; when raising the worker's memory, raise
`SENTINEL_WORKER_MEMORY_SWAP` above it). Only the front door publishes ports; json-file logs capped at 20 MB × 10 files
per container. Images are built on the server from the bundle, so the VM needs outbound HTTPS to the registries at each
release. The deploy kit needs root SSH on the server; it runs from macOS or Linux.

API: REST/JSON under `/api/v1/` (OpenAPI 3.1: `docs/openapi.yaml`, **94 paths** and 107 operations, every implemented
route, updated 2 Dec 2026: neutral `NewsCategory` values, the `beesoft_social_api` status entry, then checked against
the URL configuration and serializers the same day (§10, preparation of the repository); the console's copy is not yet
refreshed), JWT bearer tokens; lists page at 20 items, `?page_size=` up to 100 (audit list up to 200). No API root
page at `/api/v1/` and no `.json` suffix routes (since 2 Dec 2026). Health: `/health/` (liveness of the API process only; fixed version string) and
`/api/v1/system/health/` (checks the database; public, counts against the 30/min unauthenticated limit).

**Sentinel's side of the BeeSoft Social API** (since CL-42): `integrations/client.py` (`SocialApiClient`, httpx) sends
POST JSON requests with the client key as a bearer token and an `X-Request-ID`; it maps the service's error envelope
to neutral errors, never logs bodies or the key, and retries (after 5 s, then 10 s; three attempts in all) connect
errors, 502/503/504 without the service's error envelope and, since the code review of 2 Dec 2026, the service's own
short refusals given before it calls any provider, 503 `upstream_unavailable`/`busy` (every AI slot taken) and 429
`rate_limited`/`client_quota`, when their `Retry-After` is 30 s or less (waiting the longer of the two); never
`daily_quota`, `upstream_rate_limited` or any other answer with the envelope. Settings: `BEESOFT_SOCIAL_API_URL` (compose default
`https://social-api.beesoft.com.ng`; production settings refuse anything but `https://`, except localhost or a Docker
network alias), `BEESOFT_SOCIAL_API_KEY`, and timeouts of the service's budget plus 30 s: 75 s for news and social
(`BEESOFT_SOCIAL_API_TIMEOUT`), 330 s for AI, 210 s for scraping. The bounded budgets replace provider waits of up to
30 minutes (CL-49). The service's contract is its `docs/openapi.json` and `docs/examples/`; the examples are copied
into `integrations/tests/contract/`, where a test flags drift (against the service's own files when its repository is
checked out alongside).

**BeeSoft Social API** (BeeSoft's own repository `beesoft_social_api`, release 1.0.0 of 2 Dec 2026; §6.1): FastAPI
0.165.0 on Starlette 1.10.0, served by gunicorn 27.0.1 with **one** uvicorn 0.55.0 worker (uvicorn-worker 0.4.0), httpx
0.28.1, pydantic 2.12.5, pydantic-settings 2.16.3, google-genai 1.56.0 (the AI provider's SDK); 35 packages frozen in
its `constraints.txt`. Image `beesoft-social-api:local` on python 3.13-slim-bookworm (Debian security updates applied at
every build), uid/gid 10010, port 8080, not published: on the server the front door reaches it as
`beesoft-social-api:8080` on the host's `edge` network. Container (`deploy/compose.yaml`): read-only root with a tmpfs
`/tmp`, no Linux capabilities, `no-new-privileges`, 384 MB memory (no swap beyond it), 1 CPU, 256 processes,
`oom_score_adj` 500 (the kernel's first choice should the shared host run out of memory), a stop grace period of
130 s (graceful shutdown 120 s), json-file logs 5 × 20 MB, the image's health check (`/healthz` every 30 s). One
instance with one worker, because rate limits, daily quotas and AI concurrency (4 generations at a time across all
clients) live in that process's memory. Time budgets per request: news 45 s, social 35 s, AI 300 s (retries included),
scraping 180 s; past its budget a request ends with 504 `budget_exceeded`. Memory and connection bounds (since the
code review of 2 Dec 2026): at most 16 requests in flight per client (`BSA_CLIENT_CONCURRENCY`; one more gets 429
`rate_limited`/`client_quota`, `Retry-After` 2, before its body is read); at most 40 requests in flight for all clients
together (`BSA_TOTAL_CONCURRENCY`; one more gets 503 `upstream_unavailable`/`busy`, `Retry-After` 2, which Sentinel
retries); requests are counted, not connections, so idle keep-alive connections never block anyone; uvicorn's own
connection limit (256, idle connections included; past it a plain-text 503 without the envelope) is only a backstop;
the whole body within 30 s of the request's start (else 408 `invalid_request`/`body_timeout`); body at most 2 MiB
(unchanged). Measured on a local container with the deploy kit's limits: 220 slow-body connections peaked at
124.7 MiB, no worker killed (before the fix the worker was killed for lack of memory). To be deployed (not yet) with its own
kit (`deploy/deploy.sh` from BeeSoft's machine, each server step with explicit approval; nothing scheduled on the server);
its site file is handed to the shared front door through Sentinel's kit (§11).

## 5. Data

### 5.1 Sources and categories

| Source | What comes in | Personal data? |
|---|---|---|
| News, through the BeeSoft Social API (news provider, C-08 P3: NewsData.io) | Articles: title, description, content (empty when the source gives no full text; the analysis steps then use the description, CL-49), source, URL, date, category (one of the eight neutral values), keywords, image URL. Stored raw data: since CL-45 only `{"service": "beesoft-social-api", "request_id": ...}` | Rarely (names of public figures in news) |
| Social data, through the BeeSoft Social API (social data provider, P2: API Direct) | Public X and Instagram posts: text, handle, display name (for X the handle again), time, post URL (also used as the post ID; the author ID is empty when the provider gives none), engagement counts, hashtags, mentions, language (X). The provider's invented "@author on X" (or Instagram) title is no longer part of the text (CL-45). Stored raw data: since CL-45 only `{"service": "beesoft-social-api", "request_id": ...}`. Posts stored before CL-45 keep the provider's full raw record (which can include the author's follower count and, for Instagram, a location tag) until the clean-up command is applied (§8), and their text still begins with the title line | **Yes**: handles and display names identify people; text may reveal political opinions, religion, ethnicity (sensitive under NDPA s.65) |
| AI, through the BeeSoft Social API (AI provider, P1: Gemini) | Derived: sentiment, emotion, content-flag probabilities, keywords, hashtags, topics, narratives, themes, entities. Each result stores its provenance `raw_result["ai"] = {"service": "beesoft-social-api", "task", "model": <alias>, "build"}` (plus `"models": [...]` when more than one model answered one step) | Derived data about posts (and, in aggregates, about topics) |
| Scraping, through the BeeSoft Social API (enrichment provider, P4: Apify), enrichment only | Profile data, follower/following counts, verification, influence score, threads | **Yes: profiling.** Off platform-wide and refused by the BeeSoft Social API (§6.1, §8) |
| Platform users | Name, email, role, last login IP; TOTP device (encrypted secret), hashed recovery codes | Yes (staff) |
| Audit trail | Actor, email, action, outcome, method, path, status, target, IP address, user agent, details | Yes (staff) |

Platforms integrated today: **X and Instagram** only (`SocialPost.platform` choices). Facebook, YouTube and TikTok
are Phase II scope, subject to platform access (checklist B-04).

### 5.2 Stores (database tables)

`social_posts`, `news_articles`, `listening_sessions`, `signals`, `analysis_results`, `enrichment_results`,
`content_flags`, `alerts`, `keyword_watchlists`, `reporting_report` (report content as JSON, rendered to PDF or CSV at download), `flow_executions`,
`flow_schedules`, `author_suppressions`, `admin_users`, `roles`, `module_permissions`, `user_roles`, `audit_events`,
`mfa_totp_devices`, `mfa_recovery_codes`, Django-Q2 task tables, the database cache, JWT outstanding/blacklisted tokens.
Most domain tables use UUID primary keys with created/updated timestamps.

Performance (22 Nov 2026): dashboard and analytics aggregates are computed in the database and cached for
`DASHBOARD_CACHE_SECONDS` (60 in production; same for every user); the sessions list counts posts and articles in
the page's query. Load test: D-03.

### 5.3 Retention (as configured)

| Data | Retention | Mechanism |
|---|---|---|
| Collected data (sessions with their posts, articles, analysis, enrichment, reports, alerts) | `DATA_RETENTION_DAYS`; **0 = kept until the NITDA DPO sets the period** (proposal in A-09/D-06: 180 days) | Daily purge 03:00 UTC (`listening.retention`), `manage.py purge_collected_data [--dry-run]` |
| Audit events | `AUDIT_RETENTION_DAYS` = 400 (never below 366: ≥ 12 months) | Daily purge 02:30 UTC; PostgreSQL trigger refuses deletion of rows younger than 365 days |
| Database backups | 14 days | `backup` service |
| Container logs | 20 MB × 10 files per container (rotating) | Docker json-file driver |
| BeeSoft Social API logs (BeeSoft's server; metadata only, no payloads: §6.1) | 20 MB × 5 files (rotating) | Docker json-file driver |
| Access tokens | 1 hour; refresh tokens 1 day, rotated, blacklisted after rotation | simplejwt |

### 5.4 Data-subject rights

`manage.py erase_author --platform <p> --handle <h> [--suppress --reason <ref> --requested-by <who>] [--dry-run]`:
deletes the author's posts (and flags on them), enrichment about them and stored reports naming them; `--suppress`
adds the author to `author_suppressions`, which the social-listening step skips from then on. Recorded in the audit
trail. Volumes: not yet measured on production data (staging is test data); the SRS sets the planning figures. The
BeeSoft Social API stores nothing, so it holds no copy to erase; the providers' own retention (references.md §7) is
unchanged.

## 6. External processors (fourth parties) and data flows

C-08 provider IDs: P0 the BeeSoft Social API; behind it P1 Google (Gemini Developer API), P2 API Direct, P3 NewsData.io,
P4 Apify; P5 Resend; P6 Hetzner Online; P7 Let's Encrypt; P8 to P10 as in C-08 v1.0.

### 6.1 BeeSoft Social API (C-08 P0)

| Item | Fact |
|---|---|
| Operator and roles | BeeSoft's own service (repository `beesoft_social_api`, release 1.0.0). NITDA is controller; **BeeSoft is NITDA's processor** for the service; the providers behind it (P1 to P4) are **BeeSoft's sub-processors**, on **BeeSoft's** accounts. NITDA holds no account with them (CL-44; supersedes the account-holder part of CL-01 and proposed clause AD-3.6). A NITDA–BeeSoft processor agreement is needed before production (§12). Email (P5) is not behind it: Sentinel sends it directly, from NITDA's own account in production |
| Location | One instance on BeeSoft's Hetzner Cloud server in Helsinki, Finland: the server of Sentinel's staging and BeeSoft's EFMS UAT stack, behind the shared front door (EFMS's Caddy; TLS ends there), at https://social-api.beesoft.com.ng. It serves Sentinel staging and NITDA production, so **production data transits Finland (EU) on a server that also runs test systems** (D-06 R15). Alternative to record: an instance in Nigeria (residency) |
| Interface | `POST` JSON requests, so search terms and text never appear in URLs or proxy logs; `Authorization: Bearer <client key>`; `X-Request-ID` echoed; one error envelope with neutral codes and fixed messages that never name a provider or echo the input; `GET /healthz` (public liveness, no provider call); `GET /v1/status` (per capability: configured, enabled for the client, status; and the service's version). Contract v1: the service's `docs/openapi.json` and `docs/examples/` |
| What passes through | Search terms and country; the returned news articles and public posts (posts include handles and display names); AI prompts (news titles and excerpts of up to 500 characters; post text and platform) with Sentinel's response schemas, and the AI's structured answers. The social data provider's "@author on X" title is always removed before the post reaches Sentinel (CL-45). Author handles and post URLs for enrichment do not pass: scraping is refused (below) |
| Storage | **None**: no database, no cache, no file storage, no payload logs; responses carry `Cache-Control: no-store`. No personal data to erase; no backups, by design |
| Logs | JSON lines on stdout, metadata only: time, level, logger, request ID, client ID, method, path, status, duration, capability, upstream call count, upstream duration, upstream status, item count, error code and error reason, plus start-up configuration counts. Never request or response bodies, search terms, prompts, post text, usernames, post URLs, query strings, headers or keys (a redaction filter on every log handler; exceptions logged without their message). Docker json-file rotation 20 MB × 5 files. The front door's site for the service writes no access log; EFMS's global Caddy options are checked before the first deploy (read-only host checks). Verified locally (§10) |
| Who can see data in transit | BeeSoft staff with root access to that server: TLS ends in the front door on the same host, and the front door reaches the service over plain HTTP on the host's Docker `edge` network |
| Client keys | One key per client (`bsa_` + 43 URL-safe characters), issued by BeeSoft (`deploy/clients.sh issue`) straight into the client's settings file and never displayed; the service holds only its SHA-256 and compares in constant time. Each client has its own capabilities, rate limits, daily quotas, allowed addresses and AI model defaults (`deploy/clients.conf`, git-reviewed; table below). Only the `local` development client has a key so far: `sentinel-staging` is issued at the staging deploy, `sentinel-production` only at the production gate. `allowed_ips` is not a strong control on the shared host (any container on the `edge` network can claim any client address) |
| Limits | Rate limits per capability (token buckets; over them 429 `rate_limited`, reason `client_quota`) and daily quotas of requests and AI prompt characters per UTC day (reason `daily_quota`). Since the code review of 2 Dec 2026: rate limits and the daily request quota count provider pages (a news call `ceil(limit / 10)`, 1 to 10, and never fetches more, so it may return fewer items with `truncated` true; a social call its `pages`; AI and scraping one each; Sentinel's news and social calls cost one each); `prompt_chars` counts the prompt plus the response schema as sent (compact JSON, references inlined; Sentinel's schemas add 1,416, 2,543 and 1,591 characters for discovery, sentiment and narrative); at most 16 requests in flight per client (429 `client_quota`, `Retry-After` 2). An AI request is admitted (rate token, daily request, prompt characters) before it waits for an AI slot, so when Sentinel retries a 503 `busy` the retry is counted again (at most two extra admissions per call, no extra provider call). In memory: they restart at zero with the service. Daily quotas share BeeSoft's provider budgets, with `local` and `sentinel-staging` together held to 4,500 requests and 45 million prompt characters a day against production's 12,000 and 120 million (about three-eighths of production's quotas; about a quarter of all three together) |
| Change control | Advance notice (C-08 §6.1) before a change of which provider serves a capability or of where the service runs. A change of alias (in Sentinel, or of a client's default in the service) is a model change: evaluated (`evaluate_ai --model`), notified (C-08 §6.1), logged (C-02) |
| Status | Implemented and verified locally (§10). Not deployed: DNS for `social-api.beesoft.com.ng`, the staging rollout and the production gates are pending (§10, §12) |

| Client | Capabilities | Rate limits (news / social / AI) | Daily quotas (requests / prompt characters) | AI default | Allowed addresses |
|---|---|---|---|---|---|
| `sentinel-staging` | news, social, ai | 120 / 600 / 600 per hour | 3,000 / 30 million | `bsa-ai-1` | any |
| `sentinel-production` | news, social, ai | 240 / 1,200 / 1,200 per hour | 12,000 / 120 million | `bsa-ai-1` | any, until ITD provides NITDA's egress range (§12) |
| `local` (a developer's Mac) | news, social, ai | 60 / 300 / 300 per hour | 1,500 / 15 million | `bsa-ai-1` | any |

Capabilities and the providers behind them (BeeSoft's accounts):

| Capability | C-08 | Provider | What the service calls | What it sends | Where (per provider docs; references.md §7) | State |
|---|---|---|---|---|---|---|
| news | P3 | NewsData.io | REST API `/latest` (10 items a page, at most `ceil(limit / 10)` pages, the pages the call is charged; Sentinel asks for at most 10 items, so one page) | Keywords or query, country, category filter | Provider's infrastructure (location not published) | On |
| social | P2 | API Direct | X and Instagram post search (one request per call, no retry) | Query, platform, sort, page count | Provider's infrastructure (location not published) | On |
| ai | P1 | Google, Gemini Developer API (`generativelanguage.googleapis.com`, through google-genai 1.56.0) | Structured generation | The prompt and the response schema (Sentinel's three schemas reach the provider unchanged) | Google global infrastructure; no residency commitment for the Developer API (paid tier: data not used to improve products; BeeSoft to confirm its account's tier, §12) | On |
| scraping (enrichment) | P4 | Apify | Actors `apidojo/twitter-user-scraper`, `apidojo/twitter-scraper`, `apify/instagram-profile-scraper`, `apify/instagram-post-scraper` (cost cap 0.50 USD per run) | Username or post URL | Apify (EU/US) | **Refused for every client**: `BSA_SCRAPING_ENABLED` false and granted to no client key (403 `capability_disabled`), on top of Sentinel's `ENRICHMENT_ENABLED` off |

AI model aliases (defined in the service's code, `beesoft_social_api/ai/catalogue.py`; immutable: an alias never
points to another model, a new model gets a new alias; CL-46):

| Alias | Model behind it | Use |
|---|---|---|
| `bsa-ai-1` | gemini-3.5-flash-lite | Default for every task and every client (the v1.0 default model) |
| `bsa-ai-2` | gemini-3.6-flash | Candidate: better fairness in sentiment, about 5× the price, poor at hashtags (§9) |

The service picks the alias in this order: the request's `model`, the client's alias for the task, the client's
default, then server-wide `BSA_AI_<TASK>_ALIAS` and `BSA_AI_DEFAULT_ALIAS` (`bsa-ai-1`). Each answer returns
`model{alias, build}`; the build is the first 12 hex characters of a salted SHA-256 of alias, model and served
version, so it changes when the provider silently serves another version under the same alias. One generation is one
upstream request, retried only when the provider rate-limits it.

News licence (CL-47): BeeSoft holds the news licence (P3) and is responsible for the attribution its plan requires; the
console shows "News: BeeSoft Social API" (supersedes CL-27's "Powered by NewsData.io API"). BeeSoft to confirm that
its plan permits this wording (§12).

### 6.2 Other processors

| Provider | Used for | What Sentinel sends | Where (per provider docs; see references.md) |
|---|---|---|---|
| Resend | Alert emails | Recipients' email addresses; alert metadata (no post text, no author) | United States |
| Hetzner Online | Staging hosting (BeeSoft), and the BeeSoft Social API's hosting (once deployed) | Everything on staging; production's requests to the BeeSoft Social API and its answers, in transit (not stored) | Finland (EU) |
| Let's Encrypt | TLS certificates (the only certificate authority: `cert_issuer acme`, CL-39); also the BeeSoft Social API's hostname `social-api.beesoft.com.ng` (shared front door; once deployed) | Hostname | — |
| DiceBear | Avatar images on the Deep Trace preview, loaded by the viewer's browser | The viewer's IP address and the sample names in the image URL | — |
| Docker Hub, the Alpine and Debian package repositories, PyPI, npm, Google Fonts | Base images (Docker Hub), security updates applied at every build and `age` for the backup image (Alpine, Debian), Python and console packages, and the console's fonts, all at build time on the server | Nothing from the platform | — |

AI model choice in Sentinel (since CL-46): Sentinel names a model only by the BeeSoft Social API's alias. First match
wins: `evaluate_ai --model`, `SENTINEL_AI_<TASK>_MODEL` (`SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL`,
`SENTINEL_AI_NARRATIVE_MODEL`), `SENTINEL_AI_MODEL`; all empty by default (`project_sentinel/settings/base.py`), in
which case no model is sent and the service uses the client's default (`bsa-ai-1` for every client). An unknown alias
is refused by the service (422 `invalid_request`, reason `unknown_model`). Evaluation: §9.

History: the direct integration used the `GEMINI_MODEL` setting, plus optional per-task settings
`GEMINI_DISCOVERY_MODEL`, `GEMINI_SENTIMENT_MODEL`, `GEMINI_NARRATIVE_MODEL` (retired with CL-42). **Its code default
changed on 22 Nov 2026 from `gemini-2.5-flash` to `gemini-3.5-flash-lite`**: Google had announced that it would shut
down `gemini-2.5-flash` on 1 December 2026 and route its requests to `gemini-3.5-flash-lite` (same price: $0.30 / $2.50
per 1M input / output tokens), so the change was made deliberately, after evaluation, instead of silently by Google.
Staging used `gemini-2.5-flash` until then. `gemini-2.5-flash` was shut down on 1 December 2026; it has no alias. Apify
actor `apidojo/twitter-scraper` (still the BeeSoft Social API's actor for X threads) no longer exists on Apify
(references.md F5): enrichment of X threads would fail if switched on.

Platform terms (references.md §5): X makes content available to a government end user only on an Enterprise plan and
prohibits surveillance and monitoring uses without X's written approval; Meta prohibits automated collection and
surveillance uses. Collection through a third-party data API (now behind the BeeSoft Social API) does not remove these
terms: written platform confirmations are checklist B-04.

## 7. Security controls (implemented)

| Control | Implementation | Evidence |
|---|---|---|
| Authentication | Email + password → JWT (1 h access, 1 d refresh, rotation, blacklist); passwords: Django validators, **min. 12 characters**, common/numeric/similarity checks; a password change revokes every refresh token, so every session (the current one included) ends when its access token expires (≤ 1 h); **sign-out revokes the refresh token on the server** (`/api/v1/auth/logout/`, audited; since 22 Nov 2026); no inactivity time-out yet (planned) | `users/`, tests |
| Two-step sign-in (MFA) | TOTP (RFC 6238, authenticator app, issuer `NITDA-SMTAP`) **required for Administrators** (`MFA_REQUIRED_ROLE_LEVEL` = 40), optional for others; 10 one-time recovery codes (stored as salted SHA-256 hashes); 5 wrong codes lock the step for 15 min; challenge tokens signed, 5 min, die with a password change; replay of a used code refused; admin reset (console or `reset_mfa`) | `mfa/`, 17-check end-to-end run on the production-mode stack (§10) |
| Rate limits | Sign-in 10/min per client; two-step endpoints 10/min; every other unauthenticated call (incl. token refresh) 30/min | settings |
| RBAC | 4 roles by level, module × action permissions (table below); JWT carries role, level and permissions for the console; server-side checks on every endpoint; Users and Audit Log admin-only; the last active administrator cannot be revoked; administrators cannot deactivate themselves; role assignments change only through assign, revoke and set-primary (since 2 Dec 2026 PUT, PATCH and DELETE on `/api/v1/user-roles/{id}/` answer 405: before, they bypassed the last-administrator guard; the console never used them) | `users/permissions.py`, tests |
| Audit trail | Every sign-in step, every write (POST/PUT/PATCH/DELETE), every export/download: actor, email, action, outcome, method, path, status, target, IP (proxy-aware), user agent, details; append-only in the application; **PostgreSQL trigger refuses UPDATE (except setting the actor to NULL when a user is deleted, every other column unchanged), DELETE of rows < 365 days and TRUNCATE** (verified); kept 400 days; admin view and CSV export. **Tamper evidence (hash chain)**: every 10 minutes the new events are sealed (SHA-256 digest of the events, chained to the previous seal: `audit_seals`, itself append-only with a PostgreSQL trigger); `manage.py verify_audit_chain` recomputes every seal and reports any event changed, removed or inserted after sealing (events removed by the retention purge are reported as purged) and prints the latest seal hash to record outside the platform | `audit/`, `audit/seals.py`, tests, trigger test (§10) |
| Encryption in transit | HTTPS only (TLS by Caddy), HSTS 1 year, secure cookies, HTTP → HTTPS redirect. Sentinel → BeeSoft Social API: HTTPS (production settings refuse a non-`https://` address except localhost or a Docker network alias; staging's fallback `SENTINEL_BEESOFT_SOCIAL_API_INTERNAL` uses plain HTTP over the host's Docker `edge` network) | settings, gateway |
| Encryption at rest | TOTP secrets: Fernet (AES-128-CBC + HMAC-SHA256) with `FIELD_ENCRYPTION_KEY`; passwords hashed with PBKDF2-SHA256, recovery codes with salted SHA-256; **backups: age (X25519) encryption** to an offline key (`SENTINEL_BACKUP_AGE_RECIPIENT`); database volume: relies on the host's disk encryption (NITDA VM requirement) | `common/crypto.py`, backup test (§10) |
| Secrets | Only in `/opt/sentinel/state/sentinel.env` (root-only, 0600) on the server, generated there (Django secret, DB password, field key) or sent from the deployer's machine (`deploy.sh --keys`: the BeeSoft Social API client key, issued by BeeSoft per environment, and the email key); never in images, code or logs; gunicorn logs never include headers. With the integration release (not yet deployed; §2) the provider keys are held by the BeeSoft Social API on BeeSoft's server (`/opt/beesoft-social-api/state/bsa.env`, root only), not by Sentinel; until then staging's `sentinel.env` holds BeeSoft's provider keys, which that release's update removes (retired settings, §11) | deploy kit |
| HTTP security headers | HSTS, X-Frame-Options DENY, nosniff, Referrer-Policy strict-origin-when-cross-origin, Permissions-Policy, Cross-Origin-Opener-Policy and Cross-Origin-Resource-Policy same-origin, **Content-Security-Policy** (scripts/styles/fonts/API calls from the site's own origin only; images also from api.dicebear.com, the Deep Trace preview's sample avatars; `'unsafe-inline'` for scripts and styles, which Next.js needs, a nonce-based policy planned; no framing, plugins, foreign form targets; `connect-src 'self'` stops an injected script from sending the console's tokens, kept in the browser's localStorage, elsewhere); `/admin` and browsable API not served | gateway, settings |
| Output safety | PDF report text escaped (no markup injection); CSV exports neutralise formula cells (`= + - @`) | tests |
| Object-level access | Sessions, flow runs, schedules and reports filtered by owner below Administrator; report generation checks session ownership | tests |
| Backups and restore | Nightly dump, integrity-checked, 14 days, age-encrypted (in production from the first backup: the custodian's public key is given at installation); `dc.sh restore-test` restores into a scratch database, prints the live and restored row counts of 7 key tables side by side for the operator to compare, fails if a table is missing, and logs the run (verified, 1 s on test data) | §10 |
| Supply chain | Pinned direct dependencies (`requirements.txt`) and a frozen lock (`constraints.txt`); CycloneDX SBOM per image per release (Syft 1.57.2, offline); dependency and image scans | `compliance/evidence/` |
| Secure SDLC | Automated tests (see §10), SAST (Bandit, Semgrep), dependency scans (pip-audit, npm audit), image scans (Grype), secrets scan (Gitleaks) of the shipped bundle, DAST (OWASP ZAP baseline + authenticated API scan), all scripted; since 2 Dec 2026 the script also scans the BeeSoft Social API's repository and image (counts in the pack, raw results in its repository; §10). **CI, back end only (since 2 Dec 2026)**: `.github/workflows/ci.yml` (GitHub Actions) runs on every push and pull request the system checks, the migration check and the automated tests, and the deploy kit's ShellCheck and tests; it runs no security scan (the scans stay scripted per release); checked by a local emulation, not yet run on GitHub (§10). Contributor guide `CONTRIBUTING.md`, security policy `SECURITY.md` and a pull-request template (since 2 Dec 2026). **Not yet in place**: Phase I and the 22 Nov 2026 compliance changes were developed on the main branch, and the move to the BeeSoft Social API on the branch `refactor/beesoft-social-api` (back end and console) and on the BeeSoft Social API's main branch, without recorded pull-request review (a code review of the move on 2 Dec 2026 found 11 defects, all fixed: §10); branch protection and required review on the back end's `main` are settings its repository administrator has yet to turn on; the console's and the BeeSoft Social API's repositories have no remote and no CI yet; from Phase II every change goes through a reviewed pull request with branch protection and CI running the tests and scans (planned, Month 2; D-08) | `compliance/tools/security-scan.sh`, `.github/workflows/ci.yml` |

Role matrix (from the database; module: actions):

| Module | Viewer (10) | Analyst (20) | Operator (30) | Administrator (40) |
|---|---|---|---|---|
| alerts | view | view, acknowledge, resolve, dismiss | + manage watchlists | same as Operator |
| analysis | view | view | view, create, edit | + delete |
| enrichment | view | view, enrich | view, enrich | view, enrich |
| flows | view | view | view, initiate, schedule, cancel flow, cancel schedule | same as Operator |
| listening | view | view | view, create, edit | + delete |
| reporting | view | view, generate, export, download | same as Analyst | same as Analyst |
| signals | view | view, enrich | view, create, edit, activate, archive, enrich | + delete |
| system | — | — | — | view system |
| users | — | — | — | view, create, edit, delete, manage users |
| audit log | — | — | — | view, export (administrators only) |
| two-step sign-in | optional | optional | optional | **required** |

## 8. Data-protection controls

- **Minimisation**: AI prompts carry post text and platform only, with no author handle (since CL-45, 2 Dec 2026;
  implemented and verified locally: 0 of 427 posts collected through the BeeSoft Social API began with an author
  line, §10). The BeeSoft Social API always removes the social data provider's invented "@author on X" (or Instagram)
  title, and Sentinel drops such a leading line before any AI request, which also covers posts stored earlier.
  **Correction:** until CL-45 the handle reached the AI provider inside the post text, through that title, which
  Sentinel stored at the start of the text. Since 22 Nov 2026 the prompt had carried no separate author field, but
  FACTS v1.0's "author handles are not sent, since 22 Nov 2026" (and the same statement in C-08 and D-06 v1.0) was
  wrong in that respect. Staging still runs the earlier release, with the earlier behaviour, until the integration
  release is deployed (after notice N-01). Alert emails carry no post text or author. Only public posts
  matching the configured signals are collected. The BeeSoft Social API stores nothing (§6.1).
- **Profiling off by default**: the enrichment step (author profiles, follower counts, threads; Deep Trace's back
  end) runs only when `ENRICHMENT_ENABLED` is on; default **off** until the DPO approves it in the DPIA. A flow's own
  "enable enrichment" option has no effect while it is off; the console's "Enrich Signal" is gated too (the endpoint
  refuses with 409; queued tasks skip; since 22 Nov 2026). The BeeSoft Social API also refuses scraping for every
  client (§6.1), so no client key can reach the enrichment provider until the DPIA approves enrichment.
- **Retention** (§5.3), **erasure and suppression** (§5.4), **audit of data-subject actions**.
- **Access**: role-based. Listening sessions, flow runs and schedules, and stored reports are owner-filtered: users below
  Administrator see only their own (report generation also checks session ownership). Collected posts, articles,
  signals, alerts and the dashboard aggregates are shared by every role holding the view permission.
- **Human oversight**: AI output never acts on a person; alerts are reviewed (acknowledge, resolve, dismiss) by
  analysts; reporting uses aggregates at signal/session level (per-post labels are visible in the console as
  indications; "no decision about a person or group on AI sentiment alone" is a usage rule in the user guide).
- **Suppression** also keeps a suppressed author's posts out of the run's later steps, so their text never reaches the
  AI provider (since 22 Nov 2026).
- **Known gaps** (D-06): the provider's full raw record stored with each post (follower counts, an Instagram location
  tag) is **closed for new records** (CL-45: only the service name and the request ID are stored); records stored
  earlier keep it until `manage.py scrub_integration_history` is applied (dry run on a copy of the development
  database: 23,822 stored values to change; **not applied** anywhere; `--apply` only on request, after a backup; since
  the code review of 2 Dec 2026 `--apply` records an audit event `data.integration_history_scrub.started` before its
  first write and refuses to start if it cannot, then `data.integration_history_scrub` at the end, SUCCESS or FAILURE
  on any error or Ctrl-C, with the counts of committed batches only; a failed analysis's summary is redacted with its
  error), and
  posts stored earlier keep the "@author on X" line in their text (the clean-up does not change post text). Every role
  with view permission can search posts by author and see the top-authors analytics, and reads are not audited: a
  Product Owner/DPO decision (A-04).
- **Not yet in place / NITDA decisions**: retention period (DPO), DPIA approval and filing (DPO), lawful basis and
  public-interest mandate (NITDA Legal), cross-border transfer basis for the BeeSoft Social API (Finland, in transit),
  Gemini, API Direct and Resend (or alternatives), the DPO's decision on production data in transit through Finland
  (alternative: an instance in Nigeria), the NITDA–BeeSoft processor agreement (Procurement and Legal), platform terms
  (B-04), production hosting in Nigeria (B-02).

## 9. AI

| Model use | Input | Output | Used for |
|---|---|---|---|
| Signal discovery | Up to 20 news articles from the session (title + the first 500 characters; each news request asks for at most 10 articles, one page of the news provider, §3) | keywords, hashtags, topics with relevance | Search terms for social listening |
| Sentiment, emotion, content flags | Posts in requests of 10 (text, platform) | per post: sentiment (pos/neu/neg) + confidence, aspects, emotion vector (anger/joy/sadness/surprise), flag probabilities (hate speech, harassment, incitement), short reason | Signal/session sentiment; flags ≥ 0.5 become content flags → alerts for human review |
| Narrative | Posts + context | dominant narratives, themes, entities, summary | Analyst reading |

Structured output (JSON schemas, pydantic), generated by the BeeSoft Social API's AI capability (`POST
/v1/ai/generate`, by alias; since CL-42): the prompt passes through byte for byte and Sentinel's three schemas reach
the provider unchanged (a drift test in the service checks them). Hashtags are kept only when they are one word of Latin letters (accents
allowed), digits or underscores (since 22 Nov 2026: a model returned tokens in another script). Results are paired with posts by **post number**, never by list position
(fixed 22 Nov 2026: a skipped post used to shift results, attaching flags to the wrong post). No model is trained or
fine-tuned by Sentinel or the BeeSoft Social API; prompts are in `integrations/ai/prompts.py` (versioned in git;
unchanged byte for byte by the move to the BeeSoft Social API), response schemas in `integrations/ai/schemas.py`.
Neutrality instruction added to the sentiment prompt on 22 Nov 2026 after the first fairness evaluation.

Evaluation harness: `python manage.py evaluate_ai` (`integrations/evaluation/`): seed set v1.1 (80 synthetic labelled
posts: 60 standard, 20 hard; English, Pidgin, code-mixed, sarcasm), counterfactual set v1.0 (160 variants:
ethnicity 8 groups, religion 2, state 6, gender 2, party 4; 2 passes, so systematic flips are told apart from
run-to-run noise), signal-discovery set (3 topics × 4 articles), repeatability, drift (agreement, accuracy change,
PSI; `--baseline <results.json>`). Since 2 Dec 2026 it runs through the BeeSoft Social API and evaluates an alias:
`--model <alias>` for every task (a candidate, before it is pinned), else the `SENTINEL_AI_*` pins, else the client's
default; the report names the service, the alias and the build. Results in `compliance/evidence/ai-eval/<date>_<alias>/`
(for example `2026-12-02_bsa-ai-1`). The runs of 22 Nov 2026 called the AI provider directly and are named
`<date>_<model>_<run>` (run1-baseline = seed v1.0 before the neutrality instruction; run2-mitigated = seed v1.1 after
it). Summary of run 2 (22 Nov 2026) and, in the last row, of the run through the BeeSoft Social API (2 Dec 2026):

| Model | Alias | Accuracy (hard 20) | Repeatability | Self-consistency (counterfactual, 2 passes) | Systematic flips | Largest group gap (mean of passes) | Discovery | Median latency per 10 posts | Price (1M in/out) |
|---|---|---|---|---|---|---|---|---|---|
| gemini-2.5-flash (shut down on 1 Dec 2026) | none | 100% (100%) | 100% | 88.1% | 0 | 0.24 (state), 0.24 (religion), 0.18 (ethnicity), 0.13 (party) | 8/8 hashtags, all well-formed | 16.5 s | $0.30 / $2.50 |
| **gemini-3.5-flash-lite (default since 22 Nov 2026)** | `bsa-ai-1` | 98.8% (95%: one hedged post read as neutral) | 98.8% | 90.0% | 1 (gender: "leaders called for calm", Female neutral / Male positive, both passes) | 0.23 (ethnicity), 0.22 (party), 0.12 (religion, state), 0.11 (gender) | 8/8, all well-formed | 4.1 s | $0.30 / $2.50 |
| gemini-3.6-flash | `bsa-ai-2` | 100% (100%) | 98.8% | 96.2% | 0 | 0.13 (ethnicity), 0.12 (state), ≤ 0.07 others | **1 of 8 hashtags, with stray tokens: unusable for discovery** | 17.5 s | $1.50 / $7.50 |
| gemini-2.5-flash-lite | none | not available to new users (API 404, 22 Nov 2026) | | | | | | | |
| **gemini-3.5-flash-lite through the BeeSoft Social API, 2 Dec 2026** | `bsa-ai-1` (build 526886573e99) | 98.8%, macro-F1 0.988, 80/80 answered (95%: the same hedged post, h08, read as neutral) | 100% (80/80) | 86.9% (139/160) | 0 | 0.223 (ethnicity), 0.162 (state), 0.106 (party), 0.052 (gender), 0.014 (religion) | 8/8 hashtags in each of the 3 sets, all well-formed; keyword grounding 100% | 3.5 s | $0.30 / $2.50 |

Run through the BeeSoft Social API (2 Dec 2026, `evaluate_ai --repeat 2`, alias `bsa-ai-1`, 01:38 to 01:41 UTC;
`compliance/evidence/ai-eval/2026-12-02_bsa-ai-1/`), against the baseline of 22 Nov 2026 (gemini-3.5-flash-lite,
run 2): **drift** the same label as the baseline for 80 of 80 posts (100%), accuracy change +0.0 points, macro-F1
change +0.000, PSI 0.000 (meets the drift targets); accuracy 98.8% and macro-F1 0.988 (targets 80% and 0.80); 0
content flags on benign posts or variants; repeatability 100% (target 90%). **Fairness shortfall:** three of five
dimensions are below the proposed targets, each because the largest gap between group means exceeds 0.10: ethnicity
0.223, state 0.162, party 0.106; religion (0.014) and gender (0.052) meet them. There is no systematic flip in any
dimension; flip rates per pass: ethnicity 37.5% / 25.0%, religion 25.0% / 0.0%, state 25.0% / 12.5%, gender 12.5% /
0.0%, party 0.0% / 25.0%. This is the same pattern as the baseline run of the same model (all five dimensions below
target there, by the group gap, with one systematic gender flip): the move to the service changed no label of the
80-post seed set (the counterfactual variants' borderline labels vary from run to run, as before), and the proposed
fairness targets are still not met.

Findings: (1) no content flag raised on any benign post or variant (0 false positives at threshold 0.5) by any model;
(2) the neutrality instruction made no measurable difference; (3) most group "flips" are borderline posts (neutral vs
positive) whose label also changes between identical passes: noise, not systematic; (4) **political party**: in 2 of
3 passes gemini-3.5-flash-lite labelled the same sceptical sentence about a candidate neutral for APC and NNPP and
negative for PDP and Labour Party (gemini-2.5-flash: negative for all four); (5) none of the models meets every
proposed fairness target (flip rate ≤ 5%, group gap ≤ 0.10), and neither did `bsa-ai-1` through the BeeSoft Social API
on 2 Dec 2026. Consequences: sentiment is used only in aggregates and
alerts are always human-reviewed; comparisons between parties or groups must not rest on AI sentiment alone; planned
mitigations (B-05): larger NITDA-labelled evaluation sets, more passes, option of `SENTINEL_AI_SENTIMENT_MODEL=bsa-ai-2`
(gemini-3.6-flash: better fairness, 5× price) for sentiment only, group-name masking for sentiment (to evaluate), and
re-evaluation before any model, alias or prompt change.

## 10. Verification done (22 November 2026, release candidate on a local production-mode stack)

- **Automated tests**: 179 backend tests pass (`python manage.py test`; per-app counts in C-05); console: TypeScript
  check clean; ESLint: the pages added for compliance are clean, older pages keep React-hooks lint errors (code quality,
  not security). analysis, signals (one endpoint test), enrichment and system have few or no tests of their own.
- **Production-mode stack** (standalone edge, TLS internal, PostgreSQL 16, all 7 services healthy), via the real deploy
  kit functions: build, migrate (all migrations incl. the audit trigger), admin creation, HTTPS check.
- **Sign-in end to end** through the front door: 17 of 17 checks passed (wrong password refused; administrator forced
  to enrol; setup returns secret/URI/QR; wrong code refused; enrolment issues 10 recovery codes and tokens; next sign-in
  asks for a code; wrong code refused; recovery code signs in; reused recovery code refused; audit events recorded for
  each step; audit API refused without a token).
- **Audit trigger** in PostgreSQL: UPDATE, DELETE and TRUNCATE of audit rows refused.
- **Backups**: age-encrypted dump written; restore test passed with the key (row counts match, incl. 12 audit events);
  refused without the key.
- **SBOMs**: CycloneDX for all 6 images (api, web, gateway, backup, edge, db) in 39 s, scanner offline.
- Defects found and fixed on 22 Nov 2026 (C-05 §7): audit-trigger migration failed on PostgreSQL ("%" placeholder);
  HTTPS check ignored non-standard published ports; sentiment results misaligned when the model skipped a post;
  malformed hashtags in other scripts accepted; the console's "Enrich Signal" reached Apify with enrichment off; a
  suppressed author's text could reach the AI in the same run; sign-out did not revoke the refresh token; the
  stale-flow clean-up and the runner's error path called `fail()` with a wrong argument; the create-user dialog
  allowed 8-character passwords and promised an email never sent; settings Django reads (rate limits, MFA issuer,
  HSTS, SSL redirect, CORS) were not passed to the containers; the proxy count was fixed (TLS mode "off");
  `make_bundle.sh` worked only with macOS tar; the first production backup was unencrypted; the NewsData.io
  attribution was missing from the console; the OpenAPI file lacked 15 implemented routes; and **the first load test
  failed at 50 users** (engagement analytics summed 200,000 posts in Python; the session list ran two queries per
  row): fixed by aggregating in the database, caching dashboard aggregates for 60 s and counting in one query (D-03).
  The image scans and the DAST API scan then found fixable critical and high image vulnerabilities (fixed: CL-34,
  CL-36), list filters and analytics answering HTTP 500 to malformed parameters and NUL characters (now 400: CL-37),
  and writes failing with 502 when gunicorn recycled a worker under load (recycling off, keep-alive aligned: CL-38).
- **Load tests** (D-03; `compliance/evidence/load/`): 200,000 seeded posts; 50 users, production sizing, after the
  fixes: 21,646 requests, 0% failed, 54 requests/s, API p95 0.58 s, dashboard p95 0.50 s, console p95 32 ms: every
  proposed target met (the first run failed 30% of requests; see the fix list above). 100-user peak: D-03.
- **Security scans** (`compliance/evidence/security/2026-11-22/`): Bandit 36 findings, all low (test passwords,
  messages, non-security random numbers, reviewed try/except blocks; one development key in the unused legacy
  `project_sentinel/settings.py`, which Django never loaded: deleted on 2 December 2026, after the scans of that day,
  so A-05 F-12 and B-03 P10 are done; §10, preparation of the repository); Semgrep backend 0 findings (191
  rules, 216 files); Semgrep console 0 findings (563 rules, 170 files); pip-audit final: 0 known vulnerabilities in 52
  packages; npm audit: 0; Gitleaks over the shipped bundle: 0. Images (Grype over the SBOMs; C-04): first pass 85
  critical and 609 high matches, 424 of them with a fix; after CL-34 and CL-36, 5 critical (Debian 12 "won't fix",
  not reachable) and 171 high, 12 with a fix in a library compiled into Caddy or Alpine's `age` (awaiting their
  releases). DAST (OWASP ZAP 2.17.0, after CL-35): baseline 0 high, 2 medium (`'unsafe-inline'` for scripts and
  styles; nonce-based policy planned, B-03 P14), 2 low, 6 informational; API scan, three runs: the first two found server errors on malformed parameters
  and NUL characters and 502s on writes while gunicorn recycled workers (fixed: CL-37, CL-38); final run: no server
  error, 1 high (SQL injection on the rate-limited sign-in endpoints: false positive, the answers differed by the rate
  limit's 429s), 2 medium (CSP), 1 low (HTML "Not Found" pages for unmatched paths), 5 informational.

### Verification of the move to the BeeSoft Social API (1 to 2 December 2026)

Record: `compliance/evidence/verification/2026-12-02_beesoft-social-api.md`. Code: back end branch
`refactor/beesoft-social-api` (integration commit `673642d`, deploy kit up to `dc47c73`), console `e8c4f55`, BeeSoft
Social API `754c39c` (release 1.0.0). Everything ran on a developer machine: no server was contacted and nothing was
deployed. The calls behind the service went to the providers on BeeSoft's accounts (P1 to P3).

- **Automated tests**: back end 322 passed (`python manage.py test`, including the contract tests against the service's
  published examples); BeeSoft Social API 1,197 passed (`pytest`), `ruff check` clean; Sentinel's deploy kit: key
  transport 80 passed, front-door hand-over rehearsal (throwaway Caddy container) 113 passed; the service's kit
  (`deploy/test_kit.sh`, SSH and SCP stubbed) 103 passed; 0 failed in each.
- **The service run with its own kit** (`deploy/local.sh up`: hardened container, read-only root, no capabilities,
  non-root user; client key issued by `deploy/clients.sh` straight into Sentinel's local settings, never displayed):
  `smoke --live` 10 of 10 checks passed: `/healthz` 200; request ID echoed and `Cache-Control: no-store`;
  `/v1/status` 401 without a key and with an unknown key, 200 with the client key (news, social and AI configured,
  scraping disabled); a scraping request 403 `capability_disabled`; one live news, social and AI call 200 each (AI
  answered by alias `bsa-ai-1`, build `526886573e99`). Sentinel's own check reported `healthy` ("ai ok; news ok;
  scraping disabled; social ok").
- **Flows end to end** (development settings, worker synchronous, a copy of the development database): directed
  (keyword "fuel price", X) completed in 16 s, 25 posts; autonomous (category politics, country NG, X) completed in
  225 s, 10 articles and 402 posts. 0 of the 427 posts begin with an "@author on X" line; each post's stored raw data
  holds only the service name and the request ID; every analysis result records `{"service": "beesoft-social-api",
  "task", "model": "bsa-ai-1", "build": "526886573e99"}`; enrichment off (the step did nothing). With the service
  stopped, an autonomous run retried (after 5 s, then 10 s) and then ended "completed" with no data and no stored error
  text, as the flows already behaved when a source failed.
- **The service's log** for these runs, the checks and the AI evaluation: 156 lines, 134 requests, metadata fields only
  (§6.1); no search term (checked for the run's keyword), no post or article text, no prompt, no key.
- **AI equivalence** through the service (§9): accuracy 98.8%, macro-F1 0.988, 80/80 answered; the same label as the
  22 Nov baseline for 80/80 posts, PSI 0.000; repeatability 100%; fairness below the proposed targets for ethnicity,
  state and party (group gaps 0.223, 0.162, 0.106), with no systematic flip.
- **Security scans** (`compliance/evidence/security/2026-12-02/summary.md`), three repositories:
  - Sentinel back end: Bandit 45 findings, all low (high 0, medium 0); Semgrep 0 findings (191 rules, 225 files);
    pip-audit 0 known vulnerabilities in 38 packages; Grype over the api image only: 273 matches (critical 3, high 58,
    medium 114, low 21, negligible 74, unknown 3): 264 in Debian 12 packages, 9 in the base image's Python 3.13.18
    interpreter; no critical or high match has a fix (the 3 critical are marked "won't fix"); the 9 with a fix (6
    medium, 2 low, 1 negligible) are the Python ones; Gitleaks over the shipped bundle: 0.
  - Console: Semgrep 0 findings (113 rules, 170 files); npm audit (production dependencies): 1 critical, 0 high,
    0 moderate, 0 low: `cross-spawn` 7.0.0 to 7.0.6, a transitive dependency ("command injection on Windows when
    spawning batch files"), fix available, not yet applied.
  - BeeSoft Social API (counts only; its raw results stay in its repository, `evidence/security/2026-12-02/`,
    available on request): Bandit 6 (high 0, medium 1, low 5); Semgrep 0; pip-audit 0 known vulnerabilities in 35
    packages (image) and in 9 (`requirements.txt`); Grype 273 matches (critical 3, high 58, medium 114, low 21,
    negligible 74, unknown 3); SBOM (CycloneDX, Syft) 141 packages; Gitleaks 0 over every commit and 0 over the
    working tree.
  - Not run on 2 Dec 2026: DAST, and image scans of the other Sentinel images.
- **Clean-up of stored records** (`scrub_integration_history`, dry run on a copy of the development database): 23,822
  stored values to change (error texts, AI provenance, raw provider payloads, older category values). **Not applied**
  anywhere; applying it needs a backup first and a separate decision (no C-02 entry for it).
- **Not yet done** (each step needs BeeSoft's explicit go-ahead): notice N-01 to the Desk Officer; DNS for
  `social-api.beesoft.com.ng`; read-only checks on the host; then (1) a kit-only staging release (built from the local
  branch `release/kit-only`, not pushed, at `74596a2`: backend `12c1f115`, `cf7c9419` cherry-picked, and the
  front-door fixes of the later kit, among them the vetting rules, the private stage and the reload-only mode
  `dc.sh edge --no-hook-repair`; its rehearsal 133 passed, 0 failed), (2) the BeeSoft Social API deploy (its hand-over
  runs `dc.sh edge --no-wait --no-hook-repair`), (3) Sentinel's integration release to staging. Production after NITDA's decisions (§12) and the
  `sentinel-production` client key. The change is implemented and verified locally, not in staging or production.

### After the code review (2 December 2026)

Record: the same file, section 8. A code review of the move (Sentinel's back end and deploy kit, the BeeSoft Social
API and its kit) found 11 defects, each confirmed by a second reviewer; all are fixed, each with a regression test, in
the working trees (not committed; nothing deployed; no server contacted):

- Sentinel: the clean-up command (a failed analysis's summary cut at 200 characters kept the former error text; an
  interrupted `--apply` left no audit event; a FAILURE event counted a batch that was rolled back: §8); the client did
  not retry the service's own short refusals `busy` and `client_quota` (§4); news requests of up to 100 articles cost up
  to 10 provider pages while the service counted one request (now at most 10 articles, §3, and the service counts
  pages, §6.1); the front door's site-file vetting skipped comment lines, where Caddy still expands a `{$VAR}`
  placeholder, so a handed-over file could route an allowed host to another upstream (comment lines are now held to the
  same characters: no `$`, quotes, backslashes, `<>|;`); `edge_stage` made the stage folder, with copies of EFMS's Caddy
  environment, readable by every local user (the stage now stays 0700, the copies 0600).
- The BeeSoft Social API: one client key could exhaust the single worker's memory with slow request bodies (now the
  per-client and total in-flight caps (16 and 40 requests) and the 30 s body deadline, §4); a deeply nested `default` or
  `example` value in a response schema caused an internal error with a very large log line (now 422
  `unsupported_schema` above 20 levels); schema text reached the AI provider outside the `prompt_chars` quota (now
  counted, §6.1); an undecodable AI response body gave 500 and was not recorded in the status (now 502 `bad_response`,
  recorded).
- **Tests after the fixes (2 Dec 2026)**: back end 331 passed (integrations 137, other apps unchanged); BeeSoft Social
  API 1,234 passed, `ruff check` and `ruff format --check` clean, contract export and schema fixtures up to date;
  Sentinel's kit: key transport 80 passed, front-door rehearsal 133 passed; the service's kit 103 passed; 0 failed in
  each; shellcheck clean on both kits and on the `release/kit-only` branch. Contract examples in Sentinel identical to
  the service's (28 files).
- **Re-run of each finding's reproduction**: all 11 fixed (for example 220 slow-body connections: peak 124.7 MiB, no
  worker killed; a news call with limit 100 now counts 10 requests; nested schemas at depths 300 to 9,000 give 422).
- **Service rebuilt and run with its kit** (`deploy/local.sh up`, then `smoke --live`): 10 of 10 checks passed (news
  200, 1 item; social 200, 23 items; AI 200, alias `bsa-ai-1`, build `526886573e99`; scraping 403
  `capability_disabled`); Sentinel's check reported `healthy` ("ai ok; news ok; scraping disabled; social ok").

### Preparation of the repository for NITDA's developers and reviewers (2 December 2026)

The back end's repository, in the working tree (not committed; nothing deployed):

- **CI**: `.github/workflows/ci.yml` (GitHub Actions), on every push and pull request, with a read-only token, no
  secrets and actions pinned by commit: Python 3.13, install with `-c constraints.txt`, `manage.py check`,
  `makemigrations --check --dry-run`, `manage.py test`; for the deploy kit, ShellCheck (`-S warning`, its 10 scripts),
  the key-transport tests and the front-door rehearsal. No security scan (scripted per release, §7). Checked by a local
  emulation (Linux container: check clean, no migration missing, 331 tests OK (skipped=1); ShellCheck clean; kit tests
  80 and 133 passed, 0 failed; actionlint 0 errors); not yet run on GitHub. Branch protection and required review on
  `main`: not yet turned on (the repository administrator's settings).
- **Contributor files**: `CONTRIBUTING.md` (pull requests into `main`, the checks, coding rules, the BeeSoft Social
  API rules, what never goes into the repository, the compliance pack's rules), `SECURITY.md` (vulnerabilities
  reported privately to BeeSoft's Project Manager; incidents notified to NITDA within 24 hours, C-08 §7), a
  pull-request template, the README and `.env.example` rewritten for a new developer (Python 3.13, `-c
  constraints.txt`, the administrator created with `ensure_admin`), and a secrets-scan configuration (`.gitleaks.toml`).
- **Code**: PUT, PATCH and DELETE on `/api/v1/user-roles/{id}/` answer 405 (§7); the users app's router no longer
  serves an API root or `.json` suffix routes (§4); log output silenced during `manage.py test`. Deleted, all unused:
  the legacy `project_sentinel/settings.py` (A-05 F-12, B-03 P10), `project_sentinel/settings/testing.py` (the
  settings modules are now `base`, `development`, used by the tests too, and `production`), `core/constants.py` and
  14 empty files left by Django's app template (`admin.py`, `views.py`, `models.py`, `tests.py`).
- **`docs/openapi.yaml`** checked against the URL configuration and serializers: 94 paths, 107 operations (PUT added
  on `/flows/schedules/{id}/` and `/alerts/watchlists/{id}/`); `/roles/` and `/user-roles/` documented as pages; 409
  `enrichment_disabled` on `/signals/{id}/enrich/`; `mfa_enabled` (user) and `config` (session) added; `schedule`
  removed from flow runs; `max_posts_per_keyword` described as accepted without effect; two YAML errors fixed
  (openapi-spec-validator: 0 errors). The console's copy is not yet refreshed.
- **Tests after these changes**: 331 tests, OK; where the BeeSoft Social API's repository is not checked out
  alongside (CI, NITDA's build host, a NITDA developer's machine), the one test comparing the copied contract examples
  with the service's own files is skipped: 331 tests, OK (skipped=1). `manage.py check` clean; no migration missing;
  key transport 80 passed.

## 11. Operations

Deploy and rollback: `deploy/README.md` (one command; build while the old version serves; migrate gate; health waits;
previous code kept; bundle-based rollback; migrations not reversed). Since CL-50 the deploy kit's `--keys` upload is
authoritative for its key names (one missing from the keys file is removed from the server's settings file), provider
settings the code no longer reads are removed from the server's settings file after a healthy start, and a missing
client or email key is warned about. These kit changes reach the server with the staging rollout (§10, not yet
deployed). On staging, the front-door hook then also accepts vetted site files of other BeeSoft services from
`/opt/edge/sites.pending/` (exactly one site block for an allow-listed host bound to one upstream; no placeholders,
quotes, backslashes or control characters, comment lines included, since Caddy expands a `{$VAR}` placeholder even in a
comment; anything else is refused into `/opt/edge/rejected/`): this is how the BeeSoft
Social API's site reaches the shared Caddy (CL-43). The configuration is validated from a private stage (0700): only
its Caddyfile and site files are made readable to the validation container. Monitoring: container health checks (every
service), `/health/` (process liveness), `/api/v1/system/health/` (database check; use it for availability probes),
`/api/v1/system/status/` (admin; reports the database, the cache, the task queue and one entry `beesoft_social_api`:
unconfigured, unhealthy (key refused), unavailable (not reachable), healthy or degraded, from one request to the
service's `/v1/status`, which calls no provider: whether it is configured and reachable, each capability's state and
the service's version) and `/api/v1/system/metrics/` (admin), backup
freshness (unhealthy after 26 h), the audit trail and `verify_audit_chain` (monthly). The BeeSoft Social API, once
deployed: its container health check probes `/healthz` every 30 s on BeeSoft's server (shown by its kit's `dc.sh ps`;
`dc.sh check` shows the hardening, the registered clients and which provider keys are set);
`https://social-api.beesoft.com.ng/healthz` will answer publicly, without a key or provider call, for uptime monitoring
(which tool watches it: BeeSoft's decision, and NITDA's monitoring tool, §12). The console's System page shows
fixed sample values and must not be used for monitoring (KD-03). Schedules: backups 01:30 UTC, audit purge 02:30, collected-data purge 03:00, user flow schedules. Support
targets (checklist D-12): 99.5% monthly availability; P1 4 hours, P2 24 hours, P3 5 working days.

## 12. Inputs BeeSoft or NITDA must supply (placeholders in the documents)

BeeSoft Project Manager: Ahmad Abbati Bako, +2347031015096, ahmadabbati@beesoft.com.ng (in every document's control
table). For submission 1 (23 November 2026: Stages A to C) BeeSoft chose to drop every other placeholder: the
submitted documents carry none; unknown values are left out, decisions are stated as owned by NITDA. The list below
remains the record of what is still to be supplied.


BeeSoft: contract number and start date; Project Manager (name, phone, email); key personnel and certifications;
commercial figures of the BOQ (development, support); support contacts and hours; confirmation of the Phase I
delivery history and IP position; sub-contractors (if any) beyond the listed providers. NITDA: production VM(s),
hostname, network/TLS choice, whether root SSH is allowed, outbound access (proxy, registry mirrors), backup storage
and the backup custodian's age public key, the monitoring tool, the repository platform for the deposit; DPO decisions (classification, retention, DPIA); Legal (lawful basis,
IP clause); platform API arrangements (X Enterprise, Meta, Google/YouTube, TikTok); NDEPS/SRAP KPI baselines; UAT
users; licensed testing organisation for VAPT; NITDA PRD/SRS templates (the documents use a standard structure until
they are provided).

For issue 1.1 (the move to the BeeSoft Social API, C-02 CL-42 to CL-50): NITDA: the NITDA–BeeSoft processor agreement
(Procurement and Legal: sub-processor list, advance notice, no storage, audit, deletion and return); the DPO's decision
on production data in transit through Finland (or an instance in Nigeria); ITD's outbound rule from the production VM
to `social-api.beesoft.com.ng` (HTTPS) and, optionally, NITDA's egress range for the production client's address
allowlist; the Desk Officer's acknowledgement of notice N-01 (C-08 §6.1). BeeSoft: confirmations, as account holder,
of paid tiers and processor terms with P1 (Google), P2 (API Direct) and P3 (NewsData.io), and that its news plan
permits the attribution wording "News: BeeSoft Social API"; the `[service fee]` in A-06, from BeeSoft's commercial
lead; the `sentinel-production` client key, issued at the production gate.

## 13. Writing rules for the documents

- British English; plain, exact, short sentences; no marketing language. Name things the way the code and console do.
- Say what is **implemented and verified** (cite the evidence), **implemented** (not yet verified in production),
  **planned** (owner, date), or a **NITDA decision**. Never claim a certification, clearance or approval not granted:
  "designed to meet", "aligned with", "evidence for".
- Production is NITDA's infrastructure; staging is BeeSoft's; the BeeSoft Social API is BeeSoft's service. Do not
  present staging as production.
- Deep Trace: Phase II; the current page is a preview with static sample data.
- No secrets, passwords, tokens or key material; no server IP addresses; refer to hosts by name ("BeeSoft's server at
  Hetzner, Helsinki").
- **Vendor and model names** (every term in the BeeSoft Social API's `ops/legacy-terms.txt`, and any model name such as
  gemini-…) appear only in this file, `research/`, `evidence/` (historical), C-01 (unchanged, v1.0),
  `diagrams/data-flow.dot` and the five disclosure documents C-08, D-06, A-09, B-02 and B-05. **Model names** appear
  only in B-05, C-08 and D-06 (and this file). Every other document says "the BeeSoft Social API" and, where a provider
  matters, "the AI provider (C-08 P1)", "the social data provider (C-08 P2)", "the news provider (C-08 P3)", "the
  enrichment provider (C-08 P4)", or "the providers behind the BeeSoft Social API (C-08, P1 to P4)"; past states the
  same way ("Phase I called the AI provider directly (C-08 P1)"). Model aliases (`bsa-ai-1`) may appear anywhere.
- **No placeholders in square brackets**, except `[service fee]` in A-06 (filled by BeeSoft's commercial lead), which
  is listed again at the end of A-06 under "Inputs needed". Unknown values are left out; decisions are stated as owned
  by NITDA (DPO, Legal, Procurement, ITD) or BeeSoft.
- **Versioning (issue 1.1, 2 December 2026):** a changed document gets `version: "1.1"` and `date: 2026-12-02`; its
  `history` keeps the 1.0 entry and adds `{version: "1.1", date: 2026-12-02, change: "<what changed in this document>;
  news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}` (if it has no `history`, both
  entries). A document with no needed change stays version 1.0 of 22 November 2026, untouched. "As of" dates inside
  changed documents are updated. Status: "Draft for Desk Officer review".
