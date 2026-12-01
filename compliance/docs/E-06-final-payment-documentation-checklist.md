---
ref: E-06
title: Final Payment Documentation Checklist
item: "Final payment released only on the signed DS Clearance Certificate and accepted handover"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# Purpose and scope

Checklist item E-06 (Ph3 payment rule): the final payment is released only on the signed DS Clearance Certificate and
an accepted handover. BeeSoft submits its invoice with both; the Desk Officer confirms both before routing the invoice
to Finance (checklist Section 1, rule 5: no payment without accepted deliverables, and the final payment only on the
signed certificate).

This checklist lists what BeeSoft attaches to the final invoice. Items 1 and 2 are the conditions the checklist names.
The others give Finance the acceptance trail; the contract's payment clause [clause] prevails where it asks for more or
less.

| E-06 element (checklist) | Section |
|:----------------------------------------------------|:------------------------------|
| Invoice with the signed DS Clearance Certificate | Checklist, item 1 |
| Invoice with the accepted handover | Checklist, item 2; Handover acceptance form |
| Desk Officer: confirm both documents before Finance | Checklist, items 1-2; Submission |

# Checklist

| # | Document | From | Attached |
|:--|:------------------------------------------------------------------------|:------------------------|:--------|
| 1 | **Signed DS Clearance Certificate** (copy) | Director, ITD (D-13 Phase 3 Clearance Pack Index and Cover Letter) | [ ] |
| 2 | **Accepted handover**: the handover acceptance form below, each item accepted by its accepting party and the whole signed by the Product Owner [handover certificate reference] | Product Owner | [ ] |
| 3 | Signed UAT sign-off and the UAT report (D-04) | Product Owner | [ ] |
| 4 | Deposit confirmation: source code, models, pipelines and build scripts in the NITDA repository, with a clean build verified with ITSA&G (D-08 Source Code and Asset Deposit Plan) | Desk Officer, ITSA&G | [ ] |
| 5 | Final SBOM accepted by ITD (D-09 Final SBOM) | ITSA&G | [ ] |
| 6 | VAPT re-test report showing every critical and high finding closed (D-02 VAPT Scope and Readiness Statement) | Testing organisation; Desk Officer | [ ] |
| 7 | Knowledge-transfer attendance record and sign-off (D-10 Knowledge-Transfer Plan) | ITD, ITSA&G | [ ] |
| 8 | Final manuals and training attendance report (D-11 User Manual and Training) | Product Owner | [ ] |
| 9 | Deployment Approval (Go-Live Gate) and the go-live deployment record (E-01 Go-Live Plan and Deployment Record) | ITD; BeeSoft | [ ] |
| 10 | Registry details provided, and the registry entry if ITD has confirmed it (E-02 Central Software Registry Details) | BeeSoft; Desk Officer | [ ] |
| 11 | Hypercare exit report signed by the Product Owner (E-03 Hypercare Plan and Weekly Status Template) | Product Owner | [ ] |
| 12 | Acceptance certificates of the earlier milestones, against the deliverables and payment matrix (B-08) | Product Owner; Procurement | [ ] |
| 13 | Exit and close-out checklist, if the contract ties the final payment to close-out (E-07 Exit and Close-out Checklist) | BeeSoft; Desk Officer | [ ] |
| 14 | The invoice: contract number [contract no.], milestone, amount [amount per contract], tax details [tax details], bank details [bank details] | BeeSoft | [ ] |

# Handover acceptance form

The handover is the package B-08 defines (section 2). Each item is accepted by the party B-08 names for it (section
5); the Product Owner then accepts the handover as a whole.

| Ref | Deliverable | Accepting party (B-08) | Version | Decision (accepted / accepted with comments / rejected) | Signature and date |
|:------|:------------------------------------------------|:--------------|:--------|:--------------------|:------------------|
| D-07 | Technical documentation: architecture, API specification, data flows, deployment manual, runbooks | ITSA&G | [ ] | [ ] | [ ] |
| D-08 | Source code, models and prompts, pipelines, build scripts and credentials in a NITDA repository, with a clean test build | ITSA&G | [ ] | [ ] | [ ] |
| D-10 | Knowledge-transfer sessions: attendance record and competence sign-off | ITSA&G | [ ] | [ ] | [ ] |
| D-11 | Final user manual, administrator guide and user training | Product Owner | [ ] | [ ] | [ ] |
| D-12 | Operational readiness pack | ITSA&G | [ ] | [ ] | [ ] |
| E-03 | Hypercare exit report | Product Owner | [ ] | [ ] | [ ] |

Handover accepted as a whole by the Product Owner: name [name]; signature [ ]; date [ ]; reference [handover
certificate reference].

# Submission

- Invoice and attachments go to the Desk Officer only, in editable form and in PDF (signed items as PDF scans), each
  named by the checklist's rule (`NITDA-ITD-DSGF-ENG-NSMTAP-2026_<Ref>_v<version>`), with a covering letter listing
  them.
- BeeSoft does not invoice the final payment before items 1 and 2 exist.

# Inputs needed

- The contract's payment [clause].
- [handover certificate reference].
- [contract no.], [amount per contract], [tax details], [bank details].
