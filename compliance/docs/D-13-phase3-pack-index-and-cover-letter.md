---
ref: D-13
title: Phase 3 Clearance Pack Index and Cover Letter
item: "Phase 3 decision: ITD verification, Clearance form, DS Clearance Certificate (decision within 10 working days of a complete pack)"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Index at issue 1.1 (versions, file names and evidence paths as built; notice N-01 added); cover letter names the BeeSoft Social API, notice N-01 and NITDA's open decisions for it; open values stated by owner instead of placeholders; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# Purpose and scope

Checklist item D-13 (DSGF ref Ph3): ITD verifies the Phase 3 pack, completes the Clearance form and decides on the DS
Clearance Certificate within 10 working days of a complete pack. BeeSoft answers ITD's queries within 2 working days;
the Desk Officer tracks the time limit, relays the decision and files the signed certificate.

This document holds BeeSoft's cover letter for the Phase 3 Clearance pack, the index of every checklist item with its
document, file names, evidence and status, and the way BeeSoft handles ITD's queries. It is completed with the final
dates and versions when the pack is submitted.

The DS Clearance Certificate and the Clearance form are named in the checklist; the DSGF text that defines them is not
public. NITDA's public instruments contain comparable steps: the "approval and clearance certificate" for IT projects
(Guidelines for Clearance of IT Projects 2026, s.8.2) and software certification by a licensed testing organisation
before operational use (Software Testing Guideline, s.12 and s.18). This document uses the checklist's terms.

| D-13 element (checklist) | Section |
|:--------------------------------------------------|:------------------------------------------|
| Phase 3 pack submitted for ITD verification and decision | Cover letter; Pack index |
| Contractor: respond to queries within 2 working days | Cover letter; Handling of ITD queries |
| Desk Officer: track the SLA; relay the decision; file the certificate | Handling of ITD queries; Pack index (status) |

# Cover letter

The letter is dated and sent on BeeSoft's letterhead when the pack is submitted.

Dr. Adamu Sani\
NITDA Desk Officer\
Information Technology Department\
National Information Technology Development Agency

Dear Dr. Sani,

**Phase 3 Clearance pack: NITDA Social Media Trends Analytics Platform (AI) Development, Phase II
(NITDA/ITD/DSGF-ENG/NSMTAP/2026)**

1. BeeSoft submits the Phase 3 Clearance pack for the platform, for your completeness check, for routing to the
   ITSA&G reviewers, and for the opening of the Phase 3 request (checklist items D-01 and D-13).

2. The pack index below lists every checklist item with its document, file names and evidence. Each document is
   provided in Word and PDF, named with the engagement reference, the item Ref and the version, as Section 1 of the
   checklist requires. Evidence files are in the repositories and folders the index names; BeeSoft will give the
   reviewers access to them on request, in the way the Desk Officer chooses.

3. The pack opens with D-01, the as-built statement and the conditions-closure table, which links each Phase 2
   condition to its evidence, and BeeSoft's confirmation of no unauthorised scope change against C-02 Change Log.

4. The items that are not yet complete are marked Open or In progress in the index; BeeSoft gives their expected dates
   with the submission. For example: the VAPT and re-test reports (D-02); the signed UAT sign-off (D-04); the
   knowledge-transfer sessions (D-10); the DPO's classification and DPIA decision (A-09, D-06); ITD's hosting decision
   (B-02); the platform confirmations (B-04); and NITDA's decisions for the BeeSoft Social API before production: the
   NITDA–BeeSoft processor agreement (Procurement and Legal), the DPO's decision on production data in transit through
   Finland, and ITD's outbound rule from the production VM to the service (C-08, D-06, B-02). We understand that the
   10-working-day decision period starts only when you confirm that the pack is complete, and that incomplete
   submissions are returned.

5. BeeSoft will answer every query from ITD within 2 working days of receiving it, through you. Our contact for
   queries is Ahmad Abbati Bako, Project Manager, +2347031015096, ahmadabbati@beesoft.com.ng.

6. BeeSoft will not deploy the platform for operational use before the DS Clearance Certificate is signed and ITD has
   signed the Deployment Approval (Go-Live Gate) (E-01 Go-Live Plan and Deployment Record).

7. Sub-contractors and fourth-party providers are disclosed in C-08 Sub-contractor and Fourth-Party Provider
   Disclosure. The platform reaches news, social data and AI analysis through the BeeSoft Social API, BeeSoft's
   integration service, which BeeSoft operates as NITDA's processor; the providers behind it are BeeSoft's
   sub-processors (C-08, P0 to P4; C-02 CL-42 to CL-50). The advance notice of this change is notice N-01 (C-08
   §6.1), listed at the end of the index. Security and supply-chain incidents are notified to NITDA within 24 hours
   (D-12 Operational Readiness Pack).

Yours sincerely,

Ahmad Abbati Bako\
Project Manager, BeeSoft\
+2347031015096, ahmadabbati@beesoft.com.ng

Enclosures: the documents listed in the pack index.

\newpage

# Pack index

File names follow the checklist's rule: `NITDA-ITD-DSGF-ENG-NSMTAP-2026_<Ref>_v<version>`, in Word (`.docx`) and PDF
(`.pdf`). This is issue 1.1 of the pack (2 December 2026), which supersedes issue 1.0 (22 November 2026): the
documents changed for the move to the BeeSoft Social API (C-02 CL-42 to CL-50) are at version 1.1; C-01, B-08, D-04,
D-11 and E-06 needed no change and stay at version 1.0. Evidence paths are in the backend repository unless stated;
`compliance/evidence/` holds test, scan, AI-evaluation, load-test and verification results by date, and release SBOMs.

Status as at 2 December 2026, using the checklist's words: **Open** (not started or not submitted) and **In
progress** (submitted or partly done). Only the Desk Officer, with the ITSA&G reviewer, marks an item Verified. Items
of Stage E are marked Open: their plans and templates are submitted with this pack for information, and the actions
they cover come after clearance.

| Ref | Document | File name (`.docx` and `.pdf`) | Evidence | Status |
|:-----|:--------------------------|:----------------------------------------|:------------------------|:--------|
| A-01 | ToR Clarification and Proposed Contract Addendum | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-01_v1.1` | — | In progress |
| A-02 | Inception Report | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-02_v1.1` | — | In progress |
| A-03 | Project Charter: Contractor Inputs | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-03_v1.1` | — | In progress |
| A-04 | Product Requirements Document | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-04_v1.1` | — | In progress |
| A-05 | Phase I Assets Inventory and Gap Assessment | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-05_v1.1` | Backend and console repositories | In progress |
| A-06 | Itemised Bill of Quantities and Assumptions | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-06_v1.1` | — | In progress |
| A-07 | Cost-Benefit Analysis Inputs and KPI Framework | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-07_v1.1` | — | In progress |
| A-08 | Post-Deployment Support Model, Service Levels and Warranty | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-08_v1.1` | — | In progress |
| A-09 | Data Inventory, Classification and DPIA Screening | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_A-09_v1.1` | `listening/retention.py`; settings `DATA_RETENTION_DAYS`, `ENRICHMENT_ENABLED` | In progress |
| B-01 | High-Level and Low-Level Design | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_B-01_v1.1` | `docs/openapi.yaml` (94 paths); `deploy/compose.yaml`; `compliance/diagrams/`; `integrations/tests/contract/` (the BeeSoft Social API's contract examples) | In progress |
| B-02 | Hosting Options and Data-Residency Record | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_B-02_v1.1` | `deploy/environments/production.env` | In progress |
| B-03 | Security Design and Threat Model | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_B-03_v1.1` | `users/permissions.py`; `mfa/`; `audit/`; `common/crypto.py`; `deploy/gateway/Caddyfile` | In progress |
| B-04 | Social Platform API Access Plan | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_B-04_v1.1` | — | In progress |
| B-05 | AI Governance: Model Cards, Evaluation, Fairness, Explainability and Human Oversight | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_B-05_v1.1` | `integrations/ai/prompts.py`; `integrations/evaluation/`; `compliance/evidence/ai-eval/` (through the BeeSoft Social API: `2026-12-02_bsa-ai-1/`) | In progress |
| B-06 | Software Requirements Specification | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_B-06_v1.1` | — | In progress |
| B-07 | Ne-GIF, Enterprise Architecture and ISO/IEC 27001 Alignment | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_B-07_v1.1` | — | In progress |
| B-08 | Deliverables, Milestones, Acceptance and Payment Matrix | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_B-08_v1.0` | — | In progress |
| C-01 | Monthly Progress Report No. 1 (one report a month) | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_C-01_v1.0` | — | In progress |
| C-02 | Change Log | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_C-02_v1.1` | `compliance/evidence/verification/2026-12-02_beesoft-social-api.md` (CL-42 to CL-50) | In progress |
| C-03 | Secure Development Evidence Report | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_C-03_v1.1` | `compliance/evidence/security/2026-11-22/` and `2026-12-02/`; `compliance/tools/security-scan.sh` | In progress |
| C-04 | Software Bill of Materials Report | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_C-04_v1.1` | `compliance/evidence/releases/<version>/sbom/` | In progress |
| C-05 | Test Report: Functional, Integration, Performance and AI Evaluation | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_C-05_v1.1` | Test suite (`python manage.py test`); `compliance/evidence/ai-eval/`; `compliance/evidence/verification/` | In progress |
| C-06 | User Acceptance Test Plan and Scripts | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_C-06_v1.1` | — | In progress |
| C-07 | User Manual, Administrator Guide and Training Material (draft) | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_C-07_v1.1` | — | In progress |
| C-08 | Sub-contractor and Fourth-Party Provider Disclosure | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_C-08_v1.1` | Notice N-01 (below) | In progress |
| D-01 | As-Built Statement and Conditions-Closure Table | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-01_v1.1` | Release SBOMs; C-02 | In progress |
| D-02 | VAPT Scope and Readiness Statement; VAPT and re-test reports to follow | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-02_v1.1` | Reports from the testing organisation, to follow | In progress |
| D-03 | Performance and Load Test Report | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-03_v1.1` | `compliance/evidence/load/`; `compliance/tools/load-test.sh` | In progress |
| D-04 | UAT Sign-off Form; the signed form, UAT report and defect log to follow | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-04_v1.0` | Signed sign-off, to follow | In progress |
| D-05 | Security and Compliance Evidence | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-05_v1.1` | Screenshots (`compliance/evidence/screenshots/`); the verification records (`compliance/evidence/verification/2026-11-22_production-mode-stack.md`, `2026-12-02_beesoft-social-api.md`); the response headers (`compliance/evidence/security/2026-11-22/after-base-image-refresh/headers.txt`) | In progress |
| D-06 | Data Protection Impact Assessment (draft for the NITDA DPO) | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-06_v1.1` | — | In progress |
| D-07 | Technical Documentation: Architecture, API, Data Flows, Deployment Manual and Runbooks | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-07_v1.1` | `deploy/README.md`; `docs/openapi.yaml` | In progress |
| D-08 | Source Code and Asset Deposit Plan | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-08_v1.1` | The NITDA repository, at the deposit (D-08 §7) | In progress |
| D-09 | Final SBOM and Vulnerability Summary | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-09_v1.1` | `compliance/evidence/releases/<version>/sbom/` | In progress |
| D-10 | Knowledge-Transfer Plan and Attendance Record | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-10_v1.1` | Attendance records, to follow | In progress |
| D-11 | User Manual and Training Completion (final) | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-11_v1.0` | Training attendance report, to follow | In progress |
| D-12 | Operational Readiness Pack | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-12_v1.1` | `deploy/`; server `/opt/sentinel/state/restore-tests.log` | In progress |
| D-13 | Phase 3 Clearance Pack Index and Cover Letter | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-13_v1.1` | — | In progress |
| E-01 | Go-Live Plan and Deployment Record | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_E-01_v1.1` | Deployment records, after go-live | Open |
| E-02 | Central Software Registry Details | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_E-02_v1.1` | — | Open |
| E-03 | Hypercare Plan and Weekly Status Template | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_E-03_v1.1` | Weekly status reports, after go-live | Open |
| E-04 | Post-Implementation Review Inputs | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_E-04_v1.1` | PIR inputs, by day 75 after go-live (proposed) | Open |
| E-05 | Change and Release Management, Annual VAPT Re-test and SBOM Refresh | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_E-05_v1.1` | C-02; release SBOMs | Open |
| E-06 | Final Payment Documentation Checklist | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_E-06_v1.0` | — | Open |
| E-07 | Exit and Close-out Checklist | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_E-07_v1.1` | — | Open |
| N-01 | Notice of Change: Provider Arrangement through the BeeSoft Social API (advance notice, C-08 §6.1; C-02 CL-42 to CL-50) | `NITDA-ITD-DSGF-ENG-NSMTAP-2026_N-01_v1.0` | `compliance/notices/` (source) | Open: to be sent to the Desk Officer before implementation on staging |

# Handling of ITD queries

1. **Receipt.** Queries reach BeeSoft only through the Desk Officer. BeeSoft acknowledges each on the day it arrives
   and logs it: query number (Q-001, Q-002, and so on), date received, item Ref, question, owner.
2. **Answer within 2 working days.** BeeSoft answers through the Desk Officer within 2 working days of receipt. If a
   full answer needs longer (for example a new test run), BeeSoft answers within the 2 days with what it knows, the
   plan and the date of the full answer.
3. **Changed documents.** A document changed to answer a query is reissued with the next version number (for example
   v1.1 to v1.2), a line in its version history, and the file names of the checklist's rule.
4. **Decisions needed from NITDA.** Where a query depends on a NITDA decision (DPO, Legal, ITD infrastructure), BeeSoft
   says so in the answer and names the decision.
5. **Tracking.** The query log is shared with the Desk Officer, in a location the Desk Officer chooses, so the Desk
   Officer can track the 10-working-day decision period against it.

| No. | Received | Ref | Query (short) | Answered | Document version issued |
|:-----|:---------|:-----|:----------------------------------------|:---------|:------------------|
| | | | | | |

# Inputs needed

- BeeSoft: the date of the letter; the list of items still open at submission, with their expected dates.
- NITDA: the reviewers' access arrangement to the repositories and evidence folders; the address of the NITDA
  repository (D-08); the shared location of the query log (Desk Officer).
- Reports to follow: VAPT and re-test (D-02), signed UAT sign-off (D-04), knowledge-transfer attendance (D-10),
  training attendance (D-11); Stage E records after go-live; PIR inputs by day 75 after go-live (proposed, E-04).
- NITDA's decisions for the BeeSoft Social API before production (C-08 §9; B-02): the processor agreement
  (Procurement and Legal), the DPO's decision on production data in transit through Finland, ITD's outbound rule from
  the production VM to the service, and the Desk Officer's acknowledgement of notice N-01.
