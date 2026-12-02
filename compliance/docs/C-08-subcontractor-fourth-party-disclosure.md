---
ref: C-08
title: Sub-contractor and Fourth-Party Provider Disclosure
item: "Disclosure of sub-contractors and fourth-party providers (including cloud and AI service providers)"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "New P0, the BeeSoft Social API, operated by BeeSoft as NITDA's processor, with P1 to P4 as BeeSoft's sub-processors on BeeSoft's accounts (NITDA holds no provider account); correction on author handles sent to P1; news licence and attribution with BeeSoft; past-tense model lifecycle and model aliases; new notice triggers; P10: GitHub also runs the back end's CI; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document discloses every sub-contractor and fourth-party provider that Project Sentinel or its delivery depends
on: cloud, AI, data and other service providers. For each it states the service, the data shared, where the data is
processed, the status of the terms and processor agreement, the risk and the alternatives. It also sets the rule for
keeping the list current and the commitment to notify incidents within 24 hours.

The list is as of 2 December 2026 (issue 1.1). It covers production as designed (NITDA's infrastructure), staging
(BeeSoft's), the BeeSoft Social API (BeeSoft's own service, which serves both) and the build and development tools.

Issue 1.1 records the move of news, social data and AI analysis to the BeeSoft Social API (C-02, CL-42 to CL-50),
notified to the Desk Officer in advance with notice N-01 of 2 December 2026 (section 6). The change is implemented and
verified on a developer machine; it is not deployed. Staging still runs the earlier release, which calls the providers
P1 to P3 directly on BeeSoft's accounts, until the integration release is deployed after notice N-01.

| Checklist C-08 element | Section |
|:--------------------------------------------------------------|:--------------------|
| Disclosure of sub-contractors | 3 |
| Disclosure of fourth-party providers, including cloud and AI service providers | 4, 5 |
| Submit the list and keep it current (Contractor) | 6 |
| File the list; route new entries to ITSA&G (Desk Officer) | 6 |
| Sub-contractors and fourth parties disclosed in advance; incidents notified within 24 hours (checklist section 1, rule 7) | 6, 7 |

# 2. Definitions and account holders

- **Sub-contractor**: an organisation or person BeeSoft engages to perform part of the contract.
- **Fourth-party provider**: an organisation whose service the platform, or its build and delivery, depends on, and
  which BeeSoft does not employ to perform the contract: AI, data, email, hosting, certificates, package registries.
- **Processor service**: a service that BeeSoft itself operates and through which the platform's data passes, so that
  BeeSoft processes that data on NITDA's behalf (NITDA is the controller, BeeSoft the processor): the BeeSoft Social
  API (P0).
- **Sub-processor**: a provider that BeeSoft engages, on BeeSoft's own account, to process NITDA's data for a processor
  service: P1 to P4, behind the BeeSoft Social API.

**Who holds the accounts.** The BeeSoft Social API (P0), which BeeSoft operates as NITDA's processor, provides news,
social data and AI analysis to the platform; it would also provide enrichment if the DPIA ever approved it (it refuses
enrichment today). BeeSoft holds the accounts with Google (P1), API Direct (P2), NewsData.io (P3) and Apify (P4): they
are BeeSoft's sub-processors, and NITDA holds no account with them. Staging and production reach the service with
separate client keys, each with its own capabilities, rate limits and daily quotas, on the same BeeSoft accounts. Email
(P5) is not behind the service: Sentinel calls Resend directly, from NITDA's own account in production and from
BeeSoft's on staging. This supersedes issue 1.0, under which NITDA was to hold its own accounts with these providers in
production (C-02, CL-44, which also supersedes the account-holder part of CL-01 and proposed clause AD-3.6 of A-01). A
NITDA–BeeSoft processor agreement is needed before production (section 4.2, P0).

# 3. Sub-contractors

| Name | Role in the contract | Access to NITDA data | Location | Status |
|:-------------------|:--------------------------|:--------------------------|:------------------|:------------------------------|
| None declared | — | — | — | — |

BeeSoft will not engage a sub-contractor without notifying the Desk Officer in writing first (section 6). The BeeSoft
Social API is BeeSoft's own service, not a sub-contractor; it is listed as P0 in section 4.

# 4. Fourth-party providers

## 4.1 Service, data and location

| # | Provider | Service; when used | Data shared | Where the data is processed (as published) |
|:----|:------------------------------|:------------------------------------|:------------------------------------|:------------------------------------|
| P0 | BeeSoft Social API (BeeSoft's own service, release 1.0.0; BeeSoft is NITDA's processor) | The one integration service for news, social data, AI analysis and enrichment (refused): every flow, on staging and in production, each with its own client key. Also BeeSoft's AI evaluation runs. Implemented and verified locally; not yet deployed | In transit only: search terms and country; the returned news articles and public posts (with handles and display names); AI prompts (news titles and excerpts of up to 500 characters; post text and platform) and the AI's answers. Nothing for enrichment (refused). Stores nothing (note below the table) | Helsinki, Finland: one instance on BeeSoft's server at Hetzner (P6), the server of Sentinel's staging and BeeSoft's EFMS UAT stack, behind the shared front door, where TLS ends; at `social-api.beesoft.com.ng`. BeeSoft staff with root access to that server can technically see data in transit. Production data transits Finland (D-06, R15) |
| P1 | Google: Gemini Developer API | AI analysis through the BeeSoft Social API, on BeeSoft's account: signal discovery, sentiment, emotion, content flags, narratives; every flow. Also BeeSoft's AI evaluation runs | Post text and platform; news titles and excerpts of up to 500 characters. Author handles: issue 1.0 said "never the author's handle", which was wrong until CL-45 (correction below the table). Evaluation runs: synthetic posts only | Google's global infrastructure: data "may be stored transiently or cached in any country in which Google or its agents maintain facilities"; no residency commitment; prompts and outputs kept 55 days for abuse monitoring |
| P2 | API Direct (apidirect.io; UK-based; legal entity not published) | X and Instagram post search through the BeeSoft Social API, on BeeSoft's account; every flow | Search terms (keywords, hashtags); BeeSoft's account details. It returns public posts | Not published. Sub-processors, some outside the UK: Supabase, Vercel, Upstash, Stripe, AWS SES, Mixpanel, FirstPromoter, OpenRouter (only for its optional sentiment add-on, which neither Sentinel nor the BeeSoft Social API uses), Google, jsDelivr |
| P3 | NewsData.io (a brand of Bytesview Analytics Private Limited, India) | News articles through the BeeSoft Social API, on BeeSoft's account; autonomous flows | Search terms, categories, country `ng`; BeeSoft's account details | Hosted on AWS, GCP and DigitalOcean; country not stated |
| P4 | Apify (Apify Technologies s.r.o., Prague, Czech Republic) | Enrichment through the BeeSoft Social API, on BeeSoft's account: author profiles and threads | Author handles, post URLs | Mainly the EU and the US, under EU standard contractual clauses. **Not called**: the BeeSoft Social API refuses enrichment for every client (switched off in the service and granted to no client key), on top of Sentinel's `ENRICHMENT_ENABLED` off (the default; since 22 November 2026 the flows' enrichment step and the signal page's "Enrich Signal" action, refused, with queued tasks doing nothing, are both under that switch: C-02, CL-06 and CL-20). No client key, for staging or production, can reach Apify until the DPIA approves enrichment |
| P5 | Resend (Plus Five Five, Inc., United States) | Alert emails, sent by Sentinel directly (not through the BeeSoft Social API): NITDA's own account in production, BeeSoft's on staging | Recipients' email addresses; alert metadata: severity, flag type, date, count, signal keyword or session name, alert ID. No post text, no author | United States: all account data, including email metadata, logs and API records |
| P6 | Hetzner Online | Staging hosting for BeeSoft (shared with BeeSoft's EFMS UAT stack), and the BeeSoft Social API's hosting (the same server; once deployed) | Everything on staging: test data, including public posts and articles collected by test flows, and test accounts. Production's requests to the BeeSoft Social API and its answers, in transit (not stored) | Helsinki, Finland |
| P7 | Let's Encrypt | TLS certificates: staging; the BeeSoft Social API's hostname `social-api.beesoft.com.ng` (shared front door; once deployed); production only with TLS mode `auto` (B-02) | The hostnames | Not applicable: no personal data |
| P8 | Docker Hub, the Debian and Alpine Linux package repositories, PyPI, npm, Google Fonts, GitHub Container Registry | Base images, packages and the console's fonts at build time: images are built on the server at each release (Sentinel's, and the BeeSoft Social API's once deployed). GitHub Container Registry: the image of the dynamic scanner (OWASP ZAP) for BeeSoft's security tests | Nothing from the platform: download requests only | Not applicable |
| P9 | DiceBear (avatar image service) | Avatar images on the Deep Trace preview, loaded by the viewer's browser whenever the page is opened | The viewer's IP address and browser details; the sample names in the image addresses | Not researched |
| P10 | BeeSoft's development tools that hold source code or project documents, among them GitHub, which hosts the back end's source repository (organisation `BeeSoft-Office`) and, since 2 December 2026, runs its continuous integration (GitHub Actions: checks and tests; no platform data, no secrets) | Development and delivery | Source code and documents; no production data | GitHub: United States |

**P0: no storage; metadata-only logs.** The BeeSoft Social API has no database, no cache and no file storage, and
logs no request or response content. Its logs hold metadata only (time, request ID, client ID, method, path, status,
durations, capability, upstream status, item counts, error code), rotated at 20 MB × 5 files. Sentinel's AI requests
carry its response schemas with the prompts.

**Correction: author handles sent to P1 (C-02, CL-45).** Issue 1.0 of this document (and of D-06, A-09, B-02, B-05
and other documents of the pack) said that the author's handle was never sent to P1. That was wrong. The social data
provider (P2) returned each post with an invented title of the form "@author on X" (or Instagram), which Sentinel stored at the start of the post text, so the
author's handle reached P1 inside the post text. Since 22 November 2026 the prompt has carried no separate author
field, but the title line remained in the text. Since CL-45 the BeeSoft Social API always removes that title, and
Sentinel drops such a leading line before any AI request, which also covers posts stored earlier. This is implemented
and verified locally: 0 of the 427 posts collected through the service in the end-to-end runs began with an author
line. Staging still runs the earlier release, with the earlier behaviour, until the integration release is deployed.

## 4.2 Terms, processor agreement, risk and alternatives

| # | Terms and processor agreement | Risk | Alternatives |
|:----|:--------------------------------------------------|:------------------------------------|:------------------------------------|
| P0 | The NITDA–BeeSoft processor agreement for the service: to be agreed by NITDA (Procurement and Legal) with BeeSoft before production. Expected content: the sub-processor list (P1 to P4), advance notice of changes (section 6), no storage, audit, deletion and return. The server is covered by BeeSoft's hosting contract (P6) | **High**: every flow depends on it (one instance; when it is unavailable, flows end with no data); production data in transit on a server shared with test systems (Sentinel's staging and BeeSoft's EFMS UAT), where BeeSoft staff with root access could see it (D-06, R15). Limited by: no storage, metadata-only logs, request bodies never in addresses or logs, separate client keys with their own capabilities and limits, a hardened container | An instance of the service in Nigeria (residency); or NITDA-held accounts with providers behind a service that implements the same interface (the service's published contract, version 1; the examples Sentinel is tested against are in Sentinel's source code, which is deposited under D-08) |
| P1 | Gemini API terms (effective 23 March 2026). On paid services prompts are not used to improve Google's products and are logged for a limited period under Google's "Data Processing Addendum for Products Where Google is a Data Processor". The free tier is unsuitable: Google may use the content, human reviewers may read it, and Google asks users not to submit personal information. BeeSoft, as account holder, is to confirm that its project is a paid (billing-enabled) project with Google's processor terms accepted. Model lifecycle: Google shut down `gemini-2.5-flash` on 1 December 2026; the default had moved to `gemini-3.5-flash-lite` on 22 November 2026, after evaluation (C-02, CL-09). Since CL-46 the platform names models only by the BeeSoft Social API's immutable aliases: `bsa-ai-1` is `gemini-3.5-flash-lite` (the default for every task and every client) and `bsa-ai-2` is `gemini-3.6-flash` (a candidate); B-05 holds the alias table | **High**: post text, which can hold sensitive data, processed abroad without a residency commitment; models withdrawn at short notice | Google Vertex AI (regional processing, but no African region); an AI model hosted on NITDA's infrastructure, evaluated with the same harness (D-06, M14); another provider behind the BeeSoft Social API, after advance notice (section 6) |
| P2 | Terms (October 2026): the customer is responsible for the platforms' terms; liability capped at 12 months' fees; English law. Privacy notice (November 2026): UK GDPR; successful query parameters and returned data not logged. The customer is BeeSoft, as account holder. Processor agreement: to be confirmed with API Direct by BeeSoft | **High**: exposure under X's and Meta's terms (B-04); data source not disclosed; one supplier for both platforms | Official platform APIs (B-04) |
| P3 | Terms: licence for internal business use; Indian law. BeeSoft is the licensee, on its account, and is responsible for the attribution its plan requires. The console's dashboard shows "News: BeeSoft Social API" (C-02, CL-47, which supersedes CL-27's "Powered by NewsData.io API"; implemented, not yet deployed); BeeSoft is to confirm that its plan permits this wording. PDF reports that list news articles carry no attribution (A-05, F-07). The free plan is "for testing & personal projects" with data delayed 12 hours: the service needs a paid plan (Basic $199.99, Professional $349.99, Corporate $1,299.99 a month), which serves staging and production together. Processor agreement: to be confirmed with NewsData.io by BeeSoft, as account holder | Low: little personal data. Licence conditions to meet | Another news API behind the BeeSoft Social API, after advance notice (section 6) |
| P4 | Terms (9 July 2026): the customer is solely responsible for the legality of its data; Apify's processor agreement applies to personal data in customer data; Czech law. The customer is BeeSoft, as account holder. The actor used for X threads (`apidojo/twitter-scraper`), which the BeeSoft Social API would still use, has been withdrawn (C-02, CL-14) | **High if enabled** (profiling of individuals); none while refused | Keep unused; any use only after a DPIA update (D-06, section 3.9) and advance notice (section 6) |
| P5 | Privacy policy (27 August 2026): data transferred to and processed in the United States; the policy does not mention a processor agreement, which NITDA, as account holder in production, is to confirm with Resend. Plans: free 100 emails a day; Pro from $20 a month; API limit 10 requests a second | Low to medium: staff email addresses and signal keywords in the United States | A mail relay run by NITDA in Nigeria (a small configuration change; D-06, M14) |
| P6 | BeeSoft's hosting contract; processor terms: to be confirmed by BeeSoft with Hetzner | Medium: real public posts collected by test flows are stored in Finland. Limited by test-only use, a proposed 30-day retention and deletion at handover (A-09, D-06). Production's requests to the BeeSoft Social API and its answers also pass through this server, in transit only (P0; D-06, R15) | A staging server in Nigeria; for the BeeSoft Social API, an instance in Nigeria (P0) |
| P7 | Let's Encrypt subscriber agreement; no personal data. The edge requests certificates from Let's Encrypt only (`cert_issuer acme` in `deploy/edge/edge-auto.caddyfile`) | Low | TLS modes `files`, `internal` or `off` (B-02) |
| P8 | Each registry's terms | Medium: supply-chain tampering. Controlled by pinned versions, a frozen lock, an SBOM per release and dependency and image scans (C-03, C-04) | Internal mirrors run by NITDA |
| P9 | Not reviewed | Low | Avatars drawn by the console itself, or none: part of the change BeeSoft recommends for the Deep Trace preview, which is kept as it is until BeeSoft and the Product Owner decide (C-01, KD-01 and decision 4; A-05, F-02) |
| P10 | GitHub: GitHub's customer terms | Confidentiality of source code and documents | NITDA's repository (D-08) |

# 5. Personal data shared, by provider

| Provider | Personal data it receives |
|:--------------------------|:------------------------------------------------------------------------------------|
| BeeSoft Social API (P0) | In transit only, nothing stored: everything P1 to P4 receive and return (search terms; post text; news excerpts naming people; returned posts with handles and display names). BeeSoft staff with root access to its server can technically see it |
| Google (P1), through the BeeSoft Social API | Post text, which can name or describe people and reveal opinions; news excerpts naming people. Until CL-45, also the author's handle inside the post text (section 4.1) |
| API Direct (P2), through the BeeSoft Social API | Search terms, personal only when a term names a person. It is also the source of the posts Sentinel receives |
| NewsData.io (P3), through the BeeSoft Social API | Search terms; the source of the articles |
| Apify (P4), through the BeeSoft Social API | Author handles and post URLs, only if enrichment is ever approved (refused today) |
| Resend (P5) | Staff email addresses |
| Hetzner (P6) | Everything on staging (test data); production's requests to the BeeSoft Social API and its answers, in transit |
| DiceBear (P9) | The IP address of anyone who opens the Deep Trace preview, as long as the page keeps its external avatars |
| Others (P7, P8, P10) | None from the platform |

# 6. Keeping the list current

1. **Before any change, written notice.** BeeSoft notifies the Desk Officer in writing before it:
   - engages a sub-contractor, or a new provider that handles NITDA's data or the platform's code;
   - changes a provider, a provider's region or plan where data handling differs, or the data a provider receives;
   - switches on enrichment (Apify) or any new data source;
   - changes the AI model in production (re-evaluated first; B-05);
   - changes the provider behind a capability of the BeeSoft Social API (news, social data, AI, enrichment), the model
     behind a client's default alias (a change of alias is a change of model: evaluated, notified and logged in C-02),
     or where the service runs.
2. **Routing.** The Desk Officer files the notice and routes new entries to ITSA&G; ITD may re-assess (checklist
   section 1, rule 6). The change is recorded in the change log (C-02).
3. **Data protection.** Where personal data or its location changes, A-09, B-02 and the DPIA (D-06) are updated and
   the DPO decides before the change goes live.
4. **Changes made by providers.** Withdrawals, shutdowns and changes of terms are handled the same way as soon as
   BeeSoft learns of them. Examples: Google shut down `gemini-2.5-flash` on 1 December 2026, after the platform's
   default had moved to another model on 22 November 2026 (C-02, CL-09); Apify withdrew an actor the code used (C-02,
   CL-14). As account holder for P1 to P4, BeeSoft deals with such changes in the BeeSoft Social API, with notice as in
   item 1.
5. **Review.** BeeSoft reviews this list at every release and at least every quarter, and reissues it with a new
   version number when anything changes.
6. **This issue.** The move to the BeeSoft Social API (C-02, CL-42 to CL-50) is notified with notice N-01 of
   2 December 2026, before implementation on staging. Production follows NITDA's decisions (section 9).

# 7. Incident notification

- BeeSoft notifies NITDA (the Desk Officer) **within 24 hours** of becoming aware of a security or supply-chain
  incident affecting the solution, including one at a provider in this list that BeeSoft learns of.
- Incidents at the BeeSoft Social API (P0) or at its sub-processors (P1 to P4) are notified by BeeSoft in the same way,
  within 24 hours of becoming aware of them: BeeSoft operates the service and holds the accounts.
- The notice says what happened and when, which systems, data and providers are affected, what has been done and who
  to contact. Updates follow as facts emerge.
- NITDA, as controller, decides on notification to the NDPC. Under NDPA s.40 the controller notifies the NDPC within
  72 hours of becoming aware of a personal-data breach likely to risk individuals' rights, and informs data subjects
  immediately if the risk is high. Processors notify the controller. D-12 holds the incident procedure.
- Contacts: BeeSoft: Ahmad Abbati Bako, Project Manager, +2347031015096, ahmadabbati@beesoft.com.ng. NITDA: Dr. Adamu
  Sani, Desk Officer, ITD.

# 8. Declaration

BeeSoft declares that, to the best of its knowledge on 2 December 2026, this document lists every sub-contractor and
fourth-party provider on which Project Sentinel and its delivery depend.

| | Name | Signature | Date |
|:----------------------------------|:---------------------------|:------------|:--------|
| For BeeSoft (Project Manager) | Ahmad Abbati Bako | | |
| Received for NITDA (Desk Officer) | Dr. Adamu Sani | | |

# 9. Inputs needed

- NITDA (Procurement and Legal), with BeeSoft: the NITDA–BeeSoft processor agreement for the BeeSoft Social API (P0):
  sub-processor list, advance notice, no storage, audit, deletion and return.
- NITDA (Desk Officer): acknowledgement of notice N-01 of 2 December 2026 (section 6).
- NITDA (DPO): decision on production data in transit through Finland at the BeeSoft Social API (D-06, R15), or an
  instance in Nigeria.
- BeeSoft, as account holder: confirmation that its Gemini project is a paid (billing-enabled) project with Google's
  processor terms accepted (P1); the processor terms with API Direct (P2) and NewsData.io (P3); and that its news plan
  permits the attribution "News: BeeSoft Social API" (P3).
- NITDA (account holder in production), with BeeSoft: the processor agreement with Resend (P5).
