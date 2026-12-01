---
ref: E-01
title: Go-Live Plan and Deployment Record
item: "Deployment Approval (Go-Live Gate) signed by ITD; deployment executed per the approved plan"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# Purpose and scope

Checklist item E-01 (DSGF ref Ph3; DSGF 5): BeeSoft deploys only after ITD has signed the Deployment Approval (Go-Live
Gate), and then submits the deployment record. The Desk Officer confirms the signed approval before go-live and
records the date.

This document gives the conditions that must hold before go-live, the cut-over plan, the smoke tests run straight after
the deployment, and the template of the deployment record. The deployment procedure itself is in D-12 Operational
Readiness Pack (*Deployment plan*); this plan follows it and does not repeat it.

Production is NITDA's infrastructure in Nigeria. BeeSoft's staging server (`https://sentinel.beesoft.com.ng`, in
Finland) is not used for go-live and holds no NITDA live data.

| E-01 element (checklist) | Section |
|:-----------------------------------------------------|:----------------------------------------------|
| Deployment Approval (Go-Live Gate) signed by ITD; deploy only after approval | Go-live preconditions |
| Deployment executed per the approved plan | Cut-over plan; D-12 *Deployment plan* |
| Submit the deployment record | Deployment record (template) |
| Desk Officer: confirm the signed approval; record the date | Go-live preconditions; Deployment record |
| Supporting: checks after deployment | Smoke tests |

# Go-live preconditions

The checklist sets two gates:

- **No deployment or go-live without the signed DS Clearance Certificate** (checklist Section 1, rule 5; D-13).
- **Deployment Approval (Go-Live Gate) signed by ITD** (E-01). ITD's review time for it is 10 working days from the
  Desk Officer's confirmation that the submission is complete (checklist Section 1, rule 3).

Both terms come from the DSGF, whose text is not public; this document uses them as the checklist does. NITDA's public
instruments contain related rules: no software is deployed for operational use unless a licensed software testing
organisation has tested and certified it (Software Testing Guideline s.12), and NITDA issues an "approval and
clearance certificate" for cleared IT projects (Clearance Guidelines 2026 s.8.2).

| # | Precondition | Evidence | Status |
|:--|:----------------------------------------------------------------|:--------------------------------|:--------|
| 1 | DS Clearance Certificate signed by the Director, ITD | Copy; reference [certificate no.], date [ ] | Open |
| 2 | Deployment Approval (Go-Live Gate) signed by ITD | Reference [approval ref.], date [ ] | Open |
| 3 | Every go/no-go criterion in D-12 met (VAPT closure, UAT sign-off, DPO settings, backups and restore test, monitoring, support, knowledge transfer) | Go/no-go record | Open |
| 4 | Go-live date and window agreed with the Product Owner; users and their roles listed | Email or minutes; user list | Open |
| 5 | The release to deploy is the release approved (same version as UAT and the VAPT re-test) | Bundle name in the deployment record | Open |

BeeSoft does not deploy for operational use until items 1 and 2 are in hand. Before that, the only work on the
production VM is the UAT installation (B-08 PI-7; C-06 User Acceptance Test Plan and Scripts, §2.2), with synthetic
data or test data the DPO has approved (C-06 §2.4) and UAT accounts only, and the VAPT environment and the restore
demonstration, with synthetic data and no users. None of these is for operational use, and each happens only if ITD confirms in writing
that it is not a deployment for operational use (D-02 VAPT Scope and Readiness Statement, *Environment*) [ITD
decision].

# Cut-over plan

## What changes at go-live

The platform starts in production with an empty database. No data is moved from staging, which is BeeSoft's test
environment and holds only data collected for testing. If NITDA wants any Phase I data carried over, that is a separate
step, approved through C-02 Change Log (see also A-05 Phase I Assets Inventory and Gap Assessment).

## Timeline

| When | Step | Who |
|:------------|:------------------------------------------------------------------------|:---------------------------|
| T-10 working days | Go-live date notified to the Desk Officer and the Product Owner; list of users and roles received | BeeSoft; Product Owner |
| T-5 | Release fixed and recorded; `production.env` (including the backup custodian's public key) and `.env.production` complete; TLS ready; backup storage and monitoring ready (D-12 prerequisites) | BeeSoft; NITDA ITD |
| T-2 | If the production VM held the UAT installation or the VAPT environment: database reset (below) | BeeSoft with NITDA ITD |
| T-1 | Go/no-go meeting on the D-12 criteria; decision recorded | Product Owner, Desk Officer, NITDA ITD, BeeSoft |
| T0 | Deployment (D-12 steps); production settings; smoke tests; user accounts created; announcement | BeeSoft; NITDA platform administrator |
| T0 + 1 day | First nightly backup checked on the VM and on NITDA's storage; hypercare starts (E-03 Hypercare Plan and Weekly Status Template) | BeeSoft; NITDA ITD |
| T0 + 5 working days | Deployment record sent to the Desk Officer | BeeSoft |

## Database reset after UAT or a VAPT on the production VM

Only when UAT or the VAPT used the production VM (C-06 §2.2; D-02). It removes the UAT accounts and data, the
synthetic data, the test accounts and the test window's audit records, so that production starts clean. It is
rehearsed on a test stack first, and the removal is recorded (deployment record of type "database reset").

1. Export the audit events of the test window (Audit Log, CSV export, as an administrator) and the output of
   `bash dc.sh manage verify_audit_chain`; file both with the UAT or VAPT evidence.
2. `bash dc.sh down` (stops the stack; data volumes stay).
3. `docker volume rm sentinel_db-data` (deletes the database).
4. Delete the dumps of the test period from `/opt/sentinel/backups/`, and from NITDA's backup storage [NITDA decision].
   They hold only UAT or synthetic data and test accounts.
5. Deploy the approved release: `bash deploy/deploy.sh production`. The database is created empty and migrated.
6. `bash dc.sh admin-reset`: the administrator account is created in the new database, with a new password shown once.
7. Run the restore test again (D-12) before T-1.

If UAT and the VAPT used a separate VM, the go-live deployment is the first installation described in D-12.

## Deployment

The deployment follows D-12, *Deployment steps (first installation)* or *Later releases*. Points specific to go-live:

- The administrator password shown on the deployer's terminal is handed to NITDA's platform administrator by [secure
  channel]. The administrator signs in, enrols two-step sign-in and changes the password before anyone else is given
  access.
- The platform administrator creates the user accounts from the approved list, each with the least role it needs.
  Administrators enrol two-step sign-in at their first sign-in; other users may opt in from Account & security. Users
  change the initial password at first sign-in.
- The announcement to users gives the address, the support contact and the user manual (D-11 User Manual and Training)
  [announcement text].

# Smoke tests

Run straight after the deployment, in this order. A failed test is fixed within the window or leads to a rollback (D-12,
*Rollback plan*). The directed flow in test 9 collects live public posts: it runs only after the approvals above and
with the DPO's settings applied.

| # | Test | How | Expected result | Result |
|:--|:-------------------|:----------------------------------------------|:----------------------------------------------|:--------|
| 1 | Front door and TLS | Open `https://[production hostname]/login`; open the `http://` address | Page loads with a valid certificate for the hostname; `http://` redirects to `https://` | [ ] |
| 2 | Health | `GET /health/` and `GET /api/v1/system/health/` | Both 200; the second reports the database healthy | [ ] |
| 3 | Services | `bash dc.sh ps` | db, api, worker, web, gateway, backup and edge running and healthy | [ ] |
| 4 | Not public | `GET /admin/` and `GET /api-auth/` | 404 | [ ] |
| 5 | Sign-in | The platform administrator signs in with the initial password | Asked to enrol two-step sign-in (required for administrators) | [ ] |
| 6 | Two-step sign-in | Enrol with an authenticator app; sign out; sign in with a code; try a wrong code | Enrolment gives 10 recovery codes; the code is accepted; the wrong code is refused | [ ] |
| 7 | Password change | The administrator changes the initial password | Accepted; every refresh token revoked, so every session, this one included, ends when its access token expires (within 1 hour) | [ ] |
| 8 | Roles | Sign in as one user of each role [or the first real users]; try one action above the role (for example, a Viewer starting a flow) | Menus match the role; the action is refused | [ ] |
| 9 | Directed flow | An Operator starts a directed flow on X and Instagram with keywords agreed with the Product Owner [keywords] | The flow completes; posts collected; sentiment, emotion and narrative results shown; any step error explained | [ ] |
| 10 | Alerts | A keyword watchlist on a term in the flow's posts [term] | An alert appears on the Alerts page; its email reaches [NITDA recipient] | [ ] |
| 11 | Report | An Analyst generates a PDF report for the session, downloads it and exports CSV | Files open; content matches the session | [ ] |
| 12 | Audit entries | An administrator filters today's events in Audit Log and exports them | Sign-ins, two-step enrolment, flow start, report generation and download, export: each with actor, address and outcome | [ ] |
| 13 | Audit chain | `bash dc.sh manage verify_audit_chain --seal` | "Audit chain intact"; the latest seal hash written in the deployment record | [ ] |
| 14 | Backup run | `bash dc.sh exec backup sentinel-backup now` | A `sentinel-<time>.dump.age` file; its copy reaches NITDA's backup storage | [ ] |
| 15 | Restore test | `bash dc.sh restore-test --key <key file>`, with the custodian | "restore-test OK" in `restore-tests.log` | [ ] |
| 16 | System status | On the server: `bash dc.sh manage shell -c "from system.services import ServiceHealthService as S; print(S.get_all_service_status())"` (the console's System page shows fixed sample values and is not used for monitoring: defect KD-03, C-01) | Database, cache and task queue healthy; keys configured for NewsData.io, API Direct and Gemini; Apify unconfigured | [ ] |
| 17 | Settings | Names and values (no secrets) in `sentinel.env` | `ENRICHMENT_ENABLED` off; `APIFY_API_KEY` empty (until the DPO approves enrichment in the DPIA); `DATA_RETENTION_DAYS` = [DPO period]; `MFA_REQUIRED_ROLE_LEVEL` = 40; `AUDIT_RETENTION_DAYS` = 400; `SENTINEL_BACKUP_AGE_RECIPIENT` set; `SENTINEL_NUM_PROXIES` = 3 in TLS mode `off`, otherwise the default (2); Gemini model settings = [B-05 decision] | [ ] |
| 18 | Monitoring | Uptime probe (on `/login` and `/api/v1/system/health/`, D-12) and NITDA's monitoring | Service shown as up; a test alert received | [ ] |

# Deployment record (template)

One record per production deployment: the first installation, every later release, every rollback and every emergency
change. It is sent to the Desk Officer within 5 working days of the deployment.

| Field | Entry |
|:----------------------------------------------|:------------------------------------------------------------|
| Record number | [E-01-001] |
| Type | [first installation / release / rollback / emergency change / database reset] |
| Date and time, start and end | [UTC] / [WAT] |
| Environment | Production; NITDA VM [name]; [production hostname] |
| Release version (bundle) | `sentinel-[backend]-[web]` (must not end in `-dirty`) |
| Backend commit; console commit | [full commit IDs, from the BUNDLE file] (`/opt/sentinel/BUNDLE`) |
| Change requests | [C-02 entries; E-05 change references] |
| DS Clearance Certificate | [certificate no.], [date] |
| Deployment Approval (Go-Live Gate) | [approval ref.], [date] |
| Approved plan (this document and D-12): version; approval reference | [plan version]; [approval ref.] |
| Deviations from the approved plan | [none / each deviation, its reason and who agreed it] |
| Go/no-go decision | [date], [attendees], [decision] |
| SBOM location | Server: `/opt/sentinel/state/releases/<version>/sbom/`; evidence: `compliance/evidence/releases/<version>/sbom/` ([6] files and `GENERATED`) |
| Deploy log | `/opt/sentinel/state/deploy-<time>.log` |
| Backup taken before the deployment | [file name] (releases and rollbacks) |
| Migrations applied; rollback-safe? | [list or "none"]; [yes / no: restore needed] |
| Settings changed (names only, never values) | [names] |
| Gemini model settings | `GEMINI_MODEL` = [value or default]; per-task settings = [values or none] |
| Durations | Build [ ] min; migrate [ ] s; restart to healthy [ ] s; total [ ] min |
| Smoke tests | [all passed / list of failures], table attached |
| Latest audit seal hash | [hash] |
| Issues and actions | [ ] |
| Rollback | [not needed / done: details and time] |
| Deployed by (BeeSoft) | [name], [date] |
| Witnessed by (NITDA ITD) | [name], [date] |
| Accepted by (Product Owner) | [name], [date] |
| Desk Officer's confirmation | [name], [date] |

# Inputs needed

- DS Clearance Certificate [certificate no.] and date; Deployment Approval [approval ref.] and date.
- [ITD decision] on using the production VM for UAT and the VAPT before go-live.
- [NITDA decision] on deleting the test period's backups from NITDA's storage.
- The [secure channel] for handing over the administrator password.
- The user announcement [announcement text].
- [production hostname]; VM [name]; [keywords] for the smoke-test flow; watchlist [term]; alert [NITDA recipient];
  test users per role [or the first real users].
- [DPO period] for `DATA_RETENTION_DAYS`; Gemini model settings [B-05 decision].
- Fields of each deployment record: [E-01-001]; [first installation / release / rollback / emergency change / database
  reset]; [UTC] / [WAT]; [backend] and [web] commits, [full commit IDs, from the BUNDLE file]; [C-02 entries; E-05
  change references]; [certificate no.], [approval ref.], [date]; [plan version]; [none / each deviation, its reason
  and who agreed it]; [attendees], [decision]; SBOM files [6]; [file name] of the pre-release backup; [list or
  "none"]; [yes / no: restore needed]; [names] of settings changed; `GEMINI_MODEL` [value or default] and per-task
  settings [values or none]; durations; [all passed / list of failures]; [hash]; issues; [not needed / done: details
  and time]; [name] and [date] of each signature, and of the Desk Officer's confirmation.
