---
ref: C-08
title: Sub-contractor and Fourth-Party Provider Disclosure
item: "Disclosure of sub-contractors and fourth-party providers (including cloud and AI service providers)"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# 1. Purpose and scope

This document discloses every sub-contractor and fourth-party provider that Project Sentinel or its delivery depends
on: cloud, AI, data and other service providers. For each it states the service, the data shared, where the data is
processed, the status of the terms and processor agreement, the risk and the alternatives. It also sets the rule for
keeping the list current and the commitment to notify incidents within 24 hours.

The list is as of 22 November 2026. It covers production as designed (NITDA's infrastructure), staging (BeeSoft's) and
the build and development tools.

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

**Who holds the accounts.** In production, NITDA holds its own accounts with Google (Gemini), API Direct, NewsData.io
and Resend (and Apify only if the DPIA ever approves enrichment): each provider contracts with NITDA, and BeeSoft only
places NITDA's keys on the server. On staging, BeeSoft's own accounts are used. Staging never uses NITDA's keys, and
production never uses BeeSoft's.

# 3. Sub-contractors

| Name | Role in the contract | Access to NITDA data | Location | Status |
|:-------------------|:--------------------------|:--------------------------|:------------------|:------------------------------|
| None declared | — | — | — | — |

BeeSoft will not engage a sub-contractor without notifying the Desk Officer in writing first (section 6).

# 4. Fourth-party providers

## 4.1 Service, data and location

| # | Provider | Service; when used | Data shared | Where the data is processed (as published) |
|:----|:------------------------------|:------------------------------------|:------------------------------------|:------------------------------------|
| P1 | Google: Gemini Developer API | AI analysis: signal discovery, sentiment, emotion, content flags, narratives; every flow. Also BeeSoft's AI evaluation runs | Post text and platform, never the author's handle; news titles and excerpts of up to 500 characters. Evaluation runs: synthetic posts only | Google's global infrastructure: data "may be stored transiently or cached in any country in which Google or its agents maintain facilities"; no residency commitment; prompts and outputs kept 55 days for abuse monitoring |
| P2 | API Direct (apidirect.io; UK-based; legal entity not published) | X and Instagram post search; every flow | Search terms (keywords, hashtags); account details. It returns public posts | Not published. Sub-processors, some outside the UK: Supabase, Vercel, Upstash, Stripe, AWS SES, Mixpanel, FirstPromoter, OpenRouter (only for its optional sentiment add-on, which Sentinel does not use), Google, jsDelivr |
| P3 | NewsData.io (a brand of Bytesview Analytics Private Limited, India) | News articles; autonomous flows | Search terms, categories, country `ng`; account details | Hosted on AWS, GCP and DigitalOcean; country not stated |
| P4 | Apify (Apify Technologies s.r.o., Prague, Czech Republic) | Enrichment: author profiles and threads | Author handles, post URLs | Mainly the EU and the US, under EU standard contractual clauses. **Not called while `ENRICHMENT_ENABLED` is off** (the default): since 22 November 2026 the flows' enrichment step and the signal page's "Enrich Signal" action (refused; queued tasks do nothing) are both under that switch (C-02, CL-06 and CL-20). Production is also to hold no Apify key until the DPIA approves enrichment |
| P5 | Resend (Plus Five Five, Inc., United States) | Alert emails | Recipients' email addresses; alert metadata: severity, flag type, date, count, signal keyword or session name, alert ID. No post text, no author | United States: all account data, including email metadata, logs and API records |
| P6 | Hetzner Online | Staging hosting for BeeSoft (shared with BeeSoft's EFMS UAT stack) | Everything on staging: test data, including public posts and articles collected by test flows, and test accounts | Helsinki, Finland |
| P7 | Let's Encrypt | TLS certificates: staging; production only with TLS mode `auto` (B-02) | The hostname | Not applicable: no personal data |
| P8 | Docker Hub, the Debian and Alpine Linux package repositories, PyPI, npm, Google Fonts, GitHub Container Registry | Base images, packages and the console's fonts at build time: images are built on the server at each release. GitHub Container Registry: the image of the dynamic scanner (OWASP ZAP) for BeeSoft's security tests | Nothing from the platform: download requests only | Not applicable |
| P9 | DiceBear (avatar image service) | Avatar images on the Deep Trace preview, loaded by the viewer's browser whenever the page is opened | The viewer's IP address and browser details; the sample names in the image addresses | Not researched |
| P10 | BeeSoft's development tools that hold source code or project documents, among them GitHub, which hosts the back end's source repository (organisation `BeeSoft-Office`) | Development and delivery | Source code and documents; no production data | GitHub: United States |

## 4.2 Terms, processor agreement, risk and alternatives

| # | Terms and processor agreement | Risk | Alternatives |
|:----|:--------------------------------------------------|:------------------------------------|:------------------------------------|
| P1 | Gemini API terms (effective 23 March 2026). On paid services prompts are not used to improve Google's products and are logged for a limited period under Google's "Data Processing Addendum for Products Where Google is a Data Processor". The free tier is unsuitable: Google may use the content, human reviewers may read it, and Google asks users not to submit personal information. NITDA, as account holder, is to confirm that its production project is a paid (billing-enabled) project with Google's processor terms accepted. Model lifecycle: `gemini-2.5-flash` shuts down on 1 December 2026; the default moved to `gemini-3.5-flash-lite` on 22 November 2026, after evaluation | **High**: post text, which can hold sensitive data, processed abroad without a residency commitment; models withdrawn at short notice | Google Vertex AI (regional processing, but no African region); an AI model hosted on NITDA's infrastructure, evaluated with the same harness (D-06, M14); another provider through the AI provider interface |
| P2 | Terms (October 2026): the customer is responsible for the platforms' terms; liability capped at 12 months' fees; English law. Privacy notice (November 2026): UK GDPR; successful query parameters and returned data not logged. Processor agreement: to be confirmed with API Direct by NITDA, as account holder | **High**: exposure under X's and Meta's terms (B-04); data source not disclosed; one supplier for both platforms | Official platform APIs (B-04) |
| P3 | Terms: licence for internal business use; the attribution "Powered by NewsData.io API" is required (shown on the console's dashboard since 22 November 2026, C-02 CL-27; not yet in PDF reports that list news articles: A-05, F-07); Indian law. The free plan is "for testing & personal projects" with data delayed 12 hours: production needs a paid plan (Basic $199.99, Professional $349.99, Corporate $1,299.99 a month). Processor agreement: to be confirmed with NewsData.io by NITDA, as account holder | Low: little personal data. Licence conditions to meet | Another news API through the news provider interface |
| P4 | Terms (9 July 2026): the customer is solely responsible for the legality of its data; Apify's processor agreement applies to personal data in customer data; Czech law. The actor used for X threads (`apidojo/twitter-scraper`) has been withdrawn | **High if enabled** (profiling of individuals); none while unused | Keep unused; any use only after a DPIA update (D-06, section 3.9) |
| P5 | Privacy policy (27 August 2026): data transferred to and processed in the United States; the policy does not mention a processor agreement, which NITDA, as account holder, is to confirm with Resend. Plans: free 100 emails a day; Pro from $20 a month; API limit 10 requests a second | Low to medium: staff email addresses and signal keywords in the United States | A mail relay run by NITDA in Nigeria (a small configuration change; D-06, M14) |
| P6 | BeeSoft's hosting contract; processor terms: to be confirmed by BeeSoft with Hetzner | Medium: real public posts collected by test flows are stored in Finland. Limited by test-only use, a proposed 30-day retention and deletion at handover (A-09, D-06) | A staging server in Nigeria |
| P7 | Let's Encrypt subscriber agreement; no personal data. The edge requests certificates from Let's Encrypt only (`cert_issuer acme` in `deploy/edge/edge-auto.caddyfile`) | Low | TLS modes `files`, `internal` or `off` (B-02) |
| P8 | Each registry's terms | Medium: supply-chain tampering. Controlled by pinned versions, a frozen lock, an SBOM per release and dependency and image scans (C-03, C-04) | Internal mirrors run by NITDA |
| P9 | Not reviewed | Low | Avatars drawn by the console itself, or none: part of the change BeeSoft recommends for the Deep Trace preview, which is kept as it is until BeeSoft and the Product Owner decide (C-01, KD-01 and decision 4; A-05, F-02) |
| P10 | GitHub: GitHub's customer terms | Confidentiality of source code and documents | NITDA's repository (D-08) |

# 5. Personal data shared, by provider

| Provider | Personal data it receives |
|:--------------------------|:------------------------------------------------------------------------------------|
| Google (P1) | Post text, which can name or describe people and reveal opinions; news excerpts naming people |
| API Direct (P2) | Search terms, personal only when a term names a person. It is also the source of the posts Sentinel receives |
| NewsData.io (P3) | Search terms; the source of the articles |
| Apify (P4) | Author handles and post URLs, only if enrichment is ever approved |
| Resend (P5) | Staff email addresses |
| Hetzner (P6) | Everything on staging (test data) |
| DiceBear (P9) | The IP address of anyone who opens the Deep Trace preview, as long as the page keeps its external avatars |
| Others (P7, P8, P10) | None from the platform |

# 6. Keeping the list current

1. **Before any change, written notice.** BeeSoft notifies the Desk Officer in writing before it:
   - engages a sub-contractor, or a new provider that handles NITDA's data or the platform's code;
   - changes a provider, a provider's region or plan where data handling differs, or the data a provider receives;
   - switches on enrichment (Apify) or any new data source;
   - changes the AI model in production (re-evaluated first; B-05).
2. **Routing.** The Desk Officer files the notice and routes new entries to ITSA&G; ITD may re-assess (checklist
   section 1, rule 6). The change is recorded in the change log (C-02).
3. **Data protection.** Where personal data or its location changes, A-09, B-02 and the DPIA (D-06) are updated and
   the DPO decides before the change goes live.
4. **Changes made by providers.** Withdrawals, shutdowns and changes of terms are handled the same way as soon as
   BeeSoft learns of them. Examples: Google's shutdown of `gemini-2.5-flash` on 1 December 2026; Apify's withdrawal of an
   actor the code used.
5. **Review.** BeeSoft reviews this list at every release and at least every quarter, and reissues it with a new
   version number when anything changes.

# 7. Incident notification

- BeeSoft notifies NITDA (the Desk Officer) **within 24 hours** of becoming aware of a security or supply-chain
  incident affecting the solution, including one at a provider in this list that BeeSoft learns of.
- The notice says what happened and when, which systems, data and providers are affected, what has been done and who
  to contact. Updates follow as facts emerge.
- NITDA, as controller, decides on notification to the NDPC. Under NDPA s.40 the controller notifies the NDPC within
  72 hours of becoming aware of a personal-data breach likely to risk individuals' rights, and informs data subjects
  immediately if the risk is high. Processors notify the controller. D-12 holds the incident procedure.
- Contacts: BeeSoft: Ahmad Abbati Bako, Project Manager, +2347031015096, ahmadabbati@beesoft.com.ng. NITDA: Dr. Adamu
  Sani, Desk Officer, ITD.

# 8. Declaration

BeeSoft declares that, to the best of its knowledge on 22 November 2026, this document lists every sub-contractor and
fourth-party provider on which Project Sentinel and its delivery depend.

| | Name | Signature | Date |
|:----------------------------------|:---------------------------|:------------|:--------|
| For BeeSoft (Project Manager) | Ahmad Abbati Bako | | |
| Received for NITDA (Desk Officer) | Dr. Adamu Sani | | |

# 9. Inputs needed from NITDA

- NITDA (account holder), with BeeSoft: confirmation that NITDA's production Gemini project is a paid
  (billing-enabled) project with Google's processor terms accepted (P1).
- NITDA (account holder), with BeeSoft: the processor agreements with API Direct (P2), NewsData.io (P3) and Resend
  (P5).
