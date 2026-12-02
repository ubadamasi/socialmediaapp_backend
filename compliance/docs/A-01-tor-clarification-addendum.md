---
ref: A-01
title: ToR Clarification and Proposed Contract Addendum
item: ToR clarification and contract addendum
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Proposed clause AD-3.6 amended and flagged for Procurement and the Legal Unit (email and platform-API accounts in NITDA's name; news, social data and AI provided by the Contractor through the BeeSoft Social API on the Contractor's accounts, under a processor agreement; the data stays NITDA's); AD-11.1 covers a change of default model alias; AD-2.6 covers the providers behind the service; notes corrected (author handle in AI requests, CL-45), transit through Finland recorded, providers referred to by C-08 ID; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document sets out BeeSoft's proposals for:

- clarifications to the Terms of Reference (ToR, June 2026) of the NITDA Social Media Trends Analytics Platform (AI)
  Development, Phase II (Part A, section 3);
- clauses for a contract addendum that add the obligations named in checklist item A-01 (Part B, section 4).

It is a draft for NITDA's Procurement Department, Legal Unit and the Product Owner, submitted through the Desk Officer.
It has no contractual effect until the parties sign it (section 6). It is not legal advice: the Legal Unit settles the
final wording.

Issue 1.1 (2 December 2026) follows the move of news, social data and AI to the BeeSoft Social API, BeeSoft's own
integration service (C-02 CL-42 to CL-50; C-08 P0). It amends proposed clause AD-3.6 (accounts and data), which
Procurement and the Legal Unit are asked to review again, extends AD-2.6 and AD-11.1, and updates the notes. The move is
implemented and verified locally; it is not yet deployed to staging or production.

BeeSoft did not hold the ToR text when it prepared this draft. Where a clause changes the ToR, it names the ToR
section. Procurement adds the paragraph references and the current wording from the signed ToR and from the Phase 2
Pre-Clearance conditions.

The DSGF terms used here (DSGF, ATSC, DS Clearance Certificate, Deployment Approval (Go-Live Gate), Central Software
Registry, ITSA&G) are used as the checklist uses them. Their full texts were not available to BeeSoft. Clause AD-6 deals
with the ATSC.

| Element named in checklist item A-01 | Answered in |
|---|---|
| Correct the Section 1 drafting text | 3.1 (clause T-1) |
| Replace the wording "automation project" | 3.2 (clause T-2) |
| Reconcile the social-platform list (Section 1 against Section 5) | 3.3 (clause T-3) |
| DSGF obligations | 4.2 (AD-2) |
| Intellectual property, including Phase I assets | 4.3 (AD-3) |
| SBOM | 4.4 (AD-4) |
| VAPT | 4.5 (AD-5) |
| ATSC | 4.6 (AD-6) |
| NDPA 2023 | 4.7 (AD-7) |
| ISO/IEC 27001 | 4.8 (AD-8) |
| Quantified non-functional requirements | 4.9 (AD-9); B-06 |
| Acceptance matrix | 4.10 (AD-10); B-08 |
| Contractor signs once agreed | 6 |

Table: Checklist item A-01 and where this document answers it

# 2. How the draft is arranged

- Part A (clauses T-1 to T-3) corrects the ToR text. Part B (clauses AD-1 to AD-13) is the addendum.
- Clause text is in normal type. Paragraphs headed *Note* explain the reason for a clause or the current state of the
  platform. They are not clause text.
- In the notes, "implemented and verified" means built and tested with recorded evidence; "implemented" means built but
  not yet verified in production; "planned" names an owner and date; "NITDA decision" means BeeSoft cannot close the
  point alone.
- Section 5 lists every clause with its checklist link, the supporting document and the NITDA unit that settles its
  wording. Section 7 lists the inputs and decisions this draft needs from NITDA, by owner.
- Documents are cited by checklist Ref, for example A-05 (Phase I Assets Inventory and Gap Assessment), B-04 (Social
  Platform API Access Plan), B-06 (Software Requirements Specification) and B-08 (Deliverables, Milestones, Acceptance
  and Payment Matrix).

# 3. Part A: clarifications to the Terms of Reference

## 3.1 T-1 Section 1 drafting

**T-1.1** Section 1 of the ToR is corrected as set out in the table below. Where the ToR repeats a corrected passage
elsewhere, the same correction applies there.

| Item | ToR reference | Current text | Replace with |
|---|---|---|---|
| (a), (b) | Section 1 | — | Corrected text for each, to be agreed with the Product Owner |
| (c) | Title page; Section 1 | the current project name | "NITDA Social Media Trends Analytics Platform (AI) Development, Phase II" |
| (d) | Section 1 | "automation project" | "an AI-enabled social media trends analytics platform" (clause T-2) |
| (e) | Section 1 | the current platform list | the platform list in clause T-3.3 |

Table: Section 1 corrections

**T-1.2** Section 1: add at the end: "Phase II extends the platform delivered in Phase I (the Phase I Assets, clause
AD-3). It is delivered over six months in two-week sprints and is governed by the DSGF Compliance and Close-out
Checklist."

*Note.* The passages to correct are those listed in the Phase 2 Pre-Clearance conditions, which the Desk Officer
holds. BeeSoft will propose further corrections if it finds any when it receives the ToR text. The checklist v1.0
carries "Phase I" in its title line and "Phase II" in its project field. This draft uses "Phase II" throughout.

## 3.2 T-2 The wording "automation project"

**T-2.1** Section 1: replace "automation project" with "an AI-enabled social media trends analytics platform".

**T-2.2** The same replacement applies wherever else the ToR uses "automation project" for this project.

*Note.* The platform collects public posts and news articles. It uses AI to suggest search terms and to score
sentiment, emotion, content flags and narratives, and it shows the results to analysts. It takes no decision and no
action about a person: analysts review every alert (acknowledge, resolve or dismiss), and results are shown at signal
and session level. "Automation project" could be read as automated decision-making, which NDPA 2023 s.37 restricts. The
new wording describes what is built. B-05 (AI Governance) sets out the human oversight.

## 3.3 T-3 The social-platform list

**T-3.1** Section 1: replace the platform list with the list in clause T-3.3.

**T-3.2** Section 5: replace the platform list with the list in clause T-3.3.

**T-3.3** "The social platforms in scope are X (formerly Twitter), Facebook, Instagram, YouTube and TikTok."

**T-3.4** "Integration work on a platform starts only after the written confirmation for that platform required by
checklist B-04: the access route, the platform's terms, rate limits, fees, and the fallback if access is withdrawn.
Collection from a platform goes live only if the platform's terms permit NITDA's use."

**T-3.5** "If a platform refuses or withdraws access, or its terms do not permit the use, the Product Owner decides
whether to drop, defer or replace that platform. The decision is notified to the Desk Officer and recorded in the change
log (C-02) before it is implemented, and the acceptance and payment matrix (B-08) is adjusted on a price adjustment
rule that Procurement and the Product Owner set."

| Platform | State on 2 December 2026 | Published facts relevant to T-3.4 (read 22 November 2026) |
|---|---|---|
| X | Integrated in Phase I, through a third-party social data API (the social data provider, C-08 P2). From the integration release (implemented and verified locally; not yet deployed) reached only through the BeeSoft Social API | X Developer Agreement (last updated 27 April 2026): X content may be made available to a government end user only on an Enterprise plan (§XIV.C); surveillance, intelligence gathering and profiling by political affiliation or beliefs are prohibited without X's written approval (§XIV.B). X Terms of Service prohibit scraping without X's prior written consent. |
| Instagram | Integrated in Phase I, through the same social data provider (C-08 P2); as for X from the integration release | Meta terms: no automated collection without Meta's prior permission; the Meta Platform Terms prohibit processing platform data for surveillance. The Instagram Graph API hashtag search allows 30 unique hashtags per rolling 7 days per account, after App Review. |
| Facebook | Phase II scope; not integrated | The same Meta terms apply. The Meta Content Library is open to researchers at academic and not-for-profit institutions. |
| YouTube | Phase II scope; not integrated | YouTube Data API v3 default quota: 100 search calls a day, plus 10,000 units a day for other endpoints; more quota by application. |
| TikTok | Phase II scope; not integrated | TikTok Research API: commercial entities are not eligible; Nigeria is not on the eligible list; government bodies are not mentioned. |

Table: Platforms in scope and the facts that bear on access

*Note.* The social data provider's terms (C-08 P2; October 2026) make its customer responsible for complying with the
terms of the underlying platforms, and do not say whether its data comes from official APIs. That customer is BeeSoft,
which holds the account behind the BeeSoft Social API (clause AD-3.6). Collecting through a third party, directly or
through the BeeSoft Social API, therefore does not settle the platforms' terms. B-04 records the written position for
each platform.

# 4. Part B: proposed addendum clauses

## 4.1 AD-1 Definitions and precedence

**AD-1.1** In this addendum:

- "Platform" means the NITDA Social Media Trends Analytics Platform: its back end, web console, deployment kit,
  configuration and documentation.
- "Phase I Assets" means the assets delivered in Phase I, as listed in A-05, including the source code of the back end
  and of the web console known as Project Sentinel.
- "Deliverables" means everything the Contractor delivers under the contract and this addendum, as listed in B-08.
- "Checklist" means the DSGF Compliance and Close-out Checklist, v1.0 of 20 November 2026, issued by the ITSA&G
  Division, ITD, and any later version the Desk Officer notifies to the Contractor.
- "Production Environment" means NITDA's infrastructure in Nigeria on which the Platform runs for operational use.
- "Staging Environment" means the Contractor's environment for development testing and demonstration. It is not for
  operational use or for NITDA's live data.
- "Release" means a version of the Platform deployed to any environment.
- "Third-party Component" means software, a service or data not created under the contract, including open-source
  software and external AI, data and email services.
- "SBOM" means a software bill of materials in CycloneDX or SPDX format.
- "LSTO" means a software testing organisation licensed by NITDA.

**AD-1.2** Where this addendum conflicts with the ToR or the contract on a matter it covers, this addendum prevails
(precedence rule to be confirmed by the Legal Unit).

## 4.2 AD-2 DSGF obligations

**AD-2.1** The Contractor delivers every item in the Contractor column of the Checklist and keeps its evidence current.

**AD-2.2** The Contractor submits every document and evidence file to the Desk Officer only, in editable and PDF form,
named with the engagement reference, the item Ref and a version number.

**AD-2.3** The Platform is not deployed for operational use, and does not go live, before the DS Clearance Certificate
is signed and Deployment Approval (Go-Live Gate) is given.

**AD-2.4** The Contractor notifies the Desk Officer in writing of any change to scope, design, hosting, data categories
or integrations before implementing it, and records it in the change log (C-02). A change of AI model counts as a
change of integration (AD-11).

**AD-2.5** The Contractor notifies NITDA of any security or supply-chain incident affecting the Platform within 24 hours
of becoming aware of it.

**AD-2.6** The Contractor discloses sub-contractors and fourth-party providers, including cloud and AI service
providers and the providers behind the BeeSoft Social API, before it uses them, and keeps the list current (C-08). A
change of the provider that serves a capability of the BeeSoft Social API, or of where that service runs, is notified
under AD-2.4.

**AD-2.7** The Contractor submits a monthly progress report against the six-month plan (C-01), by a day of each month
that Procurement and the Product Owner set, and answers ITD queries on the Phase 3 Clearance pack within 2 working days
(D-13).

**AD-2.8** Escalation runs from the Desk Officer to the Product Owner, then to the Director, ITD. A formal appeal
against an ITD decision is lodged in writing within 10 working days, as the Checklist states.

**AD-2.9** After go-live the Contractor supports the annual VAPT re-test and resubmits the SBOM each year, and makes
changes only through Change and Release Management (E-05).

*Note.* These clauses restate the Checklist's Sections 1 and 2 so that they bind under the contract. The Checklist is the
only source BeeSoft holds for the DSGF review times and the appeal period.

## 4.3 AD-3 Intellectual property, including the Phase I Assets

**AD-3.1 Deliverables.** All intellectual property rights in the Deliverables created under the contract vest in NITDA
on creation or on payment for the milestone, as the Legal Unit decides. This covers source code, configuration, build
and deployment scripts, AI prompts and response schemas, evaluation data sets and the evaluation harness, data
pipelines, documentation and training material. The Contractor assigns these rights to NITDA and waives, or obtains the
waiver of, moral rights to the extent the law allows.

**AD-3.2 Phase I Assets.** The Contractor transfers to NITDA, or confirms that NITDA already holds, all rights in the
Phase I Assets listed in A-05; the Legal Unit decides which, and the effective date of any transfer. The Contractor
lists any Phase I Asset owned by a third party, with its owner and licence, and confirms the position with the Legal
Unit.

**AD-3.3 Deposit and clean build.** The Contractor deposits the source code of Phase I and Phase II, the AI prompts and
evaluation sets, the data pipelines, and the build and deployment scripts in a NITDA-controlled repository, at each
payment milestone and finally in the Phase 3 Clearance pack (deposit points proposed, to be confirmed by ITSA&G), and
shows a clean build from that repository (D-08). Credentials for NITDA's accounts are handed over through a channel
ITSA&G approves, never in the code repository.

**AD-3.4 Third-party and open-source components.** Third-party Components stay under their own licences. The
Contractor lists each one, with its version and licence, in the SBOM (AD-4), confirms that the licences permit NITDA's
use, and does not introduce, without the Product Owner's prior written approval, a component that needs a paid licence
or would oblige NITDA to publish its own code or data.

**AD-3.5 Contractor background material.** The Contractor lists any material it owned before the contract and embeds in
a Deliverable, and confirms the position with the Legal Unit. The Contractor grants NITDA a perpetual, irrevocable,
royalty-free licence to use, copy, modify and have modified that material for NITDA's purposes.

**AD-3.6 Accounts and data** (amended in issue 1.1; for review by Procurement and the Legal Unit). Accounts with email
and platform-API providers used in the Production Environment are opened in NITDA's name. News, social data and AI
analysis (and enrichment, only if the DPIA approves it) are provided by the Contractor through the BeeSoft Social API,
the Contractor's own service (C-08 P0), under the Contractor's accounts with the providers behind it (C-08, P1 to P4),
which are the Contractor's sub-processors, and under the processing agreement of AD-7.1, which covers that service.
Data collected or produced by the Platform, including data passing through the BeeSoft Social API, belongs to NITDA.

**AD-3.7 Close-out.** At close-out the Contractor returns NITDA's materials and access, and confirms in writing that it
keeps no residual access (E-07).

*Note on AD-3.6 (for Procurement and the Legal Unit).* Issue 1.0 proposed that every provider account used in
production, including AI, social data and news, be opened in NITDA's name. The move to the BeeSoft Social API
supersedes that part (C-02 CL-44, proposed Material change; advance notice N-01 of 2 December 2026, C-08 §6.1, before
implementation on staging). NITDA is controller; BeeSoft is NITDA's processor for the service; the providers behind it
are BeeSoft's sub-processors, on BeeSoft's accounts; NITDA holds no account with them. NITDA keeps its own email
account in production. The service stores nothing (no database, no cache, no payload logs; its logs hold metadata
only). A NITDA–BeeSoft processor agreement is needed before production: Procurement and the Legal Unit settle it
(sub-processor list, advance notice, no storage, audit, deletion and return), together with the amended wording of
AD-3.6 and the commercial treatment of the service (A-06).

*Note.* Current state: from the integration release (implemented and verified locally; not yet deployed), the
deployment kit places two external-service keys on the production server: the BeeSoft Social API's client key for
production (`sentinel-production`, issued by BeeSoft at the production gate) and the key of NITDA's own email account.
The Platform holds no key of the providers behind the service. A-05 lists the Phase I repositories and where they are
held. BeeSoft is to confirm the Phase I delivery history and IP position for AD-3.2.

## 4.4 AD-4 SBOM for each release

**AD-4.1** The Contractor delivers an SBOM with every Release: one per container image, listing every component with
its version and licence (C-04).

**AD-4.2** Each SBOM comes with a licence review and a vulnerability review that lists known vulnerabilities by
severity, with the fix or the reason no fix is needed.

**AD-4.3** The final SBOM and its vulnerability summary are submitted for ITD acceptance in the Phase 3 Clearance pack
(D-09) and refreshed every year after go-live (E-05).

*Note.* Implemented and verified: each deployment writes a CycloneDX SBOM for each image, with Syft 1.57.2 running
offline. On 22 November 2026 this produced SBOMs for all six images (api, web, gateway, backup, edge, db) of the release
candidate on a local production-mode stack. C-04 reports them.

## 4.5 AD-5 Vulnerability assessment and penetration testing (VAPT)

**AD-5.1** Before go-live, an LSTO agreed with ITD carries out an independent VAPT of the Platform as deployed in the
Production Environment, or in an identical environment ITSA&G agrees (D-02). ITSA&G and Procurement decide whether the
Contractor or NITDA appoints and pays the LSTO.

**AD-5.2** The scope covers the web console; the API, including sign-in, two-step sign-in, tokens and role-based
authorisation; the front door and gateway configuration; container and host hardening as far as NITDA permits; and the
handling of secrets for external services. The depth follows the software class NITDA declares under the Software
Testing Organisations Licensing Guideline; the National Software Testing Guideline sets OWASP ASVS Level 1, 2 or 3 for
Class C, B or A.

**AD-5.3** The Contractor fixes every critical and high finding before go-live, and the same tester re-tests and
reports. Medium and low findings receive a dated remediation plan.

**AD-5.4** The Month 5 security audit (C-03: code review record, SAST, DAST, and dependency, image and secrets scans of
the release candidate, with a record of fixes) comes before the VAPT.

**AD-5.5** The VAPT is repeated every year and after any significant change (E-05).

*Note.* The National Software Testing Guideline (signed 14 July 2026; in force from a date NITDA issues) requires
testing and certification by a licensed testing organisation before operational deployment. It requires SAST and
software composition analysis for all software, DAST and secrets scanning for Class B and above, and penetration testing
for Class A. BeeSoft's own scans (C-03) support the VAPT; they do not replace it.

## 4.6 AD-6 ATSC

**AD-6.1** The Contractor declares every component of the Platform, with its version, in the design pack (B-01) and in
each SBOM (AD-4).

**AD-6.2** The ATSC text was not available to the Contractor when this addendum was drafted. Within a number of working
days that ITSA&G sets, counted from ITD sharing it, the Contractor maps every component to the ATSC and lists any
component the ATSC does not cover, with a justification and an alternative, for ITSA&G's decision.

**AD-6.3** A component change that ITSA&G requires under AD-6.2 is handled as a change (C-02). Its effect on time and
price is agreed before it is implemented.

*Note.* Main components as built: Python 3.13, Django 6.0.10, Django REST framework 3.18.3, Django-Q2 1.9.0, gunicorn
23.0.0, PostgreSQL 16, Node 22, Next.js 16.4.6, React 19.2.3, Caddy 2.11.9 and Docker Compose. The SBOMs carry the full
component lists.

## 4.7 AD-7 Nigeria Data Protection Act 2023

**AD-7.1** NITDA is the data controller for personal data the Platform processes in the Production Environment. The
Contractor processes personal data only on NITDA's documented instructions, as processor, under a written processing
agreement that meets NDPA 2023 s.29, attached as a schedule or signed separately as the Legal Unit decides.

**AD-7.2** No personal data is ingested in the Production Environment before the Data Protection Officer (DPO) has
recorded the classification and DPIA screening decision (A-09) and, where the screening requires one, approved the DPIA
(D-06).

**AD-7.3** The Contractor builds in and maintains: data minimisation (AI requests carry post text and platform only;
alert emails carry no post text and no author); retention periods and automatic deletion as the DPO sets them; erasure
of an author's data and suppression of further collection on request; profiling features switched off unless the DPIA
approves them; role-based access; the audit trail; and encryption in transit and of backups.

**AD-7.4** Personal data leaves Nigeria only to the fourth parties listed in C-08 and only on a transfer basis NITDA has
recorded under NDPA ss.41 to 43. The Contractor gives NITDA the information it needs to record that basis and, where
NITDA asks, proposes an alternative provider.

**AD-7.5** The Contractor notifies NITDA of a personal-data breach within 24 hours of becoming aware of it, with the
information NITDA needs to notify the NDPC within 72 hours (NDPA s.40).

**AD-7.6** The Contractor helps NITDA answer data-subject requests (access, rectification, erasure, objection) within
the number of working days, from NITDA's request, that the DPO sets.

**AD-7.7** The Staging Environment holds no NITDA live data.

**AD-7.8** At the end of the contract the Contractor deletes or returns personal data as NITDA instructs, and confirms
this in writing.

*Note.* Implemented on 22 November 2026: AI requests carry no separate author field; enrichment (author profiles, the
back end of Deep Trace) is off by default platform-wide, both as a flow step and through the console's "Enrich Signal"
(the endpoint refuses while enrichment is off, and queued enrichment tasks skip); collected data is deleted daily once
the DPO sets the retention period; an erasure command removes an author's posts, flags, enrichment and stored reports
and can suppress further collection, and a suppressed author's posts are also kept out of the run's later steps, so
their text never reaches the AI provider. Correction (C-02 CL-45): until the move to the BeeSoft Social API the
author's handle still reached the AI provider (C-08 P1) inside the post text, because the social data provider
(C-08 P2) added a title line "@author on X" (or Instagram) that the Platform stored at the start of the text. Issue 1.0
of this document said that handles were no longer sent; that was wrong in this respect. With the integration release
(implemented and verified locally on 1 and 2 December 2026: 0 of 427 posts collected began with such a line; not yet
deployed) the BeeSoft Social API always removes the title, and the Platform drops such a leading line before any AI
request, which also covers posts stored earlier. The BeeSoft Social API also refuses enrichment for every client.
NITDA decisions: retention period, DPIA approval and filing, lawful basis, the transfer basis for the BeeSoft Social
API (Finland, in transit), the AI and social data providers behind it (C-08 P1, P2) and the email provider (C-08 P5),
and the DPO's decision on production data in transit through Finland (clause AD-12).

## 4.8 AD-8 ISO/IEC 27001 baseline

**AD-8.1** The Contractor maps the Platform's security controls, and its own development and support practices, to
ISO/IEC 27001:2022 Annex A as a baseline reference (B-07), and keeps the mapping current.

**AD-8.2** The mapping is evidence of alignment. It is not a certification.

**AD-8.3** In the Production Environment the Platform runs under NITDA's information security policies. The Contractor
follows them whenever it accesses NITDA's systems.

## 4.9 AD-9 Quantified non-functional requirements

**AD-9.1** The non-functional requirements baselined in the Software Requirements Specification (B-06) are acceptance
criteria under the contract. They change only through the change procedure (C-02).

**AD-9.2** The headline figures are below. They are proposals until B-06 is baselined; the baselined B-06 values then
apply.

| Requirement | Proposed figure | Verified by |
|---|---|---|
| Availability (Production Environment) | At least 99.5% per calendar month, with the exclusions in A-08 | Monitoring; monthly service report |
| Concurrent users | 50 sustained, 100 at peak (B-06 NFR-07) | Load test (C-05, D-03) |
| Response times at 50 users (95th percentile) | List and detail API at most 1.0 s; dashboard and analytics at most 2.0 s; console pages at most 1.5 s; under 1% of requests failing (NFR-08 to NFR-11) | Load test |
| Post volumes | 100,000 posts a day sustained and 300,000 on a peak day; about 18 million posts stored over a 180-day retention period (NFR-01, NFR-02, NFR-04) | Load test at the target rate (D-03) |
| External API limits | Per provider and platform, and the BeeSoft Social API's limits for the production client, as recorded in B-04 and B-06 | B-04 confirmations |
| Recovery point objective (RPO) | 24 hours, from the nightly encrypted backup; 1 hour as an option (NFR-20) | Restore test (D-12) |
| Recovery time objective (RTO) | 4 hours (NFR-21) | Restore test (D-12) |
| Audit trail retention | At least 12 months (400 days configured) | D-05 |
| AI sentiment accuracy | At least 80% accuracy and macro-F1 of at least 0.80 on the labelled seed set, every post answered; the same label on a repeat run for at least 90% of posts (NFR-42, NFR-46) | AI evaluation (C-05) |
| AI fairness | Systematic flip rate at most 5%; largest gap between group mean scores at most 0.10; no benign post or variant flagged (NFR-43, NFR-44) | AI evaluation (B-05, C-05) |
| Support | Resolution: P1 4 hours, P2 24 hours, P3 5 working days | A-08; D-12 |

Table: Headline non-functional requirements (proposed)

## 4.10 AD-10 Acceptance and payment

**AD-10.1** The deliverables, milestones, acceptance evidence, accepting party and payment shares in B-08 form part of
the contract.

**AD-10.2** A deliverable is accepted when the accepting party named in B-08 signs its acceptance. For a Checklist item,
acceptance means the status Verified in the Desk Officer's tracker.

**AD-10.3** Acceptance follows these steps: the Contractor submits through the Desk Officer; the Desk Officer
acknowledges within 1 working day and checks completeness; the accepting party reviews within the review period
(architecture review: 15 working days); the accepting party accepts in writing or rejects with written reasons; the
Contractor resubmits within the resubmission period after a rejection. Procurement and the Product Owner set the review
and resubmission periods.

**AD-10.4** No payment is made without accepted deliverables.

**AD-10.5** Final payment is released only on the signed DS Clearance Certificate and the accepted handover (E-06).

**AD-10.6** Procurement and the Product Owner decide the deemed-acceptance rule: no deemed acceptance, or deemed
acceptance after a stated number of working days without a decision.

## 4.11 Related clauses BeeSoft recommends

**AD-11 AI model changes.**

**AD-11.1** The Contractor does not change the AI model used in the Production Environment, for all tasks or for one
task (signal discovery, sentiment or narrative), including a change of default model alias (in the Platform's settings
or in the BeeSoft Social API's settings for the production client), unless (a) it has evaluated the candidate model
with the agreed evaluation harness against the targets in B-06 and B-05 (accuracy, fairness, repeatability,
signal-discovery quality and drift) and submitted the results, (b) it has notified the Desk Officer in writing before
the change, and (c) the Product Owner agrees.

**AD-11.2** Where a provider retires a model at short notice, the Contractor evaluates the replacement as soon as it can
and reports the results. NITDA may require another model if the targets are not met.

*Note.* Phase I called the AI provider directly (C-08 P1). The provider shut down the Platform's previous default
model on 1 December 2026 and announced that it would route that model's requests to a newer model at the same price.
On 22 November 2026 BeeSoft evaluated three models and changed the code's default to that newer model, now served by
the BeeSoft Social API as alias `bsa-ai-1` (A-02, section 3.4; B-05 names the models). Since the move to the BeeSoft
Social API (C-02 CL-46; implemented and verified locally, not yet deployed) the Platform names a model only by the
service's alias. Aliases are immutable: an alias never points to another model, and a new model gets a new alias.
None of the models evaluated meets every proposed fairness target, and neither did `bsa-ai-1` through the service on
2 December 2026; B-05 sets out the mitigations. Every stored AI result records the service, the task, the alias and a
build fingerprint (results stored earlier record the provider and model), so results from before and after a change
of model can be told apart.

**AD-12 Environments.**

**AD-12.1** The Platform runs for operational use only in the Production Environment, on NITDA's infrastructure in
Nigeria (B-02), and only after the DS Clearance Certificate and Deployment Approval.

**AD-12.2** The Contractor's Staging Environment (hosted in Finland) is used only for development testing and
demonstration. It holds no NITDA live data and is not a production environment.

*Note.* The BeeSoft Social API is to run as one instance on BeeSoft's server at Hetzner, Helsinki, the server that hosts
the Staging Environment and another BeeSoft test system, and to serve both staging and production, each with its own
client key, capabilities, rate limits and daily quotas. Once production uses it, production's requests and the answers
pass through that server in transit; the service keeps no copy (C-08 P0; D-06 R15). Whether production data may transit
Finland in this way is the DPO's decision; the alternative is an instance of the service in Nigeria. The service is not
yet deployed.

**AD-13 Support and warranty.** The support model, service levels, warranty and hypercare in A-08 (Post-Deployment
Support Model, Service Levels and Warranty) and E-03 (Hypercare Plan), once agreed, form part of the contract.

# 5. Clause summary

| Clause | Subject | Checklist link | Supporting document | NITDA unit that settles the wording | Phase 2 condition |
|---|---|---|---|---|---|
| T-1 | Section 1 drafting | A-01 | none | Procurement; Product Owner | — |
| T-2 | "Automation project" | A-01 | B-05 | Procurement; Product Owner | — |
| T-3 | Platform list | A-01; B-04 | B-04; A-05 | Product Owner; Legal Unit (platform terms) | — |
| AD-1 | Definitions and precedence | none | none | Legal Unit | none |
| AD-2 | DSGF obligations | Sections 1 and 2; C-01; C-02; C-08; D-13; E-05 | This pack | Legal Unit; Desk Officer | — |
| AD-3 | IP and Phase I Assets; accounts and data | A-05; D-08; E-07 | A-05; C-04; C-08 | Legal Unit; Procurement | — |
| AD-4 | SBOM | C-04; D-09; E-05 | C-04 | ITSA&G | — |
| AD-5 | VAPT | C-03; D-02; E-05 | B-03; C-03 | ITSA&G | — |
| AD-6 | ATSC | B-01 | B-01 | ITSA&G | — |
| AD-7 | NDPA 2023 | A-09; D-05; D-06 | A-09; C-08; D-06 | DPO; Legal Unit | — |
| AD-8 | ISO/IEC 27001 | B-07 | B-07 | ITSA&G | — |
| AD-9 | Quantified NFRs | B-06; D-03; D-12 | B-06 | Product Owner; ITSA&G | — |
| AD-10 | Acceptance and payment | B-08; E-06 | B-08 | Procurement; Product Owner | — |
| AD-11 | AI model changes | B-05; C-02 | B-05 | Product Owner; ITSA&G | none |
| AD-12 | Environments | B-02 | B-02 | ITD | — |
| AD-13 | Support and warranty | A-08; D-12; E-03 | A-08; E-03 | Product Owner; Procurement | none |

Table: Proposed clauses, their links and owners

# 6. Sign-off

The parties sign once the wording is agreed. The Desk Officer logs the signed addendum (checklist A-01).

| Party | Name and designation | Signature | Date |
|---|---|---|---|
| For BeeSoft (Contractor) | | | |
| Product Owner | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD | | |
| Procurement Department | | | |
| Legal Unit | | | |
| For NITDA (authorised signatory) | | | |
| Logged by the Desk Officer | Dr. Adamu Sani, ITD | | |

Table: Signatures

# 7. Inputs needed from NITDA

From Procurement and the Product Owner:

- ToR references and current wording for every replacement: the paragraphs of Section 1 and Section 5, the current
  text, the current project name and the platform lists in Sections 1 and 5; the other ToR references where
  "automation project" recurs.
- The corrected text, agreed with the Product Owner, for each Section 1 passage.
- The Phase 2 condition reference for the Section 1 corrections, and the Phase 2 condition for each clause in
  section 5.
- The price adjustment rule when a platform is dropped, deferred or replaced (T-3.5).
- The day of each month for the monthly progress report (AD-2.7).
- Review and resubmission periods, in working days, and the deemed-acceptance rule: none, or after a stated number of
  working days without a decision (AD-10.3, AD-10.6).
- Baselining of the B-06 figures that AD-9.2 quotes (Product Owner).

From the Legal Unit:

- The precedence rule (AD-1.2).
- When rights vest: on creation, or on payment for the milestone (AD-3.1).
- Phase I Assets: whether the Contractor transfers them to NITDA or confirms that NITDA already holds the rights, and
  the effective date of any transfer (AD-3.2).
- Whether the processing agreement is attached as a schedule or signed separately (AD-7.1).
- With Procurement: the amended wording of AD-3.6 (issue 1.1), and the NITDA–BeeSoft processor agreement for the
  BeeSoft Social API (sub-processor list, advance notice, no storage, audit, deletion and return), needed before
  production (AD-3.6, AD-7.1).
- The names and designations of the Procurement, Legal Unit and NITDA authorised signatories (section 6).

From ITSA&G:

- Confirmation of the deposit points, proposed as each payment milestone and finally the Phase 3 Clearance pack
  (AD-3.3).
- Whether the Contractor or NITDA appoints and pays the LSTO for the VAPT (AD-5.1), with Procurement.
- The number of working days to map the ATSC once shared (AD-6.2), and the ATSC text itself.

From the DPO:

- The number of working days for the Contractor's help with data-subject requests (AD-7.6).
- The decision on production data in transit through Finland in the BeeSoft Social API, or an instance in Nigeria
  (AD-7.4; note to AD-12).
