---
ref: D-05
title: Security and Compliance Evidence
item: "Security and compliance evidence: NDPA 2023 controls, RBAC matrix, MFA for administrators, audit logging with 12-month retention, encryption at rest and in transit (configuration evidence and screenshots)"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: "Restricted: NITDA ITSA&G and Contractor"
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Encryption in transit to the BeeSoft Social API and the email API; data minimisation corrected for the author handle (CL-45); scraping refused by the service; the service stores nothing; secrets, dependencies and gaps updated; placeholders removed; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document gathers the configuration evidence and screenshots for the controls checklist item D-05 names, as built
and verified on 22 November 2026 on a production-mode stack (the release candidate deployed with the project's own
deploy kit in its production configuration; test data only). Issue 1.1 adds the move of news, social data and AI
analysis to the BeeSoft Social API, BeeSoft's service (C-08 P0; C-02 CL-42 to CL-50), implemented and verified locally
on 1 to 2 December 2026 and not yet deployed: staging still runs the earlier release. The design of each control is in
B-03; data protection in A-09 and D-06; the test results in C-05; security testing in C-03. Each control below gives:
what is configured and where, the evidence it works, and the screenshot.

| Checklist element | Section |
|---|---|
| MFA for administrators | 2 |
| RBAC matrix | 3 |
| Audit logging with 12-month retention | 4 |
| Encryption in transit | 5 |
| Encryption at rest | 6 |
| NDPA 2023 controls | 7 |
| Secure configuration | 8 |
| Gaps | 9 |

Primary evidence file: `compliance/evidence/verification/2026-11-22_production-mode-stack.md` (cited as **V**); for
the move to the BeeSoft Social API, `compliance/evidence/verification/2026-12-02_beesoft-social-api.md` (cited as
**V2**).
Screenshots: `compliance/evidence/screenshots/` (taken with headless Chrome through the production-mode front door).

# 2. Two-step sign-in (MFA) for administrators

| Item | Evidence |
|---|---|
| Setting | `MFA_REQUIRED_ROLE_LEVEL = 40` (Administrators; `project_sentinel/settings/base.py`, passed to the containers from `sentinel.env`); issuer `NITDA-SMTAP` |
| Enforcement | No tokens are issued to an administrator before the second step: the password step returns only a signed challenge (`mfa_setup_required` or `mfa_required`) |
| End-to-end test | 17 of 17 checks passed through the front door (V §2): enrolment, codes, recovery codes, refusals, lockout path, audit events |
| Automated tests | 14 tests in `mfa/tests/` (C-05) |
| At rest | Authenticator secrets encrypted with Fernet under `FIELD_ENCRYPTION_KEY`; recovery codes stored as salted SHA-256 hashes (section 6) |

![The second step at sign-in: an administrator must enter the code from the authenticator app](01-sign-in-second-step.png){width=80%}

![Account & security: two-step sign-in on, recovery codes remaining](account.png){width=90%}

# 3. Role-based access control

The matrix (B-03 Appendix A) is held in the database as one permission row per role and module, created by the
`users` migrations; every API view checks it on the server.

| Module | Viewer (10) | Analyst (20) | Operator (30) | Administrator (40) |
|---|---|---|---|---|
| Alerts | view | view, acknowledge, resolve, dismiss | + manage watchlists | as Operator |
| Analysis | view | view | view, create, edit | + delete |
| Enrichment | view | view, enrich (refused while profiling is off) | view, enrich | view, enrich |
| Flows | view | view | view, initiate, schedule, cancel | as Operator |
| Listening | view | view | view, create, edit | + delete |
| Reporting | view | view, generate, export, download | as Analyst | as Analyst |
| Signals | view | view, enrich | view, create, edit, activate, archive, enrich | + delete |
| System, users and roles, audit log | — | — | — | yes |

Evidence: the permission rows are created by the `users` migrations `0004_create_default_roles`,
`0005_add_schedule_permissions` and `0006_add_alert_permissions`. Automated tests (C-05 §3) show the administrators-only
APIs refusing other roles: `audit/tests/test_audit.py`, `AuditApiTests.test_only_administrators_can_read_the_trail`
(an Analyst is refused the audit trail with HTTP 403); `users/tests/test_security.py`,
`AccountManagementTests.test_only_administrators_list_and_view_accounts` (a Viewer is refused the account list and an
account with HTTP 403), with the guards `test_administrator_cannot_deactivate_themselves` and
`test_last_administrator_role_cannot_be_revoked`.

![User management (administrators only): roles and two-step status per user](users.png){width=90%}

# 4. Audit logging with 12-month retention

| Item | Evidence |
|---|---|
| Coverage | Every sign-in step, every change through the API, every export and download, sign-out (`audit/middleware.py`, `users/views.py`, `mfa/views.py`) |
| Retention | `AUDIT_RETENTION_DAYS = 400`; the code refuses less than 366; daily purge at 02:30 UTC (Django-Q2 schedule "Audit retention purge", V §3) |
| Append-only, database level | PostgreSQL trigger refuses UPDATE, DELETE of rows younger than 365 days and TRUNCATE: each attempt refused (V §3) |
| Tamper evidence | Hash-chained seals every 10 minutes ("Audit seal" schedule); `verify_audit_chain`: "Audit chain intact", 13 events verified; a superuser change made with the trigger disabled was detected ("AUDIT CHAIN BROKEN: seal 1 ... content different") and the chain verified again once restored (V §3) |
| Access | Administrators only (API and console); CSV export, itself audited |

![Audit Log (administrators): sign-in steps and two-step events](audit.png){width=100%}

# 5. Encryption in transit

| Item | Evidence |
|---|---|
| TLS | Terminated by the front door (Caddy; TLS 1.2 and 1.3); production modes: Let's Encrypt, NITDA's certificate files, internal CA, or NITDA's load balancer (`deploy/edge/`) |
| HSTS | `strict-transport-security: max-age=31536000; includeSubDomains` (response headers, V §1) |
| Redirect and cookies | HTTP redirected to HTTPS (`SECURE_SSL_REDIRECT`); secure, HTTP-only cookies |
| Content-Security-Policy and other headers | `connect-src 'self'`, `frame-ancestors 'none'`, `object-src 'none'`, X-Frame-Options DENY, nosniff, Referrer-Policy (V §1); no violation on any console page (V §7) |
| BeeSoft Social API and email | HTTPS from Sentinel to the BeeSoft Social API (`https://social-api.beesoft.com.ng`) and to the email API. The production settings refuse a BeeSoft Social API address that is not `https://`, except localhost or a Docker network alias (test `common/tests/test_production_settings.py`). On BeeSoft's server, TLS ends in the shared front door, which reaches the service over plain HTTP on that server's Docker network; on staging, an optional fallback (`SENTINEL_BEESOFT_SOCIAL_API_INTERNAL`) reaches it the same way. Sentinel no longer connects to the providers (C-08, P1 to P4) itself (CL-42). Implemented and verified locally (V2); not deployed |
| Load balancer to VM | In TLS mode `off`, TLS ends at NITDA's load balancer and the hop from the balancer to the VM is plain HTTP inside NITDA's network (the mode is ITD's choice, B-02) |
| Between containers | Traffic on the internal Docker network is not encrypted: PostgreSQL TLS is off |

# 6. Encryption at rest

| Data | Protection | Evidence |
|---|---|---|
| Authenticator secrets | Fernet (AES-128-CBC with HMAC-SHA256), key `FIELD_ENCRYPTION_KEY` (generated on the server, root-only settings file) | Stored values begin with Fernet's version marker and are unreadable without the key; test "secret is encrypted at rest" (C-05) |
| Passwords | PBKDF2-SHA256 (Django) | Stored values begin `pbkdf2_sha256$` |
| Recovery codes | Salted SHA-256 hashes | `mfa_recovery_codes.code_hash` |
| Backups | age (X25519 + ChaCha20-Poly1305) to the backup custodian's public key; in production from the first backup | `sentinel-20261122T202614Z.dump.age`; restore test passed with the key and refused without it (V §4) |
| Database volume | Disk encryption of NITDA's VM (hosting requirement, B-02) | To be confirmed by NITDA ITD on the production VM |

# 7. NDPA 2023 controls

| Control | Configuration | Evidence |
|---|---|---|
| Data minimisation | AI prompts carry post text and platform only, with no author handle and no Sentinel identifier. Since CL-45 the BeeSoft Social API removes the social data provider's "@author on X" (or Instagram) title, and Sentinel drops such a leading line before any AI request, also for posts stored earlier. **Correction:** until CL-45 that title, stored at the start of the post text, carried the handle to the AI provider inside the text (D-05 version 1.0 said the handle was never sent). Alert emails carry no post text or author | Tests in `integrations/tests/test_ai_analysis.py` and `flows/tests/test_enrichment_gate.py` (C-05); 0 of 427 posts collected through the service began with an author line (V2 §3). Not deployed: staging runs the earlier release |
| Profiling off until the DPIA approves it | `ENRICHMENT_ENABLED = False` (default); flows skip enrichment; "Enrich Signal" refused (HTTP 409). The BeeSoft Social API also refuses scraping for every client (not granted to any client key) | Tests (C-05); D-06; a scraping request answered 403 `capability_disabled` (V2 §2) |
| Retention | `DATA_RETENTION_DAYS` (0 until the DPO sets the period; proposed 180); daily purge 03:00 UTC; `purge_collected_data --dry-run` | Tests; schedule "Collected data retention purge" (V §3) |
| Erasure and objection | `erase_author --platform --handle [--suppress]`: posts, flags, enrichment and reports naming the author deleted; suppressed authors never collected again, nor passed to the AI; audited | Tests (C-05) |
| Sensitive data and fairness | AI used for aggregates and human-reviewed alerts; fairness evaluation | B-05, C-05 §6 |
| Integration service and stored provider data | The BeeSoft Social API (BeeSoft, NITDA's processor for the service; C-08 P0) stores nothing: no database, no cache, no payload logs; its logs hold metadata only. New posts and articles keep only the service name and the request ID, not the provider's raw record (CL-45) | V2 §3 (stored raw data) and §4 (156 log lines, metadata only: no search term, text, prompt or key) |
| Breach notification | 24 hours to NITDA (contract), 72 hours to the NDPC (NITDA as controller) | D-12 |
| DPIA | Draft for the NITDA DPO | D-06 |

# 8. Secure configuration

- `project_sentinel.settings.production`: DEBUG off; secrets only from the environment; allowed hosts restricted;
  `check --deploy` must pass with no warning for a release to proceed (V §1).
- Containers: non-root, read-only file systems and no capabilities for the API, worker, console, gateway, backup and
  database (CL-36); the edge, which binds ports 80 and 443, is the stated exception; privilege escalation blocked; CPU
  and memory caps (`deploy/compose.yaml`).
- Rate limits: sign-in 10/min, two-step 10/min, other unauthenticated calls 30/min (HTTP 429 beyond).
- Secrets: root-only `sentinel.env` (0600) on the server; none in code or images; the shipped bundle scanned with
  Gitleaks: no leak (C-03; again on 2 December 2026). From the integration release Sentinel holds the BeeSoft Social
  API's client key and the email key, and no provider key; the provider keys are held by the BeeSoft Social API on
  BeeSoft's server (C-08 P0).
- Security patches after the dependency scans: Django 6.0.10, DRF 3.18.3, Next.js 16.4.6 and console packages (C-03).
- Dependencies: the providers' client libraries and the packages only they required (14) were removed from the API
  image on 2 December 2026 (C-04); pip-audit found no known vulnerability in its 38 packages. The console has one
  critical dependency finding (`cross-spawn`; fix available, not yet applied: C-03 section 6).

# 9. Gaps (planned; B-03 §7)

Two-step sign-in for every role (a setting, NITDA decision); least-privilege database role; inactivity time-out;
refresh token in an HttpOnly cookie; pull-request review, and CI of the scans and of the console (Month 2; the back
end's CI runs its checks and tests since 2 December 2026); disk encryption and network protection on
NITDA's VM; the independent VAPT (D-02); audit records of reads and author searches, which are not recorded today
(D-06 M6).

The organisational NDPA controls are set out in D-06 and are not yet in place: the lawful basis (M2), the privacy
notice (M1), the transfer basis and processor agreements (M13), including the NITDA–BeeSoft processor agreement for
the BeeSoft Social API and the DPO's decision on production data in transit through Finland (D-06 R15; B-03 P16), and
the data-subject request procedure (M9). Records stored before CL-45 keep the provider's raw record until
`manage.py scrub_integration_history` is applied (not applied anywhere; only on request, after a backup), and their
post text keeps the author line, which Sentinel drops before any AI request (D-06).

# Inputs needed

- NITDA ITD: confirmation of disk encryption on the production VM (section 6).
- NITDA: decision on two-step sign-in for every role (section 9).
