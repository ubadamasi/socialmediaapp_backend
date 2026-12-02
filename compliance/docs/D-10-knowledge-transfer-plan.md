---
ref: D-10
title: Knowledge-Transfer Plan and Attendance Record
item: Knowledge-transfer sessions with ITD (attendance record and sign-off)
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Sessions cover the BeeSoft Social API (data sent to it and the providers behind it, its contract, outages and limits, model aliases, enrichment refused); test count and evaluation of 2 December 2026; values still to be supplied left to their owners instead of bracketed placeholders; KT-02: the back end's CI; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This plan sets out how BeeSoft transfers to NITDA's Information Technology Department (ITD) the knowledge needed to
run, maintain, secure and change the platform after go-live: seven sessions, each with its audience, duration,
prerequisites, materials, hands-on tasks and a competence check. It also gives the attendance register and the
competence sign-off with ITSA&G. The sessions are held before go-live; A-02 plans them in Month 5, on NITDA's
infrastructure.

User training for the console's business users is separate (C-07 section 7; D-11).

| Element of checklist item D-10 | Where |
|:---|:---|
| Knowledge-transfer sessions with ITD | Sections 2 to 4 |
| Attendance record | Section 6 (register template) |
| Sign-off | Sections 7 and 8 (competence record; sign-off with ITSA&G) |
| Contractor runs the sessions and records them | Sections 2 and 6 |
| Desk Officer arranges attendees and signs off competence with ITSA&G | Sections 3 and 8 |

Table: Checklist item D-10 and where this plan answers it

# 2. Approach

- **When.** Month 5, after the UAT environment exists on NITDA's infrastructure and before the Phase 3 Clearance pack
  (A-02 section 5), on dates the Desk Officer agrees with ITD and BeeSoft. A session may be repeated for a second group.
- **Where.** At a NITDA venue the Desk Officer arranges, with hands-on work on the UAT environment or a NITDA test VM
  built with the same deployment kit, never on production data.
- **How.** Each session has a short explanation, a walkthrough of the real system and code, hands-on tasks done by
  the attendees themselves, and a competence check. BeeSoft's engineer leads; the attendees type.
- **Records.** Attendance on the register (section 6), the materials and the competence results (section 7) are kept
  in the project folder. Sessions are recorded on video only if NITDA allows it (NITDA's decision).
- **After the sessions.** Questions are answered in writing during hypercare (E-03). A session whose competence check
  is not met is repeated, in whole or in part, before go-live.

# 3. Audience

| Group | Who | Sessions |
|:---|:---|:---|
| ITD operations | Engineers who will run the servers, deployments, backups and monitoring (named by ITD) | KT-01, KT-03, KT-04, KT-06, KT-07 |
| ITD developers | Engineers who will maintain and change the code (named by ITD) | KT-01, KT-02, KT-04, KT-05 |
| ITSA&G | Architecture and security reviewers | KT-01, KT-04, KT-05 (and any other they choose) |
| Data protection | NITDA DPO or delegate | KT-06; KT-05 (AI evaluation) |
| Product Owner's team | Platform administrators and the AI governance lead | KT-05, KT-06, KT-07 |

Table: Audience

The Desk Officer arranges the attendees with ITD and the Product Owner and sends BeeSoft the list before the first
session.

# 4. Sessions

| ID | Session | Duration | Main audience |
|:---|:---|:---|:---|
| KT-01 | Architecture | 3 hours | Operations, developers, ITSA&G |
| KT-02 | Code walkthrough | 2 × 3 hours | Developers |
| KT-03 | Deployment and operations | 4 hours | Operations |
| KT-04 | Security controls and audit | 3 hours | Operations, developers, ITSA&G |
| KT-05 | AI components, prompts, evaluation and model lifecycle | 3 hours | Developers, ITSA&G, AI governance lead |
| KT-06 | Data protection operations | 2 hours | DPO, administrators, operations |
| KT-07 | Incident response | 2 hours | Operations, administrators, Product Owner's team |

Table: Sessions

## KT-01 Architecture

| | |
|:---|:----------|
| Objectives | Explain how the platform is built, what runs where, how data moves and which outside services it depends on |
| Prerequisites | Read B-01 (design) and the "What runs" section of D-12 |
| Materials | B-01 (C4 diagrams, data flows, integration map, technology stack, API specification); `docs/openapi.yaml`; D-07; the SBOMs of the release |
| Content | The eight containers (front door, gateway, web, api, worker, migrate, db, backup) and their roles; the flow engine and its steps; the one outside service for news, social data and AI: the BeeSoft Social API, BeeSoft's service on BeeSoft's server at Hetzner, Helsinki (C-08 P0), reached over HTTPS with the environment's client key; it stores nothing and refuses enrichment for every client; email sent directly to the email provider; data stores; the fourth parties and what each receives (C-08), including the providers behind the BeeSoft Social API (C-08, P1 to P4); staging and production; environment settings |
| Hands-on | Follow one directed flow through the containers using the logs (`dc.sh logs api`, `dc.sh logs worker`); list which data leaves for the BeeSoft Social API (and the providers behind it, C-08) and for the email provider during that flow |
| Competence check | Each attendee draws, unaided, the path of a post from collection to an alert, and names the containers involved and the data sent to the BeeSoft Social API (and the providers behind it, C-08) and to Resend. Met: every element right, or corrected after one prompt |

Table: KT-01

## KT-02 Code walkthrough

| | |
|:---|:----------|
| Objectives | Make ITD's developers able to read, test, build and change the code from NITDA's repository |
| Prerequisites | Access to NITDA's repository (D-08); a workstation with Git, Docker, Python 3.13 and Node.js 22; KT-01 |
| Materials | Both repositories; the developer notes in D-07; the test suite; `requirements.txt` and `constraints.txt`; the BeeSoft Social API's contract (its OpenAPI file and examples, copied into `integrations/tests/contract/`) |
| Content | Back end: the Django apps (flows, integrations, listening, signals, alerts, reporting, users, mfa, audit, system), the flow engine, how to add a flow step, the client of the BeeSoft Social API (requests, neutral errors, time-outs) and why a new capability starts in the service's contract, the permission model, the audit middleware, migrations. Console: Next.js pages, the API client, the authentication store and route guards. Tests (331 back-end tests at 2 December 2026, including the contract tests against the service's published examples; C-05) and how to run them; dependency pinning; the back end's CI (since 2 December 2026) and the pull-request review set up under D-08 (planned from Month 2); the change rule (C-02) |
| Hands-on | Clone from NITDA's repository and build the images; run the back-end test suite; in a branch, make a small change (for example a new field in an API response) with a test, and open a pull request |
| Competence check | A clean build from NITDA's repository (also evidence for D-08); the test suite passes; each attendee explains how to add a flow step and how a permission is checked. Met: build and tests pass, explanation correct |

Table: KT-02

## KT-03 Deployment and operations

| | |
|:---|:----------|
| Objectives | Make ITD's operations engineers able to deploy, update, roll back, back up, restore and monitor the platform without BeeSoft |
| Prerequisites | Shell access to the test VM; KT-01; read `deploy/README.md` and D-12 |
| Materials | The deployment kit (`deploy/`); `deploy/README.md`; D-12 (deployment, rollback, recovery objectives, backup and restore, monitoring, capacity); the settings reference `sentinel.env.example` |
| Content | `deploy.sh`, `setup.sh`, `update.sh`, `dc.sh`; the settings file and how to change a setting; the front door and the TLS options; health checks (`/health/` for the API process; `/api/v1/system/health/`, which checks the database, for availability probes; the console's System page shows fixed sample values and is not for monitoring) and logs; scheduled jobs (backups 01:30, audit purge 02:30, collected-data purge 03:00 UTC); backups, encryption and key custody; restore test and full restore; rollback and why migrations are not reversed; SBOM generation; container sizes; the administrator password reset; stuck flows; outages and limits of the BeeSoft Social API, and AI alias changes (D-07 R-08, R-09) |
| Hands-on | Deploy a release to the test VM; check every service (`dc.sh ps`, `/health/`, `/api/v1/system/health/`); take a backup (`dc.sh exec backup sentinel-backup now`); run `dc.sh restore-test` with the custodian's key; roll back to the previous bundle and forward again; generate the SBOMs (`dc.sh sbom`); change a setting and apply it with `update.sh`; reset a user's two-step sign-in with `reset_mfa` |
| Competence check | Each attendee completes, unaided, a deployment and a rollback, and a restore test logged in `restore-tests.log`; and explains the recovery objectives (RTO, RPO) in D-12. Met: all three done |

Table: KT-03

## KT-04 Security controls and audit

| | |
|:---|:----------|
| Objectives | Explain each security control, how to check it still works, and how to handle findings |
| Prerequisites | KT-01; read B-03 |
| Materials | B-03 (threat model and controls); C-03 (scans and fixes); D-02 (VAPT scope and findings); D-05; the SBOMs; `compliance/tools/security-scan.sh` |
| Content | Roles and permissions; two-step sign-in and its resets; tokens and session length; rate limits; the audit trail (what is recorded, the database trigger, retention, the hash chain and `verify_audit_chain`); encryption in transit and at rest; where secrets live and who may read them; security headers and the Content-Security-Policy; container hardening; the scans (SAST, dependency, image, secrets, DAST) and how to read them; vulnerability handling and patching; the annual VAPT and SBOM refresh (E-05) |
| Hands-on | Review a prepared scenario in the Audit Log and export it; run `verify_audit_chain`, record the latest seal hash; on a scratch database, show that the trigger refuses an update and a deletion; run the security scan on the release and triage two findings; read an SBOM and find a component's version and licence |
| Competence check | Scenario questions (for example: "an Operator account exported reports at 02:00: what do you check, and where?"); a scan run and its findings correctly classified. Met: four of five scenarios right and the scan triage right |

Table: KT-04

## KT-05 AI components, prompts, evaluation and model lifecycle

| | |
|:---|:----------|
| Objectives | Make NITDA able to understand, evaluate and change the AI parts safely, and to decide on model changes |
| Prerequisites | KT-01; read B-05 and C-01 section 4.4 |
| Materials | B-05 (AI governance, model documentation); `integrations/ai/prompts.py` and the response schemas; the evaluation harness (`integrations/evaluation/`) and its data sets; the evaluation reports in `compliance/evidence/ai-eval/`; A-01 clause AD-11 |
| Content | Where the AI is used (signal discovery; sentiment, emotion and content flags; narratives) and what it receives (post text and platform only, no author handle: since C-02 CL-45 the social data provider's author line is removed from the text); the path: the BeeSoft Social API's AI capability, which passes the platform's prompts and response schemas to the AI provider behind it (C-08 P1); structured output and the checks on it (pairing by post number; hashtags kept only as Latin-script words); the 0.5 flag threshold; human review of alerts; no training or fine-tuning. The evaluation: seed set, counterfactual fairness set, repeatability, signal-discovery set, drift against a baseline; the proposed targets; the results of 22 November 2026 and of 2 December 2026 (through the BeeSoft Social API, alias `bsa-ai-1`), including the fairness targets not met (B-05), and their limits. The model lifecycle: the service's immutable model aliases (`bsa-ai-1`, `bsa-ai-2`; B-05 maps them to models) and the alias and build each result records; BeeSoft, as holder of the AI provider account, watching the provider's deprecation notices; evaluating a candidate alias; the written notice (C-08 section 6.1; C-02), the Product Owner's agreement; the `SENTINEL_AI_MODEL` and per-task alias settings, and the production client's default alias in the service (BeeSoft's setting); re-evaluation after any prompt change |
| Hands-on | Run `python manage.py evaluate_ai --model <candidate alias>` with `--repeat 2`, `--fairness-passes 2` and `--baseline` set to the current alias's results; read the report; decide whether the candidate meets the targets; draft the C-02 entry for the change |
| Competence check | Each attendee produces and interprets an evaluation report, and describes the model-change procedure step by step. Met: the decision follows from the targets and the procedure is complete |

Table: KT-05

## KT-06 Data protection operations

| | |
|:---|:----------|
| Objectives | Make the DPO's office, the administrators and operations able to run the platform's data-protection functions |
| Prerequisites | Read A-09 (data inventory and classification) and C-07 section 5.7 |
| Materials | A-09; D-06 (DPIA); C-07 sections 2.4, 5.5 and 5.7; `erase_author` and `purge_collected_data`; the enrichment switch |
| Content | What personal data the platform holds, where it comes from, where it goes (fourth parties and countries: the BeeSoft Social API, through which production data transits Finland, the providers behind it, and the email provider; C-08, D-06) and for how long; the retention setting and the daily purge; the data-subject request procedure (dry run, DPO confirmation, erasure, suppression, audit record), what erasure does not reach (A-05 F-05), and that the BeeSoft Social API stores nothing, so it holds no copy to erase; records stored before C-02 CL-45, which keep the provider's raw record and the author line until the clean-up command `scrub_integration_history` is applied (dry run by default; applied only on request, after a backup); why enrichment (author profiling, Deep Trace's back end) stays off until the DPIA approves it, in the flows and in the "Enrich Signal" action, and refused by the BeeSoft Social API for every client, and why the Deep Trace page is only a preview with static sample data; alert emails without post text or author; the breach-notification duties (D-12) |
| Hands-on | Process a mock request from start to finish on test data: dry run, confirmation, erasure with suppression, the audit record, and a flow that no longer stores the author; set a retention period on the test VM and preview the purge |
| Competence check | A mock request completed correctly with its records; each attendee names the settings that need the DPO's decision. Met: both right |

Table: KT-06

## KT-07 Incident response

| | |
|:---|:----------|
| Objectives | Make ITD and the Product Owner's team able to recognise, report and handle incidents with the right priority and notices |
| Prerequisites | KT-03 (for operations); read D-12 "Incident management" and E-03 |
| Materials | D-12 (incident kinds, process, notification, broken audit chain, business continuity scenarios); E-03 (hypercare); A-08 (service levels) |
| Content | Priorities and targets (P1 4 hours, P2 24 hours, P3 5 working days); notices: NITDA within 24 hours of a security or supply-chain incident (checklist Section 1, rule 7), the NDPC within 72 hours of a personal-data breach (NDPA 2023 s.40, by NITDA as controller); runbooks: site down, failed migration, stuck flow, an outage of the BeeSoft Social API or of a provider behind it, AI capability degraded or model alias withdrawn, suspected account compromise (deactivate, reset two-step sign-in, review the audit trail), broken audit chain, data breach, restore from backup |
| Hands-on | Tabletop exercise with three scenarios: a P1 outage, a suspected compromised administrator account, and a broken audit chain. Attendees name each step, owner, notice and record |
| Competence check | Each scenario handled with the right priority, notices and first actions. Met: all three right |

Table: KT-07

# 5. Materials handed over

At the end of the sessions BeeSoft hands over, in NITDA's repository or project folder: the slides and exercise
sheets of each session; the recordings (if allowed); the final technical documentation (D-07); the operational
readiness pack (D-12); and the list of questions raised with their answers.

# 6. Attendance register (template)

One register per session. The facilitator fills in the header; each attendee signs.

| Session ID and title | Date | Time | Venue | Facilitator (BeeSoft) | NITDA co-ordinator |
|:---|:---|:---|:---|:---|:---|
|  |  |  |  |  |  |

Table: Session details

| No. | Name | Unit (ITD, ITSA&G, DPO office, other) | Role | Email | Time in | Time out | Signature |
|:---|:---|:---|:---|:---|:---|:---|:---|
| 1 |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |  |
| 5 |  |  |  |  |  |  |  |
| 6 |  |  |  |  |  |  |  |
| 7 |  |  |  |  |  |  |  |
| 8 |  |  |  |  |  |  |  |
| 9 |  |  |  |  |  |  |  |
| 10 |  |  |  |  |  |  |  |

Table: Attendance register

# 7. Competence record (template)

One row per attendee and session. The assessor is BeeSoft's facilitator, with an ITSA&G reviewer for KT-01, KT-04
and KT-05.

| Attendee | Session | Hands-on done (yes/no) | Competence check (Met / Not yet met) | Assessor | Follow-up and date |
|:---|:---|:---|:---|:---|:---|
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

Table: Competence record

# 8. Competence sign-off

Completed when every session has been held and every nominated attendee has met its competence check, or the
remaining gaps are listed below with their follow-up.

| Item | Entry |
|:---|:----------|
| Sessions held (IDs and dates) | |
| Attendees nominated / attended / competence met | |
| Gaps and follow-up (who, what, by when) | |

Table: Sign-off summary

Statement: ITD's attendees named in the attached registers have received the knowledge transfer set out in this
plan and, except as listed above, have shown the competence to operate, maintain and secure the platform. This
sign-off does not transfer BeeSoft's obligations under the warranty and hypercare terms (A-08, E-03).

| Role | Name and designation | Signature | Date |
|:---|:---|:---|:---|
| ITSA&G reviewer | | | |
| NITDA Desk Officer | Dr. Adamu Sani, Information Technology Department | | |
| ITD head of operations (receiving the platform) | | | |
| BeeSoft facilitator | | | |

Table: Competence sign-off

# 9. Inputs needed

- Desk Officer, with ITD and BeeSoft: the dates and the venue of the sessions (section 2).
- NITDA: whether sessions may be recorded (section 2).
- ITD: the names of the operations engineers and developers; Desk Officer: the attendee list (section 3).
- ITSA&G and ITD: the names of the ITSA&G reviewer and of the ITD head of operations who sign off (section 8).
- BeeSoft: the name and designation of its facilitator (section 8).
