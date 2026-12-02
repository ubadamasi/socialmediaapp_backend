---
ref: A-05
title: Phase I Assets Inventory and Gap Assessment
item: "Phase I assets: architecture, source code, data, IP position, state of the Phase I vendor, gap assessment"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Providers referred to by C-08 ID (Phase I called them directly); architecture, IP position and AI statements updated for the BeeSoft Social API and model aliases; correction on author handles in AI requests (CL-45); F-06 closed for new records; F-07 attribution \"News: BeeSoft Social API\" (CL-47); F-01, F-08, F-10, G-03 to G-05 and G-07 updated; adapters in the reuse table superseded by CL-42; F-12 closed (legacy settings file deleted); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document records what Phase I delivered, what was tested and how, and what is unfinished against the Phase II
scope (Terms of Reference of June 2026, as the DSGF Compliance and Close-out Checklist v1.0 of 20 November 2026 states
it) and against that checklist. It ends with a reuse-or-rebuild recommendation for each component.

The assessment covers the two repositories of the platform known in code as "Project Sentinel" (in Phase I documents
also "NITDA Social Listening Tool" and "NITDA-SMTAP"): the backend `project_sentinel` and the web console
`project-sentinel-web`, the deployment kit in the backend repository (`deploy/`), and the Phase I documents listed in
section 3. The code was read as it stood on 22 November 2026. Issue 1.1 (2 December 2026) updates the statements that
the move to the BeeSoft Social API changed (C-02 CL-42 to CL-50): the platform no longer calls the news, social data, AI
and enrichment providers itself but reaches them through that BeeSoft service (C-08 P0; the providers are C-08 P1 to
P4). Commercial records of Phase I are outside its scope.

| Checklist A-05 element | Where it is answered |
|:---------------------------------------------|:------------------------------|
| Current architecture | Section 4 |
| Source code | Section 5 |
| Data | Section 6 |
| IP position | Section 7 |
| State of the Phase I vendor | Section 8 |
| Test what exists | Section 9 |
| Gap assessment (what is unfinished; only X and Instagram integrated) | Section 10 |
| Reuse or rebuild recommendation | Section 11 |
| Desk Officer actions (records, IP with Legal, NITDA repository) | Section 12 |

# 2. Summary

- Phase I delivered a working platform for **X and Instagram** only, with news ingestion, AI signal discovery,
  sentiment, emotion and narrative analysis, content-flag alerts, reports and role-based access. Facebook, YouTube and
  TikTok are not integrated.
- **Deep Trace** (the content-tracing module) is a console page with static sample data and no back end. It is a
  Phase II capability. Its back end, author enrichment through the enrichment provider (C-08 P4), is to stay off until
  the DPIA approves it (the BeeSoft Social API also refuses it for every client), and the provider's tool used for X
  threads no longer exists (G-03).
- The AI provider (C-08 P1) shut down the model Phase I used on **1 December 2026**. The code default had moved on
  22 November 2026, after an evaluation of three models, to the model that the BeeSoft Social API now serves as alias
  `bsa-ai-1` (B-05 names the models). No model evaluated meets every proposed fairness target, and `bsa-ai-1` did not
  either when evaluated through the BeeSoft Social API on 2 December 2026 (G-05).
- Phase II added the security and data-protection controls listed in section 10.2 (two-step sign-in, a tamper-evident
  audit trail, retention, erasure, the enrichment switch, encrypted backups, a hardened deployment kit, security
  headers, patched dependencies, SBOMs, an AI evaluation). They were verified on a production-mode stack on
  22 November 2026; production itself is not yet provisioned.
- Phase I called the news, social data and AI providers directly (C-08 P3, P2, P1). Since CL-42 the platform reaches
  them only through the **BeeSoft Social API**, BeeSoft's own service, on BeeSoft's provider accounts (CL-44). It holds
  no provider key, keeps author handles out of AI requests and no longer stores the providers' raw records with new
  posts and articles (CL-45; a correction to issue 1.0, which said handles were never sent: until then the handle
  reached the AI provider inside the post text, section 10.2). This is implemented and verified locally (1 to
  2 December 2026) and not yet deployed: staging still runs the earlier release.
- The code review found twelve further gaps (section 10.3). Two were closed on 22 November 2026: the signal page's
  "Enrich Signal" action is now under the enrichment switch (F-01), and a suppressed author's posts no longer reach the
  run's later steps (F-04); the console's dashboard shows a news attribution, since CL-47 "News: BeeSoft Social API"
  (F-07, in part). The legacy settings file was deleted on 2 December 2026 (F-12). Three of the open ones matter, in BeeSoft's view, before any production use: the Deep Trace sample
  data names real public figures with a "threat level" (F-02; the page is kept as it is for now, and BeeSoft recommends
  a change); every signed-in role can search all collected posts by author (F-03); and the provider's full raw record
  was stored with every post (F-06; closed for new records by CL-45, not yet deployed).
- Recommendation: **reuse** the backend, the console and the deployment kit with the remediations in section 11;
  **rebuild** Deep Trace in Phase II only after design approval, the DPIA and the platform confirmations (B-04).

# 3. Phase I deliverables

## 3.1 Phase I documents found

| Document | Date | What it records |
|:----------------------------------------|:-------------|:--------------------------------------------------------|
| NITDA Social Media Deliverables Checklist (NITDA's assessment) | — | Content monitoring "Partial" (X and Instagram only); emotion analysis, alerts, RBAC, content tracing, documentation and phase report "Not Implemented"; sentiment, historical retrieval, backend "Implemented" |
| Engineering Response to Deliverables Checklist | May 2026 | Every row "Implemented" except dark-web monitoring ("Out of Scope"); Facebook, TikTok, YouTube, LinkedIn, Boolean and geolocation filters, misinformation flagging and the full content-tracing graph positioned for Phase II; "All posts, articles, and signals are retained indefinitely" |
| Project Phase Report, Phase 1 | 14 May 2026 | Phase 1 complete; 70 automated tests passing; development on a file-based database |
| NITDA-SMTAP Project Completion Report (PDF, 17 pages) | September 2026 | Deliverables table (all completed except 1f, out of scope); 88 automated tests passing; Deep Trace described as "the foundation of the Content Tracing Module" |
| Product Requirement Document and Technical Requirement Document (Markdown) | Undated (MVP) | Flows, modules and provider adapters; social listening through an earlier social data provider (since replaced by the social data provider C-08 P2, now behind the BeeSoft Social API); admin-only operation |
| Documentation and Training Manual ("Analyst's Manual") v1.0, 37 pages, 20 screenshots | May 2026 | Console user guide; chapter 9 describes Deep Trace as continuous tracking of individuals |
| OpenAPI specification (`docs/openapi.yaml`) | Maintained; completed 22 November 2026 | 94 API paths: every implemented route |
| Front-end UI/UX description (Markdown, web repository) | Undated | Console screens and flows |

None of these is in a NITDA template. Phase II replaces them with the PRD (A-04), the SRS (B-06), the design pack
(B-01) and the manuals (C-07, D-11).

## 3.2 Deliverables against what the code does today

| # | Phase I deliverable | Phase I status | Found on 22 November 2026 |
|:---|:--------------------------|:------------|:---------------------------------------------------------|
| 1 | Content monitoring | Completed (X, Instagram) | Implemented for X and Instagram through the social data provider (C-08 P2; through the BeeSoft Social API since CL-42). Facebook, YouTube, TikTok: none. Collection runs in batches (on demand or scheduled), not as a stream. |
| 1a | Sentiment analysis | Completed | Implemented (AI provider C-08 P1; through the BeeSoft Social API since CL-42). Results kept per signal and per session; per-post scores are not stored. |
| 1b | Emotion analysis | Completed | Implemented (anger, joy, sadness, surprise), per signal and per session. |
| 1c | Real-time alerts, crisis mentions, emerging threats | Completed | Implemented as AI content flags (hate speech, harassment, incitement) and keyword watchlists, raised when a flow runs. Trending-keyword detection over time and an entity-monitoring model: not implemented. |
| 1d | Boolean search and filters | Completed (keyword, hashtag, sentiment, emotion, platform) | Keyword and hashtag search and console filters. Boolean query builder, language and geolocation filters: not implemented. |
| 1e | Historical data retrieval | Completed | Date-range filters over stored data. Phase I kept everything indefinitely; Phase II added a retention period (section 10.2). |
| 1f | Dark web and private communities | Out of scope | Not present. |
| 1g | Automated alerts with severity | Completed | Implemented: severity 0-100, four bands, bucketing, email from severity 40. Misinformation flagging: not implemented. |
| 2 | Content tracing | Completed (foundation) | Deep Trace page: static sample data, no back end (F-02). Enrichment back end: switched off platform-wide, in flows and in the signal enrichment action (section 10.2; F-01, closed 22 November 2026). |
| 3 | Administrative tools (RBAC) | Completed | Implemented; Phase II added two-step sign-in and the audit trail. |
| 4 | Reporting and export | Completed | Four report templates; PDF, CSV and JSON. CSV opens in Excel; there is no native Excel file. |
| 5 | Backend infrastructure | Completed | Worker, pipelines and scheduler implemented. Phase II replaced the Phase I Docker files with the deployment kit (PostgreSQL 16, hardened containers, backups). |
| 6 | Documentation and training manual | Completed | Manual v1.0 exists; it predates Phase II controls and misdescribes Deep Trace (F-09). |
| 7 | Project phase report | Completed | Phase report and completion report exist. |

# 4. Current architecture

The platform is a Django REST API with a background worker and a Next.js console. B-01 gives the full design; this is a
summary for the inventory.

- **Sentinel Flows** (`flows/`). An autonomous flow runs news ingestion, AI signal discovery, social listening (X and
  Instagram), sentiment, emotion and content flags, narrative analysis and, optionally, enrichment. Phase I called the
  news provider (C-08 P3), the AI provider (P1), the social data provider (P2) and the enrichment provider (P4)
  directly; since CL-42 the flows reach them only through the BeeSoft Social API (C-08 P0). A directed flow starts
  from analyst-supplied keywords and hashtags. Flows run on demand or on a daily, weekly or monthly schedule, can be
  cancelled, and each run is recorded.
- **Provider registry** (`integrations/`). Each capability sits behind an interface (news, social, AI, scraping). In
  Phase I each was served by an adapter for one provider, chosen by configuration. Since CL-42 each is served by a
  client of the BeeSoft Social API (`integrations/client.py`, `integrations/services/`, `integrations/ai/`), and a
  provider can be replaced
  behind that service, with notice (C-08 §6.1), without changing the flows.
- **Domain modules**: signals, listening (sessions, posts, articles), analysis, enrichment, alerts, reporting, users
  and access, two-step sign-in (`mfa/`), audit, system health.
- **Deployment** (Phase II kit, `deploy/`): one Docker Compose stack per server with eight services: edge (production
  only), gateway, web, api, worker, migrate, db (PostgreSQL 16) and backup. The api, worker, migrate, web, gateway,
  backup and database containers run as non-root users with read-only root file systems and no Linux capabilities (the
  database writes only its data volume, socket folder and temporary files); the production edge (writable certificate
  store; keeps only the capability to bind ports 80 and 443) is the exception. Every container has memory and CPU caps; only the front
  door publishes ports.

Phase I shipped a single Dockerfile and Compose file (removed in Phase II) and used SQLite in development. The
completion report describes "Docker containers (web and worker services)". The Phase II deployment kit is the only
deployment path now.

# 5. Source code

## 5.1 Repositories

| Repository | Language and framework | Size (22 November 2026) | Automated tests |
|:----------------|:-----------------------------|:------------------------------------|:--------------------|
| Backend `project_sentinel` | Python 3.13, Django 6.0.10, Django REST Framework 3.18.3, Django-Q2 1.9.0 | About 18,800 lines of application Python (excluding migrations and tests) in 15 Django apps; 8 management commands; deployment kit of 27 files (about 1,800 lines) | 179 backend tests, all passing (section 9; C-05) |
| Web console `project-sentinel-web` | TypeScript, Next.js 16.4.6, React 19.2.3 | 146 TypeScript files, about 31,000 lines; 13 console areas | None (no test runner configured); TypeScript check clean |

Versions of every component are in the SBOMs (C-04) and in B-01.

## 5.2 Backend modules

| App | Purpose | Approximate lines (application code) |
|:------------------|:-------------------------------------------------------------------|:-------|
| `flows` | Flow engine, the six flow steps, executions, schedules | 3,700 |
| `integrations` | Provider interfaces and adapters (for the providers C-08 P1 to P4; since CL-42 replaced by the client of the BeeSoft Social API), prompts, output schemas, AI evaluation harness | 3,500 |
| `reporting` | Dashboard aggregates, analytics, report generation, PDF and CSV output | 3,600 |
| `users` | Accounts, roles, module permissions, sign-in tokens | 1,500 |
| `alerts` | Content flags, keyword watchlists, alerts, severity, alert emails | 1,200 |
| `listening` | Sessions, posts, articles; retention and author erasure | 950 |
| `signals` | Keywords and hashtags with sentiment and emotion; signal enrichment task | 800 |
| `system` | Health, status and metrics; synthetic load-test data generator | 750 |
| `project_sentinel` | Settings (base, development, testing, production) and URL routing | 650 |
| `mfa` | Two-step sign-in (TOTP, recovery codes) | 500 |
| `audit` | Audit trail, append-only guard, hash-chain seals, retention purge | 450 |
| `common`, `core` | Base model, field encryption, CSV safety, utilities; enumerations and constants | 700 |
| `analysis`, `enrichment` | Analysis and enrichment result models | 300 |

Management commands: `erase_author`, `purge_collected_data`, `purge_audit_events`, `verify_audit_chain`,
`reset_mfa`, `ensure_admin`, `evaluate_ai` and `seed_load_data` (synthetic data only). Since 2 December 2026 also
`scrub_integration_history`, which cleans records stored before the move to the BeeSoft Social API (dry run by
default; not applied anywhere).

## 5.3 Web console

Thirteen areas: Dashboard, Sessions, Flows, Schedules, Signals, Alerts, Analytics, Reports, Deep Trace, Users,
Audit Log, System, and Account and security. The console calls the API for every area except Deep Trace, whose data
comes from static files in the console itself (`lib/mock/data/deep-trace.ts`). The console's offline sample-data
switch is off for every other area.

# 6. Data

Data assets are **staging and development test data only**. No operational data exists: production has not been
provisioned and has never run.

| Data set | Where | What it holds | Recommendation |
|:----------------------|:--------------------|:----------------------------------------------|:----------------------------------|
| Staging database | BeeSoft's staging server (Hetzner, Helsinki, Finland) | Public posts and news articles collected by test and demonstration flows with BeeSoft's provider accounts; test user accounts | Not migrated to production. Set a retention of 30 days on staging (proposed in A-09); delete at handover or when the DPO directs |
| Development database | A developer's workstation (SQLite; not in either repository) | 66 listening sessions, 22,531 posts (X and Instagram), 964 news articles and 5 author-profile enrichment results, collected between 31 December 2025 and 14 May 2026 | Not migrated to production; delete at handover or when the DPO directs |
| Evaluation data | Backend repository (`integrations/evaluation/data/`) | Synthetic sets: 80 labelled posts (seed set v1.1), 160 counterfactual variants, signal-discovery articles. No real person's post or handle | Keep; part of the AI documentation (B-05) |
| Load-test data | Generated on demand (`seed_load_data`) | Synthetic records marked "loadtest" | Never on production |

Collected test data are real public posts of real people, so they are personal data even though they are not NITDA's
operational data. The DPIA (D-06) covers them under "processing to date".

# 7. Intellectual property position

The IP position is to be confirmed by NITDA Legal and BeeSoft. The facts relevant to that decision are:

- Both repositories, the deployment kit, the evaluation sets and the documents listed in section 3 are held by BeeSoft
  today. The checklist (D-08) requires them, with build scripts and models, in a NITDA-controlled repository.
- The platform is built on open-source components under their own licences. The SBOM of each release lists them with
  their licences (C-04); the licence review is part of C-04 and D-09.
- Sentinel trains no model. Phase I called the AI provider directly (C-08 P1); since CL-42 the platform calls the
  BeeSoft Social API's AI capability, which passes the prompts and output schemas to the AI provider unchanged. The
  prompts and output schemas stay in the platform's code (`integrations/ai/prompts.py`, `schemas.py`).
- The BeeSoft Social API is BeeSoft's own service, in its own repository; it is not a Phase I asset. Since CL-44,
  production reaches news, social data and AI through it, on BeeSoft's provider accounts and with a production client
  key issued by BeeSoft; NITDA holds no account with those providers and keeps its own email account (C-08 P5). This
  supersedes issue 1.0's statement that production would use NITDA's own provider accounts and need no BeeSoft account
  or key. A NITDA–BeeSoft processor agreement is needed before production (NITDA Procurement and Legal Unit; C-08).

# 8. State of the Phase I vendor

BeeSoft is to confirm the Phase I delivery history: who delivered Phase I, under which contract, and who supports the
Phase I code until handover. This document makes no assumption about it. The repositories assessed here are the ones
BeeSoft holds and develops in Phase II.

# 9. What was tested and how

## 9.1 Phase I testing (as reported)

The Phase I reports record 70 automated tests passing in May 2026 and 88 in September 2026, covering alert severity and
bucketing, the flow engine, roles and permissions and the report aggregators, plus end-to-end runs of flows, alerts,
schedules and reports. The reports give no test logs; this assessment did not re-run Phase I versions.

## 9.2 Testing in this assessment (22 November 2026)

| Test | Method | Result | Evidence |
|:----------------------|:----------------------------------------|:--------------------------------------------|:-----------------|
| Automated backend tests | `python manage.py test` | 179 tests pass | Console output; summary in C-05 |
| Console checks | TypeScript check; ESLint | TypeScript clean; the pages added for compliance lint clean, older pages keep React-hooks lint errors (code quality, not security) | C-05 |
| Production-mode stack | The real deployment kit on a local stack: standalone edge, internal TLS, PostgreSQL 16; build, migrate (including the audit trigger), administrator creation, HTTPS check | All 7 long-running services healthy | C-05, D-12 |
| Sign-in end to end | 17 checks through the front door: wrong password, forced enrolment of an administrator, wrong and valid codes, recovery codes, reuse refused, audit events, audit API without a token | 17 of 17 passed | C-05 |
| Audit trail protection | UPDATE, DELETE and TRUNCATE of audit rows in PostgreSQL | All refused | C-05 |
| Backups | Encrypted dump written; restore test with and without the key | With the key, the live and restored row counts the test prints for the operator to compare matched (including 12 audit events); refused without the key | D-12 |
| SBOMs | CycloneDX for all six images | Produced in 39 seconds with the scanner offline | C-04 |
| AI evaluation | `python manage.py evaluate_ai` on synthetic sets: three models of the AI provider (C-08 P1), named in B-05 | Sentiment accuracy 98.8% to 100%; no content flag on any benign post; no model meets every proposed fairness target (G-05) | `compliance/evidence/ai-eval/`, B-05 |
| Security scans | Bandit, Semgrep, pip-audit, npm audit, image and secrets scans, DAST | Results, their review and the record of fixes: C-03. The dependency advisories are fixed by the upgrades of 22 November 2026 (Django 6.0.10, DRF 3.18.3, Next.js 16.4.6) | `compliance/evidence/security/2026-11-22/`, C-03 |
| Load test | k6 scenario of concurrent analysts on the production-mode stack, with synthetic data (`seed_load_data`) | The first run failed; the causes were fixed on 22 November 2026 and the test re-run. Results and analysis: D-03 | D-03 |
| Code review | Reading of both repositories against the checklist | Findings F-01 to F-12 (section 10.3) | This document |

This verification found defects, all fixed on 22 November 2026. Among them: the audit-trigger migration failed on
PostgreSQL; the HTTPS check ignored non-standard published ports; sentiment results could attach to the wrong post
when the model skipped one (results are now paired by post number); malformed hashtags in other scripts were accepted;
"Enrich Signal" reached the enrichment provider (C-08 P4) while enrichment was off (F-01); a suppressed author's text
could reach the AI service in the same run (F-04); sign-out did not revoke the refresh token; the stale-flow clean-up
and the flow runner's error path called `fail()` with a wrong argument; the create-user dialog allowed 8-character
passwords and promised an email never sent; settings the back end reads (rate limits, MFA issuer, HSTS, HTTPS
redirect, CORS) were not passed to the containers, and the proxy count was fixed; the bundle script worked only with
macOS tar; the deployment kit left the first production backup unencrypted; the console lacked the news provider's
attribution (F-07, in part); the OpenAPI file lacked 15 implemented routes; and the first load test failed: analytics summed posts in Python and the session list ran
two queries per row, fixed by aggregating in the database, caching the dashboard aggregates, counting in one query,
indexing the dates that post lists and dashboard filters use, and ranking the top-engaged posts in the database (D-03).
C-05 (section 7) lists every defect and its fix.

## 9.3 Not yet tested

- Load and performance at the SRS volumes in the target environment (planning figure: 100,000 posts a day). The first
  load test on the production-mode stack led to the fixes above (D-03); the formal test against the SRS targets runs
  on NITDA's production-like VM before go-live (D-03).
- Independent VAPT (D-02) and user acceptance testing (C-06).
- The production environment itself (not yet provisioned, B-02).
- The web console (no automated tests, F-08).
- Content-flag detection on genuinely harmful posts: every evaluation post is benign, so missed or wrong flags on real
  content are not yet measured (B-05).
- The move to the BeeSoft Social API on staging or production: it is verified locally only (1 to 2 December 2026:
  automated tests, end-to-end flows, the service's logs and an AI evaluation through it;
  `compliance/evidence/verification/2026-12-02_beesoft-social-api.md`) and not yet deployed.

# 10. Gap assessment

## 10.1 Against the Phase II scope

| ID | Gap | Detail | Remediation | Owner |
|:-----|:---------------------|:--------------------------------------------------------|:-----------------------------------------|:----------|
| G-01 | Only X and Instagram integrated | `SocialPost.platform` accepts `twitter` and `instagram` only. Facebook, YouTube and TikTok are Phase II scope. | No integration is built until each platform confirms access in writing and the scope is approved (B-04). | NITDA (platform agreements); BeeSoft (technical onboarding) |
| G-02 | Deep Trace is a preview only | The page shows static sample data and has no API or database behind it. The completion report and the manual describe it as tracking individuals. | Treat as Phase II design work: requirements (A-04), design (B-01), DPIA update (D-06), platform terms (B-04). See F-02 for the page as it is. | BeeSoft, after NITDA approval |
| G-03 | Enrichment cannot run for X threads | The enrichment provider's tool used for X threads (C-08 P4; since CL-42 called by the BeeSoft Social API, not by the platform) no longer exists; X thread enrichment would fail if switched on. The provider offers a near equivalent. | Keep enrichment off (the BeeSoft Social API also refuses it for every client). Replace the tool in the BeeSoft Social API only if the DPIA approves enrichment and X's terms allow it. | BeeSoft, if approved |
| G-04 | AI model shutdown on 1 December 2026 | Phase I used a model that the AI provider (C-08 P1) shut down on 1 December 2026, having announced that it would route its requests to a successor at the same price ($0.30 input, $2.50 output per million tokens). Closed on 22 November 2026: the code default moved to that successor, chosen after evaluation; staging used the earlier model until then. Since CL-46 the platform names the model only by the BeeSoft Social API's alias: `bsa-ai-1` is that same model, the default for every client (B-05 maps aliases to models). `SENTINEL_AI_MODEL` and the per-task settings (`SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL`, `SENTINEL_AI_NARRATIVE_MODEL`) select another alias, for every task or for one. | Record the change in the change log (C-02). Re-evaluate before any later model, alias or prompt change (B-05); a change of alias, in the platform or of a client's default in the BeeSoft Social API, is a model change: evaluated, notified (C-08 §6.1) and logged (C-02). | BeeSoft |
| G-05 | No model meets every proposed fairness target | Run of 22 November 2026: no content flag on any benign post by any model; most group-term "flips" are borderline posts whose label also changes between identical passes. But in 2 of 3 passes the model now served as `bsa-ai-1` labelled the same sceptical sentence about a candidate neutral for APC and NNPP and negative for PDP and Labour Party, and its largest gap between group mean scores was 0.11 to 0.23 against a 0.10 target. The model now served as `bsa-ai-2` is fairer for sentiment but unusable for signal discovery and five times the price. Run of 2 December 2026 through the BeeSoft Social API (`bsa-ai-1`): the same label as the baseline for 80 of 80 seed posts; no systematic flip and no benign variant flagged; but three of five dimensions remain below the proposed target on the largest gap between group means (ethnicity 0.223, state 0.162, party 0.106; target at most 0.10). | Sentiment used only in aggregates; human review of every alert; no comparison between parties or groups on AI sentiment alone; larger NITDA-labelled sets, more passes, a per-task sentiment alias (`SENTINEL_AI_SENTIMENT_MODEL=bsa-ai-2`) and group-name masking to evaluate (B-05). | BeeSoft; NITDA acceptance of targets |
| G-06 | Query features not built | Boolean query builder, language and geolocation filters, misinformation flagging, entity monitoring and trend detection over time (Phase I response placed them in Phase II). | Confirm in the PRD (A-04) which are in Phase II scope. | Product Owner; BeeSoft |
| G-07 | Volumes not reached by design | Each flow fetches one page of results per signal per platform (the social search ignores `max_posts_per_keyword`); sentiment covers at most 500 posts per session and 50 per signal; narrative analysis reads 50 posts; news requests are capped at 10 articles, one page of the news provider, as in Phase I (the BeeSoft Social API counts each page against the client's limits). | Size the collection and analysis to the SRS figures (B-06) and prove them in the load test (D-03). | BeeSoft |
| G-08 | Documents not in NITDA templates | Phase I PRD and TRD are short MVP notes. | A-04, B-06, B-01, C-07 in NITDA templates when provided. | BeeSoft; NITDA (templates) |

## 10.2 Compliance controls added in Phase II

| Control | Where | In place | Verification |
|:-----------------------------------------------|:---------------------------|:--------------|:------------------------------|
| Two-step sign-in (TOTP), required for Administrators; 10 recovery codes; lock-out after 5 wrong codes; administrator reset | `mfa/` | 22 Nov 2026 | 17-check end-to-end run, 22 Nov 2026 |
| Audit trail of sign-ins, changes, exports and downloads; append-only; PostgreSQL trigger; kept 400 days; administrator view and CSV export | `audit/` | 22 Nov 2026 | Trigger test, 22 Nov 2026 |
| Tamper evidence for the audit trail: new events sealed every 10 minutes in a SHA-256 hash chain (`audit_seals`, itself append-only); `verify_audit_chain` reports any event changed, removed or inserted after sealing | `audit/seals.py` | 22 Nov 2026 | Automated tests |
| Password policy (at least 12 characters, common, numeric and similarity checks); a password change revokes every refresh token, so every session, the current one included, ends when its access token expires (within 1 hour); sign-out revokes the refresh token on the server and is audited; rate limits on sign-in and unauthenticated calls | `users/`, settings | Nov 2026; sign-out 22 Nov 2026 | Automated tests (rate limits not yet tested) |
| Retention of collected data (`DATA_RETENTION_DAYS`, daily purge at 03:00 UTC; 0 keeps everything until the DPO sets a period) | `listening/retention.py` | 22 Nov 2026 | Automated tests |
| Data-subject erasure and suppression (`erase_author`), recorded in the audit trail; a suppressed author's posts are neither stored nor passed to the run's later steps | `listening/`, `flows/tasks/social_listening.py` | 22 Nov 2026 | Automated tests (limit: F-05; F-04 closed) |
| Enrichment switch (`ENRICHMENT_ENABLED`, default off) for the flows' enrichment step and the signal enrichment action ("Enrich Signal" refused with HTTP 409; queued enrichment tasks skip); since CL-42 the BeeSoft Social API also refuses enrichment for every client | `flows/tasks/enrichment.py`, `signals/`, settings | Nov 2026; signal action 22 Nov 2026; the service's refusal 2 Dec 2026 | Automated tests (F-01 closed); refusal verified locally, 2 Dec 2026 |
| AI prompts carry post text and platform only, with no author field (22 Nov 2026). Since CL-45 they also carry no "@author on X" (or Instagram) title line: the social data provider added that line, which the platform stored at the start of the post text, so until CL-45 the handle still reached the AI provider inside the text (**correction** to issue 1.0, which said the handle was never sent). The BeeSoft Social API now removes the line, and the platform drops it before any AI request, also for posts stored earlier | `integrations/ai/analysis.py` | 22 Nov 2026; title line 2 Dec 2026 (not yet deployed) | Automated tests; verified locally, 2 Dec 2026 (0 of 427 posts began with the title line) |
| Sentiment results paired by post number; neutrality instruction in the sentiment prompt; hashtags limited to one word of Latin letters, digits or underscores; default model changed after evaluation (now alias `bsa-ai-1`), with per-task model settings (by alias since CL-46); every stored AI result records what produced it (since CL-46: the service, the task, the model alias and its build) | `integrations/ai/`, `flows/tasks/` | 22 Nov 2026; aliases and provenance 2 Dec 2026 | Automated tests; evaluations of 22 Nov and 2 Dec 2026 |
| AI evaluation harness (accuracy, fairness over two passes, quality, repeatability, drift); since CL-46 it evaluates a model alias through the BeeSoft Social API | `integrations/evaluation/` | Nov 2026 | Runs of 22 Nov 2026; run through the BeeSoft Social API, 2 Dec 2026 |
| Output safety: PDF text escaped; CSV formula cells neutralised; report generation checks session ownership | `reporting/`, `common/csvsafe.py` | Nov 2026 | Automated tests |
| Production settings (secrets required, HTTPS only, HSTS, JSON-only API; the settings Django reads passed to the containers) and the deployment kit (hardened containers, PostgreSQL 16, own front door, backups encrypted in production from the first one, restore test) | `project_sentinel/settings/production.py`, `deploy/` | Nov 2026 | Production-mode stack, 22 Nov 2026 |
| HTTP security headers at the gateway, including a Content-Security-Policy (scripts, styles, fonts and API calls from the site's own origin only; no framing) | `deploy/gateway/Caddyfile` | 22 Nov 2026 | C-03 |
| Supply chain: pinned dependencies and frozen lock; CycloneDX SBOM per image per release; SAST, dependency, image and secrets scans, DAST; security patches after the scans (Django 6.0.10, DRF 3.18.3, Next.js 16.4.6 and other console packages) | `requirements.txt`, `constraints.txt`, `compliance/tools/` | Nov 2026; patches 22 Nov 2026 | SBOMs and scans, 22 Nov 2026 (C-03, C-04) |
| One integration service: news, social data and AI only through the BeeSoft Social API; no provider key in the platform; neutral error messages and one status entry; new posts and articles store only the service name and the request ID, not the provider's raw record (CL-42 to CL-50) | `integrations/` | 2 Dec 2026 (not yet deployed) | Automated tests and local verification, 1 to 2 Dec 2026 |

Still open, as NITDA decisions or later work: the retention period, classification and DPIA (DPO; A-09, D-06); the
lawful basis (NITDA Legal); cross-border transfers (D-06); the NITDA–BeeSoft processor agreement for the BeeSoft
Social API (Procurement and Legal; C-08) and the DPO's decision on production data in transit through Finland (D-06);
platform confirmations (B-04); production hosting (B-02); VAPT by a licensed tester (D-02).

## 10.3 Findings from the code review

| ID | Finding | Effect | Remediation | Owner and date |
|:-----|:----------------------------------------------------------|:--------------------------------|:-----------------------------------------|:-------------|
| F-01 | The signal page's "Enrich Signal" button (Analyst and above) queued `signals.tasks.enrich_signal_posts`, which called the enrichment provider (C-08 P4) for author profiles and threads without checking `ENRICHMENT_ENABLED`. | Author profiling could run while enrichment was meant to be off, whenever a key for that provider was configured. | **Closed on 22 November 2026**: the endpoint refuses with HTTP 409 while the switch is off, and queued enrichment tasks skip (automated tests). Still to do: hide the button while the switch is off (A-04 US-SIG-04). Since CL-42 the platform holds no provider key, and the BeeSoft Social API refuses enrichment for every client until the DPIA approves it. | BeeSoft; closed 22 Nov 2026 |
| F-02 | The Deep Trace page has no on-screen notice that it is a preview. Its sample data names ten real public figures (entertainers, an athlete, a journalist, a political commentator, an activist and a politician) with categories such as "politics" and "activism" and a "threat level", two of them "high". Avatars load from an external service (DiceBear) in the viewer's browser. An inactive "Add Target" form invites tracking of individuals. | Reputational and data-protection risk; the page can be read as political profiling of real people. | The Phase I page is kept as it is for now. BeeSoft recommends replacing the sample data with fictitious personas, removing "threat level" and labelling the page as a preview with sample data, or hiding it until Phase II design and the DPIA. | Decision: BeeSoft and the Product Owner |
| F-03 | Session summaries, exports and report generation are limited to the session's creator below Administrator. Post lists and search (including by author handle), alert details (author and a 200-character excerpt), signals and the top-authors analytics are open to every signed-in role, Viewer included. Reads are not audited (only sign-ins, changes, exports and downloads are). | Access is role-based but not need-to-know. | DPO to decide the access scope; restrict author search and author analytics accordingly; consider auditing searches by author (B-03, D-06). | NITDA DPO; BeeSoft |
| F-04 | Social listening did not store posts by suppressed authors, but the same run's narrative analysis took its posts from the step's in-memory list, which still included them. | A suppressed author's post text could reach the AI provider (C-08 P1) once more in that run (it was not stored). | **Closed on 22 November 2026**: suppressed authors' posts are left out of the in-memory list as well, so their text never reaches the AI provider (automated test). | BeeSoft; closed 22 Nov 2026 |
| F-05 | `erase_author` removes the author's posts, the flags on them, profile enrichment and reports naming the handle. It does not reach excerpts of the author's posts kept in signal summaries (up to three 200-character samples per sentiment and per emotion) or narrative results, thread enrichment that lists the author as a participant, backups (up to 14 days) or copies held by processors. Reports are matched by text, so a short handle can match unrelated reports. | Erasure is incomplete for derived copies; over-deletion is possible without a dry run. | Extend erasure to signal samples and narrative results, or stop storing excerpts; always run `--dry-run` first; document residual copies in the data-subject procedure (D-06). | BeeSoft |
| F-06 | Until CL-45, every post and article kept the provider's full record (`raw_data`). For X this includes the author's follower count and verification; for Instagram it can include a geotag location and media links. | More personal data is stored than the platform uses. | **Closed for new records** by CL-45 (implemented and verified locally, 2 December 2026; not yet deployed): new posts and articles store only the service name and the request ID. Records stored earlier keep the provider's record until `scrub_integration_history` is applied, after a backup (its dry run on a copy of the development database lists 23,822 stored values to change: error texts, AI provenance, raw provider records and older category values; not applied anywhere). Which of the platform's own fields are kept stays a DPO decision under minimisation. | BeeSoft; new records closed 2 Dec 2026; DPO decision on fields |
| F-07 | Phase I capped news requests at 10 articles per call, written for the news provider's free plan (C-08 P3; data delayed 12 hours), and the provider's terms required its own attribution, which the dashboard news card showed from 22 November 2026. Since CL-42 the BeeSoft Social API pages the news provider 10 articles at a time, up to the requested limit, and counts each page against the client's limits; Sentinel still asks for at most 10 articles per request. Since CL-47 BeeSoft holds the news licence and is responsible for the attribution its plan requires; the dashboard shows "News: BeeSoft Social API" (implemented; not yet deployed). PDF reports that list news articles still carry no attribution. | Lower news coverage (10 articles per request); attribution missing from PDF reports. | BeeSoft, as account holder, to confirm a paid news plan and that it permits the wording "News: BeeSoft Social API" (C-08; cost: A-06); add the attribution to PDF reports (A-04 US-RPT-01). | BeeSoft |
| F-08 | Phase I had no automated tests for the provider adapters or the news step; since CL-42 the client of the BeeSoft Social API has tests, including contract tests against the service's published examples, and the news step has tests for articles without full text. The social-listening step has one test (suppression) and the signals app one (the enrichment endpoint); the analysis, enrichment and system apps have none of their own; the console has none (its TypeScript check is clean; older pages keep React-hooks lint errors). Since 2 December 2026 the back end's repository has a continuous-integration pipeline that runs its checks and tests on every push and pull request, but not the scans; the console's and, since CL-42, the BeeSoft Social API's repositories have none, and changes are not yet reviewed through pull requests; the scans run by command. | Regressions in these areas are found late. | Add tests for these areas; set up reviewed pull requests and CI that runs the tests and scans in Month 2 (C-03, C-05, D-08). | BeeSoft; CI and review in Month 2 |
| F-09 | The Phase I manual (chapter 9) says Deep Trace tracks accounts and individuals continuously and that later flows collect their posts. No such function exists. | Users and reviewers are misled. | Correct the manual (C-07). | BeeSoft, with C-07 |
| F-10 | The social data provider (C-08 P2; through the BeeSoft Social API since CL-42) returns no stable post or author identifier: the post URL serves as the post ID, the author ID is empty when the provider gives none and, for X, the display name repeats the handle. | Duplicates across sessions; erasure and suppression rely on the handle. | Accept and document. Identifiers can no longer be taken from the raw record, which new records do not store (CL-45), so any change starts in the BeeSoft Social API's contract. | BeeSoft |
| F-11 | Some analytics endpoints (for example top authors, top-engaged posts) turn a non-numeric `days` or `limit` parameter into a server error instead of a validation error. | Minor robustness issue. | Validate the parameters (C-03). | BeeSoft |
| F-12 | A legacy settings file (`project_sentinel/settings.py`) sat beside the settings package; Django never loaded it. | Confusion for maintainers; the security scan flagged it. | **Closed on 2 December 2026**: the file is deleted (C-03). | BeeSoft; closed 2 Dec 2026 |

# 11. Reuse or rebuild

| Component | Recommendation | Conditions and remediations |
|:--------------------------------|:-----------------|:---------------------------------------------------------------|
| Flow engine and flow steps (`flows/`) | Reuse | G-07 (volumes); F-04 closed 22 Nov 2026 |
| Provider interfaces and registry (`integrations/base`, registry) | Reuse | Extend for each newly confirmed platform (B-04); since CL-42 the registry returns clients of the BeeSoft Social API |
| Social data adapter (social data provider C-08 P2; X, Instagram) | Superseded by CL-42 | Replaced by the BeeSoft Social API's social capability; B-04 still applies to the route behind it (official platform APIs if the platforms require them); F-06 (closed for new records), F-10 |
| News adapter (news provider C-08 P3) | Superseded by CL-42 | Replaced by the BeeSoft Social API's news capability, which pages up to the requested limit; BeeSoft holds the licence and the attribution (CL-47; F-07) |
| AI adapter (AI provider C-08 P1); prompts and schemas | Adapter superseded by CL-42; prompts and schemas: reuse | AI through the BeeSoft Social API by model alias; prompts and schemas stay in the platform, unchanged; re-evaluate before any model, alias or prompt change (G-04); fairness work (G-05, B-05); transfer basis, including transit through Finland, or an in-country alternative (D-06) |
| Enrichment adapter (enrichment provider C-08 P4) and enrichment (flows and signal task) | Adapter superseded by CL-42; enrichment: keep switched off | Both paths under the switch since 22 Nov 2026 (F-01 closed); the BeeSoft Social API refuses enrichment for every client until the DPIA approves it; G-03 and full erasure coverage (F-05) before any approved use |
| Signals, listening, analysis models | Reuse | F-05, F-06 |
| Alerts (flags, watchlists, severity, emails) | Reuse | Human review stays mandatory |
| Reporting and analytics | Reuse | F-03, F-07, F-11 |
| Users, RBAC, two-step sign-in, audit | Reuse | F-03 (access scope) |
| System module | Reuse | None |
| Web console | Reuse | F-01 (hide the button), F-02 (decision), F-08; the open console defects listed in C-01, fixed before UAT |
| Deep Trace | Rebuild in Phase II | Only after requirements, design approval, DPIA and platform confirmations (G-02) |
| Deployment kit (`deploy/`) | Reuse | Production values from ITD (B-02) |
| Phase I documents | Replace | NITDA templates (G-08); manual corrected (F-09) |

# 12. Handover of Phase I artefacts

The checklist asks the Desk Officer to obtain the Phase I records and code from the Product Owner, to confirm the IP
position with Legal, and to hold the artefacts in a NITDA repository. BeeSoft proposes to deposit, at a date agreed with
ITD:

- both repositories with their full history, the deployment kit and the compliance pack (`compliance/`);
- the evaluation sets and the SBOMs of every release;
- the Phase I documents in section 3.1.

The development and staging databases are not deposited: they hold personal data collected for testing (section 6)
and are deleted when the DPO directs. D-08 confirms a clean build from the NITDA repository.

# 13. Inputs needed from NITDA

- NITDA (Product Owner or Desk Officer): the date of NITDA's assessment in the NITDA Social Media Deliverables
  Checklist (section 3.1).
- NITDA Legal Unit, with BeeSoft: the IP position (section 7).
- NITDA Procurement and Legal Unit: the NITDA–BeeSoft processor agreement for the BeeSoft Social API (section 7;
  C-08).
- ITD, with BeeSoft: the date of deposit (section 12).
