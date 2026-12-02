---
ref: E-02
title: Central Software Registry Details
item: "Registration in the Central Software Registry (CSR)"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Integrations reduced to one BeeSoft Social API row (providers behind it in C-08), with email and certificates; stack without the provider libraries and the AI model by alias; hosting states production's transit through the service in Helsinki; news attribution now BeeSoft's (CL-47); open values stated by owner instead of placeholders; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# Purpose and scope

Checklist item E-02 (DSGF ref Ph3 A), due on clearance: BeeSoft provides the registry details (version, owner, stack,
hosting); the Desk Officer requests the registration from ITD and confirms the entry.

The Central Software Registry is named in the checklist. Its form and fields are not public. This document therefore
gives a ready-to-file record built on the four details the checklist names, plus the details a registry entry usually
needs. It also covers the fields of the nearest public equivalent: the register NITDA keeps, under its Software Testing
Guideline (s.19), of licensed testing organisations and certified software systems, with their certification status,
validity period and compliance standing. BeeSoft will copy the record into ITD's form when ITD provides it.

Values known only at clearance and go-live (release, commits, dates, references, numbers) are entered then; the
entries below say which.

| E-02 element (checklist) | Section |
|:--------------------------------------|:----------------------------------------------|
| Version | Registry record (version, commits) |
| Owner | Registry record (owner, Product Owner) |
| Stack | Technology stack |
| Hosting | Registry record (hosting) |
| Supporting: classification, integrations, licences, support, clearance | Registry record; Integrations; Licences |

# Registry record

| Field | Entry |
|:------------------------------|:------------------------------------------------------------------------------|
| Software name | NITDA Social Media Trends Analytics Platform (AI), or the registry name ITD prefers. Working name: Project Sentinel. |
| Description | A web platform that collects public news articles and public posts from X and Instagram matching keywords and hashtags (set by analysts or discovered by AI from the news), analyses the posts with an AI model (sentiment, emotion, content flags, narratives), raises alerts for analysts to review, and produces dashboards, analytics and PDF and CSV reports for NITDA. News, posts and AI analysis are obtained through the BeeSoft Social API, BeeSoft's integration service. |
| Business purpose | Analysis of trends in Nigerian public digital discourse for NITDA's planning and decision-making (wording to be confirmed by the Product Owner). |
| Owner | National Information Technology Development Agency (NITDA), Information Technology Department (ITD) |
| Product Owner | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD |
| Users | NITDA staff, in four roles: Viewer, Analyst, Operator, Administrator; the number of users is entered at go-live |
| Developer | BeeSoft (Phase II contractor); Phase I as recorded in A-05 Phase I Assets Inventory and Gap Assessment |
| Engagement reference | NITDA/ITD/DSGF-ENG/NSMTAP/2026 |
| Version | The release in production, in the form `<backend commit>-<console commit>`, with its release date (entered at go-live) |
| Source commits | Backend and console commit IDs, from the deployment record (E-01 Go-Live Plan and Deployment Record) |
| Source code location | The NITDA repository (D-08 Source Code and Asset Deposit Plan); its address is entered at the deposit |
| Status | In production since the go-live date (entered at go-live) |
| Hosting | NITDA's infrastructure, in Nigeria: a Linux VM with Docker in NITDA's data centre, at the production hostname NITDA ITD assigns; database backups encrypted and copied to NITDA's backup storage. The decision is recorded in B-02 Hosting Options and Data-Residency Record. News, social data and AI analysis are reached through the BeeSoft Social API, BeeSoft's service on BeeSoft's server at Hetzner, Helsinki, Finland: production's requests and the answers pass through it in transit and are not stored (C-08 P0; D-06 R15). |
| Environments | Production (above). Staging: BeeSoft's server in Finland, for testing and demonstration only; not for NITDA's live data. The BeeSoft Social API runs on the same BeeSoft server and serves staging and production, each with its own client key, capabilities and limits. |
| Data classification | The NITDA DPO's decision. BeeSoft's proposal in A-09 Data Inventory, Classification and DPIA Screening: Level 2, "Sensitive", under the National Guideline for Cloud Computing in Nigeria 2026, for the platform as a whole (Level 3, "Highly Sensitive", if the DPO so judges). |
| Personal data | Yes: public social media handles and display names, post text that may reveal sensitive data, staff accounts and the audit trail. DPIA: D-06 DPIA, with its status at the time of filing. |
| Retention | Collected data: the period set by the DPO (proposed 180 days); audit events: 400 days; backups: 14 days on the VM, and on NITDA's storage for the period NITDA ITD sets. The BeeSoft Social API stores nothing. |
| Software class | Proposed Class B (D-02 VAPT Scope and Readiness Statement); NITDA's decision |
| Certification | If issued: the licensed testing organisation, the certificate number and its validity (entered when issued) |
| Clearance | DS Clearance Certificate and Deployment Approval (Go-Live Gate), with their numbers and dates (entered at clearance) |
| SBOM | Final SBOM (D-09 Final SBOM); per release in `compliance/evidence/releases/<version>/sbom/` |
| Documentation | D-07 Technical Documentation; D-11 User Manual and Training; D-12 Operational Readiness Pack |
| Support | BeeSoft, under A-08 Post-Deployment Support Model, Service Levels and Warranty: support email ahmadabbati@beesoft.com.ng, P1 telephone line +2347031015096; NITDA ITD runs the first line, with a contact NITDA ITD names. Targets: 99.5% monthly availability; P1 4 hours, P2 24 hours, P3 5 working days. |
| Record prepared | Date and preparer (BeeSoft), entered when the record is filed |

# Technology stack

As built on 2 December 2026 (the integration release, implemented and verified locally; not yet deployed); the
release's SBOMs give the exact versions of every component.

| Layer | Components and versions |
|:------------------------------|:------------------------------------------------------------------------|
| Front door (production) | Caddy 2.11.9 ("edge"); TLS mode as ITD decides (B-02) |
| Gateway | Caddy 2.11.9: routing, security headers, request limits |
| Web console | Next.js 16.4.6 and React 19.2.3 on Node.js 22 |
| API | Python 3.13; Django 6.0.10; Django REST framework 3.18.3; Simple JWT 5.5.1; gunicorn 23.0.0 |
| Background worker | Django-Q2 1.9.0: flows, schedules, alert emails, retention purges, audit seals |
| Database | PostgreSQL 16 (psycopg 3.3.2) |
| Backups | `pg_dump`, encrypted with `age` to an offline key |
| Other libraries | httpx 0.28.1 (the BeeSoft Social API client), django-anymail 13.0, reportlab 4.4.3, pyotp 2.12.1, segno 1.6.6, cryptography 50.0.2, pydantic 2.12.5 |
| AI model | The BeeSoft Social API's AI capability, by immutable model alias: `bsa-ai-1` by default (B-05 AI Governance names the model behind each alias); the alias settings at go-live as B-05 decides |
| Runtime | Docker Engine with Docker Compose on Linux; seven long-running containers |
| Interfaces | REST/JSON API under `/api/v1/` (OpenAPI 3.1, 94 paths), JWT bearer tokens; HTTPS only |
| Integration service (BeeSoft's; not part of the deployment) | The BeeSoft Social API, release 1.0.0 (contract version 1): POST JSON requests over HTTPS with a client key |

# Integrations

| Service | Provider | Used for | What the platform sends | Status |
|:------------------|:------------------------------|:------------------|:----------------------------------|:------------------|
| BeeSoft Social API | BeeSoft (the Contractor's own service, operated as NITDA's processor), on BeeSoft's server at Hetzner, Helsinki, Finland; the providers behind it: C-08, P1 to P4 | News articles, public X and Instagram posts, AI analysis | Search terms and country; AI prompts: news titles and excerpts of up to 500 characters, post text and platform, no author handles | In use from go-live, with the production client key; enrichment refused for every client |
| Resend | Plus Five Five, Inc. (United States) | Alert emails | Recipients' addresses; alert details without post text or author | In use, on NITDA's own account |
| Let's Encrypt | Internet Security Research Group | TLS certificate, in TLS mode `auto` only | The hostname | Used only if ITD chooses TLS mode `auto` (B-02) |

Sub-contractors and fourth parties are disclosed in C-08 Sub-contractor and Fourth-Party Provider Disclosure: the
providers behind the BeeSoft Social API are BeeSoft's sub-processors, on BeeSoft's accounts. Platform terms and access
are in B-04 Social Platform API Access Plan.

# Licences

- **Platform code**: written for NITDA. Ownership and licence follow the contract and its addendum (A-01 ToR
  Clarification and Proposed Contract Addendum) and the Phase I assets position (A-05), still to be confirmed by
  NITDA Legal and BeeSoft.
- **Third-party components**: open-source libraries and container base images, each listed with its licence in the
  release's CycloneDX SBOMs. Their licence and vulnerability review is in C-04 SBOM Report and D-09.
- **Commercial software**: BeeSoft knows of no paid software licence needed to run the platform on Linux with Docker
  Engine; C-04 is the authority. The data and AI services come through the BeeSoft Social API, on BeeSoft's provider
  accounts, and are billed to NITDA monthly (A-06 Itemised Bill of Quantities and Assumptions); the email account is
  NITDA's own.
- **Provider terms** also bind the use of the providers' data (B-04, C-08). BeeSoft holds the news licence (C-08 P3)
  and is responsible for the attribution its plan requires; the console's dashboard news card shows "News: BeeSoft
  Social API" (C-02 CL-47; BeeSoft to confirm that its plan permits this wording). The PDF reports that list news
  articles carry no attribution; if BeeSoft's plan requires one there, adding it is a change through E-05 Change and
  Release Management, Annual VAPT Re-test and SBOM Refresh.

# Inputs needed

- ITD: the registry form and the registry name it prefers; the production hostname, data centre and TLS mode; the
  backup storage and its retention period; the first-line support contact; the DS Clearance Certificate and the
  Deployment Approval, with their numbers and dates; the software class.
- Product Owner: the wording of the business purpose; the number of users at go-live; the AI alias settings at
  go-live (B-05).
- NITDA DPO: the classification, the DPIA's status and the retention period of collected data.
- NITDA Legal, with BeeSoft: the IP position (A-01, A-05).
- BeeSoft: the release version, its date and its commits; the repository address after the deposit (D-08);
  confirmation that its news plan permits the attribution wording, and whether the PDF reports need it.
- The testing organisation: the certificate, if issued.
- The record's date and preparer, when it is filed.
