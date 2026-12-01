---
ref: D-01
title: As-Built Statement and Conditions-Closure Table
item: "As-built confirmation and a conditions-closure table showing each Phase 2 condition and its evidence; confirmation of no unauthorised scope change"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# Purpose and scope

Checklist item D-01 (DSGF ref Ph3 A, F) opens the Phase 3 Clearance pack. BeeSoft submits:

1. an **as-built statement**: what was built against the design submitted for review, with versions and environments;
2. a **conditions-closure table**: each Phase 2 condition, here taken as checklist items A-01 to D-13, with the
   evidence that closes it and its status;
3. a **confirmation of no unauthorised scope change**, tied to C-02 Change Log.

The Desk Officer checks these against the Phase 2 form, confirms that every condition has evidence, and opens the
Phase 3 request.

This issue describes the release candidate of 22 November 2026, verified on a local production-mode stack. Production
(NITDA's infrastructure in Nigeria) does not exist yet. The statement is completed with the final release's details
when the pack is submitted; the fields to complete are in square brackets.

Status words in the closure table are those of the checklist: **Open** (not started or not submitted) and **In
progress** (submitted or partly done). Only the Desk Officer, with the ITSA&G reviewer, marks an item **Verified**;
this document never does.

| D-01 element (checklist) | Section |
|:------------------------------------------------------|:------------------------------------------|
| As-built confirmation | As-built statement |
| Conditions-closure table: each Phase 2 condition and its evidence | Conditions-closure table |
| Confirmation of no unauthorised scope change | Confirmation of no unauthorised scope change |
| Desk Officer: check against the Phase 2 form | Conditions-closure table (DSGF references); Inputs needed |

# As-built statement

## Identification

| Field | Entry |
|:------------------------------|:------------------------------------------------------------------------|
| System | NITDA Social Media Trends Analytics Platform (AI), Phase II ("Project Sentinel") |
| Engagement | NITDA/ITD/DSGF-ENG/NSMTAP/2026 |
| Contractor | BeeSoft |
| Release | [release version] (`<backend commit>-<console commit>`; must not end in `-dirty`) |
| Backend commit; console commit | [commit IDs] |
| Date of the release | [date] |
| SBOMs of the release | `compliance/evidence/releases/<version>/sbom/` (one CycloneDX file per image; C-04 Software Bill of Materials Report, D-09 Final SBOM and Vulnerability Summary) |
| Design it is compared with | B-01 High-Level and Low-Level Design, version [ ], as reviewed by ITSA&G [decision reference] |
| Statement date | [date] |

## What was built, against the design

| Area | As built (release candidate, 22 November 2026) | Design reference | Difference; C-02 entry |
|:----------------|:----------------------------------------------------------------|:------------|:------------------------------|
| Sentinel Flows | Autonomous and directed flows run by a background worker; schedules (daily, weekly, monthly); cancellation | B-01 §2.1, §11.2 | CL-29 (failed and stale flows marked failed correctly: known defect KD-08 closed) |
| Social platforms | X and Instagram, through API Direct | B-01 §2.4 | Facebook, YouTube and TikTok are Phase II scope, not integrated; subject to platform access (B-04) and the final platform list (A-01 ToR Clarification and Proposed Contract Addendum; A-02 Inception Report) |
| News | NewsData.io | B-01 §7 | None |
| AI | Google Gemini API; default model `gemini-3.5-flash-lite`, with optional per-task models; prompts carry post text and platform only; neutrality instruction in the sentiment prompt; results paired with posts by post number; AI-proposed hashtags limited to Latin-script words; each stored AI result records the provider and model that produced it | B-01 §11.4; B-05 AI Governance | CL-05, CL-07, CL-08, CL-09, CL-19, CL-32. No evaluated model meets every proposed fairness target (B-05) |
| Alerts | Content flags (AI at probability ≥ 0.5; keyword watchlists) grouped into alerts with a severity; analysts acknowledge, resolve or dismiss; emails (Resend) without post text or author | B-01 §11.5 | Known defect KD-09 (duplicate emails possible) |
| Reporting | Dashboard, analytics, PDF and CSV reports and exports; dashboard and analytics aggregates computed in the database and cached for 60 seconds | B-01 §11.9 | CL-25 (performance fixes after the first load test; D-03); known defect KD-04 (two dashboard figures are fixed values); CL-27: the "Powered by NewsData.io API" attribution is on the console's dashboard but not yet in PDF reports that list news articles (A-05 F-07) |
| Users and access | Four roles; module × action permissions; two-step sign-in required for administrators; sign-out revokes the refresh token on the server; no inactivity time-out yet (planned) | B-03 Security Design and Threat Model | CL-02, CL-15, CL-22 (sign-out: known defect KD-10 closed), CL-28 (create-user dialog: KD-07 closed) |
| Audit trail | Append-only; the database refuses updates (other than detaching a deleted user's account), deletions of rows younger than 365 days and truncation; kept 400 days; hash-chained seals every 10 minutes with `verify_audit_chain` | B-03 | CL-03, CL-16 |
| Data protection | Retention purge (period awaits the DPO); author erasure and suppression (a suppressed author's posts are also left out of the run's later steps, so their text never reaches the AI provider) | A-09 Data Inventory, Classification and DPIA Screening; D-06 DPIA | CL-04, CL-21; B-01 open item O-6 (two kinds of extract not removed by erasure) |
| Enrichment and Deep Trace | Enrichment switched off platform-wide until the DPO approves it: the flows' enrichment step is skipped, and the signal page's "Enrich Signal" action is refused (HTTP 409) while `ENRICHMENT_ENABLED` is off, with tasks queued earlier skipped. Deep Trace is a Phase II capability; its page is a preview with static sample data. | B-01 §2.4 | CL-06, CL-20 (the gate is complete since 22 November 2026: known defect KD-02 closed; production also holds no Apify key until the DPIA approves enrichment); known defect KD-01 (the preview carries no preview label, its sample data names real public figures with illustrative "threat levels", and its avatars load from DiceBear in the viewer's browser; kept as it is in the Phase I console; BeeSoft recommends changing it before further demonstrations; decision: BeeSoft and the Product Owner); CL-14 (Apify's X-thread actor retired) |
| Security headers and output safety | HSTS, Content-Security-Policy, X-Frame-Options, nosniff, Referrer-Policy, Permissions-Policy; escaped PDF text; neutralised CSV formula cells | B-03 | CL-15, CL-17 |
| Supply chain | Pinned dependencies and a frozen lock; CycloneDX SBOM per image per release; security patches of 22 November 2026 | C-03 Secure Development Evidence Report; C-04 Software Bill of Materials Report | CL-11, CL-18 |
| Hosting and deployment | One-command deploy kit (runs from macOS or Linux); Sentinel's own front door for production, with a configurable proxy count (`SENTINEL_NUM_PROXIES`: 2, or 3 behind NITDA's load balancer in TLS mode `off`); configurable container sizes; production on NITDA's VM in Nigeria (kit ready; values awaited from ITD) | B-02 Hosting Options and Data-Residency Record; D-07 Technical Documentation | CL-01, CL-12, CL-13, CL-23 (settings passed to the containers; proxy count: B-01 open item O-5 closed on 22 November 2026), CL-30 (CPU limits for `migrate` and `edge`), CL-31 (bundle built with Linux's or macOS's `tar`) |
| Backups | Nightly dumps encrypted to an offline key, in production from the first one (the custodian's public key is set at installation); restore test | D-12 Operational Readiness Pack | CL-10, CL-24 |
| API | REST/JSON under `/api/v1/`; OpenAPI 3.1 file with 94 paths, every implemented route (updated 22 November 2026) | B-01 §10 | CL-26 (B-01 open item O-1, endpoints missing from the file, closed on 22 November 2026) |
| Console System page | Shows fixed sample values, not the platform's status; not for monitoring (availability probes use `/api/v1/system/health/`) | — | Known defect KD-03 |

The known console defects are listed with their fix dates in C-01 Monthly Progress Report No. 1 (KD list). KD-02,
KD-07, KD-08 and KD-10 were fixed on 22 November 2026. The others are fixed, or accepted by the Product Owner, before
UAT and production as C-01 schedules; for the Deep Trace preview (KD-01), BeeSoft recommends changes and the decision
is BeeSoft's and the Product Owner's. This statement is updated as they close.

## Versions as built

| Component | Version |
|:----------------------------|:----------------------------------------------------------------|
| Web console | Next.js 16.4.6, React 19.2.3, on Node.js 22 |
| API and worker | Python 3.13; Django 6.0.10; Django REST framework 3.18.3; Simple JWT 5.5.1; gunicorn 23.0.0; Django-Q2 1.9.0 |
| Database | PostgreSQL 16 (psycopg 3.3.2) |
| Gateway and front door | Caddy 2.11.9 |
| Backup | PostgreSQL 16 client tools with `age` |
| AI client | google-genai 1.56.0; model `gemini-3.5-flash-lite` by default [model settings at go-live] |
| Other libraries | newsdataapi 0.1.29, httpx 0.28.1, apify-client 2.3.0, django-anymail 13.0, reportlab 4.4.3, pyotp 2.12.1, segno 1.6.6, cryptography 50.0.2, pydantic 2.12.5, psutil 7.2.1 |
| Complete lists | The release's SBOMs |

## Environments

| | Staging | Production |
|:----------------|:--------------------------------------------|:--------------------------------------------|
| Owner and place | BeeSoft: Hetzner Cloud, Helsinki, Finland; shared with another BeeSoft system | NITDA: Linux VM(s) with Docker, in Nigeria, provided by ITD |
| Address | `https://sentinel.beesoft.com.ng` | [production hostname] |
| Purpose | Development testing and demonstration; not for operational use or NITDA's live data | Operational use, after the DS Clearance Certificate and the Deployment Approval (Go-Live Gate) |
| Front door | The other system's Caddy (shared), Let's Encrypt | Sentinel's own edge (Caddy); TLS as ITD chooses |
| Deployment | `bash deploy/deploy.sh staging` | `bash deploy/deploy.sh production` (values from ITD still to come) |
| Provider accounts | BeeSoft's | NITDA's own |
| Status at 22 November 2026 | Running an earlier release; the release candidate is to be deployed (C-01) | Not yet provided |

Both use the same deploy kit, images and settings module.

## Verification of the as-built

On 22 November 2026, on a local production-mode stack (Sentinel's own edge, PostgreSQL 16, all seven services
healthy, installed with the deploy kit's own functions): 179 automated backend tests passed; the console's TypeScript
check was clean; two-step sign-in passed 17 of 17 end-to-end checks; the database refused updates, deletions and
truncation of audit rows; an encrypted backup was restored with the key and refused without it; SBOMs were produced
for all six images. Details: C-05 Test Report, D-05 Security and Compliance Evidence, D-12; load-test results and the
performance fixes they led to: D-03 Performance and Load Test Report. The same checks are run on the production VM
before go-live (E-01 Go-Live Plan and Deployment Record).

\newpage

# Conditions-closure table

The Phase 2 Pre-Clearance conditions are closed through the checklist's items. The table gives one row per item from
A-01 to D-13, with the checklist's DSGF reference so that the Desk Officer can match it to the Phase 2 form. Documents
are named by the checklist's rule: `NITDA-ITD-DSGF-ENG-NSMTAP-2026_<Ref>_v1.0` (Word and PDF). Evidence paths are in
the backend repository unless stated. Status as at 22 November 2026; the Desk Officer's tracker governs.

| Ref (DSGF) | Condition | Closing evidence: document; evidence path | Status | What remains (owner) |
|:-------|:----------------------|:----------------------------------------|:--------|:------------------------|
| A-01 (Ph2 D; Ph2 A) | ToR clarification and contract addendum | A-01 ToR Clarification and Proposed Contract Addendum | In progress | Agreement and signature (Procurement, Legal, Product Owner) |
| A-02 (Ph2 D, F) | Inception report | A-02 Inception Report | In progress | Named personnel and certifications confirmed (BeeSoft); ITSA&G review |
| A-03 (Ph2 A) | Project Charter | A-03 Project Charter: Contractor Inputs | In progress | Charter issued and signed (Product Owner) |
| A-04 (Ph2 A) | PRD with user stories and acceptance criteria (NITDA template) | A-04 Product Requirements Document | In progress | NITDA PRD template; Product Owner sign-off; ITSA&G review |
| A-05 (Ph2 B, D) | Phase I assets and gap assessment | A-05 Phase I Assets Inventory and Gap Assessment | In progress | IP position (Legal); Phase I records in a NITDA repository (Product Owner) |
| A-06 (Ph2 C) | Itemised BOQ and assumptions | A-06 Itemised Bill of Quantities and Assumptions | In progress | Reconciliation with NITDA's BOQ (Product Owner) |
| A-07 (Ph1 A, C; Ph2 C) | CBA; KPIs mapped to NDEPS and SRAP | A-07 Cost-Benefit Analysis Inputs and KPI Framework | In progress | CBA and baselines (Product Owner) |
| A-08 (Ph1 C) | Support ownership, service levels, recurrent budget | A-08 Post-Deployment Support Model, Service Levels and Warranty | In progress | Owner and recurrent budget confirmed (Product Owner) |
| A-09 (Ph2 B, E) | Data classification and DPIA screening | A-09 Data Inventory, Classification and DPIA Screening; `listening/retention.py`; `DATA_RETENTION_DAYS`, `ENRICHMENT_ENABLED` settings | In progress | DPO session, classification and screening decision (DPO) |
| B-01 (Ph2 B) | High- and low-level design; OpenAPI | B-01 High-Level and Low-Level Design; `docs/openapi.yaml`; `deploy/compose.yaml` | In progress | ITSA&G review (15 working days); B-01's remaining open items (O-1, O-2 and O-5 closed on 22 November 2026) |
| B-02 (Ph2 B, E) | Hosting decision; data residency | B-02 Hosting Options and Data-Residency Record; `deploy/environments/production.env` | In progress | ITD infrastructure decision; VM, hostname, TLS, backup storage (ITD) |
| B-03 (Ph2 B, E) | Security design | B-03 Security Design and Threat Model; `users/permissions.py`, `mfa/`, `audit/`, `common/crypto.py`, `deploy/gateway/Caddyfile` | In progress | ITSA&G security review |
| B-04 (Ph2 B, D) | Social-platform API access per platform | B-04 Social Platform API Access Plan | In progress | Written platform confirmations; final platform scope (NITDA, BeeSoft) |
| B-05 (DSGF Annex III) | AI governance | B-05 AI Governance: Model Cards, Evaluation, Fairness, Explainability and Human Oversight; `integrations/evaluation/`; `compliance/evidence/ai-eval/` | In progress | ITSA&G acceptance of the evaluation plan; fairness mitigations (B-05) |
| B-06 (Ph2 B, D) | SRS with quantified NFRs | B-06 Software Requirements Specification | In progress | Product Owner approval and baseline |
| B-07 (Ph2 E) | Ne-GIF, EA, ISO/IEC 27001 baseline | B-07 Ne-GIF, Enterprise Architecture and ISO/IEC 27001 Alignment | In progress | ITSA&G review outcome |
| B-08 (Ph2 D) | Deliverables, acceptance and payment matrix | B-08 Deliverables, Milestones, Acceptance and Payment Matrix | In progress | Agreement (Product Owner, Procurement) |
| C-01 (Ph3 A) | Monthly progress report | C-01 Monthly Progress Report No. 1 | In progress | Monthly reports to the end of the contract (BeeSoft) |
| C-02 (Ph3 A) | Change log | C-02 Change Log (CL-01 to CL-41) | In progress | Desk Officer and Product Owner assessment; ITSA&G for material changes |
| C-03 (Ph3 B, C) | Secure development evidence, Month 5 audit | C-03 Secure Development Evidence Report; `compliance/evidence/security/2026-11-22/`; `compliance/tools/security-scan.sh` | In progress | Scans re-run on the release candidate; Month 5 audit with the VAPT (D-02) |
| C-04 (Ph3 D) | SBOM per release | C-04 Software Bill of Materials Report; `compliance/evidence/releases/<version>/sbom/` | In progress | ITSA&G review and acceptance |
| C-05 (Ph3 B) | Test reports; AI evaluation | C-05 Test Report: Functional, Integration, Performance and AI Evaluation; `compliance/evidence/ai-eval/`; `compliance/evidence/load/` | In progress | Formal load test on NITDA's production-like VM (D-03); critical defects closed before UAT |
| C-06 (Ph3 B) | UAT | C-06 User Acceptance Test Plan and Scripts | In progress | Execution in the target environment; signed UAT report |
| C-07 (Ph3 D) | Draft manuals and training material | C-07 User Manual, Administrator Guide and Training Material (draft) | In progress | Feedback from the Product Owner and users; final version issued as D-11 after UAT |
| C-08 (DSGF Vendor) | Sub-contractors and fourth parties disclosed | C-08 Sub-contractor and Fourth-Party Provider Disclosure | In progress | Kept current; new entries to ITSA&G |
| D-01 (Ph3 A, F) | As-built and conditions closure | This document | In progress | Desk Officer's check; Phase 3 request opened |
| D-02 (Ph3 B) | Independent VAPT, critical and high fixed and re-tested | D-02 VAPT Scope and Readiness Statement; VAPT and re-test reports [to follow] | In progress | Tester and scope agreed; test; fixes; re-test |
| D-03 (Ph3 B) | Performance and load test against the SRS | D-03 Performance and Load Test Report; `compliance/evidence/load/`; `compliance/tools/load-test.sh` | In progress | Formal test against the SRS targets on NITDA's production-like VM before go-live; ITSA&G verification |
| D-04 (Ph3 B) | Signed UAT sign-off | D-04 UAT Sign-off Form (submitted blank, so that its wording is agreed before UAT); the signed form, UAT report and defect log (C-06) [to follow] | In progress | UAT; Product Owner's signature |
| D-05 (Ph3 C) | Security and compliance evidence | D-05 Security and Compliance Evidence | In progress | Live walkthrough with ITSA&G |
| D-06 (Ph3 C) | DPIA completed and filed | D-06 Data Protection Impact Assessment (draft for the NITDA DPO) | In progress | DPO approval and filing with the NDPC (DPO) |
| D-07 (Ph3 D) | Technical documentation and runbooks | D-07 Technical Documentation: Architecture, API, Data Flows, Deployment Manual and Runbooks; `deploy/README.md` | In progress | Final versions |
| D-08 (Ph3 D) | Source code and assets deposited; clean build | D-08 Source Code and Asset Deposit Plan; `deploy/make_bundle.sh` | In progress | Deposit and clean build in the NITDA repository (BeeSoft, ITSA&G) |
| D-09 (Ph3 D) | Final SBOM accepted | D-09 Final SBOM and Vulnerability Summary; `compliance/evidence/releases/<version>/sbom/` | In progress | Final release's SBOM; ITSA&G acceptance |
| D-10 (Ph3 D) | Knowledge transfer with ITD | D-10 Knowledge-Transfer Plan and Attendance Record | In progress | Sessions held; attendance and sign-off |
| D-11 (Ph3 D) | Manuals and completed training | D-11 User Manual and Training Completion (final) | In progress | Final manuals; training; attendance report |
| D-12 (Ph3 E) | Operational readiness; restore test demonstrated | D-12 Operational Readiness Pack; `deploy/`; server `state/restore-tests.log` | In progress | Restore demonstration on the production VM; support funded (A-08) |
| D-13 (Ph3) | Phase 3 decision; DS Clearance Certificate | D-13 Phase 3 Clearance Pack Index and Cover Letter | In progress | ITD verification and decision (10 working days from a complete pack) |

# Confirmation of no unauthorised scope change

C-02 Change Log records every change to scope, design, hosting, integrations or data since Pre-Clearance (CL-01 to
CL-41 at this issue). As C-02 states, most of these changes were made in the compliance release of 22 November 2026,
before the log existed. They are notified to the Desk Officer with this pack, before any deployment to production; none
of them is in production, and production does not exist yet. The changes that need NITDA's decision first (hosting,
the AI model in production, enrichment and Deep Trace) wait for it.

BeeSoft signs the confirmation below only when every difference in the as-built table either is in the design reviewed
by ITSA&G or has a C-02 entry with its notice date and NITDA's decision.

> BeeSoft confirms that the release [release version] described in this statement contains no change to scope, design,
> hosting, data categories or integrations other than those in the design reviewed by ITSA&G [decision reference] and
> those recorded in C-02 Change Log, version [ ], entries [CL-01 to CL-nn], each notified to the Desk Officer in
> writing before the release reaches production.
>
> Signed: [name], [designation], BeeSoft. Date: [date].

# Inputs needed

- The Phase 2 Pre-Clearance form's list of conditions, to check the closure table against it.
- [release version], [commit IDs], release [date], statement [date].
- B-01 version [ ] reviewed by ITSA&G and the [decision reference].
- [production hostname].
- [model settings at go-live] (B-05).
- VAPT and re-test reports, and the signed UAT sign-off and UAT report [to follow].
- C-02 version [ ] and last entry [CL-01 to CL-nn] at submission.
- Signatory [name], [designation].
