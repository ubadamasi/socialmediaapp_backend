---
ref: A-06
title: Itemised Bill of Quantities and Assumptions
item: Itemised BOQ and assumptions
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: "Confidential: commercial"
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "One section for the data and AI services through the BeeSoft Social API (social search pages, news plan, AI tokens by model alias, enrichment 0), now BeeSoft's costs recovered from NITDA at the providers' list prices plus BeeSoft's service fee, billed monthly with a usage statement per client key; news plan shared by staging and production; official platform access in section 6; who pays updated (CL-44); news use per flow updated (U10); providers referred to by C-08 ID and models by alias; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document gives the itemised bill of quantities (BOQ) behind the contract price, with the recurring fees and the
assumptions behind them (checklist A-06). The Desk Officer reconciles it with the NITDA-side BOQ the Product Owner
holds, and with the contract.

- BeeSoft's own commercial figures, in naira (NGN), are not stated in this issue. BeeSoft's service fee for the data and
  AI services (line B8) is not yet set (section 15).
- The data and AI services (news, social data and AI analysis) come through the BeeSoft Social API, BeeSoft's own
  service, on BeeSoft's accounts with the providers behind it (C-02 CL-44). Their unit costs are those providers' list
  prices (C-08, P1 to P3), read on 22 November 2026 and passed through, with the source of each. They are list prices
  in US dollars (USD), not quotations, and providers change them.
- Usage-based fees depend on how the platform is used. Section 11 states the usage assumptions; sections 12 and 13 show
  the arithmetic, so that the figures can be recomputed when the assumptions change.

| Element named in checklist item A-06 | Answered in |
|---|---|
| Development | 4 (A) |
| Platform API and data fees | 5 (B), 6 (C) |
| Hosting | 7 (D) |
| Licences | 8 (E) |
| Security | 9 (F) |
| Support | 10 (G) |
| AI service fees (recurring) | 5 (B), 12 |
| Recurring fees | 5 to 7, 13 |
| Assumptions | 2, 11, 12 |
| Cost breakdown behind the contract price | 3, 14 |

Table: Checklist item A-06 and where this document answers it

# 2. Basis and conventions

| Item | Convention |
|---|---|
| Currencies | USD for the providers' list prices, as published. NGN for BeeSoft's lines. |
| Exchange rate | NITDA provides the rate (NGN per US$1), with its source and date. Used only to show USD lines in NGN for the totals. |
| Taxes | NITDA confirms the VAT treatment and rate and the withholding tax treatment. Provider prices exclude taxes unless the provider states otherwise. |
| Price date | Provider prices as read on 22 November 2026. |
| Month | 30 days, for usage arithmetic. |
| Who pays | BeeSoft's lines are in the contract price. The data and AI services (section 5) are BeeSoft's costs: the providers behind the BeeSoft Social API are BeeSoft's sub-processors, on BeeSoft's accounts, and NITDA holds no account with them (C-02 CL-44). BeeSoft recovers production's use from NITDA at the providers' list prices plus BeeSoft's service fee, billed monthly with a usage statement per client key. The use made by staging and development, including staging's share of the news plan, is in the contract price. Email in production is NITDA's own account (line D4). Official platform access (section 6), once B-04 settles the routes, is NITDA's. Production hosting is NITDA's. |
| Line identifiers | Kept from issue 1.0, so that references in other documents stay valid: the data lines B1, B2 and B7 and the AI lines C1 to C3 are now in section 5, with the new line B8 (BeeSoft's service fee); the official platform lines B3 to B6 are in section 6. |
| Accuracy | Usage-based estimates are planning figures, about plus or minus 30%. They are recalibrated from BeeSoft's usage statement for the production client key after the first month of operation. |

Table: Basis and conventions

# 3. Summary

| Section | Content | Type | Payer | Amount |
|---|---|---|---|---|
| A | Development and delivery | One-off | BeeSoft (contract price) | — |
| B | Data and AI services through the BeeSoft Social API: social search pages, news plan, AI tokens, enrichment (none) | Recurring | NITDA for production's use, billed monthly by BeeSoft (BeeSoft's costs on its provider accounts, recovered from NITDA) | US$282.07 a month at list prices (base scenario), up to US$319.00 (upper case). With the B-05 option of a different model alias for sentiment: US$371.20 (base, including a US$2.00 evaluation allowance). Plus BeeSoft's service fee (line B8). |
| C | Official platform access, outside the BeeSoft Social API | Recurring | NITDA | Official platform API fees, once B-04 settles the routes |
| D | Hosting, environments and email | Recurring | NITDA (production); BeeSoft (staging, in the contract price) | Production: NITDA-provided. Email: US$0 to US$20 a month. |
| E | Software licences | None as built | n/a | US$0, subject to the licence review in C-04 |
| F | Security and assurance | One-off and yearly | Contractor or NITDA, as NITDA decides, for the VAPT; BeeSoft for its audit | — |
| G | Support (hypercare, warranty, post-warranty) | One-off and yearly | BeeSoft (contract price or support agreement) | — |
| H | Contingency | One-off | BeeSoft | — |

Table: BOQ summary

The figures for the data and AI services are the providers' list prices, before BeeSoft's service fee, for the base
usage scenario (section 11). Section 13 gives the low and high scenarios, and section 13.1 the cost at the B-06
planning volume of 100,000 posts a day (US$2,373.44 a month with every post analysed).

# 4. A. Development and delivery (BeeSoft; one-off)

| Line | Work package | Checklist items |
|---|---|---|
| A1 | Inception, requirements and plans | A-01 to A-09, B-06, B-08 |
| A2 | Design, security design and AI governance; ATSC mapping | B-01 to B-05, B-07 |
| A3 | Facebook connector, on the route B-04 confirms | B-04 |
| A4 | YouTube connector (YouTube Data API v3) | B-04 |
| A5 | X and Instagram on an approved route, if B-04 requires a change from the current third-party route | B-04 |
| A6 | TikTok connector, on the route B-04 confirms | B-04 |
| A7 | Deep Trace (author-network analysis, Phase II): back end enabled only after DPIA approval and a permitted source | A-09, D-06 |
| A8 | AI model lifecycle, evaluation and fairness work | B-05, C-05 |
| A9 | Security and data-protection controls (two-step sign-in, audit trail, retention, erasure, encrypted backups, SBOMs; implemented 22 November 2026) | B-03, D-05 |
| A10 | Testing: functional, integration, performance and load; UAT support | C-05, C-06, D-03, D-04 |
| A11 | Installation on NITDA's infrastructure; deployment kit; runbooks; operational readiness | D-07, D-12, E-01 |
| A12 | Manuals, training and knowledge transfer | C-07, D-10, D-11 |
| A13 | Project management and DSGF documentation | C-01, C-02, C-08, D-01 |

Table: Development and delivery

# 5. B. Data and AI services through the BeeSoft Social API (recurring; USD)

The platform obtains news, social data and AI analysis from one BeeSoft service, the BeeSoft Social API (C-02 CL-42;
implemented and verified locally, not yet deployed: staging still runs the earlier release). The providers behind it
are BeeSoft's sub-processors, on BeeSoft's accounts (C-08, P1 to P4). Their fees are therefore BeeSoft's costs, which
BeeSoft recovers from NITDA for production's use, on this basis:

- **Unit costs**: the providers' list prices (C-08, P1 to P3), passed through, plus BeeSoft's service fee (line B8).
- **Billing**: monthly, with a usage statement per client key. Each environment calls the service with its own client
  key (`sentinel-staging`, `sentinel-production`), so production's use is counted apart from staging's and
  development's, which stay in the contract price.
- **News plan** (line B2): one plan, shared by staging and production. Staging's share is in the contract price;
  production is billed its share of the plan's monthly price, in proportion to the plan's use made with its client key
  in the month. The totals in this document count the whole plan, the most production can be billed.

| Line | Service through the BeeSoft Social API | Unit cost: list price passed through (read 22 November 2026) | Base quantity a month (production) | Indicative cost a month | Source of the price |
|---|---|---|---|---|---|
| B1 | Social search pages: X and Instagram post search (social data provider, C-08 P2) | US$0.006 per page on each platform; only answered requests count | 6,600 pages | US$39.60 | The provider's published price list (C-08 P2) |
| B2 | News plan: news articles (news provider, C-08 P3), shared by staging and production | US$199.99 a month for 20,000 credits; yearly billing saves 20% (US$1,919.90 a year, US$159.99 a month) | 120 credits | Up to US$199.99 (production's share of the plan) | The provider's published price list (C-08 P3) |
| C1 | AI tokens at model alias `bsa-ai-1` (AI provider, C-08 P1, paid tier): signal discovery, sentiment and narrative; `bsa-ai-1` is the default for every task | Input US$0.30 and output US$2.50 per 1 million tokens (output includes "thinking" tokens) | 15.16 million input and 14.77 million output tokens | US$41.48 (base); US$78.41 (upper case) | The provider's published price list (C-08 P1); section 12 |
| C2 | AI evaluation runs at `bsa-ai-1` (A-08: monthly, and before any model change) | Same prices; about US$0.21 a run | 2 runs | US$1.00 (allowance) | Section 12 |
| B7 | Enrichment: author profiles and threads (enrichment provider, C-08 P4) | Not offered: the BeeSoft Social API refuses enrichment for every client key, and enrichment is off in the platform | 0 | US$0 | — |
| B8 | BeeSoft's service fee for providing the data and AI services to production | [service fee] | Monthly | Not yet set (section 15) | BeeSoft |
| | Subtotal B at list prices (B1 + B2 + C1 + C2), before line B8 | | | US$282.07 (upper case US$319.00) | |
| C3 | Option under B-05, not in the subtotal: alias `bsa-ai-2` for sentiment only (per-task setting `SENTINEL_AI_SENTIMENT_MODEL`), the other tasks staying on `bsa-ai-1` | `bsa-ai-2`: input US$1.50 and output US$7.50 per 1 million tokens, as recorded in the evaluation of 22 November 2026 (to be confirmed on the provider's price list before any change) | Sentiment: 13.44 million input and 14.40 million output tokens | US$129.61 in place of C1's US$41.48 (base); US$238.54 (upper case) | Section 12, step 5 |

Table: Data and AI services through the BeeSoft Social API

Notes:

- **B1.** The social-listening step asks the BeeSoft Social API for one page per search term per platform, and the
  service makes one request to the social data provider for it. The provider does not publish how many posts a page
  holds; section 11 assumes 20. The provider's terms make its customer, BeeSoft as account holder, responsible for
  complying with the platforms' terms, and do not state the source of its data (C-08 P2; B-04).
- **B2.** The news provider's free plan is meant for testing and personal projects and its data is delayed by 12 hours,
  so it does not suit production. Production's base use (120 credits a month) is far below the plan's allowance:
  the plan is needed for timeliness and licence, not volume. BeeSoft holds the news licence and is responsible for the
  attribution its plan requires; the console's dashboard shows "News: BeeSoft Social API" (C-02 CL-47; BeeSoft to
  confirm that its plan permits this wording).
- **C1 to C3.** The AI provider's paid tier is required: on its unpaid tier, content is used to improve the provider's
  products, human reviewers may read it, and users must not submit personal information; on the paid tier, prompts and
  responses are not used to improve the provider's products (C-08 P1). BeeSoft holds the account and confirms its tier
  (C-08). The AI provider makes no data-residency commitment, so the transfer basis is a NITDA decision (A-09, D-06).
  The provider's batch mode (half price) is not used: the platform calls the model synchronously.
- **Model choice.** The platform names a model only by the BeeSoft Social API's alias: `SENTINEL_AI_MODEL`, and for
  each task `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL` and `SENTINEL_AI_NARRATIVE_MODEL`. They are
  empty by default, so the production client's default alias in the service applies (`bsa-ai-1`). Aliases are
  immutable: a new model gets a new alias, and B-05 maps each alias to its model. Line C3 prices the option B-05 keeps
  open: in the evaluation of 22 November 2026, the model behind `bsa-ai-2` gave the best fairness results but returned
  unusable hashtags for signal discovery and costs five times as much. A change of alias is a model change and follows
  A-08 section 7.3 (evaluation first).
- **B7.** Enrichment is off platform-wide until the DPO approves profiling in the DPIA, and the BeeSoft Social API
  refuses it for every client key. One of the enrichment provider's tools the service would use, for X threads, no
  longer exists (C-08 P4). X's terms prohibit scraping without X's consent and Meta's prohibit automated collection
  without permission, so any enrichment source must first be cleared in B-04.
- **B8.** BeeSoft's commercial lead sets the service fee (section 15). It is charged on production's use only.

# 6. C. Official platform access, outside the BeeSoft Social API (recurring; USD)

These lines price the official routes B-04 assesses. None is in use, and each needs the platform's written
confirmation first (B-04). They keep their issue 1.0 identifiers.

| Line | Service | Published price (read 22 November 2026) | Base quantity a month | Indicative cost a month | Source |
|---|---|---|---|---|---|
| B3 | X API (official) | Pay-per-use: US$0.005 per post read, capped at 3,000,000 post reads a month. Enterprise: price on quotation only. | See note | — | docs.x.com pricing pages; developer agreement |
| B4 | Meta: Facebook and Instagram official access | No price in the sources read. Instagram Graph API hashtag search: 30 unique hashtags per 7 days per account, after App Review. Meta Content Library: academic and not-for-profit researchers only. | To be set in B-04 | — | developers.facebook.com; transparency.meta.com |
| B5 | YouTube Data API v3 | Quota, not price: 100 search calls a day (1 unit each) plus 10,000 units a day for other endpoints; more by application. The sources read give quotas, not prices. | See note | — | developers.google.com/youtube/v3 (pages updated 12 November 2026) |
| B6 | TikTok Research API | Not available: commercial entities are not eligible and Nigeria is not on the eligible list | n/a | n/a | developers.tiktok.com/products/research-api |

Table: Official platform access

Notes:

- **B3.** For scale only: at the base volume, about 66,000 X posts a month, pay-per-use would cost about US$330 a month.
  X's developer agreement requires an Enterprise plan to make X content available to a government end user, so that
  tier does not fit NITDA's use. X does not publish Enterprise prices; one secondary source estimates about US$42,000
  or more a month. That estimate is not confirmed by X and must not be used as a price.
- **B5.** If every search term were also searched on YouTube, the base scenario would need 3,300 searches a month (110
  a day), above the default 100 a day. NITDA would need a quota extension, or fewer terms searched on YouTube.

# 7. D. Hosting, environments and email

| Line | Item | Payer | Cost | Notes |
|---|---|---|---|---|
| D1 | Production: Linux VM(s) with Docker, storage, network, DNS, TLS and backup storage on NITDA's infrastructure in Nigeria | NITDA | NITDA-provided; no Contractor charge | Sizing in B-02 (Hosting Options and Data-Residency Record) |
| D2 | Staging for the contract period: BeeSoft's server (Hetzner Cloud, Finland), development testing and demonstration only | BeeSoft | — | Holds no NITDA live data. The BeeSoft Social API is to run on the same server (section 5; not yet deployed); production's requests will pass through it in transit and are not stored |
| D3 | TLS certificates | n/a | US$0 | Let's Encrypt, or NITDA's own certificates |
| D4 | Alert email: Resend, or NITDA's own mail relay | NITDA's account | Resend Free: US$0 (3,000 emails a month, 100 a day). Resend Pro: US$20 a month (50,000 a month). NITDA relay: no Resend fee. | Resend stores all account data, including email metadata, in the United States. Using NITDA's relay needs a small settings change (planned if chosen). |
| | Subtotal D (recurring, provider) | | US$0 to US$20 a month; the totals below use US$20 | |

Table: Hosting, environments and email

Resend prices: resend.com/pricing, read 22 November 2026. The free plan suits up to 100 alert emails a day.

# 8. E. Software licences

| Line | Item | Cost | Notes |
|---|---|---|---|
| E1 | Open-source components of the platform (Python, Django, Django REST framework, Django-Q2, gunicorn, PostgreSQL, Node, Next.js, React, Caddy, and their libraries) | US$0 | Each component's licence is listed in the SBOM; the licence review is part of C-04 |
| E2 | Commercial software licences | US$0 | None required as built, subject to the C-04 licence review |
| E3 | Security and test tooling (Bandit, Semgrep, pip-audit, npm audit, Grype, Syft, Gitleaks, OWASP ZAP, k6) | US$0 | Open-source tools; no licence fee |

Table: Software licences

# 9. F. Security and assurance

| Line | Item | Payer | Cost |
|---|---|---|---|
| F1 | Month 5 security audit on the release candidate: code-review record, SAST, DAST, dependency, image and secrets scans, record of fixes (C-03) | BeeSoft | — |
| F2 | Independent VAPT by a NITDA-licensed testing organisation (LSTO), including the re-test (D-02), and certification if the National Software Testing Guideline is in force by then | Contractor or NITDA, as NITDA decides (A-01 clause AD-5.1) | — |
| F3 | Yearly VAPT re-test and SBOM refresh after go-live (E-05) | Contractor or NITDA, as NITDA decides | — |
| F4 | DPIA inputs and support to the DPO (D-06) | BeeSoft | Included in A1 |
| F5 | NDPC fees, for information only (NITDA as controller; not in the contract price, and only if not already covered by NITDA's existing registration) | NITDA | Registration as a data controller of major importance: ₦100,000 (extra-high level, which lists government ministries, departments and agencies) or ₦250,000 (ultra-high level). Yearly compliance audit return: ₦100,000 to ₦250,000 (extra-high) or ₦500,000 to ₦1,000,000 (ultra-high). Source: NDPC GAID 2025, Schedules 7 and 10. |

Table: Security and assurance

# 10. G. Support

| Line | Item | Cost |
|---|---|---|
| G1 | Hypercare after go-live, for the period in E-03 (Hypercare Plan) | Priced separately, or included in the contract price |
| G2 | Warranty: 12 months (proposed) from go-live, defects fixed at no charge (A-08) | Included in the contract price, or priced separately |
| G3 | Post-warranty support and maintenance under the support agreement (A-08) | — |
| G4 | Training and knowledge transfer | Included in A12 |

Table: Support

# 11. Usage assumptions

These drive section B. The figures marked "from the code" are limits in the platform as built; the others are
proposals for the Product Owner to confirm or replace with the planning figures in B-06.

| ID | Assumption | Base value | Basis |
|---|---|---|---|
| U1 | Days in a month | 30 | Convention |
| U2 | Autonomous flows a day | 4 (four daily schedules) | Proposal |
| U3 | Directed flows a day | 6 | Proposal |
| U4 | Search terms per autonomous flow | 20 (up to 10 keywords and up to 10 hashtags) | From the code: signal discovery keeps the top 10 of each |
| U5 | Search terms per directed flow | 5 | Proposal |
| U6 | Platforms searched per term | 2 (X and Instagram) | Current integrations |
| U7 | Social search pages per search | 1 | From the code; B-06 (NFR-03) plans further pages up to the per-flow setting |
| U8 | Posts per social search page | 20 | Assumption: the social data provider does not publish it; to be measured in Month 1 |
| U9 | Posts analysed by AI per flow | At most 500 per flow and 50 per signal | From the code (sentiment step) |
| U10 | News requests per autonomous flow | 1 request for up to 10 articles: 1 news credit | From the code: a flow makes one news request per news category or keyword (one for the latest Nigerian news when it has neither), and the flow's article limit (50 by default) is shared among them, but each request asks for at most 10 articles: one page of the news provider, one credit, as before the move to the BeeSoft Social API (C-02 CL-42). The service counts each page against the client's limits. Base: one request; see the note to step 1 |
| U11 | Post length | 300 characters on average, about 85 tokens with its label | Assumption (about 4 characters per token for English; Pidgin and code-mixed text may use more) |
| U12 | AI output per post | About 150 tokens (sentiment, confidence, aspects, emotions, flags, short reason) | Estimate from the response schema |
| U13 | "Thinking" tokens | Base: none counted. Upper case: equal to the visible output. | Neither the platform nor the BeeSoft Social API sets a thinking budget; to be measured after the first month of operation |
| U14 | Alert emails | — | Depends on alert volume and recipients |
| U15 | AI evaluation runs | 2 a month | A-08 |

Table: Usage assumptions

Derived base figures: 120 autonomous and 180 directed flows a month; 6,600 social search pages; about 132,000 posts
returned (4,400 a day); 96,000 posts analysed by AI (3,200 a day); 10,020 AI requests (about 334 a day); 120
news credits. These volumes are far within the production client's limits in the BeeSoft Social API (per hour: 240
news, 1,200 social and 1,200 AI requests; per day: 12,000 requests and 120 million characters of AI prompts and response schemas) and the
social data provider's published limits behind it (C-08 P2).

# 12. Indicative monthly AI cost: the arithmetic

**Step 1: tokens per request.**

| Request | Input tokens | Output tokens |
|---|---|---|
| Signal discovery (autonomous flows only; 1 per flow) | 250 for the prompt + 10 articles x 155 = 1,800 | 600 |
| Sentiment, emotion and flags (batches of up to 10 posts) | 550 for the prompt + 85 per post | 150 per post |
| Narrative (1 per flow) | Autonomous: 170 + 10 news items x 131 + 50 posts x 85 = 5,730, taken as 5,800. Directed: 170 + 50 x 85 = 4,420, taken as 4,500. | 1,000 |

Table: Tokens per request

Signal discovery reads up to 20 of the flow's news articles, and narrative analysis up to 20 news items. The arithmetic
keeps the issue 1.0 base of 10 articles: one news request returns at most 10 (U10). A flow with two or more
categories or keywords can reach 20, which adds about 2,900 input tokens a flow, about US$0.10 a month at the base volume:
within the accuracy of these estimates. The BeeSoft Social API passes the prompts to the AI provider unchanged, so the
token counts do not depend on the route.

**Step 2: tokens per flow.**

| Flow | AI requests | Input tokens | Output tokens | AI cost per flow |
|---|---|---|---|---|
| Autonomous: 500 posts, 50 sentiment batches | 1 + 50 + 1 = 52 | 1,800 + (50 x 550) + (500 x 85) + 5,800 = 77,600 | 600 + (500 x 150) + 1,000 = 76,600 | 77,600 x 0.30/1,000,000 + 76,600 x 2.50/1,000,000 = US$0.2148 |
| Directed: 5 terms x 2 platforms x 20 posts = 200 posts, 20 batches | 20 + 1 = 21 | (20 x 550) + (200 x 85) + 4,500 = 32,500 | (200 x 150) + 1,000 = 31,000 | 32,500 x 0.30/1,000,000 + 31,000 x 2.50/1,000,000 = US$0.0873 |

Table: Tokens and AI cost per flow

**Step 3: tokens and cost per month (base: 120 autonomous, 180 directed).**

- Input: 120 x 77,600 + 180 x 32,500 = 9,312,000 + 5,850,000 = 15,162,000 tokens. Cost: 15.162 x US$0.30 = US$4.55.
- Output: 120 x 76,600 + 180 x 31,000 = 9,192,000 + 5,580,000 = 14,772,000 tokens. Cost: 14.772 x US$2.50 = US$36.93.
- Total (line C1, base): US$4.55 + US$36.93 = **US$41.48 a month**, about US$0.43 per 1,000 posts analysed.
- Upper case, with thinking tokens equal to the visible output: 14.772 x US$2.50 = US$36.93 more, so **US$78.41 a
  month**, about US$0.82 per 1,000 posts analysed.

**Step 4: evaluation runs (line C2).** One run sends 48 sentiment requests (80 seed posts and 160 counterfactual
variants, each twice) and 3 signal-discovery requests: 48 x 550 + 480 x 85 + 3 x 870 = 69,810 input tokens and 480 x
150 + 3 x 600 = 73,800 output tokens, so 69,810 x 0.30/1,000,000 + 73,800 x 2.50/1,000,000 = US$0.21 a run. Two runs a
month, with thinking tokens, stay under the US$1.00 allowance.

**Step 5: option C3, sentiment on `bsa-ai-2`.** Sentiment tokens per flow: autonomous (50 x 550) + (500 x 85)
= 70,000 input and 500 x 150 = 75,000 output; directed (20 x 550) + (200 x 85) = 28,000 input and 200 x 150 = 30,000
output. Base month: 120 x 70,000 + 180 x 28,000 = 13,440,000 input tokens at US$1.50 = US$20.16, and 120 x 75,000 + 180
x 30,000 = 14,400,000 output tokens at US$7.50 = US$108.00. Signal discovery and narrative stay on `bsa-ai-1`:
1,722,000 input tokens (US$0.52) and 372,000 output tokens (US$0.93). Total **US$129.61 a month** (upper case
US$238.54). An evaluation run on `bsa-ai-2` costs about US$0.66, so the evaluation allowance would rise to US$2.00 a
month.

The code caps the AI cost of each flow: at most 500 posts are analysed per flow and 50 per signal, so more posts per
page (U8) raises the social search volume but not the AI cost of a flow beyond those caps.

# 13. Indicative recurring provider cost by scenario

The amounts are the providers' list prices passed through for the data and AI services, before BeeSoft's service fee
(line B8), and NITDA's own email account (D4).

| Item | Low: 1 autonomous + 2 directed flows a day | Base: 4 + 6 a day | High: 8 + 12 a day |
|---|---|---|---|
| Flows a month | 30 + 60 | 120 + 180 | 240 + 360 |
| Posts returned a month (a day) | 36,000 (1,200) | 132,000 (4,400) | 264,000 (8,800) |
| Posts analysed by AI a month (a day) | 27,000 (900) | 96,000 (3,200) | 192,000 (6,400) |
| C1 AI at `bsa-ai-1`, base | US$11.68 | US$41.48 | US$82.96 |
| C1 AI at `bsa-ai-1`, upper case | US$22.07 | US$78.41 | US$156.82 |
| C2 Evaluation allowance | US$1.00 | US$1.00 | US$1.00 |
| B1 Social search (pages) | US$10.80 (1,800) | US$39.60 (6,600) | US$79.20 (13,200) |
| B2 News plan (the whole plan) | US$199.99 | US$199.99 | US$199.99 |
| D4 Resend Pro | US$20.00 | US$20.00 | US$20.00 |
| **Total a month (AI base)** | **US$243.47** | **US$302.07** | **US$383.15** |
| Total a month (AI upper case) | US$253.86 | US$339.00 | US$457.01 |
| Option C3: C1 with sentiment on `bsa-ai-2` | US$36.46 | US$129.61 | US$259.21 |
| Total a month with option C3 (base; evaluation allowance US$2.00) | US$269.25 | US$391.20 | US$560.40 |
| Total a year (AI base) | US$2,921.64 | US$3,624.84 | US$4,597.80 |

Table: Recurring provider cost by scenario (current route for X and Instagram; before BeeSoft's service fee)

If BeeSoft pays the news plan yearly (US$159.99 a month), each monthly total falls by up to US$40.00 (base: US$262.07
a month, US$3,144.84 a year).

These totals exclude: official platform API fees (B3 to B5) until B-04 settles the routes; enrichment (B7: refused by
the BeeSoft Social API and off); BeeSoft's service fee (B8); the VAPT and its yearly re-test (F2, F3); support (G);
NITDA's hosting (D1); and NDPC fees (F5).

## 13.1 At the B-06 planning volume

The SRS (B-06) sizes the platform for 100,000 posts a day sustained (NFR-01), and leaves to the Product Owner whether
the AI analyses every post or keeps today's sampling of at most 500 posts per flow and 50 per signal (NFR-06). At that
volume (3,000,000 posts a month):

| Item | Cost a month |
|---|---|
| B1 Social search: 150,000 pages at 20 posts a page | US$900.00 |
| C1 at `bsa-ai-1` with today's sampling | Depends on the number of flows, not on posts collected: about US$0.21 per autonomous flow and US$0.09 per directed flow (section 12) |
| C1 at `bsa-ai-1` with every post analysed: 300,000 sentiment requests (420 million input and 450 million output tokens), plus signal discovery and narratives at the base number of flows | US$1,252.45 (upper case US$2,378.38) |
| C1 with every post analysed and sentiment on `bsa-ai-2` (option C3) | US$4,006.45 |
| B2, C2 and D4 | US$220.99 |
| **Total with every post analysed (AI base)** | **US$2,373.44 a month; US$28,481.28 a year** (upper case US$3,499.37 a month), before BeeSoft's service fee |

Table: Provider cost at the B-06 planning volume

Reaching that volume needs more posts per search than today's one page per term and platform; B-06 (NFR-03) plans
paging up to the per-flow setting. With every post analysed, the AI alone would make about 10,000 requests a day, most
of the production client's daily quota of 12,000 requests (all capabilities together, social and news counted in
provider pages) in the BeeSoft Social API, and the social search pages about 5,000 more a day: BeeSoft would review the client's limits before that volume. At that volume about 1,500,000 X posts a month would pass
through the platform; on X's own pay-per-use tier that would cost about US$7,500 a month, a tier that does not fit
NITDA's use (note B3).

# 14. Reconciliation with the contract price

| Item | Amount |
|---|---|
| Recurring costs outside the contract price (section 5 for production's use, billed by BeeSoft; D4; section 6 once B-04 settles the routes; F2 and F3 if NITDA pays) | Base: US$302.07 a month at list prices on the current route, plus BeeSoft's service fee (line B8) and official platform API fees |

Table: Reconciliation

The Desk Officer reconciles this BOQ with the NITDA-side BOQ held by the Product Owner and with the contract. The
recurring lines feed the recurrent budget the Product Owner confirms under A-08 and the cost data in A-07.

# 15. Inputs needed

From NITDA (Procurement, Finance or the Product Owner):

- The exchange rate (NGN per US$1), with its source and date, and the NGN figures it produces.
- The VAT treatment and rate, and the withholding tax treatment.
- Agreement to the basis for the data and AI services in section 5 (the providers' list prices passed through, plus
  BeeSoft's service fee, billed monthly with a usage statement per client key; production's share of the news plan),
  and the NITDA–BeeSoft processor agreement for the BeeSoft Social API (Procurement and Legal).
- Whether the Contractor or NITDA pays for the VAPT and the yearly re-test (A-01 clause AD-5.1).
- Quotes for official platform access once B-04 settles the routes: the X Enterprise quote, and the Meta and YouTube
  access costs, if any.
- The LSTO quote and the yearly VAPT quote.
- The warranty period (12 months proposed).
- The number of alert emails a day, to choose between the Resend Free and Pro plans or NITDA's own relay.
- Confirmation of the usage assumptions U2, U3 and U5, or the B-06 planning figures that replace them.

From BeeSoft (commercial lead):

- The service fee for the data and AI services (line B8): [service fee].
- Confirmation, as account holder, of the AI provider's paid tier on BeeSoft's account (C-08 P1).
