---
ref: A-08
title: Post-Deployment Support Model, Service Levels and Warranty
item: Ownership, service levels and recurrent budget for support after deployment
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "BeeSoft operates the BeeSoft Social API and holds the provider accounts (responsibilities, tiers); an outage of the service itself counts toward the service levels, only outages of the providers behind it may be excluded; model switching by alias; service report and recurrent budget follow A-06 (data and AI services billed monthly by BeeSoft); providers referred to by C-08 ID; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document proposes how the platform is owned, supported and maintained once it is live on NITDA's infrastructure
in Nigeria: the support model, the service levels, the warranty, hypercare, maintenance, service reporting and the
recurrent budget lines (checklist A-08). The Product Owner confirms the system owner and the recurrent budget; the Desk
Officer records the confirmation. Once agreed, these terms go into the support agreement and the Operational Readiness
Pack (D-12).

It applies to the production environment only. BeeSoft's staging environment is not covered by the service levels.
The BeeSoft Social API, BeeSoft's service through which production reaches news, social data and AI, is covered: an
outage of the service itself counts toward the service levels (section 4.5).

| Element named in checklist items A-08 and D-12 | Answered in |
|---|---|
| Ownership after deployment | 2 |
| Support model | 3 |
| Service levels: 99.5% availability; P1 4 hours, P2 24 hours, P3 5 working days | 4 |
| Warranty terms | 5 |
| Hypercare (with E-03) | 6 |
| Maintenance | 7 |
| Service reporting | 8 |
| Recurrent budget for support | 9 |

Table: Checklist items and where this document answers them

# 2. Ownership after deployment

NITDA owns the system. The Product Owner is the system owner on the business side and holds the recurrent budget. ITD
runs the infrastructure and first-line operations. BeeSoft provides application support and maintenance under the
support agreement, and operates the BeeSoft Social API as NITDA's processor (C-02 CL-44).

| Area | NITDA Product Owner | NITDA ITD | NITDA DPO | BeeSoft |
|---|---|---|---|---|
| System ownership, priorities and recurrent budget | Owns | Consulted | Consulted | Informed |
| Hosting: VM(s), operating system patches, network, DNS, firewall, load balancer, TLS, backup storage | Informed | Owns | | Advises |
| First-line monitoring and user help | Informed | Owns | | Second and third line |
| User administration: accounts, roles, two-step sign-in resets (in the console) | Approves roles | NITDA administrators do it | | Advises |
| Application defects, maintenance and releases | Approves priorities | Approves changes (E-05) | | Owns |
| Deployment to production | Informed | Approves BeeSoft's deployment, or deploys with BeeSoft's support, as the Product Owner and ITD decide | | Deploys with ITD's approval, or supports ITD's deployment, as the Product Owner and ITD decide |
| Data and AI services through the BeeSoft Social API (news, social data, AI) | Owns the budget | Allows outbound HTTPS from the production VM to the service | | Operates the service and holds the provider accounts; bills monthly with a usage statement per client key (A-06) |
| Email account and platform API agreements | Owns the budget | Holds the accounts | | Advises on usage |
| Data-protection decisions: retention, data-subject requests | Informed | Runs the tools if asked | Owns | Runs the tools if asked; advises |
| Security or supply-chain incidents | Informed | Joint response | Informed; notifies the NDPC of a personal-data breach within 72 hours | Notifies NITDA within 24 hours; leads the application response |
| Backup encryption key custody | | Holds the private key, through a custodian it names | | No access to the private key |

Table: Responsibilities after deployment

# 3. Support model

## 3.1 Tiers

| Tier | Who | What |
|---|---|---|
| 0: self-help | Users | User manual, administrator guide and training material (C-07, D-11) |
| 1: service desk and first line | NITDA ITD | Logs and prioritises tickets; answers how-to questions; resets passwords and two-step sign-in from the console; first checks from the runbooks (D-12): service health, restarting a service, backup freshness. Not the console's System page: it shows fixed sample values until that defect is fixed (C-01 KD-03) |
| 2: application support | BeeSoft | Diagnoses defects, configuration problems, failed flows, errors from the BeeSoft Social API and data issues; gives workarounds |
| 3: engineering | BeeSoft | Code fixes, releases, security patches; operates the BeeSoft Social API and works with the providers behind it (C-08, P1 to P4), as account holder, and with the email provider, through their support channels |

Table: Support tiers

## 3.2 Hours and channels

- Support hours for P2 and P3: 08:00 to 18:00 WAT, Monday to Friday, except Nigerian public holidays (proposed).
- P1: 24 hours a day, 7 days a week (proposed).
- Channels: email to ahmadabbati@beesoft.com.ng, and a telephone line for P1, +2347031015096. Every incident gets a
  ticket, including those first reported by telephone.

## 3.3 Escalation

- BeeSoft: support engineer, then Technical Lead, then Project Manager (Ahmad Abbati Bako, +2347031015096,
  ahmadabbati@beesoft.com.ng), then a BeeSoft director.
- NITDA: the Desk Officer, then the Product Owner, then the Director, ITD (as in the checklist).
- A P1 is escalated to BeeSoft's Technical Lead at once, and to the Project Manager if it is not resolved within 2
  hours.

# 4. Service levels

## 4.1 Availability

- **Target**: at least 99.5% in each calendar month.
- **Definition**: the platform is available when both the console sign-in page and the health endpoint
  `/api/v1/system/health/` (which also checks the database) answer correctly at the front door of the production
  environment. `/health/` shows only that the API process is alive, so it is not used for this measure. The health
  endpoint needs no sign-in and counts against the limit of 30 unauthenticated calls a minute, which one probe a
  minute stays well within.
- **Measurement**: an external probe every 1 minute (proposed), from a monitoring tool agreed with ITD.
  Downtime starts at the first of two consecutive failed probes and ends at the first successful probe.
- **Formula**: availability = (minutes in the month - excluded minutes - downtime minutes) / (minutes in the month -
  excluded minutes) x 100.
- **Allowance**: 99.5% allows 216 minutes (3 hours 36 minutes) of downtime in a 30-day month and 223 minutes in a
  31-day month.
- **Planned maintenance** is excluded if NITDA is told 5 working days (proposed) in advance and it falls within the
  maintenance window, and the monthly limit of maintenance hours, set by the Product Owner and ITD. Releases build the
  new version while the old one keeps serving and run the database migrations before the switch, so planned downtime
  is short.

## 4.2 Priorities

NITDA sets the priority when it logs the ticket. The parties may change it by agreement.

| Priority | Definition | Examples on this platform |
|---|---|---|
| P1 Critical | The platform is down or unusable for all users; or a security incident or personal-data breach is confirmed or suspected; or data is being lost or corrupted | Console or API not answering at the front door; no user can sign in; database down or corrupt; the audit trail stops recording, or the audit-chain check reports a broken chain; unauthorised access to accounts or data; a defect sends personal data to the wrong recipient |
| P2 High | A major function fails or is badly degraded for many users, with no acceptable workaround | Flows fail at the same step for every session; scheduled flows do not start; alerts are not created or alert emails are not sent; reports or exports fail; the nightly backup fails (backup service unhealthy) or a restore test fails; administrators cannot complete two-step sign-in; response times well above the SRS targets |
| P3 Medium or low | A function fails for some users or cases and a workaround exists, or the issue is cosmetic | One report format wrong; a chart mislabelled; a filter misbehaving; one user's problem; a documentation error |

Table: Incident priorities

Requests for new features or changed behaviour are change requests, not incidents.

## 4.3 Response and resolution targets

| Priority | Response (proposed) | Resolution (checklist figure) |
|---|---|---|
| P1 | 30 minutes | 4 hours |
| P2 | 2 hours | 24 hours |
| P3 | 1 working day | 5 working days |

Table: Targets

- **Response**: a BeeSoft engineer acknowledges the ticket, takes ownership and sends a first assessment.
- **Resolution**: the service is restored, by a fix or by a workaround that removes the business impact. A permanent
  fix may follow as a problem record. For every P1, BeeSoft sends a root-cause report within 5 working days
  (proposed).
- The checklist (D-12) gives "P1 4 hours, P2 24 hours, P3 5 working days" without saying whether these are response or
  resolution times. BeeSoft proposes the stricter reading, resolution, and adds response targets (to be confirmed by
  Procurement).

## 4.4 Clock rules

- The clock starts when the ticket is logged, or when an automatic monitoring alert is raised, whichever is earlier.
- P1 and P2 run 24 hours a day (proposed); P3 runs in working days.
- The clock pauses while BeeSoft waits for NITDA (access, information, an approval) and during an excluded event
  (section 4.5).
- The clock stops when NITDA confirms the service is restored, or when NITDA has not replied within a confirmation
  period agreed with the Product Owner.
- Times come from the ticketing system and the monitoring records.

## 4.5 Exclusions

The following do not count against the availability or resolution targets. BeeSoft still responds and helps restore
the service, for example by re-running flows, switching to a fallback, or moving to another model alias after
evaluation.

1. Outages, degradation, or changes in terms, quotas or prices of third-party services: the providers behind the
   BeeSoft Social API (C-08, P1 to P4), the email service (Resend) and the official platform APIs.
2. A social platform withdrawing or restricting access.
3. NITDA's infrastructure: VM(s), storage, network, DNS, firewall, load balancer, TLS certificates NITDA supplies,
   power and backup storage.
4. Planned maintenance notified and carried out as section 4.1 sets.
5. Changes made outside change control by anyone other than BeeSoft.
6. Users' devices and internet access.
7. Force majeure.

The BeeSoft Social API itself is BeeSoft's service, not a third party: an outage or degradation of the service is not
excluded and counts toward the service levels (flows failing at the news, social or AI step for every session are a
P2). The same applies to its limits for the production client (rate limits and daily quotas, which are BeeSoft's
settings) and to BeeSoft's own accounts with the providers behind it (keys, payment, the size of its plans) (proposed;
to be confirmed by Procurement). Only an outage of a provider behind the service may be excluded under item 1; BeeSoft
shows it from the service's logs, which record each request's upstream status and error code, and lists it in the
service report (section 8).

When a third-party service fails, the console, the stored data and the reports stay available. Flows that fail can be
run again once the service returns. The outage itself is excluded, but a fix within BeeSoft's control, such as moving
to another model alias when a provider retires a model, is measured against the P2 target (as D-12 also states).

## 4.6 Emergency changes

After go-live, changes go through Change and Release Management (E-05 Change and Release Management), and ITD reviews
them in 5 working days. A fix for a P1, for a critical vulnerability under attack, or for a provider model shutdown
that stops AI analysis cannot wait that long. It uses the emergency route in E-05: the Product Owner or a named
delegate approves before the deployment, the Desk Officer is told within 24 hours, and the written change request
follows within 2 working days with its tests, scans and SBOM. A P2 is resolved within its target by a workaround or a
standard change where possible; the permanent fix follows as a normal change.

## 4.7 Service credits

Service credits are for Procurement to decide. The proposal is a stated share of the monthly support fee for each 0.5
percentage point of availability below 99.5%, and for each P1 resolved late, with a monthly cap.

# 5. Warranty

- **Period**: 12 months (proposed), starting at go-live under Deployment Approval or at accepted handover, as
  Procurement decides.
- **Covered, at no charge**: defects, meaning behaviour that differs from the baselined PRD (A-04) and SRS (B-06) and
  from the accepted UAT; security vulnerabilities in the code BeeSoft delivered and in its dependencies (patched as
  section 7.1 sets); documentation errors.
- **Model lifecycle**: when the AI provider retires a model during the warranty, BeeSoft evaluates the replacement
  under a new alias and makes the change at no charge (to be confirmed by Procurement).
- **Not covered**: new features or changed requirements (change requests); defects caused by changes others make;
  NITDA's infrastructure; new platform integrations; changes forced by a third party beyond keeping an existing
  integration working with the same provider (to be confirmed by Procurement); misuse.
- Warranty fixes follow the normal release rules: automated tests, security scans, SBOM and a change record.
- The service levels in section 4 apply during the warranty.

# 6. Hypercare

The Hypercare Plan (E-03) sets the detail. In summary:

- Hypercare lasts four weeks from go-live, as E-03 proposes, and is extended if the exit criteria are not met, as the
  Product Owner decides.
- Daily checks and a daily stand-up with NITDA ITD on working days; a weekly status report and meeting (checklist
  E-03), with incidents logged against the service levels.
- A named BeeSoft engineer on call, with P1 cover 24 hours a day; fixes follow E-05 (section 4.6).
- Exit, signed by the Product Owner: no P1 or P2 open and a plan for the open P3s; no P1 in the last two weeks;
  availability of at least 99.5% over the period; backups every night and a restore test passed in production; NITDA's
  administrators running the daily checks themselves; a handover note to normal support agreed. Support then continues
  under sections 3 and 4.

# 7. Maintenance

## 7.1 Security patching

- **Monthly maintenance release**: updated dependencies and container base images; automated tests; security scans
  (Bandit, Semgrep, pip-audit, npm audit, Grype, Gitleaks); an SBOM per image; released through E-05.
- **Patches out of cycle**, counted from when a fix is available: critical vulnerabilities within 72 hours (proposed);
  high within 14 days (proposed); medium and low in the next monthly release. A
  vulnerability exploitable through the front door is also handled as a P1 or P2 incident.
- The operating system of NITDA's VM(s) is patched by ITD under its own policy.

## 7.2 Dependency updates and releases

- Direct dependencies are pinned and a frozen lock file is kept; the lock is regenerated whenever a pin changes. The
  console's dependencies are locked the same way.
- Major upgrades (Python, Django, Node, Next.js, PostgreSQL, Caddy) are planned before the component's end of support,
  through change control, and the ATSC mapping (B-01) is updated.
- Every release: automated tests pass; no critical or high scan finding with an available fix (one without a fix is
  assessed and accepted in writing, E-05); SBOM per image; release notes. The
  deployment kit keeps the previous code for rollback. Database migrations are not reversed by a rollback, so each
  migration is reviewed to work with the previous code.

## 7.3 AI model lifecycle

No change of AI model in production without an evaluation first (A-01 clause AD-11; B-05 AI Governance).

1. **Watch.** BeeSoft, as holder of the AI provider account (C-08 P1), checks the provider's deprecation notices every
   month and on any provider notice. Record retirement dates in the risk log.
2. **Evaluate.** Run the evaluation harness (`evaluate_ai`, with repeat runs) through the BeeSoft Social API on the
   current alias and on the candidate alias (`evaluate_ai --model <alias>`): sentiment accuracy and macro-F1,
   repeatability, fairness on the counterfactual set, signal-discovery quality, and drift against the last accepted
   run.
3. **Compare** with the targets in B-06 and B-05, and file the report with the evidence.
4. **Notify** the Desk Officer in writing before the change (C-02). The Product Owner agrees.
5. **Switch** by alias, never by relying on the provider's automatic routing: in the platform (`SENTINEL_AI_MODEL`, or
   the per-task settings `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL` and
   `SENTINEL_AI_NARRATIVE_MODEL`), or by changing the production client's default alias in the BeeSoft Social API
   (BeeSoft's setting). Aliases are immutable: an alias never points to another model, and a new model gets a new
   alias. Record the change (C-02). Every stored AI result records the service, the task, the alias and a build
   fingerprint that changes if the provider serves another version under the same alias, so results from before and
   after the switch can be told apart.
6. **Monitor** for 4 weeks (proposed): alert precision and analyst agreement (A-07 K4,
   K7), and a drift check in the monthly evaluation.
7. **Short notice.** If a model stops answering (the BeeSoft Social API reports the model unavailable and the AI
   steps fail), BeeSoft restores AI processing within the P2 target as an emergency change (E-05): it moves to the
   alias that passed the last evaluation or, failing that, to a new alias for the provider's named replacement. It then
   evaluates the alias in use within 2 working days (proposed) and reports; the Product Owner decides whether it stays.

The last case: the AI provider (C-08 P1) shut down the model the platform used until 22 November 2026 on 1 December
2026. On 22 November 2026 BeeSoft evaluated three models and changed the default to the successor (A-02 section 3.4),
now alias `bsa-ai-1`; on 2 December 2026 it re-evaluated `bsa-ai-1` through the BeeSoft Social API, with the same
labels as before on the seed set. None of the models evaluated meets every proposed fairness target; B-05 sets out the
mitigations, including the option of alias `bsa-ai-2` for sentiment only.

## 7.4 Backups, retention and restore tests

- Nightly encrypted database dumps, kept 14 days on the server and copied to NITDA's backup storage. They are encrypted
  from the first one to the public key of NITDA's backup custodian, given at installation. The backup service reports
  unhealthy if the newest dump is older than 26 hours.
- A restore test every month and after any change to the backup set-up: it prints the live and restored row counts of
  the key tables for the operator to compare, and fails if a table is missing. Results in the service report.
- Daily purges (collected data after the DPO's retention period; audit events after 400 days) checked monthly.
- The audit trail's hash chain verified every month with `verify_audit_chain`, which reports any event changed, removed
  or inserted after sealing. The latest seal hash it prints is recorded outside the platform.
- Data-subject erasure requests carried out on the DPO's instruction and recorded in the audit trail.

## 7.5 Providers and platforms

- Provider and platform terms reviewed every quarter (proposed): the terms of the providers behind the BeeSoft Social
  API by BeeSoft, as account holder; B-04 (Social Platform API Access Plan) and C-08 (Sub-contractor Disclosure)
  updated, and changes notified before they are made (C-08 section 6.1).
- Capacity reviewed every quarter: disk, database size, and memory and CPU against the per-container caps.
- Yearly VAPT re-test and SBOM refresh (E-05).

# 8. Service reporting

A monthly service report goes to the Desk Officer and the Product Owner. It covers:

- availability, with the downtime log and any exclusions claimed;
- incidents by priority: number, response and resolution times against the targets, breaches and their reasons;
- problems and root-cause reports;
- changes and releases, with SBOM references, including emergency changes;
- security: patches applied, open vulnerabilities by severity, scan results;
- backups and restore tests, and the monthly audit-chain verification;
- AI: alias in use and its build, evaluation and drift results, alert precision;
- use and cost of the data and AI services against A-06, from BeeSoft's monthly usage statement for the production
  client key (social search pages, news use, AI use by alias), and emails;
- any outage of the BeeSoft Social API, and any provider outage behind it claimed as an exclusion;
- capacity;
- data protection: purge runs and the number of erasure requests carried out (counts only, no personal data);
- the monthly KPIs in A-07 (Cost-Benefit Analysis Inputs and KPI Framework).

A service review meeting is held every quarter (Product Owner, ITD, Desk Officer, BeeSoft), and a yearly review with the
VAPT re-test and SBOM refresh.

# 9. Recurrent budget lines

A-06 (Itemised Bill of Quantities and Assumptions) gives the figures and their basis.

| Line | Basis | Indicative amount | Payer |
|---|---|---|---|
| Support and maintenance after the warranty | This document | — | NITDA |
| Provider fees: AI, social search and news through the BeeSoft Social API; email | A-06 sections 5 and 13, base scenario, list prices of 22 November 2026 | US$302.07 a month (US$3,624.84 a year); low US$243.47, high US$383.15 a month; at the B-06 planning volume of 100,000 posts a day with every post analysed, US$2,373.44 a month; plus BeeSoft's service fee (A-06 line B8) | NITDA: the data and AI services billed monthly by BeeSoft with a usage statement per client key; email from NITDA's own account |
| Official platform access: X Enterprise, Meta, YouTube | B-04 | — | NITDA |
| Yearly VAPT re-test | E-05 | — | Contractor or NITDA, as Procurement decides |
| Hosting and backup storage | NITDA's infrastructure | — | NITDA |
| NDPC registration and yearly audit return, if not already covered | A-06 line F5 | ₦100,000 to ₦1,000,000 by level | NITDA |

Table: Recurrent budget lines

The Product Owner confirms the system owner and this recurrent budget (checklist A-08), and ITSA&G confirms that the
support is funded before the Phase 3 decision (D-12).

# 10. Inputs needed from NITDA

From the Product Owner and ITD:

- Who deploys to production: BeeSoft with ITD's approval, or ITD with BeeSoft's support (section 2).
- The account holder in NITDA for the email account, and the backup key custodian.
- ITD's outbound rule from the production VM to the BeeSoft Social API (HTTPS).
- The monitoring tool and the probe interval (1 minute proposed).
- The maintenance notice (5 working days proposed), the maintenance window and the maintenance hours a month.
- The NITDA hosting cost.
- Confirmation of the recurrent budget (section 9).

From Procurement:

- Whether the checklist's P1, P2 and P3 figures are resolution targets, as proposed.
- Service credits (section 4.7).
- The warranty period (12 months proposed) and the warranty start: go-live or accepted handover.
- Whether the warranty covers the model lifecycle and third-party changes (section 5).
- Quotes for official platform access, the yearly VAPT quote and its payer: the Contractor or NITDA.
- Whether the BeeSoft Social API's outages and BeeSoft's provider accounts count toward the service levels, as proposed
  (section 4.5), and the NITDA–BeeSoft processor agreement for the service (with the Legal Unit).

From ITSA&G:

- Where the latest seal hash is recorded (section 7.4).
