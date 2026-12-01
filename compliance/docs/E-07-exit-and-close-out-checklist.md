---
ref: E-07
title: Exit and Close-out Checklist
item: "Engagement closed: Engagement Database updated; contract close-out recorded"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# Purpose and scope

Checklist item E-07 (governance record): at close-out BeeSoft returns NITDA's materials and access and confirms that it
keeps no residual access; the Desk Officer updates the Engagement Database and archives the file.

This checklist is completed at contract close-out [date]. If a support contract continues after close-out (A-08
Post-Deployment Support Model, Service Levels and Warranty), the access that contract needs is listed under *Access
that continues*, granted under that contract, and removed when it ends with the same checklist.

| E-07 element (checklist) | Section |
|:----------------------------------------------------|:------------------------------------------|
| Return NITDA materials | Return of NITDA materials and data |
| Return NITDA access | Removal of BeeSoft's access |
| Confirm no residual access | Confirmation of no residual access |
| Desk Officer: Engagement Database; archive; close-out recorded | Close-out record |

# Return of NITDA materials and data

| # | Item | Action | Done by | Evidence | Done |
|:--|:----------------------------------|:----------------------------------------------|:----------|:------------------|:-----|
| 1 | NITDA documents and records held by BeeSoft (terms of reference, Phase I records, decisions, correspondence) | Returned to the Desk Officer; BeeSoft's copies deleted, except what the contract requires BeeSoft to keep [record-keeping clause] | BeeSoft | List of items | [ ] |
| 2 | Production data on BeeSoft's machines (exports, reports, CSV and PDF files, logs, any database dump) | Deleted | BeeSoft | Signed statement | [ ] |
| 3 | Data collected on BeeSoft's staging server for testing (public posts and articles; A-09 Data Inventory, Classification and DPIA Screening) | Deleted, or the staging deployment removed [decision] | BeeSoft | Statement; database counts after deletion | [ ] |
| 4 | `.env.production` on BeeSoft's deployer workstation (NITDA's provider and email keys) | Deleted once NITDA ITD deploys from its own workstation | BeeSoft | Statement | [ ] |
| 5 | Source code, deploy kit, evidence folders (`compliance/evidence/`), SBOMs | Final state in the NITDA repository (D-08 Source Code and Asset Deposit Plan); BeeSoft's copies kept or deleted as the IP clause says [IP clause] | BeeSoft | Repository check | [ ] |
| 6 | Any copy of the backup private key or of the `FIELD_ENCRYPTION_KEY` escrow | BeeSoft holds none (A-08: the custodian is in NITDA ITD); confirmed in the statement | BeeSoft | Statement | [ ] |
| 7 | NITDA-issued equipment and passes held by BeeSoft staff | Returned to the Desk Officer | BeeSoft | Return list signed by NITDA | [ ] |

# Removal of BeeSoft's access

| # | Access | Action | Done by | Evidence | Done |
|:--|:----------------------------------|:----------------------------------------------|:----------|:------------------|:-----|
| 1 | Platform accounts of BeeSoft staff (console) | Deactivated by a NITDA administrator (Users page) | NITDA platform administrator | User list export; audit events | [ ] |
| 2 | The initial administrator account | Already handed over at go-live: NITDA's administrator changed its password and enrolled two-step sign-in (E-01 Go-Live Plan and Deployment Record) | — | Audit events of the change | [ ] |
| 3 | Server access to the production VM (and any test VM on NITDA's infrastructure) | BeeSoft's SSH keys removed; VPN or jump-host accounts closed | NITDA ITD | Listing of authorised keys; account list | [ ] |
| 4 | NITDA repository | BeeSoft's members removed, or made read-only under a continuing support contract | NITDA ITD | Member list | [ ] |
| 5 | Provider accounts: NewsData.io, API Direct, Google (Gemini API project), Resend, Apify | Owned and billed by NITDA; BeeSoft's user accounts on the provider consoles removed | NITDA account owners | Member lists | [ ] |
| 6 | Uptime probe, monitoring, DNS, email sender domain, certificates, if BeeSoft set any up | Transferred to NITDA; BeeSoft's access removed | NITDA ITD | Account lists | [ ] |
| 7 | Deployment duty | NITDA ITD deploys from its own workstation, with its own keys file and SSH key (D-10 Knowledge-Transfer Plan) | NITDA ITD | First deployment by NITDA | [ ] |
| 8 | Shared folders, chat channels, ticketing system | BeeSoft's access removed, or kept under the support contract | NITDA | Member lists | [ ] |
| 9 | Other NITDA accounts issued to BeeSoft staff (for example email or network accounts) | Closed | NITDA ITD | Account list | [ ] |
| 10 | Credentials BeeSoft handled | NITDA replaces them: the provider and email keys (new keys issued under NITDA's accounts, the old ones revoked), the platform's secret keys (`DJANGO_SECRET_KEY` and the database password) and the administrator passwords, by the methods in D-12 *Key compromise*. The field-encryption key is handled as D-08 §3 describes. BeeSoft confirms in writing that its copies are deleted (*Confirmation of no residual access*) | NITDA ITD; NITDA account owners; NITDA platform administrator | Revocation records on the provider consoles; deployment record of the change; audit events of the password changes | [ ] |

# Access that continues

| Access | Why | Under | Ends |
|:------------------------------|:------------------------------|:------------------|:----------|
| [ ] | [ ] | [support contract reference] | [date] |

# Confirmation of no residual access

> BeeSoft confirms that, as at [date], it holds no NITDA data or materials other than those listed above as kept
> under the contract, and has no access to the platform, its servers, its repository or its provider accounts other
> than the access listed under *Access that continues*. BeeSoft holds no copy of any key, password or token of the
> production platform: every copy it held of the credentials it handled (provider and email keys, including
> `.env.production`; the platform's secret keys; administrator passwords) has been deleted.
>
> Signed: [name], [designation], BeeSoft. Date: [date].

NITDA ITD checks the evidence above and countersigns: [name], [date].

# Close-out record

| Step | Date | By |
|:----------------------------------------------------------|:----------|:------------------|
| Checklist above complete and countersigned | [ ] | NITDA ITD |
| Engagement Database updated | [ ] | Desk Officer |
| Contract close-out recorded | [ ] | Procurement |
| File archived | [ ] | Desk Officer |

Close-out sign-off (as in the checklist):

| Role | Name | Signature | Date |
|:----------------------------------|:------------------------------|:----------|:--------|
| Contractor representative | [name, designation] | | |
| NITDA Desk Officer | Dr. Adamu Sani | | |
| Product Owner | Engr. Usman Badamasi | | |
| Director, ITD (DSGF Gate Owner) | [name] | | |

# Inputs needed

- Contract close-out [date].
- [record-keeping clause] and [IP clause] of the contract.
- NITDA's [decision] on deleting staging data or removing the staging deployment.
- Continuing access, if any: [support contract reference], end [date].
- Names and dates for the confirmation and the sign-offs: [name], [designation], [date], [name, designation],
  Director, ITD [name].
