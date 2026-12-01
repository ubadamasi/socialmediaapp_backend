---
ref: E-05
title: Change and Release Management, Annual VAPT Re-test and SBOM Refresh
item: "Annual VAPT re-test and SBOM refresh; changes through Change and Release Management"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# Purpose and scope

Checklist item E-05 (DSGF 7): after go-live, changes go through Change and Release Management; the VAPT is repeated and
the SBOM resubmitted every year. BeeSoft supports the re-tests and resubmits the SBOM; the Desk Officer calendars the
dates and submits changes to ITD (5 working days).

This document sets the procedure every change to the production platform follows, the release checklist, the handling
of emergency changes, and the annual calendar. It applies to BeeSoft while it supports the platform (A-08
Post-Deployment Support Model, Service Levels and Warranty) and is written so that NITDA ITD can apply it after
handover. Production is NITDA's infrastructure in Nigeria; BeeSoft's staging server is used to test releases, never as
production.

| E-05 element (checklist) | Section |
|:--------------------------------------------------|:------------------------------------------|
| Changes through Change and Release Management | Principles; Kinds of change; Procedure; Release checklist; Emergency changes |
| Desk Officer: submit changes to ITD (5 working days) | Procedure, step 3 |
| Annual VAPT re-test; BeeSoft supports re-tests | Annual calendar |
| SBOM refresh; resubmit the SBOM annually | Release checklist; Annual calendar |
| Desk Officer: calendar the dates | Annual calendar |

# Principles

1. **Notice before change.** Any change to scope, design, hosting, data categories or integrations is notified to the
   Desk Officer in writing before it is implemented; ITD may re-assess it (checklist Section 1, rule 6).
2. **Everything is logged.** Every change, of every kind, gets an entry in C-02 Change Log with its impact.
3. **Single channel.** Requests and notices go through the Desk Officer.
4. **No untested release.** Every release passes the release checklist below, including its SBOM.
5. **AI changes are evaluated first.** No change of model or prompt reaches production before the AI evaluation has
   been run and submitted (B-05 AI Governance).
6. **Certification follows significant change.** NITDA's Software Testing Guideline (s.8, s.18) requires software
   certification to be renewed after significant changes: to the architecture, integrations, hosting environment,
   security architecture, data classification or functionality. Such a change also triggers a re-test by a licensed
   testing organisation, not only the annual one.

# Kinds of change

| Kind | Examples | Approval | Notice to ITD |
|:----------|:--------------------------------------------------|:----------------------------|:----------------------------|
| Standard (low risk, from a list the Product Owner approves once [standard-change list]) | The monthly maintenance release (A-08 Post-Deployment Support Model, Service Levels and Warranty, section 7.1: updated dependencies and base images, no change of behaviour); container sizes within the VM; host operating-system patches (NITDA ITD, under its own policy) | Covered by the approved list; logged in C-02 | Monthly summary through the Desk Officer |
| Normal | New features; defect fixes that change behaviour; configuration that changes behaviour; major-version upgrades; any change of AI model or prompt; anything that touches scope, design, hosting, data categories or integrations | Product Owner; ITD for material changes; the DPO when personal data or the DPIA is affected | Before implementation (Procedure, step 3) |
| Emergency | A fix for a P1 incident; a critical vulnerability under active attack; a provider model shutdown that stops AI analysis. A P2 goes through a workaround or a standard change where possible (Emergency changes) | The Product Owner or a named delegate, before the deployment (A-08, section 4.6) | Desk Officer told within 24 hours; the written change request follows in C-02 within 2 working days |

A change is **material** when it touches scope, design, hosting, data categories or integrations, or is a significant
change under principle 6. Material changes always go to ITD.

# Procedure

| Step | What happens | Who | Output |
|:----------|:------------------------------------------------------------------------|:----------------|:----------------|
| 1. Request | A change request is raised with the fields below | BeeSoft or NITDA | Change request [CR number] |
| 2. Impact assessment | Within [3 working days]: function; security (threat model, B-03 Security Design and Threat Model); personal data (new data or new processing: DPO; D-06 DPIA); AI (B-05: evaluation plan); hosting and residency (B-02 Hosting Options and Data-Residency Record); integrations and fourth parties (C-08 Sub-contractor and Fourth-Party Provider Disclosure; B-04 Social Platform API Access Plan); operations (D-12 Operational Readiness Pack); cost and time; rollback (are the migrations rollback-safe?); certification renewal needed? | BeeSoft | Assessment attached to the request |
| 3. Submission to ITD | Through the Desk Officer, who submits it to ITD. The checklist gives 5 working days for this step, read here (as in A-08) as ITD's review time. BeeSoft files the request at least [5 working days] before the planned date; if approval comes later, the date moves. Material changes go to ITSA&G for re-assessment. | BeeSoft; Desk Officer | Submission reference |
| 4. Approval | The Product Owner approves every change; ITD approves material changes; the DPO approves changes to personal-data processing. Nothing is implemented before approval (emergency changes: below). | NITDA | Approval recorded in C-02 |
| 5. Build and test | The release checklist below | BeeSoft | Checklist completed |
| 6. Release | `bash deploy/deploy.sh production` in the agreed window, after a backup; smoke tests; deployment record (E-01 Go-Live Plan and Deployment Record) | BeeSoft, witnessed by NITDA ITD | Deployment record |
| 7. Post-release review | Within [5 working days]: did it do what was approved; incidents; rollback; lessons. The C-02 entry is closed; the release's SBOM and scan summary go to the Desk Officer (C-04 SBOM Report). | BeeSoft; Product Owner | Review note |

Change request fields: number; date; requester; title and description; reason; kind (standard, normal, emergency);
components affected; material change (yes or no, and why); personal data affected; AI affected; security impact; cost
and time; planned date and window; test plan; rollback plan; approvals with dates.

# Release checklist

| # | Item | How | Evidence |
|:--|:--------------------------------------------------|:------------------------------------------------|:--------------------------|
| 1 | Version fixed | Committed in both repositories and tagged [tag scheme]; the bundle must not end in `-dirty` | Bundle name |
| 2 | Release notes | Changes with their C-02 and change-request references; migrations; settings; known issues | Release notes |
| 3 | Automated tests pass | `python manage.py test` (179 backend tests at 22 November 2026; C-05); the console's TypeScript check and production build | Test output (C-05 Test Report) |
| 4 | Security scans | `bash compliance/tools/security-scan.sh` with the release's SBOMs and a DAST target: SAST (Bandit, Semgrep), dependency audits (pip-audit, npm audit), image scans (Grype), secrets scan (Gitleaks over the bundle), DAST (OWASP ZAP baseline and signed-in API scan) on a release-candidate stack, never on production | `compliance/evidence/security/<date>/` (C-03 Secure Development Evidence) |
| 5 | No open critical or high finding | Fixed. A scan finding with no fix available yet (typically a base-system package awaiting its distribution's patch) is assessed and accepted in writing by ITSA&G, with the date to check again (C-04 Software Bill of Materials Report); any other exception needs the Product Owner's written acceptance with a date. Critical and high findings from a VAPT cannot be accepted | Scan summary |
| 6 | Migrations reviewed | Each release marked "rollback-safe" (only additions) or "needs restore" (D-12, *Rollback plan*) | Release notes |
| 7 | AI re-evaluation | Before any change of model or prompt, or of the code that sends posts to the model or reads its answers: `python manage.py evaluate_ai --model <model> --repeat 2 --baseline <previous results.json>` on a test stack; results meet the agreed targets, or the Product Owner accepts the difference (B-05) | `compliance/evidence/ai-eval/<date>_<model>_<run>/` |
| 8 | Performance | When the change can affect load: `bash compliance/tools/load-test.sh` on a test stack seeded with `seed_load_data` (never production) | `compliance/evidence/load/` (D-03 Performance and Load Test Report) |
| 9 | Documents | D-07 Technical Documentation, D-11 User Manual and Training and D-12 updated where affected; `docs/openapi.yaml` updated when the API changes | Document versions |
| 10 | Backup before release | `bash dc.sh exec backup sentinel-backup now` | File name in the deployment record |
| 11 | SBOMs | Produced by every deploy (CycloneDX, one per image) and copied to `compliance/evidence/releases/<version>/sbom/`; committed to the NITDA repository | SBOM files |
| 12 | After release | Smoke tests (E-01); deployment record; C-02 updated | Deployment record |

# Emergency changes

Some fixes cannot wait for the normal procedure. A-08 (section 4.6) proposes this route, which is used only for a P1
fix, a critical vulnerability under active attack, or a provider model shutdown that stops AI analysis (for example a
retired AI model). A P2 is resolved within its target by a workaround or a standard change where possible; the
permanent fix follows as a normal change.

1. The Product Owner or a named delegate approves the fix before the deployment.
2. The minimum checks still run: automated tests, a test of the fix itself, the secrets scan and the SBOM. For a model
   change, the provider's named replacement is evaluated first, within [2 working days, proposed in A-08]; if the old
   model no longer answers at all, the evaluation runs straight after the switch.
3. The deployment follows the kit and the smoke tests as usual; a deployment record is made.
4. The Desk Officer is told within 24 hours; if the cause is a security or supply-chain incident, this is also the
   24-hour incident notice (D-12 Operational Readiness Pack, *Incident management*).
5. The written change request follows in C-02 within 2 working days, with its tests, scans and SBOM; then the
   post-release review.

# Annual calendar

Dates are set from the go-live month [M]. The Desk Officer calendars them; BeeSoft reminds the Desk Officer [1 month]
before each.

| Activity | When | Owner | Output |
|:----------------------------------|:------------------------|:----------------------------------|:--------------------------|
| VAPT re-test by a licensed testing organisation, same scope as D-02 VAPT Scope and Readiness Statement, plus any new features | Annually, month [M+11]; and after any significant change | Commissioned by [Contractor or NITDA, per A-08]; BeeSoft supports it and fixes findings within the D-02 remediation times, or A-08's patch times where shorter (critical vulnerabilities: [72 hours, proposed]); a finding exploitable through the front door is also handled as a P1 or P2 incident | VAPT and re-test reports |
| SBOM refresh and resubmission to ITD | Annually, month [M+11], from the release then in production (SBOMs are also made with every release) | BeeSoft | SBOMs with a licence and vulnerability summary (refresh of D-09 Final SBOM) |
| DPIA review | Annually [month], and whenever the processing changes | NITDA DPO, with BeeSoft's inputs | Review record (D-06) |
| Access review | Quarterly, with a formal annual review: platform users and roles, administrators, SSH keys on the VM, provider-account members | Product Owner; NITDA ITD | Signed review |
| Restore test | Monthly (`bash dc.sh restore-test`) | BeeSoft or NITDA ITD, with the custodian | `restore-tests.log` |
| Audit-chain verification | Monthly (`bash dc.sh manage verify_audit_chain`); the latest seal hash written in the service report | BeeSoft or NITDA ITD | Service report |
| Disaster-recovery exercise | Annually, month [ ]: full restore onto a separate VM; RTO measured (D-12) | BeeSoft; NITDA ITD | Exercise report |
| AI drift and fairness re-run | [Quarterly, per B-05], and before any model or prompt change | BeeSoft | AI evaluation results |
| AI model deprecation notices | Monthly, and on any provider notice (A-08, section 7.3) | BeeSoft | Retirement dates in the risk log |
| Provider and platform terms | Quarterly (A-08, section 7.5): B-04 Social Platform API Access Plan and C-08 Sub-contractor and Fourth-Party Provider Disclosure updated | BeeSoft; NITDA account owners | Note to the Product Owner |
| Software class review | Annually (NITDA's testing framework reviews the class each year) | NITDA | Class record |
| Review of D-12 and the support terms (A-08) | Annually | BeeSoft; Product Owner | Updated documents |
| Inputs to NITDA's annual data-protection compliance audit return, if it covers this platform (filed by 31 March) | By [February] | NITDA DPO; BeeSoft's inputs | Inputs |

# Inputs needed

- The [standard-change list] approved by the Product Owner.
- Assessment time [3 working days], filing lead time [5 working days], review time [5 working days] (proposed).
- From A-08: the Product Owner's named delegate for emergency changes; short-notice model evaluation [2 working
  days, proposed in A-08]; who commissions the yearly VAPT [Contractor or NITDA, per A-08]; critical patch time [72
  hours, proposed].
- The release [tag scheme].
- Go-live month [M] and the VAPT and SBOM month [M+11]; reminder lead time [1 month]; months for the DPIA review
  [month] and the DR exercise [ ]; date for the compliance-audit inputs [February].
- AI re-run frequency [Quarterly, per B-05].
- [CR number] format.
