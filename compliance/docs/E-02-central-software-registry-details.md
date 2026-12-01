---
ref: E-02
title: Central Software Registry Details
item: "Registration in the Central Software Registry (CSR)"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# Purpose and scope

Checklist item E-02 (DSGF ref Ph3 A), due on clearance: BeeSoft provides the registry details (version, owner, stack,
hosting); the Desk Officer requests the registration from ITD and confirms the entry.

The Central Software Registry is named in the checklist. Its form and fields are not public. This document therefore
gives a ready-to-file record built on the four details the checklist names, plus the details a registry entry usually
needs. It also covers the fields of the nearest public equivalent: the register NITDA keeps, under its Software Testing
Guideline (s.19), of licensed testing organisations and certified software systems, with their certification status,
validity period and compliance standing. BeeSoft will copy the record into ITD's form when ITD provides it.

Values in square brackets are filled in at clearance and go-live.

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
| Software name | NITDA Social Media Trends Analytics Platform (AI) [registry name, as ITD prefers]. Working name: Project Sentinel. |
| Description | A web platform that collects public news articles and public posts from X and Instagram matching keywords and hashtags (set by analysts or discovered by AI from the news), analyses the posts with an AI model (sentiment, emotion, content flags, narratives), raises alerts for analysts to review, and produces dashboards, analytics and PDF and CSV reports for NITDA. |
| Business purpose | Analysis of trends in Nigerian public digital discourse for NITDA's planning and decision-making [Product Owner to confirm the wording]. |
| Owner | National Information Technology Development Agency (NITDA), Information Technology Department (ITD) |
| Product Owner | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD |
| Users | NITDA staff, in four roles: Viewer, Analyst, Operator, Administrator; [number] users at go-live |
| Developer | BeeSoft (Phase II contractor); Phase I as recorded in A-05 Phase I Assets Inventory and Gap Assessment |
| Engagement reference | NITDA/ITD/DSGF-ENG/NSMTAP/2026 |
| Version | [release version], in the form `<backend commit>-<console commit>`; released [date] |
| Source commits | Backend [commit ID]; console [commit ID] (from the deployment record, E-01 Go-Live Plan and Deployment Record) |
| Source code location | NITDA repository [repository address] (D-08 Source Code and Asset Deposit Plan) |
| Status | In production since [go-live date] |
| Hosting | NITDA's infrastructure, in Nigeria: a Linux VM with Docker, data centre [location]; production address [production hostname]; database backups encrypted and copied to NITDA's backup storage [location]. The decision is recorded in B-02 Hosting Options and Data-Residency Record. |
| Environments | Production (above). Staging: BeeSoft's server in Finland, for testing and demonstration only; not for NITDA's live data. |
| Data classification | [NITDA DPO's decision]. BeeSoft's proposal in A-09 Data Inventory, Classification and DPIA Screening: Level 2, "Sensitive", under the National Guideline for Cloud Computing in Nigeria 2026, for the platform as a whole (Level 3, "Highly Sensitive", if the DPO so judges). |
| Personal data | Yes: public social media handles and display names, post text that may reveal sensitive data, staff accounts and the audit trail. DPIA: [status] (D-06 DPIA). |
| Retention | Collected data: [period set by the DPO] (proposed 180 days); audit events: 400 days; backups: 14 days on the VM and [period] on NITDA's storage |
| Software class | Proposed Class B (D-02 VAPT Scope and Readiness Statement); [NITDA's decision] |
| Certification | [testing organisation], certificate [number], valid until [date], if issued |
| Clearance | DS Clearance Certificate [number], [date]; Deployment Approval (Go-Live Gate) [reference], [date] |
| SBOM | Final SBOM (D-09 Final SBOM); per release in `compliance/evidence/releases/<version>/sbom/` |
| Documentation | D-07 Technical Documentation; D-11 User Manual and Training; D-12 Operational Readiness Pack |
| Support | BeeSoft, under A-08 Post-Deployment Support Model, Service Levels and Warranty: support email ahmadabbati@beesoft.com.ng, P1 telephone line +2347031015096; NITDA ITD first line [contact]. Targets: 99.5% monthly availability; P1 4 hours, P2 24 hours, P3 5 working days. |
| Record prepared | [date], by [name], BeeSoft |

# Technology stack

As built on 22 November 2026; the release's SBOMs give the exact versions of every component.

| Layer | Components and versions |
|:------------------------------|:------------------------------------------------------------------------|
| Front door (production) | Caddy 2.11.9 ("edge"); TLS: [TLS mode] |
| Gateway | Caddy 2.11.9: routing, security headers, request limits |
| Web console | Next.js 16.4.6 and React 19.2.3 on Node.js 22 |
| API | Python 3.13; Django 6.0.10; Django REST framework 3.18.3; Simple JWT 5.5.1; gunicorn 23.0.0 |
| Background worker | Django-Q2 1.9.0: flows, schedules, alert emails, retention purges, audit seals |
| Database | PostgreSQL 16 (psycopg 3.3.2) |
| Backups | `pg_dump`, encrypted with `age` to an offline key |
| Other libraries | google-genai 1.56.0 (Gemini), newsdataapi 0.1.29, httpx 0.28.1, apify-client 2.3.0, django-anymail 13.0, reportlab 4.4.3, pyotp 2.12.1, segno 1.6.6, cryptography 50.0.2, pydantic 2.12.5 |
| AI model | Google Gemini API; `gemini-3.5-flash-lite` by default; [Gemini model settings at go-live, per B-05 AI Governance] |
| Runtime | Docker Engine with Docker Compose on Linux; seven long-running containers |
| Interfaces | REST/JSON API under `/api/v1/` (OpenAPI 3.1, 94 paths), JWT bearer tokens; HTTPS only |

# Integrations

| Service | Provider | Used for | What the platform sends | Status |
|:------------------|:------------------------------|:------------------|:----------------------------------|:------------------|
| NewsData.io | Bytesview Analytics Private Limited (India) | News articles | Search terms; country `ng` | In use |
| API Direct | API Direct (legal entity not published) | Public X and Instagram posts | Keywords and hashtags | In use |
| Google Gemini API | Google | AI analysis | News titles and text (500 characters each at most); post text and platform only, no author handles | In use |
| Resend | Plus Five Five, Inc. (United States) | Alert emails | Recipients' addresses; alert details without post text or author | In use |
| Apify | Apify Technologies s.r.o. (Czech Republic) | Author profiles and threads (enrichment) | Author handles; post URLs | Switched off until the DPO approves enrichment in the DPIA |
| Let's Encrypt | Internet Security Research Group | TLS certificate, in TLS mode `auto` only | The hostname | [depends on the TLS mode] |

Sub-contractors and fourth parties are disclosed in C-08 Sub-contractor and Fourth-Party Provider Disclosure; platform terms and access are in
B-04 Social Platform API Access Plan.

# Licences

- **Platform code**: written for NITDA. Ownership and licence follow the contract and its addendum (A-01 ToR
  Clarification and Proposed Contract Addendum) and the Phase I assets position (A-05) [IP position].
- **Third-party components**: open-source libraries and container base images, each listed with its licence in the
  release's CycloneDX SBOMs. Their licence and vulnerability review is in C-04 SBOM Report and D-09.
- **Commercial software**: BeeSoft knows of no paid software licence needed to run the platform on Linux with Docker
  Engine; C-04 is the authority. The external services are paid accounts in NITDA's name (A-06 Itemised Bill of
  Quantities and Assumptions).
- **Provider terms** also bind the use of the providers' data (B-04, C-08). For example, NewsData.io's terms require
  the attribution "Powered by NewsData.io API". The console's dashboard news card shows it (since 22 November 2026);
  the PDF reports that list news articles do not yet. Adding it there is a change through E-05 Change and Release
  Management, Annual VAPT Re-test and SBOM Refresh [decision].

# Inputs needed

- [registry name, as ITD prefers] and ITD's registry form.
- [Product Owner to confirm the wording] of the business purpose.
- [number] users at go-live; [go-live date].
- [release version], [date] of release, backend and console [commit ID].
- [repository address] of the NITDA repository.
- Data centre [location]; [production hostname]; backup storage [location] and retention [period]; [TLS mode].
- [NITDA DPO's decision] on classification; DPIA [status]; retention [period set by the DPO].
- [NITDA's decision] on the software class; [testing organisation], certificate [number], valid until [date].
- DS Clearance Certificate [number], [date]; Deployment Approval [reference], [date].
- Support contact for NITDA ITD's first line [contact].
- [IP position] from A-01 and A-05.
- [Gemini model settings at go-live, per B-05 AI Governance].
- [decision] on adding the NewsData.io attribution to the PDF reports.
- Let's Encrypt row: [depends on the TLS mode].
- Record date [date] and preparer [name].
