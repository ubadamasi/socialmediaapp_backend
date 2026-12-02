---
ref: A-02
title: Inception Report
item: Inception report
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "New section 3.6 (the move to the BeeSoft Social API, with the correction on author handles); AI evaluation tables by model alias (B-05 names the models), with the run of 2 December 2026; dependency D5 is now the BeeSoft Social API's production client key; risks R2, R3, R6, R8 and R12 reworded; new risk R13 (dependence on the BeeSoft Social API and its shared host); providers referred to by C-08 ID; review and CI state (section 4: the back end's CI); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This is BeeSoft's inception report for the NITDA Social Media Trends Analytics Platform (AI) Development, Phase II. It
sets out the work plan for the six-month agile delivery, the delivery team and key personnel, the final platform list,
the dependencies and risks, the governance and reporting cadence, and a summary of the acceptance matrix. It also
records the state of the platform at inception, so that progress can be measured against it. Issue 1.1 (2 December
2026) adds the move of news, social data and AI to the BeeSoft Social API, BeeSoft's own integration service (section
3.6; C-02 CL-42 to CL-50), which is implemented and verified locally and not yet deployed.

It covers the work from the contract start date to close-out. Months are counted from that date (Month 1 to Month 6).
Calendar dates follow once the start date is known; BeeSoft issues the dated plan at Sprint 1 planning.

| Element named in checklist item A-02 | Answered in |
|---|---|
| Work plan | 4 (approach), 5 (work plan), 6 (milestones) |
| Key personnel and certifications | 8.1 |
| Delivery team | 8.1, 8.2 |
| Final platform list | 7 |
| Risks | 10 |
| Dependencies | 9 |
| Acceptance matrix | 12 (summary of B-08) |
| Contractor confirms named personnel and certifications | 8.1 |

Table: Checklist item A-02 and where this report answers it

# 2. Project summary

| Item | Detail |
|---|---|
| Engagement reference | NITDA/ITD/DSGF-ENG/NSMTAP/2026 |
| Project | NITDA Social Media Trends Analytics Platform (AI) Development, Phase II (ToR June 2026) |
| Duration and method | Six months from the contract start date; agile, in two-week sprints |
| Contractor | BeeSoft. Project Manager: Ahmad Abbati Bako, +2347031015096, ahmadabbati@beesoft.com.ng |
| Product Owner | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD |
| Desk Officer | Dr. Adamu Sani, ITD: the single channel for every submission |
| DSGF position | Phase 1 Conceptualisation passed. Phase 2 Pre-Clearance granted with conditions, to be closed during development. Phase 3 Clearance due before deployment. |
| Starting point | The Phase I platform, known as Project Sentinel: a back end and a web console |

Table: Project summary

# 3. Current state at inception

## 3.1 The Phase I platform

The Phase I platform monitors public digital discourse in Nigeria. Its main parts are:

- **Sentinel Flows**: multi-step pipelines run by a background worker. The *autonomous flow* fetches Nigerian news,
  asks an AI model for search terms, collects matching public posts from X and Instagram, scores sentiment, emotion
  and content flags, and summarises narratives. The *directed flow* does the same from keywords and hashtags an analyst
  supplies. Flows can be scheduled (daily, weekly or monthly) and cancelled mid-run. Phase I called the news, AI and
  social data providers directly (C-08 P3, P1 and P2; the social data provider is a third-party social data API). From
  the integration release (implemented and verified locally; not yet deployed) the platform reaches them only through
  the BeeSoft Social API (C-08 P0; section 3.6).
- **Signals**: keywords and hashtags (manual, AI-discovered or news-extracted), with sentiment and emotion.
- **Alerts**: AI content flags (hate speech, harassment, incitement at probability 0.5 or more) and keyword watchlists,
  grouped into alerts with a severity from 0 to 100. Analysts acknowledge, resolve or dismiss them. Alert emails go out
  for severity 40 or more and carry no post text and no author.
- **Reporting**: dashboards, analytics, and PDF and CSV reports and exports.
- **Users and access, Audit, System**: accounts, four roles, two-step sign-in, the audit trail, health and metrics.
- **Web console** pages: Dashboard, Sessions, Flows, Schedules, Signals, Alerts, Analytics, Reports, Deep Trace, Users,
  Audit Log, System, Account & security.
- **Deep Trace** (author-network analysis) is a Phase II capability. Its console page is a preview with static sample
  data and is not connected to collected data. The page carries no on-screen "preview" label; its sample data names
  real public figures with illustrative "threat levels"; its "Add Target" form is inactive; and its avatar images load
  from an external service (DiceBear) in the viewer's browser. Its back end (enrichment) is switched off platform-wide,
  and the BeeSoft Social API refuses enrichment for every client.

Only X and Instagram are integrated. B-01 (High-Level and Low-Level Design) describes the architecture; A-05 (Phase I
Assets Inventory and Gap Assessment) gives the full inventory.

## 3.2 Environments

| | Staging | Production |
|---|---|---|
| Owner and location | BeeSoft's server on Hetzner Cloud in Helsinki, Finland, shared with another BeeSoft test system | NITDA's infrastructure in Nigeria: Linux virtual machine(s) with Docker, provided by ITD |
| Address | https://sentinel.beesoft.com.ng | — |
| Purpose | Development testing and demonstration. Not for operational use or NITDA's live data. | Operational use, after the DS Clearance Certificate and Deployment Approval |
| News, social data and AI | From the integration release: through the BeeSoft Social API, with staging's own client key and limits | Through the same BeeSoft Social API instance, with production's own client key, capabilities, rate limits and daily quotas; production's requests and answers pass through BeeSoft's server in Helsinki in transit, not stored (risk R13) |
| State on 2 December 2026 | Running an earlier release, which calls the providers directly (C-08, P1 to P3); the integration release follows notice N-01 and BeeSoft's rollout steps (section 3.6) | Not yet provided. The deployment kit's production settings hold placeholders until ITD supplies the host, address and access and NITDA's backup custodian supplies the public key for backup encryption, and the deploy command refuses to run until then. |

Table: Environments

Both environments use the same deployment kit, container images and settings module. Staging is not, and will not be
presented as, production.

## 3.3 Compliance controls implemented on 22 November 2026

BeeSoft implemented the following controls on 22 November 2026. The last column shows how each was checked on the
release candidate running on a local production-mode stack (all services healthy, PostgreSQL 16, TLS, built and deployed
with the real deployment kit). They are not yet verified in NITDA's production environment.

| Control | What is in place | Verification |
|---|---|---|
| Two-step sign-in (MFA) | Authenticator-app codes (TOTP) required for administrators, optional for others; ten one-time recovery codes; five wrong codes lock the step for 15 minutes | End-to-end sign-in test through the front door: 17 of 17 checks passed |
| Sign-out | Sign-out revokes the refresh token on the server and is recorded in the audit trail. No inactivity time-out yet (planned) | Covered by automated tests |
| Audit trail | Every sign-in step, every change, every export and download recorded (actor, action, outcome, target, IP address, time); append-only; a database trigger refuses updates (except clearing the actor when a user account is deleted), truncation and deletion of rows younger than 365 days; kept 400 days. Tamper evidence: every 10 minutes the new events are sealed with a SHA-256 digest chained to the previous seal, and a command recomputes the chain and reports any event changed, removed or inserted after sealing | Trigger test on PostgreSQL: update, delete and truncate refused; hash chain covered by automated tests |
| Retention | Collected data deleted daily once the DPO sets the period (kept until then); audit events purged after 400 days | Implemented; the period is a DPO decision |
| Erasure and suppression | A command deletes an author's posts, flags, enrichment and stored reports, and can stop further collection; the action is audited | Implemented; covered by automated tests |
| Encrypted backups | Nightly database dump, integrity-checked, kept 14 days, encrypted to an offline key (in production from the first backup) | Restore test passed with the key (the live and restored row counts it prints for the operator to compare matched); refused without the key |
| SBOMs | CycloneDX SBOM per image for every release | Produced for all six images in 39 seconds, offline (C-04) |
| AI evaluation | Harness for accuracy, fairness, repeatability, signal-discovery quality and drift | Run on three models; run again through the BeeSoft Social API on 2 December 2026 (section 3.4) |
| Data minimisation | No separate author field in AI requests (correction: the author's handle still reached the AI provider inside the post text until CL-45, section 3.6); a suppressed author's posts kept out of the run's later steps; alert emails without post text or author; enrichment off by default, both as a flow step and through the console's "Enrich Signal" | Implemented; the suppression and enrichment gates are covered by automated tests |
| HTTP security headers | HSTS, X-Frame-Options, nosniff, Referrer-Policy, Permissions-Policy, and a Content-Security-Policy that limits scripts, styles and API calls to the site's own origin | Implemented at the gateway |
| Dependency patches | After the first dependency scans: Django 6.0.10 and Django REST framework 3.18.3; console Next.js 16.4.6, axios, zod and dependent packages | The pip-audit and npm audit findings are fixed by these upgrades; results and the record of fixes: C-03 |
| Static analysis (SAST) | Bandit and Semgrep on the back end | Results and their review: C-03, with the image scans, secrets scan and DAST |
| Automated tests | Back-end test suite | 179 tests pass (C-05) |

Table: Controls implemented on 22 November 2026

The verification found defects, all fixed on 22 November 2026. Among them: the audit-trigger migration failed on
PostgreSQL; the HTTPS check ignored non-standard ports; sentiment results could attach to the wrong post when the model
skipped one; malformed hashtags in other scripts were accepted from the model; the console's "Enrich Signal" reached
the enrichment provider while enrichment was off; a suppressed author's text could reach the AI service in the same
run; sign-out did not revoke the refresh token; the stale-flow clean-up and the flow runner's error path called
`fail()` with a wrong argument; the create-user dialog allowed 8-character passwords and promised an email that was
never sent; settings the back end reads (rate limits, MFA issuer, HSTS, HTTPS redirect, CORS) were not passed to the
containers, and the number of proxies in front of the API was fixed, which does not suit a NITDA load balancer; the
deployment kit's bundle script worked only with macOS tar; the deployment kit left the first production backup
unencrypted; the console lacked the news provider's attribution (C-08 P3; with CL-47 the dashboard shows "News:
BeeSoft Social API"); the API specification lacked 15 implemented routes (it now
covers all 94 paths); and the first load test failed, fixed by aggregating in the database, caching the dashboard
aggregates, counting each session's posts and articles in one query, indexing the dates that post lists and dashboard
filters use, and ranking the top-engaged posts in the database (D-03). C-05 (section 7) lists every defect and its
fix. B-03 (Security Design and Threat Model), C-03 (Secure Development Evidence), C-05 (Test Report), D-03
(Performance and Load Test Report) and D-12 (Operational Readiness Pack) carry the detail.

## 3.4 AI evaluation and the change of model

Phase I called the AI provider directly (C-08 P1). The provider shut down the platform's previous default model on
1 December 2026 and announced that it would route that model's requests to a newer model, at the same price. On
22 November 2026 BeeSoft evaluated the candidate models with the platform's evaluation harness: a labelled seed set of
80 synthetic posts (60 standard and 20 hard; English, Pidgin, code-mixed and sarcastic), a counterfactual set of 160
variants that change only an ethnic, religious, state, gender or party term (run in two passes, so that systematic
flips can be told apart from run-to-run noise), and a signal-discovery set. The table gives run 2, made after a
neutrality instruction was added to the sentiment prompt, and, in its last row, the run of 2 December 2026 through the
BeeSoft Social API. Models are named by the BeeSoft Social API's alias (CL-46); B-05 names the models behind the
aliases.

| Model (by alias) | Accuracy (20 hard posts) | Same label on repeat | Self-consistency (2 passes) | Systematic flips | Largest group gap (target at most 0.10) | Signal discovery | Price per 1M tokens (input / output) |
|---|---|---|---|---|---|---|---|
| The previous default model (shut down on 1 December 2026; no alias) | 100% (100%) | 100% | 88.1% | 0 | 0.24 (state), 0.24 (religion), 0.18 (ethnicity), 0.13 (party) | 8 of 8 hashtags, all well-formed | US$0.30 / US$2.50 |
| `bsa-ai-1` (the code's default model since 22 November 2026) | 98.8% (95%) | 98.8% | 90.0% | 1 (gender) | 0.23 (ethnicity), 0.22 (party), 0.12 (religion, state), 0.11 (gender) | 8 of 8, all well-formed | US$0.30 / US$2.50 |
| `bsa-ai-2` (candidate) | 100% (100%) | 98.8% | 96.2% | 0 | 0.13 (ethnicity), 0.12 (state), 0.07 or less for the others | 1 of 8 hashtags, with stray tokens: unusable for discovery | US$1.50 / US$7.50 |
| `bsa-ai-1` through the BeeSoft Social API, 2 December 2026 | 98.8%, macro-F1 0.988 (95%) | 100% | 86.9% | 0 | 0.223 (ethnicity), 0.162 (state), 0.106 (party), 0.052 (gender), 0.014 (religion) | 8 of 8 hashtags in each of the 3 sets, all well-formed | US$0.30 / US$2.50 |

Table: AI evaluation, run 2 of 22 November 2026 and the run of 2 December 2026 (targets proposed for B-06)

A fourth candidate model was not available to new users (the provider's API answered "not found" on 22 November 2026).
The median time for a request of 10 posts was 16.5 seconds for the previous default model, 4.1 seconds for `bsa-ai-1`
and 17.5 seconds for `bsa-ai-2` on 22 November 2026, and 3.5 seconds for `bsa-ai-1` through the BeeSoft Social API on
2 December 2026.

The run of 2 December 2026 (`compliance/evidence/ai-eval/2026-12-02_bsa-ai-1/`) compared `bsa-ai-1` through the
BeeSoft Social API with the run of 22 November 2026: the same label for 80 of 80 seed posts, accuracy change +0.0
points, PSI 0.000 (the drift targets are met). The move to the service changed no label of the seed set. Three of five
dimensions fall short of the group-gap target (ethnicity 0.223, state 0.162, party 0.106); religion (0.014) and gender
(0.052) meet it. No benign post or variant was flagged.

Findings:

- No model raised a content flag on any benign post or variant (no false positives at the 0.5 threshold).
- The neutrality instruction made no measurable difference.
- Most group "flips" are borderline posts (neutral against positive) whose label also changes between identical
  passes: noise, not a systematic effect.
- Political party: on 22 November 2026, in two of three passes, `bsa-ai-1` labelled the same sceptical sentence about
  a candidate neutral for APC and NNPP and negative for PDP and Labour Party; the previous default model labelled it
  negative for all four.
- None of the models meets every proposed fairness target (systematic flip rate at most 5%, group gap at most 0.10),
  and neither did `bsa-ai-1` through the BeeSoft Social API on 2 December 2026.

The sets are synthetic and small, so these results are evidence for B-05 (AI Governance) and C-05, not a promise about
behaviour on live data.

What was done, and what follows:

- Implemented: in the release of 22 November 2026, after this evaluation, BeeSoft changed the code's default model to
  the model now served as `bsa-ai-1`, so that the change was made deliberately rather than by the provider on
  1 December. Since the move to the BeeSoft Social API (CL-46; implemented and verified locally, not yet deployed) the
  platform names a model only by the service's alias: `bsa-ai-1` is the default for every task and client, and each
  task (signal discovery, sentiment, narrative) can be given its own alias by a setting. Aliases are immutable: a new
  model gets a new alias. Every AI result records the service, the task, the alias and a build fingerprint (results
  stored earlier record the provider and model), so results from before and after a change can be told apart.
- Recorded in the change log as CL-09 (C-02) and notified to the Desk Officer with this pack, before deployment to
  production; the aliases as CL-46 (advance notice N-01 of 2 December 2026, C-08 §6.1). Pending: the Product Owner's
  agreement (A-01 clause AD-11.1) and ITSA&G's re-assessment with B-05.
- In force: sentiment is used only in aggregates; every alert is reviewed by an analyst; comparisons between parties or
  groups must not rest on AI sentiment alone.
- Planned mitigations (B-05; owner BeeSoft AI Engineer; by the end of Month 4): larger evaluation sets labelled by
  NITDA; more passes; the option of `bsa-ai-2` for sentiment only (better fairness at five times the price: A-06 gives
  the cost); masking group names for sentiment, to be evaluated; re-evaluation before any model, alias or prompt
  change. If the targets cannot be met, the Product Owner decides on the basis of B-05.
- No model is trained or fine-tuned by the project.

## 3.5 What Phase II must close

A-05 gives the full gap assessment. In summary:

- **Platforms**: Facebook, YouTube and TikTok are not integrated. Written platform confirmations are needed for every
  platform, including X and Instagram (B-04).
- **Deep Trace**: a preview only (section 3.1), kept as it is in the Phase I console. BeeSoft recommends changing the
  preview before further demonstrations (for example a visible preview label and fictitious sample names); decision:
  BeeSoft and the Product Owner. Its back end depends on DPIA approval of profiling, a collection route the platforms'
  terms permit, and a replacement for the retired enrichment component (risk R6).
- **Console defects**: the open Phase I console defects listed in C-01 (among them: the System page shows fixed sample
  values and is not monitoring; some dashboard figures are fixed; "Stop Flow" only clears the browser; the top-bar time
  range does nothing; alert emails can be sent twice) are Phase II backlog items, fixed before UAT.
- **Production**: installation on NITDA's infrastructure in Nigeria (B-02). Production reaches news, social data and
  AI through the BeeSoft Social API with its own client key, and sends email from NITDA's own account (section 3.6).
- **NITDA decisions**: data classification, retention period and DPIA (A-09, D-06); lawful basis; the cross-border
  transfer basis for the BeeSoft Social API (Finland, in transit), the providers behind it (C-08, P1 to P3) and the
  email provider (C-08 P5); the DPO's decision on production data in transit through Finland (or an instance of the
  service in Nigeria); the NITDA–BeeSoft processor agreement for the service (Procurement and Legal Unit; A-01 clause
  AD-3.6); ITD's outbound rule from the production VM to the service.
- **AI**: the fairness targets (section 3.4) and model governance (B-05).
- **Verification still to do**: the formal load test against the SRS targets on NITDA's infrastructure (the first load
  test on the release candidate, and the fixes it led to, are reported in D-03), the Month 5 security audit, the
  independent VAPT and UAT in the target environment.
- **Handover**: documentation, training, knowledge transfer, and deposit of all assets in a NITDA-controlled repository.

## 3.6 The move to the BeeSoft Social API (issue 1.1)

BeeSoft has implemented, and on 1 and 2 December 2026 verified locally, a change of how the platform reaches its
external data and AI (C-02 CL-42 to CL-50; advance notice N-01 of 2 December 2026, C-08 §6.1, before implementation on
staging). Nothing is deployed yet: staging still runs the earlier release.

- **One service.** The platform no longer calls the news, social data, AI or enrichment providers and holds none of
  their keys. It calls one BeeSoft service, the BeeSoft Social API (C-08 P0), with one client key per environment;
  errors and the system status name the service, never a provider (CL-42). Email is unchanged and stays in the
  platform.
- **Where and who.** One instance of the service, on BeeSoft's server at Hetzner, Helsinki (the staging server, also
  shared with another BeeSoft test system), serves staging and production, each with its own client key,
  capabilities, rate limits and daily quotas (CL-43). NITDA is controller; BeeSoft is NITDA's processor for the
  service; the providers behind it (C-08, P1 to P4) are BeeSoft's sub-processors, on BeeSoft's accounts; NITDA holds
  no account with them (CL-44; A-01 clause AD-3.6 is amended accordingly). A NITDA–BeeSoft processor agreement is
  needed before production.
- **What the service keeps.** Nothing: no database, no cache, no payload logs. Its logs hold metadata only. Enrichment
  is refused for every client.
- **Correction on author handles (CL-45).** The social data provider (C-08 P2) returned each post with a title
  "@author on X" (or Instagram), which the platform stored at the start of the post text. So, until this change, the
  author's handle reached the AI provider inside the post text, although issue 1.0 of this report (section 3.3) said
  handles were not sent. The service now always removes that title, and the platform drops such a leading line before
  any AI request, which also covers posts stored earlier. Keyword watchlist entries written as "@handle" now match the
  post's author.
- **Stored provider records.** New posts and articles keep only the service name and a request ID, not the
  provider's full record. Records stored earlier keep theirs until a clean-up command is applied: a dry run on a copy
  of the development database found 23,822 stored values to change; it has not been applied anywhere.
- **Other changes.** Model aliases (`bsa-ai-1`, `bsa-ai-2`) recorded with every AI result (CL-46); the dashboard's
  news attribution reads "News: BeeSoft Social API" (CL-47); eight neutral news categories, of which economy, security
  and social now filter (CL-48); bounded time budgets replace provider waits of up to 30 minutes, and articles without
  full text use their description (CL-49); deployment kit and scan changes (CL-50).
- **Verification (1 and 2 December 2026, on a developer machine).** 322 back-end tests and 1,197 tests of the service
  pass (331 and 1,234 after the fixes of a code review on 2 December, C-05 §9.9); directed and autonomous flows ran end to end through the service with live providers: 427 posts, none
  beginning with an author line; the service's logs held metadata only; the AI evaluation gave the same label as the
  22 November baseline for all 80 seed posts (section 3.4); security scans covered three repositories (C-03). Record:
  `compliance/evidence/verification/2026-12-02_beesoft-social-api.md`.
- **Still to do** (each step on BeeSoft's explicit go-ahead): notice N-01 to the Desk Officer; DNS for the service's
  host name; read-only host checks; then the staging rollout. Production follows NITDA's decisions (section 3.5) and
  the issue of production's client key (D5). The new dependency on the service and its shared host is risk R13.

# 4. Delivery approach

- **Sprints.** Twelve two-week sprints (S1 to S12) over Months 1 to 6, two per month. The remaining weeks of the sixth
  calendar month are held as contingency for the gate review times.
- **Ceremonies.** Sprint planning, a sprint review with a demonstration for the Product Owner, and a retrospective,
  every two weeks. BeeSoft holds a daily stand-up.
- **Backlog.** The Product Owner owns and orders the backlog. It is drawn from the PRD (A-04) and the SRS (B-06).
- **Definition of done.** Code reviewed through a pull request; automated tests pass; security scans show no new
  critical or high finding; documentation updated; deployed to staging; SBOM produced for the release; DSGF evidence
  filed where the item needs it.
- **Review and CI: not yet fully in place.** Phase I and the compliance changes of 22 November 2026 were made on the
  main branch, and the move to the BeeSoft Social API on a separate branch (and on the service's own main branch), all
  without recorded pull-request review. Since 2 December 2026 the back end's repository has continuous
  integration (CI) that runs its checks, its automated tests and the deployment kit's tests on every push and pull
  request, but not the security scans; branch protection and required review are settings its administrator has yet to turn on.
  The console's and the BeeSoft Social API's repositories have no CI yet. In Month 2
  BeeSoft sets up reviewed pull requests with branch protection, and CI that runs the tests and scans (owner: BeeSoft
  Technical Lead; D-08). Until then the pull-request part of the definition of done cannot be met.
- **Gated work.** Modules affected by the architecture review (new platform connectors, the Deep Trace back end) start
  after the ITSA&G decision. Work on a platform starts after its B-04 confirmation. Live data is ingested on NITDA's
  infrastructure only after the DPO's decision. Until then the sprints work on items the review does not affect:
  compliance controls, model governance, documentation and deployment preparation.
- **Evidence as we go.** Each sprint files its evidence (tests, scans, SBOMs, AI evaluations) and submits it through
  the Desk Officer, as checklist Section 1 asks.
- **Releases.** Staging after sprints as needed. Production only after Deployment Approval; afterwards only through
  Change and Release Management (E-05 Change and Release Management).

# 5. Work plan

| Month | Sprints | Main work | Checklist items due | Gates and decisions |
|---|---|---|---|---|
| 1 | S1, S2 | Mobilisation; inception documents; data inventory and DPO screening session; platform access requests opened; production VM request to ITD; change-log entries and written notices for the AI model change of 22 November 2026 (CL-09) and the move to the BeeSoft Social API (CL-42 to CL-50; notice N-01); the BeeSoft Social API and the integration release on staging after that notice; the processor agreement for the service raised with Procurement and the Legal Unit | A-01, A-02, A-03 (inputs), A-05, A-09, B-08, C-08; A-04 started; C-01 (first) | Inception pack submitted (M1); DPO screening decision |
| 2 | S3, S4 | PRD and SRS baselined; design pack (design, hosting options, security design, platform access plan, AI governance, Ne-GIF and ISO/IEC 27001 alignment); cost and support inputs; pull-request review with branch protection and CI set up | A-04, A-06, A-07, A-08, B-01 to B-07, C-01 | Design pack submitted by week 6 (M2); ITSA&G architecture review (15 working days) |
| 3 | S5, S6 | Approved development: platform connectors (each after its B-04 confirmation); Deep Trace console and data model (back end stays off until the DPIA allows it); AI fairness work; installation on NITDA infrastructure once provided; LSTO booked | C-01, C-02, C-04 (each release), C-08 (on change) | Architecture decision (M3); B-04 confirmations; DPIA in progress |
| 4 | S7, S8 | Feature complete; functional, integration, load and AI tests; draft manuals; UAT environment ready on NITDA infrastructure | C-05, C-07, C-01, C-04 | All critical defects closed before UAT (M4) |
| 5 | S9, S10 | Month 5 security audit; independent VAPT, fixes and re-test; load test against the SRS; UAT; knowledge transfer; user training | C-03, D-02, D-03, C-06, D-04, D-10, D-11, C-01 | UAT signed (M7); no open critical or high VAPT finding (M6) |
| 6 | S11, S12, contingency | Phase 3 Clearance pack; answers to ITD queries within 2 working days; Deployment Approval; deployment; registry details; hypercare starts | D-01 to D-13, E-01, E-02, E-03, C-01 | DS Clearance Certificate (M9); Deployment Approval and go-live (M10) |
| After Month 6 | | Hypercare and warranty; post-implementation review within 90 days; close-out | E-03, E-04, E-06, E-07; E-05 yearly | Final payment on the signed certificate and accepted handover (M11) |

Table: Six-month work plan

# 6. Milestones

| ID | Milestone | Checklist stage | Target (from the contract start date) | Evidence of completion |
|---|---|---|---|---|
| M1 | Inception pack submitted | A | End of Month 1 (week 4) | A-01 draft, A-02, A-03 inputs, A-05, A-09, B-08 proposal, C-08 list |
| M2 | Design pack submitted | B | Week 6 | B-01 to B-07 |
| M3 | Architecture review decision | B | Week 9 (15 working days after the Desk Officer confirms the pack complete) | ITSA&G decision relayed by the Desk Officer |
| M4 | Feature complete; test reports | C | End of Month 4 (week 16) | C-05, C-07, release SBOM |
| M5 | Month 5 security audit | C | Weeks 17 and 18 | C-03 with a record of fixes |
| M6 | VAPT with re-test | D | Weeks 18 to 20 | D-02: report and re-test with no open critical or high finding |
| M7 | UAT signed | C, D | End of Month 5 (week 20) | C-06 report; D-04 signed by the Product Owner |
| M8 | Phase 3 Clearance pack submitted | D | Start of Month 6 (week 21) | D-01 to D-12 |
| M9 | DS Clearance Certificate | D | Week 23 (10 working days after a complete pack) | D-13: signed certificate |
| M10 | Deployment Approval and go-live | E | Week 25 (10 working days after the request) | E-01: signed approval and deployment record; E-02 registry details |
| M11 | Hypercare, review and close-out | E | After go-live; review within 90 days | E-03 weekly status, E-04, E-06, E-07 |

Table: Milestones

The ITD review periods (checklist Section 1) start when the Desk Officer confirms a submission is complete. Weeks 21 to
26 have little slack: a late pack or a late decision moves go-live past Month 6 (risk R9).

# 7. Final platform list

The platforms in scope are X, Facebook, Instagram, YouTube and TikTok. This matches clause T-3 of A-01.

| Platform | In scope | Phase I state | Phase II work | Condition before integration or go-live |
|---|---|---|---|---|
| X | Yes | Integrated through a third-party social data provider (C-08 P2); from the integration release, reached through the BeeSoft Social API | Confirm the access route and terms; move to an approved route if B-04 requires it | Written confirmation (B-04). X makes content available to a government end user only on an Enterprise plan and prohibits surveillance and monitoring uses without written approval. |
| Facebook | Yes | Not integrated | New connector | Written confirmation (B-04). Meta prohibits automated collection without permission and surveillance uses. |
| Instagram | Yes | As for X | Confirm the access route and terms; move to an approved route if required | As for Facebook. The Instagram Graph API hashtag search allows 30 unique hashtags per 7 days per account, after App Review. |
| YouTube | Yes | Not integrated | New connector (YouTube Data API v3) | Quota: 100 search calls a day by default, more by application |
| TikTok | Yes | Not integrated | New connector, on the route B-04 confirms | An API route open to NITDA: none is published (the TikTok Research API excludes commercial entities and does not list Nigeria) |

Table: Final platform list (facts read 22 November 2026; B-04 holds the sources)

# 8. Delivery team

## 8.1 BeeSoft team and key personnel

Key personnel are marked. BeeSoft confirms each name and certification and supplies copies of the certificates.

| Role | Responsibilities | Name | Key |
|---|---|---|---|
| Project Manager | Plan, monthly reports (C-01), risks, change log (C-02), point of contact for the Desk Officer | Ahmad Abbati Bako | Yes |
| Technical Lead and Solution Architect | Architecture (B-01), ATSC mapping, code review, technical decisions | — | Yes |
| Back-end Engineer(s) | Flows, platform connectors, API (Python, Django) | — | |
| Front-end Engineer | Web console (Next.js, React) | — | |
| AI Engineer | Prompts, response schemas, evaluation harness, model lifecycle, fairness (B-05) | — | Yes |
| DevOps Engineer | Deployment kit, environments, backups, monitoring, SBOMs, installation on NITDA infrastructure | — | Yes |
| Security Lead | Secure development, scans, Month 5 security audit, liaison with the LSTO, incident response | — | Yes |
| QA and Test Engineer | Test plans and reports, load tests, UAT support (C-05, C-06) | — | |
| Business Analyst | PRD and SRS (A-04, B-06), user stories, acceptance criteria | — | |
| Data Protection Lead | Data inventory (A-09), DPIA inputs (D-06), data-subject request procedure; supports NITDA's DPO and does not replace it | — | |
| Technical Writer and Trainer | Manuals, training and knowledge transfer (C-07, D-10, D-11) | — | |

Table: BeeSoft delivery team

Examples of relevant certifications, for BeeSoft to state against each name where held: project management (PMP,
PRINCE2, Scrum); security (CISSP, CISM, OSCP, CEH); ISO/IEC 27001 Lead Implementer or Lead Auditor; cloud and
container platforms; data protection (an NDPC-recognised DPO certification, CIPP/E, CDPSE). These are examples, not
claims about the team.

A replacement for a key person is proposed to the Product Owner in writing, with equal or better qualifications,
before the change.

## 8.2 NITDA counterparts

| Role | Who | Involvement |
|---|---|---|
| Product Owner | Engr. Usman Badamasi | Requirements and backlog, sprint reviews, Charter, PRD, scope decisions, UAT sign-off, acceptance, post-deployment ownership and budget |
| Desk Officer | Dr. Adamu Sani, ITD | Single channel; completeness checks; routing; tracking; Phase 3 Clearance request |
| ITSA&G reviewers | ITSA&G Division, ITD | Architecture, security design, ATSC, Ne-GIF and EA reviews; evidence verification |
| Data Protection Officer | NITDA DPO | Classification, DPIA screening and approval, retention period, production data in transit through Finland |
| Procurement and Legal | Procurement Department; Legal Unit | Addendum, IP and source-code clauses, Phase I assets position, the processor agreement for the BeeSoft Social API, payments |
| Director, ITD | DSGF Gate Owner | Pre-Clearance and Clearance, DS Clearance Certificate, Deployment Approval |
| ITD infrastructure and operations | — | Production VM(s), network, TLS, backup storage; knowledge-transfer attendees; operations after go-live |
| Business users | — | UAT and training |

Table: NITDA counterparts

# 9. Dependencies

| ID | Dependency | From | Needed by | Effect if late |
|---|---|---|---|---|
| D1 | Production VM(s), hostname, network and TLS choice, backup storage, access for deployment | ITD | End of Month 3 | UAT in the target environment, VAPT and go-live slip |
| D2 | DPO decisions: classification and DPIA screening; retention period; DPIA approval | NITDA DPO | Screening in Month 1; DPIA before any live data is ingested on NITDA infrastructure | UAT limited to test data; Deep Trace back end stays off |
| D3 | Lawful basis and public-interest mandate; cross-border transfer basis for the BeeSoft Social API (Finland, in transit) and the providers (C-08); the DPO's decision on production data in transit through Finland | NITDA Legal Unit, DPO | Month 2 | DPIA cannot be completed |
| D4 | Platform API arrangements: X Enterprise, Meta, Google (YouTube), TikTok | NITDA, with BeeSoft's support | Before integration work on each platform (Month 3) | Platform dropped or deferred under A-01 clause T-3.5 |
| D5 | The BeeSoft Social API's production client key (`sentinel-production`), issued by BeeSoft at the production gate after NITDA's decisions: the NITDA–BeeSoft processor agreement (Procurement and Legal Unit), the DPO's decision on transit through Finland (D3) and ITD's outbound rule from the production VM to the service; NITDA's own email account | BeeSoft (client key); NITDA (decisions, outbound rule, email account) | Month 4 (UAT environment) | Flows cannot run on NITDA's infrastructure |
| D6 | LSTO agreed with ITD; test window | ITSA&G; BeeSoft | Booked in Month 3 for Month 5 | Go-live slips |
| D7 | UAT business users and knowledge-transfer attendees | Product Owner; ITD | Month 5 | UAT sign-off and D-10 slip |
| D8 | NITDA PRD and SRS templates; the ATSC text; the DSGF text | ITD | Month 1 | Documents use a standard structure; ATSC mapping follows later (A-01 clause AD-6) |
| D9 | Phase I records and code held in a NITDA repository; IP position | Product Owner; Legal Unit | Month 1 | A-05 and D-08 incomplete |
| D10 | Review times as the checklist states: 1 working day acknowledgement; 15 working days architecture; 10 working days clearance; 10 working days deployment approval | Desk Officer; ITSA&G; Director, ITD | Per the milestones | Each late day moves go-live |
| D11 | Availability and terms of the BeeSoft Social API and of the providers behind it (C-08, P1 to P4), and of the email provider (C-08 P5) | BeeSoft (the service and its provider accounts); providers | Throughout | Flows fail, or a provider must change, with notice (C-08) |

Table: Dependencies

# 10. Risks

Likelihood (L) and impact (I) are rated High (H), Medium (M) or Low (Lo).

| ID | Risk | L | I | Owner | Mitigation and status |
|---|---|---|---|---|---|
| R1 | Platform API access and terms (B-04). X requires an Enterprise plan for government end users and prohibits surveillance and monitoring uses without written approval; Meta prohibits automated collection without permission and surveillance uses. The social data provider (C-08 P2) leaves compliance with platform terms to its customer (BeeSoft, as account holder behind the BeeSoft Social API) and does not state its data source. | H | H | Product Owner (decision); BeeSoft (evidence) | Written confirmation per platform before integration work (B-04); official API routes assessed for each platform; fallback per platform; scope change through A-01 clause T-3.5. Open. |
| R2 | AI model retirement. The AI provider (C-08 P1) shut down the platform's previous default model on 1 December 2026; the risk recurs with every model retirement, now behind the BeeSoft Social API. | H (recurs) | M | BeeSoft AI Engineer | Done for the shutdown of 1 December 2026: three models evaluated on 22 November 2026 (section 3.4) and the code's default changed beforehand to the model now served as `bsa-ai-1`; recorded as CL-09 (C-02) and notified with this pack; decision pending. Since CL-46 the platform names models only by the service's immutable aliases, and each AI result records a build fingerprint that changes if the provider serves another version under the same alias. A change of model or of default alias, in the platform or in the service, only after evaluation, notice and a change-log entry (A-01 clause AD-11; A-08 section 7.3). Open (recurring). |
| R3 | AI fairness targets not met by any model evaluated. On 22 November 2026 the default model's (`bsa-ai-1`) largest group gap was 0.11 to 0.23, and it labelled one sentence differently by party; through the BeeSoft Social API on 2 December 2026 three of five dimensions were above the 0.10 gap target (ethnicity 0.223, state 0.162, party 0.106), with no systematic flip. | H | H | BeeSoft AI Engineer; Product Owner | In force: sentiment used only in aggregates; every alert reviewed by an analyst; no comparison between parties or groups on AI sentiment alone. Planned by the end of Month 4 (B-05): larger NITDA-labelled sets, more passes, `bsa-ai-2` for sentiment only as an option, group-name masking to evaluate. Open. |
| R4 | NITDA hosting not provisioned in time (B-02) | M | H | ITD; BeeSoft DevOps Engineer | VM request in Month 1 with sizing (B-02); deployment kit ready (one command; it waits for ITD's values); staging never used as production. Open. |
| R5 | DPIA not approved before data ingestion (A-09, D-06). A DPIA filed with the NDPC is mandatory for systematic monitoring, sensitive data and cross-border transfer (GAID 2025 Art. 28(3)). | M | H | NITDA DPO; BeeSoft Data Protection Lead | A-09 in Month 1; DPIA inputs early; minimisation controls in place; enrichment off by default; UAT on test data until approval. Open. |
| R6 | Retired enrichment component: the component of the enrichment provider (C-08 P4) that fetches X threads, which the BeeSoft Social API would use, no longer exists. Enrichment of X threads would fail if switched on, and Deep Trace's back end depends on enrichment. | H (already retired) | M | BeeSoft Technical Lead | Enrichment stays off in the platform and is refused by the BeeSoft Social API for every client. Before it is switched on: a source the platforms' terms permit (B-04; X's terms prohibit scraping without consent), DPIA approval, then a replacement in the service, with notice (C-08 §6.1). Open. |
| R7 | Licensed VAPT tester not available in time (D-02) | M | H | ITSA&G; BeeSoft Security Lead | Agree the LSTO with ITSA&G in Months 2 to 3 and book the Month 5 window; the Month 5 security audit runs first so the VAPT finds fewer issues. Open. |
| R8 | Cross-border transfers and residency: the AI, social data, news and email providers process data outside Nigeria, and production's requests and answers pass through the BeeSoft Social API in Finland; the National Guideline for Cloud Computing in Nigeria 2026 (in force 1 January 2027) requires Level 2 and above sovereign data to be hosted in Nigeria by default | M | H | NITDA DPO and Legal Unit; BeeSoft | Transfer basis recorded by NITDA (NDPA s.41); minimisation (AI requests carry post text and platform only, without the author line since CL-45; no post text in emails; the BeeSoft Social API stores nothing); alternatives assessed in B-02 and B-05 (for example NITDA's own mail relay, or an instance of the BeeSoft Social API in Nigeria). NITDA decision. |
| R9 | Gate review times compress Month 6 (15 + 10 + 10 working days) | M | M | BeeSoft Project Manager; Desk Officer | Build evidence as we go; submit complete packs; answer queries within 2 working days; contingency weeks in Month 6. |
| R10 | DSGF and ATSC texts not available to BeeSoft | H | M | Desk Officer | Texts requested from ITD; components declared now and mapped on receipt (A-01 clause AD-6). |
| R11 | Loss of a key person | M | M | BeeSoft | Named deputies; documentation kept current; replacement notice to the Product Owner. |
| R12 | Third-party outage, price change or withdrawal of a provider | M | M | BeeSoft Technical Lead | Providers sit behind the BeeSoft Social API's stable interface, so BeeSoft can replace one there, with notice (C-08 §6.1); the platform's system status reports the service's state per capability; monitoring of flow failures; budget headroom in A-06; C-08 kept current. |
| R13 | Dependence on the BeeSoft Social API and its shared host (D-06 R15). News, social data and AI for every flow depend on one instance of the service, with one worker, on BeeSoft's server at Hetzner, Helsinki, which also runs staging and another BeeSoft test system behind a shared front door: a fault there stops collection and analysis in both environments. Production's requests and answers pass through that server in transit, where BeeSoft staff with root access can technically see them. | M | H | BeeSoft (service operator); NITDA DPO (transit decision) | Service hardened (read-only container, no Linux capabilities, memory and CPU caps) and stateless (no database, no cache, no payload logs; logs hold metadata only); request bodies by POST, so search terms never appear in URLs or logs; separate client keys, capabilities, rate limits and daily quotas for staging and production; enrichment refused for every client; a public health check for uptime monitoring, and the platform's system status reports the service. NITDA–BeeSoft processor agreement before production; the DPO decides on transit through Finland; alternative: an instance of the service in Nigeria. Not yet deployed. Open. |

Table: Risk register at inception

The risk register is updated weekly and reported in each monthly progress report (C-01).

# 11. Governance and reporting

| Forum or report | When | Who | Output |
|---|---|---|---|
| Sprint planning and review (with demonstration) | Every two weeks | Product Owner; BeeSoft team; Desk Officer invited | Sprint goal; accepted backlog items; review notes |
| Weekly status note | Weekly | BeeSoft Project Manager to the Desk Officer and the Product Owner | Progress, risks, decisions needed |
| Monthly progress report (C-01) | Monthly | BeeSoft Project Manager to the Desk Officer | Progress against the six-month plan; risks, issues and decisions needed |
| Steering meeting | Monthly | Project Sponsor, Product Owner, Desk Officer, ITSA&G representative, BeeSoft Project Manager and Technical Lead | Decisions and escalations, minuted |
| Change notice (C-02) | Before any change to scope, design, hosting, data categories or integrations | BeeSoft to the Desk Officer | Change record with impact |
| Incident notification | Within 24 hours of awareness | BeeSoft to NITDA (Desk Officer and Product Owner) | Incident report |
| Sub-contractor and fourth-party list (C-08) | At inception and on any change | BeeSoft to the Desk Officer | Updated list |
| Hypercare status (E-03) | Weekly during hypercare | BeeSoft to the Desk Officer | Status report |

Table: Governance and reporting cadence

Escalation runs from the Desk Officer to the Product Owner, then to the Director, ITD. Every submission goes through the
Desk Officer.

# 12. Acceptance matrix summary

B-08 (Deliverables, Milestones, Acceptance and Payment Matrix) holds the full matrix: every deliverable mapped to its
checklist item, its milestone, its acceptance evidence, who accepts it and its payment share. In summary:

| Payment milestone | Month | Main deliverables | Accepted by |
|---|---|---|---|
| P1 Inception | 1 | A-01 signed, A-02, A-03 (Charter signed by NITDA), A-05, A-09 screening recorded, B-08 agreed, C-08 | Product Owner; DPO (A-09); Procurement and Legal (A-01, B-08) |
| P2 Design | 2 to 3 | A-04, A-06, A-07, A-08, B-01 to B-07 | ITSA&G; Product Owner |
| P3 Development increment | 3 to 4 | Product increments in B-08 section 6 (platform connectors as approved; AI fairness mitigations), with tests and release SBOMs | Product Owner; ITSA&G |
| P4 Test readiness | 4 | C-05, C-07, installation on NITDA infrastructure for UAT | ITSA&G; Product Owner |
| P5 Security, UAT and training | 5 | C-03, D-02, D-03, C-06 and D-04, D-10, D-11 | ITSA&G; Product Owner |
| P6 Clearance and go-live | 6 | Phase 3 Clearance pack accepted; DS Clearance Certificate signed; deployment record | ITSA&G; Director, ITD |
| P7 Final payment | After go-live | Signed DS Clearance Certificate and accepted handover (E-06) | Product Owner; Desk Officer confirms both documents |

Table: Acceptance and payment summary (B-08 governs)

No payment is due without accepted deliverables. Final payment is released only on the signed DS Clearance Certificate
and the accepted handover.

# 13. Assumptions

- The contract runs six calendar months from its start date.
- ITD review times are as checklist Section 1 states; after go-live, ITD handles changes in 5 working days (E-05).
- ITD provides the production VM(s) by the end of Month 3.
- The Product Owner attends a sprint review every two weeks.
- Platform access decisions (B-04) are made by the end of Month 2.
- The platform uses hosted AI models through prompts, reached through the BeeSoft Social API by alias; the project
  trains or fine-tunes no model.
- UAT data is as the DPO's decision permits.
- Staging remains BeeSoft's for development testing and demonstration, with no NITDA live data. The BeeSoft Social API
  on the same server relays production's requests without storing them (risk R13).

# 14. Inputs needed from NITDA

- The production hostname and the production VM(s), network, TLS choice and backup storage (D1).
- The name of the NITDA DPO (section 8.2).
- The name of the Director, ITD (section 8.2).
- ITD infrastructure and operations contacts and business users (section 8.2).
- The Project Sponsor for the steering meeting (section 11).
- The items in section 9 (D1 to D10), on the dates shown.
- NITDA's decisions for the BeeSoft Social API (D3, D5): the processor agreement (Procurement and Legal Unit), the
  DPO's decision on production data in transit through Finland, ITD's outbound rule from the production VM to the
  service, and the Desk Officer's acknowledgement of notice N-01 (C-08 §6.1).
