---
ref: E-07
title: Exit and Close-out Checklist
item: "Engagement closed: Engagement Database updated; contract close-out recorded"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Provider-accounts item now covers NITDA's email account only, with a new item for the BeeSoft Social API (continuation or end under the service arrangement; at the end the production client's access ends and BeeSoft confirms it holds no NITDA data); credentials item and confirmation reworded; open values stated by owner instead of placeholders; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# Purpose and scope

Checklist item E-07 (governance record): at close-out BeeSoft returns NITDA's materials and access and confirms that it
keeps no residual access; the Desk Officer updates the Engagement Database and archives the file.

This checklist is completed at contract close-out. If a support contract continues after close-out (A-08
Post-Deployment Support Model, Service Levels and Warranty), the access that contract needs is listed under *Access
that continues*, granted under that contract, and removed when it ends with the same checklist. The same applies to the
BeeSoft Social API, BeeSoft's service through which production reaches news, social data and AI: it continues or ends
under its own service arrangement with NITDA (the NITDA–BeeSoft processor agreement; C-08 P0), and item 11 below
records which.

| E-07 element (checklist) | Section |
|:----------------------------------------------------|:------------------------------------------|
| Return NITDA materials | Return of NITDA materials and data |
| Return NITDA access | Removal of BeeSoft's access |
| Confirm no residual access | Confirmation of no residual access |
| Desk Officer: Engagement Database; archive; close-out recorded | Close-out record |

# Return of NITDA materials and data

The Done column is completed at close-out.

| # | Item | Action | Done by | Evidence | Done |
|:--|:----------------------------------|:----------------------------------------------|:----------|:------------------|:-----|
| 1 | NITDA documents and records held by BeeSoft (terms of reference, Phase I records, decisions, correspondence) | Returned to the Desk Officer; BeeSoft's copies deleted, except what the contract's record-keeping clause requires BeeSoft to keep | BeeSoft | List of items | |
| 2 | Production data on BeeSoft's machines (exports, reports, CSV and PDF files, logs, any database dump) | Deleted | BeeSoft | Signed statement | |
| 3 | Data collected on BeeSoft's staging server for testing (public posts and articles; A-09 Data Inventory, Classification and DPIA Screening) | Deleted, or the staging deployment removed, as NITDA decides | BeeSoft | Statement; database counts after deletion | |
| 4 | `.env.production` on BeeSoft's deployer workstation (the BeeSoft Social API client key and NITDA's email keys) | Deleted once NITDA ITD deploys from its own workstation | BeeSoft | Statement | |
| 5 | Source code, deploy kit, evidence folders (`compliance/evidence/`), SBOMs | Final state in the NITDA repository (D-08 Source Code and Asset Deposit Plan), including the interface of the BeeSoft Social API (D-08 §2.2); BeeSoft's copies kept or deleted as the contract's IP clause says | BeeSoft | Repository check | |
| 6 | Any copy of the backup private key or of the `FIELD_ENCRYPTION_KEY` escrow | BeeSoft holds none (A-08: the custodian is in NITDA ITD); confirmed in the statement | BeeSoft | Statement | |
| 7 | NITDA-issued equipment and passes held by BeeSoft staff | Returned to the Desk Officer | BeeSoft | Return list signed by NITDA | |

# Removal of BeeSoft's access

The Done column is completed at close-out.

| # | Access | Action | Done by | Evidence | Done |
|:--|:----------------------------------|:----------------------------------------------|:----------|:------------------|:-----|
| 1 | Platform accounts of BeeSoft staff (console) | Deactivated by a NITDA administrator (Users page) | NITDA platform administrator | User list export; audit events | |
| 2 | The initial administrator account | Already handed over at go-live: NITDA's administrator changed its password and enrolled two-step sign-in (E-01 Go-Live Plan and Deployment Record) | — | Audit events of the change | |
| 3 | Server access to the production VM (and any test VM on NITDA's infrastructure) | BeeSoft's SSH keys removed; VPN or jump-host accounts closed | NITDA ITD | Listing of authorised keys; account list | |
| 4 | NITDA repository | BeeSoft's members removed, or made read-only under a continuing support contract | NITDA ITD | Member list | |
| 5 | Email account (Resend) | Owned and billed by NITDA; BeeSoft's user accounts on its console, if any, removed. The providers behind the BeeSoft Social API (C-08, P1 to P4) are BeeSoft's sub-processors, on BeeSoft's accounts: NITDA holds no account with them, so there is nothing to transfer (item 11) | NITDA account owner | Member list | |
| 6 | Uptime probe, monitoring, DNS, email sender domain, certificates, if BeeSoft set any up | Transferred to NITDA; BeeSoft's access removed | NITDA ITD | Account lists | |
| 7 | Deployment duty | NITDA ITD deploys from its own workstation, with its own keys file and SSH key (D-10 Knowledge-Transfer Plan) | NITDA ITD | First deployment by NITDA | |
| 8 | Shared folders, chat channels, ticketing system | BeeSoft's access removed, or kept under the support contract | NITDA | Member lists | |
| 9 | Other NITDA accounts issued to BeeSoft staff (for example email or network accounts) | Closed | NITDA ITD | Account list | |
| 10 | Credentials BeeSoft handled (the BeeSoft Social API client key and the email keys in `.env.production`, the platform's secret keys, administrator passwords) | BeeSoft deletes every copy it held (item 4 above) and confirms it in writing (*Confirmation of no residual access*). The field-encryption key is handled as D-08 §3 describes. Any further step is NITDA ITD's decision under its own security policy | BeeSoft; NITDA ITD | Signed statement | |
| 11 | The BeeSoft Social API (BeeSoft's service; C-08 P0) | Continues or ends under the service arrangement (the NITDA–BeeSoft processor agreement), as NITDA decides. If it continues, it is listed under *Access that continues*. When it ends, BeeSoft ends the production client's access to the service and confirms in writing that it holds no NITDA data from it: the service stores none (no database, no cache, no payload logs; its logs hold metadata only and rotate) | BeeSoft; NITDA (decision) | Written confirmation; NITDA's decision | |

# Access that continues

Completed at close-out. The first row applies only if NITDA keeps the BeeSoft Social API after close-out.

| Access | Why | Under | Ends |
|:------------------------------|:------------------------------|:------------------|:----------|
| The BeeSoft Social API, operated by BeeSoft as NITDA's processor | News, social data and AI for production | The service arrangement (NITDA–BeeSoft processor agreement) | When the arrangement ends (item 11) |
| | | | |

# Confirmation of no residual access

> BeeSoft confirms that it holds no NITDA data or materials other than those listed above as kept under the contract,
> and has no access to the platform, its servers, its repository or its email account other than the access listed
> under *Access that continues*. BeeSoft holds no copy of any key, password or token of the production platform:
> every copy it held of the credentials it handled (the BeeSoft Social API client key and the email keys, including
> `.env.production`; the platform's secret keys; administrator passwords) has been deleted. The BeeSoft Social API
> keeps only a hash of the production client key, never the key, and stores no NITDA data. If the service arrangement
> has ended, the production client's access to the service has ended.
>
> Signed for BeeSoft (name, designation, date).

NITDA ITD checks the evidence above and countersigns (name, date).

# Close-out record

| Step | Date | By |
|:----------------------------------------------------------|:----------|:------------------|
| Checklist above complete and countersigned | | NITDA ITD |
| Engagement Database updated | | Desk Officer |
| Contract close-out recorded | | Procurement |
| File archived | | Desk Officer |

Close-out sign-off (as in the checklist):

| Role | Name | Signature | Date |
|:----------------------------------|:------------------------------|:----------|:--------|
| Contractor representative | | | |
| NITDA Desk Officer | Dr. Adamu Sani | | |
| Product Owner | Engr. Usman Badamasi | | |
| Director, ITD (DSGF Gate Owner) | | | |

# Inputs needed

- The contract: its close-out date, its record-keeping clause and its IP clause (NITDA Legal; Procurement).
- NITDA: the decision on deleting staging data or removing the staging deployment; whether the BeeSoft Social API
  continues after close-out, under the service arrangement (Procurement and Legal).
- Continuing access, if any: the support contract's reference and end date.
- At close-out: the names, designations and dates for the confirmation and the sign-offs, including the Contractor's
  representative and the Director, ITD.
