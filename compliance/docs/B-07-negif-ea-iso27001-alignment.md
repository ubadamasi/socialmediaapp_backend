---
ref: B-07
title: Ne-GIF, Enterprise Architecture and ISO/IEC 27001 Alignment
item: Ne-GIF and Enterprise Architecture compliance, ISO/IEC 27001 baseline reference
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# 1. Purpose and scope

This document is the Contractor's compliance statement and mapping for checklist item B-07 (DSGF reference Ph2 E). It shows how Project Sentinel, the NITDA Social Media Trends Analytics Platform (AI), as built on 22 November 2026, aligns with the Nigeria e-Government Interoperability Framework (Ne-GIF), with the Nigerian Government Enterprise Architecture (NGEA), and with the controls of ISO/IEC 27001:2022 Annex A, used as the baseline reference for security.

The checklist asks the Contractor to "provide the compliance statement and mapping", and the Desk Officer to "obtain the ITSA&G review outcome". The ITSA&G review outcome is **pending**.

| Checklist element | Where |
|:-------------------------------------------|:-------------------------------------------------------------|
| Compliance statement | §2 |
| Ne-GIF compliance (principles, interoperability) | §4 |
| Enterprise Architecture compliance (business, data, application, technology views) | §5 |
| ISO/IEC 27001 baseline reference (Annex A mapping) | §6 |
| Gaps and actions | §7 |
| ITSA&G review outcome | §8 (pending) |

Related documents: A-09 Data Inventory, Classification and DPIA Screening; B-01 High-Level and Low-Level Design; B-02 Hosting Options and Data-Residency Record; B-03 Security Design and Threat Model; B-05 AI Governance; B-06 Software Requirements Specification; C-04 SBOM Report; D-06 DPIA; D-07 Technical Documentation; D-12 Operational Readiness Pack.

Status words: **implemented and verified** (with the evidence: automated tests or the run of 22 November 2026 on a local production-mode stack; not yet in production), **implemented** (not yet verified in production), **partly**, **planned** (owner, date), **NITDA** (an organisational control or decision of NITDA) and **hosting** (NITDA ITD's infrastructure).

# 2. Compliance statement

BeeSoft states that Project Sentinel, as built on 22 November 2026:

1. is designed to align with Ne-GIF version 1.2 (NITDA, August 2019) and with NGEA version 1.0 (NITDA, March 2019), both issued in the enforcement category "Recommended", as described in §4 and §5, with the deviations listed in §7;
2. uses ISO/IEC 27001:2022 Annex A as its baseline reference for security controls: §6 maps each of the 93 controls to the platform, to NITDA or to the hosting environment.

This statement is not a certification and claims no approval. ISO/IEC 27001 certification applies to an organisation's information security management system (ISMS); it is a matter for NITDA (and, for its own operations, for BeeSoft), not for a software product. The platform provides technical controls and evidence that support NITDA's ISMS. Controls that depend on NITDA's organisation, people or premises are marked as such. The ITSA&G review outcome is pending.

Production runs on NITDA's infrastructure in Nigeria (B-02). Staging, on BeeSoft's infrastructure in Finland, is for testing and demonstration only and holds no NITDA live data; the alignment described here is that of the production design.

# 3. Reference frameworks

| Framework | Status and content used here |
|:------------------------------|:-------------------------------------------------------------------------------------|
| Ne-GIF v1.2, August 2019 (NIG-NITDA.10) | Category "Recommended"; audience includes ICT product and service providers to public institutions. Three core principles (IT Standardization; Process Integration; Efficient Public Service Delivery); ten sub-principles (Openness, Portability, Transparency, Flexibility, Accessibility, Reusability, Security, Privacy, Scalability, Heterogeneity); three levels of interoperability (organisational, semantic, technical); technical recommendations (open standards, XML or JSON web resources, open-standard APIs, REST, XML service messages, Data Interoperability Standards 2016, Standards and Guidelines for Government Websites, W3C Open Web Platform); a security layer (open security protocols, security designed in, national standards, data protection, international PKI) |
| NGEA v1.0, March 2019 (NIG-NITDA.11) | Category "Recommended". Eight principles (Partnership and Collaboration; Interoperability and Data Exchange; Simplicity; Efficiency; Capability; Local Content and Context; Alignment; Sustainability); reference models derived from FEAF: Business (BRM), Service (SRM), Data (DRM), Application (ARM), Infrastructure (IRM), Security (SecRM), Performance (PRM) |
| Guidelines for Clearance of IT Projects by FPIs 2026, s.11 | Lists NGEA, Ne-GIF, the NDPA 2023 and, where applicable, ISO/IEC 27001 among the instruments to follow |
| National Software Development Guideline (signed 14 July 2026) | s.14: OWASP Top 10 and ASVS; detailed, tamper-evident (cryptographic) audit trails. s.15: WCAG 2.1 AA for citizen-facing systems. s.16: standardised data formats and API compatibility with government systems |
| ISO/IEC 27001:2022, Annex A | 93 controls in four themes: organisational 37 (A.5), people 8 (A.6), physical 14 (A.7), technological 34 (A.8). The counts and control titles were taken from consistent secondary sources, because the standard could not be read at its source; they are to be checked against NITDA's licensed copy |

# 4. Ne-GIF alignment

## 4.1 Core principles

| Principle | How Sentinel aligns | Status |
|:---------------------------|:---------------------------------------------------------------------------------------|:-------------|
| IT Standardization | Open, published standards throughout: HTTPS with TLS 1.2 and 1.3, REST, JSON, OpenAPI 3.1, JWT bearer tokens, TOTP (RFC 6238), UTF-8, ISO 8601 dates in UTC, UUID identifiers, CSV and PDF exports, CycloneDX SBOMs. Mainstream open-source components declared with versions and licences (B-01 §9) | Implemented |
| Process Integration | One pipeline joins news ingestion, AI signal discovery, social listening, AI analysis, alerting and reporting (B-01 §6). The platform's own processes fit NITDA's: DSGF gates, change notification before implementation (C-02), DPO decisions on retention and profiling, incident notification within 24 hours. Other NITDA systems can integrate through the REST API | Implemented; no integration with another NITDA system is in scope today |
| Efficient Public Service Delivery | Automates the monitoring that NITDA's Framework and Guidelines for the Use of Social Media Platforms in Public Institutions (2019, s.2.11) asks public institutions to do for planning and decision-making: scheduled flows, dashboards, alerts for human review, reports. Sentinel is an internal tool; it offers no citizen-facing service | Implemented |

## 4.2 Sub-principles

| Sub-principle | How Sentinel supports it | Status |
|:----------------|:---------------------------------------------------------------------------------------------|:-------------|
| Openness | Open standards and formats only; the API is specified in an OpenAPI file delivered to NITDA, which describes every implemented route (94 paths; B-01 §10.4); the source code, deploy kit and documentation are deposited in NITDA's repository (D-08) | Implemented |
| Portability | Containers run on any Linux host with Docker; no cloud-specific service is used; PostgreSQL is standard; data can be exported (CSV, JSON, standard `pg_dump` dumps) | Implemented |
| Transparency | Audit trail of every sign-in step, change, export and download, with a hash chain that shows tampering; every AI result records the provider and model that produced it; AI prompts and evaluation results in the repository (B-05); SBOM for every release (C-04); design and operating documents (B-01, D-07) | Implemented |
| Flexibility | Providers behind interfaces and a registry, replaceable without changing the flow steps; behaviour set by configuration (AI model per task, retention, two-step sign-in level, enrichment switch, schedules) | Implemented |
| Accessibility | Browser-based console built on accessible UI primitives (Radix UI). Conformance with WCAG 2.1 AA, the minimum for citizen-facing systems, has not been assessed; the console is an internal staff tool | Partly |
| Reusability | The REST API can serve other NITDA systems; modular Django applications; provider adapters and the deploy kit are reusable | Implemented |
| Security | Security designed in (B-03; §6 of this document) | See §6 |
| Privacy | NDPA 2023 controls in the platform: minimisation, profiling off by default, retention purge, erasure and suppression, audit of data-subject actions (D-06). Lawful basis, DPIA approval and retention period are NITDA decisions | Partly; NITDA decisions pending |
| Scalability | Vertical scaling by configuration (container caps, gunicorn processes and threads, worker count); queue-based background processing. Spreading the stack over several servers is a design change | Partly |
| Heterogeneity | Any modern browser; any Linux host with Docker; any client able to call HTTPS and read JSON; heterogeneous providers behind one interface each | Implemented |

## 4.3 Levels of interoperability

| Level | Sentinel |
|:-------------|:--------------------------------------------------------------------------------------------------|
| Technical | HTTPS (TLS 1.2 and 1.3); REST over HTTP; JSON in UTF-8; OpenAPI 3.1 description; JWT bearer authentication; CSV, PDF and JSON downloads; page-number pagination with a fixed envelope (`count`, `next`, `previous`, `results`) |
| Semantic | Schemas of every request and response in the OpenAPI file; controlled vocabularies as enumerations (platform, flow type and status, signal source and status, sentiment, emotion, flag type and source, alert status, severity band, role level); ISO 8601 dates in UTC; UUID identifiers for domain objects; provider data normalised into one model per kind (article, post, analysis result) |
| Organisational | Roles and responsibilities in the platform (RBAC) and in the engagement (DSGF roles, D-12); change notification and approval (C-02, E-05); incident notification; service levels (D-12) |

## 4.4 Ne-GIF technical recommendations

| Recommendation | Sentinel | Assessment |
|:-------------------------------------------|:----------------------------------------------------------------|:------------------------------|
| Open standards | Used throughout (§4.1) | Aligned |
| Web resources in XML or JSON | JSON | Aligned |
| Open-standard APIs for every MDA | REST API described in OpenAPI 3.1 (every implemented route; B-01 §10.4) | Aligned |
| REST for web services | REST | Aligned |
| XML for service messages | JSON only; no XML interface | Deviation: an XML adapter can be added if a NITDA system requires XML messages |
| Data Interoperability Standards 2016, Parts 3 to 6 | Not yet assessed | To be assessed |
| Standards and Guidelines for Government Websites | The console is an internal application, not a public website | Applicability: NITDA decision |
| W3C Open Web Platform | Standard HTML, CSS and JavaScript in current browsers | Aligned |
| Security layer: open security protocols, security designed in, national standards, data protection, international PKI | TLS with certificates from a public authority (mode `auto`) or NITDA's PKI (mode `files`); security design in B-03; NDPA 2023 controls (D-06) | Aligned; PKI choice is NITDA's (B-02) |

# 5. Enterprise Architecture alignment (NGEA)

## 5.1 Business view (BRM)

| Element | Sentinel |
|:------------------------|:------------------------------------------------------------------------------------------|
| Business function | Monitoring and analysis of public digital discourse in Nigeria for NITDA ITD (Digital Solutions Management), for planning and decision-making |
| Business services | Discovery of trending topics from news; collection of public X and Instagram posts that match them; sentiment, emotion and narrative analysis; alerts on hate speech, harassment, incitement and watchlist matches for human review; dashboards and reports |
| Actors | NITDA analysts, operators and administrators; the Product Owner; the DPO |
| Processes | Flow initiation and scheduling → collection → AI analysis → alert triage → reporting; data-subject requests; retention |
| Performance (PRM) | KPIs and their mapping to NDEPS and SRAP in A-07 (baselines from NITDA pending); availability 99.5% a month and support times in D-12; non-functional requirements in B-06 |

## 5.2 Data view (DRM)

| Element | Sentinel |
|:------------------------|:------------------------------------------------------------------------------------------|
| Data entities | Sessions, articles, posts, signals, analysis results, enrichment results, content flags, alerts, watchlists, reports, users and roles, audit events and seals (B-01 §11.1) |
| Ownership | NITDA is the controller of the data; BeeSoft operates the platform under NITDA's instructions |
| Classification | Proposed in A-09; decided by the NITDA DPO; hosting follows the classification (B-02) |
| Retention | Collected data: set by the DPO (proposal 180 days); audit events 400 days; backups 14 days (B-01 §11.7) |
| Exchange formats | JSON over HTTPS; CSV, PDF and JSON exports; ISO 8601 dates in UTC; UUID identifiers |
| Reference data | Enumerations listed in §4.3, defined once in the code (`core/enums.py`) |
| Data quality | Duplicates removed by article ID and by post and platform; AI output checked against JSON schemas; malformed AI terms dropped (B-01 §11.4) |

## 5.3 Application view (ARM and SRM)

| Element | Sentinel |
|:------------------------|:------------------------------------------------------------------------------------------|
| Application components | Web console (Next.js), REST API (Django), background worker (Django-Q2), provider adapters, database (B-01 §4, §5) |
| Application services | 94 REST paths under 17 tags of the OpenAPI file (B-01 §10) |
| Integration pattern | External services through adapters behind interfaces; no shared database with another system; the REST API is the integration point for other NITDA systems |
| Identity | Local accounts (email and password, TOTP for administrators). Integration with a NITDA identity provider is not implemented | 

## 5.4 Technology view (IRM)

| Element | Sentinel |
|:------------------------|:------------------------------------------------------------------------------------------|
| Hosting | One Linux VM with Docker in NITDA's infrastructure in Nigeria (B-02) |
| Platform components | Python 3.13, Django 6.0.10, Node.js 22, Next.js 16.4.6, PostgreSQL 16, Caddy 2.11.9; each declared with version, licence and category for mapping to the ATSC (B-01 §9) |
| Network | Ports 80 and 443 only; outbound HTTPS to the providers (D-07 §5.2) |
| Operations | One deploy kit; nightly encrypted backups; health checks; SBOM per release (D-07) |

## 5.5 Security view (SecRM)

The security architecture, threat model, RBAC, two-step sign-in, audit and encryption are in B-03. The mapping to ISO/IEC 27001:2022 Annex A is in §6.

## 5.6 NGEA principles

| Principle | How Sentinel aligns |
|:-------------------------------|:-------------------------------------------------------------------------------------------------|
| Partnership and Collaboration | Delivered with NITDA ITD through the DSGF single channel; knowledge transfer (D-10); code and documents deposited with NITDA (D-08) |
| Interoperability and Data Exchange | REST and JSON with an OpenAPI description; standard exports; provider abstraction (§4) |
| Simplicity | One VM, one Docker Compose project, one deploy command, one settings file (D-07) |
| Efficiency | Reuses the Phase I platform; open-source components without licence fees; pay-per-use providers; runs on a NITDA-provided VM |
| Capability | Documentation, runbooks, administrator guide and training build NITDA's capacity to operate the platform (C-07, D-07, D-10, D-11) |
| Local Content and Context | Production hosted in Nigeria (B-02); news filtered to Nigeria; AI evaluation sets include Nigerian Pidgin, code-mixed posts and Nigerian ethnic groups, religions, states and parties (B-05). |
| Alignment | Serves NITDA's own social-media framework (2019, s.2.11) and follows the DSGF checklist; mapping of KPIs to NDEPS and SRAP in A-07 |
| Sustainability | Mainstream, maintained components with pinned versions and SBOMs; documented deploy kit; source deposit; support model (A-08, D-12); replaceable providers |

\newpage

# 6. ISO/IEC 27001:2022 Annex A mapping

## 6.1 Approach

Each of the 93 controls is listed with a status and a short note on how the platform supports it, or who is responsible. "NITDA" means a control of NITDA's ISMS (policy, process, people). "Hosting" means NITDA ITD's infrastructure and data centre. Evidence references point to the other documents of this pack. The physical controls of staging are those of BeeSoft's hosting provider; staging holds no NITDA live data.

## 6.2 Summary

| Theme | Controls | Implemented and verified | Implemented | Partly | Planned | NITDA or organisational | Hosting |
|:------------------------|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| Organisational (A.5) | 37 | 3 | 5 | 17 | 2 | 10 | 0 |
| People (A.6) | 8 | 0 | 0 | 2 | 1 | 5 | 0 |
| Physical (A.7) | 14 | 0 | 0 | 1 | 0 | 1 | 12 |
| Technological (A.8) | 34 | 6 | 9 | 13 | 0 | 3 | 3 |
| **Total** | **93** | **9** | **14** | **33** | **3** | **19** | **15** |

## 6.3 Organisational controls (A.5)

| Control | Title | Status | How the platform supports it, or who is responsible |
|:-----|:--------------------------------|:-------------|:------------------------------------------------------------------------------|
| 5.1 | Policies for information security | NITDA | NITDA's ISMS policies apply; the security design (B-03) and this mapping are inputs |
| 5.2 | Information security roles and responsibilities | NITDA | Roles in the Charter (A-03) and D-12; the platform's four roles separate duties in the application (B-03) |
| 5.3 | Segregation of duties | Partly | Four roles; user management and the audit log for Administrators only; no administrator can deactivate themselves; the last active administrator cannot be revoked; nobody can alter audit events (trigger, hash chain). An Administrator holds every application right: NITDA keeps administrators few and reviews their actions (5.18) |
| 5.4 | Management responsibilities | NITDA | NITDA management |
| 5.5 | Contact with authorities | NITDA | NITDA, as controller, reports personal-data breaches to the NDPC within 72 hours; BeeSoft notifies NITDA of security incidents within 24 hours |
| 5.6 | Contact with special interest groups | NITDA | NITDA; BeeSoft follows the security advisories of the components it uses (C-03) |
| 5.7 | Threat intelligence | Partly | Releases are checked against public vulnerability databases (pip-audit, npm audit, Grype; scripted, C-03); provider changes are tracked (for example the retirement of `gemini-2.5-flash`). Organisational threat intelligence: NITDA |
| 5.8 | Information security in project management | Implemented | DSGF checklist; security design and threat model before development (B-03); secure-development evidence (C-03) |
| 5.9 | Inventory of information and other associated assets | Partly | Data inventory (A-09); software components per release (SBOM, C-04); every container and volume declared (B-01). Infrastructure asset register: NITDA ITD |
| 5.10 | Acceptable use of information and other associated assets | NITDA | NITDA's acceptable-use rules for staff; the user manual repeats them (C-07, D-11) |
| 5.11 | Return of assets | Planned | At close-out (E-07): BeeSoft returns NITDA materials and access and confirms no residual access; its accounts are deactivated. Owner: BeeSoft and NITDA; date: close-out |
| 5.12 | Classification of information | NITDA | Classification proposed in A-09; decided by the NITDA DPO; hosting follows it (B-02) |
| 5.13 | Labelling of information | Partly | Documents carry a classification in their control table. Reports and exports carry no classification label: NITDA decides the scheme (A-09); BeeSoft adds labels to PDF and CSV outputs if required |
| 5.14 | Information transfer | Partly | All transfers over TLS (browser, providers, email API); alert emails carry no post text and no author; every export and download is recorded. The legal basis for transfers to providers outside Nigeria is a NITDA decision (B-02, D-06) |
| 5.15 | Access control | Implemented and verified | Role-based access checked on the server for every request; automated tests (C-05); design in B-03 |
| 5.16 | Identity management | Implemented | Named accounts (email as user name) created by administrators; a deactivated account is refused at once, including its existing tokens; one bootstrap administrator kept for emergencies. Joiner, mover and leaver process: NITDA |
| 5.17 | Authentication information | Implemented and verified | Passwords of at least 12 characters with Django's checks, stored as PBKDF2-SHA256 hashes; TOTP secrets encrypted; recovery codes hashed; the initial administrator password shown once and kept root-only; 17-check sign-in test (D-05) |
| 5.18 | Access rights | Partly | Roles assigned by administrators and recorded in the audit trail. Periodic access review (from the Users list and the audit export): NITDA process |
| 5.19 | Information security in supplier relationships | Partly | Fourth parties disclosed (C-08); provider terms and data locations researched (B-02, D-06). Supplier agreements: 5.20 |
| 5.20 | Addressing information security within supplier agreements | NITDA | Contract addendum with BeeSoft (A-01); processor agreements with providers that process personal data (NDPA s.29): NITDA Legal and Procurement |
| 5.21 | Managing information security in the ICT supply chain | Implemented and verified | Pinned dependencies and a frozen lock (Python), package lock (console); official base images; CycloneDX SBOM for every image of every release, made offline (SBOMs of all 6 images made on 22 November 2026); dependency and image scans; secrets scan of the shipped bundle; bundles refuse secrets (C-03, C-04) |
| 5.22 | Monitoring, review and change management of supplier services | Partly | Provider changes handled as configuration changes after evaluation (the Gemini model change of 22 November 2026, B-05). Formal supplier reviews: NITDA |
| 5.23 | Information security for use of cloud services | NITDA | Production on NITDA's VM in Nigeria (B-02). The AI, social-data, news and email providers are cloud services outside Nigeria; their use with NITDA data is decided in B-02 and D-06 |
| 5.24 | Information security incident management planning and preparation | Partly | Runbooks (D-07), support priorities (D-12), notification within 24 hours. NITDA's incident management process applies |
| 5.25 | Assessment and decision on information security events | Partly | Inputs: audit trail, chain check, container logs, health checks; priorities P1 to P3 (D-12). Decision: NITDA's process |
| 5.26 | Response to information security incidents | Partly | Runbooks for audit export, broken chain, restore, two-step reset and account deactivation (D-07). NITDA leads the response |
| 5.27 | Learning from information security incidents | NITDA | Post-incident reviews and the post-implementation review (E-04); BeeSoft updates the runbooks and the code |
| 5.28 | Collection of evidence | Implemented | Append-only audit trail with a PostgreSQL trigger and a SHA-256 hash chain checked by `verify_audit_chain`; filtered CSV export, itself recorded; checksum and hand-over steps (D-07 R-15, R-18). NITDA's forensic procedure applies |
| 5.29 | Information security during disruption | Partly | Security settings live in the images and the settings file; a restore keeps them (the field-encryption key is kept with the backup key). BC/DR plan: D-12 |
| 5.30 | ICT readiness for business continuity | Partly | Nightly encrypted backups kept 14 days; restore test passed on test data (C-05, D-12). One VM without standby: disaster-recovery site, RTO and RPO decided in B-02 and D-12 |
| 5.31 | Legal, statutory, regulatory and contractual requirements | Partly | NDPA 2023 controls in the platform; DSGF checklist. Lawful basis, DPIA approval and platform terms (B-04): NITDA decisions pending |
| 5.32 | Intellectual property rights | Partly | Third-party licences declared per component (B-01 §9, C-04). IP position on Phase I and Phase II code: NITDA Legal (A-01, A-05, D-08) |
| 5.33 | Protection of records | Implemented | Audit events kept 400 days (never below 366) and protected against change; seals kept for good; backups 14 days, encrypted. Retention of collected data: DPO decision |
| 5.34 | Privacy and protection of PII | Partly | Minimisation (no author handles to the AI; no post text or author in emails); profiling off by default, in the flows and in the signal-level action alike; retention purge; erasure and suppression (a suppressed author's posts are neither stored nor passed to a run's later steps); audit of data-subject actions. DPIA approval, retention period and lawful basis: NITDA decisions (D-06) |
| 5.35 | Independent review of information security | Planned | Independent VAPT by a NITDA-licensed testing organisation (D-02); ITSA&G review of this pack (pending). Owner: BeeSoft and NITDA |
| 5.36 | Compliance with policies, rules and standards for information security | Partly | DSGF checklist tracked by the Desk Officer; verification against OWASP ASVS at the level NITDA assigns (B-03). Periodic compliance reviews: NITDA |
| 5.37 | Documented operating procedures | Implemented | Deployment manual and runbooks (D-07); deploy kit README; operational readiness (D-12) |

## 6.4 People controls (A.6)

| Control | Title | Status | How the platform supports it, or who is responsible |
|:-----|:--------------------------------|:-------------|:------------------------------------------------------------------------------|
| 6.1 | Screening | NITDA, BeeSoft | NITDA for its staff; BeeSoft for its personnel with access (A-02) |
| 6.2 | Terms and conditions of employment | NITDA, BeeSoft | Employment terms of each party |
| 6.3 | Information security awareness, education and training | Planned | Knowledge transfer (D-10) and user training (D-11) cover two-step sign-in, data-protection rules and alert handling. Owner: BeeSoft |
| 6.4 | Disciplinary process | NITDA, BeeSoft | Each party's process |
| 6.5 | Responsibilities after termination or change of employment | Partly | In the platform, an administrator deactivates the account, which refuses its tokens at once, and removes its roles; both are recorded in the audit trail. Leaver process: NITDA |
| 6.6 | Confidentiality or non-disclosure agreements | NITDA, BeeSoft | Contract and staff agreements |
| 6.7 | Remote working | NITDA | The console is served over HTTPS only and administrators use two-step sign-in. Whether it is reachable from outside NITDA's network is a NITDA decision (B-02) |
| 6.8 | Information security event reporting | Partly | BeeSoft reports incidents to NITDA within 24 hours; the platform's monitoring signals are listed in D-07 §5.13; staff report through NITDA's channel |

## 6.5 Physical controls (A.7)

| Control | Title | Status | How the platform supports it, or who is responsible |
|:-----|:--------------------------------|:-------------|:------------------------------------------------------------------------------|
| 7.1 | Physical security perimeters | Hosting | NITDA ITD data centre |
| 7.2 | Physical entry | Hosting | NITDA ITD data centre |
| 7.3 | Securing offices, rooms and facilities | Hosting | NITDA ITD data centre |
| 7.4 | Physical security monitoring | Hosting | NITDA ITD data centre |
| 7.5 | Protecting against physical and environmental threats | Hosting | NITDA ITD data centre |
| 7.6 | Working in secure areas | Hosting | NITDA ITD data centre |
| 7.7 | Clear desk and clear screen | NITDA | NITDA's screen-lock policy. The console has no inactivity lock of its own; access tokens expire after 1 hour and refresh tokens after 1 day |
| 7.8 | Equipment siting and protection | Hosting | NITDA ITD data centre |
| 7.9 | Security of assets off-premises | Partly | Deployer workstations hold no production data; NITDA's provider keys exist outside the VM only in the deployer's `.env.production`, never committed; backup copies are encrypted with `age` |
| 7.10 | Storage media | Hosting | NITDA ITD. Backups are encrypted; the database volume relies on the VM's disk encryption |
| 7.11 | Supporting utilities | Hosting | NITDA ITD data centre |
| 7.12 | Cabling security | Hosting | NITDA ITD data centre |
| 7.13 | Equipment maintenance | Hosting | NITDA ITD |
| 7.14 | Secure disposal or re-use of equipment | Hosting | NITDA ITD wipes the VM's disks at decommissioning; backups expire after 14 days |

## 6.6 Technological controls (A.8)

| Control | Title | Status | How the platform supports it, or who is responsible |
|:-----|:--------------------------------|:-------------|:------------------------------------------------------------------------------|
| 8.1 | User end point devices | NITDA | Browser only; the console keeps its access token in the browser's storage; downloads land on the device and are recorded. Device management: NITDA |
| 8.2 | Privileged access rights | Implemented and verified | Administrator role required for users, roles, audit and system; two-step sign-in required for administrators (17-check sign-in test, D-05); Django's admin not served; root on the VM limited by NITDA's SSH policy |
| 8.3 | Information access restriction | Implemented and verified | Module and action permissions on every endpoint; below Administrator, sessions, flow runs, schedules and reports are filtered to the user's own, and report generation checks session ownership; audit log for administrators only; automated tests (C-05) |
| 8.4 | Access to source code | Partly | Private repositories; deposit in NITDA's repository with branch protection (planned, D-08). Access list: NITDA |
| 8.5 | Secure authentication | Implemented and verified | Rate limits on sign-in and two-step endpoints; lock for 15 minutes after 5 wrong codes; short-lived, rotated and blacklisted tokens; replayed codes refused; challenge tokens bound to the password (D-05). Sign-out revokes the refresh token on the server and is recorded in the audit trail (since 22 November 2026; known defect KD-10, C-01, closed; automated test, C-05). No inactivity time-out yet (planned, B-03) |
| 8.6 | Capacity management | Partly | Memory and CPU caps per container; sizing proposal (D-07); metrics endpoint; dashboard and analytics aggregates computed in the database and cached (`DASHBOARD_CACHE_SECONDS`); load test against the SRS targets (D-03). Capacity monitoring: NITDA ITD |
| 8.7 | Protection against malware | Hosting | Host protection: NITDA ITD. In the platform: read-only containers without Linux capabilities (the edge excepted, by necessity: B-01 §4); no endpoint accepts file uploads; request bodies capped at 10 MB |
| 8.8 | Management of technical vulnerabilities | Partly | Scripted static analysis, dependency audits, image scans and dynamic testing, run for the release candidate of 22 November 2026, with fixes (for example Django 6.0.10, DRF 3.18.3 and Next.js 16.4.6) (C-03); to run in CI from Month 2 (planned, D-08). Independent VAPT (D-02) and yearly re-test (E-05): planned |
| 8.9 | Configuration management | Implemented | Compose files, Dockerfiles and proxy configurations in the repository; settings in one root-only file, every one of them passed to the containers; idempotent deploy scripts; Django's deployment checks stop a release on any warning; each release identified by its commits |
| 8.10 | Information deletion | Partly | Retention purge (period set by the DPO), audit purge after 400 days, erasure command, backups expire after 14 days. Gaps: retention period not yet set; post extracts kept in summaries (B-01 O-6) |
| 8.11 | Data masking | Partly | Author handles never sent to the AI (automated test); alert emails without post text or author. Handles are visible to authorised roles; no pseudonymisation in storage |
| 8.12 | Data leakage prevention | Partly | Exports limited to Analysts and above and recorded; CSV formula neutralisation; the Content-Security-Policy's `connect-src 'self'` stops an injected script from sending tokens to another site; minimised emails. Network DLP: NITDA |
| 8.13 | Information backup | Implemented and verified | Nightly dumps, checked, encrypted with `age` to an offline key (in production from the first dump), kept 14 days; restore test passed with the key and refused without it, on test data (C-05, D-12). Off-server copy to NITDA's backup storage: hosting |
| 8.14 | Redundancy of information processing facilities | NITDA | One VM without standby; automatic restarts only. Redundancy and disaster-recovery site: NITDA decision (B-02, D-12) |
| 8.15 | Logging | Implemented and verified | Audit trail of every sign-in and sign-out step, change, export and download; append-only, with PostgreSQL triggers on the events and the seals, and a SHA-256 hash chain sealed every 10 minutes and checked by `verify_audit_chain` (designed to meet the tamper-evident audit-trail requirement of the Software Development Guideline s.14). Tested on 22 November 2026: changes refused by the triggers; a deliberate change to a sealed event, made with the trigger disabled, detected by the check (C-05). Container logs rotated; tokens never logged. Central log collection: hosting |
| 8.16 | Monitoring activities | Partly | Health checks per container; health, status and metrics endpoints (availability probes use `/api/v1/system/health/`, which checks the database; `/health/` shows only that the API process answers); backup freshness; monthly chain check. The console's System page shows fixed sample values and is not used for monitoring (known defect KD-03, C-01). Continuous monitoring and alerting: NITDA (D-07 §5.13) |
| 8.17 | Clock synchronisation | Hosting | Host NTP (NITDA ITD); containers use the host clock in UTC; two-step codes and audit seals depend on it |
| 8.18 | Use of privileged utility programs | Partly | Management commands run only as root on the VM; those that change data record themselves in the audit trail (erasure, two-step reset, retention purge). Django's shell is not recorded: root access and its logging are NITDA's |
| 8.19 | Installation of software on operational systems | Implemented | Software reaches the VM only as images built by the deploy kit from a release bundle; containers have read-only file systems. Host packages: NITDA ITD |
| 8.20 | Networks security | Partly | Only the edge publishes ports 80 and 443; internal Docker networks; the database is unreachable from outside; `/admin` and `/api-auth` are not served. Firewalls and network zones: hosting |
| 8.21 | Security of network services | Implemented and verified | TLS 1.2 and 1.3 at the edge, HSTS, security headers including a Content-Security-Policy (checked through the front door, and the console run under the policy without violations, C-05); provider APIs over HTTPS with keys. A web application firewall in front of the VM: NITDA decision |
| 8.22 | Segregation of networks | Partly | The database is on the stack's internal network only; the gateway alone joins the front door's network. The VM's network zone: hosting |
| 8.23 | Web filtering | Hosting | NITDA's outbound allow-list, limited to the destinations in D-07 §5.2 |
| 8.24 | Use of cryptography | Implemented | TLS; PBKDF2-SHA256 password hashes; Fernet for TOTP secrets; salted SHA-256 recovery codes; HMAC-SHA256-signed tokens; SHA-256 hash chain; `age` (X25519) for backups. Keys generated on the server and kept root-only; the backup private key offline. Disk encryption: hosting |
| 8.25 | Secure development life cycle | Partly | Automated tests (C-05), static analysis, dependency audits, image scans, secrets scan, dynamic testing, SBOM per release, all scripted (C-03). Not yet in place: review by pull request and CI (Phase I and the changes of 22 November 2026 were made on the main branch without recorded review). Planned: every change through a reviewed pull request, with branch protection and CI running the tests and scans. Owner: BeeSoft; date: Month 2 (D-08) |
| 8.26 | Application security requirements | Implemented | Security requirements and threat model (B-03); verification against OWASP ASVS at NITDA's level; non-functional requirements in the SRS (B-06) |
| 8.27 | Secure system architecture and engineering principles | Implemented | Defence in depth (edge, gateway, application); least privilege for containers; one origin; deny by default; secrets outside images (B-01 §2.5, B-03) |
| 8.28 | Secure coding | Implemented | Django ORM (parameterised queries); escaped PDF output; CSV formula neutralisation; schema validation of input and of AI output; static-analysis results reviewed (C-03) |
| 8.29 | Security testing in development and acceptance | Partly | Automated security tests (sign-in, two-step, audit trigger and chain, PDF and CSV safety); dynamic testing (C-03); UAT (C-06). Independent VAPT (D-02): planned |
| 8.30 | Outsourced development | NITDA | BeeSoft develops under the DSGF checklist and the contract; NITDA reviews (ITSA&G), holds the code (D-08) and approves changes (C-02, E-05) |
| 8.31 | Separation of development, test and production environments | Implemented | Development on workstations (SQLite, development settings); staging on BeeSoft's server with test data and BeeSoft's keys; production on NITDA's VM with NITDA's keys; production data never on staging. Production not yet provisioned |
| 8.32 | Change management | Implemented | Git history (review by pull request planned from Month 2, 8.25); releases identified by their commits; migration gate; rollback; written notice before any change (C-02); NITDA change and release management (E-05) |
| 8.33 | Test information | Implemented | Synthetic test and evaluation data (AI evaluation sets, load-test seed data); staging holds test data only |
| 8.34 | Protection of information systems during audit testing | Partly | Dynamic scans and load tests are run only against stacks BeeSoft owns, never production; VAPT scope and timing agreed with ITSA&G (D-02) |

\newpage

# 7. Gaps and actions

| Ref | Gap | Framework | Owner | Target |
|:-----|:----------------------------------------------------------------------------|:-------------|:-----------|:----------|
| G-1 | No XML interface (Ne-GIF recommends XML for service messages; Sentinel uses JSON) | Ne-GIF | BeeSoft, if a NITDA system requires XML | On request |
| G-2 | Data Interoperability Standards 2016, Parts 3 to 6, not yet assessed | Ne-GIF | BeeSoft | — |
| G-3 | WCAG 2.1 AA conformance of the console not assessed | Ne-GIF accessibility | BeeSoft | Month 4 (B-06 NFR-49) |
| G-4 | OpenAPI file incomplete (B-01 §10.4). **Closed on 22 November 2026**: the file describes every implemented route (94 paths) | Ne-GIF openness | BeeSoft | Done |
| G-5 | No integration with a NITDA identity provider (local accounts with TOTP) | NGEA | NITDA decision | — |
| G-6 | Reports and exports carry no classification label | ISO 5.13 | NITDA decision; BeeSoft implements | — |
| G-7 | Post extracts in summaries not removed by erasure (B-01 O-6) | ISO 8.10 | BeeSoft | — |
| G-8 | One VM without standby; disaster-recovery site | ISO 5.30, 8.14 | NITDA decision (B-02, D-12) | — |
| G-9 | Independent VAPT and yearly re-test | ISO 5.35, 8.8, 8.29 | BeeSoft (commission), NITDA (approve the tester) | — |
| G-10 | Lawful basis, DPIA approval, retention period, transfer basis for providers outside Nigeria, platform terms | ISO 5.31, 5.34; NDPA | NITDA decisions (D-06, B-02, B-04) | — |
| G-11 | Central log collection, continuous monitoring, web application firewall | ISO 8.15, 8.16, 8.21 | NITDA (hosting) | — |
| G-12 | Control counts and titles to be checked against NITDA's licensed copy of ISO/IEC 27001:2022 | ISO | NITDA ITD | — |

# 8. ITSA&G review

The ITSA&G review outcome is pending. BeeSoft asks ITSA&G, in particular, to confirm:

1. the mapping of each declared component to the ATSC, once ITD shares the catalogue (B-01 §9);
2. the acceptance of JSON instead of XML for service messages (G-1);
3. the applicability of the Standards and Guidelines for Government Websites to an internal console;
4. the ISO/IEC 27001 responsibilities assigned to NITDA and to hosting in §6.

| Review item | Outcome | Reviewer | Date |
|:--------------------------------------|:------------------------|:-----------------|:-----------|
| Ne-GIF alignment (§4) | | | |
| Enterprise Architecture alignment (§5) | | | |
| ISO/IEC 27001:2022 Annex A mapping (§6) | | | |
| Conditions, if any | | | |

# 9. Inputs needed from NITDA

- NITDA ITD: check of the control counts and titles against NITDA's licensed copy of ISO/IEC 27001:2022 (§3, G-12).
- ITSA&G Division, through the Desk Officer: review outcome, reviewer, date and any conditions (§8).
