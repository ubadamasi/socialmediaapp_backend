---
ref: B-08
title: Deliverables, Milestones, Acceptance and Payment Matrix
item: Deliverables, milestones, acceptance and payment matrix
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
classification: "Confidential: commercial"
---

# 1. Purpose and scope

This is BeeSoft's proposed matrix of deliverables, milestones, acceptance evidence, accepting parties and payment shares
for the NITDA Social Media Trends Analytics Platform (AI) Development, Phase II (checklist B-08). The Product Owner and
Procurement agree it; the Desk Officer files it with the contract. Once agreed it forms part of the contract (A-01
clause AD-10).

Every deliverable maps to a checklist item, or to a product increment drawn from the PRD (A-04). Months are counted
from the start of the contract and match the work plan in A-02 (Inception Report). Payment shares are for
Procurement and BeeSoft to agree; they must total 100%.

| Element named in checklist item B-08 | Answered in |
|---|---|
| Deliverables | 5, 6 |
| Milestones | 4, 5, 6 |
| Acceptance evidence for each deliverable | 5, 6 |
| Who accepts | 3, 5, 6 |
| Payment matrix | 4, 7 |
| Agreed with the Product Owner and Procurement; filed with the contract | 8 |

Table: Checklist item B-08 and where this document answers it

# 2. Terms used

- **Accepted**: the accepting party has signed the acceptance form for the deliverable. For a checklist item this is
  the status Verified in the Desk Officer's tracker, with the reviewer's initials and date (checklist Section 1).
- **Accepting party**: the one party named in the matrix whose acceptance counts. Others may review.
- **Handover**: the package that lets NITDA own and run the platform: final technical documentation (D-07), all assets in
  a NITDA-controlled repository with a clean build (D-08), knowledge transfer signed off (D-10), final manuals and
  training (D-11), the operational readiness pack (D-12) and the hypercare exit report (E-03).
- **PO**: Product Owner. **DPO**: NITDA Data Protection Officer. **ITSA&G**: ITSA&G Division reviewers, ITD.

# 3. Acceptance procedure

1. BeeSoft submits the deliverable to the Desk Officer, in editable and PDF form, named with the engagement reference,
   item Ref and version, with its evidence.
2. The Desk Officer acknowledges within 1 working day and checks completeness. An incomplete submission is returned,
   not queued.
3. The accepting party reviews the deliverable. ITD's own periods apply where the checklist sets them: architecture
   review 15 working days; Phase 3 decision 10 working days; Deployment Approval 10 working days.
4. The accepting party accepts in writing, accepts with minor comments to be closed by a stated date, or rejects with
   written reasons.
5. After a rejection, BeeSoft resubmits and the review period starts again.

The review and resubmission periods for other deliverables, and whether a deliverable is deemed accepted without a
decision, are set by NITDA Procurement and the Product Owner (A-01 AD-10.3, AD-10.6).

The acceptance form records: deliverable and checklist Ref; version; date submitted; accepting party; decision
(accepted, accepted with comments, rejected); reasons or comments; signature and date.

# 4. Payment milestones

| Milestone | Month | Trigger: every deliverable listed is accepted | Payment |
|---|---|---|---|
| P1 Inception | 1 | A-01 (signed), A-02, A-03 (Charter signed by NITDA), A-05, A-09 (screening recorded), B-08 (agreed), C-08 | — |
| P2 Design | 2 to 3 | A-04, A-06, A-07, A-08, B-01, B-02, B-03, B-04 (for the platforms confirmed so far), B-05, B-06, B-07 | — |
| P3 Development increment | 3 to 4 | Product increments PI-1 to PI-4 and PI-6 (section 6) as approved, with their tests and release SBOMs (C-04) | — |
| P4 Test readiness | 4 | C-05, C-07, PI-7 (UAT installation on NITDA's infrastructure, with test data and no operational use; not the production deployment, which follows the DS Clearance Certificate, E-01) | — |
| P5 Security, UAT and training | 5 | C-03 (Month 5 security audit), D-02, D-03, C-06, D-04, D-10, D-11 | — |
| P6 Clearance and go-live | 6 | D-01, D-05, D-06, D-07, D-08, D-09, D-12; D-13 (DS Clearance Certificate signed); E-01 (Deployment Approval and deployment record); E-02 | — |
| P7 Final payment | After go-live | E-06: the signed DS Clearance Certificate and the accepted handover (including the E-03 hypercare exit report) | — |
| Optional retention | End of warranty | Retention, if Procurement requires one, released at engagement close (E-07) | — |
| Total | | | 100% |

Table: Payment milestones

The monthly progress reports (C-01) and the change log (C-02) are not paid separately. Each payment milestone requires
them to be up to date.

# 5. Deliverables matrix by checklist item

## 5.1 Stage A: mobilisation and inception

| Ref | Deliverable | Month | Acceptance evidence | Accepted by | Payment |
|---|---|---|---|---|---|
| A-01 | ToR clarification and contract addendum | 1 | Addendum signed by BeeSoft and NITDA; logged by the Desk Officer | Procurement (Legal and the PO review) | P1 |
| A-02 | Inception report | 1 | Report submitted; named personnel confirmed with copies of certificates; routed to ITSA&G | PO | P1 |
| A-03 | Project Charter: Contractor inputs (plan, resources, risks) | 1 | Charter issued and signed by NITDA | PO | P1 |
| A-04 | Product Requirements Document with user stories and acceptance criteria | 2 | PRD signed by the PO; ITSA&G review noted | PO | P2 |
| A-05 | Phase I assets inventory and gap assessment | 1 | Inventory, test results of what exists, gap assessment, reuse or rebuild recommendation; IP position confirmed with Legal; artefacts in a NITDA repository | PO | P1 |
| A-06 | Itemised BOQ and assumptions | 2 | BOQ reconciled with the contract and the NITDA-side BOQ | PO (with Procurement) | P2 |
| A-07 | Cost and benefit data, effort estimates, KPIs | 2 | Data received by the PO and used in the CBA and the NDEPS and SRAP mapping | PO | P2 |
| A-08 | Support model, SLA and warranty proposal | 2 | PO's written confirmation of the system owner and recurrent budget; terms agreed | PO | P2 |
| A-09 | Data inventory, classification proposal and DPIA screening inputs | 1 | DPO's screening decision recorded; DPIA tracked if required | DPO | P1 |

Table: Stage A deliverables

## 5.2 Stage B: design and architecture review

| Ref | Deliverable | Month | Acceptance evidence | Accepted by | Payment |
|---|---|---|---|---|---|
| B-01 | High-level and low-level design (C4 diagrams, data flows, integration map, stack mapped to the ATSC, OpenAPI) | 2 to 3 | ITSA&G decision on the design pack (15 working days); conditions tracked | ITSA&G | P2 |
| B-02 | Hosting options and data-residency record | 2 | ITD infrastructure decision filed; classification level confirmed by the DPO | ITSA&G | P2 |
| B-03 | Security design and threat model | 2 to 3 | ITSA&G security reviewer's findings closed | ITSA&G | P2 |
| B-04 | Social platform API access plan | 2 to 3 | Written confirmation, terms, rate limits, fees and fallback for each platform; final platform scope recorded | PO | P2 |
| B-05 | AI governance: model documentation, evaluation plan, bias and fairness evaluation, explainability, human oversight | 2 to 3 | Evaluation plan accepted before any model change | ITSA&G | P2 |
| B-06 | Software Requirements Specification with quantified NFRs | 2 | SRS baselined and approved | PO | P2 |
| B-07 | Ne-GIF, EA and ISO/IEC 27001 alignment | 2 to 3 | ITSA&G review outcome | ITSA&G | P2 |
| B-08 | This matrix | 1 | Agreed and signed by the PO and Procurement; filed with the contract | PO (with Procurement) | P1 |

Table: Stage B deliverables

## 5.3 Stage C: development and testing

| Ref | Deliverable | Month | Acceptance evidence | Accepted by | Payment |
|---|---|---|---|---|---|
| C-01 | Monthly progress report | 1 to 6 | Received by the agreed day each month; logged against the plan | PO | Condition of each milestone |
| C-02 | Change log | As changes arise | Every change notified before implementation; material changes referred to ITSA&G | PO | Condition of each milestone |
| C-03 | Secure development evidence, including the Month 5 security audit | 5, and each release | Code review record, SAST, DAST and dependency scan reports with a record of fixes; no open critical or high finding | ITSA&G | P5 |
| C-04 | SBOM for each release, with licence and vulnerability review | Each release | CycloneDX SBOM per image per release, with the reviews | ITSA&G | P3 (and each later milestone) |
| C-05 | Functional, integration, performance and load test reports; AI model evaluation | 4 | Reports with defects and fixes; all critical defects closed before UAT | ITSA&G | P4 |
| C-06 | UAT plan, scripts and execution in the target environment | 5 | UAT report signed | PO | P5 |
| C-07 | Draft user manual, administrator guide and training material | 4 | Feedback from the PO and users addressed | PO | P4 |
| C-08 | Sub-contractor and fourth-party disclosure | 1, and on change | List filed; new entries routed to ITSA&G | ITSA&G | P1 |

Table: Stage C deliverables

## 5.4 Stage D: Phase 3 Clearance pack

| Ref | Deliverable | Month | Acceptance evidence | Accepted by | Payment |
|---|---|---|---|---|---|
| D-01 | As-built confirmation and conditions-closure table | 6 | Every Phase 2 condition with its evidence; no unauthorised scope change | ITSA&G | P6 |
| D-02 | Independent VAPT with fixes and re-test | 5 | VAPT and re-test reports from the licensed testing organisation agreed with ITD; no open critical or high finding | ITSA&G | P5 |
| D-03 | Performance and load test against the SRS targets | 5 | Report and raw results meeting the B-06 targets | ITSA&G | P5 |
| D-04 | Signed UAT sign-off | 5 | Sign-off signed by the PO or requesting department; defect log | PO | P5 |
| D-05 | Security and compliance evidence (NDPA controls, RBAC, MFA, audit logging with 12-month retention, encryption) | 6 | Configuration evidence, screenshots or exports; live walkthrough | ITSA&G | P6 |
| D-06 | DPIA inputs; DPIA completed and filed where required | Before live data | DPIA approved by the DPO and filed | DPO | P6 |
| D-07 | Technical documentation: architecture, API specification, data flows, deployment manual, runbooks | 6 | Final versions complete | ITSA&G | P6 (part of the handover) |
| D-08 | Source code (Phase I and II), models and prompts, pipelines, build scripts and credentials in a NITDA repository | 6 | Access verified and a clean test build from the NITDA repository | ITSA&G | P6 (part of the handover) |
| D-09 | Final SBOM and vulnerability summary | 6 | Accepted by ITD | ITSA&G | P6 |
| D-10 | Knowledge-transfer sessions | 5 | Attendance record and competence sign-off | ITSA&G | P5 (part of the handover) |
| D-11 | Final user manual, administrator guide and user training | 5 | Final manuals; training attendance report | PO | P5 (part of the handover) |
| D-12 | Operational readiness: deployment and rollback plans, RTO and RPO, BC/DR, monitoring, support agreement and SLA | 6 | Plans and support terms; restore test demonstrated; support funded | ITSA&G | P6 (part of the handover) |
| D-13 | Phase 3 decision support: answers to ITD queries | 6 | Queries answered within 2 working days; DS Clearance Certificate signed | Director, ITD | P6 |

Table: Stage D deliverables

## 5.5 Stage E: go-live and close-out

| Ref | Deliverable | Month | Acceptance evidence | Accepted by | Payment |
|---|---|---|---|---|---|
| E-01 | Deployment after approval; deployment record | 6 | Signed Deployment Approval; deployment record | Director, ITD (approval); ITSA&G (record) | P6 |
| E-02 | Registry details for the Central Software Registry (version, owner, stack, hosting) | 6 | Entry confirmed by ITD | ITSA&G | P6 |
| E-03 | Hypercare and defect fixing under warranty | After go-live | Weekly status reports; incidents within the service levels; hypercare exit report | PO | P7 (exit report) |
| E-04 | Performance data and lessons learnt for the post-implementation review | Go-live + 90 days | Data provided; review report filed | PO | Not a payment trigger |
| E-05 | Yearly VAPT re-test and SBOM refresh; changes through Change and Release Management | Yearly | Re-test report; refreshed SBOM | ITSA&G | Support agreement |
| E-06 | Final invoice with the signed certificate and the handover acceptance | Close-out | Both documents confirmed by the Desk Officer before routing to Finance | PO | P7 |
| E-07 | Return of NITDA materials and access; no residual access | Engagement close | Written confirmation; Engagement Database updated | PO | Optional retention |

Table: Stage E deliverables

# 6. Product increments

Product increments come from the PRD (A-04) and are accepted by the Product Owner at sprint reviews, on the evidence of
tests and release SBOMs. Each one is subject to the conditions shown.

| ID | Increment | Month | Condition | Acceptance evidence | Accepted by | Payment |
|---|---|---|---|---|---|---|
| PI-1 | Facebook connector | 3 to 4 | Written platform confirmation (B-04) | Feature on staging; tests in C-05; release SBOM | PO | P3 |
| PI-2 | YouTube connector (YouTube Data API v3) | 3 to 4 | B-04; quota sufficient for the planned searches | As PI-1 | PO | P3 |
| PI-3 | X and Instagram on the approved access route, if B-04 requires a change from the current third-party API | 3 to 4 | B-04 | As PI-1 | PO | P3 |
| PI-4 | TikTok connector | 3 to 4 | Written platform confirmation of an access route open to NITDA (B-04) | As PI-1 | PO | P3 |
| PI-5 | Deep Trace (author-network analysis, Phase II) connected to collected data | — | DPIA approval of profiling (DPO); a source the platforms' terms permit (B-04) | As PI-1, plus the DPO's approval to switch enrichment on | PO; DPO for the switch-on | — |
| PI-6 | AI fairness mitigations and model governance | 4 | B-05 evaluation plan accepted | Evaluation report against the B-06 targets, or the PO's documented decision | ITSA&G | P3 |
| PI-7 | UAT installation on NITDA's infrastructure: a production-like environment with synthetic data or test data the DPO approves, and no operational use (C-06 section 2.2). It is not the production deployment, which follows the DS Clearance Certificate (E-01) | 4 | A VM provided by ITD: a separate VM or, if ITD agrees, the production VM before go-live, with the UAT accounts and data removed before go-live (C-06 section 2.2) | Deployment record; all services healthy; restore test | ITSA&G | P4 |
| PI-8 | Other PRD items | — | As in the PRD | As PI-1 | PO | — |

Table: Product increments

A platform dropped or deferred under A-01 clause T-3.5 leaves the matrix, and its share is handled as that clause
provides.

# 7. Payment rules

1. No payment is made without accepted deliverables (checklist Section 1, rule 5).
2. Final payment is released only on the signed DS Clearance Certificate and the accepted handover (checklist E-06).
3. A payment milestone falls due when every deliverable listed for it is accepted.
4. BeeSoft invoices through the Desk Officer, with the acceptance evidence. For the final payment, the Desk Officer
   confirms the signed certificate and the handover acceptance before routing the invoice to Finance.
5. The shares in section 4 total 100%.

# 8. Agreement

The Desk Officer files the signed matrix with the contract.

| Party | Name and designation | Signature | Date |
|---|---|---|---|
| Product Owner | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD | | |
| Procurement Department | | | |
| For BeeSoft (Contractor) | | | |
| Filed by the Desk Officer | Dr. Adamu Sani, ITD | | |

Table: Signatures

# 9. Inputs needed from NITDA

- Procurement, with BeeSoft (to agree): every payment share in sections 4 and 6, totalling 100%.
- Procurement, with BeeSoft (to agree): the retention percentage, if Procurement requires one.
- Procurement: the signatory's name and designation (section 8).
