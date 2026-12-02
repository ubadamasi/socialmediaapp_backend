---
ref: C-02
title: Change Log
item: Change log of scope, design, hosting, integration and data changes, with impact
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "New entries CL-42 to CL-50, notified in advance with notice N-01; past entries refer to providers by their C-08 IDs and to models by alias; status updates to CL-01, CL-05, CL-06, CL-09, CL-14, CL-20, CL-27 and CL-32; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This is BeeSoft's change log for the NITDA Social Media Trends Analytics Platform (AI) Development, Phase II. It
records every change to scope, design, hosting, integrations or data since Phase 2 Pre-Clearance, with its reason and
impact, the date it was notified to the Desk Officer, NITDA's decision and its status.

This first issue records the changes made or proposed up to 23 November 2026. Most of them come from the compliance
release of 22 November 2026, which added the controls described in B-03 (Security Design and Threat Model) to the
Phase I platform. That release has been verified on a local production-mode stack only. It is not in production, and
production does not exist yet. CL-20 to CL-33 record the changes made later the same day, after the first draft of
this log: fixes for defects found in the review of the console and in the first load test, and the completion of the
enrichment switch (CL-06). CL-34 to CL-39 record the changes made after the image and DAST scans of 22 and 23 November;
CL-40 and CL-41 record two earlier changes that the review of this log found missing: the console's display of post
authors, and the deployment stack that replaced Phase I's Docker files.

Issue 1.1 (2 December 2026) adds CL-42 to CL-50: the move of news, social data and AI analysis to the BeeSoft Social
API, BeeSoft's own service (C-08, P0), with the changes that come with it. These changes are notified in advance, with
notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging. They are implemented and verified on a
developer machine (`compliance/evidence/verification/2026-12-02_beesoft-social-api.md`) and are not deployed: staging
still runs the earlier release, and production does not exist yet. In this issue, past entries refer to the providers
by their C-08 IDs (P1 to P4) and to AI models by the BeeSoft Social API's aliases (B-05 maps aliases to models); their
facts are unchanged. Entries that later changes supersede or complete carry a status update.

| Element of checklist item C-02 | Where |
|:---|:---|
| Every scope, design, hosting, integration or data change | Section 3 (register) and section 4 (entries) |
| Impact of each change | Section 4, "Impact" row of each entry |
| Contractor notifies the Desk Officer before implementing any change | Section 2 (procedure, and the late notice of the changes already implemented); "Notified" column of section 3 |
| Desk Officer assesses with the Product Owner; material changes referred to ITSA&G | Section 2; "Proposed classification" and "Decision" rows in section 4 |

Table: Checklist item C-02 and where this log answers it

# 2. Change procedure

The rule (checklist Section 1, rule 6; A-01 clause AD-2.4): any change to scope, design, hosting, data categories or
integrations after Pre-Clearance is notified to the Desk Officer in writing **before** it is implemented, and ITD may
re-assess. A change of AI model counts as a change of integration (A-01 clause AD-11).

1. BeeSoft records the proposed change here (status "Proposed") with its reason, impact and a proposed classification,
   and sends the entry to the Desk Officer as a written notice.
2. The Desk Officer assesses it with the Product Owner. A material change is referred to ITSA&G for re-assessment.
3. BeeSoft implements the change only after the notice. Where NITDA's decision is needed first (for example a hosting
   change, or an AI model change in production), BeeSoft waits for it.
4. BeeSoft updates the entry with the decision, the implementation date and the evidence.
5. After go-live, changes go through NITDA's Change and Release Management (checklist E-05; ITD handles a change in 5
   working days).

Classification used in this log (proposed by BeeSoft; the Desk Officer and the Product Owner decide):

- **Material**: changes the hosting, the integrations or the AI model, adds a data category or a fourth party, or
  changes the scope of a deliverable. Referred to ITSA&G. The NITDA Software Testing Guideline (2026) also treats
  changes to the hosting environment and to data classification as significant changes that need recertification.
- **Minor**: hardening, security patches, defect fixes or operational changes with no change to scope, integrations or
  data categories. Recorded for information.

**Items already implemented: late notice.** Rule 6 requires notice before implementation, and that was not met for
the entries below: CL-40, CL-41 and the staging part of CL-01 were implemented on 19 November 2026, the others in the
compliance release of 22 and 23 November 2026, CL-01 to CL-19 before this log existed. BeeSoft notifies them with this
pack, after implementation but before any deployment to production (none of them is in production, and production
does not exist yet), and asks the Desk Officer to accept the late notice. From this issue on, BeeSoft follows the
procedure above. CL-01 and CL-14 are proposed or open and are not yet implemented. Every decision below is pending: the
classifications are BeeSoft's proposals. CL-42 to CL-50 (issue 1.1) are notified before implementation on staging,
with notice N-01 of 2 December 2026; production follows NITDA's decisions on them (section 5).

# 3. Register

| ID | Date | Type | Change | Notified to Desk Officer | Decision | Status |
|:---|:---|:---|:---------|:---|:---|:------|
| CL-01 | 22 Nov 2026 | Hosting | Production on NITDA's infrastructure in Nigeria; staging on BeeSoft's infrastructure for testing and demonstration only | With this pack | Pending (ITD, B-02) | Proposed. Staging in use since 19 Nov 2026; production awaits ITD. Account-holder part superseded by CL-44 (proposed) |
| CL-02 | 22 Nov 2026 | Design | Two-step sign-in, required for administrators | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release |
| CL-03 | 22 Nov 2026 | Design | Append-only audit trail kept 400 days | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release |
| CL-04 | 22 Nov 2026 | Data | Collected-data retention; author erasure and suppression | With this pack, before deployment to production | Pending (DPO sets the period) | Implemented in the 22 Nov 2026 release |
| CL-05 | 22 Nov 2026 | Data (minimisation) | Author handles removed from AI prompts | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release. Completed by CL-45: until then the handle still reached the AI provider inside the post text |
| CL-06 | 22 Nov 2026 | Data and scope | Enrichment (author profiling) switched off until the DPIA approves it | With this pack, before deployment to production | Pending (DPO, Product Owner) | Implemented in the 22 Nov 2026 release; the gap found (KD-02) closed by CL-20. Still off; since CL-42 also refused at the BeeSoft Social API |
| CL-07 | 22 Nov 2026 | Design (AI defect fix) | Sentiment results paired with posts by post number | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-08 | 22 Nov 2026 | Design (AI) | Neutrality instruction in the sentiment prompt | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release |
| CL-09 | 22 Nov 2026 | Integration (AI model) | Default model changed from the earlier default model (since shut down by the AI provider) to the model now named `bsa-ai-1`; per-task model settings | With this pack, before deployment to production | Pending (Product Owner; ITSA&G) | Implemented in the 22 Nov 2026 release. Models now traced by alias (CL-46) |
| CL-10 | 22 Nov 2026 | Design (operations) | Encrypted database backups | With this pack, before deployment to production | Pending (ITD: custodian, storage) | Implemented in the 22 Nov 2026 release |
| CL-11 | 22 Nov 2026 | Design (supply chain) | SBOM for every image of every release | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-12 | 22 Nov 2026 | Hosting (design) | Sentinel's own front door for production | With this pack, before deployment to production | Pending (ITD chooses TLS mode) | Implemented in the 22 Nov 2026 release |
| CL-13 | 22 Nov 2026 | Hosting (design) | Configurable container sizes | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-14 | 22 Nov 2026 | Integration | The enrichment provider's (C-08 P4) actor for X threads withdrawn by the provider | With this pack | Pending | Open; no action while enrichment is off. Enrichment still off and, since CL-42, also refused at the BeeSoft Social API |
| CL-15 | 22 Nov 2026 | Design (security) | Access-control and output hardening | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-16 | 22 Nov 2026 | Design (security) | Tamper-evident audit trail: hash-chained seals | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release |
| CL-17 | 22 Nov 2026 | Design (security) | Content-Security-Policy header | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-18 | 22 Nov 2026 | Design (supply chain) | Security patches after the dependency scans | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-19 | 22 Nov 2026 | Design (AI output) | AI-proposed hashtags restricted to Latin-script words | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release |
| CL-20 | 22 Nov 2026 | Data and scope (defect fix) | "Enrich Signal" and queued enrichment tasks brought under the enrichment switch (KD-02) | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release. Enrichment still off; since CL-42 also refused at the BeeSoft Social API |
| CL-21 | 22 Nov 2026 | Data (minimisation; defect fix) | Suppressed authors' posts left out of the run's later steps | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release |
| CL-22 | 22 Nov 2026 | Design (security; defect fix) | Sign-out revokes the session on the server (KD-10) | With this pack, before deployment to production | Pending | Implemented in the 22 Nov 2026 release |
| CL-23 | 22 Nov 2026 | Hosting (design) | Security and rate-limit settings passed to the containers; number of proxies (`SENTINEL_NUM_PROXIES`) | With this pack, before deployment to production | Pending (ITD: TLS mode) | Implemented in the 22 Nov 2026 release |
| CL-24 | 22 Nov 2026 | Design (operations) | Backups encrypted from the first one in production | With this pack, before deployment to production | Pending (ITD: custodian's public key) | Implemented in the 22 Nov 2026 release |
| CL-25 | 22 Nov 2026 | Design (performance) | Fixes after the first load test: aggregation in the database, cached dashboard aggregates, session list, indexes, top-engaged posts | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-26 | 22 Nov 2026 | Design (documentation) | OpenAPI description completed: every implemented route | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-27 | 22 Nov 2026 | Integration (licence condition) | The news provider's (C-08 P3) attribution on the console's dashboard | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the console; PDF reports open. Superseded by CL-47 |
| CL-28 | 22 Nov 2026 | Design (defect fix) | Create-user dialog: 12-character passwords, no email promised (KD-07) | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-29 | 22 Nov 2026 | Design (defect fix) | Failed and stale flows marked failed correctly (KD-08) | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-30 | 22 Nov 2026 | Hosting (design) | CPU limits for `migrate` and the production `edge` | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-31 | 22 Nov 2026 | Design (operations) | Release bundle built with Linux's tar as well as macOS's | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-32 | 22 Nov 2026 | Design (AI traceability) | Each stored AI result records the provider and model that produced it | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the 22 Nov 2026 release. Since CL-46 the record names the service and the model alias |
| CL-33 | 22 Nov 2026 | Design (API) | Every list accepts `page_size` (up to 100), as the OpenAPI file describes | With this pack, before deployment to production | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-34 | 22 Nov 2026 | Design (supply chain) | Base images refreshed and pinned (Caddy 2.11.9, PostgreSQL 16.16); security updates applied at every build | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-35 | 22 Nov 2026 | Design (security) | Cross-origin isolation headers; the Content-Security-Policy's image sources narrowed | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-36 | 22 Nov 2026 | Design (security) | Database container run as the `postgres` user: no root step, no capabilities, read-only file system; `gosu` removed from the database and backup images | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-37 | 22 Nov 2026 | Design (API; defect fix) | Malformed query and path parameters, and NUL characters, answered with HTTP 400 instead of HTTP 500 | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-38 | 22 Nov 2026 | Hosting (defect fix) | API workers no longer recycled after a number of requests; keep-alive limits of the gateway and the API aligned | With this pack, for information | Pending (proposed minor) | Implemented in the 22 Nov 2026 release |
| CL-39 | 23 Nov 2026 | Hosting (supply chain) | The production edge's `auto` TLS mode requests certificates from Let's Encrypt only | With this pack, for information | Pending (proposed minor) | Implemented in the release candidate on 23 Nov 2026 |
| CL-40 | 19 Nov 2026 | Design (console; defect fix) | The console's signal page shows each post's author (handle and display name) and links to the original post; the dashboard's news and post feeds scroll | With this pack | Pending (proposed minor) | Implemented on staging, 19 Nov 2026 |
| CL-41 | 19 Nov 2026 | Hosting (design) | Phase I's Docker files (Django's development server and the worker sharing a SQLite file) replaced by the deployment kit's stack: PostgreSQL 16, gunicorn, the console in its own container, a gateway, a backup service and, for production, an edge | With this pack | Pending (proposed material) | Implemented; staging since 19 Nov 2026 |
| CL-42 | 2 Dec 2026 | Integration | News, social data, AI analysis and enrichment (off) are reached only through the BeeSoft Social API; Sentinel no longer calls the providers or holds their keys; neutral errors and one status entry | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed material) | Implemented and verified locally; not deployed |
| CL-43 | 2 Dec 2026 | Hosting (integration) | The BeeSoft Social API runs on BeeSoft's Helsinki server (shared with staging and BeeSoft's EFMS UAT) and serves staging and production with separate client keys, capabilities and limits; the staging front-door hook accepts vetted site files of other BeeSoft services | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed material; DPO: transit through Finland; ITD: outbound rule) | Implemented and verified locally; not deployed |
| CL-44 | 2 Dec 2026 | Data (roles) | BeeSoft becomes NITDA's processor for the service; the providers become BeeSoft's sub-processors on BeeSoft's accounts; supersedes the account-holder part of CL-01 and proposed clause AD-3.6 | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed material; Procurement and Legal: processor agreement, AD-3.6) | Implemented and verified locally; not deployed. Processor agreement not yet in place |
| CL-45 | 2 Dec 2026 | Data (minimisation; correction) | The social data provider's "@author on X" title is removed from post text (until now the handle reached the AI provider inside the text, contrary to C-08 and D-06 v1.0); "@handle" watchlist entries match the author; new records no longer store the provider's raw record | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed material; DPO: D-06) | Implemented and verified locally; not deployed |
| CL-46 | 2 Dec 2026 | Design (AI traceability) | Immutable model aliases `bsa-ai-1` and `bsa-ai-2`; results and evaluation runs record service, task, alias and build; B-05 maps aliases to models | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed minor) | Implemented and verified locally; not deployed |
| CL-47 | 2 Dec 2026 | Integration (licence) | Dashboard attribution "News: BeeSoft Social API"; BeeSoft holds the news licence (supersedes CL-27) | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed minor) | Implemented locally (console); not deployed |
| CL-48 | 2 Dec 2026 | Design (vocabulary) | Eight neutral news categories; economy, security and social now filter; older stored values mapped; country lower-case, empty means `ng` | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed minor) | Implemented and verified locally; not deployed |
| CL-49 | 2 Dec 2026 | Design (defect fixes) | Articles without full text use the description (no failure on empty content); bounded time budgets replace provider waits of up to 30 minutes; scraping runs capped | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed minor) | Implemented and verified locally; not deployed |
| CL-50 | 2 Dec 2026 | Hosting (operations) | Authoritative key upload; retired provider settings removed after a healthy start; missing-key warnings; security scans cover three repositories; `constraints.txt` refrozen | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging | Pending (proposed minor) | Implemented and verified locally; not deployed |

Table: Change register at 2 December 2026

# 4. Entries

## CL-01 Production on NITDA's infrastructure; staging on BeeSoft's

| Field | Entry |
|:---|:---------|
| Type | Hosting |
| Description | Production runs on NITDA's infrastructure in Nigeria: Linux virtual machine(s) with Docker, provided by ITD, with Sentinel's own front door (CL-12) and NITDA's own provider accounts. Staging runs on BeeSoft's infrastructure: a Hetzner Cloud server in Helsinki, Finland, shared with another BeeSoft test system, at https://sentinel.beesoft.com.ng. Staging is for development testing and demonstration only; it holds no NITDA live data and is not used operationally. Both environments use the same deployment kit, container images and settings module. |
| Reason | NITDA control of the production system; data residency (checklist B-02: Restricted data in Nigeria). The National Guideline for Cloud Computing in Nigeria 2026 (mandatory from 1 January 2027) requires sovereign data at Level 2 and above to be hosted in Nigeria by default. |
| Impact | ITD provides the production VM(s), hostname, network and TLS choice, backup storage and deployment access (A-02 dependency D1). Provider accounts in production are NITDA's. The deployment kit refuses to deploy to production until those values are filled in. The AI, social-data, news and email providers still process data outside Nigeria; their transfer basis is a separate NITDA decision (C-08, B-02). |
| Evidence | `deploy/README.md`; `deploy/environments/production.env` (placeholders only) |
| Proposed classification | Material (hosting) |
| Notified to the Desk Officer | With this pack |
| Decision | Pending: ITD infrastructure decision, filed under B-02 |
| Status | Proposed. Staging in use since 19 November 2026. Production awaits ITD. The account-holder part ("NITDA's own provider accounts") is superseded by CL-44 (proposed): the providers behind the BeeSoft Social API are BeeSoft's sub-processors, on BeeSoft's accounts; NITDA keeps its own email account in production. |

Table: CL-01

## CL-02 Two-step sign-in for administrators

| Field | Entry |
|:---|:---------|
| Type | Design |
| Description | A second sign-in step with a code from an authenticator app (TOTP, RFC 6238; issuer `NITDA-SMTAP`). Required for the Administrator role (level 40 and above), optional for other roles. Ten one-time recovery codes at enrolment. Five wrong codes lock the step for 15 minutes. A sign-in step expires after five minutes and stops working once the password changes. A used code cannot be reused. An administrator can reset another user's two-step sign-in from the console; the server operator can do the same with the `reset_mfa` command. |
| Reason | Checklist B-03 and D-05: MFA for administrators. |
| Impact | Administrators need an authenticator app and enrol at their first sign-in after deployment. New data items about staff: the authenticator secret (encrypted in the database with the field-encryption key) and the recovery codes (stored only as salted hashes). A database restored without the field-encryption key loses every enrolment; users then enrol again. |
| Evidence | Automated tests (`mfa/`); end-to-end sign-in run through the front door on 22 November 2026: 17 of 17 checks passed (C-05) |
| Proposed classification | Minor (implements a checklist requirement; adds a staff data item) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release; not yet in production |

Table: CL-02

## CL-03 Append-only audit trail kept 400 days

| Field | Entry |
|:---|:---------|
| Type | Design |
| Description | Every sign-in step, every change (create, update, delete), every export and every download is recorded: actor, email, action, outcome, method, path, status, target, IP address, user agent and details. Records cannot be changed through the application. In PostgreSQL a trigger refuses updates, truncation and deletion of records younger than 365 days; the one update it allows removes the link to a user account when that account is deleted, with every other column unchanged. Records are kept for `AUDIT_RETENTION_DAYS` = 400 days (never less than 366) and purged daily at 02:30 UTC. Administrators see the trail in the console (Audit Log) and can export it as CSV; the export is itself recorded. Tamper evidence is added by CL-16. |
| Reason | Checklist B-03 and D-05: audit logs kept at least 12 months. |
| Impact | New personal data about staff (email, IP address, user agent) kept for 400 days. Database growth with use. Only administrators can read the trail. |
| Evidence | Automated tests (`audit/`); trigger test on PostgreSQL 16 on 22 November 2026: update, delete and truncate refused (C-05) |
| Proposed classification | Material (adds a staff data category, as section 2 defines; implements a checklist requirement) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release; not yet in production |

Table: CL-03

## CL-04 Collected-data retention; author erasure and suppression

| Field | Entry |
|:---|:---------|
| Type | Data |
| Description | Retention: `DATA_RETENTION_DAYS` deletes listening sessions older than the period together with what they collected (posts, articles, analysis, enrichment, reports, alerts), daily at 03:00 UTC. The value 0 keeps everything until the NITDA DPO sets the period (A-09 and D-06 propose 180 days). `purge_collected_data --dry-run` shows what would be deleted. Erasure: `erase_author --platform <platform> --handle <handle>` deletes one author's posts and the content flags on them, enrichment about them and stored reports that name them; `--suppress` adds the author to a suppression list that the social-listening step skips from then on (the run's later steps leave the author's posts out too: CL-21). Each erasure is recorded in the audit trail. |
| Reason | NDPA 2023 s.24 (storage limitation) and ss.34 to 36 (erasure, objection). |
| Impact | Collected data is deleted once the period is set. New data item: the suppression list (platform, handle, request reference), kept so that the author is not collected again. Deleted data remains in database backups until they expire (14 days). Erasure is run by the server operator on the DPO's instruction; the console has no erasure screen. |
| Evidence | Automated tests (`listening/tests/`); `deploy/README.md` |
| Proposed classification | Minor (reduces data held; adds a suppression list) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending. The retention period is the DPO's decision. |
| Status | Implemented in the 22 November 2026 release; not yet in production |

Table: CL-04

## CL-05 Author handles removed from AI prompts

| Field | Entry |
|:---|:---------|
| Type | Data (minimisation) |
| Description | Posts sent to the AI service (the AI provider, C-08 P1) for sentiment, emotion, content flags and narrative analysis carry the post number, the platform and the text only. The author's handle is no longer sent. |
| Reason | NDPA 2023 s.24 (data minimisation); less personal data in the transfer to the AI provider. |
| Impact | Fewer personal data items leave for the AI provider. Post text can still name people. AI results do not depend on the handle; the evaluation harness sends text only. |
| Evidence | The AI module of the 22 November 2026 release (since CL-42: `integrations/ai/analysis.py`); automated tests |
| Proposed classification | Minor (reduces data shared with a fourth party) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release; not yet in production. Completed by CL-45 (proposed): this entry removed the separate author field, but the social data provider's invented "@author on X" title stayed at the start of the post text, so until CL-45 the handle still reached the AI provider inside the text. |

Table: CL-05

## CL-06 Enrichment (author profiling) switched off until the DPIA approves it

| Field | Entry |
|:---|:---------|
| Type | Data and scope |
| Description | The enrichment step of a flow (author profiles, follower counts, threads, through the enrichment provider, C-08 P4) runs only when the setting `ENRICHMENT_ENABLED` is on. It is off by default and stays off until the DPO approves profiling in the DPIA. While it is off, the "enable enrichment" option of a flow or schedule has no effect and flows do not call the enrichment provider; the "Enrich Signal" action on a signal's page is refused and queued enrichment tasks do nothing (CL-20). Deep Trace, which depends on enrichment, stays a preview with static sample data (Phase II). |
| Reason | Profiling and systematic monitoring are high-risk processing: a DPIA filed with the NDPC is mandatory (GAID 2025 Art. 28(3)). Platform terms restrict profiling (B-04). |
| Impact | No author profiles are collected while the switch is off. The Deep Trace back end is not delivered until the DPIA and the platform terms allow it. A gap found on 22 November 2026, the "Enrich Signal" action on a signal's page, which queued profile enrichment without checking the switch (defect KD-02 in C-01), was closed the same day (CL-20). Production is still to hold no key for the enrichment provider until the DPIA approves enrichment. |
| Evidence | `flows/tasks/enrichment.py`, `signals/views.py`, `signals/tasks.py`; automated tests `flows/tests/test_enrichment_gate.py` and `signals/tests/test_enrich_endpoint.py` |
| Proposed classification | Material (scope: Deep Trace and enrichment deferred) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending: DPO (DPIA) and Product Owner (scope) |
| Status | Implemented in the 22 November 2026 release (the "Enrich Signal" action with CL-20); not yet in production. Enrichment is still off; since CL-42 it is also refused at the BeeSoft Social API for every client. |

Table: CL-06

## CL-07 Sentiment results paired with posts by post number

| Field | Entry |
|:---|:---------|
| Type | Design (AI; defect fix) |
| Description | The AI service returns one result per post. Results are now matched to posts by the post number the model returns, never by their position in the list. A result with a missing, out-of-range or repeated number is not attached to any post. The prompt asks for exactly one result per post, in order, each with its number. |
| Reason | Defect found on 22 November 2026: when the model skipped a post, the following results shifted, so one author's content flags could attach to another author's post. |
| Impact | Content flags and alerts attach to the right post. No change to scope or data. |
| Evidence | Automated test `integrations/tests/test_sentiment_alignment.py` |
| Proposed classification | Minor (defect fix) |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-07

## CL-08 Neutrality instruction in the sentiment prompt

| Field | Entry |
|:---|:---------|
| Type | Design (AI) |
| Description | After the first fairness evaluation (run 1, 22 November 2026), the sentiment prompt was given this instruction: "Judge only the attitude the post itself expresses. The names of ethnic groups, religions, states or regions, genders and political parties never change the result: the same post about any group gets the same sentiment, confidence and flags." Prompts are kept in `integrations/ai/prompts.py` under version control. |
| Reason | Run 1 found label flips and gaps between group mean scores above the proposed targets. |
| Impact | Run 2 (after the instruction) showed no measurable difference: no evaluated model meets every proposed fairness target (C-01 section 4.4; B-05). Accuracy is unchanged. Every alert stays subject to human review. |
| Evidence | `compliance/evidence/ai-eval/` (run 1 "baseline", run 2 "mitigated") |
| Proposed classification | Minor (prompt change); reported in B-05 |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-08

## CL-09 AI model: default changed to the model now named `bsa-ai-1`

| Field | Entry |
|:---|:---------|
| Type | Integration (AI model; A-01 clause AD-11) |
| Description | The code's default model for signal discovery, sentiment, emotion and content flags, and narrative analysis is changed from the earlier default model to a newer model of the same AI provider (C-08 P1): the default model then in use (B-05 §5.3), named `bsa-ai-1` since CL-46. The model setting still overrides it, and new optional settings set a different model for one task (discovery, sentiment or narrative). Supporting changes in the same release: the discovery prompt asks for one hashtag or keyword per list entry, malformed terms are dropped (see also CL-19), and each AI request is limited to 120 seconds. |
| Reason | The AI provider announced that it would shut down the earlier default model on 1 December 2026 and from that date route its requests to the new model, billed at that model's rates. The change is made deliberately, after evaluation, instead of silently by the provider. The provider's lighter variant of the earlier model is not available to new users. Staging used the earlier default model until this release. |
| Impact | Evaluation of 22 November 2026 (run 2): sentiment accuracy 98.8% on 80 labelled posts (95% on the 20 hard ones; target 80%); same label on repeat 98.8% (target 90%); signal discovery targets met (8 of 8 hashtags, all well formed). Fairness: one systematic flip (gender) and group gaps up to 0.23, above the proposed target of 0.10, as for the then current model (C-01 section 4.4). On party names, in two of three passes it labelled the same sceptical sentence neutral for two parties and negative for two others. No false content flag on any benign post. Price unchanged (US$0.30 input and US$2.50 output per million tokens). Median response about four times faster (4.1 s against 16.5 s per 10 posts). Same provider and same data sent: no new fourth party. Using another of the provider's models, the candidate named `bsa-ai-2` since CL-46, for sentiment only (better fairness, five times the price, unusable for discovery) is an option for NITDA to decide; if chosen, it is notified as a new entry. |
| Evidence | `compliance/evidence/ai-eval/` (runs of 22 November 2026, named after the models, for the earlier default model, the new default and the candidate; drift of the new default against the earlier one on seed set v1.0: 100% same label, PSI 0.000) |
| Proposed classification | Material (change of AI model) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending: Product Owner agreement (A-01 clause AD-11.1); ITSA&G re-assessment with B-05 |
| Status | Implemented in the 22 November 2026 release. Staging changes model when that release is deployed there. The earlier default model was shut down by the AI provider on 1 December 2026. Since CL-46 models are traced by alias: this default is `bsa-ai-1` (B-05 maps aliases to models); the model settings of the direct integration were retired with CL-42 and replaced by alias settings (CL-46). |

Table: CL-09

## CL-10 Encrypted database backups

| Field | Entry |
|:---|:---------|
| Type | Design (operations) |
| Description | A backup service writes a database dump every night at 01:30 UTC, checks it, keeps 14 days and reports unhealthy when the newest dump is older than 26 hours. With `SENTINEL_BACKUP_AGE_RECIPIENT` set, each dump is encrypted with age (X25519) to an offline key before it is written; the private key is held by the backup custodian, away from the server, and is needed only to restore. `dc.sh restore-test` restores the newest dump into a scratch database and prints the live and restored row counts of seven key tables side by side for the operator to compare; it fails only if a table is missing (monthly and after any change to backups). Production sets the key at installation, so that the first backup is already encrypted (CL-24), and copies the dumps to NITDA's backup storage. |
| Reason | Encryption at rest (B-03, D-05); restore evidence (D-12). |
| Impact | NITDA names the backup custodian, who provides the public key before installation, and provides backup storage. A dump cannot be restored without the private key. |
| Evidence | Restore test on 22 November 2026: passed with the key (row counts matched, including 12 audit events); refused without it (D-12) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending (ITD: backup custodian and storage) |
| Status | Implemented in the 22 November 2026 release |

Table: CL-10

## CL-11 SBOM for every image of every release

| Field | Entry |
|:---|:---------|
| Type | Design (supply chain) |
| Description | Every deployment writes a CycloneDX SBOM for each container image (Syft 1.57.2, run offline) and copies them to `compliance/evidence/releases/<version>/sbom/`. `dc.sh sbom` does the same on demand. |
| Reason | Checklist C-04 and D-09. |
| Impact | None on function. About 40 seconds added to each deployment. |
| Evidence | SBOMs for all six images produced in 39 seconds on 22 November 2026 (C-04) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-11

## CL-12 Sentinel's own front door for production

| Field | Entry |
|:---|:---------|
| Type | Hosting (design) |
| Description | In production a dedicated `edge` service (Caddy 2.11.9) publishes ports 80 and 443 and forwards to the gateway. `SENTINEL_TLS` selects the certificate: `auto` (Let's Encrypt; public DNS and ports needed), `files` (NITDA's certificate), `internal` (Caddy's own authority, internal access only) or `off` (plain HTTP behind NITDA's load balancer, which terminates TLS; `SENTINEL_NUM_PROXIES` is then set to 3, CL-23). Staging is served through the front door of the shared server. The earlier single Dockerfile and compose file in the repository are replaced by the deployment kit in `deploy/`. |
| Reason | A NITDA VM has no shared front door; ITD chooses how TLS is provided. |
| Impact | ITD chooses the TLS mode and opens ports 80 and 443 (or provides the load balancer). Nothing else on the host is changed. |
| Evidence | `deploy/compose.standalone.yaml`, `deploy/edge/`; production-mode stack with the standalone front door, all services healthy, 22 November 2026 |
| Proposed classification | Minor (detail of CL-01) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending (ITD: TLS mode) |
| Status | Implemented in the 22 November 2026 release |

Table: CL-12

## CL-13 Configurable container sizes

| Field | Entry |
|:---|:---------|
| Type | Hosting (design) |
| Description | Every container has a memory and CPU limit (for `migrate` and the production `edge` since CL-30). The defaults suit the shared staging server; `SENTINEL_{DB,API,WORKER,WEB}_{MEMORY,CPUS}` raise them on a dedicated NITDA VM. When the worker's memory is raised, `SENTINEL_WORKER_MEMORY_SWAP` is raised above it. |
| Reason | Staging shares a server with another system; production has its own VM(s). |
| Impact | None on function. Sizes for production are set from the SRS targets (B-06) and the load test (D-03). |
| Evidence | `deploy/compose.yaml`; `deploy/sentinel.env.example` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-13

## CL-14 The enrichment provider's actor for X threads withdrawn by the provider

| Field | Entry |
|:---|:---------|
| Type | Integration |
| Description | The actor of the enrichment provider (C-08 P4) that the enrichment code uses to fetch X threads no longer exists on the provider's platform: the provider's API answers "Actor with this name was not found" (read 22 November 2026). The other three actors in the code still resolve. |
| Reason | Change by a fourth party (the enrichment provider, C-08 P4). |
| Impact | None while enrichment is off (CL-06). Fetching X threads would fail if enrichment were switched on. Before enrichment is proposed again, a replacement route must be chosen that the platform's terms permit (X's terms prohibit scraping without its consent), evaluated, and notified as a new entry in this log, after DPIA approval. |
| Evidence | `compliance/research/references.md` (flag F5) |
| Proposed classification | Minor now; the replacement will be material |
| Notified to the Desk Officer | With this pack |
| Decision | Pending |
| Status | Open. No action while enrichment is off. Since CL-42 only the BeeSoft Social API would call that actor (it still uses it for X threads), and the service refuses enrichment for every client; enrichment is still off in Sentinel. |

Table: CL-14

## CL-15 Access-control and output hardening

| Field | Entry |
|:---|:---------|
| Type | Design (security) |
| Description | User and role management restricted to the Administrator role (before: any staff account). Users change only their own name and password; email, status and roles are an administrator's. The last active Administrator cannot be revoked; an administrator cannot deactivate their own account. Passwords: at least 12 characters, with checks against common, numeric and similar-to-name passwords; a password change revokes every refresh token, so each of the user's sessions, the current one included, ends when its access token expires (within one hour); sign-out: CL-22. Rate limits: sign-in 10 a minute per client, two-step steps 10 a minute, other unauthenticated calls 30 a minute. Django's admin pages and the browsable API are not served publicly. Security headers (HSTS, frame denial, no-sniff, referrer and permissions policies; CSP in CL-17). PDF reports escape the text they print; CSV exports neutralise cells that start with `=`, `+`, `-` or `@`. A non-administrator can generate a session report only for a session they created. The api, worker, migrate, web, gateway and backup containers run as non-root users with read-only file systems and no Linux capabilities; the database and the production edge are the exceptions, by necessity (PostgreSQL needs its writable data directory; the edge needs a writable certificate store and keeps only the capability to bind ports 80 and 443). Every container runs with `no-new-privileges`. Direct dependencies are pinned and a full lock file (`constraints.txt`) freezes the image builds. |
| Reason | B-03 (threat model, RBAC, secure SDLC); OWASP ASVS. |
| Impact | Accounts that are not Administrators lose user management. Users must choose passwords of at least 12 characters at their next change. No change to scope, integrations or data. |
| Evidence | Automated tests (179 pass, 22 November 2026; C-05); `users/permissions.py`; `deploy/gateway/Caddyfile`; `deploy/compose.yaml` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-15

## CL-16 Tamper-evident audit trail: hash-chained seals

| Field | Entry |
|:---|:---------|
| Type | Design (security) |
| Description | Every 10 minutes the audit events not yet sealed are sealed: a SHA-256 digest of the events, chained to the previous seal. Seals are kept in their own table, which is append-only with a PostgreSQL trigger. `manage.py verify_audit_chain` recomputes every seal and reports any event changed, removed or inserted after sealing; events removed by the retention purge are reported as purged. It prints the latest seal hash, which the server operator records outside the platform each month (D-12), so that even a rewrite of the whole chain would be detected. |
| Reason | The NITDA Software Development Guideline (2026, s.14) requires tamper-evident (cryptographic) logs; B-03. |
| Impact | One more table and a scheduled task. A monthly check for the server operator. No change to what is recorded. |
| Evidence | `audit/seals.py`; automated tests; trigger test (C-05) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-16

## CL-17 Content-Security-Policy header

| Field | Entry |
|:---|:---------|
| Type | Design (security) |
| Description | The gateway sends a Content-Security-Policy: scripts, styles, fonts and API calls from the site's own origin only; images also from HTTPS sources (narrowed by CL-35); no framing, plug-ins or foreign form targets. `connect-src 'self'` stops an injected script from sending the console's tokens, which the browser keeps in local storage, to another site. |
| Reason | B-03 (threat model: cross-site scripting); OWASP ASVS. |
| Impact | None on function. External scripts or connections added to the console later must be allowed explicitly. |
| Evidence | `deploy/gateway/Caddyfile` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-17

## CL-18 Security patches after the dependency scans

| Field | Entry |
|:---|:---------|
| Type | Design (supply chain) |
| Description | Back end: Django 6.0 to 6.0.10 and Django REST framework 3.16.1 to 3.18.3 (through 3.17.2, which the re-scan showed still affected by three advisories), the versions that fix the advisories pip-audit reported for them. Console: Next.js 16.1.1 to 16.4.6, axios, zod and transitive packages, which fix the npm audit findings. Findings and results: C-03. |
| Reason | Dependency scans of 22 November 2026 (C-03). |
| Impact | No change to function, scope or data. The SBOMs of the next release show the new versions (C-04). |
| Evidence | `compliance/evidence/security/2026-11-22/`; `requirements.txt`, `constraints.txt`; automated tests (C-05) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-18

## CL-19 AI-proposed hashtags restricted to Latin-script words

| Field | Entry |
|:---|:---------|
| Type | Design (AI output validation) |
| Description | A hashtag proposed by the AI service in signal discovery is kept only when it is one word of 2 to 40 Latin letters (accented letters allowed, as in Yoruba, Igbo and Hausa), digits or underscores. Other proposals are dropped and logged. |
| Reason | Defect found on 22 November 2026: a model returned tokens in another script, which would have become unsearchable signals and wasted social searches. |
| Impact | AI-discovered hashtags in non-Latin scripts (for example Hausa written in Ajami) are not used as search terms. Keywords and hashtags that analysts enter for a directed flow or a schedule are not affected. |
| Evidence | The AI module of the 22 November 2026 release (since CL-42: `integrations/ai/analysis.py`); automated tests |
| Proposed classification | Minor (output validation; NITDA may judge the language coverage material) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-19

## CL-20 "Enrich Signal" and queued enrichment tasks under the enrichment switch

| Field | Entry |
|:---|:---------|
| Type | Data and scope (defect fix; completes CL-06) |
| Description | The "Enrich Signal" action on a signal's page (`POST /api/v1/signals/{id}/enrich/`) is refused while `ENRICHMENT_ENABLED` is off: the server answers HTTP 409 with the message "Author enrichment is switched off on this platform until the data protection impact assessment approves it." and queues nothing. An enrichment task already queued does nothing if it runs while the switch is off. |
| Reason | Defect KD-02 (C-01; A-05 finding F-01), found on 22 November 2026: the action queued author-profile enrichment through the enrichment provider (C-08 P4) without checking the switch, so profiling could run while it was meant to be off wherever a key for that provider was configured. |
| Impact | Every enrichment path (the flows' step, the signal action and queued tasks) is under the one switch. No change to scope or data categories. The console still shows the button and does not yet show the refusal message to the user (defect KD-12, C-01). Production is still to hold no key for the enrichment provider until the DPIA approves enrichment. |
| Evidence | `signals/views.py`, `signals/tasks.py`; automated tests `signals/tests/test_enrich_endpoint.py` and `flows/tests/test_enrichment_gate.py` |
| Proposed classification | Minor (defect fix in a data-protection control; no change to scope) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release; not yet in production. Enrichment is still off; since CL-42 it is also refused at the BeeSoft Social API for every client. |

Table: CL-20

## CL-21 Suppressed authors' posts left out of the run's later steps

| Field | Entry |
|:---|:---------|
| Type | Data (minimisation; defect fix) |
| Description | The social-listening step did not store the posts of authors on the suppression list (CL-04), but the list of posts it passed to the run's later steps still included them. That list now leaves them out too, so a suppressed author's text is not sent to the AI service for narrative analysis. |
| Reason | A-05 finding F-04 (22 November 2026): a suppressed author's post text could reach the AI provider (C-08 P1) once more in the same run (it was not stored). |
| Impact | Suppression covers every step of a run. Less personal data reaches the AI provider. No change to scope or data categories. |
| Evidence | `flows/tasks/social_listening.py`; automated test `flows/tests/test_suppression_context.py` |
| Proposed classification | Minor (defect fix; reduces data shared with a fourth party) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release; not yet in production |

Table: CL-21

## CL-22 Sign-out revokes the session on the server

| Field | Entry |
|:---|:---------|
| Type | Design (security; defect fix) |
| Description | "Logout" in the console clears the tokens in the browser and asks the server to revoke the session's refresh token (`POST /api/v1/auth/logout/`), so the session cannot be renewed after sign-out. Each sign-out is recorded in the audit trail as `auth.logout`. An access token already issued stays valid until it expires (at most one hour). The console does not yet sign a user out after a period of inactivity: planned (A-04). |
| Reason | Defect KD-10 (C-01): sign-out cleared the session in the browser only; the refresh token stayed valid on the server for up to one day, so a copied token outlived the sign-out. |
| Impact | A copied refresh token stops working at sign-out. One more audit event per sign-out, holding the same staff data as the other sign-in events (CL-03). No change to scope or data categories. |
| Evidence | `users/views.py` (`LogoutView`); console `lib/api/auth.ts`; automated tests `users/tests/test_security.py` |
| Proposed classification | Minor (security hardening) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release (back end and console); not yet in production |

Table: CL-22

## CL-23 Settings passed to the containers; number of proxies

| Field | Entry |
|:---|:---------|
| Type | Hosting (design) |
| Description | Settings that Django reads but the deployment kit did not pass to the containers are now passed, with their documented defaults: `SENTINEL_AUTH_RATE` and `SENTINEL_MFA_RATE` (rate limits), `MFA_ISSUER` (the name shown in authenticator apps), `SENTINEL_SSL_REDIRECT`, `SENTINEL_HSTS_SECONDS`, `CORS_EXTRA_ORIGINS` and `DASHBOARD_CACHE_SECONDS` (CL-25). A new setting, `SENTINEL_NUM_PROXIES`, tells the platform how many proxies stand in front of it, so that it reads the client's IP address correctly for the rate limits and the audit trail: 2 by default (front door and gateway), 3 behind NITDA's load balancer (TLS mode `off`, CL-12). |
| Reason | Found on 22 November 2026: these values could be written in the server's settings file but did not reach the application, which kept its built-in values; and the number of proxies was fixed, so behind a load balancer the rate limits and the audit trail would have used the wrong address. |
| Impact | The settings described in D-07 and C-07 (section 5.8) take effect when set. ITD's choice of TLS mode decides `SENTINEL_NUM_PROXIES`. No change to scope, integrations or data categories. |
| Evidence | `deploy/compose.yaml`, `deploy/sentinel.env.example`, `project_sentinel/settings/production.py` |
| Proposed classification | Minor (configuration; detail of CL-12 and CL-15) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending (ITD: TLS mode, which sets the number of proxies) |
| Status | Implemented in the 22 November 2026 release |

Table: CL-23

## CL-24 Backups encrypted from the first one in production

| Field | Entry |
|:---|:---------|
| Type | Design (operations) |
| Description | The backup encryption key (CL-10) is now given when the server is installed: `deploy.sh` passes `SENTINEL_BACKUP_AGE_RECIPIENT` from `deploy/environments/production.env` to `setup.sh --backup-recipient`, so the very first production backup is already encrypted. The value is a required placeholder until NITDA's backup custodian provides the age public key, and the deployment kit refuses to deploy while a placeholder is left. |
| Reason | The key used to be set after installation, so the first production backup would have been written unencrypted and had to be replaced by hand. |
| Impact | No unencrypted backup is written in production, and no step to replace one is needed. The custodian's public key is needed before installation (C-01, decision 1). |
| Evidence | `deploy/setup.sh`, `deploy/deploy.sh`, `deploy/environments/production.env` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending (ITD: the backup custodian and the public key) |
| Status | Implemented in the 22 November 2026 release |

Table: CL-24

## CL-25 Performance fixes after the first load test

| Field | Entry |
|:---|:---------|
| Type | Design (performance) |
| Description | The first load test of the release candidate failed (D-03). Changes: engagement analytics and the dashboard aggregates are computed in the database instead of in the application; the dashboard and analytics aggregates are cached for `DASHBOARD_CACHE_SECONDS` (60 seconds in production; the same figures for every user); the sessions list counts each session's posts and articles in the list's own query instead of running extra queries for every row; database indexes are added on posts (publication time, newest first, and creation time) and on articles (creation time), migration `listening/0005_performance_indexes`; the top-engaged posts endpoint ranks posts in the database query on PostgreSQL instead of loading every post of the period into the application. |
| Reason | Load test of 22 November 2026 on the local production-mode stack (D-03). |
| Impact | Dashboard and analytics figures can be up to 60 seconds old. No change to what is shown, or to scope, integrations or data categories. Results of the load tests before and after the changes: D-03. |
| Evidence | `reporting/aggregators.py`, `reporting/views.py`, `listening/views.py`, `listening/migrations/0005_performance_indexes.py`; automated tests `reporting/tests/test_performance.py`; load tests (D-03) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-25

## CL-26 OpenAPI description completed

| Field | Entry |
|:---|:---------|
| Type | Design (documentation) |
| Description | `docs/openapi.yaml` (OpenAPI 3.1) describes every implemented route: 94 paths, including two-step sign-in, sign-out, the audit trail, the administrator's reset of two-step sign-in, and posts by session and by signal, with the real servers (the production hostname as a variable; staging) and the real rate limits. |
| Reason | The file lacked 15 implemented routes (found on 22 November 2026). Checklist D-07 (technical documentation); the VAPT scope (D-02). |
| Impact | None on function. Testers and integrators work from a complete description of the API. |
| Evidence | `docs/openapi.yaml` |
| Proposed classification | Minor (documentation) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-26

## CL-27 The news provider's attribution in the console

| Field | Entry |
|:---|:---------|
| Type | Integration (licence condition) |
| Description | The dashboard's "Recent News" card shows the attribution that the news provider's (C-08 P3) terms require wherever its articles are shown, naming the provider, with a link to it. |
| Reason | A-05 finding F-07: the attribution was missing. |
| Impact | Meets the licence condition in the console. PDF reports that list news articles do not show it yet: open (A-05, F-07). |
| Evidence | Console `app/(dashboard)/dashboard/page.tsx` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the console in the 22 November 2026 release; PDF reports open. Superseded by CL-47 (proposed): the dashboard shows "News: BeeSoft Social API", and BeeSoft, as the licensee, is responsible for the attribution its plan requires. |

Table: CL-27

## CL-28 Create-user dialog: 12-character passwords, no email promised

| Field | Entry |
|:---|:---------|
| Type | Design (defect fix) |
| Description | The console's "Create New User" dialog refuses passwords shorter than 12 characters ("Password must be at least 12 characters"), as the server does, and says: "Give them their sign-in details yourself, through a secure channel: no email is sent." It no longer says that the user will receive login credentials. |
| Reason | Defect KD-07 (C-01): the dialog checked 8 characters and promised an email that the platform does not send. |
| Impact | None on function or data. Administrators give the first password through the agreed channel (C-07, section 5.2). |
| Evidence | Console `components/users/create-user-dialog.tsx` |
| Proposed classification | Minor (defect fix) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-28

## CL-29 Failed and stale flows marked failed correctly

| Field | Entry |
|:---|:---------|
| Type | Design (defect fix) |
| Description | The flow runner's error path and the stale-flow clean-up (`FlowStateManager.cleanup_stale_executions`, which marks flows still running after a given number of hours as failed) now call the method that marks a flow failed with the right argument (`step_name`). A flow that fails with an unexpected error shows "Failed" instead of staying "Running", and the clean-up can be used. |
| Reason | Defect KD-08 (C-01): both used a wrong argument name, so such flows stayed "Running" and schedules set to "skip if running" stopped firing; the clean-up stopped with an error at the first flow. |
| Impact | A failed flow no longer blocks its schedule. A flow stopped by the worker's time limit or by a worker restart still needs "Terminate", or the clean-up run by the server operator; the clean-up is not scheduled (D-07, runbook R-10). |
| Evidence | `flows/engine/state.py`, `flows/tasks_runner.py`; automated test `flows/tests/test_stale_flows.py` |
| Proposed classification | Minor (defect fix) |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-29

## CL-30 CPU limits for `migrate` and the production `edge`

| Field | Entry |
|:---|:---------|
| Type | Hosting (design) |
| Description | The one-off `migrate` service is limited to 1 CPU and the production `edge` to 0.5 CPU, so that every container has a memory and a CPU limit (CL-13). The deployment documentation also says to raise `SENTINEL_WORKER_MEMORY_SWAP` above `SENTINEL_WORKER_MEMORY` whenever the worker's memory is raised. |
| Reason | These two services had no CPU limit (found on 22 November 2026); B-03 hardening. |
| Impact | None on function. |
| Evidence | `deploy/compose.yaml`, `deploy/compose.standalone.yaml` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-30

## CL-31 Release bundle built with Linux's tar as well as macOS's

| Field | Entry |
|:---|:---------|
| Type | Design (operations) |
| Description | `deploy/make_bundle.sh`, which packs the back end and the console into the release bundle, works with Linux's GNU tar as well as macOS's bsdtar, so the deployment kit runs from either. |
| Reason | The script used options that only macOS's tar accepts (found on 22 November 2026). |
| Impact | None on function. The bundle's content is unchanged: no extended attributes or macOS metadata, files owned by root. |
| Evidence | `deploy/make_bundle.sh` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-31

## CL-32 Each stored AI result records the provider and model that produced it

| Field | Entry |
|:---|:---------|
| Type | Design (AI traceability) |
| Description | Each AI analysis result that a flow stores (signal discovery, sentiment and emotion, narrative analysis) records, with its raw result, the provider, the model and the task that produced it (for example the AI provider's name, the name of the default model then in use (B-05 §5.3) and `sentiment`). |
| Reason | Models are retired and replaced (CL-09), and the per-task settings can give tasks different models: every analysis must be attributable to the model that made it (B-05). |
| Impact | Results can be traced to their model in reviews, complaints and re-evaluations. No personal data is added. Results stored before this release do not carry the record. |
| Evidence | `integrations/base/ai.py` (`model_info`); `flows/tasks/signal_discovery.py`, `flows/tasks/sentiment_analysis.py`, `flows/tasks/narrative_analysis.py`; automated test `flows/tests/test_ai_traceability.py` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release. Since CL-46 the record names the service, the task, the model alias and the build (`{"service": "beesoft-social-api", "task", "model": <alias>, "build"}`); B-05 maps aliases to models. |

Table: CL-32

## CL-33 Every list accepts `page_size`, as the OpenAPI file describes

| Field | Entry |
|:---|:---------|
| Type | Design (API) |
| Description | The API's lists return 20 items a page by default and now accept `?page_size=` up to 100 (the audit list up to 200), through one pagination class for the whole API (`common/pagination.py`). |
| Reason | The OpenAPI file offered `page_size` on every list while only the audit list honoured it; clients (and the console, B-06 FR-02) need it to page through long lists. |
| Impact | Larger pages on request; the cap keeps each response bounded. No change for clients that do not use the parameter. |
| Evidence | `common/pagination.py`; `project_sentinel/settings/base.py`; automated test `users/tests/test_security.py` (`PaginationTests`) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, before deployment to production |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-33

## CL-34 Base images refreshed and pinned; security updates applied at every build

| Field | Entry |
|:---|:---------|
| Type | Design (supply chain) |
| Description | The gateway and edge images move from Caddy 2.10.2 to **Caddy 2.11.9**; the database and backup images from the floating tag `postgres:16-alpine` to **`postgres:16.16-alpine`** (the backup's client tools stay the same release as the server). Every image applies its distribution's security updates when it is built (`apk upgrade` on Alpine, `apt-get upgrade` on Debian). The console's runtime image no longer contains npm, npx and corepack, which it never runs. Release builds always fetch the newest build of each pinned base image (`docker compose build --pull`); the database image is built too since CL-36. |
| Reason | The image scans of the release candidate (Grype over the SBOMs, C-04 section 5) found critical and high vulnerabilities for which fixes existed: in the Caddy binary's Go modules, in the older Alpine packages of the Caddy and PostgreSQL images, and in the npm tooling bundled with the Node.js base image. |
| Impact | No change of behaviour: the gateway and every edge configuration validate unchanged under Caddy 2.11.9; PostgreSQL 16.16 is a minor release of the same major version (same data format, no dump and restore). A release build needs the image registries (as it already needs PyPI and npm). The remaining vulnerabilities are those without a fix from the distribution (C-04 section 5; B-03 P15). |
| Evidence | `deploy/gateway/Dockerfile`, `deploy/edge/Dockerfile`, `deploy/backup/Dockerfile`, `deploy/api/Dockerfile`, `deploy/compose.yaml`, `deploy/lib.sh` (`build_and_start`); the console's `Dockerfile`; scans before and after: `compliance/evidence/security/2026-11-22/` and its folder `after-base-image-refresh/` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-34

## CL-35 Cross-origin isolation headers; the Content-Security-Policy's image sources narrowed

| Field | Entry |
|:---|:---------|
| Type | Design (security) |
| Description | The gateway adds `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Resource-Policy: same-origin` to every response, and the Content-Security-Policy's image sources narrow from any HTTPS site to the platform's own origin and `api.dicebear.com`, which serves the Deep Trace preview's sample avatars (KD-01). |
| Reason | The DAST baseline scan (C-03 section 4.6) reported the wildcard image source and insufficient isolation of the console against Spectre-class side channels. |
| Impact | Another site can no longer keep a handle on a console window or load the console's resources, and an injected image tag can no longer reach an arbitrary site. `Cross-Origin-Embedder-Policy` is not set, as it would block the preview's sample avatars; `'unsafe-inline'` for scripts and styles remains until the nonce-based policy (B-03 P14). |
| Evidence | `deploy/gateway/Caddyfile`; `compliance/evidence/security/2026-11-22/after-base-image-refresh/` (`headers.txt`, the ZAP baseline, the console walk-through) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-35

## CL-36 Database container without root or capabilities; `gosu` removed

| Field | Entry |
|:---|:---------|
| Type | Design (security) |
| Description | The database runs from its own image, `sentinel-db` (`deploy/db/Dockerfile`): the official `postgres:16.16-alpine` image with Alpine's security updates, started as the `postgres` user. The official entrypoint starts as root only to fix the data folder's owner and then steps down with `gosu`; started as `postgres` it skips that step, so the container now has the same hardening as the others: no Linux capabilities, a read-only file system (writable: its data volume, its socket folder and `/tmp`) and no privilege escalation. `gosu` is removed from the database image and from the backup image, which never used it. |
| Reason | The database was the one internal container that started as root with Docker's default capabilities. The image scans (C-04 section 5) also flagged `gosu`, a Go program built with an old Go release, for critical and high vulnerabilities of its Go runtime, in both images; the official image also lagged behind Alpine's security updates. |
| Impact | Existing data volumes keep working (their files already belong to `postgres`), and a new volume initialises as before: both checked on a fresh and on an existing volume, and on the production-mode stack (200,000 posts, the audit chain verified, the restore test passed). Operators' `dc.sh exec db ...` commands run as `postgres`. The only container with a capability is now the production edge, which binds ports 80 and 443. |
| Evidence | `deploy/db/Dockerfile`, `deploy/backup/Dockerfile`, `deploy/compose.yaml` (service `db`), `deploy/lib.sh` (build and SBOM lists), `deploy/update.sh`; `compliance/evidence/security/2026-11-22/after-base-image-refresh/` |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-36

## CL-37 Malformed parameters and NUL characters answered with HTTP 400 instead of 500

| Field | Entry |
|:---|:---------|
| Type | Design (API; defect fix) |
| Description | Query and path parameters are read strictly (`common/params.py`): a UUID, date, date-time or whole number of the wrong form is answered with HTTP 400 naming the parameter. The list filters of posts, news, signals, alerts and reports, the by-session and by-signal lookups, the top-engaged posts and the dashboard and analytics endpoints use it. As a safety net, the API's exception handler (`common/api_errors.py`) answers Django's `ValidationError`, which the database layer raises when a lookup gets a value of the wrong form, with HTTP 400. A request whose path or query string carries a NUL character, which PostgreSQL text cannot hold, is refused with HTTP 400 before it reaches a view (`common/middleware.py`); request bodies are already covered by DRF, whose text fields refuse NUL characters. |
| Reason | The DAST API scan (C-03 section 4.6) found these endpoints answering HTTP 500 to values such as `session_id=abc`, `date_from=yesterday` or `days=x`: thousands of server errors in one scan, each logged with its stack trace. No data was disclosed (error pages carry no details in production), but server errors on ordinary bad input hide real faults and would be reported by the VAPT. |
| Impact | Clients that send well-formed values see no change; numbers outside their range are still brought within it (for example `days` between 1 and 90). A client that sent a malformed value now gets 400 with the reason instead of 500. |
| Evidence | `common/params.py`, `common/api_errors.py`, `common/middleware.py`, `project_sentinel/settings/base.py` (`EXCEPTION_HANDLER`, `MIDDLEWARE`), the views of `listening`, `signals`, `alerts` and `reporting`; automated tests `common/tests/test_params.py`; the DAST API scans (`compliance/evidence/security/2026-11-22/after-base-image-refresh/`: first, second and final runs) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-37

## CL-38 API workers no longer recycled; keep-alive limits aligned

| Field | Entry |
|:---|:---------|
| Type | Hosting (defect fix) |
| Description | gunicorn no longer restarts each API worker after about 1,000 requests (`max_requests` 0 by default; `SENTINEL_MAX_REQUESTS` turns it back on). Its idle connections from the gateway stay open 75 seconds (`SENTINEL_KEEPALIVE`), while the gateway closes idle connections to the API after 60 seconds and to the console after 4 seconds (below Node.js's 5), so the gateway, not the server behind it, always closes an idle connection first. |
| Reason | The DAST API scans had write requests (POST, PATCH) fail with HTTP 502: 16 in the first scan and 28 in the second. Each of the 28 came within 2 seconds of gunicorn recycling a worker, which drops the requests waiting on that worker's connections; the gateway retries reads but cannot safely retry writes. The keep-alive limits (gunicorn's default 2 seconds against the gateway's 2 minutes) allowed the same failure when an idle connection was closed. |
| Impact | Under load, writes no longer fail at random. Without recycling, the API processes run until the next release or restart: memory stays bounded by the container's cap, and the API container's memory is checked monthly (D-12). |
| Evidence | `deploy/api/gunicorn.conf.py`, `deploy/gateway/Caddyfile`, `deploy/compose.yaml`, `deploy/sentinel.env.example`; gateway and gunicorn logs of the second DAST API scan (502s matched to worker restarts); the final DAST API scan |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the 22 November 2026 release |

Table: CL-38

## CL-39 Certificates from Let's Encrypt only

| Field | Entry |
|:---|:---------|
| Type | Hosting (supply chain) |
| Description | In TLS mode `auto`, the production edge requests its certificate from Let's Encrypt only (`cert_issuer acme` in `deploy/edge/edge-auto.caddyfile`). |
| Reason | Without it, Caddy falls back to a second certificate authority (ZeroSSL) when Let's Encrypt is unavailable, a provider not disclosed in C-08. |
| Impact | Let's Encrypt is the only certificate authority contacted, as C-08 and B-02 state. No change in the `files`, `internal` and `off` modes, or on staging. |
| Evidence | `deploy/edge/edge-auto.caddyfile` (configuration adapted by Caddy 2.11.9: one issuer, ACME with Let's Encrypt) |
| Proposed classification | Minor |
| Notified to the Desk Officer | With this pack, for information |
| Decision | Pending |
| Status | Implemented in the release candidate on 23 November 2026 |

Table: CL-39

## CL-40 Post authors and links shown on the signal page

| Field | Entry |
|:---|:---------|
| Type | Design (console; defect fix) |
| Description | The console's signal page shows each collected post's author (handle and display name, where the source gives them) and a link to the original post on its platform; the dashboard's recent news and post feeds can be scrolled. |
| Reason | The API already returned these fields, but the console read them under the wrong names and showed "Unknown"; analysts need the author and the original post to judge a post in context. |
| Impact | No new data is collected or stored: author handles and names were already held and returned by the API. Console users now see them, as the DPIA draft assumes (D-06). |
| Evidence | The console's `lib/api/posts.ts`, `lib/api/signals.ts` and the signal page (`app/(dashboard)/signals/[id]/page.tsx`) |
| Proposed classification | Minor (defect fix; no new data) |
| Notified to the Desk Officer | With this pack |
| Decision | Pending |
| Status | Implemented on staging, 19 November 2026 |

Table: CL-40

## CL-41 Deployment stack replacing Phase I's Docker files

| Field | Entry |
|:---|:---------|
| Type | Hosting (design) |
| Description | Phase I ran Django's development server and the Django-Q2 worker in two containers sharing a SQLite file. The deployment kit (`deploy/`) replaces this with a stack of PostgreSQL 16, the API under gunicorn, the worker, the console in its own container, a gateway (Caddy), a nightly backup service and, for production, an edge with TLS; one command installs, updates and rolls back. |
| Reason | The development server and SQLite are not fit for production: no concurrency for several users, no database-level controls (the audit trail's append-only trigger needs PostgreSQL), no backups, no TLS. |
| Impact | Data moves from a file to a PostgreSQL database in a Docker volume, with nightly encrypted backups. The design is described in B-01 and D-07; production on NITDA's infrastructure is CL-01 and the front door CL-12. |
| Evidence | `deploy/` (compose files, Dockerfiles, `lib.sh`, `deploy.sh`); the Phase I files removed from the repository (`Dockerfile`, `docker-compose.yml`, `entrypoint.sh`); verification record of the production-mode stack |
| Proposed classification | Material (hosting design) |
| Notified to the Desk Officer | With this pack |
| Decision | Pending |
| Status | Implemented; staging since 19 November 2026 |

Table: CL-41

## CL-42 News, social data and AI through the BeeSoft Social API

| Field | Entry |
|:---|:---------|
| Type | Integration |
| Description | Sentinel no longer calls the news, social data, AI and enrichment providers (C-08, P1 to P4) and holds none of their keys. It calls one BeeSoft service, the BeeSoft Social API (C-08, P0): one address (`https://social-api.beesoft.com.ng`), one client key per environment (`BEESOFT_SOCIAL_API_KEY`), POST requests with JSON bodies and a request ID, and one error envelope. Sentinel's client (`integrations/client.py`) maps the service's errors to fixed neutral messages (the service's own text goes only to the log), never logs request bodies or the key, and retries (after 5 seconds, then 10) connection errors, HTTP 502, 503 or 504 without the service's error envelope and, since the code review of 2 December 2026, the service's own short refusals `busy` and `client_quota` when the wait it asks for is 30 seconds or less (never `daily_quota` or `upstream_rate_limited`). News ingestion asks for at most 10 articles per request, one page of the news provider. Flow errors and the system status name the BeeSoft Social API, never a provider: `/api/v1/system/status/` reports one entry, `beesoft_social_api` (unconfigured, unhealthy, unavailable, healthy or degraded), with each capability's state and the service's version. The AI prompts (unchanged byte for byte), the response schemas, the clean-up of answers and the evaluation harness stay in Sentinel. Enrichment stays off in Sentinel and is refused by the service for every client. Email (C-08, P5) is unchanged: Sentinel sends it directly. |
| Reason | One controlled outbound integration: production needs one allow-listed destination instead of one per provider (B-02). BeeSoft handles the providers' and models' lifecycle behind a stable, documented interface (the service's contract, version 1), so a change of provider no longer needs a change to Sentinel's code; it still needs advance notice (C-08 §6.1). |
| Impact | Every flow depends on the service (C-08, P0: risk high); when the service cannot be reached, a flow retries and then ends with no data, as when a source fails. The providers and the data they receive are unchanged; the data now also passes through the service, in transit only (CL-43, CL-45). The settings `BEESOFT_SOCIAL_API_URL` and `BEESOFT_SOCIAL_API_KEY` replace the provider settings, which are retired (CL-50). Time budgets: CL-49. The pack is reissued at version 1.1. |
| Evidence | `integrations/client.py`, `integrations/services/`, `integrations/ai/analysis.py`, `integrations/registry.py`, `system/services.py`; contract tests against the service's published examples (`integrations/tests/contract/`, `integrations/tests/test_contract.py`); automated tests (322 back-end, 1,197 in the service; 331 and 1,234 after the fixes of the code review of 2 December 2026, C-05 §9.9); end-to-end directed and autonomous flows through the service with live providers (`compliance/evidence/verification/2026-12-02_beesoft-social-api.md`) |
| Proposed classification | Material (integrations; a new fourth party, C-08 P0) |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending |
| Status | Implemented and verified locally (1 to 2 December 2026); not deployed. Staging still runs the earlier release, which calls the providers directly, until the integration release is deployed after notice N-01. |

Table: CL-42

## CL-43 The BeeSoft Social API on BeeSoft's server in Helsinki, serving staging and production

| Field | Entry |
|:---|:---------|
| Type | Hosting (integration) |
| Description | The BeeSoft Social API (release 1.0.0) runs as one stateless instance on BeeSoft's server at Hetzner, Helsinki, Finland: the server of Sentinel's staging and BeeSoft's EFMS UAT stack, behind the shared front door (EFMS's Caddy, where TLS ends), at `social-api.beesoft.com.ng`. It serves Sentinel's staging and NITDA's production, each with its own client key, capabilities, rate limits and daily quotas (clients `sentinel-staging` and `sentinel-production`; `local` for development), counted in provider pages for news and social data; each client may have at most 16 requests in flight and all clients together at most 40, and a request body must arrive within 30 seconds. Its container runs as a non-root user with a read-only root file system, no Linux capabilities, `no-new-privileges` and memory and CPU caps. It stores nothing; its logs hold metadata only, rotated at 20 MB × 5 files (C-08, P0). On staging, Sentinel's front-door hook also accepts vetted site files of other BeeSoft services from `/opt/edge/sites.pending/` (exactly one site block, for an allow-listed host bound to one upstream, with no placeholder, quote or backslash, not even in a comment; anything else is refused): this is how the service's site reaches the shared front door. The service is to be deployed with its own kit, each server step with BeeSoft's explicit approval. |
| Reason | One instance, because the service holds its rate limits, daily quotas and AI concurrency in memory; BeeSoft's existing server, which already runs a shared front door. |
| Impact | Production data transits Finland (EU), in memory only, on a server that also runs test systems; BeeSoft staff with root access to the server can technically see it in transit (D-06, R15). The transfer basis is a decision for NITDA Legal and the DPO; an instance in Nigeria is the alternative. Production needs ITD's outbound rule from the production VM to `social-api.beesoft.com.ng` (HTTPS; B-02). Sentinel's staging stack never receives production data. |
| Evidence | The service's deploy kit (its repository's `deploy/`; kit tests: 103 passed) and client registry (`deploy/clients.conf`); Sentinel's `deploy/lib.sh` (`ensure_edge`; front-door hand-over rehearsal: 113 passed, 133 after the fixes of the code review of 2 December 2026, also on the kit-only release branch); verification record of 2 December 2026 |
| Proposed classification | Material (hosting; data location) |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending: DPO (transit through Finland); ITD (outbound rule) |
| Status | Implemented and verified locally; not deployed. DNS for `social-api.beesoft.com.ng`, read-only host checks and the staging rollout are pending, each with BeeSoft's explicit go-ahead. |

Table: CL-43

## CL-44 BeeSoft as NITDA's processor; the providers as BeeSoft's sub-processors

| Field | Entry |
|:---|:---------|
| Type | Data (roles) |
| Description | BeeSoft becomes NITDA's processor for the BeeSoft Social API. The providers behind it (C-08, P1 to P4) become BeeSoft's sub-processors, on BeeSoft's accounts; NITDA holds no account with them. NITDA keeps its own email account (C-08, P5) in production. This supersedes the account-holder part of CL-01 (production on NITDA's own provider accounts) and proposed clause AD-3.6 of A-01. |
| Reason | The service calls the providers on its operator's accounts (CL-42); one contract chain, NITDA to BeeSoft to the providers. |
| Impact | A NITDA–BeeSoft processor agreement is needed before production: the sub-processor list, advance notice of changes, no storage, audit, deletion and return. Proposed clause AD-3.6 is to be amended (Procurement and Legal). BeeSoft, as account holder, is to confirm paid tiers and processor terms with C-08 P1 to P3 (C-08 §9). Costs: A-06. Exit and continuity: E-07. |
| Evidence | C-08 version 1.1 (sections 2, 4.2 and 9); the service's client registry (`deploy/clients.conf`) |
| Proposed classification | Material (processor arrangement; contract clause) |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending: Procurement and Legal (processor agreement; AD-3.6) |
| Status | Implemented and verified locally (the service called the providers on BeeSoft's accounts); not deployed. The processor agreement is not yet in place. |

Table: CL-44

## CL-45 Author title removed from post text; "@handle" watchlist entries; no raw provider records

| Field | Entry |
|:---|:---------|
| Type | Data (minimisation; correction) |
| Description | The social data provider (C-08 P2) returned each post with an invented title of the form "@author on X" (or Instagram), which Sentinel stored at the start of the post text. The BeeSoft Social API now always removes that title, and Sentinel drops such a leading line before any AI request, which also covers posts stored earlier. Keyword-watchlist entries written as "@handle" now match the post's author, so they keep working now that the text no longer carries the handle. New posts and articles no longer store the provider's full raw record: Sentinel keeps only `{"service": "beesoft-social-api", "request_id": ...}`. |
| Reason | Correction: until this change the author's handle reached the AI provider (C-08 P1) inside the post text, contrary to CL-05 and to version 1.0 of the pack (C-08, D-06 and other documents), which said handles were not sent. The raw record held data the platform does not need (the author's follower count; for Instagram, a location tag): data minimisation (NDPA 2023 s.24). |
| Impact | Author handles no longer reach the AI provider. Posts stored earlier keep the title line in their text (it is dropped before any AI request) and keep their raw record until the clean-up command (`scrub_integration_history`) is applied: not applied anywhere; applying it needs a backup and a separate decision. Staging keeps the earlier behaviour until the integration release is deployed. |
| Evidence | `integrations/ai/analysis.py`; `alerts/matchers.py`; `integrations/services/`; automated tests; end-to-end runs: 0 of 427 posts began with an author line, and each post's stored raw data holds only the service name and the request ID (verification record of 2 December 2026) |
| Proposed classification | Material (correction of a data-protection statement; less personal data shared with a fourth party) |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending: DPO (D-06) |
| Status | Implemented and verified locally; not deployed |

Table: CL-45

## CL-46 Immutable model aliases; results and evaluation runs record service, task, alias and build

| Field | Entry |
|:---|:---------|
| Type | Design (AI traceability) |
| Description | The BeeSoft Social API offers AI analysis by immutable model aliases: `bsa-ai-1` (the default for every task and every client) and `bsa-ai-2` (a candidate). An alias never points to another model; a new model gets a new alias. B-05 maps aliases to models. Sentinel names a model only by alias, first match wins: `evaluate_ai --model`, `SENTINEL_AI_<TASK>_MODEL` (discovery, sentiment, narrative), `SENTINEL_AI_MODEL`; all are empty by default, so the service uses the client's default. Each stored AI result records `{"service": "beesoft-social-api", "task", "model": <alias>, "build"}`; the build is a 12-character fingerprint that changes if the provider serves another version under the same alias. Evaluation runs name the service, the alias and the build, and are filed by alias (`compliance/evidence/ai-eval/<date>_<alias>/`). |
| Reason | Every result must be attributable to the model that made it (B-05); a change of model becomes an explicit change of alias. |
| Impact | Replaces CL-32's provider-and-model record and the model settings of CL-09. A change of alias, in Sentinel or of a client's default in the service, is a model change: evaluated, notified (C-08 §6.1) and logged here. Evaluation through the service (2 December 2026, `bsa-ai-1`): accuracy 98.8% (macro-F1 0.988); the same label as the 22 November 2026 baseline for 80 of 80 seed posts (PSI 0.000); repeatability 100%. Fairness: no systematic flip, but three of five dimensions do not meet the proposed target for the largest gap between group means (at most 0.10): ethnicity 0.223, state 0.162, party 0.106 (B-05). Results stored earlier keep their earlier record until the clean-up command is applied (not applied). |
| Evidence | `integrations/base/ai.py` (`model_info`), `integrations/ai/analysis.py`, `project_sentinel/settings/base.py`, `integrations/evaluation/`; automated test `flows/tests/test_ai_traceability.py`; `compliance/evidence/ai-eval/2026-12-02_bsa-ai-1/`; end-to-end runs: every result records `bsa-ai-1`, build `526886573e99` |
| Proposed classification | Minor |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending |
| Status | Implemented and verified locally; not deployed |

Table: CL-46

## CL-47 Dashboard attribution "News: BeeSoft Social API"

| Field | Entry |
|:---|:---------|
| Type | Integration (licence) |
| Description | The dashboard's news attribution reads "News: BeeSoft Social API". BeeSoft holds the news licence (C-08 P3) and is responsible for the attribution its plan requires. |
| Reason | The news provider is BeeSoft's sub-processor, on BeeSoft's licence (CL-44); the platform names no provider (CL-42). |
| Impact | Supersedes CL-27. BeeSoft is to confirm that its plan permits this wording (C-08 §9). PDF reports that list news articles carry no attribution (A-05, F-07). |
| Evidence | Console `app/(dashboard)/dashboard/page.tsx` |
| Proposed classification | Minor |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending |
| Status | Implemented locally in the console; not deployed |

Table: CL-47

## CL-48 Eight neutral news categories

| Field | Entry |
|:---|:---------|
| Type | Design (vocabulary) |
| Description | News categories are eight neutral values: politics, economy, security, social, technology, sports, entertainment, other. Economy, security and social now filter; before, they were silently ignored. Older stored values are mapped (business to economy; crime to security; science to technology; health, education, environment, lifestyle, food and tourism to social; top, world and domestic to other). Country: lower-case ISO alpha-2; empty means `ng`. |
| Reason | A vocabulary that names no provider's categories (CL-42); a defect: three of the platform's categories did not filter. |
| Impact | A flow set to economy, security or social now gets articles of that category only. The OpenAPI file lists the neutral values (`NewsCategory`). Records stored earlier keep their older values until the clean-up command is applied (not applied). |
| Evidence | `integrations/services/news.py`; `docs/openapi.yaml` (`NewsCategory`); automated tests |
| Proposed classification | Minor |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending |
| Status | Implemented and verified locally; not deployed |

Table: CL-48

## CL-49 Articles without full text; bounded time budgets; scraping runs capped

| Field | Entry |
|:---|:---------|
| Type | Design (defect fixes) |
| Description | Articles without full text use their description in signal discovery and narrative analysis; an empty content field no longer makes the step fail. Bounded time budgets replace provider waits of up to 30 minutes: the service's budgets are 45 seconds for news, 35 for social data, 300 for AI (retries included) and 180 for scraping, and Sentinel's client waits the budget plus 30 seconds (75, 330 and 210 seconds). Past its budget a request ends with a neutral error. Scraping runs are capped in cost by the service (enrichment is refused in any case). |
| Reason | Defects: a flow could fail on an article without content; a provider wait could hold a worker for up to 30 minutes. |
| Impact | A flow no longer waits up to 30 minutes on a provider; a request that runs out of time ends with an error, as when a source fails. No change to scope, integrations or data categories. |
| Evidence | `flows/tasks/signal_discovery.py`, `flows/tasks/narrative_analysis.py`, automated test `flows/tests/test_news_content.py`; `integrations/client.py`; the service's time budgets (its README) |
| Proposed classification | Minor |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending |
| Status | Implemented and verified locally; not deployed |

Table: CL-49

## CL-50 Deployment kit, security scans and dependency lock

| Field | Entry |
|:---|:---------|
| Type | Hosting (operations) |
| Description | Sentinel's deployment kit: the `--keys` upload is authoritative for its key names (a key missing from the keys file is removed from the server's settings file); provider settings that no release reads any more are removed from the server's settings file after a healthy start (`dc.sh retired-keys`); a missing client or email key is warned about; the front door's configuration is validated from a private stage, of which only the files the validation container reads are made readable (since the code review of 2 December 2026). The security scans cover three repositories: the back end, the console and the BeeSoft Social API (only counts in the pack; the service's raw results stay in its repository, available on request). The providers' client libraries and their dependencies (14 pins) are removed from Sentinel, and `constraints.txt` is refrozen from the api image (2 December 2026, 38 packages). |
| Reason | Keep the server's settings file in step with the release; scan everything the platform depends on. |
| Impact | No change to function, scope or data. The kit changes reach the server with the staging rollout (not yet). Scan results of 2 December 2026: `compliance/evidence/security/2026-12-02/summary.md` (C-03). |
| Evidence | `deploy/deploy.sh`, `deploy/lib.sh`, `deploy/dc.sh`; kit tests (key transport: 80 passed; front-door rehearsal: 133 passed); `compliance/tools/security-scan.sh`; `requirements.txt`, `constraints.txt` |
| Proposed classification | Minor |
| Notified to the Desk Officer | Advance notice N-01 of 2 December 2026 (C-08 §6.1), before implementation on staging |
| Decision | Pending |
| Status | Implemented and verified locally; not deployed |

Table: CL-50

# 5. Inputs needed from NITDA

- NITDA decisions on CL-01 (ITD, B-02), CL-04 (retention period, DPO), CL-06 (DPO and Product Owner), CL-09 (Product
  Owner and ITSA&G), CL-10 and CL-24 (backup custodian, the custodian's age public key and backup storage, ITD), CL-12
  and CL-23 (TLS mode, which also sets the number of proxies, ITD) and CL-19 (language coverage).
- The Desk Officer's classification (material or minor) of each entry, and any re-assessment ITSA&G requires.
- Issue 1.1: the Desk Officer's acknowledgement of notice N-01 and the routing of CL-42 to CL-45 (proposed material)
  to ITSA&G; the NITDA–BeeSoft processor agreement and the amendment of proposed clause AD-3.6 (Procurement and Legal;
  CL-44); the DPO's decision on production data in transit through Finland, or an instance in Nigeria (CL-43; D-06,
  R15); ITD's outbound rule from the production VM to `social-api.beesoft.com.ng` (HTTPS; CL-42, CL-43; B-02); the
  DPO's review of the correction on author handles (CL-45; D-06).
