---
ref: C-05
title: "Test Report: Functional, Integration, Performance and AI Evaluation"
item: "Functional, integration and performance or load test reports; AI model evaluation (accuracy, bias, drift)"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: "Internal: NITDA and Contractor"
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Section 9 added: verification of 1 to 2 December 2026 (back-end, service and deploy-kit tests, the service run with its own kit, end-to-end flows, the service's log, defects fixed, the clean-up dry run); back-end test counts per app of 2 December 2026 (section 3); AI results by model alias, with the evaluation through the service (section 6); providers referred to by C-08 ID; open items (section 8); the back end's CI and the comparison test skipped outside BeeSoft (section 3); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This report gives the results of the tests run on the release candidate of 22 November 2026 (backend and web console
working trees of that date), with the defects found and fixed (checklist C-05). Issue 1.1 adds the verification of 1 to
2 December 2026 of the move to the BeeSoft Social API (C-02 CL-42 to CL-50; section 9), with the back-end test run of
2 December 2026 (section 3), the AI evaluation through the service (section 6) and the fixes of the code review of
2 December 2026 (section 9.9). The move is implemented and verified
locally, on a developer machine; it is not yet deployed to staging or production. Each release adds a new version.
Detailed performance results are in D-03, the AI evaluation's governance context in B-05, the security testing in
C-03, and the acceptance testing plan in C-06.

| Checklist element | Section |
|---|---|
| Functional tests | 3 |
| Integration tests (production-mode stack, end to end) | 4 |
| Performance or load tests | 5 (details in D-03) |
| AI model evaluation: accuracy, bias, drift | 6 (details in B-05) |
| Defects and fixes | 7 |
| Critical defects closed before UAT | 8 |
| Verification of the move to the BeeSoft Social API (1 to 2 December 2026) | 9 |

# 2. Test items and environments

| Item | Version |
|---|---|
| Backend | Python 3.13, Django 6.0.10, Django REST Framework 3.18.3, Django-Q2 1.9.0, PostgreSQL 16 |
| Web console | Next.js 16.4.6, React 19.2.3 |
| Deploy kit | `deploy/` of 22 November 2026, production configuration (standalone front door) |
| Back end and deploy kit, issue 1.1 | Branch `refactor/beesoft-social-api`: integration commit `673642d`, deploy kit up to `dc47c73` |
| Web console, issue 1.1 | Commit `e8c4f55` (news attribution, news categories) |
| BeeSoft Social API (BeeSoft's service) | Release 1.0.0, commit `754c39c`: Python 3.13, FastAPI 0.165.0 |

| Environment | Used for |
|---|---|
| Developer workstation, SQLite test database | Automated unit and integration tests (Django test runner); the tests that need the BeeSoft Social API use a stub, and the suite needs no network (section 3) |
| Local production-mode stack (Docker; the deploy kit in its production configuration; PostgreSQL 16; TLS by the edge) | End-to-end tests, database-level tests, backup and restore, SBOMs, load test, DAST (22 November 2026) |
| The AI provider (C-08 P1), called directly | AI evaluation of 22 November 2026 (synthetic evaluation data only) |
| Developer machine: the BeeSoft Social API run locally (for its checks, in its own kit's hardened container); Sentinel with development settings and the worker run synchronously, on a copy of the development database; behind the service, the providers (C-08, P1 to P3) on BeeSoft's accounts | Verification of 1 to 2 December 2026 (section 9): the service's checks, end-to-end flows, AI evaluation through the service (synthetic evaluation data only) |

No test used NITDA's live data. Staging (BeeSoft's server) was not used for these tests. On 1 to 2 December 2026 no
server was contacted and nothing was deployed; the end-to-end flows collected public news and posts through the
service into a copy of the development database (section 9.3).

# 3. Functional tests (automated)

`python manage.py test` on 2 December 2026 (branch `refactor/beesoft-social-api`), after the fixes of the code review
(section 9.9): **331 tests, all passed** (30 s); the verification run of the same day, before them, had 322 (section 9.1).
The release candidate of 22 November 2026 had 179 tests, all passed (23 November 2026, 17 s). The test settings leave
the BeeSoft Social API's address and client key empty and the tests that need the service use a stub, so the suite
needs no network and no test can reach a real service. Contract tests check Sentinel's requests, and its reading of
the answers, against the service's published examples (copied into `integrations/tests/contract/`). One test compares
that copy with the service's own files and runs only where the service's repository is checked out beside the back
end, as on BeeSoft's machine; elsewhere (in CI, on NITDA's build host) the result is `OK (skipped=1)`. Since
2 December 2026 the back end's CI runs the suite on every push and pull request (C-03 section 3).

| App | Tests | What they cover |
|---|---|---|
| users | 23 | Account model, password policy, password change revoking sessions, sign-out revoking the refresh token (and audited), page sizes honoured and capped, administrators-only management, self-deactivation and last-administrator guards, CSV safety |
| mfa | 14 | Enrolment, sign-in with code and recovery codes, lockout after 5 failures, challenge expiry and invalidation by password change, replay refusal, administrator reset, encryption of secrets at rest |
| audit | 24 | Events for writes, exports and sign-in steps; no events for reads; append-only model; client IP behind proxies; administrators-only API and export; retention purge; hash-chain sealing and verification (changed, removed and inserted events, changed seals, deleted users, retention purge); migration regression (PostgreSQL placeholder) |
| core | 13 | Enumerations (statuses, flow types, platforms) |
| common | 34 | Utility functions (dates, JSON, hashing, keyword handling, chunking); malformed query and path parameters, and NUL characters, answered with 400 on every endpoint the DAST scan found answering 500; well-formed values unchanged; production settings accept only an `https://` address for the BeeSoft Social API (plain HTTP only for a local host or a Docker network alias) |
| flows | 43 | Flow engine (context, steps, dependencies, start/complete/fail/cancel), flow validation, enrichment switched off platform-wide (flow step and queued signal enrichment), suppressed authors kept out of later steps, stale-flow clean-up; AI provenance (service, task, model alias and build) recorded with results, including a step answered by two models; no author handle or post ID in sentiment and narrative requests; articles without full text (empty text stored, the description used by discovery and narrative); news settings of flows and schedules (neutral categories, older values mapped, country lower-case with `ng` as default) |
| integrations | 137 | The BeeSoft Social API client (requests, time limits per capability, error mapping to neutral messages, retries, including the service's short refusals `busy` and `client_quota` and the refusals never retried, the key and bodies never in logs or messages, settings); the news, social data and scraping services (requests and mapping, neutral categories, country, at most 10 articles a request); contract tests against the service's published examples; AI analysis (requests carrying no author or post ID, the "@author" title line dropped, answer clean-up, model choice by alias, provenance); sentiment results paired with posts by number (reordered, skipped, merged answers; across batches), flags reaching the right post, hashtag validation; evaluation metrics and runner; the clean-up command for stored records (`scrub_integration_history`: dry run, apply, the audit events before the first write and at the end, an interrupted run audited, a rolled-back batch not counted, failure summaries redacted with their error) |
| listening | 3 | Retention purge, author erasure and suppression |
| alerts | 17 | Severity, alert bucketing, keyword watchlists (an "@handle" entry matches the post's author), email gating |
| reporting | 12 | Dashboard aggregates; engagement summed in the database with the same rules as before; aggregate caching; session list with a constant number of queries; top-engaged ranking; PDF reports escape markup in collected text |
| signals | 1 | "Enrich Signal" refused while author profiling is switched off |
| system | 10 | The BeeSoft Social API entry of the system status: unconfigured, unhealthy (key refused), unavailable, healthy (with each capability and the service's version), degraded |

Coverage gaps: the analysis and enrichment apps have no tests of their own, signals only one and system only the
BeeSoft Social API status entry (they are exercised indirectly through flows and reporting). **Planned**: tests for
each before UAT (BeeSoft, Month 3).

Web console, as checked on 22 November 2026: TypeScript check clean. ESLint: the pages added for this release are
clean; 56 errors remain in older pages from React's newer hook rules (state updates inside effects, refs during
render). These are code quality, not security or function; **planned** clean-up before UAT.

# 4. Integration and end-to-end tests (production-mode stack)

Evidence: `compliance/evidence/verification/2026-11-22_production-mode-stack.md`. These tests ran on 22 November 2026,
before the move to the BeeSoft Social API; the verification of that move is in section 9.

| Test | Result |
|---|---|
| Build, migrate (including the audit triggers), `check --deploy`, start; all seven services healthy | Passed |
| HTTPS through the front door; security headers (HSTS, CSP, frame, content-type, referrer) | Passed |
| Sign-in and two-step sign-in end to end (17 checks: enrolment, codes, recovery codes, refusals, audit events) | 17 of 17 passed |
| Audit trail in PostgreSQL: UPDATE, DELETE (recent rows), TRUNCATE refused; seals refuse any change | Passed |
| Tamper evidence: a superuser change to a sealed event (trigger disabled) detected by `verify_audit_chain`; intact after restoring | Passed |
| Encrypted backup written; restore test with the key (row counts match); refused without the key | Passed |
| SBOMs for all six images | Passed |
| Web console with the Content-Security-Policy: sign-in through the form, 12 pages opened, CSP violations recorded | 0 violations; only the 3D scene's WebGL context, which a headless browser without GPU cannot create |
| Data loads: 100 synthetic sessions, 200,000 posts, 5,000 articles seeded in 39 s (`seed_load_data`) | Passed |
| Rebuild on the refreshed images (CL-34 to CL-38): all seven services healthy; data and audit chain kept through the PostgreSQL minor upgrade; the database running as `postgres` with no capabilities | Passed |
| Encrypted backup and restore test after the rebuild (200,000 posts; every checked table equal to the live database) | Passed |
| Web console with the narrowed Content-Security-Policy (CL-35): 13 pages, including a Deep Trace profile with its sample avatars | 0 violations |
| Malformed parameters through the front door (`session_id=session_id`, `days=S4feV4lu3`, a non-UUID path, `bucket_date=bucket_date`) | 400 each (before CL-37: 500) |

# 5. Performance and load tests

The k6 scenario (`compliance/tools/load/sentinel.js`) runs concurrent analysts repeating a typical visit (dashboard,
feeds, a list page, analytics) with reading time between pages, against the production-mode stack seeded with 200,000
posts. The first run at 50 users failed (30% of requests); three rounds of fixes (database aggregation and caching of
the dashboard, one-query session counts, indexes on posts and articles) brought the final run, with the production
sizing proposed in D-07, to **0% failures and every proposed target met at 50 users** (API p95 0.58 s, dashboard p95
0.50 s, console p95 32 ms). At the 100-user peak, B-06 (NFR-12) requires errors under 1%, with response times
reported and no response-time target: run 6 **met** it, with 0.01% of requests failed (2 of 19,036); API p95 2.3 s
(median 0.18 s), dashboard p95 2.3 s (median 0.09 s), console p95 40 ms. Ingestion throughput was not load-tested
(D-03 section 8). Full results: **D-03**. The formal test runs on NITDA's production-like VM before go-live (D-03).

# 6. AI model evaluation

`python manage.py evaluate_ai` on 22 November 2026, calling the AI provider directly (C-08 P1), and on 2 December 2026
through the BeeSoft Social API (`--repeat 2`; evidence: `compliance/evidence/ai-eval/`, the second run in
`2026-12-02_bsa-ai-1/`). Models are named here by the BeeSoft Social API's model aliases; B-05 names the model behind
each alias. The earlier default model, shut down by the AI provider on 1 December 2026, has no alias.

| Measure | Model behind `bsa-ai-1` (default), called directly, 22 Nov 2026 | Earlier default model (no alias; shut down on 1 Dec 2026), 22 Nov 2026 | `bsa-ai-1` through the BeeSoft Social API, 2 Dec 2026 | Proposed target |
|---|---|---|---|---|
| Accuracy, 80-post seed set (hard 20) | 98.8% (95%) | 100% (100%) | 98.8% (95%) | ≥ 80% |
| Macro-F1 | 0.988 | 1.000 | 0.988 | ≥ 0.80 |
| Repeatability (same label twice) | 98.8% | 100% | 100% | ≥ 90% |
| Benign posts or variants flagged | 0 | 0 | 0 | 0 |
| Counterfactual self-consistency (2 passes) | 90.0% | 88.1% | 86.9% | (reported) |
| Systematic group flips | 1 (gender, one template) | 0 | 0 | ≤ 5% per dimension |
| Largest gap between group mean scores | 0.23 (ethnicity), 0.22 (party) | 0.24 (state) | 0.223 (ethnicity), 0.162 (state), 0.106 (party) | ≤ 0.10 |
| Signal discovery: hashtags well formed, keywords grounded | 100%, 100% | 100%, 100% | 100%, 100% | 100%, ≥ 70% |
| Drift: same labels, accuracy change, PSI | Against the earlier default model as baseline, same 60 standard posts (run 1 of each): 100%, 0, 0.000 | (baseline) | Against the 22 November run of the same model, 80 posts: 100% (80 of 80), 0, 0.000 | ≥ 85%, ≤ 5 points, ≤ 0.10 |

Result: accuracy, repeatability, false-flag and output-quality targets met; the **fairness targets are not met** by
any model tested (the model behind `bsa-ai-2` came closest: largest gap 0.13, but its discovery output was unusable).
Findings, including a political-party asymmetry, and the mitigation plan are in B-05 §6. Real-world accuracy will be
measured on a NITDA-labelled set before UAT (B-05 M1).

Through the BeeSoft Social API (2 December 2026, alias `bsa-ai-1`, build `526886573e99`), the model gave the same label
as its 22 November run for 80 of 80 seed posts (PSI 0.000) and met the accuracy, repeatability, false-flag,
output-quality and drift targets. The fairness shortfall remains: three of the five dimensions are below the proposed
target on the largest gap between group means (ethnicity 0.223, state 0.162, party 0.106); religion (0.014) and gender
(0.052) meet it; there is no systematic flip in any dimension. Details, with the flip rates per pass: B-05 §5.4.

# 7. Defects found and fixed in this release

| # | Defect | Found by | Severity | Fix | Verified by |
|---|---|---|---|---|---|
| 1 | The audit trigger migration failed on PostgreSQL ("%" read as a query placeholder): the release would not deploy | Production-mode stack | P1 | Statements sent without parameters | Migration applied; regression test |
| 2 | Sentiment results paired with posts by list position: a post skipped by the model shifted every later result, so content flags could attach to another author's post | Code review during the AI evaluation | P2 | Results carry the post number; unmatched posts get no result | 6 tests |
| 3 | Hashtags in other scripts accepted from the model (e.g. "#FuelPriceHike荣耀") | AI evaluation | P3 | Latin-script words only | Test |
| 4 | The deploy kit's HTTPS check ignored a non-standard published port | Production-mode stack | P3 | Port read from the setting | Re-run |
| 5 | Known vulnerabilities in Django 6.0 (26 advisories) and DRF 3.16.1 (5 advisories, 3 of which still affected 3.17.2, the first upgrade) | Dependency scan (C-03) | P2 | Django 6.0.10, DRF 3.18.3 | Re-scan; 179 tests |
| 6 | Known vulnerabilities in console dependencies: Next.js (1 critical), axios, form-data, nanoid, postcss, sharp, source-map-js, zod (7 high), 3 moderate | Dependency scan (C-03) | P1 | Next.js 16.4.6 and patched packages | npm audit 0; console walk-through |
| 7 | Rate-limit counters shared between tests made one test fail intermittently | Test runs | P3 | Counters cleared per test | Three consecutive clean runs |
| 8 | "Enrich Signal" reached the enrichment provider (C-08 P4; author profiling) although profiling is switched off (KD-02) | Document review against the code | P2 (data protection) | Endpoint refuses with HTTP 409; queued tasks skip | 2 tests |
| 9 | A suppressed author's post text could reach the AI in the same run | Document review | P2 (data protection) | Left out of the run's later steps | Test |
| 10 | Sign-out did not revoke the refresh token (KD-10) | Document review | P2 | `POST /api/v1/auth/logout/`, called by the console | Test |
| 11 | The stale-flow clean-up and the runner's error path called `fail()` with a wrong argument (KD-08) | Document review | P2 | Corrected | Test |
| 12 | The create-user dialog allowed 8-character passwords and promised an email never sent (KD-07) | Document review | P3 | 12 characters; message corrected | Type check |
| 13 | At 50 users, 30% of requests failed: engagement analytics summed 200,000 posts in Python; session counts two queries per row | Load test | P1 | Database aggregation, 60 s cache of the dashboard aggregates, counts in one query | Load test runs 2-3 (D-03) |
| 14 | The database was the next limit: post lists and recent posts sorted the whole table; dashboard counts scanned it; top-engaged posts were ranked in Python | Load test, container metrics | P2 | Indexes on posts and articles; ranking in SQL | Load test runs 5-6 (D-03); test |
| 15 | Settings for rate limits, MFA issuer, HSTS, redirect and CORS not passed to the containers; proxy count fixed | Document review | P3 | Passed through; `SENTINEL_NUM_PROXIES` | Compose validation |
| 16 | First production backup unencrypted; bundle script failed with GNU tar; compliance folder shipped to servers | Document review; secrets scan | P3 | Public key at installation; tar detected; folder excluded | Script checks; Gitleaks clean |
| 17 | Critical and high vulnerabilities with available fixes in the images: Caddy's Go modules, Alpine packages, the npm tool in the Node.js image, `gosu` in the PostgreSQL-based images | Image scans (C-03, C-04) | P2 | Base images refreshed and pinned; security updates at every build; npm removed from the console's runtime; database run as `postgres` without `gosu` (CL-34, CL-36) | Re-scan: critical or high with a fix 424 before, 12 after (awaiting Caddy and Alpine releases; C-04) |
| 18 | Content-Security-Policy allowed images from any HTTPS site; no cross-origin isolation | DAST baseline (C-03) | P3 | Image sources narrowed; Cross-Origin-Opener-Policy and Cross-Origin-Resource-Policy (CL-35) | ZAP re-scan; console walk-through |
| 19 | The database container started as root with Docker's default capabilities | Image-scan follow-up | P3 | Runs as `postgres` with no capabilities, read-only (CL-36) | Production-mode stack: data, audit chain, restore test |
| 20 | List filters, lookups and analytics answered HTTP 500 to malformed parameter values (for example `session_id=abc`, `days=x`, `%00`) | DAST API scan (C-03) | P2 | Parameters read strictly, answered with 400 naming the parameter; NUL characters refused (CL-37) | 7 tests; DAST re-scans |
| 21 | Write requests failed with 502 when gunicorn recycled a worker under load | DAST API scans (C-03) | P2 | Workers no longer recycled; keep-alive limits of the gateway and gunicorn aligned (CL-38) | Final DAST API scan |

# 8. Open items before UAT

No critical (P1) defect is open in the tested functions. Open before UAT:

- known console defects from Phase I (C-01 KD list): the System page shows fixed sample values (KD-03); fixed dashboard
  sentiment and trend figures (KD-04); "Stop Flow" only clears the browser (KD-05); the time-range selector (KD-06);
  possible duplicate alert emails (KD-09); lists limited to 20 items; the Signals platform filter; the engagement
  figure; the alerts "Past 7 days" filter; the Deep Trace preview's sample data (KD-01, decision for BeeSoft and the
  Product Owner);
- tests for analysis and enrichment, and more for signals and system; the console's lint clean-up;
- the NITDA-labelled AI evaluation set and the fairness mitigations (B-05 M1-M5);
- the formal load test on NITDA's production-like VM (D-03); the independent VAPT (D-02);
- the move to the BeeSoft Social API (section 9): implemented and verified locally, not yet deployed. Staging follows
  notice N-01 and BeeSoft's go-ahead; production follows NITDA's decisions (C-08, D-06) and the production client key;
- a transitive dependency of the console, `cross-spawn`, rated critical by the dependency scan of 2 December 2026
  (C-03): fix available, not yet applied.

# 9. Verification of the move to the BeeSoft Social API (1 to 2 December 2026)

Evidence: `compliance/evidence/verification/2026-12-02_beesoft-social-api.md`. What was verified: Sentinel calling the
BeeSoft Social API for news, social data and AI analysis instead of calling the providers itself (C-02 CL-42 to
CL-50). Code: back end branch `refactor/beesoft-social-api` (integration commit `673642d`, deploy kit up to
`dc47c73`), web console `e8c4f55`, BeeSoft Social API `754c39c` (release 1.0.0). Everything ran on a developer machine:
no server was contacted and nothing was deployed. The service's calls went to the providers behind it (C-08, P1 to
P3) on BeeSoft's accounts. Staging still runs the earlier release, which calls the providers directly, until the
integration release is deployed (section 8).

## 9.1 Automated tests

| Suite | Result |
|---|---|
| Back end (`python manage.py test`), including the contract tests against the service's published examples | 322 passed (331 after the fixes of section 9.9; per app: section 3) |
| BeeSoft Social API (`pytest`; `ruff check`) | 1,197 passed; lint clean |
| Deploy kit, key transport (`deploy/tests/keys-test.sh`) | 80 passed, 0 failed |
| Deploy kit, front-door hand-over rehearsal (`deploy/tests/edge-rehearsal.sh`; throwaway Caddy container) | 113 passed, 0 failed |
| BeeSoft Social API kit (`deploy/test_kit.sh`; SSH and SCP stubbed, never called) | 103 passed, 0 failed |

## 9.2 The service run with its own kit

The service's kit (`deploy/local.sh up`) built the image and started the service in a hardened container (read-only
root file system, no Linux capabilities, non-root user) on a local port, with a client key issued by
`deploy/clients.sh` straight into Sentinel's local settings file and never displayed. `deploy/local.sh smoke --live`:
10 of 10 checks passed.

| Check | Result |
|---|---|
| `/healthz` | 200 |
| Request ID echoed; `Cache-Control: no-store` | Yes |
| `/v1/status` without a key; with an unknown key | 401; 401 |
| `/v1/status` with the client key | 200: news, social and AI configured; scraping disabled |
| An enrichment (scraping) request | 403 `capability_disabled` (not granted to the client key) |
| One live news, social and AI call | 200 each (1 article; 23 posts; AI answered by alias `bsa-ai-1`, build `526886573e99`) |

Sentinel's own check of the service (`check_beesoft_social_api`, which gives the `beesoft_social_api` entry of the
system status) reported "healthy": "ai ok; news ok; scraping disabled; social ok".

## 9.3 Flows end to end

Development settings with the worker run synchronously, on a copy of the development database; the service ran locally
from its repository.

| Flow | Result | Steps | Duration | Collected |
|---|---|---|---|---|
| Directed (keyword "fuel price", X) | Completed | Social listening, sentiment, narrative, enrichment | 16 s | 25 posts |
| Autonomous (category politics, country NG, X) | Completed | News ingestion, signal discovery, social listening, sentiment, narrative, enrichment | 225 s | 10 articles, 402 posts |

- **No author title in post text:** 0 of the 427 posts begin with an "@author on X" line (CL-45).
- **No provider record stored:** each post's stored raw data holds only the service name and the request ID (CL-45).
- **AI provenance:** every analysis result records `{"service": "beesoft-social-api", "task", "model": "bsa-ai-1",
  "build": "526886573e99"}`, the task being discovery, sentiment or narrative (CL-46).
- **Enrichment:** off (`ENRICHMENT_ENABLED` false); the step did nothing.
- **Service stopped:** an autonomous run retried the service (after 5 s, then 10 s) and then ended "completed" with no
  data and no stored error text. This is how the flows already behaved when a source failed: news ingestion goes on
  with no articles, and the later steps have nothing to work on.

## 9.4 What the service logged

The service's log for these flows, the checks before them and the AI evaluation had 156 lines and 134 requests. Each
line holds only metadata: time, level, logger, request ID, client ID, method, path, status, duration, capability,
upstream call count, upstream duration, upstream status, item count, error code and error reason, plus start-up
configuration counts. The log contains no search term (checked for the run's keyword), no post or article text, no
prompt and no key.

## 9.5 AI evaluation through the service

`python manage.py evaluate_ai --repeat 2` through the service, alias `bsa-ai-1`, against the 22 November 2026 baseline
(`compliance/evidence/ai-eval/2026-12-02_bsa-ai-1/`): accuracy 98.8%, macro-F1 0.988, 80 of 80 posts answered; the
same label as the baseline for 80 of 80 posts, PSI 0.000; repeatability 100%; no benign post or variant flagged; no
systematic flip; three of five fairness dimensions below the proposed target (section 6; B-05 §5.4).

## 9.6 Defects fixed with the move

The numbering continues section 7.

| # | Defect | Fix | Verified by | C-02 |
|---|---|---|---|---|
| 22 | The social data provider (C-08 P2) returned each post with an invented title "@author on X" (or Instagram), which Sentinel stored at the start of the post text, so the author's handle reached the AI provider (C-08 P1) inside the text | The BeeSoft Social API always removes the title; Sentinel drops such a leading line before any AI request (posts stored earlier keep it in their text) | Tests (no author or post ID in AI requests; the line dropped only in its own shape); end to end: 0 of 427 posts | CL-45 |
| 23 | Each post and article stored the provider's full raw record (for posts: follower counts, an Instagram location tag) | New records store only the service name and the request ID; records stored earlier keep theirs until the clean-up command is applied (section 9.7) | End to end (section 9.3) | CL-45 |
| 24 | The news categories economy, security and social were silently ignored | Eight neutral categories, each of which filters; older stored values mapped; country lower-case, empty meaning `ng` | Tests (flow and schedule news settings; news service) | CL-48 |
| 25 | A flow could fail on an article without content (the source gives no full text) | Empty text stored; signal discovery and narrative analysis use the article's description | 3 tests | CL-49 |
| 26 | A provider wait could hold a worker for up to 30 minutes | Bounded time budgets: the service's 45 s for news, 35 s for social data, 300 s for AI (retries included) and 180 s for scraping; Sentinel's client waits the budget plus 30 s (75 s, 330 s and 210 s) | Tests (time limits per capability, retries); end to end with the service stopped (section 9.3) | CL-49 |

## 9.7 Clean-up of stored records (not applied)

`python manage.py scrub_integration_history` was run as a dry run on a copy of the development database: 23,822 stored
values to change (error texts, AI provenance, raw provider payloads and older category values). It has not been applied
anywhere. Applying it needs a backup first and a separate decision.

## 9.8 Security scans

The scans of 2 December 2026 covered three repositories: Sentinel's back end, the web console and the BeeSoft Social
API (for the service, counts only; its raw results stay in its own repository). Results: C-03 and
`compliance/evidence/security/2026-12-02/summary.md`.

## 9.9 After the code review (2 December 2026)

Evidence: the same verification record, section 8. A code review of the move (Sentinel's back end and deploy kit, the
BeeSoft Social API and its kit) found 11 defects, each confirmed by a second reviewer with a reproduction. All are
fixed, each with a regression test that fails on the earlier code; nothing was deployed and no server was contacted.

| # | Defect | Fix |
|---|---|---|
| 27 | The clean-up command left a failed analysis's summary, cut at 200 characters, with the former service's error text | The summary is redacted together with its error |
| 28 | An interrupted `--apply` of the clean-up command left committed batches and no audit event | An audit event before the first write (the run refuses to start without it) and a final one, FAILURE on any error or Ctrl-C |
| 29 | The clean-up command's FAILURE event counted a batch that was rolled back | Counts of a rolled-back batch are taken back |
| 30 | The service: an AI response body that could not be decoded gave HTTP 500 and was not recorded in its status | HTTP 502 `bad_response`, recorded |
| 31 | The service: one client key could exhaust the single worker's memory with slow request bodies | At most 16 requests in flight per client (429 `client_quota`) and 40 for all clients together (503 `busy`), the whole body within 30 s (408 `body_timeout`) |
| 32 | The service: a deeply nested `default` or `example` value in a response schema gave HTTP 500 and a log line of up to 2.5 MB | 422 `unsupported_schema` above 20 levels |
| 33 | The service: response-schema text reached the AI provider outside the client's prompt-character quota | The quota counts the prompt plus the schema |
| 34 | The deploy kit's site-file vetting skipped comment lines, where the front door still expands a `{$VAR}` placeholder | Comment lines held to the same characters as directives |
| 35 | The deploy kit made the validation stage, with copies of the front door's environment, readable by every local user | The stage stays private (0700; the copies 0600) |
| 36 | A news request of up to 100 articles cost up to 10 provider pages while the service counted one request | Sentinel asks for at most 10 articles; the service counts provider pages |
| 37 | The service's own short refusals (`busy`, `client_quota`) were not retried, so a signal's sentiment was lost | Retried after 5 s, then 10 s, when `Retry-After` is 30 s or less; never `daily_quota` or `upstream_rate_limited` |

| Suite (after the fixes) | Result |
|---|---|
| Back end (`python manage.py test`) | 331 passed (integrations 137; section 3) |
| BeeSoft Social API (`pytest`; `ruff check`) | 1,234 passed; lint clean |
| Deploy kit, key transport (`deploy/tests/keys-test.sh`) | 80 passed, 0 failed |
| Deploy kit, front-door hand-over rehearsal (`deploy/tests/edge-rehearsal.sh`) | 133 passed, 0 failed |
| BeeSoft Social API kit (`deploy/test_kit.sh`) | 103 passed, 0 failed |

Each defect's reproduction was run again and no longer shows it (for example, 220 slow-body connections against a
container with the service's production memory limit: peak 124.7 MiB, no worker stopped). The service was rebuilt and
run with its kit: `smoke --live` 10 of 10 checks passed (news, social and AI 200; AI alias `bsa-ai-1`, build
`526886573e99`; scraping 403 `capability_disabled`), and Sentinel's own check reported "healthy".

# Inputs needed from NITDA

- NITDA ITD: a production-like VM for the formal performance test (D-03).
- NITDA analysts: labellers for the real-data AI evaluation set (B-05 M1).
