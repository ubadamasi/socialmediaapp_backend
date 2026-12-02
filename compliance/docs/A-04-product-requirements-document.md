---
ref: A-04
title: Product Requirements Document
item: "Product Requirements Document with user stories and acceptance criteria (NITDA PRD template)"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Capabilities stated as reached through the BeeSoft Social API, with providers referred to by C-08 ID; news attribution \"News: BeeSoft Social API\" (CL-47); AI model settings by alias (SENTINEL_AI_MODEL, SENTINEL_AI_<TASK>_MODEL; CL-46); correction on author handles in AI requests and raw provider records no longer stored (CL-45); neutral news categories (CL-48); bounded time budgets (CL-49); one status entry for the service; dependencies, assumptions and inputs for BeeSoft's accounts and the processor agreement (CL-44); definition of done: CI state (section 8.2); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

## 1.1 Purpose

This Product Requirements Document (PRD) states what the NITDA Social Media Trends Analytics Platform (AI), Phase II,
must do for its users, as user stories with testable acceptance criteria. It is checklist item A-04. The Product
Owner, Engr. Usman Badamasi (Head, Digital Solutions Management, ITD), owns these requirements and signs them off
(Section 9). The Software Requirements Specification (B-06) turns each story into numbered requirements, with
quantified non-functional targets and a verification method for each.

## 1.2 Scope

The product is the platform delivered in Phase I as "Project Sentinel": a back end (Django REST API, background worker,
PostgreSQL database) and a web console (Next.js). Phase II:

- keeps every Phase I capability (Section 4.1) and completes the console where the review of 22 November 2026 found
  gaps (Section 4.4);
- adds collection from Facebook, YouTube and TikTok, each after written platform confirmation (B-04);
- adds Deep Trace author-network analysis, only as far as the DPIA (D-06) allows. Today Deep Trace is a preview with
  static sample data, and its back end (author enrichment) is switched off platform-wide;
- carries the compliance features already built for the DSGF Phase 3 clearance: two-step sign-in, the audit trail,
  retention and erasure, and others (Section 4.3).

Production is NITDA's infrastructure in Nigeria (B-02). BeeSoft's staging server is for testing and demonstration
only; it holds no NITDA live data and is not production.

## 1.3 Template

The NITDA PRD template has not been provided. This document uses a standard PRD structure: purpose, vision and
problem, users, scope, epics and user stories with acceptance criteria, out of scope, dependencies, acceptance and
sign-off. BeeSoft will move the content into the NITDA template when the Desk Officer provides it, without changing the
stories.

## 1.4 How to read the stories

- **Identifiers**: US-*module*-*nn*, for example US-FLW-01. B-06 traces each story to its requirements (FR, NFR).
- **Story**: "As a *role*, I want *capability*, so that *benefit*." Roles are those of Section 3.
- **Acceptance criteria**: Given (the situation), when (the action), then (the observable result). Each criterion is
  testable in UAT (C-06) or by an automated test (C-05).
- **Priority** (proposed by BeeSoft, for the Product Owner to confirm): **Must** (needed for go-live), **Should**
  (needed for Phase II, can follow go-live if the Product Owner agrees), **Could** (if time allows).
- **Status**: **Implemented and verified** (built and checked by automated tests or the end-to-end run of 22 November
  2026 on a local production-mode stack, C-05; not yet verified in production). "Verified locally" marks what the
  verification of the move to the BeeSoft Social API checked on a developer machine on 1 to 2 December 2026
  (`compliance/evidence/verification/2026-12-02_beesoft-social-api.md`); that change is not yet deployed, and staging
  still runs the earlier release. **Implemented** (built; acceptance in
  UAT); **Partly implemented** (the criteria marked "(Planned)" are not met yet); **Planned** (BeeSoft builds it in
  Phase II, by milestone M4 "Feature complete" at the end of Month 4 of the A-02 work plan, unless a gate applies);
  **NITDA decision** (waits on the decision named).

## 1.5 Checklist mapping

| Checklist A-04 element | Where this document answers it |
|:-----------------------------------------------|:-----------------------------------------------------------|
| Product Requirements Document | Sections 2 (vision and problem), 3 (users), 4 (scope), 6 (out of scope), 7 (dependencies) |
| User stories | Section 5: 91 stories in 19 epics, covering every console module and every Phase II item |
| Acceptance criteria | Section 5 (Given/When/Then for each story); Section 8 (how stories are accepted) |
| NITDA PRD template | 1.3 (template not yet provided; standard structure) |
| Prepared with the Product Owner | 1.6 (drafted by BeeSoft for review and agreement with the Product Owner) |
| Product Owner sign-off | Section 9 |

## 1.6 How this document was prepared

BeeSoft drafted it from the platform as built (both repositories, read on 22 November 2026), the Phase I reports and
product documents, the checklist and the other documents of this pack. Issue 1.1 (2 December 2026) updates it for the
move to the BeeSoft Social API, read from the code of that date (C-02 CL-42 to CL-50). It is for review with the
Product Owner; the A-02 work plan places the baseline in Month 2. Related documents: A-02 Inception Report, A-05 Phase I
Assets and Gap Assessment, A-07 KPIs, A-09 Data Inventory, Classification and DPIA Screening, B-01 High-Level and
Low-Level Design, B-03 Security Design and Threat Model, B-04 Social Platform API Access Plan, B-05 AI Governance, B-06
Software Requirements Specification, C-02 Change Log, C-05 Test Report, C-06 UAT Plan, C-08 Sub-contractor and
Fourth-Party Provider Disclosure, D-03 Performance and Load Test Report, D-06 DPIA, D-12 Operational Readiness Pack.

## 1.7 Terms

| Term | Meaning |
|:---------------------|:--------------------------------------------------------------------------------------|
| Signal | A keyword or hashtag the platform monitors: entered by an operator ("manual"), found by the AI in the news ("AI discovered") or taken from news titles when the AI fails ("news extracted"). |
| Sentinel Flow | One monitoring run. **Autonomous**: starts from the news and lets the AI find the signals. **Directed**: starts from an operator's keywords and hashtags. |
| Listening session | The record of one flow and everything it collected and derived. |
| Schedule | A flow template that runs daily, weekly or monthly. |
| Content flag | A mark on one post: from the AI (hate speech, harassment, incitement) or from a keyword watchlist. |
| Alert | The flags of one signal, flag type and day, grouped for triage, with a severity from 0 to 100 (bands: low, medium, high, critical). |
| Watchlist | An operator's list of keywords and regular expressions that flag matching posts. |
| Enrichment | Collection of author profiles, follower counts and threads through the enrichment provider (C-08 P4), behind the BeeSoft Social API: profiling, switched off in the platform and refused by the BeeSoft Social API for every client until the DPIA approves it. |
| Deep Trace | Author-network analysis (Phase II). Today a preview with static sample data. |
| BeeSoft Social API | BeeSoft's own integration service (C-08 P0), through which the platform reaches news, social data (X and Instagram) and AI analysis since CL-42 (implemented and verified locally; not yet deployed). The providers behind it are listed in C-08 (P1 to P4). It stores nothing. Alert emails do not pass through it. |
| Model alias | The BeeSoft Social API's fixed name for one AI model, for example `bsa-ai-1`; an alias never changes its model, and B-05 names the model behind each alias (CL-46). |

\newpage

# 2. Vision and problem

## 2.1 Problem

Before Phase I, NITDA's monitoring of public discourse was manual: analysts followed news and social media by hand,
sentiment could not be measured consistently over time, harmful content was found only by searching for it, and
briefings were compiled by hand. Phase I delivered a platform that automates this for X and Instagram. Phase II must
close what remains:

- only two platforms are integrated, through a third-party data provider (C-08 P2, now behind the BeeSoft Social API)
  whose route must still be confirmed against the platforms' terms (B-04);
- Deep Trace, presented in Phase I as the content-tracing module, is a preview with sample data and no back end;
- parts of the console show fixed values, lack paging or do not yet check what each role may do (Section 4.4);
- the platform must run in production on NITDA's infrastructure in Nigeria, with the security, data-protection and AI
  evidence the DSGF Phase 3 clearance requires.

## 2.2 Vision

NITDA staff see, from public sources and within the working day, what is being said in Nigeria about national topics
and policies, how sentiment and emotion move, how narratives spread, and which content may be harmful and needs a
person's review. The platform does this on NITDA's own infrastructure, with access limited by role, every action
recorded, personal data kept to what is needed, and AI output that informs people and never acts on its own.

## 2.3 Phase II goals

| Goal | Measure | Where tracked |
|:-------------------------------------------------------|:-----------------------------------------|:------------|
| G1. Cover X, Instagram, Facebook, YouTube and TikTok on confirmed access routes | Platforms live on a confirmed route (A-07 K3) | B-04, A-07 |
| G2. Deliver Deep Trace author-network analysis as far as the DPIA allows | Stories US-DTR-01 to US-DTR-05 accepted | D-06, C-06 |
| G3. Run in production on NITDA's infrastructure with the DSGF Phase 3 evidence | DS Clearance Certificate; availability at least 99.5% a month (A-07 K5) | D-01 to D-13 |
| G4. Keep and complete the Phase I capabilities, with measured performance and AI quality | Must stories accepted in UAT; B-06 targets met (D-03, B-05) | C-05, C-06, D-03 |

## 2.4 Success measures

The product-level KPIs, with baselines and targets mapped to NDEPS and SRAP, are in A-07: time from event to detection
(K1), analyst hours saved (K2), platform coverage (K3), alert precision from human review (K4), availability (K5), AI
accuracy and fairness (K6 to K8), security posture (K9), data-protection compliance (K10) and use of the platform
(K11). The system's quantified targets (volumes, concurrent users, response times, availability, RTO and RPO, AI
quality) are in B-06 Section 6.

\newpage

# 3. Users and personas

## 3.1 Personas

| Persona | Role (level) | Who (expected) | What they need from the platform | Main modules |
|:-------------|:------------|:----------------------------|:----------------------------------------------|:-------------------|
| Reader | Viewer (10) | NITDA managers and staff who follow national discourse | Trends, signals, alerts and reports to read; no changes | Dashboard, Signals, Alerts, Analytics, Reports |
| Analyst | Analyst (20) | ITD analysts | Triage alerts; produce, export and download reports and briefings | Alerts, Signals, Analytics, Reports |
| Operator | Operator (30) | Monitoring officers who run the platform day to day | Run and schedule flows; manage signals and keyword watchlists | Flows, Schedules, Sessions, Signals, Watchlists |
| Administrator | Administrator (40) | A small number of ITD staff | Manage users and roles; read the audit trail and the system status; two-step sign-in required | Users, Audit Log, System |
| Data Protection Officer | NITDA DPO; console role as NITDA assigns | NITDA DPO | Set the retention period; approve or refuse profiling; decide data-subject requests, carried out by ITD | Retention and erasure (through ITD), Audit Log (with an Administrator) |
| ITD operations | Server access; no console role needed | ITD infrastructure staff | Install, update, back up, restore and monitor the platform; run data-subject commands | Deploy kit, server commands |
| Alert recipient | Email only | Named NITDA staff | Emails about medium and higher alerts, without post text or authors | Email |
| Product Owner | Any console role | Engr. Usman Badamasi | Accept stories; decide scope and targets | All |

## 3.2 Roles and permissions

The server checks every request against this matrix (from the database, 22 November 2026). Higher roles include the
actions of lower ones unless shown otherwise.

| Module | Viewer (10) | Analyst (20) | Operator (30) | Administrator (40) |
|:----------------|:------------|:---------------------------------|:-----------------------------------------|:--------------------|
| alerts | view | view, acknowledge, resolve, dismiss | + manage watchlists | same as Operator |
| analysis | view | view | view, create, edit | + delete |
| enrichment | view | view, enrich | view, enrich | view, enrich |
| flows | view | view | view, initiate, schedule, cancel flow, cancel schedule | same as Operator |
| listening | view | view | view, create, edit | + delete |
| reporting | view | view, generate, export, download | same as Analyst | same as Analyst |
| signals | view | view, enrich | view, create, edit, activate, archive, enrich | + delete |
| system | — | — | — | view system |
| users | — | — | — | view, create, edit, delete, manage users |
| audit log | — | — | — | view, export |
| two-step sign-in | optional | optional | optional | required |

## 3.3 Access questions for decision

Two questions of scope are for the Product Owner, with the DPO (A-05 F-03):

1. **Sessions.** Below Administrator, a user sees only the sessions they started. Viewers and Analysts cannot start
   flows, so they normally see no sessions, cannot open session summaries and cannot generate session-based reports,
   although they can read signals, posts and alerts from every session. BeeSoft proposes that every role with
   *listening: view* sees every session, as for signals and alerts, unless the DPO asks for a narrower rule.
2. **Author data.** Post lists, author search, alert details and the top-authors analytics show authors' handles to
   every role, Viewer included. The DPO decides whether author-level views are limited to Analysts and above, and
   whether searches by author are recorded in the audit trail (B-03, D-06).

\newpage

# 4. Scope

## 4.1 Phase I capabilities retained

| Capability | What it does (as built) | Console | Status |
|:----------------------|:-----------------------------------------------------------|:----------------|:-----------------|
| Sentinel Flows | Autonomous flow: news ingestion (Nigeria), AI signal discovery, social listening (X and Instagram), sentiment, emotion and content flags, narrative analysis, optional enrichment. Since CL-42, news, social data and AI analysis come through the BeeSoft Social API (C-08: news provider P3, social data provider P2, AI provider P1); Phase I, and the release staging still runs, called these providers directly. Directed flow: the same from operator keywords. Run on the background worker; progress tracked; terminable. | Flows, Sessions | Implemented |
| Schedules | Flows daily, weekly or monthly (UTC), with pause, resume, run now and history | Schedules | Implemented |
| Signals | Keywords and hashtags with sentiment and emotion, sample posts and related signals | Signals | Implemented |
| Sentiment, emotion, narratives | Sentiment (positive, neutral, negative) and emotion (anger, joy, sadness, surprise) per signal and session; narratives, themes and entities per session | Signals, Sessions | Implemented (narratives not yet shown in the console) |
| Alerts | AI flags (hate speech, harassment, incitement) and keyword watchlists; severity 0 to 100; grouping per signal, type and day; triage; email at medium and above | Alerts, Watchlists | Implemented and verified (duplicate emails possible, US-ALR-06) |
| Dashboard | Indicators, signal field, recent news and posts, running flow | Dashboard | Partly implemented (fixed values, Section 4.4) |
| Analytics | Keywords, platforms, engagement, sentiment trend; authors and timeline in the API | Analytics | Implemented (period fixed at 7 days in the console) |
| Reports | Four templates (Session Summary, Signal Analysis, Sentiment, Trend) in PDF, CSV or JSON | Reports | Implemented |
| Users and roles | Four roles with module and action permissions | Users | Implemented |
| System | Service status and resource metrics in the API (Administrators) | System | API implemented; console page shows fixed values |

## 4.2 Phase II additions

| Addition | What Phase II delivers | Status on 2 December 2026 | Depends on |
|:-------------------------|:--------------------------------------------------|:------------------------------|:---------------|
| Facebook collection | Public posts matching the signals, analysed like other posts (US-PLT-01) | Planned | Written confirmation (B-04); DPIA (D-06) |
| YouTube collection | Public videos matching the signals, within the API quota (US-PLT-02) | Planned | B-04; D-06 |
| TikTok collection | Public videos matching the signals (US-PLT-03) | Planned | B-04 (the TikTok Research API does not admit commercial entities or list Nigeria); D-06 |
| Deep Trace | Author-network analysis of collected posts; author indicators and threads only if enrichment is approved (US-DTR-01 to US-DTR-05) | Planned. Today a preview with static sample data; enrichment switched off platform-wide | DPIA approval of profiling (D-06); design approval (B-01); platform terms (B-04) |
| Console completion | The gaps of Section 4.4 | Planned | — |
| Production on NITDA infrastructure | Installation with the deploy kit on NITDA's VM(s) in Nigeria (US-OPS-01); news, social data and AI through the BeeSoft Social API with a production client key issued by BeeSoft, on BeeSoft's provider accounts; alert emails from NITDA's own email account (C-08 P5). Issue 1.0's "NITDA's own provider accounts" is superseded (CL-44) | Kit implemented and verified on a local production-mode stack; production not yet provided | NITDA ITD (B-02; outbound rule to the BeeSoft Social API); NITDA–BeeSoft processor agreement (C-08); DPO decision on production data in transit through Finland (D-06); cost (A-06) |
| AI continuity and fairness | Default model changed on 22 November 2026, after evaluation, before the AI provider (C-08 P1) shut down the model Phase I used on 1 December 2026; since CL-46 the model is named by the BeeSoft Social API's alias (`bsa-ai-1`, the same model; B-05); fairness work (US-AIQ-02, US-AIQ-03) | Default changed 22 November 2026 after evaluation; the evaluation of 2 December 2026 through the BeeSoft Social API gave the same label as the baseline for 80 of 80 seed posts; fairness targets not yet met by any model evaluated | B-05; Product Owner decision if targets stay unmet |
| Integration through the BeeSoft Social API | News, social data and AI analysis through one BeeSoft service; Sentinel holds no provider key; neutral errors; one status entry; enrichment refused by the service (C-02 CL-42 to CL-50) | Implemented and verified locally (1 to 2 December 2026); not deployed: staging still runs the earlier release | Notice N-01 to the Desk Officer (C-08 §6.1); the rollout gates; for production, the dependencies of "Production on NITDA infrastructure" |

## 4.3 Compliance features already built

| Feature | Status | Evidence |
|:----------------------------------------------------------|:-----------------------------|:------------------------|
| Two-step sign-in (authenticator app), required for Administrators, optional for others; 10 recovery codes; lock after 5 wrong codes; reset by an Administrator | Implemented and verified | 17-check sign-in run (C-05); tests |
| Audit trail of sign-ins, changes, exports and downloads; append-only with database triggers; hash-chain seals every 10 minutes checked by `verify_audit_chain`; kept 400 days; Audit Log page and CSV export | Implemented and verified | Tests; PostgreSQL trigger check (C-05) |
| Password policy (at least 12 characters); a password change revokes every refresh token, so every session, the current one included, ends when its access token expires (within 1 hour); sign-out revokes the refresh token on the server and is audited; rate limits on sign-in and unauthenticated calls | Implemented (rate limits not yet tested) | Tests |
| Retention purge of collected data (period set by the DPO); erasure and suppression of an author (a suppressed author's posts are also kept out of the run's later steps, so their text never reaches the AI service) | Implemented and verified (erasure does not yet reach derived excerpts, A-05 F-05) | Tests |
| Enrichment switch: author profiling off until the DPIA approves it, both for the flows' enrichment step and for "Enrich Signal" (the server refuses it with HTTP 409 and queued enrichment tasks skip); since CL-42 the BeeSoft Social API also refuses enrichment for every client | Implemented and verified (A-05 F-01, closed 22 November 2026); the service's refusal verified locally (2 December 2026) | Tests; verification record of 2 December 2026 |
| Data minimisation: AI requests carry post text and platform only, with no author field; since CL-45 also without the social data provider's "@author on X" (or Instagram) title line, which the BeeSoft Social API removes and the platform drops before any AI request (this also covers posts stored earlier). **Correction to issue 1.0**, which said the handle was never sent: until CL-45 it reached the AI provider inside the post text through that line. Alert emails carry no post text or author | Implemented and verified locally (2 December 2026: 0 of 427 posts began with the title line); staging still runs the earlier release | Tests; verification record of 2 December 2026 |
| Output safety: PDF text escaped; CSV formula cells neutralised; report generation checks session ownership | Implemented and verified | Tests |
| Production settings and deploy kit: hardened containers, own front door with HTTPS and security headers (including a Content-Security-Policy), encrypted backups (in production from the first backup) with a restore test, an SBOM per image per release | Implemented and verified on a local production-mode stack | C-05, C-04, D-12 |
| AI evaluation harness: accuracy, benign flags, fairness, discovery quality, repeatability, drift; since CL-46 it evaluates a model alias through the BeeSoft Social API | Implemented and verified | Evaluation runs of 22 November 2026 and, through the BeeSoft Social API, of 2 December 2026 (B-05) |
| AI traceability: every stored AI result records what produced it; since CL-46 the service, the task, the model alias and the alias's build | Implemented; verified locally (2 December 2026) | Tests; verification record of 2 December 2026 |
| Stored provider data: new posts and articles keep only the service name and the request ID, not the provider's full record (CL-45); a clean-up command for records stored earlier (`scrub_integration_history`, dry run by default; not applied anywhere) | Implemented and verified locally (2 December 2026) | Tests; verification record of 2 December 2026 |

## 4.4 Console gaps to close in Phase II

The review of the console on 22 November 2026 found the following. Each is a Planned criterion in the story shown,
except the Deep Trace preview, which is kept as it is for now (US-DTR-01).

| Gap | Story |
|:----------------------------------------------------------------------------------------|:-----------|
| Actions are not hidden from roles that cannot use them (starting and stopping flows, terminating sessions, signal enrichment, report generation and download, Users and System pages); the server refuses them | US-CON-01 |
| Lists show only the first 20 items (the API ignores the page size the console asks for); the Reports page miscounts its pages | US-CON-02 |
| The Dashboard's sentiment split (fixed at 22/35/43) and trend figures are fixed; the platform split is estimated | US-CON-03, US-DSH-01 |
| The System page shows fixed illustrative values and is shown to every role | US-SYS-01 |
| The Deep Trace preview has no preview label; its sample records name real public figures with illustrative threat levels; several controls do nothing; its avatar images load from an external service (DiceBear) in the viewer's browser. Kept as it is for now; BeeSoft recommends a change (decision: BeeSoft and the Product Owner) | US-DTR-01 |
| "Stop Flow" on Flow Control stops only the display; the flow keeps running | US-FLW-04 |
| Session detail shows no error for a failed flow, counts the duration to the present, and shows only the emotion part of the summary; there is no export | US-FLW-05, US-SES-02 to US-SES-04 |
| Signals: the platform filter has no effect, "Clear filters" leaves the emotion filter, the "Engagement" figure is the relevance score multiplied by 100 twice, and likes, shares and comments are estimated | US-SIG-01, US-SIG-02 |
| Signal enrichment and report download fail silently; a failed action on a user's page replaces the page | US-CON-04 |
| The alert date filter "Past 7 days" selects a single day | US-ALR-01 |
| Alert emails can be sent twice when several flags join an alert before its first email is sent | US-ALR-06 |
| The watchlist form checks regular expressions by the browser's rules, not the server's, and does not clear emptied fields | US-ALR-04 |
| The create-user dialog falls back to a fixed list of roles when they fail to load from the server, and does not report a failed role assignment (its 8-character check and its promise of an email were corrected on 22 November 2026) | US-USR-02 |
| There is no inactivity time-out (sign-out has ended the session on the server since 22 November 2026) | US-AUTH-04 |
| The sign-in fields and many icon-only buttons have no accessible names | US-CON-05 |
| The analytics period is fixed; the top-bar time-range selector does nothing | US-ANL-02 |

## 4.5 Candidate items for the Product Owner's decision

The Phase I reports placed these in Phase II (A-05 G-06). They are **not in the baseline** unless the Product Owner adds
them, through the change log (C-02). BeeSoft's view is given for each.

| Candidate | BeeSoft's view |
|:----------------------------------------|:-----------------------------------------------------------------|
| Boolean queries (AND, OR, NOT) in directed flows | Should: the social data provider's X search (C-08 P2), which the BeeSoft Social API passes the query to, accepts advanced operators; each new platform route must be checked (B-04). |
| Language detection at ingestion, with a language filter | Should: it would show which posts are outside the evaluated languages (US-AIQ-05). |
| Hourly schedules for crisis periods | Should: today the shortest cadence is daily; more runs mean more provider cost (A-06). |
| Trend detection over time (rising signals) | Should: sentiment trends exist; a rising-volume indicator per signal would support A-07 K1. |
| Entity monitoring | Could: narrative analysis already extracts entities per session. |
| Misinformation flagging with fact-checking services | Could: needs a fact-checking source, its terms and an annotation workstream. |
| Post-level geolocation filter | Not proposed: post locations are personal data; any such feature needs the DPIA's approval. |
| LinkedIn | Not proposed: not in the checklist's platform list (B-04). |

\newpage

# 5. Epics and user stories

| Epic | Module | Stories |
|:------|:----------------------------------------------|:------|
| 5.1 | Console-wide behaviour (CON) | 6 |
| 5.2 | Sign-in (AUTH) | 5 |
| 5.3 | Account & security (ACC) | 5 |
| 5.4 | Dashboard (DSH) | 4 |
| 5.5 | Sentinel Flows (FLW) | 6 |
| 5.6 | Schedules (SCH) | 5 |
| 5.7 | Listening sessions (SES) | 4 |
| 5.8 | Signals (SIG) | 4 |
| 5.9 | Alerts and watchlists (ALR) | 7 |
| 5.10 | Analytics (ANL) | 3 |
| 5.11 | Reports (RPT) | 4 |
| 5.12 | Deep Trace (DTR), Phase II | 5 |
| 5.13 | Users and roles (USR) | 7 |
| 5.14 | Audit Log (AUD) | 3 |
| 5.15 | System (SYS) | 2 |
| 5.16 | Platforms (PLT), Phase II | 6 |
| 5.17 | Data protection (DPR) | 6 |
| 5.18 | AI quality and oversight (AIQ) | 5 |
| 5.19 | Operations (OPS) | 4 |

## 5.1 Console-wide behaviour

**US-CON-01 See only what my role allows**\
Role: any user · Priority: Must · Status: Partly implemented · B-06: FR-01, FR-76

As a user, I want the console to show me only the pages and actions my role allows, so that I do not attempt actions
that will be refused and see nothing I am not entitled to.

- Given I am a Viewer, when I open Flow Control, Session detail or Signal detail, then no "Start Flow", "Stop Flow",
  "Terminate" or "Enrich Signal" action is offered. (Planned)
- Given I am not an Administrator, then the menu shows neither Users nor Audit Log, and if I open the Users, Audit Log
  or System page directly, it says "Administrators only" and requests no data. (Audit Log: implemented. Users and
  System: Planned.)
- Given any role, when the API receives an action the role lacks, then it refuses it with HTTP 403 and the audit trail
  records the attempt as "denied". (Implemented and verified)

**US-CON-02 Page through every list**\
Role: any user · Priority: Must · Status: Planned · B-06: FR-02, IR-05

As a user, I want every list to let me reach all its items, so that no session, signal, alert, schedule, watchlist,
user or report is hidden beyond the first page.

- Given more items than fit on one page, when I open Sessions, Signals, Alerts, Schedules, Watchlists, Users or
  Reports, then the page shows the total and lets me move between pages, and every item can be reached. (Planned)
- Given a list request with a page size of up to 100, then the API returns that many items. (Planned; the audit trail
  already accepts up to 200.)

**US-CON-03 Real data only**\
Role: any user · Priority: Must · Status: Planned · B-06: FR-03

As a user, I want every figure on screen to come from stored data, and anything illustrative to be labelled, so that I
never brief management on invented numbers.

- Given the Dashboard, then the dominant sentiment, any change figures and the split of posts by platform come from
  stored analysis and posts, and none is a fixed value. (Planned)
- Given the System page, then it either shows live data or is labelled as illustrative. (Planned)
- Given the Deep Trace preview, then it is labelled as sample data. (Recommended by BeeSoft; the Phase I page is kept
  as it is for now; decision: BeeSoft and the Product Owner, US-DTR-01)

**US-CON-04 See the outcome of my actions**\
Role: any user · Priority: Should · Status: Partly implemented · B-06: FR-04

As a user, I want to see whether each action worked, so that I do not assume something happened when it did not.

- Given any action, then the console shows success or the server's error message. (Implemented for most actions)
- Given "Enrich Signal" or a report "Download" fails, then I see the reason. (Planned)
- Given an action on a user's page fails, then the page stays and shows the error. (Planned)

**US-CON-05 Use the console with a keyboard and a screen reader**\
Role: any user · Priority: Should · Status: Planned · B-06: NFR-49

As a user with a disability, I want the console to meet WCAG 2.1 Level AA, so that I can work with a keyboard or a
screen reader.

- Given the sign-in page, then the email and password fields have labels that a screen reader announces. (Planned)
- Given any icon-only button, then it has an accessible name. (Planned)
- Given an automated accessibility check of every page and a keyboard-only walk-through, then no Level AA failure is
  open at UAT, or each is recorded with a fix date. (Planned)

**US-CON-06 Light or dark display**\
Role: any user · Priority: Could · Status: Implemented · B-06: FR-05

As a user, I want to choose a light or dark display, so that I can read the console comfortably.

- Given the theme menu, when I choose Light, Dark or System, then the console changes accordingly.

## 5.2 Sign-in

**US-AUTH-01 Sign in**\
Role: any user · Priority: Must · Status: Implemented and verified · B-06: FR-06, FR-07

As a NITDA user, I want to sign in with my email address and password, so that I can use the console under my role.

- Given an active account without two-step sign-in, when I enter the correct email and password and select "Access
  Command Center", then the Dashboard opens.
- Given a wrong email or password, then sign-in is refused with a message that does not say which was wrong, and the
  audit trail records a failed sign-in.
- Given the sign-in page, then it states "Authorised users only. Activity on this system is logged and monitored."

**US-AUTH-02 Two-step sign-in for Administrators**\
Role: Administrator · Priority: Must · Status: Implemented and verified · B-06: FR-08, FR-10

As an Administrator, I must confirm each sign-in with a code from an authenticator app, so that a stolen password alone
cannot open an administrator account.

- Given an Administrator not yet enrolled, when the password is correct, then "Set up two-step sign-in" shows a QR code
  and the key, and no session starts until a valid 6-digit code is entered.
- Given enrolment succeeds, then "Save your recovery codes" shows 10 codes once, with copy and download, and "Continue
  to the command center" is enabled only after I tick "I have saved these codes somewhere safe."
- Given an enrolled user, when the password is correct, then "Two-step verification" asks for the 6-digit code before
  the console opens.
- Given 5 wrong codes, then the second step is locked for 15 minutes. Given the step is left for more than 5 minutes,
  then I am returned to the password step with "That sign-in step expired. Please enter your password again."

**US-AUTH-03 Sign in with a recovery code**\
Role: any enrolled user · Priority: Must · Status: Implemented and verified · B-06: FR-09, FR-10

As a user who has lost my phone, I want to sign in with a recovery code, so that I am not locked out.

- Given the code step, when I choose "Use a recovery code instead" and enter an unused code, then I am signed in and
  that code can no longer be used.
- Given a code already used, then it is refused.
- Given I have no codes left, then an Administrator can reset my two-step sign-in (US-USR-05).

**US-AUTH-04 Session expiry and sign-out**\
Role: any user · Priority: Must · Status: Partly implemented · B-06: FR-12, NFR-29

As a user, I want my session to end safely, so that an unattended or shared browser does not stay signed in.

- Given my access token has expired (after 1 hour) and my refresh token is valid (1 day), when the console calls the
  API, then the token is renewed without interrupting me. (Implemented)
- Given the renewal fails, then I return to the sign-in page with "Your session has expired. Please log in again."
  (Implemented)
- Given I select "Logout", then the console discards my tokens and the server revokes my refresh token, so it can no
  longer be used, and the audit trail records the sign-out. (Implemented and verified, 22 November 2026)
- Given I leave the console idle for the period set in B-03, then I am signed out. (Planned)
- Given the server answers "permission denied", then the console says so and does not renew the token. (Planned)

**US-AUTH-05 Protection against password guessing**\
Role: Administrator · Priority: Must · Status: Implemented · B-06: FR-11

As an Administrator, I want sign-in attempts limited, so that passwords cannot be guessed at speed.

- Given more than 10 sign-in attempts in one minute from one client, then further attempts are refused (HTTP 429)
  until the minute has passed.
- Given more than 10 two-step attempts in one minute, then they are refused likewise; every other unauthenticated call
  is limited to 30 a minute.

## 5.3 Account & security

**US-ACC-01 See and correct my profile**\
Role: any user · Priority: Should · Status: Partly implemented · B-06: FR-13

As a user, I want to see my name, email address, role and two-step status and correct my name, so that my account is
accurate.

- Given Account & security, then "Profile" shows my name, email address and role, and "Two-step sign-in" shows On or
  Off. (Implemented)
- Given I change my first or last name and save, then the change is stored; my email address and role cannot be changed
  here. (Back end implemented and verified; console Planned)

**US-ACC-02 Change my password**\
Role: any user · Priority: Must · Status: Implemented and verified · B-06: FR-14, FR-12

As a user, I want to change my password, so that I can keep my account secure.

- Given I enter my current password and a new password twice, when the new one has at least 12 characters, is not a
  common password, is not all digits and is not close to my name or email address, then it is saved and "Password
  changed." is shown.
- Given the new password breaks a rule, or the two entries differ, then the change is refused with the reason.
- Given the change succeeds, then every refresh token of mine is revoked, so every session of mine, the current one
  included, ends when its access token expires (within 1 hour); the console asks me to sign in again at once (the
  last part Planned).

**US-ACC-03 Turn on two-step sign-in**\
Role: Viewer, Analyst, Operator · Priority: Should · Status: Implemented and verified · B-06: FR-15

As a user whose role does not require it, I want to turn on two-step sign-in, so that my account is better protected.

- Given two-step sign-in is Off, when I select "Set up", scan the QR code and enter a 6-digit code, then it turns On and
  I see 10 new recovery codes once.

**US-ACC-04 Turn off two-step sign-in**\
Role: Viewer, Analyst, Operator · Priority: Could · Status: Implemented and verified · B-06: FR-15

As a user whose role does not require it, I want to turn two-step sign-in off, so that I can change my authenticator
app.

- Given it is On, when I enter my password and a current code and select "Turn off", then it turns Off.
- Given my role requires it, then "Turn off" is not offered, and the server refuses the request.

**US-ACC-05 Replace my recovery codes**\
Role: any enrolled user · Priority: Should · Status: Implemented and verified · B-06: FR-16

As a user with two-step sign-in, I want new recovery codes, so that I can replace codes I have used or lost.

- Given two-step sign-in is On, when I enter a current code and select "Replace codes", then I see 10 new codes once and
  the old ones stop working.

## 5.4 Dashboard

**US-DSH-01 Headline indicators**\
Role: Viewer and above · Priority: Must · Status: Partly implemented · B-06: FR-17

As a reader, I want headline indicators when I open the console, so that I see the state of monitoring at a glance.

- Given the Dashboard, then "Active Sessions" and "Signals Detected" show the stored counts. (Implemented)
- Given the Dashboard, then "Dominant Sentiment" is computed from stored sentiment analysis, and the platform card shows
  the stored split of posts by platform. (Planned: today the sentiment split is fixed and the platform split estimated.)
- Given a change figure ("from last period") is shown, then it is computed against a stated period; otherwise it is
  not shown. (Planned)

**US-DSH-02 Field of recent signals**\
Role: Viewer and above · Priority: Should · Status: Implemented · B-06: FR-18

As a reader, I want to see the latest signals at a glance, so that I notice what the platform is tracking.

- Given the Dashboard, then the 20 most recent signals appear in the "Spatial Signal Field", coloured by sentiment, with
  a legend; selecting one opens its signal; the full-screen view closes with Escape.

**US-DSH-03 Recent news and posts**\
Role: Viewer and above · Priority: Should · Status: Implemented · B-06: FR-19, FR-23

As a reader, I want the newest articles and posts on the Dashboard, so that I can follow what is being said now.

- Given the Dashboard, then "Recent News" and "Recent Posts" list the 10 newest items of the last 24 hours, each
  opening its source. (Implemented)
- Given I focus on or hover over a feed, then it stops scrolling; given my system asks for reduced motion, then it does
  not scroll. (Implemented)
- Given news content is shown, then the news attribution is shown with it: "News: BeeSoft Social API" (CL-47, which
  supersedes the news provider's own attribution shown from 22 November 2026). BeeSoft holds the news licence (C-08 P3)
  and is responsible for the attribution its plan requires; BeeSoft to confirm that its plan permits this wording.
  (Implemented; not yet deployed; for PDF reports see US-RPT-01)

**US-DSH-04 A running flow at a glance**\
Role: any user · Priority: Should · Status: Partly implemented · B-06: FR-20

As a user, I want to see a running flow's progress from any page, so that I know when its results are ready.

- Given a flow I started in this browser, or reopened from Session detail with "View Flow", is running, then the top
  bar shows its current step, progress percentage and counts of articles, posts and signals, refreshed every 3
  seconds, and "View Flow" opens a full-screen view of its stages. (Implemented)
- Given I reload the page, then the console still follows the running flow. (Planned: today a reload loses it until I
  reopen it from Session detail.)

## 5.5 Sentinel Flows

**US-FLW-01 Start an Autonomous Sentinel Flow**\
Role: Operator · Priority: Must · Status: Implemented · B-06: FR-22 to FR-24, FR-26 to FR-28

As an Operator, I want to start a flow from the news, so that the platform finds current topics and collects and
analyses the public posts about them.

- Given I hold *flows: initiate_flow*, when I tick at least one of the eight categories in "Start Autonomous Sentinel
  Flow" and select "Start Flow", then a listening session and its flow are created and the flow starts on the worker.
- Given the categories, then they are the eight neutral values (politics, economy, security, social, technology,
  sports, entertainment, other), and each ticked category filters the news fetched (since CL-48; economy, security and
  social were silently ignored before). (Implemented)
- Given no category is ticked, then "Start Flow" is disabled and "Select at least one category" is shown.
- Given the flow runs, then it ingests Nigerian news, creates up to 10 keyword and 10 hashtag signals with the AI (or up
  to 10 from news titles if the AI fails), searches each signal on X and Instagram, stores each new post once, checks
  it against the watchlists, and analyses sentiment, emotion, content flags and narratives. An article without full
  text is used through its description (CL-49).
- Given news for one category cannot be fetched through the BeeSoft Social API, then the failure is recorded in the
  flow's errors and the other categories continue.

**US-FLW-02 Start a Directed Sentinel Flow**\
Role: Operator · Priority: Must · Status: Implemented · B-06: FR-25 to FR-28, NFR-03

As an Operator, I want to start a flow from my own keywords and hashtags, so that I can monitor a specific topic.

- Given I hold *flows: initiate_flow*, when I add at least one keyword or #hashtag in "Define Keywords" and select
  "Start Flow", then a session and its flow start, each keyword or hashtag becomes a signal, and the flow searches,
  stores and analyses posts as in US-FLW-01, without the news steps.
- Given no keyword has been added, then "Start Flow" stays disabled with "Add at least one keyword to start".
- Given more than 20 keywords and hashtags, then the flow is refused with the limit stated. (Planned, if the Product
  Owner agrees the limit in B-06 NFR-03)

**US-FLW-03 Follow a flow's progress**\
Role: any user · Priority: Must · Status: Implemented · B-06: FR-29, FR-20

As a user, I want to follow a flow while it runs, so that I know what it has collected and when it ends.

- Given a flow is running, then I see its status, current step, completed steps, progress percentage and counts of
  what it has collected, updated while it runs.
- Given the flow ends, then its status shows completed, failed or cancelled and the updates stop.

**US-FLW-04 Terminate a flow**\
Role: Operator · Priority: Must · Status: Partly implemented · B-06: FR-30

As an Operator, I want to stop a flow that is no longer needed or is stuck, so that it stops using provider budget.

- Given a pending or running flow and *flows: cancel_flow*, when I select "Terminate" in Session detail and confirm,
  then the flow stops before its next step, its status becomes cancelled and the reason is recorded. (Implemented)
- Given a completed, failed or cancelled flow, then termination is refused. (Implemented)
- Given I select "Stop Flow" on Flow Control, then the flow itself is terminated as above. (Planned: today "Stop Flow"
  only stops the display and the flow keeps running.)

**US-FLW-05 See why a flow failed**\
Role: Operator · Priority: Should · Status: Partly implemented · B-06: FR-31, NFR-17

As an Operator, I want to see where and why a flow failed, so that I can fix the cause or tell ITD.

- Given the BeeSoft Social API fails for one keyword, category or platform, then the step records the error and
  continues with the rest. (Implemented)
- Given any error from the BeeSoft Social API, then the flow's errors and the system status name the BeeSoft Social API
  in fixed neutral wording and never a provider; the service's own message goes only to the log (CL-42). (Implemented)
- Given a required step fails, then the flow is marked failed with the step and the message. (Implemented)
- Given a failed flow, when I open its session, then I see the failed step and the message. (Planned)

**US-FLW-06 No stuck or repeated flows**\
Role: Operator · Priority: Should · Status: Partly implemented · B-06: FR-32

As an Operator, I want flows never to run twice or stay "running" for ever, so that results and costs are as expected.

- Given a flow's task is delivered twice, then the flow runs once. (Implemented)
- Given a flow is left "running" by a worker restart or by passing the worker timeout (3,600 seconds), then it is marked
  failed automatically with the reason. (Planned: the platform's stale-flow clean-up, corrected on 22 November 2026,
  marks flows still running after 24 hours as failed, but nothing runs it automatically yet; meanwhile an Operator
  terminates such a flow on its session page.)
- Given a request to the BeeSoft Social API, then it ends within a bounded time (the platform's time-outs: 75 seconds
  for news and social search, 330 seconds for AI and 210 seconds for enrichment, each the service's own time budget
  plus 30 seconds), instead of waiting up to 30 minutes for a provider, as the earlier release could (CL-49).
  (Implemented)

## 5.6 Schedules

**US-SCH-01 Create a recurring schedule**\
Role: Operator · Priority: Must · Status: Implemented · B-06: FR-33

As an Operator, I want to schedule a flow daily, weekly or monthly, so that monitoring continues without my starting
each run.

- Given I hold *flows: schedule_flow*, when I complete "New Schedule" (name; flow type; categories and news keywords,
  or keywords and hashtags; platforms; frequency; time of day in UTC; day of week or day of month; overlap policy;
  optional country and limits) and select "Create schedule", then the schedule is saved with its next run.
- Given a monthly schedule, then the day of month is limited to 1 to 28; given a weekly one, a day of week is required.
- Given an autonomous schedule without categories or news keywords, or a directed one without keywords or hashtags,
  then it is refused with the reason.

**US-SCH-02 Edit or delete a schedule**\
Role: Operator · Priority: Must · Status: Implemented · B-06: FR-34

As an Operator, I want to change or remove a schedule, so that monitoring follows current priorities.

- Given I change the frequency, time or day, then the next run is recomputed.
- Given I delete a schedule and confirm, then no further runs occur and its past runs stay in history.

**US-SCH-03 Pause and resume**\
Role: Operator · Priority: Must · Status: Implemented · B-06: FR-35

As an Operator, I want to pause a schedule and resume it later, so that I can stop runs for a time without losing the
set-up.

- Given an active schedule, when I select "Pause", then no run occurs until I select "Resume", which sets a new next
  run.

**US-SCH-04 Run a schedule now**\
Role: Operator · Priority: Should · Status: Implemented · B-06: FR-36, FR-37

As an Operator, I want to run a schedule at once, so that I get fresh results without waiting for its next run.

- Given a schedule, when I select "Run Now", then I see whether the run was queued (with its execution ID), skipped
  (with the reason: paused, previous run still active under "Skip if running", or invalid configuration) or failed.
- Given the run starts, then its session is named after the schedule with the date and time in UTC.

**US-SCH-05 See schedules and their runs**\
Role: Viewer and above · Priority: Should · Status: Partly implemented · B-06: FR-38, FR-37

As a user, I want to see each schedule's cadence and runs, so that I know what is monitored and when.

- Given Schedules, then I can filter by type, cadence and status, search by name, and see next and last runs.
  (Implemented)
- Given a schedule's "History" tab, then I page through its runs, 20 a page, with status, start, duration and progress.
  (Implemented)
- Given I select a run in the history, then that run's session opens. (Planned)
- Given the worker was down when a run was due, then the missed run is skipped, not replayed. (Implemented)

## 5.7 Listening sessions

**US-SES-01 List listening sessions**\
Role: Operator and Administrator; Viewer and Analyst per decision · Priority: Must · Status: Implemented; NITDA
decision · B-06: FR-39

As a user, I want to list the monitoring runs and filter them, so that I can find the run I need.

- Given Sessions, then I see sessions newest first with status and counts of articles and posts, and I can filter by
  status and flow type. (Implemented)
- Given I am below Administrator, then I see the sessions I started, including the runs of my schedules. (Implemented)
- Which sessions Viewers and Analysts see follows the decision of Section 3.3. (NITDA decision)

**US-SES-02 Session detail**\
Role: as US-SES-01 · Priority: Must · Status: Partly implemented · B-06: FR-40

As a user, I want one page that summarises a run, so that I can brief on it.

- Given a session, then I see its information (flow type, status, created by, times), content counts and emotion
  summary. (Implemented)
- Given a completed session, then the duration shown runs from start to completion. (Planned)
- Given a session, then I also see its sentiment, narratives, themes and entities, alerts and top posts. (Planned)

**US-SES-03 Browse a session's articles and posts**\
Role: as US-SES-01 · Priority: Should · Status: Partly implemented · B-06: FR-41, FR-42

As an Analyst, I want to read what a run collected, so that I can check the evidence behind its results.

- Given a session, then I can page through its articles and posts, with links to their sources. (Planned)
- Given the posts list in the API, then I can filter by platform, author, text, date range, session and signal.
  (Implemented)

**US-SES-04 Export a session's data**\
Role: Analyst and above · Priority: Should · Status: Partly implemented · B-06: FR-43

As an Analyst, I want to export a session's posts, articles or signals, so that I can work on them for a briefing.

- Given I hold *reporting: export* and may see the session, when I choose CSV (posts, articles or signals) or JSON
  (everything), then a file downloads. (Back end implemented; console Planned)
- Given the CSV file is opened in a spreadsheet, then no cell runs as a formula. (Implemented and verified)
- Given an export, then the audit trail records it. (Implemented)

## 5.8 Signals

**US-SIG-01 Find signals**\
Role: Viewer and above · Priority: Must · Status: Partly implemented · B-06: FR-44

As a reader, I want to search and filter signals, so that I find the topics I follow.

- Given Signals, then I can search by keyword, filter by sentiment and emotion, and see totals by sentiment and the
  average relevance. (Implemented)
- Given I filter by platform, then only signals with posts on that platform remain. (Planned)
- Given I select "Clear filters", then every filter resets. (Planned)
- Given a signal card, then "Engagement" shows the engagement of its posts. (Planned)

**US-SIG-02 Understand a signal**\
Role: Viewer and above · Priority: Must · Status: Partly implemented · B-06: FR-45

As a reader, I want a signal's sentiment, emotion and posts in one place, so that I understand what people are saying.

- Given a signal, then I see its sentiment breakdown with sample positive and negative posts, its emotion breakdown, its
  top posts with links to the platform, and related signals with the reason. (Implemented)
- Given its likes, shares, comments and platforms, then they come from the stored posts. (Planned: today they are
  estimated or fixed.)

**US-SIG-03 Archive and re-activate a signal**\
Role: Operator · Priority: Could · Status: Partly implemented · B-06: FR-46

As an Operator, I want to archive signals no longer of interest, so that lists stay relevant.

- Given I hold *signals: archive*, when I archive a signal, then its status becomes archived; with *signals: activate*
  I can make it active again. (Back end implemented; console Planned)

**US-SIG-04 Request enrichment of a signal**\
Role: Analyst · Priority: Could · Status: Partly implemented; NITDA decision · B-06: FR-47, FR-91

As an Analyst, I want to request author profiles and threads for a signal, once this is approved, so that I can
understand who drives it.

- Given author enrichment is switched off (the default until the DPIA approves it), then the server refuses the request
  with HTTP 409 without calling the BeeSoft Social API, and enrichment tasks already queued are skipped. (Implemented
  and verified, 22 November 2026; A-05 F-01 closed)
- Given author enrichment is switched off, then "Enrich Signal" is not offered. (Planned: today the button is shown and
  the refusal is not displayed, US-CON-04.)
- Given enrichment is approved and switched on, when I select "Enrich Signal", then the enrichment is queued and I see
  the result or the error. (NITDA decision; the BeeSoft Social API, which refuses enrichment for every client today,
  would then also have to grant it to the production client key.)

## 5.9 Alerts and watchlists

**US-ALR-01 Alert queue**\
Role: Viewer and above (triage: Analyst) · Priority: Must · Status: Partly implemented · B-06: FR-52

As an Analyst, I want flagged content grouped into alerts ordered by severity, so that I deal with the most serious
first.

- Given Alerts, then I see the counts per severity band and a queue sorted by severity, with flag type, signal,
  session, day, number of flags and status. (Implemented)
- Given filters by status, flag type, minimum severity and date, and a search by signal or session, then the queue
  narrows accordingly. (Implemented)
- Given more alerts than one page, then I can page through them all; given "Past 7 days", then the alerts of all 7
  days are shown. (Planned)

**US-ALR-02 Alert detail**\
Role: Viewer and above · Priority: Must · Status: Implemented · B-06: FR-53

As an Analyst, I want to see everything behind an alert, so that I can judge it.

- Given an alert, then I see its severity out of 100 and its band, flag counts by source, the last band emailed, the
  triage log and its flags with severity, source, confidence, post excerpt, author, platform and matched terms, 20 a
  page.

**US-ALR-03 Triage an alert**\
Role: Analyst · Priority: Must · Status: Implemented · B-06: FR-54

As an Analyst, I want to acknowledge, resolve or dismiss alerts, so that the team knows what has been handled.

- Given a new alert and *alerts: acknowledge_alert*, when I select "Acknowledge", then its status becomes acknowledged,
  with my name and the time.
- Given an open alert, when I select "Resolve" with an optional note, then it is resolved with my name, the time and the
  note; when I select "Dismiss" and confirm, then it leaves the queue as not actionable.
- Given a resolved or dismissed alert, then it cannot be reopened. Given a Viewer, then the triage buttons are not
  offered and the server refuses them.

**US-ALR-04 Manage keyword watchlists**\
Role: Operator · Priority: Must · Status: Partly implemented · B-06: FR-55, FR-49

As an Operator, I want to define words and patterns to watch for, so that matching posts are flagged as they are
collected.

- Given *alerts: manage_watchlist*, when I create a watchlist with a unique name, keywords or regular expressions, a
  flag type, a base severity from 0 to 100, optional notification emails and "Active", then every post stored from then
  on is checked against it. (Implemented)
- Given an invalid regular expression or email address, then the server refuses it with the reason. (Implemented)
- Given the form checks a regular expression, then it applies the server's rules. (Planned)
- Given I empty a field when editing, then it is saved empty. (Planned)
- Given a watchlist entry written as "@handle", then it also matches the posts of that author (since CL-45).
  (Implemented)

**US-ALR-05 Know when new alerts arrive**\
Role: any user · Priority: Should · Status: Implemented · B-06: FR-21

As a user, I want to see when new alerts arrive, so that I can act without refreshing pages.

- Given new alerts exist, then the "Alerts" menu item and the notification bell show their number, refreshed every 60
  seconds, and the bell lists up to 5, each opening its alert.

**US-ALR-06 Email for serious alerts**\
Role: alert recipient · Priority: Must · Status: Partly implemented · B-06: FR-56

As a named recipient, I want an email when an alert reaches medium severity or rises a band, so that I know without
watching the console.

- Given an alert reaches a severity of 40 or more, then an email goes to its watchlist's recipients (keyword alerts
  whose watchlists name recipients) or else to the platform's list. (Implemented and verified)
- Given the alert later rises to a higher band, then one more email is sent; exactly one email is sent for each band
  reached, and none again within the same band. (Planned: today the band emailed is recorded only after the email is
  sent, so several flags joining an alert before then can each queue an email; C-01 KD-09.)
- Given any alert email, then it carries the severity and band, flag type, day, number of flags, signal keyword or
  session name and alert ID, and no post text and no author. (Implemented and verified)

**US-ALR-07 Automatic flagging and scoring**\
Role: Analyst · Priority: Must · Status: Implemented and verified · B-06: FR-48 to FR-51

As an Analyst, I want possibly harmful posts flagged and scored automatically, so that I can review them in order of
seriousness.

- Given the AI gives a probability of 0.5 or more for hate speech, harassment or incitement on a post, then a content
  flag is raised on that post with its confidence and the model's reason.
- Given a stored post matches an active watchlist, then a keyword flag is raised with the matched terms.
- Given flags, then each gets a severity from 0 to 100 (B-06 FR-50), and the flags of one signal, type and day form one
  alert whose severity is the highest of them.

## 5.10 Analytics

**US-ANL-01 See trends**\
Role: Viewer and above · Priority: Must · Status: Implemented · B-06: FR-57

As a reader, I want charts of volumes, platforms, keywords and sentiment, so that I see how discourse is moving.

- Given Analytics, then I see posts analysed, the average sentiment score, active keywords, the sentiment trend over 24
  hours and 7 days, the platform distribution, top keywords and the overall sentiment distribution.

**US-ANL-02 Choose the period**\
Role: Viewer and above · Priority: Should · Status: Partly implemented · B-06: FR-58

As a reader, I want to choose the period of the analytics, so that I can compare weeks and months.

- Given Analytics, when I choose a period of 1 to 90 days (sentiment trend up to 365), then every chart uses it. (Back
  end implemented; console Planned)
- Given the top-bar time-range selector, then it changes the period of the pages, or it is removed. (Planned)

**US-ANL-03 Engagement, authors and timeline**\
Role: Analyst · Priority: Could · Status: Partly implemented; NITDA decision · B-06: FR-59

As an Analyst, I want engagement by day, the content timeline and the most engaged authors, so that I see who and what
drives attention.

- Given Analytics, then I see engagement by day and the content timeline by hour or day. (Back end implemented;
  console Planned)
- Given the DPIA allows it, then I see the most engaged authors. (NITDA decision)

## 5.11 Reports

**US-RPT-01 Generate a report**\
Role: Analyst · Priority: Must · Status: Partly implemented · B-06: FR-60, FR-61

As an Analyst, I want to produce a report from a template, so that I can brief management.

- Given *reporting: generate_report*, when I choose a template (Session Summary, Signal Analysis, Sentiment Report,
  Trend Report), its required session, signal or number of days (1 to 365) and a format (PDF, CSV or JSON), and select
  "Generate", then the report is created. (Implemented and verified)
- Given a session I may not see (Section 3.3), then generation for it is refused. (Implemented and verified)
- Given a PDF report lists news articles, then it carries the same news attribution as the dashboard ("News: BeeSoft
  Social API", CL-47), or the wording BeeSoft's news plan requires. (Planned; A-05 F-07)

**US-RPT-02 Download a report**\
Role: Analyst · Priority: Must · Status: Partly implemented · B-06: FR-62

As an Analyst, I want to download finished reports, so that I can circulate them.

- Given a completed report, when I select "Download", then a file named after the report downloads and the audit
  trail records it. (Implemented)
- Given the download fails, then I see why. (Planned)

**US-RPT-03 Find reports**\
Role: Viewer and above · Priority: Should · Status: Partly implemented · B-06: FR-63

As a user, I want to list reports and filter them, so that I can find an earlier report.

- Given Reports, then I see reports with status, format, date, template, size and session, filtered by status and
  template; below Administrator, my own. (Implemented; paging as US-CON-02)
- Given a report is still being generated, then its status updates without reloading the page. (Planned)

**US-RPT-04 Safe report files**\
Role: Analyst · Priority: Must · Status: Implemented and verified · B-06: FR-64

As an Analyst, I want report files that cannot carry hidden code, so that opening them is safe.

- Given post text with markup or formula characters, when it appears in a PDF or CSV report, then it shows as text and
  does not run as markup or as a formula.

## 5.12 Deep Trace (Phase II)

**US-DTR-01 An honest preview**\
Role: any user · Priority: Must (recommended by BeeSoft) · Status: NITDA decision (BeeSoft and the Product Owner) ·
B-06: FR-65

As a user, I want the Deep Trace page to say plainly that it is a preview with sample data, so that no one mistakes it
for analysis of real people.

- Given Deep Trace before US-DTR-02 to US-DTR-04 are released, then every view carries "Preview: sample data".
- Given its sample records, then they are fictitious, with no real person's name and no risk or threat level for anyone.
- Given a control that does nothing yet (for example "Add Target", "Configure Alerts", "Pause Tracing"), then it is
  removed or disabled.

Today the page has no preview label; its sample records name real public figures with illustrative threat levels; and
its avatar images load from an external service (DiceBear) in the viewer's browser (A-05 F-02). The Phase I page is
kept as it is for now. BeeSoft recommends making this change before any further demonstration or UAT; decision:
BeeSoft and the Product Owner.

**US-DTR-02 Author network of a topic**\
Role: Analyst · Priority: Should · Status: Planned; NITDA decision · B-06: FR-66

As an Analyst, I want to see how the authors posting on a signal interact, so that I can understand how a narrative
spreads.

- Given the DPIA allows it and I choose a session or signal, then the network shows its authors as nodes and their
  mentions, replies, reposts and quotes as links weighted by count, filtered by platform and period.
- Given I select an author, then I see that author's collected posts in the session.

**US-DTR-03 Author indicators**\
Role: Analyst · Priority: Could · Status: Planned; NITDA decision · B-06: FR-67, FR-91

As an Analyst, I want reach indicators for the authors in a network, once approved, so that I can see which voices
travel furthest.

- Given the DPO has approved author enrichment and it is switched on, then each author in the network shows follower
  and following counts, verification and an influence score from 0 to 1.
- Given enrichment is off, then no indicator is fetched and the network uses collected posts only.

**US-DTR-04 Conversation context**\
Role: Analyst · Priority: Could · Status: Planned; NITDA decision · B-06: FR-68

As an Analyst, I want the replies around a widely discussed post, once approved, so that I can read the conversation.

- Given enrichment is on and a post has 5 or more replies, then its thread (replies and participants) can be shown.
- Given X threads, then they are shown only after a new provider route replaces the retired one.

**US-DTR-05 Safeguards on author analysis**\
Role: DPO · Priority: Must · Status: Partly implemented · B-06: FR-69, FR-91

As the DPO, I want author analysis bounded by the DPIA, so that profiling happens only as approved.

- Given `ENRICHMENT_ENABLED` is off (the default), then no path requests enrichment. (Implemented and verified for the
  flow step and, since 22 November 2026, for the signal action, US-SIG-04.)
- Given any client key, then the BeeSoft Social API refuses enrichment, so no request reaches the enrichment provider
  (C-08 P4) until the DPIA approves enrichment (CL-42). (Implemented and verified locally, 2 December 2026: refused
  with HTTP 403)
- Given Deep Trace data, then it is deleted with its session at the end of the retention period and by an author's
  erasure. (Implemented for profile enrichment)
- Given any person shown in Deep Trace, then no score or label is presented as a risk or threat assessment unless the
  DPIA approves it. (Planned for the Phase II Deep Trace; for the Phase I preview see US-DTR-01)
- Given an enrichment request, then the audit trail records it. (Implemented)

## 5.13 Users and roles

**US-USR-01 See user accounts**\
Role: Administrator · Priority: Must · Status: Implemented and verified · B-06: FR-70

As an Administrator, I want to see who has access, so that I can keep accounts under control.

- Given Users, then I can search accounts and filter them by active status, and open each to see email address, names,
  role level, joined, last sign-in and two-step status.
- Given a user who is not an Administrator, then the server refuses the list.

**US-USR-02 Create a user**\
Role: Administrator · Priority: Must · Status: Partly implemented · B-06: FR-71

As an Administrator, I want to create accounts with a role, so that new staff can work.

- Given "Add User", when I enter a unique email address, names, a password meeting the policy (twice) and a role, then
  the account is created with that role. (Implemented and verified)
- Given the dialog, then it states and checks the 12-character minimum and says that no email is sent: the
  Administrator gives the user the sign-in details through a secure channel. (Implemented, 22 November 2026)
- Given the dialog, then it lists the roles from the server and reports a failed role assignment. (Planned: today it
  falls back to a fixed list of roles when they fail to load, and a failed role assignment is not reported.)

**US-USR-03 Edit, deactivate or delete a user**\
Role: Administrator · Priority: Must · Status: Partly implemented · B-06: FR-72

As an Administrator, I want to update or remove accounts, so that access matches who works on the platform.

- Given a user's page, when I change the email address, names or "Active Status" and save, then the account is updated.
  (Implemented)
- Given my own account, then I cannot deactivate it. (Implemented and verified)
- Given the edit form, then it opens only for Administrators; and I can delete an account from the console.
  (Planned)

**US-USR-04 Manage a user's roles**\
Role: Administrator · Priority: Must · Status: Implemented and verified · B-06: FR-73

As an Administrator, I want to assign and revoke roles, so that each person has the access their job needs.

- Given a user's page, when I assign a role, set one as primary or revoke one (with confirmation), then the change is
  stored and the server applies it to the user's next request.
- Given the last active Administrator role, then revoking it is refused.

**US-USR-05 Reset a user's two-step sign-in**\
Role: Administrator · Priority: Must · Status: Implemented and verified · B-06: FR-74

As an Administrator, I want to reset a colleague's two-step sign-in after a lost phone, so that they can work again.

- Given a user's page, when I select "Reset" and confirm, then their authenticator and recovery codes are removed, they
  enrol again at the next sign-in if their role requires it, and the audit trail records the reset.

**US-USR-06 Set a temporary password**\
Role: Administrator · Priority: Should · Status: Planned · B-06: FR-75

As an Administrator, I want to give a user who forgot their password a temporary one, so that they do not need ITD to
run a server command.

- Given a user's page, when I set a temporary password, then the user must change it at the next sign-in, and the audit
  trail records the action.

**US-USR-07 Review roles and permissions**\
Role: Administrator · Priority: Should · Status: Partly implemented · B-06: FR-77, FR-76

As an Administrator, I want to see what each role may do, so that I assign the right one.

- Given a user's page, then I see their roles and a description of their primary role. (Implemented)
- Given the roles, then I can see each role's permissions by module, as in Section 3.2. (Back end implemented; console
  Planned)

## 5.14 Audit Log

**US-AUD-01 Read the audit trail**\
Role: Administrator · Priority: Must · Status: Implemented and verified · B-06: FR-79

As an Administrator, I want to search the audit trail, so that I can answer who did what and when.

- Given Audit Log, then I see events newest first with time (UTC), user, action, outcome with status code, target and
  IP address, 50 a page, filtered by user email, action, outcome and date range when I select "Apply".
- Given a user who is not an Administrator, then the page shows "Administrators only" and the server refuses the data.

**US-AUD-02 Export the audit trail**\
Role: Administrator · Priority: Must · Status: Implemented and verified · B-06: FR-80

As an Administrator, I want to export the audit trail, so that I can give it to auditors.

- Given filters, when I select "Export CSV", then a CSV of the matching events (up to 100,000) downloads, with no cell
  that runs as a formula, and the export is itself recorded.

**US-AUD-03 A trail no one can quietly change**\
Role: Administrator; ITSA&G reviewer · Priority: Must · Status: Implemented and verified · B-06: FR-78, FR-81, FR-82

As an auditor, I want every sign-in step, change, export and download recorded in a trail that no one can quietly
alter, so that actions can be traced for at least 12 months.

- Given any sign-in step, change, export or download, then an event records who, what, when, from which IP address and
  with what outcome.
- Given anyone tries to update audit events, delete events younger than 365 days or empty the table in PostgreSQL, then
  the database refuses. The one update it allows is clearing the actor of an event when that user account is deleted,
  with every other field unchanged.
- Given events, then every 10 minutes they are sealed into a hash chain; when ITD runs `verify_audit_chain`, then any
  event changed, removed or inserted after sealing is reported, and the latest seal hash is printed for recording
  outside the platform.
- Given an event older than 400 days, then the daily purge removes it, and the chain reports it as purged, not as
  tampered with.

## 5.15 System

**US-SYS-01 System status**\
Role: Administrator · Priority: Should · Status: Partly implemented · B-06: FR-83

As an Administrator, I want live service health and resource use, so that I notice problems before users do.

- Given System, then I see the live status of the database, cache, task queue and workers and of the BeeSoft Social API
  (one entry since CL-42: unconfigured, unhealthy, unavailable, healthy or degraded, with each capability's state and
  the service's version; no provider is named), and CPU, memory, storage and database metrics. (Back end implemented;
  console Planned: today the page shows fixed illustrative values.)
- Given a user who is not an Administrator, then System is not in the menu and the page shows nothing. (Planned)

**US-SYS-02 Health checks for monitoring**\
Role: ITD operations · Priority: Must · Status: Implemented and verified · B-06: FR-84

As ITD operations, I want health endpoints that need no sign-in, so that NITDA's monitoring can watch the service.

- Given NITDA's monitoring calls `/health/` or `/api/v1/system/health/` without signing in, then `/health/` reports
  that the API process is alive and `/api/v1/system/health/` also checks the database; availability probes use the
  second (it counts against the limit of 30 unauthenticated calls a minute).

## 5.16 Platforms (Phase II)

**US-PLT-01 Monitor Facebook**\
Role: Operator · Priority: Must · Status: Planned; NITDA decision (B-04) · B-06: FR-86, FR-85

As an Operator, I want to include Facebook in flows and schedules, so that monitoring covers it.

- Given B-04 confirms an access route in writing, when I choose Facebook in a flow or schedule, then public Facebook
  posts matching the signals are collected, stored and analysed like other posts.
- Given no confirmation, then Facebook is not offered.

**US-PLT-02 Monitor YouTube**\
Role: Operator · Priority: Must · Status: Planned; NITDA decision (B-04) · B-06: FR-87, FR-85

As an Operator, I want to include YouTube, so that monitoring covers video discussion.

- Given B-04 confirms the route, when I choose YouTube, then public videos matching the signals are collected (title,
  description, channel, time, link, view, like and comment counts) within the API quota, and analysed.
- Given the day's quota is used up, then YouTube searches stop for that day, the flow records it and continues with
  the other platforms.
- Given comments, then they are collected only if B-04 and the DPIA allow it.

**US-PLT-03 Monitor TikTok**\
Role: Operator · Priority: Must · Status: Planned; NITDA decision (B-04) · B-06: FR-88, FR-85

As an Operator, I want to include TikTok, so that monitoring covers short-video discussion.

- Given B-04 confirms an access route open to NITDA, when I choose TikTok, then public videos matching the signals are
  collected (video ID, description, author, time, link, view, like, comment and share counts) and analysed.
- Given no route is confirmed, then the Product Owner decides under A-01 clause T-3.5 whether TikTok is deferred,
  dropped or replaced.

**US-PLT-04 X and Instagram through an approved route**\
Role: Operator · Priority: Must · Status: Implemented; NITDA decision (B-04) · B-06: FR-89

As an Operator, I want X and Instagram monitoring to continue through a route the platforms accept, so that coverage
does not stop.

- Given flows today, then X and Instagram posts are collected through the BeeSoft Social API, whose social data
  provider is C-08 P2 (Phase I called that provider directly). (Implemented)
- Given B-04 requires another route (for example X's Enterprise API), then the route is connected behind the platform's
  social data interface (today served by the BeeSoft Social API), and the flow steps do not change.

**US-PLT-05 Platforms everywhere**\
Role: Analyst · Priority: Must · Status: Planned · B-06: FR-85

As an Analyst, I want each enabled platform available in every view, so that I can compare platforms.

- Given a new platform is enabled, then it appears in flow and schedule settings, filters, analytics, alerts, reports
  and exports.
- Given a one-off flow, then I can choose its platforms, as in schedules.

**US-PLT-06 Withdrawal of a platform**\
Role: Administrator · Priority: Should · Status: Planned · B-06: FR-90

As an Administrator, I want to switch a platform off if its access is withdrawn, so that flows keep working on the
others.

- Given a platform's access is withdrawn, when it is switched off, then flows and schedules skip it with a notice,
  continue with the other platforms, and the console shows it as unavailable.

## 5.17 Data protection

**US-DPR-01 Keep collected data only as long as allowed**\
Role: DPO · Priority: Must · Status: Implemented and verified; NITDA decision (period) · B-06: FR-92, NFR-38

As the DPO, I want collected data deleted after the period I set, so that the platform meets storage limitation.

- Given `DATA_RETENTION_DAYS` is set, then every day at 03:00 UTC the sessions older than the period (except those
  pending or running) are deleted with all they collected, with reports and alerts of the same age, and the purge is
  recorded in the audit trail.
- Given the value 0 (until the DPO decides), then nothing is deleted.
- Given ITD runs `purge_collected_data --dry-run`, then it reports what would be deleted.

**US-DPR-02 Erase an author on request**\
Role: DPO, through ITD · Priority: Must · Status: Partly implemented · B-06: FR-93

As the DPO, I want an author's data erased when I accept a request, so that data-subject rights are honoured.

- Given a request I accept, when ITD runs `erase_author` for the platform and handle (after a dry run), then the
  author's posts and the flags on them, profile enrichment about them and reports naming them are deleted, and the
  audit trail records the request reference and the requester. (Implemented and verified)
- Given excerpts of the author's posts in signal summaries or narrative results, or thread enrichment naming them, then
  they are erased too. (Planned; A-05 F-05)

**US-DPR-03 Stop collecting an author**\
Role: DPO, through ITD · Priority: Must · Status: Implemented and verified · B-06: FR-94, FR-26

As the DPO, I want an objecting author's posts never collected again, so that the objection is respected.

- Given an author is on the suppression list, then later flows never store their posts. (Implemented and verified)
- Given a run that meets a suppressed author's post, then that post reaches no later step of the run either, so its
  text never reaches the AI service. (Implemented and verified, 22 November 2026; A-05 F-04 closed)

**US-DPR-04 Send providers only what they need**\
Role: DPO · Priority: Must · Status: Implemented and verified (CL-45: verified locally) · B-06: FR-95

As the DPO, I want the least personal data to leave the platform, so that processing abroad is minimised.

- Given any AI request about posts, then it carries the post number, platform and text, with no author field and no
  leading "@author on X" (or Instagram) title line: the BeeSoft Social API removes that line from new posts and the
  platform drops it before any AI request, also for posts stored earlier (CL-45; verified locally on 2 December 2026).
  Correction to issue 1.0, which marked "never the author's handle" as verified: until CL-45 the handle reached the AI
  provider inside the post text through that line. The release that staging still runs keeps that behaviour until the
  integration release is deployed.
- Given any request to the BeeSoft Social API, then it is a POST with a JSON body, so search terms and text never
  appear in addresses or logs, and the service stores nothing (C-08 P0).
- Given any alert email, then it carries no post text and no author.

**US-DPR-05 No profiling without approval**\
Role: DPO · Priority: Must · Status: Implemented and verified · B-06: FR-91

As the DPO, I want author profiling to stay off until I approve it, so that no profiling happens before the DPIA.

- Given `ENRICHMENT_ENABLED` is off, then the flows' enrichment step is skipped, whatever the flow asks. (Implemented and
  verified)
- Given `ENRICHMENT_ENABLED` is off, then the signal enrichment action is refused (HTTP 409) and enrichment tasks
  already queued are skipped. (Implemented and verified, 22 November 2026; A-05 F-01 closed)

**US-DPR-06 Keep only the provider fields needed**\
Role: DPO · Priority: Should · Status: Partly implemented; NITDA decision · B-06: FR-96

As the DPO, I want to decide which fields of the providers' records are kept, so that nothing unneeded is stored.

- Given new posts and articles, then the provider's full record is not kept: only the service name and the request ID
  are stored with the platform's own fields (CL-45). (Implemented and verified locally, 2 December 2026)
- Given posts and articles stored before CL-45, then their provider records are removed when `scrub_integration_history`
  is applied, after a backup. (Implemented; dry run only so far: not applied anywhere)
- Given the DPO's decision (A-09, D-06), then the platform stores only the fields decided. (NITDA decision)

## 5.18 AI quality and oversight

**US-AIQ-01 See how the AI reached a flag**\
Role: Analyst · Priority: Must · Status: Partly implemented · B-06: FR-97, FR-98, FR-27

As an Analyst, I want to see the confidence and the reason behind an AI flag, so that I can judge it quickly.

- Given an AI flag, then I see its confidence (implemented) and the model's short reason (Planned; stored today).
- Given sentiment results, then each is attached to the post it concerns, matched by post number. (Implemented and
  verified)

**US-AIQ-02 Evaluate the AI before relying on it**\
Role: Product Owner; ITSA&G reviewer · Priority: Must · Status: Implemented and verified (harness) · B-06: FR-100,
FR-102, NFR-42 to NFR-47

As the Product Owner, I want the AI measured against agreed targets before any change, so that I know its accuracy and
fairness.

- Given `python manage.py evaluate_ai`, then it reports accuracy, flags on benign posts, fairness per group, discovery
  quality, repeatability and drift against the B-06 targets, and saves the results.
- Given a change of model alias (in the platform's settings, or of the client's default in the BeeSoft Social API) or
  of a prompt, then the evaluation runs first (`evaluate_ai --model <alias>` for a candidate alias), its results are
  recorded (B-05), and the change is notified (C-08 §6.1) and logged (C-02) before it reaches production.
- Given the evaluations of 22 November 2026 and of 2 December 2026 (through the BeeSoft Social API, alias `bsa-ai-1`:
  three of five dimensions below the proposed target on the largest gap between group means) found that no model meets
  every proposed fairness target, then the Product Owner decides how to proceed if this is still so at the end of
  Month 4 (A-02, B-05).

**US-AIQ-03 Change the AI model without changing code**\
Role: ITD operations (with BeeSoft) · Priority: Must · Status: Implemented and verified · B-06: FR-101, FR-102

As ITD operations, I want to set the AI model in configuration, so that a provider's retirement of a model does not
need a new release.

- Given `SENTINEL_AI_MODEL` (every task), or a per-task setting (`SENTINEL_AI_DISCOVERY_MODEL`,
  `SENTINEL_AI_SENTIMENT_MODEL`, `SENTINEL_AI_NARRATIVE_MODEL`), set to a model alias of the BeeSoft Social API (for
  example `bsa-ai-1`), when the services restart, then the platform asks for that alias for those tasks; a per-task
  setting wins over `SENTINEL_AI_MODEL`, and an alias the service does not know is refused (CL-46).
- Given no setting, then no model is sent and the BeeSoft Social API uses the client's default alias, `bsa-ai-1` for
  every client: the default model chosen on 22 November 2026, before the AI provider (C-08 P1) shut down the model
  Phase I used on 1 December 2026. B-05 names the model behind each alias.
- Given any stored AI result, then it records the service, the task, the model alias and the alias's build that
  produced it, so results from before and after a change can be told apart. (Implemented, 22 November 2026; alias and
  build since CL-46, verified locally on 2 December 2026)

**US-AIQ-04 People decide, not the AI**\
Role: Analyst; DPO · Priority: Must · Status: Implemented · B-06: FR-99

As the DPO, I want AI output to inform people and never act on its own, so that no one is affected by an automated
decision.

- Given AI sentiment, then it is shown per signal, session or period, never as a verdict on one post or one person, and
  comparisons between parties or groups do not rest on AI sentiment alone.
- Given an AI flag, then it creates an alert for human triage, and nothing else happens to the post, the account or the
  person.

**US-AIQ-05 Nigerian language mix**\
Role: Analyst · Priority: Should · Status: Implemented; NITDA decision · B-06: NFR-48

As an Analyst, I want the AI to handle the languages Nigerians post in, so that results are not skewed by language.

- Given posts in English, Nigerian Pidgin or code-mixed English and Pidgin, then they are analysed, and their accuracy
  is measured in the evaluation.
- Given posts in Hausa, Yoruba or Igbo, then their accuracy is not yet measured; if the Product Owner puts them in
  scope, the evaluation sets are extended first.

## 5.19 Operations

**US-OPS-01 Install and update on NITDA's infrastructure**\
Role: ITD operations · Priority: Must · Status: Implemented and verified · B-06: FR-103

As ITD operations, I want one-command installs and updates with a way back, so that releases are safe.

- Given NITDA's VM and the production settings, when `bash deploy/deploy.sh production` runs, then the platform is
  installed or updated while the old version serves, stops without change if migration fails, and ends with every
  service healthy.
- Given a faulty release, then redeploying the previous bundle restores the previous code (migrations are not
  reversed).

**US-OPS-02 Backups that can be restored**\
Role: ITD operations · Priority: Must · Status: Implemented and verified · B-06: FR-104, NFR-20 to NFR-22

As ITD operations, I want encrypted nightly backups that I can prove restore, so that data survives a failure.

- Given each night at 01:30 UTC, then an encrypted, checked dump is written and 14 days are kept; in production the
  dumps are encrypted from the first one; given no dump for 26 hours, then the backup service reports itself unhealthy.
- Given the monthly restore test, then the newest dump restores into a scratch database, the live and restored row
  counts of the key tables are printed side by side for the operator to compare (the test fails if a table is
  missing), and the dump cannot be restored without the key.

**US-OPS-03 Monitoring**\
Role: ITD operations · Priority: Must · Status: Implemented · B-06: FR-106, FR-84

As ITD operations, I want every service to report its health and restart itself, so that faults are found and fixed
quickly.

- Given a service fails its health check, then it restarts and shows unhealthy until it recovers; logs are kept per
  container within 20 MB × 10 files.

**US-OPS-04 Software bill of materials**\
Role: ITSA&G reviewer · Priority: Must · Status: Implemented and verified · B-06: FR-105

As an ITSA&G reviewer, I want an SBOM for every release, so that components and their vulnerabilities can be checked.

- Given each release, then a CycloneDX SBOM is produced for each image and filed with the release evidence (C-04).

\newpage

# 6. Out of scope

| Item | Reason |
|:----------------------------------------|:----------------------------------------------------------------------|
| Dark-web and private-community monitoring (Tor or I2P sources; closed channels such as private Telegram, WhatsApp or Discord groups) | The Phase I report's position, kept here: it needs a different ingestion architecture, credentialed access to closed channels, legal review per platform and an operational-security workstream. Recommended as a separate procurement track with its own scope, budget and compliance review. |
| Any private content: private accounts, direct messages, closed groups, content behind a sign-in | The platform collects only public posts that match the configured signals. |
| Collection other than through the access route each platform confirms in writing (B-04) | Platform terms (X, Meta) prohibit automated collection without permission and surveillance uses without approval. |
| Posting, replying, reporting or requesting takedowns on platforms | The platform observes; it does not act on platforms. |
| Automated decisions about people or accounts | AI output only informs people (US-AIQ-04). |
| Risk or threat scoring of individuals | Not proposed; any such feature needs the DPIA's approval and a change request (C-02). |
| Training or fine-tuning AI models | The project uses a provider's models as they are; no model is trained. |
| Facial recognition, biometrics, image analysis of people, location tracking of individuals | Not needed for the product's purpose; high-risk processing. |
| Public or citizen-facing access; mobile apps | The console is an internal tool for NITDA staff. |
| Platforms not in the checklist's list (for example LinkedIn) | B-04 covers X, Facebook, Instagram, YouTube and TikTok. |
| Items of Section 4.5 | Unless the Product Owner adds them through C-02. |

# 7. Dependencies, assumptions and constraints

## 7.1 Dependencies

| Dependency | What depends on it | Owner | Reference |
|:-----------------------------------------------|:--------------------------------------------|:-------------|:--------|
| Written platform confirmations and access routes (X Enterprise for a government end user, Meta, Google for YouTube, TikTok) | US-PLT-01 to US-PLT-04; any live collection | NITDA, with BeeSoft's support | B-04 |
| DPIA approval, classification and retention period | Live data on NITDA's infrastructure; US-DTR-02 to US-DTR-04; US-SIG-04; US-DPR-01 | NITDA DPO | A-09, D-06 |
| Production VM(s) in Nigeria, hostname, network, TLS and backup storage | US-OPS-01, US-OPS-02; UAT in the target environment | NITDA ITD | B-02, D-12 |
| Lawful basis and public-interest mandate; transfer basis for the BeeSoft Social API (Finland, in transit) and for the providers abroad (AI, social data, news, email) | Live data | NITDA Legal Unit, DPO | D-06 |
| NITDA–BeeSoft processor agreement for the BeeSoft Social API, which reaches the providers behind it (C-08, P1 to P4) on BeeSoft's accounts (CL-44); the DPO's decision on production data in transit through Finland; ITD's outbound rule from the production VM to the BeeSoft Social API; NITDA's own email account (C-08 P5) | Flows and emails in production | NITDA Procurement and Legal Unit; DPO; ITD; NITDA (email account) | C-08, D-06, B-02, A-06 |
| UAT business users | Acceptance (Section 8) | Product Owner | C-06 |
| Licensed software testing organisation | VAPT before go-live | ITSA&G, BeeSoft | D-02 |
| NITDA PRD template | Final format of this document | ITD | 1.3 |

## 7.2 Assumptions

- Staging holds test data only; NITDA live data is processed only on NITDA's infrastructure after the DPIA.
- NITDA's VM provides disk encryption (B-02, B-03).
- The AI provider behind the BeeSoft Social API (C-08 P1) is used on a paid tier, on BeeSoft's account, so that data
  is not used to improve the provider's products; BeeSoft, as account holder, to confirm the tier (C-08).
- Staging and production reach the BeeSoft Social API with separate client keys, each with its own capabilities, rate
  limits and daily quotas (C-08 P0).

## 7.3 Constraints

- NDPA 2023 and GAID 2025: posts identify people and may reveal sensitive data (political opinions, religion,
  ethnicity); a DPIA is needed before processing starts.
- DSGF: no deployment without the signed DS Clearance Certificate and the Deployment Approval.
- Platform terms: X makes content available to a government end user only on an Enterprise plan and prohibits
  surveillance and monitoring uses without its written approval; Meta prohibits automated collection and surveillance
  uses. A third-party data provider, now behind the BeeSoft Social API, does not remove these terms.
- By design (CL-43), production's requests to the BeeSoft Social API and its answers pass through BeeSoft's server at
  Hetzner, Helsinki (Finland), which also runs test systems; they are not stored there (C-08 P0; D-06). An instance in
  Nigeria is the recorded alternative; the DPO decides (Section 10).
- The platform runs on one VM; capacity grows by enlarging it (B-01, B-06).

# 8. Acceptance

## 8.1 How a story is accepted

- Each acceptance criterion is checked in UAT (C-06) in the target environment on NITDA's infrastructure, by the users
  the Product Owner names, with the result recorded; where B-06 lists an automated test, the test also passes (C-05).
- A story marked NITDA decision is accepted once the decision is recorded and the story is built or closed accordingly.
- Criteria marked "(Planned)" become part of acceptance when built; a criterion the Product Owner drops is recorded in
  the change log (C-02).

## 8.2 Definition of done

A story is done when its code has been reviewed by pull request; its tests are written and pass with the full suite;
the console and the API agree; the OpenAPI description, the user manual and the administrator guide are updated (C-07);
the security scans show no new critical or high finding; the evidence is filed; and any change of scope is in the
change log (C-02). Review by pull request, with branch protection and continuous integration (CI) running the tests
and scans, is not yet in place: Phase I, the changes of 22 November 2026 and the move to the BeeSoft Social API were
made without recorded review, and since 2 December 2026 only the back end has CI, which runs its checks and tests but
not the scans. It is set up in Month 2 (A-02 section 4; D-08).

## 8.3 Release rule

Every Must story is accepted before go-live. Should stories are accepted by milestone M7 (UAT signed, A-02) unless the
Product Owner defers one in writing. Could stories follow as time allows. The Deep Trace back end (US-DTR-02 to
US-DTR-04) is accepted only after the DPIA allows it.

# 9. Sign-off

By signing, the Product Owner approves the stories, priorities and access decisions of this document as the Phase II
requirements baseline; later changes go through the change log (C-02).

| Role | Name | Signature | Date |
|:----------------------------------|:-----------------------------------------------|:-------------|:----------|
| Product Owner | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD | | |
| Contractor | Ahmad Abbati Bako, Project Manager, BeeSoft | | |
| Desk Officer (receipt and routing to ITSA&G) | Dr. Adamu Sani, Information Technology Department | | |

# 10. Inputs needed from NITDA

Decisions needed:

- Product Owner: priorities of every story (Section 5); the candidate items of Section 4.5; the limit of 20 keywords
  and hashtags per directed flow (US-FLW-02, B-06 NFR-03); languages beyond English, Pidgin and
  code-mixed (US-AIQ-05); how to proceed if the fairness targets remain unmet at the end of Month 4 (US-AIQ-02).
- Product Owner with the DPO: which sessions Viewers and Analysts see, and who sees author-level data (Section 3.3).
- Product Owner with BeeSoft: whether the Deep Trace preview is changed, and when (US-DTR-01).
- NITDA DPO: retention period (US-DPR-01); DPIA, including author enrichment and Deep Trace (US-DTR-02 to US-DTR-05,
  US-SIG-04); provider fields kept (US-DPR-06); top-authors analytics (US-ANL-03).
- NITDA, with BeeSoft: platform access routes (B-04; US-PLT-01 to US-PLT-04).
- NITDA ITD: production environment (B-02), including the outbound rule from the production VM to the BeeSoft Social
  API; NITDA's own email account (C-08 P5).
- NITDA Procurement and Legal Unit: the NITDA–BeeSoft processor agreement for the BeeSoft Social API (C-08).
- NITDA DPO: whether production data may pass through Finland in transit, or an instance in Nigeria is required
  (D-06).
- ITD: the NITDA PRD template (1.3).
