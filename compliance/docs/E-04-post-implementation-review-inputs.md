---
ref: E-04
title: Post-Implementation Review Inputs
item: "Post-implementation review within 90 days of go-live"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# Purpose and scope

Checklist item E-04 (DSGF 8): a post-implementation review (PIR) within 90 days of go-live. BeeSoft provides the
performance data and the lessons learnt; the Desk Officer convenes the review with the Product Owner and files the
report.

This document says which data BeeSoft collects from the day of go-live, where each comes from, and the template in
which BeeSoft hands the inputs over. BeeSoft proposes to deliver the inputs by **day [75] after go-live**, so that the
review can meet before day 90. The data concerns production (NITDA's infrastructure in Nigeria) only.

| E-04 element (checklist) | Section |
|:--------------------------------------------|:------------------------------------------|
| Performance data | Data collected from day one; How the data is collected |
| Lessons learnt | Lessons learnt |
| Within 90 days of go-live | Timeline |
| Desk Officer: convene the review; file the report | PIR input template (the basis for the report) |

# Data collected from day one

Every measure is an aggregate. No post text, no author identity and no user's personal details go into the PIR inputs.

| # | Measure | Definition | Source | Frequency | Target or reference |
|:--|:-------------------|:------------------------------------------------|:----------------------------|:----------|:--------------------|
| 1 | Availability | Monthly availability as defined in D-12 Operational Readiness Pack | External uptime probe | Weekly; monthly | 99.5% |
| 2 | Incidents by priority against the SLA | Number per priority; time to restore; target met or not | Ticket log (E-03 Hypercare Plan and Weekly Status Template; A-08 Post-Deployment Support Model, Service Levels and Warranty) | Weekly | P1 4 hours; P2 24 hours; P3 5 working days |
| 3 | Response times | Median and 95th percentile of API response times, by group of endpoints | The API's access log (duration of each request, in milliseconds). Docker keeps only 20 MB × 10 files of log per container, so BeeSoft extracts them weekly, or they are forwarded to NITDA's log platform (D-12). | Weekly | D-03 Performance and Load Test Report; B-06 Software Requirements Specification |
| 4 | Flow success rate | Completed flows ÷ flows started, by flow type (autonomous, directed) and by trigger (manual, scheduled); the most frequent step errors | Flow executions (Flows page; database) | Weekly | [target in B-06] |
| 5 | Volumes ingested | Posts per day by platform (X, Instagram); news articles per day; sessions run | Database counts (`social_posts`, `news_articles`, `listening_sessions`) | Weekly | Planning figures in B-06 |
| 6 | AI drift | Agreement, change in accuracy, and population stability (PSI) against the go-live baseline, on the fixed evaluation sets | `python manage.py evaluate_ai --baseline <go-live results.json>`, on a test stack | Day [30] and day [75] | Proposed targets in the evaluation harness, to be agreed in B-06: agreement ≥ 0.85; accuracy drop ≤ 0.05; PSI ≤ 0.10 |
| 7 | User adoption | Distinct users signing in per week, by role; flows started and reports generated per role | Audit trail (successful sign-ins; kept 400 days); database | Weekly | [target in A-07] |
| 8 | Alert outcomes from human review | Alerts raised by flag type and severity; share acknowledged, resolved and dismissed; time to first review. A high dismissed share points to false positives. | Alerts (status and review times) | Weekly | [target, if any] |
| 9 | Provider costs | Spend per provider per month against budget | Provider dashboards (NITDA's accounts) | Monthly | BOQ (A-06) |
| 10 | Data protection | Data-subject requests received and handled; retention purges run; DPIA actions done | Audit trail (`data.erase_author`, `data.retention_purge`); DPO | Monthly | D-06 DPIA |
| 11 | Security | Findings from scans and the VAPT, opened and closed; security incidents; audit-chain checks | C-03 runs; ticket log; monthly service report | Monthly | No open critical or high findings |
| 12 | Backups | Nights with a backup; restore tests passed; restore time | Backup listing; `restore-tests.log` | Monthly | Every night; monthly test |
| 13 | Changes | Releases, change requests, rollbacks, emergency changes | C-02 Change Log; deployment records (E-01) | Monthly | — |
| 14 | Support and training | Tickets by type (defect, request, "how do I"); training attendance | Ticket log; D-11 User Manual and Training | Monthly | — |
| 15 | Benefits | The KPIs, baselines and targets agreed for the project, mapped to NDEPS and SRAP | A-07 | At day [75] | A-07 |

# How the data is collected

- **Console**: the Flows, Sessions, Alerts, Reports and Audit Log pages (filters and CSV export).
- **Read-only database counts**, run by BeeSoft or NITDA's administrator on the server (`bash dc.sh manage shell` or
  `bash dc.sh exec db psql`), saved as weekly figures. No row-level personal data is extracted.
- **Access-log extract**: weekly, durations only (no addresses kept in the PIR figures).
- **Uptime probe and provider dashboards**: monthly exports.
- **AI drift runs**: on a test stack with the synthetic evaluation sets; results in
  `compliance/evidence/ai-eval/<date>_<model>_<run>/`.

The weekly figures are kept in [NITDA folder] and feed the weekly hypercare status (E-03) and the monthly service
report (D-12).

# Lessons learnt

Collected as the work goes, not only at the end:

- notes from the daily stand-ups and weekly meetings in hypercare (E-03);
- a short user survey at day [60]: ease of use, usefulness of flows, reports and alerts, trust in the AI results,
  training, support [survey questions];
- a retrospective with NITDA ITD and the Product Owner at day [70]: what worked, what did not, what to change.

# Timeline

| Day after go-live | Step | Who |
|:----------|:--------------------------------------------------------|:------------------|
| 0 | Data collection starts (all measures) | BeeSoft |
| 30 | First AI drift run; first monthly figures | BeeSoft |
| 60 | User survey | BeeSoft; Product Owner |
| 70 | Retrospective | BeeSoft; NITDA ITD; Product Owner |
| 75 | Second AI drift run; PIR inputs delivered to the Desk Officer | BeeSoft |
| By 90 | Review held; report filed | Desk Officer; Product Owner |

# PIR input template

1. **Identification**: system; versions in production during the period; go-live date; period covered; prepared by;
   date.
2. **Summary**: the main results and recommendations in half a page.
3. **Objectives and benefits**: each KPI from A-07 with its baseline, target and result; mapping to NDEPS and SRAP.
4. **Service performance**: availability; incidents against the SLA; response times; capacity and growth.
5. **Functional performance**: flow success rates and common step errors; volumes; reports; alerts and the outcomes of
   their human review.
6. **AI performance**: drift runs; fairness checks repeated (B-05 AI Governance); model or prompt changes made;
   analysts' feedback on the AI results.
7. **Security and data protection**: scans and VAPT findings; incidents; audit-chain checks; data-subject requests;
   retention; DPIA actions.
8. **Support, hypercare and training**: tickets by type and priority; training and knowledge transfer (D-10
   Knowledge-Transfer Plan, D-11).
9. **Costs**: provider spend against the BOQ; support effort.
10. **Changes since go-live**: from C-02 and the deployment records.
11. **Lessons learnt**: what worked; what did not; recommendations, each with an owner.
12. **Open risks and issues.**
13. **Recommendations for the next phase**: for example, the social platforms awaiting access (B-04) and Deep Trace,
    a Phase II capability whose console page is today a preview with static sample data, subject to the DPIA (D-06).
14. **Annex**: data tables and their sources.

# Inputs needed

- Day for delivering the inputs [75] and days for the AI drift runs [30] and [75], the survey [60] and the
  retrospective [70] (proposed).
- Targets from B-06 (flow success) and A-07 (adoption, benefits) [target in B-06], [target in A-07]; alert-review
  target [target, if any].
- Location for the weekly figures [NITDA folder].
- [survey questions] approved by the Product Owner.
