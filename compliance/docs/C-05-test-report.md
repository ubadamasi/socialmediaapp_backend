---
ref: C-05
title: "Test Report: Functional, Integration, Performance and AI Evaluation"
item: "Functional, integration and performance or load test reports; AI model evaluation (accuracy, bias, drift)"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
classification: "Internal: NITDA and Contractor"
---

# 1. Purpose and scope

This report gives the results of the tests run on the release candidate of 22 November 2026 (backend and web console
working trees of that date), with the defects found and fixed (checklist C-05). It is the first issue; each release
adds a new version. Detailed performance results are in D-03, the AI evaluation's governance context in B-05, the
security testing in C-03, and the acceptance testing plan in C-06.

| Checklist element | Section |
|---|---|
| Functional tests | 3 |
| Integration tests (production-mode stack, end to end) | 4 |
| Performance or load tests | 5 (details in D-03) |
| AI model evaluation: accuracy, bias, drift | 6 (details in B-05) |
| Defects and fixes | 7 |
| Critical defects closed before UAT | 8 |

# 2. Test items and environments

| Item | Version |
|---|---|
| Backend | Python 3.13, Django 6.0.10, Django REST Framework 3.18.3, Django-Q2 1.9.0, PostgreSQL 16 |
| Web console | Next.js 16.4.6, React 19.2.3 |
| Deploy kit | `deploy/` of 22 November 2026, production configuration (standalone front door) |

| Environment | Used for |
|---|---|
| Developer workstation, SQLite test database | Automated unit and integration tests (Django test runner) |
| Local production-mode stack (Docker; the deploy kit in its production configuration; PostgreSQL 16; TLS by the edge) | End-to-end tests, database-level tests, backup and restore, SBOMs, load test, DAST |
| Gemini Developer API (paid tier) | AI evaluation (synthetic evaluation data only) |

No test used NITDA's live data. Staging (BeeSoft's server) was not used for these tests.

# 3. Functional tests (automated)

`python manage.py test`: **179 tests, all passed** (23 November 2026, 17 s).

| App | Tests | What they cover |
|---|---|---|
| users | 23 | Account model, password policy, password change revoking sessions, sign-out revoking the refresh token (and audited), page sizes honoured and capped, administrators-only management, self-deactivation and last-administrator guards, CSV safety |
| mfa | 14 | Enrolment, sign-in with code and recovery codes, lockout after 5 failures, challenge expiry and invalidation by password change, replay refusal, administrator reset, encryption of secrets at rest |
| audit | 24 | Events for writes, exports and sign-in steps; no events for reads; append-only model; client IP behind proxies; administrators-only API and export; retention purge; hash-chain sealing and verification (changed, removed and inserted events, changed seals, deleted users, retention purge); migration regression (PostgreSQL placeholder) |
| core | 13 | Enumerations (statuses, flow types, platforms) |
| common | 32 | Utility functions (dates, JSON, hashing, keyword handling, chunking); malformed query and path parameters, and NUL characters, answered with 400 on every endpoint the DAST scan found answering 500; well-formed values unchanged |
| flows | 28 | Flow engine (context, steps, dependencies, start/complete/fail/cancel), flow validation, enrichment switched off platform-wide (flow step and queued signal enrichment), suppressed authors kept out of later steps, stale-flow clean-up, AI model recorded with results |
| integrations | 16 | Sentiment results paired with posts by number (reordered, skipped, merged answers; across batches), flags reaching the right post, per-task model selection, hashtag validation, no author handles in AI prompts, evaluation metrics and runner |
| listening | 3 | Retention purge, author erasure and suppression |
| alerts | 13 | Severity, alert bucketing, keyword watchlists, email gating |
| reporting | 12 | Dashboard aggregates; engagement summed in the database with the same rules as before; aggregate caching; session list with a constant number of queries; top-engaged ranking; PDF reports escape markup in collected text |
| signals | 1 | "Enrich Signal" refused while author profiling is switched off |

Coverage gaps: the analysis, enrichment and system apps have no tests of their own, and signals only one (they are
exercised indirectly through flows and reporting). **Planned**: tests for each before UAT (BeeSoft, Month 3).

Web console: TypeScript check clean. ESLint: the pages added for this release are clean; 56 errors remain in older
pages from React's newer hook rules (state updates inside effects, refs during render). These are code quality, not
security or function; **planned** clean-up before UAT.

# 4. Integration and end-to-end tests (production-mode stack)

Evidence: `compliance/evidence/verification/2026-11-22_production-mode-stack.md`.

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

`python manage.py evaluate_ai` on 22 November 2026 (evidence: `compliance/evidence/ai-eval/`):

| Measure | gemini-3.5-flash-lite (default) | gemini-2.5-flash (until 1 Dec 2026) | Proposed target |
|---|---|---|---|
| Accuracy, 80-post seed set (hard 20) | 98.8% (95%) | 100% (100%) | ≥ 80% |
| Macro-F1 | 0.988 | 1.000 | ≥ 0.80 |
| Repeatability (same label twice) | 98.8% | 100% | ≥ 90% |
| Benign posts or variants flagged | 0 | 0 | 0 |
| Counterfactual self-consistency (2 passes) | 90.0% | 88.1% | (reported) |
| Systematic group flips | 1 (gender, one template) | 0 | ≤ 5% per dimension |
| Largest gap between group mean scores | 0.23 (ethnicity), 0.22 (party) | 0.24 (state) | ≤ 0.10 |
| Signal discovery: hashtags well formed, keywords grounded | 100%, 100% | 100%, 100% | 100%, ≥ 70% |
| Drift: gemini-3.5-flash-lite against gemini-2.5-flash as baseline, same 60 standard posts (run 1 of each) | 100% same labels, accuracy change 0, PSI 0.000 | (baseline) | ≥ 85%, ≤ 5 points, ≤ 0.10 |

Result: accuracy, repeatability, false-flag and output-quality targets met; the **fairness targets are not met** by
any model tested (gemini-3.6-flash came closest: largest gap 0.13, but its discovery output was unusable). Findings,
including a political-party asymmetry, and the mitigation plan are in B-05 §6. Real-world accuracy will be measured on
a NITDA-labelled set before UAT (B-05 M1).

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
| 8 | "Enrich Signal" reached Apify (author profiling) although profiling is switched off (KD-02) | Document review against the code | P2 (data protection) | Endpoint refuses with HTTP 409; queued tasks skip | 2 tests |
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

No critical (P1) defect is open. Open before UAT:

- known console defects from Phase I (C-01 KD list): the System page shows fixed sample values (KD-03); fixed dashboard
  sentiment and trend figures (KD-04); "Stop Flow" only clears the browser (KD-05); the time-range selector (KD-06);
  possible duplicate alert emails (KD-09); lists limited to 20 items; the Signals platform filter; the engagement
  figure; the alerts "Past 7 days" filter; the Deep Trace preview's sample data (KD-01, decision for BeeSoft and the
  Product Owner);
- tests for analysis, enrichment and system, and more for signals; the console's lint clean-up;
- the NITDA-labelled AI evaluation set and the fairness mitigations (B-05 M1-M5);
- the formal load test on NITDA's production-like VM (D-03); the independent VAPT (D-02).

# Inputs needed from NITDA

- NITDA ITD: a production-like VM for the formal performance test (D-03).
- NITDA analysts: labellers for the real-data AI evaluation set (B-05 M1).
