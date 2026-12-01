---
ref: C-01
title: Monthly Progress Report No. 1
item: Monthly progress report against the six-month plan, with risks, issues and decisions needed
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# 1. Purpose and scope

This is BeeSoft's first monthly progress report for the NITDA Social Media Trends Analytics Platform (AI)
Development, Phase II. It reports Month 1 of the six-month plan in A-02 (Inception Report, section 5), whose months
are counted from the contract start date. The position is as at 23 November 2026.

| Element of checklist item C-01 | Where |
|:---|:---|
| Progress against the six-month plan | Section 3 (plan and milestones), section 4 (work done) |
| Risks | Section 8 |
| Issues | Section 5 (open defects), section 8 (issues) |
| Decisions needed | Section 9 |
| Submitted by the agreed date each month | Section 10; template for later months in Appendix A |
| Desk Officer compares against the plan and escalates slippage | Section 3 shows each planned item with its status |

Table: Checklist item C-01 and where this report answers it

Status words used in this report: **done**, **in progress**, **not started**, **open** (waiting for a decision or
input). For checklist items, section 7 proposes only "In progress" or "Open": an item becomes Verified only when the
Desk Officer has seen the evidence and the ITSA&G reviewer has accepted it.

# 2. Summary

- The Phase I platform (Project Sentinel: back end and web console) runs on BeeSoft's staging server at
  https://sentinel.beesoft.com.ng since 19 November 2026, with test data only. Staging is not production. Production
  will run on NITDA's infrastructure in Nigeria once ITD provides it.
- A compliance release dated 22 November 2026 added the security and data-protection controls of B-03: two-step
  sign-in for administrators, an append-only and tamper-evident audit trail, retention and erasure, encrypted backups,
  SBOMs, a Content-Security-Policy and security patches. It was verified on a local production-mode stack: 179
  automated tests pass (C-05), 17 of 17 sign-in checks passed, the audit trigger and the encrypted restore worked.
  The defects found in that verification, in the review of the console and in the first load test were fixed the
  same day (section 4.3), among them four of the console review's defects (KD-02, KD-07, KD-08 and KD-10). The first
  load test failed; its causes were fixed and the test was run again (section 4.8; results in D-03).
- Google shuts down the platform's AI model, `gemini-2.5-flash`, on 1 December 2026. BeeSoft evaluated three models
  and changed the default to `gemini-3.5-flash-lite` (C-02 entry CL-09). Accuracy meets the proposed targets; no model
  meets every proposed fairness target (section 4.4).
- The deployment kit for NITDA production is ready. It refuses to deploy until ITD supplies the host, address and
  access, and NITDA's backup custodian the public key that encrypts every backup from the first.
- Reviewing the console for the user manual and UAT scripts, BeeSoft found sixteen defects (KD-01 to KD-16). Four were
  fixed on 22 November 2026 (section 4.3), among them the most serious, KD-02: the "Enrich Signal" action could
  collect author profiles while enrichment was switched off; it is now refused. Twelve are open (section 5) and are
  to be fixed before UAT, except the Deep Trace preview (KD-01), which is kept as it is until BeeSoft and the Product
  Owner decide otherwise (decision 4).
- Code review by pull request and continuous integration (CI) are not yet in place: they are set up in Month 2
  (section 6; issue I-03).
- Main risks: platform API access (R1), AI fairness (R3), production hosting (R4), DPIA approval (R5) and the
  licensed VAPT tester (R7). Sixteen decisions are needed from NITDA (section 9).

# 3. Progress against the six-month plan

The calendar dates of the plan follow from the contract start date (A-02, section 1). Until that date is fixed,
progress is reported against the content of each month.

## 3.1 Month 1

| Planned in Month 1 (A-02, section 5) | Status at 22 November 2026 |
|:----------|:-----------|
| Mobilisation | In progress. Team and key personnel listed in A-02 section 8.1. |
| Inception documents: A-01, A-02, A-03 (inputs), A-05, A-09, B-08, C-08; A-04 started | In progress. Submitted with this report: see section 7. |
| Data inventory and DPO screening session | Data inventory, data-flow description and proposed classification in A-09. Screening session: open, to be booked by the Desk Officer. |
| Platform access requests opened (B-04) | Not yet sent (B-04 actions 2 to 6 open) |
| Production VM request to ITD (B-02) | Open: decision 1 in section 9 asks ITD for the production environment. The deployment kit is ready (section 4.5). |
| AI model change notice and switch on staging | Notice: C-02 entry CL-09, with this report. Code default changed on 22 November 2026 after evaluation (section 4.4). Staging changes model when the release is deployed there, before 1 December 2026. |
| Gate: inception pack submitted (milestone M1) | In progress: this pack. |
| Gate: DPO screening decision | Open: NITDA DPO. |

Table: Month 1 plan and status

Work done in Month 1 that the plan places later:

- Security and data-protection controls (evidence for B-03, C-03, D-05, D-12): section 4.2.
- AI evaluation of the current and successor models (evidence for B-05 and C-05): section 4.4.
- Deployment kit for NITDA production, operational readiness and go-live plans (D-12, E-01): section 4.5.
- First security scans and patches (C-03): section 4.6. SBOMs (C-04): section 4.2.
- First load test of the release candidate and the performance fixes it led to (D-03): section 4.8.
- The API description (OpenAPI) completed for the technical documentation (D-07): section 4.9.

Slippage in Month 1: to be confirmed against the dated plan.

## 3.2 Months 2 to 6 and milestones

| ID | Milestone (A-02, section 6) | Target (from the contract start date) | Status |
|:---|:----------|:---|:----------|
| M1 | Inception pack submitted | End of Month 1 (week 4) | In progress: this pack |
| M2 | Design pack submitted (B-01 to B-07) | Week 6 | In progress: B-01 to B-07 drafted and submitted with this pack |
| M3 | Architecture review decision | Week 9 | Not started (15 working days after the Desk Officer confirms the pack complete) |
| M4 | Feature complete; test reports (C-05, C-07) | End of Month 4 | Not started; first C-05 and C-07 drafts submitted early |
| M5 | Month 5 security audit (C-03) | Weeks 17 and 18 | Not started; first scans run (section 4.6) |
| M6 | VAPT with re-test (D-02) | Weeks 18 to 20 | Not started; scope drafted in D-02; tester not yet agreed (R7) |
| M7 | UAT signed (C-06, D-04) | End of Month 5 | Not started; UAT plan, scripts and sign-off form submitted (C-06, D-04) |
| M8 | Phase 3 Clearance pack submitted | Start of Month 6 | Not started; pack index drafted (D-13) |
| M9 | DS Clearance Certificate | Week 23 | Not started |
| M10 | Deployment Approval and go-live | Week 25 | Not started; go-live plan drafted (E-01) |
| M11 | Hypercare, review and close-out | After go-live | Not started |

Table: Milestones

# 4. Work done in Month 1

## 4.1 Phase I platform on staging

The Phase I platform was installed on staging with the deployment kit on 19 November 2026 and has run there since. Staging
is a BeeSoft server on Hetzner Cloud in Helsinki, Finland, shared with another BeeSoft test system. It is for
development testing and demonstration only: it holds test data, not NITDA live data, and is not used operationally.
X and Instagram are the only platforms integrated (through API Direct). The compliance release of 22 November 2026 is
deployed to staging before 1 December 2026 (section 6).

## 4.2 Compliance controls implemented and verified on 22 November 2026

The release candidate was verified on a local production-mode stack: Sentinel's own front door, internal TLS,
PostgreSQL 16, all seven services healthy, built and deployed with the real deployment kit functions (build,
migrations, administrator creation, HTTPS check). It is not yet verified on NITDA's infrastructure. C-02 records each
change; B-03 describes the controls; C-05 holds the test evidence.

| Control | What is in place | Verification on 22 November 2026 |
|:---|:-----------|:-----------|
| Two-step sign-in (CL-02) | Authenticator-app codes required for administrators, optional for others; ten one-time recovery codes; five wrong codes lock the step for 15 minutes; administrator reset | End-to-end sign-in through the front door: 17 of 17 checks passed |
| Passwords and sessions (CL-15, CL-22) | At least 12 characters, with common, numeric and similarity checks; a password change ends every session of the user, the current one included, when its access token expires (within 1 hour); sign-out revokes the session on the server; access tokens last 1 hour, refresh tokens 1 day; no inactivity time-out yet (planned) | Automated tests |
| Rate limits (CL-15, CL-23) | Sign-in 10 a minute per client; two-step steps 10 a minute; other unauthenticated calls 30 a minute; settings passed to the containers, and the client's address read through the configured number of proxies | Configuration |
| Role-based access (CL-15) | Four roles; Users and Audit Log for administrators only; the last active administrator cannot be revoked; administrators cannot deactivate themselves | Automated tests |
| Audit trail (CL-03) | Sign-ins, sign-outs, changes, exports and downloads recorded; append-only; PostgreSQL trigger refuses updates (except removing the link to a deleted user account, every other column unchanged), truncation and deletion of records younger than 365 days; kept 400 days | Trigger test: update, delete and truncate refused |
| Tamper evidence (CL-16) | Events sealed every 10 minutes in a hash chain; `verify_audit_chain` checks it and prints the latest seal hash | Automated tests |
| Encryption in transit and headers (CL-15, CL-17, CL-35) | HTTPS only, HSTS, secure cookies; security headers including a Content-Security-Policy and cross-origin isolation | HTTPS check and DAST baseline on the production-mode stack |
| Encryption at rest (CL-02, CL-10, CL-24) | Authenticator secrets encrypted in the database; recovery codes and passwords hashed; backups encrypted with age to an offline key, in production from the first backup | Restore test passed with the key (row counts matched, including 12 audit events); refused without it |
| Data minimisation (CL-05, CL-21) | No author handle sent to the AI service; suppressed authors' posts left out of every step of a run; alert emails carry no post text and no author | Automated tests |
| Enrichment off (CL-06, CL-20) | While `ENRICHMENT_ENABLED` is off (the default), flows skip enrichment, the "Enrich Signal" action is refused and queued enrichment tasks do nothing | Automated tests |
| Retention and erasure (CL-04) | Daily purge once the DPO sets the period; `erase_author` with optional suppression, audited | Automated tests |
| AI traceability (CL-32) | Each stored AI result records the provider and model that produced it | Automated test |
| Output safety (CL-15) | PDF text escaped; CSV formula cells neutralised; session-report ownership check | Automated tests |
| SBOMs (CL-11) | CycloneDX SBOM for every image of every release | SBOMs for all six images in 39 seconds, offline |
| Security patches (CL-18, CL-34) | Django 6.0.10, DRF 3.18.3; console Next.js 16.4.6, axios, zod and transitive packages; base images Caddy 2.11.9 and PostgreSQL 16.16, with the distributions' security updates applied at every build | pip-audit and npm audit findings fixed by the upgrades; image scans before and after (C-03, C-04) |
| Performance (CL-25) | Aggregates computed in the database; dashboard and analytics aggregates cached for 60 seconds; session counts in one query; new database indexes | Load test run again after the fixes (D-03) |
| Automated tests | Back-end test suite | 179 tests pass (C-05) |

Table: Controls in the 22 November 2026 release

## 4.3 Defects found and fixed on 22 November 2026

Found in the verification of the release candidate, in the review of the console for the manual and the UAT scripts
(section 5), in the code review of A-05 and in the first load test. Each was fixed the same day. Changes to scope,
design, hosting, integrations and data are recorded in C-02; defects fixed before release are recorded, with their test
evidence, in C-05 (section 7).

1. The audit-trigger migration failed on PostgreSQL (a "%" placeholder in the trigger text). Fixed; the trigger test
   then passed.
2. The deployment kit's HTTPS check ignored non-standard published ports. Fixed.
3. Sentiment results attached to the wrong post when the model skipped one (C-02 entry CL-07). Fixed; test added.
4. Malformed hashtags in other scripts were accepted from the AI service (C-02 entry CL-19). Fixed; test added.
5. KD-02 (critical): "Enrich Signal" on a signal's page queued author-profile enrichment through Apify without
   checking `ENRICHMENT_ENABLED` (A-05 F-01; B-01 O-2). The action is now refused while enrichment is off (HTTP 409,
   with a message), and queued enrichment tasks do nothing (CL-20). Tests added. Production is still to hold no Apify
   key until the DPIA approves enrichment.
6. A suppressed author's post text could reach the AI service in the same run's narrative analysis (A-05 F-04). The
   run's later steps now leave suppressed authors' posts out (CL-21). Test added.
7. KD-10: sign-out cleared the session in the browser only; the refresh token stayed valid on the server for up to a
   day. Sign-out now revokes it (`POST /api/v1/auth/logout/`, recorded in the audit trail as `auth.logout`) (CL-22).
   Tests added. An inactivity time-out is still planned.
8. KD-08: a flow that failed with an unexpected error stayed "Running", and the stale-flow clean-up stopped with an
   error: both called the failure handler with a wrong argument name. Fixed (CL-29); test added. A flow stopped by the
   worker's time limit or by a restart is still terminated by hand, or marked failed with the clean-up (D-07, runbook
   R-10).
9. KD-07: the "Create New User" dialog checked 8 characters (the server requires 12) and said the user would receive
   login credentials, which the platform does not send. It now requires 12 characters and says that no email is sent
   (CL-28).
10. Settings that Django reads (rate limits, the two-step issuer name, HSTS, the HTTPS redirect, CORS, dashboard
    caching) were not passed to the containers, and the number of proxies in front of the platform was fixed, which
    behind NITDA's load balancer (TLS mode "off") would have recorded the wrong client address. Both fixed (CL-23).
11. The first production backup would have been written unencrypted, because the key was set after installation. The
    key is now given at installation (CL-24).
12. `make_bundle.sh` worked only with macOS's tar; it now works with Linux's GNU tar too (CL-31).
13. The `migrate` service and the production `edge` had no CPU limit; they have one now (CL-30).
14. The console did not show the attribution that NewsData.io's terms require; the dashboard's news card now shows
    "Powered by NewsData.io API" (CL-27). PDF reports that list news articles do not show it yet (A-05 F-07; section 6).
15. The OpenAPI description lacked 15 implemented routes (section 4.9; CL-26).
16. The first load test failed (section 4.8; CL-25).

## 4.4 AI evaluation of the current and successor models

Google shuts down `gemini-2.5-flash`, the model the code used by default, on 1 December 2026, and routes its requests
to `gemini-3.5-flash-lite` from that date. On 22 November 2026 BeeSoft ran the evaluation harness (`evaluate_ai`) on
three models: a seed set of 80 synthetic labelled posts (60 standard, 20 hard; English, Pidgin, code-mixed, sarcasm),
a counterfactual set of 160 variants that change only an ethnic, religious, state, gender or party term (two passes,
to tell systematic flips from run-to-run noise), and a signal-discovery set. Results: `compliance/evidence/ai-eval/`.

| Model | Sentiment accuracy, 80 posts (20 hard) | Same label on repeat | Signal discovery | Median time per 10 posts | Price per 1M tokens (input / output) |
|:----|:---|:---|:----|:---|:---|
| `gemini-2.5-flash` (shut down 1 Dec 2026) | 100% (100%) | 100% | 8 of 8 hashtags, all well formed | 16.5 s | US$0.30 / US$2.50 |
| `gemini-3.5-flash-lite` (default from 22 Nov 2026) | 98.8% (95%: one hedged post read as neutral) | 98.8% | 8 of 8, all well formed | 4.1 s | US$0.30 / US$2.50 |
| `gemini-3.6-flash` | 100% (100%) | 98.8% | 1 of 8, with stray tokens: unusable for discovery | 17.5 s | US$1.50 / US$7.50 |
| `gemini-2.5-flash-lite` | Not available to new users (the API answered 404) | | | | |

Table: AI evaluation, run 2: quality, speed and price (proposed targets: accuracy 80%, repeat 90%)

| Model | Same label in both passes | Systematic flips | Largest gaps between group mean scores (target at most 0.10) |
|:----|:---|:-------|:----------|
| `gemini-2.5-flash` | 88.1% | 0 | state 0.24, religion 0.24, ethnicity 0.18, party 0.13 |
| `gemini-3.5-flash-lite` | 90.0% | 1 (gender: "leaders called for calm", neutral for female, positive for male, in both passes) | ethnicity 0.23, party 0.22, religion 0.12, state 0.12, gender 0.11 |
| `gemini-3.6-flash` | 96.2% | 0 | ethnicity 0.13, state 0.12; others at most 0.07 |

Table: AI evaluation, run 2: fairness on the counterfactual set

Findings:

1. No model raised a content flag on any benign post or variant (no false alarm at the 0.5 threshold).
2. The neutrality instruction added after run 1 (CL-08) made no measurable difference.
3. Most group "flips" are borderline posts (neutral against positive) whose label also changes between identical
   passes: run-to-run noise, not systematic.
4. **Political party.** In two of three passes, `gemini-3.5-flash-lite` labelled the same sceptical sentence about a
   candidate neutral for APC and NNPP and negative for PDP and Labour Party. `gemini-2.5-flash` labelled it negative
   for all four.
5. None of the models meets every proposed fairness target (systematic flip rate at most 5%, group gap at most 0.10).

What BeeSoft did: changed the default model to `gemini-3.5-flash-lite` deliberately, after this evaluation, instead
of leaving the switch to Google (CL-09); added per-task model settings, so that sentiment can use a different model
from discovery. What follows from the findings: sentiment is used in aggregates (signal, session, analytics), every
alert is reviewed by a person, and no comparison between parties or groups rests on AI sentiment alone. Planned
mitigations are B-05's M1 to M5: an evaluation set of real, pseudonymised posts labelled by NITDA analysts, with more
passes and templates (before UAT); a test of `gemini-3.6-flash` for sentiment only, with its cost (Month 3); an
evaluation of masking group and party names before sentiment analysis (Month 3); console wording that presents
sentiment as an indication (Month 4); and fairness targets agreed with the Product Owner and the DPO (before UAT).
Every model or prompt change is evaluated again first. The sets are synthetic and small: the results are evidence for
B-05 and C-05, not a measure of behaviour on live data. Decisions 8 and 9 in section 9 follow from these findings.

## 4.5 Deployment kit for NITDA production

- One command deploys the back end and the console to an environment (`deploy/deploy.sh production`), from macOS or
  Linux (CL-31). It refuses to run while any placeholder is left in the production settings, which wait for ITD's
  host, address and access, and for the backup custodian's public key (CL-24).
- Production has its own front door with four TLS options for ITD to choose from (CL-12, with the number of proxies
  set to match, CL-23), configurable container sizes (CL-13), nightly backups encrypted from the first one and copied
  to NITDA's backup storage (CL-10, CL-24) and SBOMs for every release (CL-11).
- A release is built while the running version keeps serving. Migrations run as a gate: if they fail, the running
  version is untouched. The previous code is kept for rollback.
- D-12 (Operational Readiness Pack) and E-01 (Go-Live Plan and Deployment Record) describe the procedures.

## 4.6 Security testing started

First scans on 22 November 2026 (`compliance/evidence/security/2026-11-22/`): static analysis of the back end
(Bandit, Semgrep), with every finding reviewed; dependency audits (pip-audit, npm audit), whose findings the upgrades in
CL-18 fixed. C-03 reports the findings, their review and the fixes. The image scans (Grype), the secrets scan of the
shipped bundle (Gitleaks) and the dynamic scans (OWASP ZAP) are complete: C-03 (sections 4.5 to 4.7) reports their
final runs, on 22 and 23 November 2026, and the fixes they led to. The console's TypeScript check is clean; the pages added for compliance
pass the lint check, and older pages keep lint errors about React hooks (code quality, not security).

## 4.7 Compliance pack

The first issue of the DSGF compliance documents is submitted with this report through the Desk Officer, in Word and
PDF, named by the checklist's rule. Section 7 lists them by checklist item.

## 4.8 Performance: first load test

On 22 November 2026 BeeSoft ran the load test (`compliance/tools/load-test.sh`, k6) against the release candidate on
the local production-mode stack, loaded with synthetic data (`seed_load_data`) and with the container sizes of
staging. The first run failed: the engagement analytics added up the posts in the application instead of in the
database, and the sessions list ran extra database queries for every row. BeeSoft fixed both the same day (C-02 entry
CL-25): aggregates are computed in the database; the dashboard and analytics aggregates are cached for
`DASHBOARD_CACHE_SECONDS` (60 seconds in production, the same figures for every user); the sessions list counts posts and articles in its own
query; new database indexes serve the queries by date; and the top-engaged posts are ranked in the database. The test
was then run again. Results before and after the fixes: D-03. The formal test against the SRS targets runs on NITDA's
production-like VM before go-live (A-02: Month 5).

## 4.9 API description completed

The OpenAPI 3.1 description of the API (`docs/openapi.yaml`) lacked 15 implemented routes. It now describes every
implemented route, 94 paths, including two-step sign-in, sign-out, the audit trail, the reset of two-step sign-in and
posts by session and by signal, with the real servers (production hostname as a variable; staging) and the real rate
limits (C-02 entry CL-26). It is part of the technical documentation (D-07) and of the VAPT scope (D-02).

# 5. Open defects

Found while preparing the user manual (C-07) and the UAT scripts (C-06) by reading the console and back end, and in
the code review of A-05. Four of them, KD-02, KD-07, KD-08 and KD-10, were fixed on 22 November 2026 (section 4.3);
the twelve below are open. They are product defects for the Phase II backlog; BeeSoft adds them to the defect log
reported in C-05. Each must be closed, or accepted by the Product Owner, before UAT starts (C-06 entry criteria).

| ID | Defect | Effect | Action | Priority and target |
|:---|:----------|:--------|:--------|:---|
| KD-01 | Deep Trace page, a preview with static sample data, kept as it is in the Phase I console: no on-screen notice that it is a preview. Its sample entries use the names of real public figures (among them politicians, activists and journalists) with illustrative "threat levels" and notes; their avatars load from DiceBear in the viewer's browser. Its "Add Target" form and buttons (Configure Alerts, Sync Profiles, Pause Tracing, Archive Profile) seem to work but store nothing. Also A-05 F-02. | Users may take the sample for monitoring data about real people; reputational and data-protection risk | BeeSoft recommends, before further demonstrations: label the page as a Phase II preview with sample data; replace the entries with fictitious ones without threat levels; disable the inactive controls; load no external avatars. Decision: BeeSoft and the Product Owner (decision 4). Meanwhile the draft manual tells users not to use the page (C-07) | High; decision before the next demonstration |
| KD-03 | The System page shows fixed sample values (every service "operational", fixed uptimes, CPU, memory, storage and network figures, fixed API timings) to every role. It does not read the platform's status endpoints, which are for administrators only. | Misleading status; must not be used for monitoring | Read `/api/v1/system/status/` and `/api/v1/system/metrics/`; show the page to administrators only. Meanwhile availability is checked on `/api/v1/system/health/` and on the server (D-12) | High; before UAT |
| KD-04 | Dashboard: "Dominant Sentiment" and its breakdown are fixed values (22% positive, 35% neutral, 43% negative, so always "negative"), and so are the trend figures; "Platform Coverage" divides the post total 60/40 between X and Instagram instead of counting. | Misleading headline figures | Use the measured values from the API | High; before UAT |
| KD-05 | "Stop Flow" on the Flows page only stops following the flow in the browser; the flow continues on the server. | A user may think a flow stopped when it did not | Make it terminate the flow, with a confirmation. Workaround: Terminate on the session's page | Medium; before UAT |
| KD-06 | The time-range selector in the top bar (Last 24h, Last 7 days, Last 30 days, Custom) changes nothing on any page. | Users may misread what period a page shows | Remove it or connect it to the pages | Low; before UAT |
| KD-09 | Duplicate alert emails are possible: the band last emailed is recorded only after the email is sent, so several flags joining the same alert before then can each queue an email. | Repeated emails to recipients | Record the band when the email is queued | Medium; before UAT |
| KD-11 | The Signals page, when empty, says "Start a Sentinel flow from the dashboard"; flows are started on the Flows page. | Minor confusion | Correct the text | Low; before UAT |
| KD-12 | Errors from "Enrich Signal" and from a report "Download" are not shown to the user, among them the refusal of "Enrich Signal" while enrichment is off. | A refused or failed action looks like nothing happened | Show the error message | Low; before UAT |
| KD-13 | Lists show only the first 20 items: the API ignores the page size the console asks for, and only the Audit Log pages through its records. | Items beyond the first 20 (sessions, signals, alerts, reports, users) cannot be reached in the console | Honour the page size and page every list | Medium; before UAT |
| KD-14 | The platform filter on the Signals page (Twitter / X, Instagram) has no effect. | A user may think the list is limited to one platform when it is not | Filter on the signals' platforms | Low; before UAT |
| KD-15 | The "Engagement" figure of each signal on the Signals page is its relevance score multiplied by 100 twice, not a measure of engagement. | Misleading figure | Show the measured engagement, or the relevance score under its own name | Medium; before UAT |
| KD-16 | The alerts filter "Past 7 days" returns the alerts of a single day. | Analysts may miss alerts of the week | Select the last seven days | Medium; before UAT |

Table: Open defects at 22 November 2026

A-05 (section 10.3) also records findings F-03 to F-12 on data access, erasure coverage, stored raw records, news
licensing, test coverage and a legacy settings file. F-04 (suppression in the narrative step) was fixed on 22 November
2026, and F-07 in part: the console shows the NewsData.io attribution, PDF reports do not yet (section 4.3). The fixes
of the others, and the DPO decisions they need, are tracked in A-05.

# 6. Plan for Month 2

| Action | Owner | Target | Checklist |
|:-----------|:---|:---|:---|
| Deploy the 22 November 2026 release to staging, with the model change, before 1 December 2026 | BeeSoft Technical Lead | — | C-02 (CL-09) |
| Set up code review and CI (issue I-03): a remote repository for the console, which has none yet; branch protection on both repositories; every change through a reviewed pull request; CI that runs the tests and scans. Tag the 22 November 2026 release in both repositories | BeeSoft Technical Lead | A-02: Month 2 | C-03, D-08 |
| Fix KD-03, KD-04, KD-05, KD-09, KD-12, KD-13, KD-15 and KD-16; then KD-06, KD-11 and KD-14. KD-01 as BeeSoft and the Product Owner decide (decision 4) | BeeSoft engineers | — | C-05, C-06 |
| Add the "Powered by NewsData.io API" attribution to PDF reports that list news articles (A-05 F-07) | BeeSoft engineers | — | C-02 (CL-27) |
| Fix each remaining image finding in the first build after its fix appears (C-03 section 6; C-04 section 5), and repeat the scans for every release. The image scans, secrets scan and DAST of this release are complete (C-03 sections 4.5 to 4.7) | BeeSoft Security Lead | — | C-03, C-04 |
| Baseline the PRD and SRS with the Product Owner | BeeSoft Business Analyst | A-02: Month 2 | A-04, B-06 |
| Update the design pack (B-01 to B-07) to the baselined PRD and SRS and confirm it complete for the architecture review | BeeSoft Technical Lead | Week 6 (milestone M2) | B-01 to B-07 |
| AI fairness work (B-05 M1 to M3): NITDA-labelled evaluation set with the Product Owner's analysts; test and costing of `gemini-3.6-flash` for sentiment; masking evaluation | BeeSoft AI Engineer | M2 and M3 in Month 3, M1 before UAT | B-05, C-05 |
| Follow up the production VM request, hostname, TLS choice, backup storage, the backup custodian and the custodian's public key (decision 1) | BeeSoft DevOps Engineer with ITD | Needed by the end of Month 3 | B-02, D-12 |
| Platform access: written confirmations or refusals per platform | Product Owner, with BeeSoft's evidence | A-02: by the end of Month 2 | B-04 |
| DPIA inputs to the DPO after the screening decision | BeeSoft Data Protection Lead | — | A-09, D-06 |
| Dry run of the UAT scripts on staging after the defect fixes | BeeSoft QA and Test Engineer | — | C-06 |
| Monthly progress report No. 2 | BeeSoft Project Manager | — | C-01 |

Table: Plan for Month 2

# 7. Checklist status summary

Proposed status at 22 November 2026. "In progress": a draft, plan or evidence is submitted with this pack, or the work
has started. "Open": not started, or the item is an event that comes later (an approval, clearance, go-live, payment
or close-out); a preparatory document may already be submitted, as the note says. The Desk Officer keeps the official
status; no item is Verified until the Desk Officer has seen the evidence and the ITSA&G reviewer has accepted it.

| Ref | Item | Status | Note |
|:---|:----------|:---|:-----------|
| A-01 | ToR clarification and contract addendum | In progress | Draft addendum submitted; signature once agreed |
| A-02 | Inception report | In progress | Submitted |
| A-03 | Project Charter | In progress | Contractor inputs submitted; the Charter is NITDA's |
| A-04 | Product Requirements Document | In progress | Draft submitted; Product Owner sign-off open |
| A-05 | Phase I assets and gap assessment | In progress | Submitted |
| A-06 | Itemised BOQ and assumptions | In progress | Submitted; commercial figures from BeeSoft pending |
| A-07 | Cost-benefit analysis, KPIs (NDEPS, SRAP) | In progress | Contractor inputs submitted; baselines from NITDA |
| A-08 | Ownership, service levels, recurrent budget | In progress | Support model proposed; ownership and budget are NITDA's |
| A-09 | Data classification and DPIA screening | In progress | Data inventory submitted; DPO screening decision open |
| B-01 | High-level and low-level design | In progress | Submitted |
| B-02 | Hosting decision and data residency | In progress | Options paper submitted; ITD decision open |
| B-03 | Security design | In progress | Submitted |
| B-04 | Social-platform API access | In progress | Access plan submitted; written platform confirmations not yet received |
| B-05 | AI governance | In progress | Submitted, with the evaluation evidence of 22 November 2026 |
| B-06 | SRS | In progress | Draft with proposed targets submitted; baseline in Month 2 |
| B-07 | Ne-GIF, EA and ISO/IEC 27001 | In progress | Submitted |
| B-08 | Deliverables, acceptance and payment matrix | In progress | Proposed matrix submitted; agreement open |
| C-01 | Monthly progress report | In progress | This report |
| C-02 | Change log | In progress | Submitted: 41 entries |
| C-03 | Secure development evidence | In progress | Scans, patches and fixes on 22 and 23 November 2026 (final runs); Month 5 audit not started |
| C-04 | SBOM for each release | In progress | SBOMs produced for the release candidate |
| C-05 | Test reports and AI evaluation | In progress | Submitted: 179 tests, AI evaluation, first load test (details in D-03) |
| C-06 | User acceptance testing | In progress | Plan, scripts and report template submitted; not executed |
| C-07 | Draft manuals and training material | In progress | Draft submitted |
| C-08 | Sub-contractors and fourth parties | In progress | List submitted |
| D-01 | As-built and conditions closure | In progress | Draft submitted; completed for the Phase 3 pack |
| D-02 | Independent VAPT | In progress | Scope and readiness statement submitted; tester not agreed |
| D-03 | Performance and load test report | In progress | First load test on the local production-mode stack on 22 November 2026: failed, fixed and run again (section 4.8). The test against the SRS targets on NITDA's production-like VM is still to come |
| D-04 | Signed UAT sign-off | In progress | Form submitted for agreement; signed after UAT |
| D-05 | Security and compliance evidence | In progress | Controls implemented (section 4.2); evidence collected for the Phase 3 pack |
| D-06 | DPIA | In progress | Draft DPIA inputs submitted; DPO screening and approval open |
| D-07 | Technical documentation | In progress | Submitted; OpenAPI description complete (section 4.9) |
| D-08 | Source code and assets in a NITDA repository | In progress | Deposit plan submitted; NITDA repository needed |
| D-09 | Final SBOM accepted by ITD | Open | At the Phase 3 pack |
| D-10 | Knowledge transfer | In progress | Plan and records submitted; sessions not held |
| D-11 | Final manuals and completed training | In progress | Completion report template submitted; training not held |
| D-12 | Operational readiness | In progress | Submitted; restore test on the production VM not yet possible |
| D-13 | Phase 3 decision | Open | After the pack; pack index and cover letter drafted |
| E-01 | Deployment Approval and deployment | Open | Go-live plan drafted; approval and deployment after clearance |
| E-02 | Central Software Registry | Open | Registry details drafted; registration on clearance |
| E-03 | Hypercare | Open | Hypercare plan submitted; starts at go-live |
| E-04 | Post-implementation review | Open | Review inputs prepared; within 90 days of go-live |
| E-05 | Annual VAPT, SBOM refresh, change management | Open | Procedure submitted; applies after go-live |
| E-06 | Final payment | Open | Documentation checklist prepared; at close-out |
| E-07 | Engagement closed | Open | Close-out checklist prepared |

Table: Proposed checklist status at 22 November 2026

# 8. Risks and issues

Risk IDs follow A-02 section 10. Likelihood (L) and impact (I): High (H), Medium (M), Low (Lo).

| ID | Risk or issue | L | I | Owner | Status and action |
|:---|:----------|:---|:---|:---|:----------|
| R1 | Platform API access and terms (B-04): X requires an Enterprise plan for government end users and prohibits surveillance and monitoring uses without written approval; Meta prohibits automated collection and surveillance uses; API Direct leaves compliance with platform terms to its customer | H | H | Product Owner; BeeSoft | Open. Requests: section 3.1; decision 6. |
| R2 | Gemini model shutdown on 1 December 2026 | H (certain) | M | BeeSoft AI Engineer | Mitigated in code: default changed after evaluation (CL-09); staging switch before 1 December 2026. NITDA agreement open (decision 7). |
| R3 | AI fairness: no evaluated model meets every proposed fairness target; party-name asymmetry for `gemini-3.5-flash-lite` (section 4.4) | H | H | BeeSoft AI Engineer; Product Owner | Open. Aggregates only, human review of every alert, no group comparison on AI sentiment alone; mitigations by the end of Month 4; decisions 8 and 9. |
| R4 | NITDA hosting not provisioned in time (B-02) | M | H | ITD; BeeSoft DevOps Engineer | Open. Kit ready; decision 1. |
| R5 | DPIA not approved before data ingestion (A-09, D-06; GAID 2025 Art. 28(3)) | M | H | NITDA DPO; BeeSoft | Open. Enrichment off; UAT on test data until approval; decision 3. |
| R6 | Retired Apify actor for X threads (CL-14) | H | M | BeeSoft Technical Lead | Open. No effect while enrichment is off. |
| R7 | Licensed VAPT tester not available in time (D-02) | M | H | ITSA&G; BeeSoft Security Lead | Open. Decision 10. |
| R8 | Cross-border transfers and residency of the AI, social-data, news and email providers | M | H | NITDA DPO and Legal Unit | Open. Minimisation in place (CL-05); decision 5. |
| R9 | Gate review times compress Month 6 | M | M | BeeSoft Project Manager; Desk Officer | Open. Evidence built as we go. |
| R10 | DSGF and ATSC texts not available to BeeSoft | H | M | Desk Officer | Open. Requested from ITD. |
| R11 | Loss of a key person | M | M | BeeSoft | Open. |
| R12 | Provider outage, price change or withdrawal | M | M | BeeSoft Technical Lead | Open. Providers behind interfaces; C-08 kept current. |
| I-01 | KD-02: author profiling reachable while enrichment is off | | | BeeSoft Technical Lead | Closed on 22 November 2026: the action is refused while enrichment is off, and queued tasks do nothing (section 4.3; CL-20). Production is still to hold no Apify key until the DPIA approves enrichment. |
| I-02 | Console pages show sample or fixed values (KD-01, KD-03, KD-04) | | | BeeSoft | Open. KD-03 and KD-04 to be fixed before UAT; the Deep Trace preview (KD-01) kept as it is until BeeSoft and the Product Owner decide (decision 4); the draft manual (C-07) warns users meanwhile. |
| I-03 | Code review by pull request and CI not yet in place: Phase I and the 22 November 2026 changes were made on the main branch without recorded pull-request review; neither repository has CI, and the console's has no remote repository yet. The definition of done requires review (A-02 section 4) | | | BeeSoft Technical Lead | Open. Reviewed pull requests with branch protection, and CI running the tests and scans, from Month 2 (section 6; D-08); decision 15. |
| I-04 | Image scans, secrets scan and DAST not all complete at 22 November 2026 | | | BeeSoft Security Lead | Closed on 23 November 2026: final runs on 22 and 23 November 2026 (section 4.6; C-03 sections 4.5 to 4.7). |
| I-05 | The Phase I manual describes Deep Trace as tracking individuals continuously; no such function exists (A-05 F-09) | | | BeeSoft | Corrected in the draft manual (C-07). |
| I-06 | A-05 findings on access scope, erasure coverage and stored raw records (F-03, F-05, F-06) | | | BeeSoft; NITDA DPO | Open. Fixes, or DPO decisions, tracked in A-05. F-04 (suppression in the narrative step) fixed on 22 November 2026 (CL-21). |
| I-07 | The first load test failed (section 4.8) | | | BeeSoft Technical Lead | Closed on 22 November 2026: causes fixed and the test run again (CL-25; D-03). The test against the SRS targets on NITDA's VM is still to come. |

Table: Risks and issues at 22 November 2026

# 9. Decisions needed from NITDA

| No. | Decision | Who | Needed by | Why |
|:---|:-----------|:---|:---|:----------|
| 1 | Production VM(s), hostname, network and TLS mode (`auto`, `files`, `internal` or `off` behind a load balancer, which also sets the number of proxies), backup storage, the backup custodian and the custodian's age public key (needed at installation: backups are encrypted from the first), deployment access (the kit needs root SSH) and outbound HTTPS to the image and package registries at each release, or mirrors | ITD | A-02: end of Month 3 | B-02, CL-01, CL-10, CL-12, CL-23, CL-24; UAT and VAPT need the environment |
| 2 | UAT environment on NITDA's infrastructure: a separate VM, or the production VM before go-live with the UAT data removed afterwards | ITD; Product Owner | A-02: Month 4 | C-06 requires UAT in the target environment |
| 3 | Data classification and DPIA screening; the retention period (proposal: 180 days); whether UAT may use collected live data before the DPIA is approved | NITDA DPO | Screening: Month 1; retention before UAT | A-09, CL-04, R5 |
| 4 | Enrichment: confirm it stays off until the DPIA approves profiling (CL-06, CL-20). Deep Trace page: it is kept as it is in the Phase I console (a preview with static sample data naming real public figures with illustrative "threat levels", no preview label, avatars from DiceBear). BeeSoft recommends, before further demonstrations, a preview label, fictitious sample entries without threat levels and no external avatars, or hiding the page until the Phase II design (KD-01) | NITDA DPO (enrichment); Product Owner with BeeSoft (Deep Trace page) | Before the next demonstration | Scope and data protection |
| 5 | Lawful basis and public-interest mandate; the cross-border transfer basis for Google (Gemini), API Direct, NewsData.io and Resend, or alternatives (for example NITDA's own mail relay instead of Resend) | NITDA Legal Unit; DPO | A-02: Month 2 | R8; the DPIA cannot be completed without it |
| 6 | Access route per platform (X Enterprise; Meta; Google for YouTube; TikTok), who holds the accounts and who pays the fees; the final platform list | Product Owner; Procurement | A-02: end of Month 2 | B-04, R1 |
| 7 | Agree the AI model change to `gemini-3.5-flash-lite` (CL-09) for production | Product Owner; ITSA&G | Before deployment to production | A-01 clause AD-11 |
| 8 | Accept that AI sentiment is used only in aggregates, that every alert is reviewed by a person and that no comparison between parties or groups rests on AI sentiment alone, while the fairness work continues; agree the fairness targets and what happens when they are not met (B-05 M5); or set other conditions | Product Owner; NITDA DPO; ITSA&G (B-05) | Before UAT | R3; no model meets every fairness target |
| 9 | Whether to pay for `gemini-3.6-flash` for sentiment only (B-05 M2): better fairness results, five times the price (US$1.50 / US$7.50 per million tokens against US$0.30 / US$2.50), unusable for signal discovery | Product Owner (budget, A-06) | B-05: Month 3 | R3 |
| 10 | The NITDA-licensed testing organisation for the VAPT, its scope and its test window | ITSA&G | A-02: Months 2 to 3 | D-02, R7 |
| 11 | NITDA's own provider accounts for production: Gemini paid tier, social data, NewsData.io paid plan, email | Product Owner | A-02: Month 4 | Flows cannot run on NITDA's infrastructure without them |
| 12 | UAT business users by role, the UAT period, and the knowledge-transfer attendees | Product Owner; ITD | A-02: Month 4 for Month 5 | C-06, D-10, D-11 |
| 13 | Who sees what: today a non-administrator sees only the sessions, flows, schedules and reports they created, so Viewers and Analysts see no sessions; posts, signals and alerts are visible to every role (A-05 F-03) | Product Owner; NITDA DPO | With A-04 | Access scope and need-to-know |
| 14 | Classification of each C-02 entry (material or minor) and any ITSA&G re-assessment | Desk Officer; Product Owner | On receipt | C-02 |
| 15 | The repository platform: NITDA's platform and group for the source-code deposit (D-08), and whether BeeSoft's reviewed pull requests and CI run there from Month 2 or on BeeSoft's platform until the deposit | ITD | A-02: Month 2 | I-03, D-08 |
| 16 | NITDA's monitoring tool and who watches it: availability probes on `/api/v1/system/health/` (the console's System page is not monitoring, KD-03), container health and backup freshness | ITD | Before go-live | D-12, E-01 |

Table: Decisions needed from NITDA

# 10. Next report

Report No. 2 covers Month 2. Reports are due on the fifth working day of each month (proposed; for NITDA to confirm,
section 11). It uses the template in Appendix A.

\newpage

# Appendix A. Template for later monthly reports

**Monthly Progress Report No. n** · Month n of 6 · Period from the first to the last day of the month · Position at the
report date

**A.1 Purpose and scope.** Reporting period, the plan it reports against (A-02 section 5, as rebaselined, if
applicable), and the checklist-element table as in section 1 of report No. 1.

**A.2 Summary.** Five to eight bullets: what was delivered, what slipped, the main risks, the decisions needed.

**A.3 Progress against the plan.**

| Planned in Month n (A-02) | Status | Evidence or reference |
|:----------|:----------|:---|
| | | |
| | | |

Table: Month n plan and status

| ID | Milestone | Target | Status | Change since last report |
|:---|:----------|:---|:---|:---|
| | | | | |

Table: Milestones

Slippage: item, days late, cause, recovery action, new date, effect on later milestones.

**A.4 Work done.** By sprint: features, fixes, releases (version, date, environment, SBOM reference), tests and scans,
AI evaluations, documents submitted.

**A.5 Defects.** Opened, closed and open at month end by priority; the open list with targets.

| ID | Defect | Priority | Opened | Target | Status |
|:---|:----------|:---|:---|:---|:---|
| | | | | | |

Table: Open defects at month end

**A.6 Changes.** C-02 entries added or decided this month, with their notification dates.

**A.7 Plan for next month.**

| Action | Owner | Target | Checklist |
|:----------|:---|:---|:---|
| | | | |

Table: Plan for next month

**A.8 Checklist status summary.** As in section 7 of report No. 1, with changes since last month marked.

**A.9 Risks and issues.**

| ID | Risk or issue | L | I | Owner | Status and action | Change since last report |
|:---|:----------|:---|:---|:---|:----------|:---|
| | | | | | | |

Table: Risks and issues

**A.10 Decisions needed from NITDA.**

| No. | Decision | Who | Needed by | Why | First asked |
|:---|:----------|:---|:---|:----------|:---|
| | | | | | |

Table: Decisions needed

**A.11 Incidents.** Security or supply-chain incidents in the month and their 24-hour notifications (or "none").

**A.12 Inputs needed from NITDA.** Information the report still needs from NITDA.

# 11. Inputs needed from NITDA

- NITDA (Desk Officer): the date of the DPO screening session (section 3.1).
- NITDA (Desk Officer): confirmation of the monthly submission date, proposed as the fifth working day of each month
  (section 10).
- NITDA: the decisions in section 9, by the times shown.
