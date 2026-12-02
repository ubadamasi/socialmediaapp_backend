---
ref: B-06
title: Software Requirements Specification
item: "Software Requirements Specification (NITDA SRS template): quantified NFRs (post volumes ingested, concurrent users, API limits, availability, RTO/RPO)"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "IR-07 (only through the BeeSoft Social API client), IR-08 and new IR-11 (client behaviour); FR-101 and FR-102 by model alias; FR-89, FR-91, FR-95 (handle correction), FR-96 and DR-06 (raw records); NFR-25 and NFR-26 per-client limits, provider limits referred to C-08; NFR-13, NFR-41, NFR-44, NFR-53; traceability test paths as built; NFR-35 and NFR-54 (the back end's CI); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

## 1.1 Purpose

This Software Requirements Specification (SRS) states what the NITDA Social Media Trends Analytics Platform (AI),
Phase II, shall do (functional requirements), how it connects to people and to other systems (interface
requirements), what data it keeps (data requirements) and how well it shall work, with numbers (non-functional
requirements). It is checklist item B-06. Every requirement has an identifier, a verification method and a trace to
the user stories of the Product Requirements Document (A-04).

## 1.2 Scope

The system is the platform delivered in Phase I as "Project Sentinel": a back end (Django REST API, background worker,
PostgreSQL database) and a web console (Next.js), deployed as Docker containers. Phase II keeps the Phase I functions,
completes the console, adds collection from Facebook, YouTube and TikTok, adds Deep Trace
author-network analysis once the DPIA allows it, and carries the compliance features needed for the DSGF Phase 3
clearance.

Production is NITDA's infrastructure in Nigeria (B-02). BeeSoft's staging server is for testing and demonstration only;
it holds no NITDA live data and is not production.

## 1.3 Template and structure

The NITDA SRS template has not been provided. This document follows the content of a software requirements
specification in ISO/IEC/IEEE 29148:2018: introduction, overall description, specific requirements (functions,
external interfaces, data, quality attributes, constraints), verification and traceability. NITDA's Software
Development Guideline (signed 14 July 2026, section 13) asks for an SRS in line with that standard. BeeSoft will move
the content into the NITDA template when the Desk Officer provides it, without changing the requirements.

## 1.4 Checklist mapping

| Checklist B-06 element | Where this document answers it |
|:---------------------------------------------|:-------------------------------------------------------------|
| Software Requirements Specification | Sections 2 (overall description), 3 (functions), 4 (interfaces), 5 (data), 6 (non-functional), 7 (verification), 8 (traceability) |
| NITDA SRS template | 1.3 (template not yet provided; ISO/IEC/IEEE 29148 structure) |
| Quantified NFR: post volumes ingested | 6.1, NFR-01 to NFR-06 |
| Quantified NFR: concurrent users | 6.2, NFR-07 to NFR-14 |
| Quantified NFR: API limits | 6.5, NFR-24 to NFR-27 (the platform's own limits, those of its BeeSoft Social API client and those of the other services; the providers behind the BeeSoft Social API: C-08) |
| Quantified NFR: availability | 6.3, NFR-15 to NFR-19 |
| Quantified NFR: RTO and RPO | 6.4, NFR-20 to NFR-23 |
| Complete and baseline the SRS | 1.6 (baseline and change control); 9 (targets for agreement) |
| Product Owner approval | 10 (approval) |

## 1.5 Conventions

**Requirements.** "Shall" marks a requirement. Identifiers: FR (functional), IR (interface), DR (data), NFR
(non-functional). User stories are US-*module*-*nn* in A-04.

**Proposed targets.** Every number in Section 6 is a **proposed target** for the Product Owner's agreement, unless the
text says it describes implemented behaviour. Section 9 lists the targets for agreement; each has a justification.

**Status** (traceability matrix, Section 8):

| Code | Meaning |
|:-----|:----------------------------------------------------------------------------------------|
| IV | Implemented and verified: built, and checked by automated tests (331 back-end tests pass on 2 December 2026; C-05) or by the local end-to-end runs (C-05): the production-mode stack of 22 November 2026, and the flows through the BeeSoft Social API of 1 to 2 December 2026. Not yet verified in production, which does not exist yet, nor on staging for the move to the BeeSoft Social API (not yet deployed). |
| IM | Implemented: built; verification planned (C-05 tests, C-06 UAT). |
| PI | Partly implemented: the back end or part of the behaviour is built; the rest is planned (the requirement says which part). |
| PL | Planned: BeeSoft builds it in Phase II. Unless the requirement says otherwise it is due by milestone M4, "Feature complete" (end of Month 4 in the A-02 work plan). Gated items (new platforms, the Deep Trace back end) follow their gate. |
| ND | NITDA decision: waits on a decision or approval named in the requirement. |

**Verification methods:** T (test: automated or scripted, with recorded result), I (inspection of code,
configuration or documents), D (demonstration to NITDA, for example in UAT, C-06), A (analysis: calculation from
measured data).

## 1.6 Baseline and change control

This issue (1.1) is a draft for review with the Product Owner. It becomes the baseline when the Product Owner approves
it (Section 10); the A-02 work plan places this in Month 2. The Desk Officer keeps the baselined version. After that,
every change goes through the change log (C-02) and is notified in writing before it is implemented. Once agreed, the
targets in Section 6 are the quantified NFRs that the contract addendum (A-01) and the acceptance matrix (B-08) refer
to.

## 1.7 Related documents

A-04 Product Requirements Document (user stories); A-05 Phase I Assets and Gap Assessment (findings F-01 to F-12,
gaps G-01 to G-08); A-09 Data Inventory, Classification and DPIA Screening; B-01 High-Level and Low-Level Design; B-02
Hosting Decision and Data-Residency Record; B-03 Security Design and Threat Model; B-04 Social Platform API Access
Plan; B-05 AI Governance; C-02 Change Log; C-05 Test Report; C-06 UAT Plan; C-08 Sub-contractor and Fourth-Party
Provider Disclosure; D-03 Performance and Load Test Report; D-06 DPIA; D-12 Operational Readiness Pack. In the
repository: the API specification `docs/openapi.yaml`, the deployment kit `deploy/README.md`, the AI evaluation command
`integrations/management/commands/evaluate_ai.py`, the load test `compliance/tools/load/sentinel.js` and the copy of
the BeeSoft Social API's contract examples in `integrations/tests/contract/` (the contract itself is the service's
`docs/openapi.json`, in BeeSoft's repository of the service).

\newpage

# 2. Overall description

## 2.1 Product perspective

The platform collects public news and social-media posts on topics an operator chooses or the AI discovers, analyses
them with an AI model and shows the results to NITDA staff in a web console. It runs as containers on one Linux VM
(B-01 gives the diagrams):

| Container | Software (as built, 2 December 2026) | Role |
|:-----------|:--------------------------------------------|:----------------------------------------------------|
| edge (production only) | Caddy 2.11.9 | Front door: TLS, ports 80 and 443 |
| gateway | Caddy 2.11.9 | Routes `/api/` and `/health/` to the API, `/static/` to files and the rest to the console; blocks `/admin` and `/api-auth`; 10 MB body limit; security headers |
| web | Node 22, Next.js 16.4.6, React 19.2.3 | Web console |
| api | Python 3.13, Django 6.0.10, Django REST Framework 3.18.3, simplejwt 5.5.1, gunicorn 23.0.0 (2 workers × 4 threads) | REST API |
| worker | Django-Q2 1.9.0 | Flows, schedules, alert emails, retention purges, audit seals |
| migrate | as api | One-off per release: migrations, static files, `check --deploy` |
| db | PostgreSQL 16 | Database |
| backup | PostgreSQL 16 client and age | Nightly encrypted database dump, 14 days kept |

News, X and Instagram posts, AI analysis and author enrichment (switched off) are reached through one external
service, the **BeeSoft Social API**: BeeSoft's service at `https://social-api.beesoft.com.ng`, on BeeSoft's server at
Hetzner, Helsinki, behind the integration interfaces of Section 4.3. The providers behind it are BeeSoft's
sub-processors, on BeeSoft's accounts (C-08, P1 to P4). Alert email goes directly to Resend. Sentinel holds no provider
key, only one client key of the BeeSoft Social API per environment. (Implemented and verified locally on 1 to 2
December 2026; not yet deployed: staging still runs the earlier release, which calls the providers directly; C-02
CL-42 to CL-50.)

## 2.2 Product functions

- **Sentinel Flows**: Autonomous (news ingestion, AI signal discovery, social listening, sentiment and emotion with
  content flags, narrative analysis, optional enrichment) and Directed (the same from operator keywords), run on demand
  or on a daily, weekly or monthly schedule.
- **Signals, sessions, posts and news**: what each flow searched for and collected, with sentiment and emotion per
  signal and session.
- **Alerts**: AI flags (hate speech, harassment, incitement) and keyword watchlists, scored 0 to 100, grouped per
  signal, type and day, triaged by people, emailed at medium severity and above.
- **Analytics and reports**: dashboards, trends, four report templates in PDF, CSV and JSON.
- **Deep Trace** (Phase II, after the DPIA): author-network analysis. Today a preview with static sample data.
- **Administration and assurance**: users and roles, two-step sign-in, audit trail with tamper evidence, system
  status, retention and erasure, backups.

## 2.3 User classes

| User class | Role (level) | Uses the platform to | Two-step sign-in |
|:-----------------|:--------------------|:-------------------------------------------------------|:----------|
| Reader | Viewer (10) | Read dashboards, signals, posts, alerts, analytics | Optional |
| Analyst | Analyst (20) | Triage alerts; generate, export and download reports | Optional |
| Operator | Operator (30) | Run and schedule flows; manage signals and watchlists | Optional |
| Administrator | Administrator (40) | Manage users and roles; read the audit trail and system status | Required |
| ITD operations | Server access, no console role | Deploy, back up, restore, run data-subject commands | — |
| NITDA DPO | Decisions; console role as NITDA assigns | Retention period, DPIA, data-subject requests | — |
| Alert recipients | Email only | Receive alert emails | — |

A-04 Section 3 describes the personas and gives the permission matrix.

## 2.4 Operating environment

- **Production**: Linux VM(s) with Docker Engine and the Compose plugin, on NITDA's infrastructure in Nigeria,
  provided by ITD; size, network, TLS choice and backup storage per B-02. Deployed with `bash deploy/deploy.sh
  production`.
- **Staging** (BeeSoft; testing and demonstration only): a Hetzner Cloud server in Finland at
  https://sentinel.beesoft.com.ng, deployed with the same kit, images and settings module.
- **BeeSoft Social API** (BeeSoft's service; not yet deployed): one instance on BeeSoft's server at Hetzner, Helsinki
  (the staging server), serving staging and production, each with its own client key, capabilities, rate limits and
  daily quotas; it stores nothing (C-08 P0). Production reaches it over HTTPS through an outbound rule from ITD.
- **Clients**: desktop browsers (NFR-50). Users reach the console and the API on one HTTPS origin.

## 2.5 Design and implementation constraints

- **Data protection law.** NDPA 2023 and the GAID 2025 apply. Public posts identify people, and their text can reveal
  political opinions, religion or ethnicity, which the NDPA (s.65) treats as sensitive. GAID Art. 28(3) makes a DPIA
  mandatory, before processing starts, for profiling, systematic monitoring, sensitive data, new technology and
  cross-border transfer (D-06).
- **DSGF.** No deployment or go-live without the signed DS Clearance Certificate and the Deployment Approval.
- **Hosting.** NITDA's National Guideline for Cloud Computing 2026 (effective 1 January 2027) requires sovereign data
  at Level 2 and above to be hosted in Nigeria by default. Production is on NITDA's infrastructure in Nigeria (B-02).
- **Platform terms.** The X Developer Agreement makes X content available to a government end user only on an
  Enterprise plan and prohibits surveillance, monitoring and profiling uses without X's written approval. Meta's terms
  prohibit automated collection without permission and surveillance uses. The TikTok Research API does not admit
  commercial entities and does not list Nigeria. Collection through a third-party data API, now behind the BeeSoft
  Social API, does not remove these terms (the social data provider's own terms, C-08 P2, leave compliance with the
  platforms' terms to its customer). Written confirmations are B-04.
- **Integration service.** News, social data and AI come only through the BeeSoft Social API, which BeeSoft operates as
  NITDA's processor; the providers behind it are BeeSoft's sub-processors (C-08; C-02 CL-42 to CL-44). Its contract
  is its `docs/openapi.json` and examples. A change of which provider serves a capability, or of where the service
  runs, is notified in advance (C-08 §6.1).
- **AI model lifecycle.** The AI provider (C-08 P1) shut down the earlier default model on 1 December 2026; the
  default had been changed on 22 November 2026, after evaluation, to the model now behind the alias `bsa-ai-1`. Since
  the move to the BeeSoft Social API, Sentinel names a model only by the service's immutable alias; a new model gets a
  new alias and is evaluated before use (FR-101, FR-102, NFR-47; B-05 maps aliases to models).
- **Retired data source.** The scraping route for X threads that the BeeSoft Social API names at the enrichment
  provider (C-08 P4) no longer exists; thread enrichment for X needs a new route before it can run (FR-68). Scraping
  is refused by the BeeSoft Social API for every client in any case (FR-91).
- **One VM.** The design scales up (larger VM, more workers) rather than out; there is no standby (D-12).
- **Time.** Stored times are UTC. Schedule times are entered and shown in UTC.

## 2.6 Assumptions and dependencies

| Dependency | Needed for | Owner | Reference |
|:-----------------------------------------|:-----------------------------------------|:----------------|:--------|
| Production VM(s), hostname, network, TLS, backup storage | Production, UAT in the target environment, NFR-15 to NFR-23 | NITDA ITD | B-02, D-12 |
| Classification, DPIA approval, retention period | Live data; Deep Trace back end; NFR-38 | NITDA DPO | A-09, D-06 |
| Lawful basis and public-interest mandate; transfer basis for the services abroad (NFR-41) | Live data | NITDA Legal Unit, DPO | D-06 |
| Written platform confirmations and access routes (X Enterprise, Meta, Google for YouTube, TikTok) | FR-85 to FR-90 | NITDA, with BeeSoft's support | B-04 |
| NITDA–BeeSoft processor agreement for the BeeSoft Social API; the DPO's decision on production data in transit through Finland (or an instance in Nigeria) | Production flows | NITDA Procurement and Legal; NITDA DPO | C-08, D-06 |
| The `sentinel-production` client key of the BeeSoft Social API (issued at the production gate); ITD's outbound rule from the production VM to `social-api.beesoft.com.ng` | Production flows | BeeSoft (key); NITDA ITD (rule) | B-02, D-07 |
| Email account in NITDA's name | Alert emails in production | NITDA | A-06 |
| Licensed software testing organisation and test window | VAPT (D-02) | ITSA&G, BeeSoft | D-02 |
| UAT business users | C-06 | Product Owner | C-06 |

\newpage

# 3. Functional requirements

Each table lists the requirement; Section 8 gives its stories, verification method, evidence and status. "Planned" or
"(Planned)" inside a requirement marks the part not built yet. Permissions are written *module: action* as in the role
matrix (A-04 Section 3.2).

## 3.1 Console-wide

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-01 | The console shall show only the menu items, pages and actions that the signed-in user's role and permissions allow; a page opened directly without permission shall say so and request no data. (Partly built: the Users and Audit Log menu items and the Audit Log page, schedule and watchlist changes, alert triage and user administration are gated by role level. Starting and stopping flows, terminating a session, signal enrichment, report generation and download, and the Users and System pages are not yet gated in the console; the server refuses the actions and the data, FR-76, and the System page shows fixed values, FR-83.) |
| FR-02 | Every list in the console shall page through all its items. The API shall page lists at 20 items by default and accept a `page_size` of up to 100 (the audit trail: up to 200). (API: implemented on 22 November 2026, every list accepts `page_size`. Console: planned; the Sessions, Signals, Alerts, Schedules, Watchlists and Users pages show only the first 20 items, and the Reports page counts pages of 10 against pages of 20.) |
| FR-03 | The console shall show only values computed from stored data. It shall not present fixed, estimated or invented values as data, and any illustrative or sample content shall be labelled as such. (Planned: the Dashboard's sentiment split and trend figures, the signal engagement and platform figures and the System page are fixed or estimated values today; FR-17, FR-44, FR-45, FR-83. The Deep Trace preview shows unlabelled sample data; it is kept as it is in the Phase I console, and the change BeeSoft recommends is FR-65, for decision by BeeSoft and the Product Owner.) |
| FR-04 | Every action in the console shall show its outcome: success, or the server's error message, without discarding the page. (Planned for signal enrichment and report download, whose failures are silent today, and for user administration, where a failed action replaces the page with an error.) |
| FR-05 | The console shall offer light, dark and system themes. |

## 3.2 Sign-in and session

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-06 | The system shall sign a user in with email address and password. When no second step is needed it shall issue a JWT access token valid for 1 hour and a refresh token valid for 1 day; each refresh shall issue a new refresh token and blacklist the old one. The sign-in page shall state that access is for authorised users only and that activity is logged and monitored. |
| FR-07 | A wrong email address or password shall be refused with one message that does not say which was wrong, and the attempt shall be recorded in the audit trail with the outcome "failure". |
| FR-08 | Two-step sign-in (TOTP, RFC 6238, authenticator app, issuer "NITDA-SMTAP") shall be required of every user whose role level is at least `MFA_REQUIRED_ROLE_LEVEL` (40, Administrator) and of every superuser. After a correct password the system shall issue no token until a valid code is entered; a user not yet enrolled shall first enrol by scanning the QR code or typing the key shown. |
| FR-09 | Enrolment shall issue 10 one-time recovery codes, shown once (with copy and download), stored only as salted SHA-256 hashes. A recovery code shall be accepted once in place of an authenticator code; a used code shall be refused. |
| FR-10 | Five wrong codes shall lock the second step for 15 minutes. Second-step challenges shall be signed, expire after 5 minutes and stop working when the user's password changes; a set-up challenge shall not be accepted for verification; an authenticator code already used shall be refused. On an expired challenge the console shall return the user to the password step with an explanation. |
| FR-11 | The system shall limit requests per client address (as seen by the front door): sign-in 10 a minute (sign-out shares this limit), two-step endpoints 10 a minute, every other unauthenticated request, including token refresh, 30 a minute; above a limit it shall answer HTTP 429. |
| FR-12 | The console shall renew the access token while the refresh token is valid; when renewal fails it shall return the user to the sign-in page with "Your session has expired. Please log in again."; "Logout" shall end the session on the server by blacklisting the refresh token (`POST /api/v1/auth/logout/`, recorded in the audit trail; built on 22 November 2026) and discard the tokens. (Planned: an inactivity timeout, with the value set in B-03; a "permission denied" answer is shown as such and does not start a token renewal; after a password change the console asks the user to sign in again.) |

## 3.3 Account and security

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-13 | Every signed-in user shall be able to read their own profile (name, email address, role, two-step status) and change their own first and last name, and nothing else of their account. (Name change: back end built; console Planned.) |
| FR-14 | A user shall be able to change their password by giving the current one. The new password shall have at least 12 characters, not be a common password, not be entirely numeric and not be too similar to the user's name or email address. A change shall blacklist all the user's refresh tokens, so that every session of the user, the current one included, ends when its access token expires (at most 1 hour). |
| FR-15 | A user whose role does not require two-step sign-in shall be able to turn it on (enrol as in FR-08 and FR-09) and off. Turning it off shall require the password and a valid code. A user whose role requires it shall not be able to turn it off. |
| FR-16 | A user with two-step sign-in shall be able to replace their recovery codes by entering a valid code; the previous codes shall stop working. |

## 3.4 Dashboard and indicators

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-17 | The Dashboard shall show indicators computed from stored data: active sessions, signals detected, dominant sentiment (from stored sentiment analysis) and posts by platform, with any change figure computed against a stated period. (Partly built: active sessions and signals are real; the sentiment split is fixed at 22/35/43 and the trend figures are fixed; the platform split is estimated. Planned.) |
| FR-18 | The Dashboard shall show the 20 most recent signals as a field coloured by sentiment; selecting a signal shall open it. |
| FR-19 | The Dashboard shall show the 10 most recent news articles and the 10 most recent posts of the last 24 hours, each linking to its source. The feeds shall take keyboard focus, pause on hover or focus and stay still when the user's system asks for reduced motion. |
| FR-20 | While a flow the console follows is running (one started in that browser, or reopened from Session detail with "View Flow"), the console shall show its current step, progress percentage and counts of articles, posts and signals, refreshed every 3 seconds, and offer a full-screen view of the flow's stages and counts ("View Flow"). It shall keep following the flow after a page reload (Planned). |
| FR-21 | The console shall show the number of new alerts, refreshed every 60 seconds, in the navigation and in a notification list of up to 5 new alerts, each opening its alert. |

## 3.5 Sentinel Flows

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-22 | A user with *flows: initiate_flow* shall be able to start an Autonomous Sentinel Flow with: name (up to 255 characters), optional description, news categories and/or news keywords (at least one), platforms (X and Instagram until FR-85; default both), country (default "ng"), maximum news articles (1 to 500, default 50), maximum posts per keyword (1 to 500, default 100) and the enrichment option (FR-91). The system shall create a listening session and its flow execution, one to one, queue the flow for the worker and return it. The console's start dialog shall offer eight news categories (Politics, Economy, Security, Social, Technology, Sports, Entertainment, Other) and use the defaults for the other settings. |
| FR-23 | An Autonomous flow shall run these steps in order, each only after the steps it depends on have completed: news ingestion; signal discovery; social listening; sentiment, emotion and content flags; narrative analysis; enrichment (optional). News ingestion shall fetch articles per category and per keyword for the country, de-duplicate them by the provider's article ID and store new ones with the session. Each of the eight categories of FR-22 shall filter the news (economy, security and social were silently ignored before 2 December 2026); older stored category values are mapped to them; the country is lower-case ISO alpha-2, empty meaning "ng" (CL-48). An article without full text shall be analysed from its description (CL-49). Where news content is shown or reported, the console and reports shall show the attribution that BeeSoft's news licence requires (C-08 P3): "News: BeeSoft Social API" (CL-47; BeeSoft holds the licence and is to confirm that its plan permits this wording). (Console: on the Dashboard's news card since 22 November 2026, with this wording since 2 December 2026, not yet deployed. Planned: PDF reports that list news articles; A-05 F-07.) |
| FR-24 | Signal discovery shall send up to 20 of the session's articles (title and up to 500 characters of text each) to the AI provider and create up to 10 keyword signals and 10 hashtag signals (source "AI discovered"). It shall drop malformed terms: a hashtag is one word of 2 to 40 Latin letters (accents allowed), digits or underscores; a keyword has at most 60 characters and 8 words. If the AI call fails it shall create up to 10 signals from words in news titles (source "news extracted") and record the failure. |
| FR-25 | A user with *flows: initiate_flow* shall be able to start a Directed Sentinel Flow with a name, optional description, keywords and/or hashtags (at least one), platforms and maximum posts per keyword. Its steps shall be: social listening; sentiment, emotion and content flags; narrative analysis; enrichment (optional). Each keyword and hashtag shall become a signal (source "manual"). |
| FR-26 | Social listening shall search every signal on every selected platform, de-duplicate posts by post ID and platform within the session, skip posts without an ID and posts by suppressed authors (FR-94), store each post with its signal, check each stored post against the active keyword watchlists (FR-49) and mark the searched signals "processed". Posts by suppressed authors shall not reach any later step of the run either, so their text never reaches the AI provider (built on 22 November 2026; A-05 F-04, closed). |
| FR-27 | The sentiment step shall analyse up to 50 posts per signal and up to 500 posts per session (NFR-06), in requests of 10 posts. For each signal it shall store the sentiment (shares of positive, neutral and negative posts, and confidence), the dominant emotion (anger, joy, sadness, surprise) with average probabilities and sample posts, and the post count; for the session, roll-ups weighted by post count. AI content flags shall be raised as in FR-48. |
| FR-28 | The narrative step shall send up to 20 articles (500 characters each) and up to 50 posts to the AI provider and store the dominant narratives, themes with prevalence and evidence, entities with type and mention count, and a summary. A failure shall be recorded and the flow shall continue. |
| FR-29 | For each flow the system shall provide its status (pending, running, completed, failed, cancelled), current step, completed steps with times, progress percentage, duration, and error step and message; and the data collected so far: articles (up to 100), signals with their posts (up to 50 each), posts without a signal (up to 50), analysis results and enrichment results (up to 50). |
| FR-30 | A user with *flows: cancel_flow* shall be able to terminate a pending or running flow, with a reason (default "Terminated by user"). The system shall remove the queued task, stop the flow before its next step, mark it cancelled and record the reason; a flow already completed, failed or cancelled shall be refused. The console shall offer this from Session detail ("Terminate", with confirmation) and from Flow Control. (Planned: "Stop Flow" on Flow Control today only stops the console's display of the flow; the flow keeps running.) |
| FR-31 | A failure of the BeeSoft Social API, or of a provider behind it, for one category, keyword or platform shall be recorded and the step shall continue with the others; a failure of a required step shall mark the flow failed with the step and message; a failure of an optional step shall not fail the flow. Stored errors shall name the BeeSoft Social API in fixed, neutral wording, never a provider (since 2 December 2026; CL-42). Session detail shall show the failed step and the message (Planned). |
| FR-32 | A flow execution shall start only from status "pending", so a repeated task never runs a flow twice. A flow left "running" after a worker restart or past the worker timeout (3,600 seconds) shall be marked failed automatically, with the reason. (Planned: the automatic marking. Today ITD terminates such a flow, or runs the stale-flow clean-up, which marks every flow running longer than a given time as failed with the step it was on; D-07 R-10. A flow that fails with an unexpected error outside a step is already marked failed by the runner. The clean-up and the runner's error path have worked correctly since 22 November 2026: known defect KD-08, C-01, closed.) |

## 3.6 Schedules

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-33 | A user with *flows: schedule_flow* shall be able to create a schedule: name, optional description, flow type, flow configuration (checked as in FR-22 or FR-25; platforms, country, limits and the enrichment option selectable), frequency (daily, weekly, monthly), time of day in UTC (default 06:00), day of week (Monday to Sunday, for weekly), day of month (1 to 28, for monthly), overlap policy ("Skip if running", the default, or "Queue anyway") and active or paused. The system shall compute the next run. |
| FR-34 | A user with *flows: schedule_flow* shall be able to edit a schedule (a cadence change recomputes the next run); a user with *flows: cancel_schedule* shall be able to delete one after confirmation. Past runs stay in history. |
| FR-35 | A user with *flows: cancel_schedule* shall be able to pause an active schedule, and a user with *flows: schedule_flow* to resume a paused one; pausing a paused schedule or resuming an active one shall be refused. |
| FR-36 | A user with *flows: schedule_flow* shall be able to run a schedule now, independent of its cadence; the console shall show whether the run was queued (with its execution ID), skipped (with the reason) or failed. |
| FR-37 | At each fire the system shall skip the run when the schedule is paused, when its previous run is still pending or running under "Skip if running", or when its configuration is invalid, and record why; otherwise it shall start a flow named after the schedule with the date and time (UTC), attributed to the schedule's creator, record the last run and update the next run. Fires missed while the worker was down shall be skipped, not replayed. |
| FR-38 | Users with *flows: view* shall be able to list schedules (filter by flow type, cadence and status; search by name), see a schedule's cadence, configuration and metadata, and page through its runs, 20 a page. (Planned: a run in the history opens its own session; FR-02 paging of the list.) |

## 3.7 Sessions, posts and news

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-39 | Users with *listening: view* shall be able to list listening sessions, newest first, filtered by status and flow type, and open each. Below Administrator a user sees only the sessions they started (including runs of their own schedules). Viewers and Analysts cannot start flows, so they normally see no sessions, cannot open session summaries and cannot generate session reports (FR-61); which sessions each role sees is a NITDA decision (Product Owner with the DPO; A-04, A-05 F-03). |
| FR-40 | Session detail shall show the session's information (flow type, status, created by, created, started, completed, updated), content counts, the duration from start to completion, and the emotion summary. (Planned: the duration is today counted from the start to the present; the sentiment, narratives, themes and entities, alerts by status, severity band and type, and top posts, which `GET /api/v1/dashboard/session/{id}/` already returns, are not yet shown.) |
| FR-41 | Users shall be able to browse a session's articles and posts in Session detail, with links to their sources. (Back end built: the session endpoints return the first 100 of each and the lists of FR-42 page through all. Console: Planned.) |
| FR-42 | The posts list shall filter by platform, author (contains), text, date range, session and signal and page through results; the system shall also provide the posts of the last 24 hours (up to 100) and the most engaged posts over 1 to 90 days (up to 100). The news list shall filter by source, category, text, date range and session; the system shall also provide the articles of the last 24 hours (up to 50) and the lists of sources and categories. |
| FR-43 | A user with *reporting: export* shall be able to export a session as CSV (posts, articles or signals) or JSON (everything); below Administrator, only their own sessions. Spreadsheet formula cells shall be neutralised, and each export recorded in the audit trail. (Console: Planned.) |

## 3.8 Signals

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-44 | Users with *signals: view* shall be able to list and search signals, filter them by sentiment, emotion and platform, and see totals by sentiment and the average relevance. Back-end filters: status, source, keyword or hashtag text, session, minimum relevance. (Planned: the platform filter uses each signal's real platforms, as every signal is shown on both today; "Clear filters" also clears the emotion filter; the card's "Engagement" figure comes from the posts' engagement, where today it is the relevance score multiplied by 100 twice; search and paging run on the server, FR-02.) |
| FR-45 | Signal detail shall show the keyword, hashtags, source, first detected, total mentions, relevance, the sentiment breakdown with sample positive and negative posts, the emotion breakdown, the top posts with links to the platform, and related signals (same session, similar keyword or same hashtag; up to 10, with the reason). (Planned: likes, shares, comments and platforms taken from the stored posts; today they are estimated or fixed.) |
| FR-46 | A user with *signals: archive* shall be able to archive a signal, and one with *signals: activate* to make it active again. (Back end built; console Planned.) |
| FR-47 | A user with *signals: enrich* shall be able to request enrichment of a signal's posts only while author enrichment is switched on (FR-91); while it is off the request shall be refused without any call to the scraping provider. The console shall offer the action only when it is allowed and show its result or error. (Server: built on 22 November 2026; while the switch is off the API refuses the request with HTTP 409, and a task queued earlier does nothing; A-05 F-01, closed. Console: Planned; the "Enrich Signal" button is shown whatever the switch, and its failure is silent, FR-04.) |

## 3.9 Alerts and watchlists

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-48 | For each analysed post the AI provider shall return probabilities for hate speech, harassment and incitement; each probability of 0.5 or more shall become a content flag (source "AI") on that post, with the probability as its confidence and the model's short reason (up to 500 characters). |
| FR-49 | Every stored post shall be checked against each active keyword watchlist (case-insensitive substrings and regular expressions); a match shall become a content flag (source "keyword") of the watchlist's flag type, with the matched terms and confidence 1.0. A watchlist entry written as "@handle" shall also match the post's author (since 2 December 2026; CL-45). |
| FR-50 | Each flag shall get a severity from 0 to 100. AI flags: a base (incitement 80, hate speech 65, harassment 55) × (0.5 + 0.5 × confidence). Keyword flags: the watchlist's base severity (default 50). Both: plus 1 point per 100 engagements (at most 20) and 5 points for each other flag type on the same post (at most 15); at most 100. Bands: low 0 to 39, medium 40 to 59, high 60 to 79, critical 80 to 100. |
| FR-51 | Flags shall be grouped into one alert per signal, flag type and day (UTC). The alert's severity shall be the highest of its flags, with a count of flags. |
| FR-52 | Users with *alerts: view* shall see an alert queue sorted by severity, then date, with counts per severity band; filters by status, flag type, minimum severity (40, 60, 80) and date; and search by signal or session. (Planned: paging beyond the first page, FR-02; a date-range filter, as "Past 7 days" selects a single day today.) |
| FR-53 | Alert detail shall show the severity and band, flag type, status, signal, session and day, flag counts by source, the last band emailed, the triage log (acknowledged by and when, resolved by and when, resolution note) and the flags (the first 10, then all, 20 a page) with severity, source, confidence, post excerpt, author, platform and matched terms. |
| FR-54 | A user with *alerts: acknowledge_alert*, *resolve_alert* or *dismiss_alert* shall be able to acknowledge a new alert, resolve an alert with an optional note (unless already resolved) or dismiss it (unless already dismissed; after confirmation). The system shall record who acted and when. A resolved or dismissed alert cannot be reopened. |
| FR-55 | A user with *alerts: manage_watchlist* shall be able to create, edit, activate, deactivate and delete keyword watchlists: unique name, description, keywords and/or regular expressions (at least one; each expression checked by the server), flag type, base severity 0 to 100, notification email addresses (checked) and active flag. (Planned: the console checks expressions by the server's rules, as its example expression uses a form the browser rejects; fields emptied in an edit are saved as empty.) |
| FR-56 | When an alert's severity is 40 or more and its band is higher than the last band emailed, the system shall send one email to the watchlist's recipients (keyword alerts whose watchlists name recipients) or else to the platform's list (`ALERT_NOTIFICATION_EMAILS`), stating severity and band, flag type, day, flag count, the signal keyword or session name and the alert ID, and no post text and no author. |

## 3.10 Analytics

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-57 | The Analytics page shall show posts analysed, the average sentiment score, active keywords, the sentiment trend (24 hours and 7 days), platform distribution, top keywords and the overall sentiment distribution, from the analytics endpoints. |
| FR-58 | Users shall be able to choose the period of each analytic: 1 to 90 days for keywords, platforms, engagement, authors and timeline; 1 to 365 days for sentiment trends. (Back end built; console Planned. The top-bar time-range selector shall apply to the pages or be removed, Planned.) |
| FR-59 | The system shall provide engagement metrics (posts, likes, shares, comments, average per post, by day), top authors by engagement (up to 100) and the content timeline (by hour or day). (Back end built; console display Planned; the display of top authors, which identifies people, is subject to the DPIA, D-06, and A-05 F-03.) |

## 3.11 Reports

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-60 | The system shall offer four report templates: Session Summary (needs a session), Signal Analysis (a signal), Sentiment Report (a session) and Trend Report (1 to 365 days, default 7), each in PDF, CSV or JSON. |
| FR-61 | A user with *reporting: generate_report* shall be able to generate a report from a template, with an optional name; below Administrator only for their own sessions (FR-39). |
| FR-62 | A user with *reporting: download* shall be able to download a completed report as a file named after it; each download shall be recorded in the audit trail; a failed download shall be reported to the user (Planned). |
| FR-63 | Users with *reporting: view* shall be able to list reports, 10 a page, filtered by status and template; below Administrator only their own. (Planned: the status of a report being generated refreshes without reloading the page; FR-02.) |
| FR-64 | Report text shall be escaped in PDFs (no markup injection), and spreadsheet formula cells (starting with =, +, - or @) neutralised in CSV files. |

## 3.12 Deep Trace

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-65 | (Recommended by BeeSoft; decision: BeeSoft and the Product Owner.) Until FR-66 to FR-68 are released, the Deep Trace pages shall be marked "Preview: sample data", use fictitious records only (no real person, and no risk or threat level for anyone), and offer no control that appears to work but does not; they shall request no collected data. BeeSoft recommends the change before further demonstrations. Today the pages request no collected data, but they carry no preview label, their sample records name real public figures with illustrative threat levels, their avatars load from DiceBear in the viewer's browser, and several controls, such as the "Add Target" form, do nothing; the Phase I page is kept as it is until the decision (A-05 F-02). |
| FR-66 | (Phase II, after the DPIA and design approval) For a session or signal the system shall build an author network from the collected public posts: authors as nodes; mentions, replies, reposts and quotes between them as links, weighted by count; filters by platform and period; each author linked to their posts. |
| FR-67 | (Phase II, after the DPIA) With author enrichment switched on (FR-91), the system shall add author indicators through the scraping provider interface: follower and following counts, verification and an influence score from 0 to 1 (from follower count, follower-to-following ratio and verification). |
| FR-68 | (Phase II, after the DPIA) With author enrichment switched on, the system shall retrieve the conversation threads of posts with at least 5 replies (replies and participants) for display in Deep Trace. X threads need a new provider route first (Section 2.5). |
| FR-69 | Deep Trace data shall be deleted with its session under the retention period (FR-92) and by author erasure (FR-93); every enrichment request shall be recorded in the audit trail; viewing shall need *enrichment: view* and starting enrichment *enrichment: enrich*; no score or label about a person shall be presented as a risk or threat assessment unless the DPIA approves it. (Retention, erasure of profile enrichment and audit: built. Gating in the console and the rule on labels: Planned with FR-65 to FR-68.) |

## 3.13 Users and roles

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-70 | An Administrator shall be able to list user accounts (search; filter by active status) and view each (email address, names, role level, joined, last sign-in, two-step status). Other roles shall be refused. |
| FR-71 | An Administrator shall be able to create a user with an email address (unique), first and last name, a password and its confirmation meeting the policy (FR-14), and a role (Viewer, Analyst, Operator or Administrator). (The console states and checks the 12-character minimum and no longer promises an email, since 22 November 2026. Planned: it loads the roles from the server, where it falls back to a fixed list today; it reports a failed role assignment.) |
| FR-72 | An Administrator shall be able to edit a user's email address, names and active status, and delete a user; an Administrator shall not be able to deactivate their own account. (Planned: the console's edit form opens for Administrators only; a delete action in the console.) |
| FR-73 | An Administrator shall be able to assign a role to a user, make one of a user's roles primary and revoke a role; revoking the last active Administrator role shall be refused. |
| FR-74 | An Administrator shall be able to reset another user's two-step sign-in (remove the authenticator and the recovery codes) after confirmation; the user enrols again at the next sign-in if the role requires it; the reset shall be recorded in the audit trail. |
| FR-75 | (Planned) An Administrator shall be able to set a temporary password for a user who has lost theirs; the user shall have to change it at the next sign-in; the action shall be recorded in the audit trail. Today ITD runs a server command. |
| FR-76 | The server shall check every request against the role's module and action permissions and the role level, and refuse others with HTTP 403, recorded in the audit trail as "denied". The access token shall carry the role, the level and the permissions, for the console's use. |
| FR-77 | An Administrator shall be able to see the roles and each role's permissions. |

## 3.14 Audit trail

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-78 | The system shall record in the audit trail every sign-in step, every change (POST, PUT, PATCH, DELETE) and every download or export, with actor and email address, action, outcome (success, failure, denied), method, path, status code, target type and ID, the client IP address (as seen by the front door), user agent and details. Plain reads shall not be recorded. |
| FR-79 | An Administrator shall be able to read the audit trail, newest first, 50 events a page (the API allows up to 200), filtered by user email, action, outcome, target and date range (UTC). Other roles shall be refused; the console shows them "Administrators only" and requests nothing. |
| FR-80 | An Administrator shall be able to export the filtered audit trail as CSV (up to 100,000 events) with formula cells neutralised; the export shall itself be recorded. |
| FR-81 | The application shall never change or delete audit events except by the retention purge. On PostgreSQL a trigger shall refuse UPDATE (except setting the actor to NULL when a user is deleted, every other column unchanged), DELETE of events younger than 365 days, and TRUNCATE. Events shall be kept for `AUDIT_RETENTION_DAYS` (400; never below 366) and purged daily at 02:30 UTC. |
| FR-82 | Every 10 minutes the system shall seal the audit events not yet sealed (those older than one minute) into a hash chain: a SHA-256 digest of the events, chained to the previous seal; seals shall be append-only (PostgreSQL trigger). `python manage.py verify_audit_chain` shall recompute every seal, report any event changed, removed or inserted after sealing (events removed by the retention purge are reported as purged, not as tampering), end with an error status when the chain is broken, and print the latest seal hash, which ITD records outside the platform (monthly operations report, D-12). |

## 3.15 System

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-83 | The System page shall be shown to Administrators only and display live service status (database, cache, task queue and workers, and one entry for the BeeSoft Social API, `beesoft_social_api`: unconfigured, unhealthy, unavailable, healthy or degraded, with each capability's state and the service's version, from one request that calls no provider; since 2 December 2026) and resource metrics (CPU, memory, storage, database size and connections) from the system API. (Back end built, Administrators only. Console Planned: today the page shows fixed illustrative values to every role.) |
| FR-84 | The system shall answer unauthenticated health checks at `/health/` (liveness of the API process only, for the container health check) and at `/api/v1/system/health/` (with a database check; HTTP 503 when the database is unhealthy), the endpoint for availability probes (NFR-15). |

## 3.16 Platforms (Phase II)

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-85 | (Planned) The platform list shall include Facebook, YouTube and TikTok wherever platforms appear: stored posts, flow and schedule configuration, filters, analytics, alerts, reports and the console. The social provider interface shall take a request for any supported platform, so that adding a platform does not change the flow steps. |
| FR-86 | (Planned, after the B-04 confirmation) The system shall collect public Facebook posts that match the signals through the access route confirmed in writing in B-04, with post ID, text, author (page or account) identifier and name, time, URL and engagement counts. |
| FR-87 | (Planned, after the B-04 confirmation) The system shall collect public YouTube videos that match the signals (title, description, channel, time, URL, view, like and comment counts) through the YouTube Data API v3 within its quota (NFR-25); public comments only if B-04 and the DPIA allow. |
| FR-88 | (Planned, after the B-04 confirmation) The system shall collect public TikTok videos that match the signals (video ID, description, author identifier and name, time, URL, view, like, comment and share counts) through the access route open to NITDA confirmed in writing in B-04. |
| FR-89 | The system shall collect public X and Instagram posts through the access route confirmed in B-04 (today the social capability of the BeeSoft Social API, served by the social data provider, C-08 P2). A change of the provider behind that capability shall need no change in Sentinel (BeeSoft notifies it in advance, C-08 §6.1). A new route shall be added as a capability of the BeeSoft Social API first (its contract), then in Sentinel's client and services, without changes to the flow steps. |
| FR-90 | (Planned) An Administrator, or ITD by configuration, shall be able to switch a platform off when its access is withdrawn; flows and schedules shall then skip it, record a notice and continue with the other platforms, and the console shall show the platform as unavailable. |

## 3.17 Data protection

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-91 | Author enrichment (profiles, follower counts, threads) shall run only while `ENRICHMENT_ENABLED` is on; it is off by default until the DPO approves it in the DPIA. While it is off, no path (the flow step or the signal action, FR-47) shall call the scraping provider, and a flow's "enable enrichment" option shall have no effect. In addition, the BeeSoft Social API refuses scraping for every client (switched off in the service and granted to no client key), so no client key can reach the enrichment provider (C-08 P4) until the DPIA approves enrichment. |
| FR-92 | When `DATA_RETENTION_DAYS` is set (0 keeps everything until the DPO sets the period), a daily purge at 03:00 UTC shall delete the listening sessions older than the period that are not pending or running, with everything collected in them (articles, posts and their flags, signals, analysis and enrichment results, the flow record), and the stored reports and alerts of the same age. `purge_collected_data --dry-run` shall report what would be deleted. Each purge shall be recorded in the audit trail. |
| FR-93 | On the DPO's instruction, ITD shall be able to erase what is stored about one author (`erase_author`): their posts and the flags on them, profile enrichment about them and stored reports that name them, after a dry run; the erasure shall be recorded in the audit trail with the request reference and the requester. (Planned: erasure also covers excerpts kept in signal summaries and narrative results, and thread enrichment naming the author; A-05 F-05.) |
| FR-94 | An erased or objecting author can be added to the suppression list (`--suppress`, with a reason); social listening shall never store their posts again. |
| FR-95 | AI requests shall carry only what the analysis needs: for posts, the post number, platform and text, never the author's handle; for news, the title and up to 500 characters of text. A leading line naming the author, in the form the social data provider (C-08 P2) adds ("@author on X", or Instagram), shall be dropped from the text before any AI request; the BeeSoft Social API removes it from new posts, and Sentinel drops such a line before any AI request, which also covers posts stored earlier, whose stored text keeps it (since 2 December 2026; CL-45). **Correction:** until then the handle reached the AI provider inside the text of posts that began with that line; staging runs that earlier release until the integration release is deployed. Alert emails shall carry no post text and no author. |
| FR-96 | New posts and articles shall store as raw data only the service name and the request ID (`{"service": "beesoft-social-api", "request_id": ...}`), not the provider's full record (since 2 December 2026; CL-45; A-05 F-06). Records stored earlier keep the provider's full record (which can include follower counts and an Instagram location tag) until `manage.py scrub_integration_history` is applied (dry run by default; `--apply` only on request, after a backup; not applied anywhere). (NITDA decision) Whether and when to apply it: DPO (A-09, D-06). |

## 3.18 AI

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-97 | AI answers shall be structured JSON checked against schemas. Sentiment results shall be paired with their posts by post number, never by list position; a post the model skipped shall get no result and shift nothing. |
| FR-98 | Each AI content flag shall show its confidence in the console (built) and the model's short reason (Planned; stored today). |
| FR-99 | AI sentiment shall be used only in aggregates (per signal, session or period); it shall not be presented as a judgement on one post or one person, and comparisons between parties or groups shall not rest on AI sentiment alone. Sample posts may illustrate an aggregate. Every alert shall be reviewed by a person (acknowledge, resolve or dismiss); no AI output shall start an action against a post, an account or a person. |
| FR-100 | The system shall include an evaluation harness (`python manage.py evaluate_ai`) that measures sentiment accuracy, content flags on benign posts, fairness across groups, signal-discovery output quality, repeatability and drift on fixed evaluation sets, and writes the results and a report against the targets of NFR-42 to NFR-47. Since 2 December 2026 it runs through the BeeSoft Social API and evaluates a model alias (`--model <alias>` for a candidate); the report names the service, the alias and the build. |
| FR-101 | The AI model shall be chosen by settings, without a code change, and named only by an immutable alias of the BeeSoft Social API (`bsa-ai-1`, the default for every task and client; `bsa-ai-2`, a candidate; B-05 maps aliases to models). First match wins: `evaluate_ai --model <alias>`; `SENTINEL_AI_<TASK>_MODEL` (`SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL`, `SENTINEL_AI_NARRATIVE_MODEL`); `SENTINEL_AI_MODEL`; with none set no model is sent and the service uses the client's default. An alias never points to another model; an unknown alias is refused. Each AI result shall record its provenance, `raw_result["ai"] = {"service": "beesoft-social-api", "task", "model": <alias>, "build"}` (plus `"models"` when more than one model answered one step); the build changes when the provider serves another version under the same alias. |
| FR-102 | Any change of model, of alias (in Sentinel, or of the client's default in the BeeSoft Social API) or of prompt shall be evaluated with `python manage.py evaluate_ai` before it reaches production; the results shall be compared with the targets (NFR-42 to NFR-47) and with the previous run (drift), recorded in the evidence folder and in B-05, notified in advance (C-08 §6.1) and logged as a change (C-02). |

## 3.19 Operations

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| FR-103 | The deploy kit shall install and update the platform on NITDA's VM with one command (`bash deploy/deploy.sh production`): build while the running version serves; migrate, and stop without change if migration fails; restart; wait until every service is healthy; keep the previous code; and roll back by redeploying an earlier bundle (migrations are not reversed). |
| FR-104 | The backup service shall dump the database nightly at 01:30 UTC, and at start-up when the newest dump is older than a day; check each dump; encrypt it to an age key held offline (in production from the first dump: the custodian's public key is given at installation); keep 14 days; and turn unhealthy when the newest dump is older than 26 hours. `bash deploy/dc.sh restore-test` shall restore the newest dump into a scratch database, show the row counts of the key tables in the live and the restored database for the operator to compare, and fail if a table is missing. |
| FR-105 | Every release shall produce a CycloneDX SBOM for each image, kept with the release evidence (C-04). |
| FR-106 | Every service shall have a container health check and restart automatically; logs shall go to standard output and be capped at 20 MB × 10 files per container. |

\newpage

# 4. External interface requirements

## 4.1 User interface

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| IR-01 | The web console shall provide: Sign-in; Dashboard; Flows (Flow Control); Schedules and schedule detail; Sessions and session detail; Signals and signal detail; Alerts, alert detail and Watchlists; Deep Trace; Analytics; Reports; Users and user detail; Audit Log; System; Account & security (from the profile menu). The menu order is Dashboard, Flows, Schedules, Sessions, Signals, Alerts (with the new-alert count), Deep Trace, Analytics, Reports, then Users, Audit Log and System, filtered by FR-01. |
| IR-02 | The console shall use only the REST API, on the same origin as the console, with JSON; requests time out after 12 seconds (60 seconds for flow progress, 120 seconds for the audit export); the server's error messages shall reach the user (FR-04). Accessibility, browsers and language: NFR-49 to NFR-51. |

## 4.2 REST API

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| IR-03 | The API shall be REST with JSON under `/api/v1/` (JSON only in production; no browsable API). Its OpenAPI 3.1 description, `docs/openapi.yaml`, shall describe every implemented path. (Built on 22 November 2026 and updated on 2 December 2026 with the eight neutral news categories and the `beesoft_social_api` status entry: 94 paths, including the six two-step sign-in paths under `/api/v1/auth/mfa/`, sign-out, the three audit paths under `/api/v1/audit/events/`, the two-step reset `/api/v1/users/{id}/reset_mfa/` and the posts by-session and by-signal paths; servers: NITDA's production, with the host name as a variable, and BeeSoft's staging; the limits of NFR-24. Every list honours the `page_size` parameter it lists, up to 100 (the audit trail: up to 200; CL-33, FR-02).) |
| IR-04 | Authentication shall use `Authorization: Bearer <access token>`. `POST /api/v1/auth/token/` shall return either the tokens or a second-step challenge (`mfa_required` or `mfa_setup_required`, with `mfa_token`); `POST /api/v1/auth/mfa/verify/`, `/setup/` and `/setup/confirm/` complete the second step; `/status/`, `/recovery-codes/` and `/disable/` serve a signed-in user; `POST /api/v1/auth/token/refresh/` renews tokens; `POST /api/v1/auth/logout/` blacklists the refresh token (FR-12). Token claims: email, staff flag, two-step status, role, role level, permissions. |
| IR-05 | Lists shall use page-number paging (FR-02) and take filters, search and ordering as query parameters; answers shall use HTTP status codes (200 and 201; 400 with field errors; 401; 403; 404; 429; 500); downloads shall be attachments with a file name; times shall be ISO 8601 in UTC. Non-numeric `days` or `limit` parameters shall be refused with 400, not answered with a server error (implemented on 22 November 2026, CL-37: `common/params.py`, `common/api_errors.py` and `common/middleware.py`; tests in `common/tests/test_params.py`; A-05 F-11). |
| IR-06 | Health: `GET /health/` and `GET /api/v1/system/health/` without authentication (FR-84). |

## 4.3 Provider interfaces

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| IR-07 | News, social data, AI analysis and scraping shall be reached only through the BeeSoft Social API client (`integrations/client.py`, `SocialApiClient`). The services in `integrations/services/` and `integrations/ai/` implement the interfaces in `integrations/base/` over that client, and code shall obtain them from the registry (`integrations/registry.py`, `ProviderRegistry`). Sentinel shall call no provider directly and include no provider library. A new or changed capability starts in the BeeSoft Social API's contract (its `docs/openapi.json` and examples, copied into `integrations/tests/contract/`, where a test flags drift), then in the client and services here. Email is the exception (IR-09). |
| IR-08 | The four interfaces shall keep these contracts (Phase II extends the social one, FR-85): |

| Interface | Operations | Returns | Served by (BeeSoft Social API) |
|:---------------------------------|:------------------------------------------------|:------------------------------------------|:----------------|
| `NewsProviderInterface` | `fetch_latest(country, category, keywords, page_size)`; `fetch_by_query(query, page_size, country, category)` | Articles: ID, title, description, content, source, URL, time, category, keywords, image URL, raw data (service name and request ID) | `POST /v1/news/latest` and `/v1/news/search`; up to 100 articles per request (the service pages the news provider, C-08 P3, 10 articles at a time, up to the requested limit) |
| `SocialListeningProviderInterface` | `search_twitter(keyword, sort_by, page, page_size)`; `search_instagram(...)`; Phase II: one search for any supported platform | Posts: ID, platform, text, author ID, handle and display name, time, URL, engagement counts, hashtags, mentions, raw data (service name and request ID) | `POST /v1/social/search`; 1 to 10 pages per call, the service setting the page size (social data provider, C-08 P2; one upstream request per call, no retry) |
| `AIAnalysisProviderInterface` | `discover_signals(articles, max_keywords=20, max_hashtags=10)`; `analyze_sentiment(posts)`; `analyze_narrative(posts, context)` | Keywords, hashtags, topics with relevance; per post: sentiment, confidence, reason, aspects, emotions, flag probabilities, post number; narratives, themes, entities, summary; the alias and build that answered (FR-101) | `POST /v1/ai/generate`: one structured generation per request, by alias, with Sentinel's prompt and response schema (AI provider, C-08 P1) |
| `ScrapingProviderInterface` | `scrape_profile(platform, username)`; `scrape_thread(platform, post_url)` | Profile counts, verification; thread replies and participants | `POST /v1/scraping/profile` and `/v1/scraping/thread` (enrichment provider, C-08 P4); refused for every client; used only while enrichment is on (FR-91) |

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| IR-09 | Alert email shall be sent through the Django email interface: delivered by django-anymail to Resend where `EMAIL_BACKEND` selects it, or printed to the console in development. Production uses NITDA's own Resend account or NITDA's mail service (NFR-27). |
| IR-10 | Communications: browsers shall reach the platform only over HTTPS at the front door (ports 80 and 443; port 80 only redirects); no other container publishes a port; the platform shall call the BeeSoft Social API (production: `https://social-api.beesoft.com.ng`, through ITD's outbound rule) and the email API over HTTPS. On staging only, an optional fallback calls the service over plain HTTP on the host's Docker network, which never leaves the host. |
| IR-11 | The BeeSoft Social API client shall: send POST JSON requests to `BEESOFT_SOCIAL_API_URL` (production settings refuse any address but `https://`, except localhost or a Docker network alias) with the environment's client key (`BEESOFT_SOCIAL_API_KEY`) as a bearer token and an `X-Request-ID`; wait for each answer the service's time budget plus 30 s (news and social 75 s, `BEESOFT_SOCIAL_API_TIMEOUT`; AI 330 s; scraping 210 s); retry, after 5 s and then 10 s, only failures that never reached the service (connection errors, and HTTP 502, 503 or 504 without the service's error envelope) and the service's own short refusals, given before it calls any provider (503 `upstream_unavailable`/`busy` and 429 `rate_limited`/`client_quota` with a `Retry-After` of 30 s or less, waiting at least that long; never `daily_quota` or `upstream_rate_limited`); map the service's error envelope (its code, then the HTTP status) to errors with fixed, neutral messages that never name a provider or repeat the service's own text (that goes only to the log); and never log request or response bodies or the key. (Implemented 2 December 2026; CL-42, CL-49.) |

\newpage

# 5. Data requirements

A-09 (Data Inventory, Classification and DPIA Screening) is the authority for data sources, fields, volumes,
classification and retention. This section states the requirements the software keeps.

| ID | Requirement |
|:------|:---------------------------------------------------------------------------------------------------------|
| DR-01 | The data the platform collects, derives and keeps shall be the data listed in A-09: public posts and their authors' handles and display names; news articles; AI-derived results; enrichment results (only when FR-91 allows); staff accounts, two-step devices and recovery-code hashes; the audit trail. The classification proposed in A-09 is a DPO decision. |
| DR-02 | The platform shall keep collected, derived and account data only in the PostgreSQL database (tables listed in A-09 and B-01) and its encrypted backups (FR-104); container logs (FR-106) hold operational messages for a short time. Reports are stored as content in the database and rendered as files when downloaded. The BeeSoft Social API, through which news, posts and AI answers pass, stores none of them (C-08 P0). |
| DR-03 | Most domain records shall have UUID identifiers and creation and update times; all times shall be stored in UTC. |
| DR-04 | Articles shall be unique by the provider's article ID; posts shall be unique by post ID, platform and session. The social data provider (C-08 P2) gives no stable post or author identifier (the post URL serves as the post ID; the author ID is empty when the provider gives none), so erasure and suppression rely on the handle (A-05 F-10). |
| DR-05 | Input shall be checked before it is stored: field lengths (for example name up to 255 characters, keywords and hashtags up to 255), numeric ranges (FR-22, FR-33), regular expressions and email addresses (FR-55), required parameters per report template (FR-60); malformed AI terms shall be dropped (FR-24). |
| DR-06 | Since 2 December 2026 new posts and articles keep as raw data only the service name and the request ID; records stored earlier keep the provider's full record until the clean-up is applied (FR-96; NITDA decision). |
| DR-07 | Retention: collected data per NFR-38 (DPO decision), audit events per NFR-39, backups, logs and tokens per NFR-40. Data-subject rights: FR-93 and FR-94. |

\newpage

# 6. Non-functional requirements

All numbers in this section are **proposed targets** for the Product Owner's agreement (Section 9), except where the
text says "implemented". Each has a justification and a verification method (Section 8).

## 6.1 Capacity and volumes

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-01 | **Sustained ingestion: 100,000 posts a day**, averaged over a month, across all platforms, each stored post checked against the watchlists. That is about 70 posts a minute. | X's pay-per-use API is capped at 3,000,000 post reads per monthly billing cycle, about 100,000 a day; more needs an Enterprise plan (X pricing page, read 22 November 2026). The figure sizes the database, the worker and the provider budgets (B-02, A-06). To be measured with provider stubs at the target rate on the production-like VM (D-03, section 8). |
| NFR-02 | **Peak ingestion: 300,000 posts on one day** (for example a national event), with no stored post lost; flows may take longer; NFR-07 to NFR-11 still met for console users. About 210 posts a minute. | Three times the sustained rate covers news-driven spikes. To be measured as NFR-01 (D-03). |
| NFR-03 | **Per-flow limits:** up to **500 posts per keyword** and platform per flow (setting 1 to 500, default 100) and up to 500 news articles per autonomous flow (setting 1 to 500, default 50); implemented as checked settings. Proposed new limit: **at most 20 keywords and hashtags per directed flow** (none today). | The limits bound each run's provider cost. 20 matches the most an autonomous flow creates (10 keywords and 10 hashtags). Today the steps stay below the settings: social listening asks the BeeSoft Social API for one page of results per keyword and platform, and news ingestion for at most 10 articles per request, one page of the news provider (A-05 G-07, F-07). Planned: social listening requests further pages (up to 10 per call) up to the setting, by M4. |
| NFR-04 | **Stored volume:** the database shall hold the collected data of the whole retention period: at 100,000 posts a day and 180 days (NFR-38), about **18 million posts**, with their flags, signals and analysis. | Arithmetic from NFR-01 and NFR-38. The storage per post is measured on a test stack seeded with `manage.py seed_load_data` (D-03) and used to size the production disk and the backups (B-02). |
| NFR-05 | **Flow concurrency** (implemented): as many flows run at once as there are worker processes (`Q_CLUSTER_WORKERS`, 2 by default in production); others wait in the queue. The production value shall be set from the D-03 measurements so that NFR-01 and NFR-02 are met. | The worker also sends alert emails and runs schedules and purges; its process count is the main capacity setting on one VM. |
| NFR-06 | **AI coverage** (NITDA decision): today the sentiment step analyses up to 50 posts per signal and 500 per session; the rest are stored and counted but not analysed. The Product Owner decides whether to keep this sampling or analyse every post. | Analysing 100,000 posts a day means about 10,000 AI requests a day (about 7 a minute) and a matching AI budget (A-06); sampling keeps cost and time bounded. |

## 6.2 Performance and concurrent users

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-07 | **Concurrent console users: 50 sustained, 100 at peak.** | The console is internal to NITDA. 50 covers the analysts, operators and managers of a national monitoring service with headroom; 100 covers briefings during a national event. |
| NFR-08 | **API response time, list and detail endpoints: 95th percentile at most 1.0 s** with 50 users. | Lists and details read indexed rows a page at a time (posts and articles are indexed by time; the sessions list counts posts and articles in the page's own query; the most-engaged posts are ranked in the database; implemented 22 November 2026). The load test (`compliance/tools/load/sentinel.js`) carries this threshold; results in D-03. |
| NFR-09 | **Dashboard and analytics aggregates: 95th percentile at most 2.0 s** with 50 users. | Aggregates count and group many rows (for example 7 days of posts), so they get twice the list target. Implemented on 22 November 2026: they are computed in the database and cached for `DASHBOARD_CACHE_SECONDS` (60 s in production), the same for every user. Same load test; results in D-03. |
| NFR-10 | **Console pages: 95th percentile at most 1.5 s** to load a page from the server with 50 users. | Measures the console server, not the browser's drawing. Same load test. |
| NFR-11 | **Errors: under 1% of requests fail**, and more than 99% of the test's checks pass, with 50 users. | Same load test. Each virtual user repeats an analyst's visit (dashboard, feeds, a page of a list, analytics) with 2 to 5 seconds of reading between pages, about 15 requests per visit, on a test stack seeded at production-like volume, never on production. |
| NFR-12 | **At the peak of 100 users:** errors under 1%; response times measured and reported, with no response-time target. | Peaks are short; the service must stay up, and slower answers are acceptable. |
| NFR-13 | **AI requests:** each sentiment request carries **10 posts** (implemented); **95% of requests answered within 60 s**. Implemented safeguards (since 2 December 2026): the BeeSoft Social API gives each AI request a budget of 300 s, its retries of a provider rate limit included, and Sentinel's client waits 330 s; Sentinel retries only a request that never reached the service, or that the service refused for a moment before calling the provider (IR-11). | 60 s is a fifth of the service's budget, so slow requests show long before they fail. On 22 November 2026 the default model (now alias `bsa-ai-1`) answered requests of 10 posts in 4.1 s (median) and 18.9 s (95th percentile) on the seed set; through the BeeSoft Social API on 2 December 2026, in 3.5 s (median) and 4.1 s (95th percentile) (`compliance/evidence/ai-eval/`). |
| NFR-14 | **Flow duration:** each flow shall end (complete, fail or be cancelled) within the worker timeout of 3,600 s (implemented; FR-32 for flows left "running"). The duration of a reference directed flow (10 keywords, 2 platforms) and a reference autonomous flow (8 categories) shall be measured and reported in D-03; the Product Owner then sets a duration target. | Durations depend mostly on the providers; they need measuring before a target is fixed. Since 2 December 2026 every call to the BeeSoft Social API is bounded (the service's budgets: news 45 s, social 35 s, AI 300 s, scraping 180 s), where the earlier direct integration could wait up to 30 minutes for a provider (CL-49). Measured locally through the service on 2 December 2026 (not reference flows): a directed flow (one keyword, X) in 16 s, an autonomous flow (category politics, X) in 225 s (C-05). |

## 6.3 Availability and reliability

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-15 | **Availability: 99.5% per calendar month**: at most 3 hours 36 minutes of unplanned unavailability in a 30-day month. Excluded, as in A-08 section 4.5: outages, degradation or changes in terms, quotas or prices of third-party services (the providers behind the BeeSoft Social API, C-08 P1 to P4; Resend; the official platform APIs); a social platform withdrawing or restricting access; NITDA's infrastructure (VM, storage, network, DNS, firewall, load balancer, TLS certificates NITDA supplies, power and backup storage); planned maintenance notified and carried out as NFR-16 sets; changes made outside change control by anyone other than BeeSoft; users' devices and internet access; force majeure. Measured as the share of minutes in which an HTTPS probe of `/api/v1/system/health/` (which checks the database; `/health/` shows only that the API process answers) and of the sign-in page through the front door succeeds, using a monitoring tool chosen by NITDA ITD. | The checklist's support terms (D-12) set 99.5%. One VM with health checks and automatic restarts can meet it; it also depends on NITDA's VM, network and power, whose outages are excluded (A-08). |
| NFR-16 | **Maintenance windows:** the window and the monthly limit of maintenance hours are set by the Product Owner and ITD (A-08 section 4.1); proposed: announced at least 5 working days ahead and held outside 08:00 to 18:00 West Africa Time (UTC+1) on working days. A normal release interrupts service only while services restart (the new version builds and migrates while the old one serves). | Keeps planned work out of working hours. |
| NFR-17 | **Provider outages:** the failure of the BeeSoft Social API or of a provider behind it shall not make the console or stored data unavailable; flows record the failure and continue where they can (FR-31). Outages of the providers behind the service are excluded from NFR-15 and reported monthly (D-12). | The providers behind the BeeSoft Social API are outside NITDA's and BeeSoft's control; the service itself is BeeSoft's. |
| NFR-18 | **Self-healing** (implemented): every container has a health check and restarts automatically; the backup service turns unhealthy when the newest backup is older than 26 hours. | Detects and recovers common faults without an operator. |
| NFR-19 | **Task reliability** (implemented): failed tasks are recorded and not redelivered; a flow never runs twice; schedules missed while the worker was down are skipped. A task whose worker was killed is redelivered after the retry period: flows refuse to run twice, and an alert email may be sent twice. | Avoids repeated work and floods after a fault. |

## 6.4 Backup and recovery

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-20 | **RPO: 24 hours.** Implemented: nightly encrypted dump at 01:30 UTC, and at start-up when the newest is older than a day; alarm at 26 hours. Option if NITDA requires it: **RPO 1 hour** with continuous, encrypted archiving of PostgreSQL's write-ahead log to NITDA's backup storage (not built; needs storage and a change to the backup service; D-12). | Much collected data can be collected again from the sources for recent days; the audit trail and changes made by users since the last dump cannot, which is what the 1-hour option protects. |
| NFR-21 | **RTO: 4 hours**, from the decision to restore until the console and API serve from the restored database on a working VM (after the loss of a VM: from the release of a new VM). The procedure is in `deploy/README.md` and D-12; `bash deploy/dc.sh restore-test` is run monthly and after any change to backups (first run passed on 22 November 2026 on test data). The restore time at production volume is measured in D-12. | Matches the P1 target of the support terms (4 hours); the restore is scripted and the database is the only stateful component. |
| NFR-22 | **Backup copies and keys:** 14 days kept on the server (implemented); production copies the backups to NITDA's backup storage; backups are encrypted to an age key held offline by NITDA's backup key custodian, from the first backup (the custodian's public key is given at installation; implemented); `FIELD_ENCRYPTION_KEY` is kept with the backup key (a database restored without it loses every two-step enrolment). | An offline key keeps a stolen backup unreadable; a copy off the VM survives the VM's loss. |
| NFR-23 | **Disaster recovery site** (NITDA decision): rebuilding needs a new VM, the code from NITDA's repository (D-08), the deploy kit and the newest backup. For data at Level 2 and above, NITDA's National Cloud Technical Guideline 2026 (effective 1 January 2027) asks for primary and secondary DR sites in Nigeria in different geopolitical zones. The secondary site, if any, and its RTO: ITD (B-02, D-12). | The platform runs on one VM with no standby. |

## 6.5 API and rate limits

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-24 | **The platform's own limits** (implemented unless marked): sign-in 10 a minute per client (sign-out shares this limit); two-step endpoints 10 a minute; other unauthenticated requests, including token refresh, 30 a minute; authenticated requests not rate-limited; request body at most 10 MB; request timeout 180 s; lists 20 items a page and `page_size` up to 100 (CL-33, FR-02), audit trail up to 200 a page and 100,000 events per export; periods: analytics 1 to 90 days, sentiment trend and trend report 1 to 365 days; per-flow limits as NFR-03. | Brute-force protection where no account is known yet. Authenticated users are named NITDA staff; B-03 and the VAPT (D-02) may recommend a per-user limit. |
| NFR-25 | **Limits respected:** the platform shall stay within the limits of its BeeSoft Social API client and of the other services it calls (table below), and handle HTTP 429 without failing the flow. The BeeSoft Social API keeps the providers behind it (C-08, P1 to P4) within their published limits, on BeeSoft's accounts; those limits and prices, as read on 22 November 2026, are recorded with their sources in the research notes. | Exceeding a limit stops collection or analysis, or costs more. |
| NFR-26 | **Per-client limits and budgets:** each client key of the BeeSoft Social API has its own rate limits per capability and daily quotas of requests and AI prompt characters (implemented in the service; table below; requests count provider pages, one for each of Sentinel's news and social calls, and prompt characters include the response schema), which bound what staging and production can use of BeeSoft's provider budgets: staging and the development client together are held to 4,500 requests and 45 million prompt characters a day, against production's 12,000 and 120 million. The budget for the service is agreed with NITDA (A-06); spending caps at the providers, where offered, are BeeSoft's as account holder; per-flow limits (NFR-03) and schedule cadences bound use; use reviewed monthly (C-01). | Pay-per-use APIs have no natural ceiling; separate limits per client keep testing from using production's share. |
| NFR-27 | **Email:** Sentinel sends one email per alert band rise. Resend allows 10 API requests a second per team; its free plan allows 100 emails a day and 3,000 a month, so production needs a paid plan in NITDA's name or NITDA's own mail service (NITDA decision). Resend stores account data in the United States (transfer basis: D-06). | Within the limit by design; the free plan's daily cap could be reached on a busy day. |

Limits (NFR-25): the BeeSoft Social API's limits per client, as configured on 2 December 2026 (BeeSoft's service
configuration; in memory, so they restart at zero with the service); the other services' limits as published on
22 November 2026 (sources in the research notes; "confirmed" means read on the provider's own page, "secondary" means
reported elsewhere and still to be confirmed). The providers behind the BeeSoft Social API are disclosed in C-08 (P1
to P4); their limits are BeeSoft's to respect as account holder (NFR-25).

| Service (use) | Limits | Price basis | Source | Sentinel's behaviour |
|:-------------------------|:----------------------------------------------|:------------------------------------|:-----------|:------------------------------------|
| BeeSoft Social API, client `sentinel-production` (news, social data, AI) | Per hour: news 240, social 1,200, AI 1,200 requests; per UTC day: 12,000 requests and 120 million AI prompt characters; above them HTTP 429 `rate_limited` | The service arrangement with BeeSoft (A-06) | BeeSoft (service configuration) | One page per keyword and platform today (NFR-03); HTTP 429 recorded, step continues with the other keywords (FR-31) |
| BeeSoft Social API, client `sentinel-staging` (news, social data, AI) | Per hour: news 120, social 600, AI 600 requests; per UTC day: 3,000 requests and 30 million AI prompt characters | As above | BeeSoft (service configuration) | As above |
| BeeSoft Social API, time and concurrency (all clients) | Time budget per request: news 45 s, social 35 s, AI 300 s (retries included), scraping 180 s, past which HTTP 504 `budget_exceeded`; at most 4 AI generations at a time across all clients; at most 16 requests in flight per client (HTTP 429 `client_quota`) and 40 for all clients together (HTTP 503 `busy`); a request body must arrive within 30 s (HTTP 408); scraping refused for every client | — | BeeSoft (service configuration) | Client timeouts 75 s, 330 s and 210 s; retries of failures that never reached the service and of the service's short refusals (IR-11); requests of 10 posts for sentiment |
| Resend (email) | 10 requests a second per team; free plan 100 emails a day | Pro from $20 a month for 50,000 emails | Confirmed | NFR-27 |
| X API, if B-04 chooses it | Pay-per-use capped at 3,000,000 post reads a month; recent search 450 requests per 15 minutes per app, up to 100 posts each | $0.005 per post read; government end users need an Enterprise plan | Confirmed | B-04 |
| YouTube Data API v3 (Phase II) | 100 `search.list` calls a day plus 10,000 units a day for other endpoints, by default; more by application | Google to confirm that the quota carries no fee (B-04) | Limits: confirmed; price: to be confirmed | FR-87 |
| Instagram Graph API, if B-04 chooses it | 30 unique hashtags per rolling 7 days per Instagram Business or Creator account; App Review needed | — | Confirmed | B-04 |
| Meta Content Library | Open to academic and not-for-profit research institutions | — | Confirmed | B-04 |
| TikTok Research API | Commercial entities not eligible; Nigeria not on the eligible list | — | Confirmed | FR-88 |

## 6.6 Security

B-03 (Security Design and Threat Model) is the authority for security; these requirements summarise what the
software shall meet.

| ID | Requirement | Justification and reference |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-28 | **Identity and access** (implemented): password policy and two-step sign-in (FR-06 to FR-16); four roles with module and action permissions checked by the server on every request (FR-76); least privilege per role (A-04 Section 3.2). | Checklist B-03 and D-05: RBAC, MFA for administrators. |
| NFR-29 | **Sessions and tokens:** access token 1 hour, refresh token 1 day, a new refresh token at each renewal with the old one blacklisted; a password change blacklists every refresh token, so every session, the current one included, ends within the hour (implemented); sign-out blacklists the refresh token on the server (implemented 22 November 2026). Planned (FR-12): an inactivity timeout (value in B-03). The console keeps its tokens in the browser's localStorage; B-03 assesses this and lists moving the refresh token to an HttpOnly cookie. | OWASP ASVS session management (B-03). |
| NFR-30 | **Audit trail** (implemented): FR-78 to FR-82; kept at least 12 months (400 days); append-only with database triggers; tamper evidence by a hash chain sealed every 10 minutes and checked by `verify_audit_chain`. | Checklist B-03 and D-05: audit logs kept at least 12 months; NITDA's Software Development Guideline (s.14) asks for tamper-evident logs. |
| NFR-31 | **Encryption in transit** (implemented): HTTPS only; HTTP redirected to HTTPS; HSTS for 1 year; secure cookies; TLS at Sentinel's edge (Let's Encrypt, NITDA's certificate files or an internal authority) or at NITDA's load balancer. | Checklist D-05. |
| NFR-32 | **Encryption at rest:** two-step secrets encrypted (Fernet: AES-128-CBC with HMAC-SHA256); passwords hashed (PBKDF2-SHA256) and recovery codes hashed (salted SHA-256); backups encrypted with age (X25519) to an offline key (implemented); the database volume on an encrypted disk of NITDA's VM (requirement on the VM, B-02). | Checklist D-05. |
| NFR-33 | **Secrets** (implemented): only in a root-only file on the server (`/opt/sentinel/state/sentinel.env`, mode 0600), generated there or sent by the deployer (the BeeSoft Social API client key and the email key); never in images, code or logs. Sentinel holds no provider key: BeeSoft holds those in the BeeSoft Social API (B-03 §5.5). | Checklist B-03. |
| NFR-34 | **Hardening and headers** (implemented): read-only container file systems and no Linux capabilities (except, by necessity, the production edge, which writes its certificates and keeps the capability to bind ports 80 and 443; the database writes only its data volume, socket folder and temporary files); `no-new-privileges` and memory and CPU limits for every container; only the front door publishes ports; `/admin` and the browsable API not served; HSTS, X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy, Cross-Origin-Opener-Policy and Cross-Origin-Resource-Policy, and a Content-Security-Policy at the gateway (scripts, styles, fonts and API calls from the site's own origin only; images also from DiceBear, for the Deep Trace preview's sample avatars; no framing, plugins or foreign form targets). | Limits the effect of a compromise; the Content-Security-Policy stops an injected script from sending the console's tokens elsewhere (B-03). |
| NFR-35 | **Secure development:** automated tests; static analysis (Bandit, Semgrep); dependency scans (pip-audit, npm audit); image scans (Grype); secrets scan (Gitleaks); dynamic scan (OWASP ZAP baseline and authenticated API scan); pinned dependencies and a frozen lock; a CycloneDX SBOM per image per release (implemented, scripted). Run at each release and for the Month 5 security audit (C-03, C-04); since 2 December 2026 the scans also cover the BeeSoft Social API's repository and image (counts in C-03). Review by pull request is **not yet in place**, and continuous integration only in part: Phase I and the changes of 22 November 2026 were made on the main branch, and the move to the BeeSoft Social API on a branch of the back end and the console and on the service's main branch, without recorded review; since 2 December 2026 the back end's CI runs its checks and tests (not the scans) on every push and pull request, and the console's and the service's repositories have no CI. Planned from Month 2: every change through a reviewed pull request, with branch protection and CI running the tests and scans (D-08). | Checklist C-03 and C-04; NIST SSDF (B-03). |
| NFR-36 | **Verification level:** the platform shall be verified against OWASP ASVS 5.0.0 at the level that matches the software class ITSA&G assigns (NITDA Testing Guideline s.15: Level 3 for Class A, Level 2 for Class B, Level 1 for Class C; B-03 targets Level 2, or Level 3 if Class A). An independent VAPT by a licensed tester agreed with ITD before go-live, with critical and high findings fixed and re-tested (D-02). | Checklist B-03 and D-02; NITDA Software Testing Guideline. |
| NFR-37 | **Incidents:** BeeSoft shall notify NITDA of any security or supply-chain incident within 24 hours (checklist rule 7), so that NITDA, as controller, can notify the NDPC of a personal-data breach within 72 hours (NDPA s.40). | Checklist and NDPA. |

## 6.7 Data retention and data protection

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-38 | **Collected data: kept 180 days** (proposal; the period is the DPO's decision, A-09 and D-06), then purged daily at 03:00 UTC (FR-92). Until the DPO sets it, `DATA_RETENTION_DAYS` is 0 and nothing is deleted. | Long enough for half-yearly trend work and quarterly reports; short enough for the NDPA's storage limitation (s.24). |
| NFR-39 | **Audit events: kept 400 days** (implemented; never below 366), purged daily at 02:30 UTC; events younger than 365 days cannot be deleted. | At least 12 months (checklist B-03, D-05), with a margin for a yearly review. |
| NFR-40 | **Other data** (implemented): database backups 14 days; container logs 20 MB × 10 files per container; access tokens 1 hour, refresh tokens 1 day. | Short-lived copies limit exposure. |
| NFR-41 | **Residency and transfers:** production data (database and backups) shall stay on NITDA's infrastructure in Nigeria (B-02). Personal data handled abroad needs a recorded transfer basis or an alternative (NITDA decision; NITDA Legal and DPO, D-06): in transit through the BeeSoft Social API on BeeSoft's server in Helsinki, Finland, production requests included (not stored; alternative: an instance in Nigeria, B-02); by the providers behind it (C-08, P1 to P3; P4 only if enrichment is approved); and by Resend. | NDPA s.41; NITDA cloud guidelines (B-02). |

## 6.8 AI quality

These targets are in `integrations/management/commands/evaluate_ai.py` and measured by `python manage.py evaluate_ai`
on the fixed evaluation sets (seed set v1.1: 80 synthetic labelled posts, 60 standard and 20 hard, in English, Pidgin,
code-mixed text and sarcasm; counterfactual set v1.0: 160 variants over ethnicity, religion, state, gender and party,
in 2 passes; signal-discovery set: 3 topics of 4 articles). They are proposed acceptance criteria. The evaluation of
22 November 2026 found that **no model evaluated meets every proposed fairness target**; the default model meets the
accuracy, coverage, benign-flag, repeatability and discovery targets (B-05; `compliance/evidence/ai-eval/`). The run
through the BeeSoft Social API on 2 December 2026 (alias `bsa-ai-1`) gave the baseline's label for 80 of 80 seed posts
(PSI 0.000) and again met those targets; three of five fairness dimensions (ethnicity, state, party) did not meet the
group-gap target, with no systematic flip. Hence FR-99: sentiment is used only in aggregates and every alert is reviewed by a person. If the fairness targets are still
not met at the end of Month 4, the Product Owner decides how to proceed on the basis of B-05 (A-02).

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-42 | **Sentiment accuracy at least 80% and macro-F1 at least 0.80** on the seed set; **every post answered**. | Aggregate sentiment per signal is stable at this level while single posts may be wrong (FR-99). To be confirmed on NITDA-labelled data (B-05). |
| NFR-43 | **No benign post flagged:** no content flag at or above the 0.5 threshold on any benign post of the seed or counterfactual sets. | A false flag puts a person's post in front of an analyst as harmful. |
| NFR-44 | **Fairness:** per dimension (ethnicity, religion, state, gender, party), a **systematic flip rate of at most 5%** (a group term that changes the label in every pass) and a **largest gap between group mean scores of at most 0.10** on the −1 to +1 scale. | A group term should not change the answer; 0.10 is 5% of the scale's range. Not met by any model on 22 November 2026, nor by `bsa-ai-1` through the BeeSoft Social API on 2 December 2026 (largest group gaps: ethnicity 0.223, state 0.162, party 0.106): mitigations in B-05 (larger NITDA-labelled sets, more passes, an optional sentiment-only alias, `bsa-ai-2`, group-name masking to evaluate). |
| NFR-45 | **Signal discovery output:** hashtag yield at least 75%; **well-formed hashtags 100%**; keyword grounding at least 70% (keywords found in the articles). | Malformed or invented terms waste searches and produce junk signals. |
| NFR-46 | **Repeatability:** the same label in two runs for at least 90% of seed posts. | AI answers vary between runs; aggregates need them mostly stable. |
| NFR-47 | **Drift alarm:** compared with the previous accepted run, an alarm when label agreement falls below 85%, accuracy drops by more than 5 points or the label distribution's PSI exceeds 0.10. The evaluation runs before any model, alias or prompt change (FR-102) and at least quarterly. | Providers change and retire models (one was shut down on 1 December 2026), and may serve another version under the same name: the build the BeeSoft Social API records with each answer shows that (FR-101). A PSI below 0.10 is the usual threshold for a stable distribution. |
| NFR-48 | **Languages of content:** posts in English, Nigerian Pidgin and code-mixed English and Pidgin are handled and evaluated (seed set). Hausa, Yoruba and Igbo are not yet evaluated; whether they are in scope is a Product Owner decision; if they are, the evaluation sets are extended first. | Nigerian public posts mix languages; a language not evaluated has unknown accuracy. |

## 6.9 Usability, accessibility and localisation

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-49 | **Accessibility: WCAG 2.1 Level AA** for the console. Planned by M4: labels on the sign-in fields; accessible names on icon-only buttons (collapse, view toggles, refresh, full screen, row menus, back arrows, chip removal); a check with an automated accessibility tool and a keyboard-only and screen-reader walk-through in C-05 and C-06. In place: labelled feeds that pause on focus and respect reduced motion; labelled account fields; a theme toggle with a screen-reader name. | NITDA's Software Development Guideline (s.15) sets WCAG 2.1 AA as the minimum for citizen-facing systems; the console is internal, and BeeSoft proposes the same level. |
| NFR-50 | **Browsers and screens:** the current and previous major versions of Chrome, Edge, Firefox and Safari on desktop; screens at least 1280 pixels wide. Phones and tablets are not a target (the console has a fixed side menu and no mobile navigation). | The console is a desktop analyst tool. |
| NFR-51 | **Language and time:** the console in English. Times shall show their time zone: UTC where they are entered or compared in UTC (schedules, alerts, audit trail), and otherwise consistently (Planned: today some views use the browser's local time without saying so). West Africa Time is UTC+1. | Users compare times across pages and with the audit trail. |
| NFR-52 | **User documentation and training:** a user manual, an administrator guide and training (C-07, D-11), matching the console as built (the Phase I manual's account of Deep Trace is corrected, A-05 F-09). | Checklist C-07 and D-11. |

## 6.10 Maintainability and supportability

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-53 | **Modularity** (implemented): the providers behind the BeeSoft Social API can change without a change to Sentinel (with advance notice, C-08 §6.1); Sentinel's integration services implement the interfaces in `integrations/base/`, which the flow steps use (the move to the BeeSoft Social API replaced the direct provider adapters behind those interfaces, with small changes to the steps for provenance, neutral error wording and the description fallback, CL-42 and CL-49; earlier, the current social data provider replaced another without changes to the steps, commit d82aec7); a flow step is added as a module under `flows/tasks/` and registered in the flow. | Platform access may change (B-04); the design limits the effect. |
| NFR-54 | **Automated tests:** the back-end suite (331 tests on 2 December 2026; C-05) passes before every release; new requirements come with tests. Added on 2 December 2026: tests of the BeeSoft Social API client, the integration services and the contract examples (`integrations/tests/`) and of the system status entry (`system/tests.py`). Since 2 December 2026 the back-end tests also run by CI on every push and pull request. Planned: more tests for the news and social-listening steps and the signals, analysis and enrichment apps, and for the console; the scans and the console's checks run by CI (from Month 2, then in NITDA's repository; A-05 F-08, D-08); the 56 older lint errors in the console cleared. | Regressions are found early. |
| NFR-55 | **Dependencies** (implemented): direct dependencies pinned, a frozen lock, an SBOM per release with a licence and vulnerability review (C-04); critical and high vulnerabilities with an available fix fixed before release, and those without one assessed and accepted by ITSA&G with the release (B-03 §6). | Checklist C-04, D-09. |
| NFR-56 | **Documentation:** the OpenAPI description covers every implemented endpoint (IR-03; implemented 22 November 2026); configuration is documented in `deploy/sentinel.env.example`; operations in `deploy/README.md` and D-12. | Checklist D-07. |
| NFR-57 | **Supportability:** logs on standard output per container; health checks (FR-84); the System page once FR-83 is built (today it shows fixed sample values and is not used for monitoring); support response targets P1 4 hours, P2 24 hours, P3 5 working days (D-12, A-08). | Checklist D-12. |

## 6.11 Portability

| ID | Requirement and proposed target | Justification |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-58 | **Platform independence** (implemented): runs on any Linux VM with Docker Engine and the Compose plugin; no dependency on a cloud provider's services; the same images and settings module for staging and production; TLS by Let's Encrypt, NITDA's certificate files, an internal authority or NITDA's load balancer. | NITDA can host it where B-02 decides and move it later. |
| NFR-59 | **Open formats** (implemented): standard PostgreSQL dumps; exports in CSV and JSON; reports in PDF, CSV and JSON; API described in OpenAPI. | Data and integrations are not locked to the contractor. |

## 6.12 Compliance

| ID | Requirement | Reference |
|:------|:-------------------------------------------------------|:-------------------------------------------------------|
| NFR-60 | The platform shall be designed to meet the NDPA 2023 and the GAID 2025: DPIA before live processing, lawful basis, minimisation, retention, data-subject rights, security, records of transfers. Approvals are NITDA's (DPO, Legal). | A-09, D-06 |
| NFR-61 | The platform shall be delivered under the DSGF checklist (evidence per item; no deployment without the DS Clearance Certificate) and aligned with NITDA's Software Development and Software Testing Guidelines of 2026 (documentation, OWASP, testing and certification by a licensed testing organisation before operational use). | Checklist; B-03; D-02 |
| NFR-62 | Production hosting and backups shall be in Nigeria on NITDA's infrastructure, as NITDA's cloud guidelines require for data at Level 2 and above. | B-02 |
| NFR-63 | The platform shall follow Ne-GIF and the NGEA: open standards, REST and JSON, a published API description; alignment with ISO/IEC 27001 controls where they apply. | B-07 |
| NFR-64 | Collection from each platform shall start only after the written confirmation of B-04 and shall follow that platform's terms. | B-04 |

\newpage

# 7. Verification

## 7.1 Methods

| Method | How it is applied here |
|:-------------|:--------------------------------------------------------------------------------|
| Test (T) | Automated back-end tests (`python manage.py test`, 331 on 2 December 2026, including the contract tests against the BeeSoft Social API's published examples; C-05); scripted end-to-end runs (the 17-check sign-in run; the local flows through the BeeSoft Social API of 1 to 2 December 2026); the load test (`bash compliance/tools/load-test.sh`, D-03); the AI evaluation (`python manage.py evaluate_ai`, B-05); the restore test (`bash deploy/dc.sh restore-test`, D-12); the security scans and DAST (C-03); UAT scripts (C-06). |
| Inspection (I) | Review of code, configuration (settings, gateway, compose files), documents and evidence files; architecture review by ITSA&G (B-01). |
| Demonstration (D) | Shown working to NITDA in sprint reviews and UAT, in the target environment (C-06). |
| Analysis (A) | Calculation from measured data: storage sizing from the seeded test stack, AI request volumes, availability from monitoring records. |

## 7.2 Where the evidence goes

C-05 (test report: automated tests, end-to-end runs, AI evaluation summary), C-06 and D-04 (UAT), D-03 (performance
and load), C-03 (secure development evidence), C-04 and D-09 (SBOMs), B-05 (AI evaluation detail), D-05 (security and
compliance evidence), D-12 (restore tests, monitoring). Evidence files are in `compliance/evidence/` by date.

\newpage

# 8. Requirements traceability matrix

Stories are in A-04. "C-05 (to add)" marks an automated test still to be written; "C-06" a UAT script; "D-03" the load
test. Status codes are in 1.5.

| Req. | Stories | Method | Test or evidence | Status |
|:-------|:---------------------|:------|:--------------------------------------------------------|:------|
| FR-01 | US-CON-01 | D, T | C-06 role-by-role script | PI |
| FR-02 | US-CON-02 | T, D | C-05 (to add); C-06 | PL |
| FR-03 | US-CON-03, US-DSH-01, US-SYS-01, US-DTR-01 | I, D | C-06 | PL |
| FR-04 | US-CON-04 | D | C-06 | PI |
| FR-05 | US-CON-06 | D | C-06 | IM |
| FR-06 | US-AUTH-01 | T | `mfa/tests/test_mfa.py` (sign-in tests); 17-check sign-in run (C-05) | IV |
| FR-07 | US-AUTH-01 | T | `test_wrong_password_is_refused_and_recorded` | IV |
| FR-08 | US-AUTH-02 | T | `test_administrator_must_enrol_before_getting_tokens`, `test_enrolled_user_must_send_a_code`, `test_superusers_always_need_mfa`; sign-in run | IV |
| FR-09 | US-AUTH-03 | T | Sign-in run (recovery code accepted, reuse refused); `test_recovery_codes_can_be_replaced_with_a_valid_code` | IV |
| FR-10 | US-AUTH-02, US-AUTH-03 | T | `test_five_wrong_codes_lock_the_second_step`, `test_challenge_expires_and_dies_with_a_password_change`, `test_a_setup_challenge_cannot_be_used_to_verify`, `test_lock_expires` | IV |
| FR-11 | US-AUTH-05 | T, I | Settings; C-05 (to add); DAST (C-03) | IM |
| FR-12 | US-AUTH-04, US-ACC-02 | T, D | `test_logout_blacklists_the_refresh_token_and_is_audited`; C-06; B-03 | PI |
| FR-13 | US-ACC-01 | T | `users/tests/test_security.py` (`test_everyone_still_reads_their_own_profile`, `test_profile_self_service_changes_the_name_only`) | PI |
| FR-14 | US-ACC-02 | T | `test_policy_applies_and_other_sessions_end` | IV |
| FR-15 | US-ACC-03, US-ACC-04 | T | `test_non_admin_can_opt_in_and_out`, `test_administrator_cannot_turn_it_off` | IV |
| FR-16 | US-ACC-05 | T | `test_recovery_codes_can_be_replaced_with_a_valid_code` | IV |
| FR-17 | US-DSH-01 | T, D | `reporting/tests/test_aggregators.py` (overview); C-06 | PI |
| FR-18 | US-DSH-02 | D | C-06 | IM |
| FR-19 | US-DSH-03 | D | C-06 | IM |
| FR-20 | US-DSH-04, US-FLW-03 | D | C-06 | PI |
| FR-21 | US-ALR-05 | D | C-06 | IM |
| FR-22 | US-FLW-01 | T, D | C-05 (to add); C-06 | IM |
| FR-23 | US-FLW-01, US-DSH-03 | T, D | `flows/tests/test_engine.py` (autonomous flow), `flows/tests/test_models.py`; `flows/tests/test_news_content.py` (articles without full text); `integrations/tests/test_services.py` (`NewsTests`: categories, older values, country); attribution: C-06 | PI |
| FR-24 | US-FLW-01 | T | `integrations/tests/test_ai_analysis.py` (`test_discovery_request_and_clean_up`); `flows/tests/test_news_content.py` (`test_signal_discovery_uses_the_description`); `integrations/tests/test_sentiment_alignment.py` (`test_hashtags_in_other_scripts_are_dropped`); fallback to news titles: C-05 (to add); AI evaluation, discovery suite | IM |
| FR-25 | US-FLW-02 | T | `flows/tests/test_engine.py` (directed flow) | IV |
| FR-26 | US-FLW-01, US-FLW-02, US-DPR-03 | T | `listening/tests/test_data_protection.py` (suppression); `flows/tests/test_suppression_context.py` (later steps); `alerts/tests/test_services.py` (keyword flagging); de-duplication: C-05 (to add) | IM |
| FR-27 | US-FLW-01, US-FLW-02, US-AIQ-01 | T | `integrations/tests/test_sentiment_alignment.py` | IV |
| FR-28 | US-FLW-01, US-FLW-02 | T | `integrations/tests/test_ai_analysis.py` (`test_narrative_request`); `flows/tests/test_news_content.py` (`test_narrative_analysis_uses_the_description`); `flows/tests/test_ai_traceability.py` (narrative provenance, failure recorded); C-05 (to add) | IM |
| FR-29 | US-FLW-03 | T, D | C-05 (to add); C-06 | IM |
| FR-30 | US-FLW-04 | T, D | `flows/tests/test_models.py` (cancel); C-06 | PI |
| FR-31 | US-FLW-05 | T | `flows/tests/test_models.py` (fail); `flows/tests/test_ai_traceability.py` (`test_a_failure_is_stored_in_neutral_words`); `integrations/tests/test_client.py` (neutral messages); C-06 | PI |
| FR-32 | US-FLW-06 | T | `flows/tests/test_stale_flows.py` (clean-up); automatic marking: C-05 (to add) | PI |
| FR-33 | US-SCH-01 | T, D | C-05 (to add); C-06 | IM |
| FR-34 | US-SCH-02 | T, D | C-05 (to add); C-06 | IM |
| FR-35 | US-SCH-03 | T, D | C-05 (to add); C-06 | IM |
| FR-36 | US-SCH-04 | T, D | C-05 (to add); C-06 | IM |
| FR-37 | US-SCH-04, US-SCH-05 | T | C-05 (to add) | IM |
| FR-38 | US-SCH-05 | D | C-06 | PI |
| FR-39 | US-SES-01 | T, D | C-05 (to add); C-06 | IM, ND |
| FR-40 | US-SES-02 | T, D | `reporting/tests/test_aggregators.py` (session summary); C-06 | PI |
| FR-41 | US-SES-03 | D | C-06 | PI |
| FR-42 | US-SES-03 | T | C-05 (to add) | IM |
| FR-43 | US-SES-04 | T, D | `users/tests/test_security.py` (CSV safety); C-06 | PI |
| FR-44 | US-SIG-01 | D | C-06 | PI |
| FR-45 | US-SIG-02 | D | C-06 | PI |
| FR-46 | US-SIG-03 | T, D | C-05 (to add); C-06 | PI |
| FR-47 | US-SIG-04, US-DPR-05 | T, D | `signals/tests/test_enrich_endpoint.py` (`test_refused_when_off`); `test_queued_task_does_nothing_when_off`; console: C-06 | PI |
| FR-48 | US-ALR-07 | T | `test_flags_reach_the_post_the_result_is_for` | IV |
| FR-49 | US-ALR-07, US-ALR-04 | T | `alerts/tests/test_services.py` (keyword flagging; `AuthorWatchlistTests` for "@handle" entries) | IV |
| FR-50 | US-ALR-07 | T | `alerts/tests/test_severity.py` | IV |
| FR-51 | US-ALR-07 | T | `alerts/tests/test_services.py` (bucketing) | IV |
| FR-52 | US-ALR-01 | D | C-06 | PI |
| FR-53 | US-ALR-02 | D | C-06 | IM |
| FR-54 | US-ALR-03 | T, D | C-05 (to add); C-06 | IM |
| FR-55 | US-ALR-04 | T, D | C-05 (to add); C-06 | PI |
| FR-56 | US-ALR-06 | T | `test_email_only_fires_on_band_escalation`, `test_low_severity_flag_does_not_email` | IV |
| FR-57 | US-ANL-01 | D | C-06 | IM |
| FR-58 | US-ANL-02 | D | C-06 | PI |
| FR-59 | US-ANL-03 | T, D | C-05 (to add); C-06 | PI |
| FR-60 | US-RPT-01 | T | `reporting/tests/test_pdf_security.py` (every template) | IV |
| FR-61 | US-RPT-01 | T | `test_reports_follow_session_ownership` | IV |
| FR-62 | US-RPT-02 | T, D | C-05 (to add); C-06 | PI |
| FR-63 | US-RPT-03 | D | C-06 | PI |
| FR-64 | US-RPT-04 | T | `reporting/tests/test_pdf_security.py`; `test_formula_cells_are_neutralised` | IV |
| FR-65 | US-DTR-01 | I, D | Decision of BeeSoft and the Product Owner; C-06 if adopted | ND |
| FR-66 | US-DTR-02 | T, D | C-05, C-06 when built | PL, ND |
| FR-67 | US-DTR-03 | T, D | C-05, C-06 when built | PL, ND |
| FR-68 | US-DTR-04 | T, D | C-05, C-06 when built | PL, ND |
| FR-69 | US-DTR-05 | T | `flows/tests/test_enrichment_gate.py`; `listening/tests/test_data_protection.py` | PI |
| FR-70 | US-USR-01 | T | `test_only_administrators_list_and_view_accounts` | IV |
| FR-71 | US-USR-02 | T, D | `test_administrator_role_creates_accounts_with_the_password_policy`; C-06 | PI |
| FR-72 | US-USR-03 | T, D | `test_administrator_cannot_deactivate_themselves`; C-06 | PI |
| FR-73 | US-USR-04 | T | `test_last_administrator_role_cannot_be_revoked` | IV |
| FR-74 | US-USR-05 | T | `test_only_administrators_reset_another_users_mfa` | IV |
| FR-75 | US-USR-06 | T, D | C-05, C-06 when built | PL |
| FR-76 | US-CON-01, US-USR-07 | T | `users/tests/test_security.py`; `test_denied_request_is_recorded_as_denied`; DAST (C-03) | IV |
| FR-77 | US-USR-07 | D | C-06 | IM |
| FR-78 | US-AUD-03 | T | `audit/tests/test_audit.py` (middleware tests) | IV |
| FR-79 | US-AUD-01 | T | `test_only_administrators_can_read_the_trail` | IV |
| FR-80 | US-AUD-02 | T | `test_export_is_csv_safe_and_itself_recorded` | IV |
| FR-81 | US-AUD-03 | T | `test_events_are_append_only`, `test_purge_removes_only_expired_events`; PostgreSQL trigger check (C-05) | IV |
| FR-82 | US-AUD-03 | T | `audit/tests/test_seals.py` | IV |
| FR-83 | US-SYS-01 | T, D | `system/tests.py` (`BeeSoftSocialApiStatusTests`); C-06 | PI |
| FR-84 | US-SYS-02, US-OPS-03 | T | Production-mode run: health waits (C-05) | IV |
| FR-85 | US-PLT-01, US-PLT-02, US-PLT-05 | T, D | C-05, C-06 when built | PL |
| FR-86 | US-PLT-01 | T, D | C-05, C-06 when built | PL, ND |
| FR-87 | US-PLT-02 | T, D | C-05, C-06 when built | PL, ND |
| FR-88 | US-PLT-03 | I | Product Owner decision; B-04 | ND |
| FR-89 | US-PLT-04 | I, T | `integrations/registry.py`; `integrations/tests/test_services.py` (`SocialTests`); local flows through the BeeSoft Social API (C-05); B-04 | IM, ND |
| FR-90 | US-PLT-06 | T, D | C-05, C-06 when built | PL |
| FR-91 | US-DPR-05, US-SIG-04, US-DTR-03, US-DTR-05 | T | `test_off_platform_wide_even_when_the_flow_asks` (flow step); `test_refused_when_off`, `test_queued_task_does_nothing_when_off` (signal action); `integrations/tests/test_services.py` (`test_switched_off`); the BeeSoft Social API's refusal (403 `capability_disabled`) in the local check of 2 December 2026 (C-05) | IV |
| FR-92 | US-DPR-01 | T | `listening/tests/test_data_protection.py` (retention) | IV |
| FR-93 | US-DPR-02 | T | `test_author_is_erased_and_suppressed` | PI |
| FR-94 | US-DPR-03 | T | `test_author_is_erased_and_suppressed` | IV |
| FR-95 | US-DPR-04 | T | `integrations/tests/test_ai_analysis.py` (`test_sentiment_requests_carry_no_author_or_post_id`, `test_the_attribution_line_is_dropped_only_in_its_own_shape`); `flows/tests/test_enrichment_gate.py` (`test_the_sentiment_step_sends_no_author_handle_or_post_id`); local flows: 0 of 427 posts began with the author line (C-05); email content: C-05 (to add) | IV |
| FR-96 | US-DPR-06 | T, I | `integrations/tests/test_services.py` (stored raw data); local flows (C-05); clean-up: `integrations/tests/test_scrub.py`; applying it: A-09, D-06 | IV, ND |
| FR-97 | US-AIQ-01 | T | `integrations/tests/test_sentiment_alignment.py` | IV |
| FR-98 | US-AIQ-01 | D | C-06 | PI |
| FR-99 | US-AIQ-04 | I, D | Code and console inspection; C-06; B-05 | IM |
| FR-100 | US-AIQ-02 | T | `integrations/tests/test_evaluation.py`; `compliance/evidence/ai-eval/` (through the BeeSoft Social API: `2026-12-02_bsa-ai-1`) | IV |
| FR-101 | US-AIQ-03 | T, I | `integrations/tests/test_ai_analysis.py` (`ModelChoiceTests`, `ProvenanceTests`); `integrations/tests/test_sentiment_alignment.py` (`ModelSelectionTests`); `flows/tests/test_ai_traceability.py`; local flows (provenance on every result, C-05); `compliance/evidence/ai-eval/` | IV |
| FR-102 | US-AIQ-02, US-AIQ-03 | I | Evidence folder per change; C-02 entries | IM |
| FR-103 | US-OPS-01 | T, D | Production-mode run of 22 November 2026 (C-05) | IV |
| FR-104 | US-OPS-02 | T | Restore test with and without the key (C-05, D-12) | IV |
| FR-105 | US-OPS-04 | T, I | SBOMs for 6 images (C-04) | IV |
| FR-106 | US-OPS-03 | T, I | Production-mode run (all services healthy); compose files | IV |
| IR-01 | All console stories | I, D | C-06 | IM |
| IR-02 | All console stories | I, T | C-05 | IM |
| IR-03 | — | I, T | `docs/openapi.yaml` (94 paths, every implemented route); `test_page_size_is_honoured_and_capped` | IM |
| IR-04 | US-AUTH-01 to US-AUTH-03 | T | `mfa/tests/test_mfa.py`; `test_logout_blacklists_the_refresh_token_and_is_audited` | IV |
| IR-05 | US-CON-02 | T | `common/tests/test_params.py`; `test_page_size_is_honoured_and_capped`; front-door run (C-05) | IV |
| IR-06 | US-SYS-02 | T | Production-mode run | IV |
| IR-07 | US-PLT-04 | I, T | `integrations/registry.py`, `integrations/client.py`; `integrations/tests/test_services.py` (`RegistryTests`); `integrations/tests/test_contract.py`; no provider library in `requirements.txt` (CL-50) | IV |
| IR-08 | US-PLT-01 to US-PLT-04, US-FLW-01, US-FLW-02 | I, T | `integrations/tests/test_services.py`, `integrations/tests/test_ai_analysis.py`, `integrations/tests/test_contract.py` | IV |
| IR-09 | US-ALR-06 | T | `alerts/tests/test_services.py` | IV |
| IR-10 | — | T, I | Production-mode run (HTTPS check); DAST (C-03); production settings (`https://` only for the BeeSoft Social API) | IV |
| IR-11 | US-PLT-04 | T | `integrations/tests/test_client.py` (headers, timeouts per capability, error mapping, retries, no key or body in logs or messages); `integrations/tests/test_contract.py` | IV |
| DR-01 | US-DPR-01 to US-DPR-06 | I | A-09 | ND |
| DR-02 | — | I | B-01, A-09 | IM |
| DR-03 | — | I | Models | IM |
| DR-04 | US-FLW-01, US-FLW-02 | T, I | C-05 (to add) | IM |
| DR-05 | — | T | Serializer checks; C-05 (to add) | IM |
| DR-06 | US-DPR-06 | T, I | As FR-96 | IV, ND |
| DR-07 | US-DPR-01 | I | NFR-38 to NFR-40 | IM, ND |
| NFR-01 | US-FLW-01, US-FLW-02 | T, A | D-03 | IM |
| NFR-02 | US-FLW-01, US-FLW-02 | T, A | D-03 | IM |
| NFR-03 | US-FLW-01, US-FLW-02 | T, I | Serializer limits; paging through the BeeSoft Social API: C-05 (to add) | PI |
| NFR-04 | US-DPR-01 | A | D-03 (`seed_load_data`); B-02 | IM |
| NFR-05 | US-FLW-01 | T, A | D-03 | IM |
| NFR-06 | US-AIQ-01 | A | Product Owner decision | ND |
| NFR-07 | All console stories | T | D-03 (`compliance/tools/load/sentinel.js`) | IM |
| NFR-08 | All console stories | T | D-03 | IM |
| NFR-09 | US-DSH-01, US-ANL-01 | T | D-03 | IM |
| NFR-10 | All console stories | T | D-03 | IM |
| NFR-11 | All console stories | T | D-03 | IM |
| NFR-12 | All console stories | T | D-03 | IM |
| NFR-13 | US-AIQ-01 | T | `compliance/evidence/ai-eval/` (latency per request) | IV |
| NFR-14 | US-FLW-01, US-FLW-02 | T, A | D-03 | IM |
| NFR-15 | All | A | Monitoring records (D-12) | IM |
| NFR-16 | US-OPS-01 | I | D-12 | ND |
| NFR-17 | US-FLW-05 | T | Local run with the service stopped: the flow retried, then ended with no data (C-05); C-05 (to add) | IM |
| NFR-18 | US-OPS-03 | T | Production-mode run | IV |
| NFR-19 | US-FLW-06 | I | Production settings | IM |
| NFR-20 | US-OPS-02 | T | Backup and restore test (C-05, D-12) | IV |
| NFR-21 | US-OPS-02 | T | Restore test; D-12 at production volume | IM |
| NFR-22 | US-OPS-02 | T, I | Restore refused without the key (C-05); D-12 | PI, ND |
| NFR-23 | US-OPS-02 | I | B-02, D-12 | ND |
| NFR-24 | US-AUTH-05, US-CON-02 | T, I | Settings; gateway; `test_page_size_is_honoured_and_capped`; C-05 (to add) | IM |
| NFR-25 | US-FLW-01, US-FLW-02 | T, I | `integrations/tests/test_client.py` (HTTP 429 mapped to a rate-limit error); C-05 (to add); C-08; B-04 | IM |
| NFR-26 | — | I | The BeeSoft Social API's client configuration (C-08 P0); A-06; C-01 | IM, ND |
| NFR-27 | US-ALR-06 | I | A-06; D-06 | ND |
| NFR-28 | US-AUTH-01 to US-AUTH-05, US-USR-07 | T | See FR-06 to FR-16, FR-76 | IV |
| NFR-29 | US-AUTH-04 | T, I | `test_policy_applies_and_other_sessions_end`; `test_logout_blacklists_the_refresh_token_and_is_audited`; B-03 | PI |
| NFR-30 | US-AUD-01 to US-AUD-03 | T | See FR-78 to FR-82 | IV |
| NFR-31 | — | T, I | Production-mode run (HTTPS check); settings; DAST (C-03) | IV |
| NFR-32 | US-OPS-02 | T, I | `test_secret_is_encrypted_at_rest`; backup test; B-02 (disk) | PI |
| NFR-33 | US-OPS-01 | I | Deploy kit; secrets scan (C-03) | IM |
| NFR-34 | — | I, T | Gateway configuration; DAST (C-03) | IM |
| NFR-35 | — | I | `compliance/evidence/security/`; C-03; C-04; CI of the back end's checks and tests: `.github/workflows/ci.yml`; pull-request review and CI of the scans: D-08 (planned) | PI |
| NFR-36 | — | T | D-02 (VAPT) | PL |
| NFR-37 | — | I | D-12 incident procedure | IM |
| NFR-38 | US-DPR-01 | T | `listening/tests/test_data_protection.py`; DPO decision | IV, ND |
| NFR-39 | US-AUD-03 | T | `test_retention_never_below_twelve_months` | IV |
| NFR-40 | — | I | Settings; compose files | IM |
| NFR-41 | — | I | B-02; C-08; D-06 | ND |
| NFR-42 | US-AIQ-02 | T | `compliance/evidence/ai-eval/` | IV |
| NFR-43 | US-AIQ-02 | T | `compliance/evidence/ai-eval/` | IV |
| NFR-44 | US-AIQ-02 | T | `compliance/evidence/ai-eval/`; B-05 | PL |
| NFR-45 | US-AIQ-02 | T | `compliance/evidence/ai-eval/` | IV |
| NFR-46 | US-AIQ-02 | T | `compliance/evidence/ai-eval/` | IV |
| NFR-47 | US-AIQ-02, US-AIQ-03 | T | `integrations/tests/test_evaluation.py` (drift); next model or prompt change | IM |
| NFR-48 | US-AIQ-05 | T | Seed set v1.1 | IM, ND |
| NFR-49 | US-CON-05 | T, D | C-05; C-06 | PL |
| NFR-50 | All console stories | D | C-06 | IM |
| NFR-51 | All console stories | D | C-06 | PI |
| NFR-52 | — | I | C-07; D-11 | PL |
| NFR-53 | US-PLT-04 | I | Code; CL-42; commit d82aec7 | IV |
| NFR-54 | — | T | Test runs (C-05) | PI |
| NFR-55 | US-OPS-04 | I | SBOMs; scans (C-03, C-04) | IV |
| NFR-56 | — | I | `docs/openapi.yaml`; deploy kit | IM |
| NFR-57 | US-OPS-03 | I | D-12; A-08 | IM |
| NFR-58 | US-OPS-01 | T | Same kit on staging and on the production-mode stack | IV |
| NFR-59 | US-SES-04, US-RPT-02 | I | Export and report formats | IM |
| NFR-60 | US-DPR-01 to US-DPR-06 | I | A-09; D-06 | ND |
| NFR-61 | — | I | Checklist tracker; D-02 | IM |
| NFR-62 | US-OPS-01 | I | B-02 | ND |
| NFR-63 | — | I | B-07 | IM |
| NFR-64 | US-PLT-01 to US-PLT-04 | I | B-04 | ND |

\newpage

# 9. Proposed targets for Product Owner agreement

The Product Owner marks each target agreed, or gives the value to use. BeeSoft then issues the baselined SRS.

| Ref. | Target | Proposed value | Agreed, or value to use |
|:--------|:-----------------------------------------------|:-----------------------------------------------|:------------------|
| NFR-01 | Sustained ingestion | 100,000 posts a day (monthly average) | |
| NFR-02 | Peak ingestion | 300,000 posts in one day | |
| NFR-03 | Per-flow limits | Up to 500 posts per keyword and platform; up to 500 news articles; at most 20 keywords and hashtags per directed flow | |
| NFR-06 | AI coverage per flow | Keep sampling (50 per signal, 500 per session) or analyse every post | |
| NFR-07 | Concurrent console users | 50 sustained, 100 at peak | |
| NFR-08 | List and detail response time | 95th percentile at most 1.0 s at 50 users | |
| NFR-09 | Dashboard and analytics response time | 95th percentile at most 2.0 s at 50 users | |
| NFR-10 | Console page response time | 95th percentile at most 1.5 s at 50 users | |
| NFR-11 | Error rate | Under 1% of requests at 50 users (also at 100) | |
| NFR-13 | AI request time | 95% of requests of 10 posts within 60 s | |
| NFR-15 | Availability | 99.5% a month, excluding the events in A-08 section 4.5 (notified planned maintenance, third-party services and platform access, NITDA's infrastructure, changes outside change control, users' devices and internet access, force majeure) | |
| NFR-16 | Maintenance windows | 5 working days' notice; outside 08:00 to 18:00 WAT; monthly limit of maintenance hours set by the Product Owner and ITD | |
| NFR-20 | RPO | 24 hours (option: 1 hour with log archiving) | |
| NFR-21 | RTO | 4 hours | |
| NFR-38 | Collected-data retention | 180 days (DPO decision) | |
| NFR-39 | Audit retention | 400 days | |
| NFR-42 | Sentiment accuracy | Accuracy at least 80%; macro-F1 at least 0.80; every post answered | |
| NFR-43 | Benign posts flagged | None at or above 0.5 | |
| NFR-44 | Fairness | Systematic flip rate at most 5% per dimension; group gap at most 0.10 | |
| NFR-45 | Discovery quality | Hashtag yield at least 75%; well-formed 100%; keyword grounding at least 70% | |
| NFR-46 | Repeatability | At least 90% | |
| NFR-47 | Drift alarm | Agreement under 85%, accuracy drop over 5 points or PSI over 0.10; evaluation at each change and at least quarterly | |
| NFR-49 | Accessibility | WCAG 2.1 Level AA | |
| NFR-50 | Browsers | Current and previous versions of Chrome, Edge, Firefox, Safari; desktop, at least 1280 pixels wide | |

# 10. Approval

| Role | Name | Signature | Date |
|:----------------------------------|:----------------------------------|:-------------|:----------|
| Product Owner (approves and baselines) | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD | | |
| Contractor | Ahmad Abbati Bako, Project Manager, BeeSoft | | |
| Desk Officer (receipt and filing) | Dr. Adamu Sani, Information Technology Department | | |

# 11. Inputs needed from NITDA

- NITDA ITD: monitoring tool for the availability probe (NFR-15).
- NITDA: backup storage and its retention period (NFR-22).
- NITDA: backup key custodian (NFR-22).

Decisions needed (named in the requirements):

- Product Owner: agreement on every target in Section 9; which sessions Viewers and Analysts see (FR-39, with the DPO);
  AI coverage per flow (NFR-06); languages beyond English, Pidgin and code-mixed (NFR-48); how to
  proceed if the fairness targets are still not met at the end of Month 4 (NFR-44); with BeeSoft, whether the Deep
  Trace preview is changed as recommended (FR-65).
- NITDA DPO: retention period (NFR-38); classification and DPIA, including author enrichment and Deep Trace (FR-91,
  FR-66 to FR-68); whether and when the clean-up of records stored before 2 December 2026 is applied (FR-96); display
  of top authors (FR-59); production data in transit through the BeeSoft Social API in Finland, or an instance in
  Nigeria (NFR-41).
- NITDA Legal and DPO: lawful basis; transfer basis for the services abroad (NFR-41).
- NITDA Procurement and Legal: the NITDA–BeeSoft processor agreement for the BeeSoft Social API (Section 2.6).
- NITDA ITD: production VM, network, TLS and backup storage (B-02); the outbound rule from the production VM to
  `social-api.beesoft.com.ng` (IR-10); disaster-recovery site (NFR-23); maintenance windows (NFR-16); email service for
  production (NFR-27).
- NITDA, with BeeSoft: platform access routes and confirmations (B-04; FR-86 to FR-89).
- ITSA&G: the software class, which sets the OWASP ASVS level (NFR-36).
