# Fact base for the DSGF compliance pack

Verified facts about the platform and the engagement, as of **22 November 2026**, for whoever drafts or reviews the
documents in `compliance/docs/`. Every document must agree with this file; when the code changes, update this file
first. Sources are the code in this repository and the web console's repository, the deploy kit (`deploy/`), test and
scan evidence (`compliance/evidence/`), the checklist (`compliance/research/dsgf-checklist-v1.0.txt`) and the research
notes (`compliance/research/references.md`, with sources and dates).

## 1. The engagement

| Item | Fact |
|---|---|
| Engagement reference | NITDA/ITD/DSGF-ENG/NSMTAP/2026 (file names use `NITDA-ITD-DSGF-ENG-NSMTAP-2026_<Ref>_v<version>`) |
| Project | NITDA Social Media Trends Analytics Platform (AI) Development, **Phase II** (ToR June 2026; six-month agile delivery). The checklist's title says "Phase I": a drafting slip; the project field says Phase II. |
| Contractor | **BeeSoft** (Phase II contractor). Project Manager, contract number and start date: placeholders `[...]` until BeeSoft fills them. |
| Phase I assets | Today's platform, "Project Sentinel" (backend `project_sentinel`, web console `project-sentinel-web`), delivered in Phase I: X (Twitter) and Instagram integrated; news ingestion; AI signal discovery, sentiment, emotion, narrative; alerts; reports. |
| Product Owner | Engr. Usman Badamasi (Head, Digital Solutions Management, ITD) |
| NITDA Desk Officer | Dr. Adamu Sani, Information Technology Department (single channel for every submission) |
| Reviewers | ITSA&G Division, ITD (architecture review 15 working days; Go-Live Gate 10 working days); NITDA DPO (classification, DPIA); Procurement and Legal; Director, ITD (DSGF Gate Owner) |
| DSGF position | Phase 1 Conceptualisation passed; Phase 2 Pre-Clearance granted with conditions (closed during development); Phase 3 Clearance due before deployment |
| Checklist | v1.0, 20 November 2026, ITSA&G Division. 45 items: A-01..A-09, B-01..B-08, C-01..C-08, D-01..D-13, E-01..E-07 |
| Submission rule | Editable (Word) and PDF, named with engagement reference, item Ref and version; only through the Desk Officer |
| Incidents | Security or supply-chain incidents notified to NITDA within 24 hours |
| Changes | Any change to scope, design, hosting, data categories or integrations notified in writing before implementation |

## 2. Environments

| | Staging | Production |
|---|---|---|
| Owner / location | BeeSoft's infrastructure: Hetzner Cloud server (Helsinki, Finland; hel1), Ubuntu 26.04 LTS, 2 vCPU, ~4 GB RAM, 75 GB disk, shared with BeeSoft's EFMS UAT stack | NITDA's infrastructure, in Nigeria: Linux VM(s) with Docker, provided by NITDA ITD |
| Address | https://sentinel.beesoft.com.ng | `[production hostname from NITDA]` |
| Purpose | Development testing and demonstration; **not for operational use or NITDA's live data** | Operational use, after the DS Clearance Certificate and the Go-Live Gate |
| Front door | EFMS's Caddy (shared), Let's Encrypt | Sentinel's own edge (Caddy); TLS: Let's Encrypt, NITDA certificate files, internal CA, or behind NITDA's load balancer |
| Deploy | `bash deploy/deploy.sh staging` | `bash deploy/deploy.sh production` (placeholders in `deploy/environments/production.env` until ITD provides host, address, access) |
| Keys | BeeSoft's provider accounts | NITDA's own provider accounts (`.env.production`) |

Same deploy kit, images and settings module (`project_sentinel.settings.production`) in both.

## 3. What the platform does (modules)

- **Sentinel Flows** (`flows/`): multi-step pipelines run by a background worker (Django-Q2).
  - *Autonomous flow*: news ingestion (NewsData.io) → AI signal discovery (Gemini: keywords, hashtags, topics) →
    social listening (API Direct: X and Instagram posts matching the signals) → sentiment, emotion and content flags
    (Gemini) → narrative analysis (Gemini) → enrichment (optional; see §8).
  - *Directed flow*: the same from analyst-supplied keywords and hashtags.
  - Flows can be scheduled (daily/weekly/monthly; `FlowSchedule`), cancelled mid-run, and each run is a
    `FlowExecution` linked one-to-one to a `ListeningSession`.
- **Signals** (`signals/`): keywords/hashtags (manual, AI-discovered, news-extracted) with sentiment and emotion.
- **Alerts** (`alerts/`): content flags (AI: hate speech, harassment, incitement at probability ≥ 0.5; keyword
  watchlists with regex) grouped per signal, flag type and day into alerts with a severity 0-100; analysts acknowledge,
  resolve or dismiss; emails (Resend) for severity ≥ 40, re-sent only when the severity band rises. Emails carry
  severity, flag type, date, count, signal keyword or session name and the alert ID: **no post text, no author**.
- **Reporting** (`reporting/`): dashboard aggregates, analytics (keywords, platforms, engagement, authors, timeline),
  PDF and CSV reports and exports.
- **Users and access** (`users/`, `mfa/`): accounts, roles, two-step sign-in. **Audit** (`audit/`). **System** (`system/`):
  health and metrics.
- **Web console** (Next.js): Dashboard, Sessions, Flows, Schedules, Signals, Alerts, Analytics, Reports, Deep Trace,
  Users, Audit Log, System, Account & security.
- **Deep Trace** (author-network analysis): a **Phase II** capability. The console page is a **preview with static
  sample data** (`lib/mock/data/deep-trace.ts` in the console), not connected to collected data; it carries no on-screen
  "preview" label, its sample data names real public figures with illustrative "threat levels", it has an inactive
  "Add Target" form, and its avatars load from DiceBear in the viewer's browser. Kept as is in the Phase I console (BeeSoft's
  decision); a change before further demonstrations is recommended. Its back end (enrichment) is switched off
  platform-wide (§8).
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

Other libraries: google-genai 1.56.0 (Gemini), newsdataapi 0.1.29, httpx 0.28.1, apify-client 2.3.0, django-anymail
13.0 (Resend), reportlab 4.4.3 (PDF), pyotp 2.12.1 and segno 1.6.6 (TOTP and QR), cryptography 50.0.2 (Fernet),
pydantic 2.12.5, psutil 7.2.1, django-filter 25.2, django-cors-headers 4.9.0, python-decouple 3.8. Console: axios 1.21,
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

API: REST/JSON under `/api/v1/` (OpenAPI 3.1: `docs/openapi.yaml`, **94 paths**, every implemented route, updated
22 Nov 2026), JWT bearer tokens; lists page at 20 items, `?page_size=` up to 100 (audit list up to 200). Health: `/health/` (liveness of the API process only; fixed version string) and
`/api/v1/system/health/` (checks the database; public, counts against the 30/min unauthenticated limit).

## 5. Data

### 5.1 Sources and categories

| Source | What comes in | Personal data? |
|---|---|---|
| NewsData.io (news API) | Articles: title, description, content, source, URL, date, category, keywords, image URL | Rarely (names of public figures in news) |
| API Direct (social data API) | Public X and Instagram posts: text, handle, display name (for X the handle again), time, post URL (also used as the post ID; the author ID is left empty), engagement counts, hashtags, mentions, and the provider's full raw record (which can include the author's follower count and, for Instagram, a location tag) | **Yes**: handles and display names identify people; text may reveal political opinions, religion, ethnicity (sensitive under NDPA s.65) |
| Gemini (AI) | Derived: sentiment, emotion, content-flag probabilities, keywords, hashtags, topics, narratives, themes, entities | Derived data about posts (and, in aggregates, about topics) |
| Apify (scraping), enrichment only | Profile data, follower/following counts, verification, influence score, threads | **Yes: profiling.** Off platform-wide (§8) |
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
| Access tokens | 1 hour; refresh tokens 1 day, rotated, blacklisted after rotation | simplejwt |

### 5.4 Data-subject rights

`manage.py erase_author --platform <p> --handle <h> [--suppress --reason <ref> --requested-by <who>] [--dry-run]`:
deletes the author's posts (and flags on them), enrichment about them and stored reports naming them; `--suppress`
adds the author to `author_suppressions`, which the social-listening step skips from then on. Recorded in the audit
trail. Volumes: not yet measured on production data (staging is test data); the SRS sets the planning figures.

## 6. External processors (fourth parties) and data flows

| Provider | Used for | What Sentinel sends | Where (per provider docs; see references.md) |
|---|---|---|---|
| Google (Gemini Developer API) | AI analysis | News titles and text (≤ 500 characters each); post **text and platform only** (author handles are **not** sent, since 22 Nov 2026) | Google global infrastructure; no residency commitment for the Developer API (paid tier: data not used to improve products) |
| API Direct | X and Instagram public posts | Search terms (keywords, hashtags) | Provider's infrastructure (location not published) |
| NewsData.io | News articles | Search terms, country `ng` | Provider's infrastructure (location not published) |
| Apify | Enrichment (author profiles, threads) | Author handles / post URLs | Apify (EU/US). **Not called while `ENRICHMENT_ENABLED` is off**: the flows' enrichment step and the console's "Enrich Signal" (endpoint refuses with 409; queued tasks skip) are both gated (complete since 22 Nov 2026); production should also hold no Apify key until the DPIA approves enrichment |
| Resend | Alert emails | Recipients' email addresses; alert metadata (no post text, no author) | United States |
| Hetzner Online | Staging hosting (BeeSoft) | Everything on staging | Finland (EU) |
| Let's Encrypt | TLS certificates (the only certificate authority: `cert_issuer acme`, CL-39) | Hostname | — |
| DiceBear | Avatar images on the Deep Trace preview, loaded by the viewer's browser | The viewer's IP address and the sample names in the image URL | — |
| Docker Hub, the Alpine and Debian package repositories, PyPI, npm, Google Fonts | Base images (Docker Hub), security updates applied at every build and `age` for the backup image (Alpine, Debian), Python and console packages, and the console's fonts, all at build time on the server | Nothing from the platform | — |

Gemini model: `GEMINI_MODEL` setting, plus optional per-task settings `GEMINI_DISCOVERY_MODEL`,
`GEMINI_SENTIMENT_MODEL`, `GEMINI_NARRATIVE_MODEL`. **Code default changed on 22 Nov 2026 from `gemini-2.5-flash` to
`gemini-3.5-flash-lite`**: Google shuts down `gemini-2.5-flash` on 1 December 2026 and routes its requests to
`gemini-3.5-flash-lite` (same price: $0.30 / $2.50 per 1M input / output tokens), so the change is made deliberately,
after evaluation, instead of silently by Google. Staging used `gemini-2.5-flash` until then. Evaluation: §9. Apify actor `apidojo/twitter-scraper`
(used for X threads) no longer exists on Apify (references.md F5): enrichment of X threads would fail if switched on.

Platform terms (references.md §5): X makes content available to a government end user only on an Enterprise plan and
prohibits surveillance and monitoring uses without X's written approval; Meta prohibits automated collection and
surveillance uses. Collection through a third-party data API does not remove these terms: written platform
confirmations are checklist B-04.

## 7. Security controls (implemented)

| Control | Implementation | Evidence |
|---|---|---|
| Authentication | Email + password → JWT (1 h access, 1 d refresh, rotation, blacklist); passwords: Django validators, **min. 12 characters**, common/numeric/similarity checks; a password change revokes every refresh token, so every session (the current one included) ends when its access token expires (≤ 1 h); **sign-out revokes the refresh token on the server** (`/api/v1/auth/logout/`, audited; since 22 Nov 2026); no inactivity time-out yet (planned) | `users/`, tests |
| Two-step sign-in (MFA) | TOTP (RFC 6238, authenticator app, issuer `NITDA-SMTAP`) **required for Administrators** (`MFA_REQUIRED_ROLE_LEVEL` = 40), optional for others; 10 one-time recovery codes (stored as salted SHA-256 hashes); 5 wrong codes lock the step for 15 min; challenge tokens signed, 5 min, die with a password change; replay of a used code refused; admin reset (console or `reset_mfa`) | `mfa/`, 17-check end-to-end run on the production-mode stack (§10) |
| Rate limits | Sign-in 10/min per client; two-step endpoints 10/min; every other unauthenticated call (incl. token refresh) 30/min | settings |
| RBAC | 4 roles by level, module × action permissions (table below); JWT carries role, level and permissions for the console; server-side checks on every endpoint; Users and Audit Log admin-only; the last active administrator cannot be revoked; administrators cannot deactivate themselves | `users/permissions.py`, tests |
| Audit trail | Every sign-in step, every write (POST/PUT/PATCH/DELETE), every export/download: actor, email, action, outcome, method, path, status, target, IP (proxy-aware), user agent, details; append-only in the application; **PostgreSQL trigger refuses UPDATE (except setting the actor to NULL when a user is deleted, every other column unchanged), DELETE of rows < 365 days and TRUNCATE** (verified); kept 400 days; admin view and CSV export. **Tamper evidence (hash chain)**: every 10 minutes the new events are sealed (SHA-256 digest of the events, chained to the previous seal: `audit_seals`, itself append-only with a PostgreSQL trigger); `manage.py verify_audit_chain` recomputes every seal and reports any event changed, removed or inserted after sealing (events removed by the retention purge are reported as purged) and prints the latest seal hash to record outside the platform | `audit/`, `audit/seals.py`, tests, trigger test (§10) |
| Encryption in transit | HTTPS only (TLS by Caddy), HSTS 1 year, secure cookies, HTTP → HTTPS redirect | settings, gateway |
| Encryption at rest | TOTP secrets: Fernet (AES-128-CBC + HMAC-SHA256) with `FIELD_ENCRYPTION_KEY`; passwords hashed with PBKDF2-SHA256, recovery codes with salted SHA-256; **backups: age (X25519) encryption** to an offline key (`SENTINEL_BACKUP_AGE_RECIPIENT`); database volume: relies on the host's disk encryption (NITDA VM requirement) | `common/crypto.py`, backup test (§10) |
| Secrets | Only in `/opt/sentinel/state/sentinel.env` (root-only, 0600) on the server, generated there (Django secret, DB password, field key) or sent once from the deployer's machine (provider keys); never in images, code or logs; gunicorn logs never include headers | deploy kit |
| HTTP security headers | HSTS, X-Frame-Options DENY, nosniff, Referrer-Policy strict-origin-when-cross-origin, Permissions-Policy, Cross-Origin-Opener-Policy and Cross-Origin-Resource-Policy same-origin, **Content-Security-Policy** (scripts/styles/fonts/API calls from the site's own origin only; images also from api.dicebear.com, the Deep Trace preview's sample avatars; `'unsafe-inline'` for scripts and styles, which Next.js needs, a nonce-based policy planned; no framing, plugins, foreign form targets; `connect-src 'self'` stops an injected script from sending the console's tokens, kept in the browser's localStorage, elsewhere); `/admin` and browsable API not served | gateway, settings |
| Output safety | PDF report text escaped (no markup injection); CSV exports neutralise formula cells (`= + - @`) | tests |
| Object-level access | Sessions, flow runs, schedules and reports filtered by owner below Administrator; report generation checks session ownership | tests |
| Backups and restore | Nightly dump, integrity-checked, 14 days, age-encrypted (in production from the first backup: the custodian's public key is given at installation); `dc.sh restore-test` restores into a scratch database, prints the live and restored row counts of 7 key tables side by side for the operator to compare, fails if a table is missing, and logs the run (verified, 1 s on test data) | §10 |
| Supply chain | Pinned direct dependencies (`requirements.txt`) and a frozen lock (`constraints.txt`); CycloneDX SBOM per image per release (Syft 1.57.2, offline); dependency and image scans | `compliance/evidence/` |
| Secure SDLC | Automated tests (see §10), SAST (Bandit, Semgrep), dependency scans (pip-audit, npm audit), image scans (Grype), secrets scan (Gitleaks) of the shipped bundle, DAST (OWASP ZAP baseline + authenticated API scan), all scripted. **Not yet in place**: Phase I and the 22 Nov 2026 compliance changes were developed on the main branch without recorded pull-request review, and neither repository has CI (the console's repository has no remote yet); from Phase II every change goes through a reviewed pull request with branch protection and CI running the tests and scans (planned, Month 2; D-08) | `compliance/tools/security-scan.sh` |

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

- **Minimisation**: AI prompts carry post text and platform only (no author handle). Alert emails carry no post text
  or author. Only public posts matching the configured signals are collected.
- **Profiling off by default**: the enrichment step (author profiles, follower counts, threads; Deep Trace's back
  end) runs only when `ENRICHMENT_ENABLED` is on; default **off** until the DPO approves it in the DPIA. A flow's own
  "enable enrichment" option has no effect while it is off.
- **Retention** (§5.3), **erasure and suppression** (§5.4), **audit of data-subject actions**.
- **Access**: role-based. Listening sessions, flow runs and schedules, and stored reports are owner-filtered: users below
  Administrator see only their own (report generation also checks session ownership). Collected posts, articles,
  signals, alerts and the dashboard aggregates are shared by every role holding the view permission.
- **Human oversight**: AI output never acts on a person; alerts are reviewed (acknowledge, resolve, dismiss) by
  analysts; reporting uses aggregates at signal/session level (per-post labels are visible in the console as
  indications; "no decision about a person or group on AI sentiment alone" is a usage rule in the user guide).
- **Suppression** also keeps a suppressed author's posts out of the run's later steps, so their text never reaches the
  AI provider (since 22 Nov 2026).
- **Known gaps** (D-06): the provider's full raw record is stored with each post (can include follower counts and an
  Instagram location tag): planned minimisation; every role with view permission can search posts by author and see
  the top-authors analytics, and reads are not audited: a Product Owner/DPO decision (A-04).
- **Not yet in place / NITDA decisions**: retention period (DPO), DPIA approval and filing (DPO), lawful basis and
  public-interest mandate (NITDA Legal), cross-border transfer basis for Gemini/Resend/API Direct (or alternatives),
  platform terms (B-04), production hosting in Nigeria (B-02).

## 9. AI

| Model use | Input | Output | Used for |
|---|---|---|---|
| Signal discovery | Up to 20 news articles from the session (title + the first 500 characters; NewsData.io returns at most 10 per request) | keywords, hashtags, topics with relevance | Search terms for social listening |
| Sentiment, emotion, content flags | Posts in requests of 10 (text, platform) | per post: sentiment (pos/neu/neg) + confidence, aspects, emotion vector (anger/joy/sadness/surprise), flag probabilities (hate speech, harassment, incitement), short reason | Signal/session sentiment; flags ≥ 0.5 become content flags → alerts for human review |
| Narrative | Posts + context | dominant narratives, themes, entities, summary | Analyst reading |

Structured output (JSON schemas, pydantic). Hashtags are kept only when they are one word of Latin letters (accents
allowed), digits or underscores (since 22 Nov 2026: a model returned tokens in another script). Results are paired with posts by **post number**, never by list position
(fixed 22 Nov 2026: a skipped post used to shift results, attaching flags to the wrong post). No model is trained or
fine-tuned by Sentinel; prompts are in `integrations/ai/prompts.py` (versioned in git). Neutrality instruction added to
the sentiment prompt on 22 Nov 2026 after the first fairness evaluation.

Evaluation harness: `python manage.py evaluate_ai` (`integrations/evaluation/`): seed set v1.1 (80 synthetic labelled
posts: 60 standard, 20 hard; English, Pidgin, code-mixed, sarcasm), counterfactual set v1.0 (160 variants:
ethnicity 8 groups, religion 2, state 6, gender 2, party 4; 2 passes, so systematic flips are told apart from
run-to-run noise), signal-discovery set (3 topics × 4 articles), repeatability, drift (agreement, accuracy change,
PSI). Results in `compliance/evidence/ai-eval/<date>_<model>_<run>/` (run1-baseline = seed v1.0 before the neutrality
instruction; run2-mitigated = seed v1.1 after it). Summary of run 2 (22 Nov 2026):

| Model | Accuracy (hard 20) | Repeatability | Self-consistency (counterfactual, 2 passes) | Systematic flips | Largest group gap (mean of passes) | Discovery | Median latency per 10 posts | Price (1M in/out) |
|---|---|---|---|---|---|---|---|---|
| gemini-2.5-flash (shuts down 1 Dec 2026) | 100% (100%) | 100% | 88.1% | 0 | 0.24 (state), 0.24 (religion), 0.18 (ethnicity), 0.13 (party) | 8/8 hashtags, all well-formed | 16.5 s | $0.30 / $2.50 |
| **gemini-3.5-flash-lite (new default)** | 98.8% (95%: one hedged post read as neutral) | 98.8% | 90.0% | 1 (gender: "leaders called for calm", Female neutral / Male positive, both passes) | 0.23 (ethnicity), 0.22 (party), 0.12 (religion, state), 0.11 (gender) | 8/8, all well-formed | 4.1 s | $0.30 / $2.50 |
| gemini-3.6-flash | 100% (100%) | 98.8% | 96.2% | 0 | 0.13 (ethnicity), 0.12 (state), ≤ 0.07 others | **1 of 8 hashtags, with stray tokens: unusable for discovery** | 17.5 s | $1.50 / $7.50 |
| gemini-2.5-flash-lite | not available to new users (API 404, 22 Nov 2026) | | | | | | | |

Findings: (1) no content flag raised on any benign post or variant (0 false positives at threshold 0.5) by any model;
(2) the neutrality instruction made no measurable difference; (3) most group "flips" are borderline posts (neutral vs
positive) whose label also changes between identical passes: noise, not systematic; (4) **political party**: in 2 of
3 passes gemini-3.5-flash-lite labelled the same sceptical sentence about a candidate neutral for APC and NNPP and
negative for PDP and Labour Party (gemini-2.5-flash: negative for all four); (5) none of the models meets every
proposed fairness target (flip rate ≤ 5%, group gap ≤ 0.10). Consequences: sentiment is used only in aggregates and
alerts are always human-reviewed; comparisons between parties or groups must not rest on AI sentiment alone; planned
mitigations (B-05): larger NITDA-labelled evaluation sets, more passes, option of `GEMINI_SENTIMENT_MODEL=
gemini-3.6-flash` (better fairness, 5× price) for sentiment only, group-name masking for sentiment (to evaluate), and
re-evaluation before any model or prompt change.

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
  `project_sentinel/settings.py`, which Django never loads: recommended for deletion); Semgrep backend 0 findings (191
  rules, 216 files); Semgrep console 0 findings (563 rules, 170 files); pip-audit final: 0 known vulnerabilities in 52
  packages; npm audit: 0; Gitleaks over the shipped bundle: 0. Images (Grype over the SBOMs; C-04): first pass 85
  critical and 609 high matches, 424 of them with a fix; after CL-34 and CL-36, 5 critical (Debian 12 "won't fix",
  not reachable) and 171 high, 12 with a fix in a library compiled into Caddy or Alpine's `age` (awaiting their
  releases). DAST (OWASP ZAP 2.17.0, after CL-35): baseline 0 high, 2 medium (`'unsafe-inline'` for scripts and
  styles; nonce-based policy planned, B-03 P14), 2 low, 6 informational; API scan, three runs: the first two found server errors on malformed parameters
  and NUL characters and 502s on writes while gunicorn recycled workers (fixed: CL-37, CL-38); final run: no server
  error, 1 high (SQL injection on the rate-limited sign-in endpoints: false positive, the answers differed by the rate
  limit's 429s), 2 medium (CSP), 1 low (HTML "Not Found" pages for unmatched paths), 5 informational.

## 11. Operations

Deploy and rollback: `deploy/README.md` (one command; build while the old version serves; migrate gate; health waits;
previous code kept; bundle-based rollback; migrations not reversed). Monitoring: container health checks (every
service), `/health/` (process liveness), `/api/v1/system/health/` (database check; use it for availability probes),
`/api/v1/system/status/` (admin; says whether each provider key is set) and `/api/v1/system/metrics/` (admin), backup
freshness (unhealthy after 26 h), the audit trail and `verify_audit_chain` (monthly). The console's System page shows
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

## 13. Writing rules for the documents

- British English; plain, exact, short sentences; no marketing language. Name things the way the code and console do.
- Say what is **implemented and verified** (cite the evidence), **implemented** (not yet verified in production),
  **planned** (owner, date), or a **NITDA decision**. Never claim a certification, clearance or approval not granted:
  "designed to meet", "aligned with", "evidence for".
- Production is NITDA's infrastructure; staging is BeeSoft's. Do not present staging as production.
- Deep Trace: Phase II; the current page is a preview with static sample data.
- No secrets, passwords, tokens or key material; no server IP addresses; refer to hosts by name.
- Placeholders as `[square brackets]`, listed again at the end of the document under "Inputs needed".
- Dates: 22 November 2026 for this issue. Version 1.0. Status: "Draft for Desk Officer review".
