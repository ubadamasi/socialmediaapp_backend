---
ref: A-03
title: "Project Charter: Contractor Inputs"
item: Project Charter (Contractor inputs)
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Recurring data and AI fees now BeeSoft's costs recovered from NITDA (A-06); BeeSoft operates the BeeSoft Social API as NITDA's processor; NITDA's resources, risks, assumptions and constraints updated (model lifecycle by alias, transit through Finland, processor agreement); providers referred to by C-08 ID; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

The Project Charter is NITDA's document. The Product Owner prepares and issues it, NITDA signs it, and the Desk Officer
tracks the signature (checklist A-03). This document is not the Charter. It gives the inputs the checklist asks the
Contractor to provide (the plan, resources and risk inputs) and proposes wording for the other parts of the Charter,
taken from the checklist's roles and from the platform as it stands, so that the Product Owner can issue the Charter
quickly. NITDA may change any of it.

| Element named in checklist item A-03 | Answered in |
|---|---|
| Sponsor | 6.1 |
| Product Owner | 6.1 |
| Governance | 6.1, 6.2 |
| Resources | 9 |
| Risks | 10 |
| Decision rights | 7 |
| Contractor provides the plan | 8 |
| Contractor provides resources and risk inputs | 9, 10 |
| Also proposed for the Charter: purpose, objectives, scope, assumptions, constraints, success criteria | 3 to 5, 11 to 13 |

Table: Checklist item A-03 and where this document answers it

# 2. Project identification

| Item | Proposed Charter entry |
|---|---|
| Project name | NITDA Social Media Trends Analytics Platform (AI) Development, Phase II |
| Engagement reference | NITDA/ITD/DSGF-ENG/NSMTAP/2026 |
| Basis | Terms of Reference (June 2026) as clarified by the contract addendum (A-01) |
| Contract | Six months from the contract start date |
| Contractor | BeeSoft; Project Manager Ahmad Abbati Bako, +2347031015096, ahmadabbati@beesoft.com.ng |
| Starting point | The Phase I platform, known as Project Sentinel (back end and web console), described in A-05 |
| DSGF position | Phase 1 Conceptualisation passed; Phase 2 Pre-Clearance granted with conditions; Phase 3 Clearance due before deployment |

Table: Project identification

# 3. Purpose

Proposed wording: "NITDA needs a timely, evidence-based view of public digital discourse in Nigeria: what topics are
trending, how sentiment and emotion move, which narratives are forming, and where harmful content (hate speech,
harassment, incitement) appears, so that it can plan and decide on the basis of evidence. NITDA's Framework and
Guidelines for the Use of Social Media Platforms in Public Institutions (2019), s.2.11, asks public institutions to
monitor and analyse information on social media for planning and decision making. Phase II completes the platform
started in Phase I, brings it to NITDA's infrastructure in Nigeria, and obtains the DSGF clearance needed to operate it."

# 4. Objectives

Proposed objectives. Each has a measure and a target date; the KPI framework (A-07) and the SRS (B-06) carry the
figures.

| No. | Objective | Measure | By |
|---|---|---|---|
| O1 | Extend coverage from two platforms (X, Instagram) to the five in scope (X, Facebook, Instagram, YouTube, TikTok), each on an access route confirmed in writing | Platforms live on confirmed routes (B-04) | Month 4 |
| O2 | Install the platform on NITDA's infrastructure in Nigeria and go live after the DS Clearance Certificate and Deployment Approval | Signed certificate and approval; deployment record | Month 6 |
| O3 | Meet the baselined non-functional requirements | Load test against B-06 (for example 50 concurrent users within the response-time targets); availability of at least 99.5% a month in operation | Month 5 (test); first three months of operation |
| O4 | Keep the AI analysis within the agreed accuracy and fairness targets, with human oversight and documented model governance | AI evaluation reports (B-05, C-05) | Month 4, then before any model change |
| O5 | Process personal data in line with NDPA 2023 | DPIA approved before live data is ingested; retention period set and enforced; data-subject requests answered | Before ingestion; ongoing |
| O6 | Close every Phase 2 condition and obtain Phase 3 Clearance | Conditions-closure table with evidence (D-01); DS Clearance Certificate (D-13) | Month 6 |
| O7 | Hand over so that ITD can run the platform | Knowledge-transfer sign-off (D-10); clean build from a NITDA repository (D-08) | Month 6 |
| O8 | Deliver Deep Trace (author-network analysis) to the extent the DPIA and the platforms' terms allow | Feature accepted, or a recorded decision not to proceed | Set by the Product Owner |

Table: Proposed objectives

# 5. Scope

| In scope | Out of scope |
|---|---|
| The Phase I platform as the base (A-05) | Private content, private messages and closed groups |
| Platform connectors for X, Facebook, Instagram, YouTube and TikTok | Any collection a platform's terms do not permit |
| Sentinel Flows (autonomous, directed, schedules), signals, alerts, reporting, users and access, audit trail, system health | Automated decisions or actions about individuals (for example takedown requests or sanctions) |
| AI analysis (signal discovery, sentiment, emotion, content flags, narratives), its evaluation and model governance | Training or fine-tuning AI models |
| Deep Trace (Phase II), only as far as the DPIA approves profiling and the platforms' terms permit | Profiling of individuals not approved in the DPIA |
| Security and data-protection controls; the Contractor's DSGF artefacts | Provision and operation of NITDA's infrastructure (NITDA's responsibility) |
| Deployment to NITDA's production environment; documentation; training; knowledge transfer | NDPC registration, filings and fees (NITDA's, as controller) |
| Hypercare, warranty and the support proposal (A-08) | Recurring fees in production, outside the contract price: the data and AI services through the BeeSoft Social API, which BeeSoft recovers from NITDA monthly with a usage statement per client key; official platform fees; NITDA's email account (A-06) |
| | Integration with other government systems, and mobile applications (to be confirmed by the Product Owner against the PRD) |

Table: Proposed scope

# 6. Sponsor, Product Owner and governance

## 6.1 Roles

| Role | Who | Responsibility |
|---|---|---|
| Project Sponsor | — | Owns the business need and funding; chairs the steering meeting; resolves escalations the Product Owner cannot |
| Product Owner | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD | Owns requirements and sign-offs: Charter, PRD, scope decisions, UAT sign-off, acceptance of deliverables, post-deployment ownership and budget |
| DSGF Gate Owner | Director, ITD | Approves Pre-Clearance and Clearance; signs the DS Clearance Certificate; gives Deployment Approval |
| Desk Officer | Dr. Adamu Sani, ITD | Single point of contact for the Contractor; receives, checks, routes and records every submission and decision; prepares the Phase 3 Clearance request |
| ITSA&G reviewers | ITSA&G Division, ITD | Independent technical review (architecture, security design, ATSC, Ne-GIF and EA); verify evidence; recommend decisions to the Director, ITD |
| Data Protection Officer | NITDA DPO | Data classification; DPIA screening and approval; retention period |
| Procurement and Legal | Procurement Department; Legal Unit | Contract addendum; IP and source-code clauses; Phase I assets position; payments |
| Contractor | BeeSoft; Project Manager Ahmad Abbati Bako, +2347031015096, ahmadabbati@beesoft.com.ng | Delivers the platform and the Contractor's DSGF artefacts; operates the BeeSoft Social API, through which the platform reaches news, social data and AI, as NITDA's processor (C-02 CL-44); submits only through the Desk Officer; notifies incidents within 24 hours; discloses sub-contractors and the providers behind the service (C-08) |

Table: Roles

## 6.2 Governance forums

- **Steering meeting**, monthly: Project Sponsor (chair), Product Owner, Desk Officer, an ITSA&G representative, the
  DPO when data matters are tabled, and BeeSoft's Project Manager and Technical Lead. It takes the decisions in section 7
  that need more than one party, and handles escalations.
- **Sprint review**, every two weeks: the Product Owner accepts or returns backlog items and orders the next sprint.
- **Reporting**: a weekly status note and the monthly progress report (C-01) to the Desk Officer; change notices before
  implementation (C-02); incident notification within 24 hours.
- **Escalation**: Desk Officer, then Product Owner, then Director, ITD. A formal appeal against an ITD decision is
  lodged in writing within 10 working days, as the checklist states.

A-02 section 11 gives the full reporting cadence.

# 7. Decision rights

R: does the work. A: decides or signs off (one per decision; for the acceptance of a deliverable, the one accepting
party that B-08 names for that deliverable). C: consulted before the decision. I: informed after it. The Desk Officer
receives, routes and records every submission and decision; the table shows the Desk Officer only where the checklist
gives a further role.

| Decision | Product Owner | Desk Officer | ITSA&G | DPO | Procurement and Legal | Director, ITD | BeeSoft |
|---|---|---|---|---|---|---|---|
| Issue and sign the Charter | A, R | R (tracks signature) | I | I | I | I | C |
| Backlog order and sprint scope | A, R | I | I | I | | | C |
| Final platform list and platform changes | A | I | C | I | C (terms) | I | R (B-04 evidence) |
| PRD and SRS approval (A-04, B-06) | A | I | C | I | | | R |
| Architecture and security design (B-01, B-03, B-07) | I | I | R (review and recommend) | C | | A | C (answers queries) |
| Hosting and data residency (B-02) | C | I | R | C | | A | C (options paper) |
| Data classification, DPIA, retention period (A-09, D-06) | C | I | I | A, R | C (lawful basis) | I | C (inputs) |
| Lawful basis and public-interest mandate | C | I | | C | A, R (Legal Unit) | I | I |
| Switching on profiling features (enrichment, Deep Trace back end) | R (scope) | I | C | A | C | I | R (implements) |
| AI model change in production | A | I | C | I | | | R (evaluates, proposes) |
| Change requests: scope, design, hosting, integrations, data categories | A | I | C (material changes) | C (data categories) | C (price, time) | I | R (notifies with impact) |
| Acceptance of a deliverable | A where B-08 names it | I | A where B-08 names it | A where B-08 names it | A where B-08 names it; otherwise I | A where B-08 names it | R |
| UAT sign-off (D-04) | A | I | I | | | | R (environment, scripts, fixes) |
| Incident notification within 24 hours | I | I | I | I (personal-data breach) | | I | A, R |
| Phase 3 Clearance and DS Clearance Certificate (D-13) | I | R (prepares request, tracks) | R (verification) | C | | A | C (answers within 2 working days) |
| Deployment Approval (Go-Live Gate, E-01) | C | R (confirms before go-live) | R | I | | A | R (deploys after approval) |
| Payments | C (acceptance) | C (confirms documents) | | | A, R | | I |
| Post-deployment ownership and recurrent budget (A-08) | A, R | I | C | | C | C | C (support proposal) |

Table: Proposed decision rights (RACI)

For "Acceptance of a deliverable", B-08 names the one accepting party for each deliverable. For "Payments", the "A"
stands for NITDA's authorising officer acting through Procurement and Finance.

# 8. Plan summary (Contractor input)

Twelve two-week sprints over Months 1 to 6, with contingency in Month 6 for the gate reviews. A-02 sections 5 and 6
give the work plan and milestones.

| Milestone | Target (from the contract start date) |
|---|---|
| Inception pack submitted (stage A) | End of Month 1 |
| Design pack submitted (stage B) | Week 6 |
| Architecture review decision | Week 9 |
| Feature complete; test reports (stage C) | End of Month 4 |
| Month 5 security audit; independent VAPT with re-test; UAT signed | Month 5 |
| Phase 3 Clearance pack submitted (stage D) | Start of Month 6 |
| DS Clearance Certificate | Week 23 |
| Deployment Approval and go-live (stage E) | Week 25 |
| Hypercare; post-implementation review within 90 days; close-out | After go-live |

Table: Plan summary

# 9. Resources

## 9.1 BeeSoft (Contractor input)

| Resource | Detail |
|---|---|
| Team | Eleven roles, five of them key personnel (A-02 section 8.1): Project Manager, Technical Lead, AI Engineer, DevOps Engineer and Security Lead are key |
| Environments and tools | BeeSoft's staging environment (development testing and demonstration only); code repositories; automated tests; open-source security scanners and SBOM tooling; the BeeSoft Social API, BeeSoft's service for news, social data and AI on BeeSoft's provider accounts, for development, staging and production, each with its own client key (implemented and verified locally; not yet deployed) |
| Budget | The contract price (A-06 gives the itemised bill of quantities) |

Table: BeeSoft resources

## 9.2 NITDA (proposed; for the Product Owner to confirm)

| Resource | Detail | Proposed effort or quantity |
|---|---|---|
| Product Owner | Backlog, sprint reviews, decisions, sign-offs | Half a day a week for 26 weeks (proposed) |
| Desk Officer | Single channel and tracking | As the checklist sets |
| ITSA&G reviewers | Design, security, ATSC and Ne-GIF reviews; evidence verification; knowledge-transfer sign-off | Per the checklist review periods |
| DPO | Classification and DPIA screening session; DPIA review and approval; retention decision | 1 day for screening, plus DPIA review days (proposed) |
| Procurement and Legal | Addendum, IP clause, payment processing | As needed |
| ITD infrastructure | Production VM(s) as sized in B-02; network, DNS and TLS; outbound HTTPS to the BeeSoft Social API; backup storage; deployment access; monitoring | By the end of Month 3 |
| Accounts and agreements in NITDA's name | Email service account; platform API agreements (B-04); the NITDA–BeeSoft processor agreement for the BeeSoft Social API (Procurement and Legal). News, social data and AI come through the BeeSoft Social API on BeeSoft's accounts | Recurrent budget in A-06 |
| Business users for UAT | Run the UAT scripts in Month 5 | 5 users for 5 days (proposed) |
| ITD staff for knowledge transfer | Deployment, operation, backup and restore, incident handling | 4 staff for 3 days (proposed) |
| Users for training | Analysts, operators, administrators | 20 users for 1 day (proposed) |

Table: NITDA resources

# 10. Risk inputs (Contractor input)

The full register is in A-02 section 10. The risks the Charter should carry:

| Risk | Owner | Response |
|---|---|---|
| Platform access and terms: X needs an Enterprise plan for government end users; X and Meta prohibit surveillance uses without approval | Product Owner | Written confirmation per platform before integration (B-04); scope change rule (A-01 clause T-3.5) |
| AI model retirement by the provider; no model evaluated meets every proposed fairness target | BeeSoft; Product Owner | The model used until 22 November 2026 was shut down on 1 December 2026; three models had been evaluated and the default changed to the successor on 22 November 2026. Models are now named by immutable alias (`bsa-ai-1`); its re-evaluation through the BeeSoft Social API on 2 December 2026 still fell short of the fairness targets in three of five dimensions. Sentiment used only in aggregates; human review of every alert; mitigations and re-evaluation by Month 4 (B-05) |
| Production hosting not provisioned in time | ITD | VM request in Month 1; deployment kit ready |
| DPIA not approved before data ingestion | NITDA DPO | Inputs early; enrichment off by default; UAT on test data until approval |
| Licensed VAPT tester not available in time | ITSA&G; BeeSoft | Agree and book the LSTO by Month 3 |
| Cross-border processing: production's requests pass through the BeeSoft Social API in Finland (in transit, not stored), and the providers behind it (C-08, P1 to P4) and the email provider are abroad | NITDA DPO and Legal Unit | Transfer basis recorded; NITDA–BeeSoft processor agreement; minimisation; the DPO decides on the transit through Finland (alternative: an instance of the service in Nigeria); alternatives in B-02 and B-05 |
| Gate review times compress Month 6 | Desk Officer; BeeSoft | Complete packs; queries answered within 2 working days; contingency |
| Deep Trace depends on a retired data-collection tool and on profiling approval | BeeSoft; NITDA DPO | Enrichment stays off, and refused by the BeeSoft Social API, until a permitted source and DPIA approval exist |

Table: Risk inputs for the Charter

# 11. Assumptions

- The contract runs six calendar months from its start date.
- ITD review times are those in checklist Section 1.
- ITD provides the production VM(s) by the end of Month 3.
- Platform access decisions are made by the end of Month 2.
- The Product Owner attends a sprint review every two weeks.
- No AI model is trained or fine-tuned; the platform uses hosted models through prompts, through the BeeSoft Social API.
- The data and AI services in production are BeeSoft's costs, on BeeSoft's provider accounts, recovered from NITDA
  monthly with a usage statement per client key (A-06). Email in production uses NITDA's own account.

# 12. Constraints

- Six months; DSGF gates and review times; no deployment or go-live without the signed DS Clearance Certificate; no
  payment without accepted deliverables.
- NDPA 2023 and the NDPC's General Application and Implementation Directive (GAID) 2025: DPIA before processing that
  needs one; recorded basis for transfers abroad.
- The platforms' terms (X, Meta, Google for YouTube, TikTok).
- Production on NITDA's infrastructure in Nigeria (B-02). The National Guideline for Cloud Computing in Nigeria 2026
  (mandatory from 1 January 2027) requires Level 2 and above sovereign data to be hosted in Nigeria by default.
- The National Software Testing Guideline (signed 14 July 2026; in force from a date NITDA issues): testing and
  certification by a licensed testing organisation before operational deployment.
- Providers set model lifecycles: the AI provider (C-08 P1) shut down the model the platform used until 22 November
  2026 on 1 December 2026; the platform had moved to its successor, after evaluation, on 22 November 2026. The platform
  now names models only by the BeeSoft Social API's immutable aliases (`bsa-ai-1`), and a change of alias is a model
  change: evaluated, notified and logged.
- Budget: the contract price and the recurrent budget the Product Owner confirms (A-06, A-08).
- Staging is BeeSoft's, outside Nigeria, and never holds NITDA's live data.
- Production reaches news, social data and AI only through the BeeSoft Social API, BeeSoft's service on its server at
  Hetzner, Helsinki, which stores nothing. Before production: a NITDA–BeeSoft processor agreement, the DPO's decision
  on production data in transit through Finland, and ITD's outbound rule to the service.

# 13. Success criteria

- DS Clearance Certificate signed and Deployment Approval given; go-live by the end of Month 6 or by the agreed go-live
  date.
- Every Phase 2 condition closed with evidence (D-01); every deliverable in B-08 accepted.
- No open critical or high VAPT finding at go-live.
- UAT signed by the Product Owner.
- Load test meets the baselined SRS targets; availability of at least 99.5% in each month of the initial operating
  period that the Product Owner sets.
- AI accuracy and fairness targets met, or a documented Product Owner decision under B-05.
- Each platform in scope live on a confirmed access route, or a recorded decision to drop or defer it.
- Knowledge transfer signed off and a clean build shown from NITDA's repository.
- KPIs in A-07 measured, and the post-implementation review held within 90 days of go-live.

# 14. Charter approval (for NITDA's Charter)

Suggested approval block. The Charter is signed by NITDA; BeeSoft acknowledges it.

| Role | Name | Signature | Date |
|---|---|---|---|
| Prepared and issued by (Product Owner) | Engr. Usman Badamasi | | |
| Approved by (Project Sponsor) | | | |
| Noted by (DSGF Gate Owner) | Director, ITD | | |
| Signature tracked by (Desk Officer) | Dr. Adamu Sani | | |
| Acknowledged by (Contractor) | | | |

Table: Suggested Charter approval block

# 15. Inputs needed from NITDA

From NITDA (Product Owner):

- The Project Sponsor's name and designation.
- The names of the Director, ITD and the NITDA DPO.
- Confirmation or replacement of the proposed Product Owner time, DPO screening day, UAT users and days, ITD staff for
  knowledge transfer and number of trainees, and the number of DPIA review days (section 9.2; A-07 section 3.2).
- The authorising officer for payments (section 7).
- The Deep Trace target month (objective O8).
- Out-of-scope confirmation, against the PRD, for other government systems and mobile applications.
- Any agreed go-live date other than the end of Month 6, and the number of months over which availability is first
  judged (section 13).
