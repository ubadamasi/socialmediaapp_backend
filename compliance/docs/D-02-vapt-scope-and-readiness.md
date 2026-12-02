---
ref: D-02
title: VAPT Scope and Readiness Statement
item: "Independent VAPT report with critical and high findings fixed and re-tested"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: Restricted
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Integration points are the BeeSoft Social API and the email API; the service is out of the tester's scope unless BeeSoft agrees, and BeeSoft provides its C-03 evidence; a test client key with low limits for flows run during the test; evidence and readiness as at 2 December 2026; values still to be supplied left to their owners instead of bracketed placeholders; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# Purpose and scope

Checklist item D-02 (DSGF ref Ph3 B) requires an independent vulnerability assessment and penetration test (VAPT)
before go-live, with critical and high findings fixed and re-tested. It is commissioned from a certified tester agreed
with ITD, by BeeSoft or by NITDA as ITSA&G and Procurement decide (A-01 ToR Clarification and Proposed Contract
Addendum, clause AD-5.1); the Desk Officer confirms the tester and the scope with ITSA&G and verifies closure.

This document is not the VAPT report. It proposes, for ITSA&G's agreement before the test is commissioned:

- the software class and the verification level that follow from NITDA's testing framework;
- the tester and its independence;
- what is tested and what is not;
- the rules of engagement, test accounts, test data, environment and timing;
- reporting, remediation times and re-test;
- the internal evidence already available, and BeeSoft's readiness to start.

The VAPT report, BeeSoft's remediation record and the re-test report are submitted under D-02 when they exist, named
by the checklist's rule (`NITDA-ITD-DSGF-ENG-NSMTAP-2026_D-02_v<version>`).

| D-02 element (checklist) | Section |
|:---------------------------------------------|:------------------------------------------------|
| Independent VAPT; commission a certified tester agreed with ITD | Tester and independence |
| Desk Officer: confirm the tester and scope with ITSA&G | Proposed software class; Scope; Out of scope; Approach |
| VAPT report | Reporting and re-test |
| Critical and high findings fixed | Remediation times |
| Re-test report; Desk Officer verifies closure | Reporting and re-test |
| Before go-live | Environment; Timing; Readiness |
| Supporting: rules, accounts, data | Rules of engagement; Test accounts; Test data |
| Supporting: internal evidence (C-03, B-03) | Evidence available before the VAPT |

# The requirement and NITDA's testing framework

The DSGF text is not public. The checklist is the source for D-02. NITDA's public instruments that cover the same
ground (research notes, `compliance/research/references.md` §1) are the three guidelines of the National Software
Quality Assurance Framework, signed on 14 July 2026, each taking effect on a date NITDA issues:

- **Software Testing Organisations Licensing Guideline.** Software is scored from 1 to 5 on five dimensions. Class A
  is 18-25 points or any dimension at 5; Class B is 11-17 points with no dimension at 5; Class C is 5-10 points with no
  dimension above 3. Some systems are Class A automatically. The software owner declares a presumptive class, which
  NITDA may change; there is a 30-day appeal window and the class is reviewed annually (s.12). NITDA keeps a public
  register of licensed testing organisations (s.16).
- **Software Testing Guideline.** Security is verified against OWASP ASVS Level 3 (Class A), Level 2 (Class B) or
  Level 1 (Class C) (s.15). SAST and SCA are required for all software; DAST and secrets scanning for Class B and
  above; IAST, API fuzzing and structured penetration testing for Class A (s.16). A licensed software testing
  organisation (LSTO) tests and certifies software before it is deployed for operational use. Acceptance requires the
  software to be free of critical or high-risk defects. Test data should be anonymised, pseudonymised or synthetic
  where practicable. The LSTO submits its test documentation to NITDA (s.14). Certification is renewed after
  significant changes (s.8, s.18).
- **Guidelines for Clearance of IT Projects 2026** (separate instrument): the implementer may not also be the quality
  assurance firm (s.8.1(d)). BeeSoft applies the same principle to the VAPT.

Where the checklist, ITD's instructions and these guidelines differ, ITD's instruction prevails (ITD to confirm).

# Proposed software class

## Automatic Class A triggers

| Trigger (Licensing Guideline) | Applies? | Reason |
|:--------------------------------|:--------|:--------------------------------------------------------------|
| Safety-critical | No | Decision support only; no automated action on a person or a physical process; alerts are reviewed by analysts |
| Critical national information infrastructure, including election systems | No (NITDA to confirm) | Not designated as such, to BeeSoft's knowledge |
| Large-scale financial system | No | No financial processing |
| National security system (military, intelligence, law-enforcement critical systems) | No (NITDA to confirm) | An analytics platform for NITDA's planning and decision-making, used by NITDA staff; not operated by or for a military, intelligence or law-enforcement body |
| Mass public service for more than 5 million citizens | No | Internal users only |

## Dimension scores (BeeSoft's proposal)

The guideline's descriptors are published for some scores only (Data Sensitivity 3-5; Regulatory 3-4). The other
scores are BeeSoft's judgement, for NITDA to confirm.

| Dimension | Proposed score | Reason |
|:----------------------------|:-------|:---------------------------------------------------------------------------|
| Safety & Criticality | 3 | Outputs inform NITDA's decisions about public discourse. A wrong or missing result can mislead an analyst, but nothing acts on a person automatically and every alert is reviewed. Scored on the high side to be cautious. |
| Regulatory & Compliance | 3 | The NDPA 2023 applies (score 3 is "NDPA"). Score 4 needs NDPA plus GDPR plus industry standards; BeeSoft assumes that GDPR does not apply to NITDA's processing of Nigerian discourse (NITDA Legal to confirm). |
| Architecture & Integration | 3 | Seven long-running containers on one VM; two external services in use: the BeeSoft Social API, BeeSoft's service through which news, social data and AI come from the providers behind it (C-08), and the email API; scraping switched off and refused by the service; no integration with other government systems in this release. |
| Data Sensitivity & Scale | 4 | Public posts with handles and display names; post text may reveal political opinions, religion or ethnicity (sensitive under NDPA s.65). Over a retention period the distinct authors may exceed 100,000 (score 4: "more than 100,000 user profiles"). No biometric or health data. Not classified government data (score 5): A-09 Data Inventory, Classification and DPIA Screening proposes Level 2, "Sensitive" (Level 3 if the DPO so judges), not Level 4, "Classified"; the DPO decides. |
| Performance & Availability | 2 | Internal users; 99.5% monthly availability; RTO 4 hours; no real-time public service. |
| **Total** | **15** | **Class B** (11-17, no dimension at 5) |

The result moves to Class A if NITDA scores any dimension at 5 (for example, if the DPO classifies the data as
classified government data, or ITD regards the platform as an intelligence or law-enforcement system), or if the total
reaches 18.

## Proposal

- **Presumptive class: B.** NITDA, as the software owner, declares the presumptive class; BeeSoft proposes it. NITDA's
  licensing function may change it.
- **Verification level: OWASP ASVS 5.0.0, Level 2.**
- Because the platform processes sensitive personal data, BeeSoft proposes that the VAPT also includes two Class A
  methods: **structured penetration testing** (the checklist's VAPT needs it anyway) and **API fuzzing** of the 94
  OpenAPI paths. IAST is not proposed unless NITDA sets Class A.
- If NITDA sets Class A: ASVS Level 3 and IAST are added. The effect on time and cost is recorded through C-02 Change
  Log.

| Method (Testing Guideline s.16) | Required for | How it is covered for Sentinel |
|:-------------------------------|:-------------|:----------------------------------------------------------|
| SAST | All classes | Internal, every release: Bandit, Semgrep (C-03 Secure Development Evidence) |
| SCA | All classes | Internal, every release: pip-audit, npm audit, Grype over the release SBOMs (C-03, C-04 SBOM Report) |
| DAST | Class B and above | Internal: OWASP ZAP baseline and signed-in API scan of a release-candidate stack (C-03); external: by the tester |
| Secrets scanning | Class B and above | Internal: Gitleaks over the bundle a deploy ships (C-03) |
| Vulnerability assessment and penetration testing | Penetration testing: Class A; VAPT: checklist D-02 | The VAPT (this scope) |
| API fuzzing | Class A | Proposed in the VAPT |
| IAST | Class A | Only if NITDA sets Class A |
| Testing of AI | Listed in the guideline | Evaluation in B-05 AI Governance and C-05 Test Report; prompt-injection checks in the VAPT scope |

# Tester and independence

- The VAPT is commissioned from a **licensed software testing organisation on NITDA's public register**, agreed
  with ITD before the contract is placed. The candidates are drawn from that register; the Desk Officer and ITD agree
  the shortlist.
- **Appointing party.** ITSA&G and Procurement decide whether BeeSoft or NITDA appoints and pays the tester (A-01
  clause AD-5.1; A-06 BOQ line F2). The independence and reporting rules below apply either way.
- **Independence.** The tester is not BeeSoft, a BeeSoft affiliate or a BeeSoft sub-contractor, and has not built any
  part of the platform.
- **Qualifications.** The tester's licence number, its testers' certifications and references for similar work, given
  with its proposal.
- **Reporting line.** The tester sends its reports to the Desk Officer and to BeeSoft at the same time. BeeSoft does not
  filter or edit them.
- **Cost.** Paid by the appointing party, as priced in the BOQ (A-06 line F2).
- **Certification.** NITDA to say whether the LSTO's software certification (Testing Guideline) is combined with this
  VAPT or done separately (NITDA's decision).

# Scope

## In scope

| # | Area | What is tested | References |
|:--|:--------------|:------------------------------------------------------------------------------|:--------------|
| 1 | Web console | The Next.js console (16.4.6) and all its pages: Dashboard, Sessions, Flows, Schedules, Signals, Alerts, Analytics, Reports, Deep Trace, Users, Audit Log, System, Account & security. Cross-site scripting, including stored scripting through collected post text and AI output; clickjacking; the Content-Security-Policy; handling of the sign-in tokens in the browser (kept in localStorage); route guards against server-side checks; error handling. Deep Trace is a Phase II capability; its page is a preview with static sample data and no back end (its avatars load from DiceBear in the viewer's browser), and is tested only as part of the console. | B-01 High-Level and Low-Level Design; D-11 User Manual and Training |
| 2 | REST API | The 94 paths in `docs/openapi.yaml` (every implemented route under `/api/v1/`, and `/health/`). Input validation; injection (SQL, command, template); mass assignment; filter, search and pagination abuse; report generation (PDF and CSV); error disclosure; HTTP methods; rate limits; API fuzzing of every operation. | `docs/openapi.yaml`; B-01 |
| 3 | Authentication | Email and password sign-in issuing JWTs (access 1 hour; refresh 1 day; each refresh issues a new refresh token and blacklists the old one); password policy (at least 12 characters; common, numeric and similarity checks); a password change revokes every refresh token, so every session, the current one included, ends when its access token expires (within 1 hour); sign-out revokes the refresh token on the server (`POST /api/v1/auth/logout/`, audited); no inactivity time-out yet (planned). Two-step sign-in (TOTP, RFC 6238): required for Administrators, optional for others; 10 one-time recovery codes; 5 wrong codes lock the step for 15 minutes; challenge tokens signed, valid 5 minutes, invalid after a password change; replay of a used code refused; administrator reset. Rate limits: sign-in 10 per minute per client, two-step 10 per minute, other unauthenticated calls 30 per minute. Account enumeration, brute force, token forgery and lifetime. | B-03 Security Design and Threat Model; D-05 Security and Compliance Evidence |
| 4 | Authorisation and RBAC, including IDOR | Four roles (Viewer 10, Analyst 20, Operator 30, Administrator 40) with module × action permissions. Vertical escalation: each role against every action above it, on every path. Horizontal access (IDOR) between users of the same role on objects identified by UUID: sessions, reports (report generation checks ownership for non-administrators), alerts, signals, flows, schedules, users, audit events. Administrator-only modules (Users, Audit Log, System); the last active administrator cannot be revoked; administrators cannot deactivate themselves. The role claims in the token must not grant anything the server does not check. | Role matrix in D-05; B-03 |
| 5 | Gateway and edge TLS | The edge (Caddy 2.11.9) in the TLS mode NITDA chooses (`auto`, `files`, `internal`, or `off` behind NITDA's load balancer); protocols, ciphers and certificate; HTTP to HTTPS redirect; HSTS. The gateway: `/admin` and `/api-auth` not served (404); 10 MB body cap; security headers (Content-Security-Policy, X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy); `Server` header removed. Trust of `X-Forwarded-For` and `X-Forwarded-Proto` (client-address spoofing against rate limits and the audit trail; the proxy count the API trusts is `SENTINEL_NUM_PROXIES`: 2 by default, 3 behind NITDA's load balancer in mode `off`). | `deploy/gateway/Caddyfile`; `deploy/edge/` |
| 6 | Container and host configuration on the production VM | The stack as configured by `deploy/compose.yaml` and `deploy/compose.standalone.yaml`: the containers (api, worker, migrate, web, gateway, backup, db) run with read-only file systems (writable `/tmp`; the database also its data volume and socket folder), no privilege escalation and all Linux capabilities dropped, and as non-root users; the edge (which binds ports 80 and 443) runs as root with only that capability and a writable certificate store, which the tester should assess; memory and CPU caps; only the edge publishes ports. The host: operating-system hardening against NITDA's baseline, SSH, firewall, Docker daemon, permissions of `/opt/sentinel/state` (root only) and `/opt/sentinel/backups`, time synchronisation, patch level. Reference: CIS benchmarks for Docker and the operating system (proposed). | D-07 Technical Documentation; D-12 Operational Readiness Pack |
| 7 | Secrets handling | `sentinel.env` (root only, mode 0600); secrets generated on the server, or (the BeeSoft Social API client key and the email keys) sent by the deploy command into a root-only file, merged, then deleted; never in images, code or logs (image layers; log content: the API's access log never carries headers, the HTTP client libraries log at warning level only, and the client of the BeeSoft Social API never logs request bodies or the key); the platform holds no provider key (BeeSoft holds those in the service); the bundle script refuses `.env`, key and database files; `FIELD_ENCRYPTION_KEY` for the two-step secrets. | `deploy/lib.sh`; `deploy/make_bundle.sh`; C-03 (Gitleaks) |
| 8 | Backup encryption | Nightly dumps encrypted with `age` (X25519) to an offline public key, from the first dump (the public key is set at installation); the plain copy removed; file permissions; restore refused without the private key; the key-custody procedure. A test key pair is used for the test, never the production private key. | `deploy/backup/`; D-12 |
| 9 | Third-party integration points | Outbound calls to the BeeSoft Social API (BeeSoft's service for news, social data and AI; C-08 P0) and to the email API (Resend). The tester confirms that no route reaches enrichment while the switch is off, including the signal page's "Enrich Signal" action (refused with HTTP 409 while the switch is off, and tasks queued earlier are skipped: defect KD-02 in C-01, fixed on 22 November 2026); the BeeSoft Social API also refuses scraping for every client key (HTTP 403). TLS verification (production settings refuse a service address other than `https://`, except localhost or a Docker network alias); handling of the client key (a bearer token, never logged); data minimisation (AI prompts carry post text and platform only, without the author line the social data provider put in the text, C-02 CL-45; alert emails carry no post text and no author); handling of hostile content arriving through the service (scripts in post text, CSV formula cells, PDF markup); prompt injection through post text into the AI steps (to skew sentiment or content flags); behaviour when the service errors, times out (75 s for news and social, 330 s for AI) or refuses a request for its limits: neutral errors that name no provider. The platform accepts no inbound calls from the service. | `integrations/`; B-05 |
| 10 | Audit trail integrity | The audit trail cannot be changed through the application. The database refuses updates of audit events (except detaching a deleted user's account, all else unchanged), deletion of events younger than 365 days, truncation, and any update or deletion of seals. The hash chain (`manage.py verify_audit_chain`) detects events changed, removed or inserted after sealing. | D-05; D-12 |

## Out of scope

- **The BeeSoft Social API** (BeeSoft's service on BeeSoft's server at Hetzner, Helsinki; C-08 P0), unless BeeSoft agrees
  in writing to include it, with rules of its own: it serves Sentinel staging as well as NITDA production, and shares
  its server with other BeeSoft systems. The platform's use of it is in scope (row 9). BeeSoft provides the evidence for
  the service under C-03: its security scans of 2 December 2026 (counts in the pack; the raw results stay in its
  repository and are available on request) and its automated tests (1,197 passed).
- **Third-party provider platforms**: the providers behind the BeeSoft Social API (C-08, P1 to P4), Resend, X,
  Instagram, Let's Encrypt, DiceBear, and the registries used at build time. Nothing is tested on their systems beyond
  the platform's normal calls. Testing them would breach their terms.
- **NITDA's wider network and other NITDA systems**, including NITDA's load balancer or web application firewall,
  unless NITDA adds them (NITDA's decision).
- **BeeSoft's staging server** (BeeSoft's infrastructure in Finland, shared with other BeeSoft systems, and not
  configured as production).
- **Denial of service and load testing.** Performance is covered by D-03 Performance and Load Test Report. Brute force
  only as far as needed to confirm rate limits and lockouts.
- **Social engineering and physical security**, unless NITDA asks for them (NITDA's decision).
- **The enrichment back end** (author profiling, Deep Trace's back end), switched off platform-wide until the DPO
  approves it in the DPIA (D-06 DPIA). If it is switched on later, it is tested then (E-05).
- **The AI model itself** (the AI provider's, behind the BeeSoft Social API; C-08 P1). The platform's use of it is in
  scope (row 9).
- **A full source-code review.** SAST covers the code (C-03). The tester may read the code in the NITDA repository
  (D-08 Source Code and Asset Deposit Plan) to confirm or explain a finding.

# Approach

- **Grey box.** The tester receives: the OpenAPI file (94 paths); the role matrix; B-01; B-03; C-03 results; D-07; one
  or more test accounts per role; read access to the code for confirming findings; and a configuration review of the
  VM with a read-only account or guided by NITDA's VM administrator, as ITD decides.
- **Standards.** OWASP ASVS 5.0.0 Level 2 for the verification; OWASP Top 10; CVSS for severity (version stated in the
  report). ASVS chapters that do not apply are stated as such (for example V10 OAuth and OIDC, and V17 WebRTC: the
  platform uses neither).
- **Each finding** names the ASVS requirement it fails.

# Rules of engagement (proposed)

1. **Authorisation.** No testing before a written authorisation signed by NITDA (as system owner) and by BeeSoft. It
   names the tester, the targets (the production hostname and the VM), the dates and hours, the tester's source
   addresses and the contacts.
2. **Window.** The dates and hours (WAT) the authorisation sets. Changes agreed in writing.
3. **Targets.** Only those named. No other NITDA asset.
4. **Not allowed.** Denial of service; destroying data the tester did not create; social engineering; physical tests;
   attacks on the BeeSoft Social API (unless BeeSoft agrees: see *Out of scope*) or on the providers behind it;
   collecting real personal data other than through the agreed flows of rule 5; taking any data beyond what proves a
   finding.
5. **Flows that call the BeeSoft Social API.** Run only with a client key BeeSoft issues for the test, with low rate
   limits and daily quotas (proposed), and with keywords agreed with NITDA. Keywords must not target real people.
6. **Rate limits and lockouts.** Tested on the test accounts within volumes agreed in advance.
7. **Stop and call.** The tester stops and calls the BeeSoft and NITDA contacts named in the authorisation at once if:
   a finding allows remote compromise or access to data; the service degrades; real personal data is found; anything
   falls outside the scope. Critical findings are reported within 24 hours of discovery (proposed), not only in the
   final report.
8. **Communication.** Named contacts on both sides; findings sent only through the secure channel the authorisation
   names.
9. **Data handling.** Findings and evidence are confidential, stored encrypted, shared only with NITDA and BeeSoft, and
   destroyed 90 days (proposed) after the re-test report unless NITDA says otherwise.
10. **Credentials.** Test passwords delivered separately from user names; the tester enrols two-step sign-in itself.
    The accounts are disabled after the re-test.
11. **Host access.** A read-only account or a guided review, as ITD decides; any account is created by NITDA's VM
    administrator and removed after the re-test.
12. **Records.** The platform's audit trail records the tester's sign-ins, changes and exports; these records cannot be
    deleted. If the production VM is used, they are exported to the VAPT evidence before the database is reset for
    go-live (see *Environment*).
13. **Changes during the window.** No deployment except agreed fixes, each logged.
14. **Legal.** Non-disclosure agreement; liability and insurance as contracted with the tester.

# Test accounts

Created by the platform administrator in the console (Users) before the window, on a mail domain the tester controls
(named in the authorisation). Passwords are delivered out of band.

| Account | Role | Two-step sign-in | Purpose |
|:----------------------|:----------------|:----------------|:------------------------------------------------------|
| `vapt-viewer-1` | Viewer | Not enrolled | Read-only use; attempts at every higher action |
| `vapt-analyst-1` | Analyst | Enrolled (optional for this role) | Reports, exports, alert review; two-step for a non-administrator; owner of the main synthetic data |
| `vapt-analyst-2` | Analyst | Not enrolled | Horizontal access (IDOR) against `vapt-analyst-1`'s sessions and reports |
| `vapt-operator-1` | Operator | Not enrolled | Flows, schedules, keyword watchlists |
| `vapt-admin-1` | Administrator | Required | Users, roles, Audit Log, System; two-step reset of another user |
| `vapt-admin-2` | Administrator | Required | Administrator-to-administrator actions; the last-administrator and self-deactivation rules |
| `vapt-disabled-1` | Analyst, deactivated | — | Sign-in and token use refused after deactivation |

# Test data

The data loaded for the test is synthetic. If flows are run through the BeeSoft Social API during the test (rule 5
above), they collect real public posts from the providers behind it; this is kept to the few runs needed, and the
database reset before go-live removes them.

```
bash dc.sh manage seed_load_data --yes --sessions 100 --posts-per-session 2000 \
     --owner vapt-analyst-1@<test mail domain>
bash dc.sh manage seed_load_data --yes --sessions 20 \
     --owner vapt-analyst-2@<test mail domain>
```

The volumes (100 and 20 sessions, 2,000 posts per session) are proposed.

The command creates listening sessions with their flow executions, posts, news articles, signals, analysis results
and alerts. Every record is marked synthetic (names, IDs and handles start with "loadtest") and none is about a real
person. Each run stamps the IDs it creates, so the second run adds to the first without clashes.
`bash dc.sh manage seed_load_data --delete --yes` removes the sessions it created. The command is for test
stacks only; on the production VM it is used only before go-live, and the database is reset afterwards.

Alerts during the test go only to the tester's mailbox (`ALERT_NOTIFICATION_EMAILS` set to it).

# Environment

**Proposed: the production VM, before go-live**, with the release candidate installed by the deploy kit exactly as for
go-live (Sentinel's own edge, the TLS mode NITDA chose, `project_sentinel.settings.production`, encrypted backups), no
users other than the test accounts, and synthetic data only. This tests the real host and network path.

- BeeSoft asks ITD to confirm in writing that installing the release candidate on the production VM for the VAPT, with
  synthetic data and no users, is not a deployment for operational use, which needs the signed DS Clearance Certificate
  (ITD's decision).
- After the re-test, and before go-live, the database is reset: the test accounts, the synthetic data and the test
  window's audit records are removed with it (the audit records are exported to the VAPT evidence first). The steps are
  in E-01 Go-Live Plan and Deployment Record.
- **Alternative**, if ITD prefers: a second VM on NITDA's infrastructure with the same specification, installed with
  the same kit, plus a configuration review of the production VM.
- BeeSoft's staging server is not used for the VAPT.
- The VM reaches the BeeSoft Social API through its outbound HTTPS rule (B-02), with the test client key of rule 5,
  not the production client key.

# Timing

The VAPT is the external part of the Month 5 security audit (checklist C-03). Calendar dates follow from the contract
start date, which BeeSoft has still to supply. The durations below are proposed.

| Step | When (proposed) | Owner |
|:------------------------------------------------------|:------------------------|:----------------------|
| ITSA&G agrees the class, the scope and the tester | Month 4 | Desk Officer, ITSA&G |
| The appointing party commissions the tester; the authorisation is signed | Month 4 | BeeSoft, NITDA |
| Readiness confirmed in writing (checklist below) | Month 5, week 1 | BeeSoft |
| Testing window (10 working days) | Month 5, weeks 1-2 | Tester |
| VAPT report | Within 5 working days of the window | Tester |
| BeeSoft's remediation plan | Within 3 working days of the report | BeeSoft |
| Fixes deployed | Critical 7 days, high 14 days | BeeSoft |
| Re-test of critical and high findings | Month 6, week 1 | Tester |
| Re-test report to the Desk Officer | Month 6, week 2 | BeeSoft |

UAT sign-off (D-04) should be on the release that includes the VAPT fixes, or the fixes are re-checked by UAT
afterwards (C-06 User Acceptance Test Plan and Scripts).

# Remediation times (proposed)

Days are calendar days from the date of the VAPT report, to a fix deployed on the test environment and ready for
re-test.

| Severity (tester's rating) | Fix within | Re-test | Before go-live |
|:-----------------|:-------------|:--------------------------------------|:------------------------------------------|
| Critical | 7 days | Required | Must be closed |
| High | 14 days | Required | Must be closed |
| Medium | 30 days | At the annual VAPT, or earlier on request | Fixed, or a dated plan accepted in writing by the Product Owner |
| Low | Next release | At the annual VAPT | Fixed, or listed as known |

- No critical or high finding may be open at go-live. This follows the Testing Guideline's acceptance criterion (free
  of critical or high-risk defects) and the checklist.
- Only medium and low findings can be accepted as risks, by the Product Owner in writing, recorded against the finding.
- Every fix is a release under E-05 Change and Release Management, Annual VAPT Re-test and SBOM Refresh, with its
  tests, scans and SBOM, and names the finding it closes.

# Reporting and re-test

The VAPT report contains: a summary for management; scope, method, dates and tools; the class and ASVS level; every
finding with severity, CVSS vector, ASVS requirement, affected component, evidence, steps to reproduce and
recommendation; what was tested and found sound; residual risk. The tester's test documentation follows the Testing
Guideline (s.14): test plan, test design with a traceability matrix, test environment, execution, defect management,
reporting and closure.

BeeSoft's remediation record lists each finding with its owner, fix, release version and date.

The re-test report gives each critical and high finding's status (closed or open), the evidence and the date, signed
by the tester.

The Desk Officer receives all three through the single channel and verifies closure with ITSA&G.

# Evidence available before the VAPT

Implemented and verified on a local production-mode stack (Sentinel's own edge, PostgreSQL 16, all seven services healthy, installed
with the real deploy kit functions) on 22 November 2026. Not yet verified on the production VM. The move to the BeeSoft
Social API (C-02 CL-42 to CL-50) was implemented and verified locally on 1-2 December 2026
(`compliance/evidence/verification/2026-12-02_beesoft-social-api.md`); it is not yet deployed.

| Evidence | Where | Status (2 December 2026) |
|:----------------------------------------------|:------------------------|:----------------------------------------------------|
| Security design and threat model | B-03 | Submitted with this pack |
| SAST: Bandit, Semgrep | C-03; `compliance/evidence/security/2026-11-22/`, `compliance/evidence/security/2026-12-02/` | Run on 22 November and 2 December 2026; findings and their review: see C-03 |
| Dependency scans: pip-audit, npm audit | C-03 | The first scans found advisories against Django 6.0, Django REST framework 3.16.1 and the console's packages (see C-03). Fixed on 22 November 2026 by upgrading to Django 6.0.10, Django REST framework 3.18.3, Next.js 16.4.6, axios, zod and dependent packages. On 2 December 2026: pip-audit found no known vulnerability in the back end's 38 packages; npm audit found 1 critical in a transitive dependency of the console (`cross-spawn`), with a fix available, not yet applied. Re-scan of the release candidate: readiness item 2. |
| Image scans (Grype over the SBOMs), secrets scan (Gitleaks), DAST (OWASP ZAP baseline and signed-in API scan) | C-03 | See C-03. On 2 December 2026 the api image was scanned again (no critical or high match in it has a fix) and Gitleaks found nothing in the shipped bundle; DAST and the other images were not re-run |
| Automated tests | C-05 Test Report | 322 backend tests pass (2 December 2026); the console's TypeScript check was clean (22 November 2026) |
| Two-step sign-in end to end, through the front door | D-05 | 17 of 17 checks passed |
| Audit trail: database refuses update, delete and truncate | D-05 | Implemented and verified |
| Audit trail hash chain | D-05 | Implemented: seals every 10 minutes, `verify_audit_chain` |
| Backup encryption and restore test | D-12 | Implemented and verified: restore passed with the key, refused without it |
| SBOMs (CycloneDX, six images) | C-04; D-09 Final SBOM | Produced by every deploy |
| Performance and load | D-03 | See D-03 |
| BeeSoft Social API (out of the tester's scope unless BeeSoft agrees) | C-03 (counts only); the service's own repository | Scanned on 2 December 2026 (SAST, dependency, image and secrets scans; SBOM); 1,197 automated tests pass; raw results available from BeeSoft on request |

# Readiness

BeeSoft will start the VAPT only when every item below is done, and will confirm this in writing to the Desk Officer.
As at 2 December 2026, BeeSoft is **not yet ready**: items 1, 2, 4-7, 9 and 10 are open (item 2 because of the console's
dependency finding of 2 December 2026); item 3 is done for the current code and is repeated on the fixed candidate;
item 8 is ready in draft;
item 11 is done except for the Deep Trace preview (KD-01), on which BeeSoft and the Product Owner decide.

| # | Readiness item | Status | Owner |
|:--|:--------------------------------------------------------------------|:--------------|:-------------------|
| 1 | Release candidate fixed: committed in both repositories; bundle without `-dirty`; its version recorded | Open | BeeSoft |
| 2 | Security scans re-run on the release candidate (C-03) with no open critical or high finding, or each accepted in writing | Open. The scans of 2 December 2026 found 1 critical in a transitive dependency of the console (`cross-spawn`), with a fix available, not yet applied; none critical or high from the back end's code, dependency and secrets scans; the image findings without a fix await ITSA&G's written acceptance (C-04); DAST last run on 22-23 November 2026. Repeat on the candidate | BeeSoft, ITSA&G |
| 3 | Automated tests pass on the release candidate | Done for the current code (322 tests, 2 December 2026); repeat on the candidate | BeeSoft |
| 4 | Class, scope and tester agreed by ITSA&G | Open | Desk Officer, ITSA&G |
| 5 | Authorisation signed | Open | NITDA, BeeSoft |
| 6 | Environment ready: release candidate installed by the kit; TLS mode set; backups encrypted | Open | NITDA ITD, BeeSoft |
| 7 | Synthetic data loaded; test accounts created; credentials delivered | Open | BeeSoft, NITDA platform administrator |
| 8 | Documents given to the tester (OpenAPI file, role matrix, B-01, B-03, C-03, D-07) | Ready in draft | BeeSoft |
| 9 | Contacts, stop-and-call procedure and secure channel confirmed | Open | NITDA, BeeSoft, tester |
| 10 | A client key of the BeeSoft Social API for the test, with low rate limits and daily quotas, or none (no flows run); alert emails to the tester's mailbox | Open | BeeSoft (client key); NITDA platform administrator (alert recipients) |
| 11 | Known defects with a security or data-protection effect fixed in the release candidate, in particular KD-02 ("Enrich Signal" ignored the enrichment switch) and KD-10 (sign-out did not revoke the refresh token) (C-01 Monthly Progress Report No. 1) | Done for KD-02 and KD-10 (fixed on 22 November 2026). The Deep Trace preview (KD-01: real public figures' names with illustrative "threat levels"; avatars from DiceBear) is kept as it is; BeeSoft recommends changing it; decision: BeeSoft and the Product Owner | BeeSoft; Product Owner |

# Inputs needed

- ITD: which instrument prevails where the checklist and the public guidelines differ.
- NITDA: confirmation of the automatic-Class-A triggers and its presumptive class; NITDA Legal: whether GDPR applies.
- Desk Officer and ITD: the shortlist of licensed testing organisations; the chosen tester: its licence number, its
  testers' certifications and references.
- ITSA&G and Procurement: whether BeeSoft or NITDA appoints and pays the tester (A-01 clause AD-5.1), and the cost of
  the VAPT as priced in the BOQ (A-06 line F2).
- NITDA: whether LSTO certification is combined with the VAPT.
- ITD: NITDA's host-hardening baseline and whether CIS benchmarks are used; the configuration-review method for the VM
  (read-only account or guided review).
- NITDA: whether its load balancer or web application firewall, social engineering or physical tests are added.
- For the authorisation: NITDA's signatory, the production hostname, the VM, the dates and hours, the tester's source
  addresses, the BeeSoft and NITDA contacts, the secure channel, the test mail domain and the tester's mailbox; and
  agreement of the proposed critical-finding notice time (24 hours), evidence retention (90 days) and legal terms.
- BeeSoft: whether the BeeSoft Social API is brought into the tester's scope (with its own rules), and the client key
  for the test with low limits (readiness item 10).
- Agreement of the proposed synthetic-data volumes (100 and 20 sessions, 2,000 posts per session).
- ITD: whether the production VM may be used before go-live for the VAPT.
- BeeSoft: the contract start date; agreement of the proposed testing window (10 working days), report time (5 working
  days) and remediation-plan time (3 working days).
- BeeSoft: the version of the release candidate.
