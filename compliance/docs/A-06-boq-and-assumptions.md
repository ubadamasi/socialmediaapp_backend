---
ref: A-06
title: Itemised Bill of Quantities and Assumptions
item: Itemised BOQ and assumptions
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
classification: "Confidential: commercial"
---

# 1. Purpose and scope

This document gives the itemised bill of quantities (BOQ) behind the contract price, with the recurring fees and the
assumptions behind them (checklist A-06). The Desk Officer reconciles it with the NITDA-side BOQ the Product Owner
holds, and with the contract.

- BeeSoft's own commercial figures, in naira (NGN), are not stated in this issue.
- Recurring third-party fees are filled in from the providers' published price lists, read on 22 November 2026, with
  the source of each. They are list prices in US dollars (USD), not quotations, and providers change them.
- Usage-based fees depend on how the platform is used. Section 11 states the usage assumptions; sections 12 and 13 show
  the arithmetic, so that the figures can be recomputed when the assumptions change.

| Element named in checklist item A-06 | Answered in |
|---|---|
| Development | 4 (A) |
| Platform API and data fees | 5 (B) |
| Hosting | 7 (D) |
| Licences | 8 (E) |
| Security | 9 (F) |
| Support | 10 (G) |
| AI service fees (recurring) | 6 (C), 12 |
| Recurring fees | 5 to 7, 13 |
| Assumptions | 2, 11, 12 |
| Cost breakdown behind the contract price | 3, 14 |

Table: Checklist item A-06 and where this document answers it

# 2. Basis and conventions

| Item | Convention |
|---|---|
| Currencies | USD for third-party providers, as published. NGN for BeeSoft's lines. |
| Exchange rate | NITDA provides the rate (NGN per US$1), with its source and date. Used only to show USD lines in NGN for the totals. |
| Taxes | NITDA confirms the VAT treatment and rate and the withholding tax treatment. Provider prices exclude taxes unless the provider states otherwise. |
| Price date | Provider prices as read on 22 November 2026. |
| Month | 30 days, for usage arithmetic. |
| Who pays | BeeSoft's lines are in the contract price. Provider fees in production are paid from NITDA's own provider accounts (the production deployment uses NITDA's accounts), unless the contract says otherwise. Production hosting is NITDA's. |
| Accuracy | Usage-based estimates are planning figures, about plus or minus 30%. They are recalibrated from NITDA's billing data after the first month of operation. |

Table: Basis and conventions

# 3. Summary

| Section | Content | Type | Payer | Amount |
|---|---|---|---|---|
| A | Development and delivery | One-off | BeeSoft (contract price) | — |
| B | Platform API and data fees | Recurring | NITDA's accounts in production | US$239.59 a month on the current route (base scenario), plus official platform API fees |
| C | AI services (Gemini) | Recurring | NITDA's account in production | US$42.48 a month (base); up to US$79.41 (upper case). With the B-05 option of a different model for sentiment: US$131.61 (base, including a US$2.00 evaluation allowance). |
| D | Hosting, environments and email | Recurring | NITDA (production); BeeSoft (staging, in the contract price) | Production: NITDA-provided. Email: US$0 to US$20 a month. |
| E | Software licences | None as built | n/a | US$0, subject to the licence review in C-04 |
| F | Security and assurance | One-off and yearly | Contractor or NITDA, as NITDA decides, for the VAPT; BeeSoft for its audit | — |
| G | Support (hypercare, warranty, post-warranty) | One-off and yearly | BeeSoft (contract price or support agreement) | — |
| H | Contingency | One-off | BeeSoft | — |

Table: BOQ summary

The provider figures are for the base usage scenario (section 11). Section 13 gives the low and high scenarios, and
section 13.1 the cost at the B-06 planning volume of 100,000 posts a day (US$2,373.44 a month with every post analysed).

# 4. A. Development and delivery (BeeSoft; one-off)

| Line | Work package | Checklist items |
|---|---|---|
| A1 | Inception, requirements and plans | A-01 to A-09, B-06, B-08 |
| A2 | Design, security design and AI governance; ATSC mapping | B-01 to B-05, B-07 |
| A3 | Facebook connector, on the route B-04 confirms | B-04 |
| A4 | YouTube connector (YouTube Data API v3) | B-04 |
| A5 | X and Instagram on an approved route, if B-04 requires a change from the current third-party API | B-04 |
| A6 | TikTok connector, on the route B-04 confirms | B-04 |
| A7 | Deep Trace (author-network analysis, Phase II): back end enabled only after DPIA approval and a permitted source | A-09, D-06 |
| A8 | AI model lifecycle, evaluation and fairness work | B-05, C-05 |
| A9 | Security and data-protection controls (two-step sign-in, audit trail, retention, erasure, encrypted backups, SBOMs; implemented 22 November 2026) | B-03, D-05 |
| A10 | Testing: functional, integration, performance and load; UAT support | C-05, C-06, D-03, D-04 |
| A11 | Installation on NITDA's infrastructure; deployment kit; runbooks; operational readiness | D-07, D-12, E-01 |
| A12 | Manuals, training and knowledge transfer | C-07, D-10, D-11 |
| A13 | Project management and DSGF documentation | C-01, C-02, C-08, D-01 |

Table: Development and delivery

# 5. B. Platform API and data fees (recurring; USD)

| Line | Service | Published price (read 22 November 2026) | Base quantity a month | Indicative cost a month | Source |
|---|---|---|---|---|---|
| B1 | API Direct: X Search Posts and Instagram Search Posts (current route for X and Instagram) | US$0.006 per page on each endpoint; 50 free requests a month per endpoint; billed only for answered requests | 6,600 pages | US$39.60 (US$39.00 after the free requests) | apidirect.io/docs/pricing, /docs/twitter-posts, /docs/instagram-posts |
| B2 | NewsData.io, Basic plan (news articles) | US$199.99 a month for 20,000 credits; yearly billing saves 20% (US$1,919.90 a year, US$159.99 a month) | 120 credits | US$199.99 | newsdata.io/pricing |
| B3 | X API (official) | Pay-per-use: US$0.005 per post read, capped at 3,000,000 post reads a month. Enterprise: price on quotation only. | See note | — | docs.x.com pricing pages; developer agreement |
| B4 | Meta: Facebook and Instagram official access | No price in the sources read. Instagram Graph API hashtag search: 30 unique hashtags per 7 days per account, after App Review. Meta Content Library: academic and not-for-profit researchers only. | To be set in B-04 | — | developers.facebook.com; transparency.meta.com |
| B5 | YouTube Data API v3 | Quota, not price: 100 search calls a day (1 unit each) plus 10,000 units a day for other endpoints; more by application. The sources read give quotas, not prices. | See note | — | developers.google.com/youtube/v3 (pages updated 12 November 2026) |
| B6 | TikTok Research API | Not available: commercial entities are not eligible and Nigeria is not on the eligible list | n/a | n/a | developers.tiktok.com/products/research-api |
| B7 | Apify (enrichment data: author profiles, threads) | Starter US$19 a month or Scale US$199 a month, plus per-item actor charges (for example US$0.40 per 1,000 X posts; US$0.0016 to US$0.0026 per Instagram profile) | 0 while enrichment is off | Not budgeted | apify.com/pricing; Apify actor pricing |
| | Subtotal B, current route (B1 + B2) | | | US$239.59 (US$199.59 with yearly NewsData billing) | |

Table: Platform API and data fees

Notes:

- **B1.** The social-listening step asks for one page per search term per platform. API Direct does not publish how many
  posts a page holds; section 11 assumes 20. API Direct's terms make its customer responsible for complying with the
  platforms' terms, and do not state the source of its data (B-04).
- **B2.** The free NewsData.io plan is labelled "For testing & personal projects" and its data is delayed by 12 hours, so it
  does not suit production. The base use (120 credits a month) is far below the Basic allowance: the plan is needed for
  timeliness and licence, not volume. NewsData.io requires the attribution "Powered by NewsData.io API": the console's
  dashboard news card shows it since 22 November 2026; PDF reports that list news articles do not yet (A-05 F-07).
- **B3.** For scale only: at the base volume, about 66,000 X posts a month, pay-per-use would cost about US$330 a month.
  X's developer agreement requires an Enterprise plan to make X content available to a government end user, so that
  tier does not fit NITDA's use. X does not publish Enterprise prices; one secondary source estimates about US$42,000
  or more a month. That estimate is not confirmed by X and must not be used as a price.
- **B5.** If every search term were also searched on YouTube, the base scenario would need 3,300 searches a month (110
  a day), above the default 100 a day. NITDA would need a quota extension, or fewer terms searched on YouTube.
- **B7.** Enrichment is off platform-wide until the DPO approves profiling in the DPIA. The actor the code uses for X
  threads (`apidojo/twitter-scraper`) no longer exists on Apify. X's terms prohibit scraping without X's consent and
  Meta's prohibit automated collection without permission, so any enrichment source must first be cleared in B-04.

# 6. C. AI services (Gemini Developer API; recurring; USD)

| Line | Service | Published price (read 22 November 2026) | Base quantity a month | Indicative cost a month | Source |
|---|---|---|---|---|---|
| C1 | Gemini Developer API, paid tier: `gemini-3.5-flash-lite`, the code's default since 22 November 2026 (`gemini-2.5-flash`, used until then, shuts down on 1 December 2026) | Both models: input US$0.30 and output US$2.50 per 1 million tokens (output includes "thinking" tokens) | 15.16 million input and 14.77 million output tokens | US$41.48 (base); US$78.41 (upper case) | aistudio.google.com/docs/pricing; /docs/deprecations |
| C2 | AI evaluation runs (A-08: monthly, and before any model change) | Same prices; about US$0.21 a run | 2 runs | US$1.00 (allowance) | Section 12 |
| | Subtotal C | | | US$42.48 (upper case US$79.41) | |
| C3 | Option under B-05, not in the subtotal: `gemini-3.6-flash` for sentiment only (per-task setting), the other tasks staying on `gemini-3.5-flash-lite` | `gemini-3.6-flash`: input US$1.50 and output US$7.50 per 1 million tokens, as recorded in the evaluation of 22 November 2026 (to be confirmed on Google's price list before any change) | Sentiment: 13.44 million input and 14.40 million output tokens | US$129.61 in place of C1's US$41.48 (base); US$238.54 (upper case) | Section 12, step 5 |

Table: AI services

The paid tier is required. On Google's unpaid tier, content is used to improve Google's products, human reviewers may
read it, and users must not submit personal information (Gemini API terms, effective 23 March 2026). On the paid tier,
prompts and responses are not used to improve Google's products. The Gemini Developer API makes no data-residency
commitment, so the transfer basis is a NITDA decision (A-09, D-06). Google publishes per-model rate limits only inside
its console; they are to be confirmed on NITDA's account. The Batch API (half price) is not used: the platform calls
the model synchronously.

The model is a setting (`GEMINI_MODEL`), and each task can have its own (`GEMINI_DISCOVERY_MODEL`,
`GEMINI_SENTIMENT_MODEL`, `GEMINI_NARRATIVE_MODEL`). Line C3 prices the option B-05 keeps open: in the evaluation of
22 November 2026, `gemini-3.6-flash` gave the best fairness results but returned unusable hashtags for signal discovery
and costs five times as much. A model change follows A-08 section 7.3 (evaluation first).

# 7. D. Hosting, environments and email

| Line | Item | Payer | Cost | Notes |
|---|---|---|---|---|
| D1 | Production: Linux VM(s) with Docker, storage, network, DNS, TLS and backup storage on NITDA's infrastructure in Nigeria | NITDA | NITDA-provided; no Contractor charge | Sizing in B-02 (Hosting Options and Data-Residency Record) |
| D2 | Staging for the contract period: BeeSoft's server (Hetzner Cloud, Finland), development testing and demonstration only | BeeSoft | — | Holds no NITDA live data |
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

These drive sections B and C. The figures marked "from the code" are limits in the platform as built; the others are
proposals for the Product Owner to confirm or replace with the planning figures in B-06.

| ID | Assumption | Base value | Basis |
|---|---|---|---|
| U1 | Days in a month | 30 | Convention |
| U2 | Autonomous flows a day | 4 (four daily schedules) | Proposal |
| U3 | Directed flows a day | 6 | Proposal |
| U4 | Search terms per autonomous flow | 20 (up to 10 keywords and up to 10 hashtags) | From the code: signal discovery keeps the top 10 of each |
| U5 | Search terms per directed flow | 5 | Proposal |
| U6 | Platforms searched per term | 2 (X and Instagram) | Current integrations |
| U7 | API Direct pages per search | 1 | From the code; B-06 (NFR-03) plans further pages up to the per-flow setting |
| U8 | Posts per API Direct page | 20 | Assumption: API Direct does not publish it; to be measured in Month 1 |
| U9 | Posts analysed by AI per flow | At most 500 per flow and 50 per signal | From the code (sentiment step) |
| U10 | News requests per autonomous flow | 1 request of 10 articles | From the code: NewsData.io returns at most 10 articles a request, and a flow makes one request per news category or keyword (one for the latest Nigerian news when it has neither). Base: one request; see the note to step 1 |
| U11 | Post length | 300 characters on average, about 85 tokens with its label | Assumption (about 4 characters per token for English; Pidgin and code-mixed text may use more) |
| U12 | AI output per post | About 150 tokens (sentiment, confidence, aspects, emotions, flags, short reason) | Estimate from the response schema |
| U13 | "Thinking" tokens | Base: none counted. Upper case: equal to the visible output. | The code sets no thinking budget; to be measured from NITDA's billing data |
| U14 | Alert emails | — | Depends on alert volume and recipients |
| U15 | AI evaluation runs | 2 a month | A-08 |

Table: Usage assumptions

Derived base figures: 120 autonomous and 180 directed flows a month; 6,600 API Direct pages; about 132,000 posts
returned (4,400 a day); 96,000 posts analysed by AI (3,200 a day); 10,020 AI requests (about 334 a day); 120 NewsData.io
credits. Provider rate limits are not approached at these volumes (API Direct allows 5,000 requests an hour per
address and 10 concurrent requests per endpoint).

# 12. Indicative monthly AI cost: the arithmetic

**Step 1: tokens per request.**

| Request | Input tokens | Output tokens |
|---|---|---|
| Signal discovery (autonomous flows only; 1 per flow) | 250 for the prompt + 10 articles x 155 = 1,800 | 600 |
| Sentiment, emotion and flags (batches of up to 10 posts) | 550 for the prompt + 85 per post | 150 per post |
| Narrative (1 per flow) | Autonomous: 170 + 10 news items x 131 + 50 posts x 85 = 5,730, taken as 5,800. Directed: 170 + 50 x 85 = 4,420, taken as 4,500. | 1,000 |

Table: Tokens per request

Signal discovery reads up to 20 of the flow's news articles, and narrative analysis up to 20 news items. The base
assumes one news request (10 articles, U10). A flow with two or more news categories or keywords reaches 20, which
adds about 2,900 input tokens a flow, about US$0.10 a month at the base volume: within the accuracy of these
estimates.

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

**Step 5: option C3, sentiment on `gemini-3.6-flash`.** Sentiment tokens per flow: autonomous (50 x 550) + (500 x 85)
= 70,000 input and 500 x 150 = 75,000 output; directed (20 x 550) + (200 x 85) = 28,000 input and 200 x 150 = 30,000
output. Base month: 120 x 70,000 + 180 x 28,000 = 13,440,000 input tokens at US$1.50 = US$20.16, and 120 x 75,000 + 180
x 30,000 = 14,400,000 output tokens at US$7.50 = US$108.00. Signal discovery and narrative stay on
`gemini-3.5-flash-lite`: 1,722,000 input tokens (US$0.52) and 372,000 output tokens (US$0.93). Total **US$129.61 a
month** (upper case US$238.54). An evaluation run on `gemini-3.6-flash` costs about US$0.66, so the evaluation
allowance would rise to US$2.00 a month.

The code caps the AI cost of each flow: at most 500 posts are analysed per flow and 50 per signal, so more posts per
page (U8) raises the API Direct volume but not the AI cost of a flow beyond those caps.

# 13. Indicative recurring provider cost by scenario

| Item | Low: 1 autonomous + 2 directed flows a day | Base: 4 + 6 a day | High: 8 + 12 a day |
|---|---|---|---|
| Flows a month | 30 + 60 | 120 + 180 | 240 + 360 |
| Posts returned a month (a day) | 36,000 (1,200) | 132,000 (4,400) | 264,000 (8,800) |
| Posts analysed by AI a month (a day) | 27,000 (900) | 96,000 (3,200) | 192,000 (6,400) |
| C1 Gemini, base | US$11.68 | US$41.48 | US$82.96 |
| C1 Gemini, upper case | US$22.07 | US$78.41 | US$156.82 |
| C2 Evaluation allowance | US$1.00 | US$1.00 | US$1.00 |
| B1 API Direct (pages) | US$10.80 (1,800) | US$39.60 (6,600) | US$79.20 (13,200) |
| B2 NewsData.io Basic | US$199.99 | US$199.99 | US$199.99 |
| D4 Resend Pro | US$20.00 | US$20.00 | US$20.00 |
| **Total a month (base Gemini)** | **US$243.47** | **US$302.07** | **US$383.15** |
| Total a month (upper-case Gemini) | US$253.86 | US$339.00 | US$457.01 |
| Option C3: C1 with sentiment on `gemini-3.6-flash` | US$36.46 | US$129.61 | US$259.21 |
| Total a month with option C3 (base; evaluation allowance US$2.00) | US$269.25 | US$391.20 | US$560.40 |
| Total a year (base Gemini) | US$2,921.64 | US$3,624.84 | US$4,597.80 |

Table: Recurring provider cost by scenario (current route for X and Instagram)

With yearly NewsData.io billing, each monthly total falls by US$40.00 (base: US$262.07 a month, US$3,144.84 a year).

These totals exclude: official platform API fees (B3 to B5) until B-04 settles the routes; Apify (off); the VAPT and
its yearly re-test (F2, F3); support (G); NITDA's hosting (D1); and NDPC fees (F5).

## 13.1 At the B-06 planning volume

The SRS (B-06) sizes the platform for 100,000 posts a day sustained (NFR-01), and leaves to the Product Owner whether
the AI analyses every post or keeps today's sampling of at most 500 posts per flow and 50 per signal (NFR-06). At that
volume (3,000,000 posts a month):

| Item | Cost a month |
|---|---|
| B1 API Direct: 150,000 pages at 20 posts a page | US$900.00 |
| C1 Gemini with today's sampling | Depends on the number of flows, not on posts collected: about US$0.21 per autonomous flow and US$0.09 per directed flow (section 12) |
| C1 Gemini with every post analysed: 300,000 sentiment requests (420 million input and 450 million output tokens), plus signal discovery and narratives at the base number of flows | US$1,252.45 (upper case US$2,378.38) |
| C1 with every post analysed and sentiment on `gemini-3.6-flash` (option C3) | US$4,006.45 |
| B2, C2 and D4 | US$220.99 |
| **Total with every post analysed (base Gemini)** | **US$2,373.44 a month; US$28,481.28 a year** (upper case US$3,499.37 a month) |

Table: Provider cost at the B-06 planning volume

Reaching that volume needs more posts per search than today's one page per term and platform; B-06 (NFR-03) plans
paging up to the per-flow setting. At that volume about 1,500,000 X posts a month would pass through the platform; on
X's own pay-per-use tier that would cost about US$7,500 a month, a tier that does not fit NITDA's use (note B3).

# 14. Reconciliation with the contract price

| Item | Amount |
|---|---|
| Recurring costs outside the contract price (sections B, C, D4 in production; F2 and F3 if NITDA pays) | Base: US$302.07 a month on the current route, plus official platform API fees |

Table: Reconciliation

The Desk Officer reconciles this BOQ with the NITDA-side BOQ held by the Product Owner and with the contract. The
recurring lines feed the recurrent budget the Product Owner confirms under A-08 and the cost data in A-07.

# 15. Inputs needed from NITDA

From NITDA (Procurement, Finance or the Product Owner):

- The exchange rate (NGN per US$1), with its source and date, and the NGN figures it produces.
- The VAT treatment and rate, and the withholding tax treatment.
- The payer of production provider fees, if the contract departs from NITDA's own accounts.
- Whether the Contractor or NITDA pays for the VAPT and the yearly re-test (A-01 clause AD-5.1).
- Quotes for official platform access once B-04 settles the routes: the X Enterprise quote, and the Meta and YouTube
  access costs, if any.
- The LSTO quote and the yearly VAPT quote.
- The warranty period (12 months proposed).
- The number of alert emails a day, to choose between the Resend Free and Pro plans or NITDA's own relay.
- Confirmation of the usage assumptions U2, U3 and U5, or the B-06 planning figures that replace them.
