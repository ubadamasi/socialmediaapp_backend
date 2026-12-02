---
ref: E-03
title: Hypercare Plan and Weekly Status Template
item: "Hypercare and defect fixing under the warranty terms"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Daily check and weekly status cover the BeeSoft Social API (errors, the production client's use against its limits and quotas, outages of the service and of the providers behind it, alias changes); response targets from A-08; open values stated by owner instead of placeholders; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# Purpose and scope

Checklist item E-03 (DSGF ref Ph3 E): after go-live, BeeSoft provides hypercare support and a weekly status, and fixes
defects under the warranty terms. The Desk Officer logs incidents and escalates against the SLA.

This plan covers the hypercare period in production (NITDA's infrastructure in Nigeria). It uses the priorities and
targets of D-12 Operational Readiness Pack and the support model of A-08 Post-Deployment Support Model, Service Levels
and Warranty; where they differ, the signed support terms govern.

| E-03 element (checklist) | Section |
|:-----------------------------------------------|:----------------------------------------------|
| Hypercare support | Hypercare period; Coverage; Team; Daily checks |
| Weekly status | Weekly status template |
| Defect fixing under the warranty terms | Defect fixing under warranty |
| Desk Officer: log incidents; escalate against the SLA | Triage and escalation |
| Supporting: end of hypercare | Exit criteria; Hypercare exit report (template) |

# Hypercare period

- **Proposed: 4 weeks from go-live**; the start and end dates are set at go-live (E-01).
- Extended by 2 weeks at a time (proposed) if the exit criteria are not met, as the Product Owner decides.
- After hypercare, normal support under A-08 continues.

# Coverage

| What | Proposed hours | How |
|:----------------------------------|:------------------------------------------|:------------------------------------------|
| Support desk | Monday to Friday, 08:00-18:00 WAT | ahmadabbati@beesoft.com.ng, +2347031015096; on site at NITDA on days agreed with the Product Owner |
| P1 incidents | 24 hours a day, 7 days a week | On-call phone +2347031015096 |
| Daily stand-up with NITDA ITD | Working days for the whole hypercare period (proposed), 09:30 WAT (proposed), 15 minutes | Room or meeting link set by NITDA ITD |
| Weekly status meeting | Day and time agreed with the Product Owner | Product Owner, Desk Officer, NITDA ITD, BeeSoft |

# Team

Names not given below are confirmed at go-live.

| Role | Organisation | Name |
|:----------------------------------------|:----------|:------------------|
| Hypercare lead (single point of contact) | BeeSoft | |
| Engineers on the rota | BeeSoft | |
| Project Manager | BeeSoft | Ahmad Abbati Bako |
| Platform administrator | NITDA | |
| Infrastructure on-duty officer | NITDA ITD | |
| Analyst lead (user feedback) | NITDA | |
| Desk Officer | NITDA ITD | Dr. Adamu Sani |
| Product Owner | NITDA ITD | Engr. Usman Badamasi |

# Daily checks

Done by BeeSoft every working day, with NITDA's administrator watching, so that NITDA can take them over (D-10
Knowledge-Transfer Plan). Results go in the daily log.

| Time (WAT) | Check | How |
|:----------|:------------------------------------------------------------|:----------------------------------------------|
| 08:30 | Service health over the last 24 hours | Uptime probe history; `bash dc.sh ps` (all seven services healthy) |
| 08:30 | Last night's backup (02:30 WAT) exists, is encrypted (`.dump.age`) and reached NITDA's storage | `ls -lt /opt/sentinel/backups`; storage listing |
| 09:00 | Flows: failed or stuck flows; step errors; schedules that should have run | Flows, Sessions and Schedules pages |
| 09:00 | Alerts: new alerts reviewed by analysts; alert emails sent | Alerts page; worker log |
| 09:00 | BeeSoft Social API: errors at the news, social and AI steps; the production client's use against its rate limits and daily quotas | Session step errors; the status entry `beesoft_social_api` (`/api/v1/system/status/`); BeeSoft, from the service's metadata logs |
| 09:30 | Audit trail: failed and refused sign-ins, two-step resets, user and role changes, exports (daily in hypercare, weekly afterwards) | Audit Log page |
| 10:00 | New tickets triaged; user feedback | Ticket log |
| 16:30 | Day summary: incidents, defects, actions | Daily log |

# Triage and escalation

Every issue gets a ticket: number, time, reporter, description, screenshots, priority, owner. NITDA ITD runs the first
line and sets the priority when it logs the ticket; BeeSoft runs the second and third lines (A-08). Priorities, response
and resolution targets and clock rules are those of A-08 (summarised in D-12). An outage or degradation of the
BeeSoft Social API itself is BeeSoft's and counts toward the targets; only an outage of a provider behind it may be
excluded (proposed in A-08, section 4.5).

| Priority | Meaning (short) | Response (proposed in A-08) | Resolution |
|:----------|:------------------------------------------------------------|:----------------|:----------------|
| P1 | Platform down or unusable for all; security incident or breach; data lost or corrupted | 30 minutes | 4 hours |
| P2 | A major function failing or badly degraded, with no acceptable workaround | 2 hours | 24 hours |
| P3 | A function failing for some users or cases with a workaround, or a cosmetic issue | 1 working day | 5 working days |

| Priority | At once | If the target is at risk | If the target is missed |
|:----------|:----------------------------------------|:----------------------------------------|:----------------------------------|
| P1 | BeeSoft's Technical Lead (the hypercare lead) and NITDA ITD's on-duty officer; Product Owner told | At 2 hours: BeeSoft Project Manager and Product Owner | At 4 hours: BeeSoft's director and the Desk Officer |
| P2 | Hypercare lead | Same day: Project Manager and Product Owner | Desk Officer, at the weekly meeting or sooner |
| P3 | Ticket owner | Weekly status | Weekly status |

On NITDA's side, escalation follows the checklist: Desk Officer, then the Product Owner, then the Director, ITD. The
Desk Officer logs incidents and escalates against the SLA from the ticket log, which BeeSoft shares in a location NITDA
ITD names.

Security and supply-chain incidents are also notified to NITDA within 24 hours (D-12, *Incident management*).

# Defect fixing under warranty

- **What is a defect.** Behaviour that differs from the accepted requirements (A-04 PRD; B-06 Software Requirements
  Specification) or from what UAT accepted (C-06 User Acceptance Test Plan and Scripts; D-04). A new or changed requirement is a change request
  (E-05 Change and Release Management, Annual VAPT Re-test and SBOM Refresh; C-02 Change Log).
- **Warranty terms**: period 12 months (proposed in A-08, section 5); exclusions and cost are in A-08. Warranty
  defects are fixed at no charge to NITDA.
- **Path of a fix**: reproduce it; fix it with a test that would have caught it; run the release checklist (E-05:
  tests, scans, SBOM); release through E-05; smoke tests; deployment record (E-01 Go-Live Plan and Deployment Record);
  close the ticket with the reporter.
- **Emergency route** (A-08, section 4.6; E-05): only for a P1, a critical vulnerability under active attack, or a
  provider model shutdown that stops AI analysis. The Product Owner or a named delegate approves before the
  deployment, the Desk Officer is told within 24 hours, and the written change request follows within 2 working days.
  A P2 is resolved within its target by a workaround or a standard change where possible; the permanent fix follows
  as a normal change.
- **Permanent fixes.** When a P1 or P2 is closed with a workaround, the permanent fix is planned in the next release
  (proposed: within 10 working days).

# Exit criteria

Hypercare ends when the Product Owner signs the hypercare exit report (template below; the trigger for payment P7 in
B-08), confirming that:

1. no P1 or P2 is open, and the open P3s have an agreed plan;
2. availability was on target (99.5%, A-08 definition) for a stable period of 2 consecutive weeks (proposed), with no
   P1 in that time;
3. backups ran every night and a restore test passed in production;
4. the knowledge-transfer follow-up is done and NITDA's administrators run the daily checks themselves (D-10);
5. a handover note to normal support (A-08) is agreed.

# Weekly status template

Sent weekly by the hypercare lead to the Product Owner and the Desk Officer, on a day agreed with the Product Owner.

**1. Header**: week number of hypercare; dates covered; prepared by; version.

**2. Summary**: overall status (green, amber or red) with one line each for availability, incidents, defects, security
and data protection, and the BeeSoft Social API.

**3. Availability**

| Week | Availability (%) | Minutes unavailable | Excluded minutes and why | Causes |
|:--------|:-------------|:--------------------|:----------------------------|:----------|
| | | | | |

**4. Incidents**

| Ticket | Priority | Opened | Restored | Target met? | Cause | Status |
|:--------|:---------|:--------|:--------|:------------|:----------|:--------|
| | | | | | | |

**5. Defects**: opened, closed and open this week by priority; the open P1 and P2 listed with their plan.

**6. Changes and releases**

| Date | Version | Change references | Kind (standard, normal or emergency) | Result |
|:--------|:---------|:---------------------|:----------|:---------|
| | | | | |

**7. Operations**: backups (nights with a backup / 7); restore test (date, result); retention purges ran; audit chain
verified (date, result); database size; disk use; capacity notes.

**8. Use of the platform**: active users (distinct users who signed in); flows run, completed and failed; posts and
articles collected by platform; reports generated; alerts raised and their review (acknowledged, resolved,
dismissed).

**9. Security and data protection**: security events; failed and refused sign-ins; two-step resets; data-subject
requests handled (`erase_author`); incidents notified and to whom.

**10. BeeSoft Social API and the providers behind it**: outages of the service and of the providers behind it (C-08,
P1 to P4), with any exclusion claimed; the production client's use against its rate limits and daily quotas; notices
(for example model deprecations) and any change of model alias.

**11. Risks, issues and decisions needed from NITDA**

| Item | Owner | Due | Status |
|:------------------------------------------|:----------|:--------|:--------|
| | | | |

**12. Next week**: planned work, releases and checks.

# Hypercare exit report (template)

Prepared by the hypercare lead when the exit criteria are met, and signed by the Product Owner.

**1. Period**: go-live date; hypercare start and end dates; extensions (none, or their number and reasons).

**2. Incidents by priority against the SLA**

| Priority | Opened | Resolved within target | Resolved late | Open at exit |
|:----------|:---------|:---------------------|:--------------|:-------------|
| P1 | | | | |
| P2 | | | | |
| P3 | | | | |

Availability over the period (target 99.5%, A-08 definition): entered in the report.

**3. Open defects**

| Ticket | Priority | Description | Agreed plan and date |
|:--------|:---------|:------------------------------------------|:--------------------|
| | | | |

**4. Exit criteria**

| # | Criterion | Met? (yes or no) | Evidence |
|:--|:------------------------------------------------------------|:--------|:----------------------|
| 1 | No P1 or P2 open; an agreed plan for each open P3 | | Ticket log |
| 2 | Availability on target for the stable period, with no P1 in that time | | Uptime probe history |
| 3 | Backups every night; a restore test passed in production | | `restore-tests.log`; storage listing |
| 4 | Knowledge-transfer follow-up done; NITDA's administrators run the daily checks (D-10) | | Daily log |
| 5 | Handover note to normal support agreed | | Handover note |

**5. Handover to support**: the date normal support under A-08 starts; the open tickets and defects transferred; the
handover note's reference.

**6. Sign-off**

| Role | Name | Signature | Date |
|:----------------------------------------|:----------------------|:----------|:--------|
| Prepared by (hypercare lead, BeeSoft) | | | |
| Accepted by (Product Owner) | Engr. Usman Badamasi | | |

# Inputs needed

- At go-live: the hypercare start and end dates (E-01).
- Product Owner: the on-site days; the day and time of the weekly meeting and the day of the status report; any
  extension (2 weeks at a time, proposed).
- NITDA ITD: the room or meeting link for the stand-up; the location of the shared ticket log; the names of the
  platform administrator, the infrastructure on-duty officer and the analyst lead.
- BeeSoft: the names of the hypercare lead and the engineers on the rota; BeeSoft's director for P1 escalation.
- Agreement of the proposals: the response targets of A-08 (30 minutes, 2 hours, 1 working day); the stable period
  (2 consecutive weeks), the stand-up time (09:30 WAT) and the time for permanent fixes (10 working days).
- The entries of each weekly report and of the exit report, made when they are prepared.
