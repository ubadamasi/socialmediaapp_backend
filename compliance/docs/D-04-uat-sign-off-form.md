---
ref: D-04
title: UAT Sign-off Form
item: Signed UAT sign-off from the Product Owner / requesting department
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# 1. Purpose and scope

This is the form on which the Product Owner, for the requesting department, records the acceptance of the platform
after user acceptance testing (UAT). It is submitted now, blank, so that its wording can be agreed before UAT. It is
completed and signed at the end of UAT, which A-02 plans for Month 5 (milestone M7), with the UAT report and the
defect log attached (C-06).

Signing this form is user acceptance only. It is not the DS Clearance Certificate and does not authorise deployment:
deployment needs the Phase 3 Clearance (D-13) and Deployment Approval (E-01).

| Element of checklist item D-04 | Where |
|:---|:---|
| Signed UAT sign-off from the Product Owner / requesting department | Sections 8 and 9 |
| Contractor provides the UAT report and defect log | Section 10 (attachments); C-06 section 10 (report template) |
| Desk Officer obtains and files the signed sign-off | Section 9 (witness); section 11 (filing) |

Table: Checklist item D-04 and where this form answers it

# 2. How to complete the form

1. BeeSoft fills in sections 3 to 7 from the UAT report and the defect log, and attaches them.
2. The Product Owner reviews the report and the open defects with the Desk Officer, and agrees the acceptance
   conditions with BeeSoft.
3. The Product Owner ticks one statement in section 8 and signs section 9. The Desk Officer signs as witness;
   BeeSoft's representative signs for the Contractor.
4. The Desk Officer files the signed form (section 11).

Blank cells are filled in by hand or in the Word version before signature.

# 3. System and release

| Item | Entry |
|:---|:----------|
| System | NITDA Social Media Trends Analytics Platform (NITDA-SMTAP), Phase II; code name Project Sentinel |
| Engagement reference | NITDA/ITD/DSGF-ENG/NSMTAP/2026 |
| Contractor | BeeSoft |
| Release accepted (deployment bundle) | |
| Back-end commit | |
| Web console commit | |
| SBOMs of the release (folder) | |
| UAT report (C-06) version and date | |

Table: System and release

# 4. Environment

| Item | Entry |
|:---|:----------|
| Environment | UAT environment on NITDA's infrastructure in Nigeria, built with the production deployment kit and settings |
| Hostname | |
| Deployed on (date) | |
| AI model | |
| Enrichment (author profiling) | Off |
| Retention period of collected data | |
| Test data | Live collection with the DPO's approval / synthetic data (delete as appropriate) |
| Differences from production | |

Table: Environment

UAT on BeeSoft's staging server does not count for this sign-off (C-06 section 2.2).

# 5. UAT period and participants

| Item | Entry |
|:---|:----------|
| UAT period | From: To: |
| Cycles | Cycle 1: Cycle 2: |
| Business users who tested (number, by role) | Viewer: Analyst: Operator: Administrator: |
| NITDA DPO witness for the data-protection scripts (UAT-39, UAT-40) | |

Table: UAT period and participants

The names of the testers are in the UAT report (C-06 section 10.2).

# 6. Results

| Item | Number |
|:---|:---|
| Scripts in the plan | 40 |
| Scripts run | |
| Passed | |
| Failed | |
| Blocked or not run (reasons in the UAT report, section 10.5) | |
| Defects raised | |
| Defects fixed and re-tested | |

Table: Results

# 7. Open defects and acceptance conditions

Severities as in C-06 section 6.1. The exit criteria (C-06 section 5) allow no open Severity 1 defect, and a Severity
2 defect only with the Product Owner's written acceptance, a workaround and a fix date before go-live.

| Severity | Open at sign-off |
|:---|:---|
| 1, Critical | (must be 0) |
| 2, Major | |
| 3, Minor | |

Table: Open defects by severity

| Defect ID | Severity | Summary | Workaround | Fix by (date) | Acceptance condition |
|:---|:---|:----------|:----------|:---|:----------|
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

Table: Open defects accepted with conditions

Other conditions of acceptance (for example a re-test after a fix, or a document to be updated):

1.
2.

# 8. Statement of acceptance

The Product Owner ticks one statement:

- ☐ **Accepted.** The release identified in section 3 was tested by NITDA's business users in the environment
  identified in section 4, as recorded in the attached UAT report. It meets the acceptance criteria of the Product
  Requirements Document (A-04) as tested, and it is accepted.
- ☐ **Accepted with conditions.** As above, and it is accepted subject to the open defects and conditions in
  section 7, which BeeSoft closes by the dates shown.
- ☐ **Not accepted.** The release does not meet the acceptance criteria, for the reasons below. A further UAT cycle is
  required after the fixes.

Reasons (if not accepted):

The Product Owner's acceptance confirms the results of user acceptance testing for checklist items C-06 and D-04. It
does not replace the ITSA&G verification of the Phase 3 Clearance pack, the DS Clearance Certificate (D-13) or
Deployment Approval (E-01), and it does not waive any defect not listed in section 7.

# 9. Signatures

| Role | Name and designation | Signature | Date |
|:---|:---|:---|:---|
| Product Owner, for the requesting department | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD | | |
| NITDA Desk Officer (witness) | Dr. Adamu Sani, Information Technology Department | | |
| Contractor (BeeSoft) | [name and designation of BeeSoft's signatory] | | |

Table: Signatures

# 10. Attachments

1. UAT report (C-06 section 10), signed.
2. Defect log, with the status of every defect at sign-off.
3. Executed UAT scripts, signed by the testers.
4. Release record: the deployment bundle name and commits, and the SBOM folder.
5. Result of the audit-chain check at the end of UAT (C-06 UAT-34).

# 11. Filing

The Desk Officer files the signed form and its attachments in the project folder, records the date in the checklist
tracker against D-04 and C-06, and includes them in the Phase 3 Clearance pack. BeeSoft keeps a copy in
`compliance/evidence/` and records the sign-off in the next monthly progress report (C-01).

# 12. Inputs needed

- [name and designation of BeeSoft's signatory] (section 9).
- All blank fields in sections 3 to 9, filled in at the end of UAT from the UAT report and the defect log.
