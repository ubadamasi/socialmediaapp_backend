---
ref: B-04
title: Social Platform API Access Plan
item: "Social-platform API access: written confirmation per platform, terms, rate limits, fees, fallback"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Section 3 retitled: current access through the BeeSoft Social API (social data provider, C-08 P2), with the provider's own terms referenced to C-08; BeeSoft as account holder owns the provider-terms action; fees follow A-06; sources replaced in the service; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This plan sets out, for each social platform in the Phase II scope, how Sentinel reaches it today, what official access
exists, the platform's terms, rate limits and fees, the written confirmation NITDA needs, and what happens if access is
withdrawn. It ends with a decision and an action plan.

Platforms: X, Instagram, Facebook, YouTube and TikTok (checklist B-04). The terms and prices are as published on 22 November 2026 (sources in the research notes of this pack). Where a
figure comes only from a third party, this document says so. Interpreting the terms is a matter for NITDA Legal.

| Checklist B-04 element | Section |
|:--------------------------------------------------------------|:---------------------|
| Written confirmation per platform (X, Facebook, Instagram, YouTube, TikTok) | 4 to 8; 9 |
| Platform terms | 4 to 8 |
| Rate limits | 3; 4 to 8; 9 |
| Fees (Contractor: fee schedule) | 3; 4 to 8; 10 |
| Fallback if access is withdrawn | 11 |
| Evidence of API access (Contractor) | 3 (current access); 9 (status) |
| Final platform scope confirmed with the Product Owner (Desk Officer) | 12, 13 |

# 2. Summary and decision

- Sentinel collects **X and Instagram** posts through the **BeeSoft Social API**, BeeSoft's integration service, which
  obtains them from a third-party social data provider (C-08 P2) on BeeSoft's account. There is no agreement with X
  or Meta. Facebook, YouTube and TikTok are not integrated.
- The social data provider's terms leave compliance with the platforms' terms to its customer (BeeSoft, as account
  holder), and do not say how it obtains its data (C-08 P2). Collecting through it, and through the BeeSoft Social API,
  does not remove the platforms' terms.
- **X** makes its content available to a government end user only on an Enterprise plan, and prohibits surveillance,
  intelligence gathering, monitoring of protests and profiling by political affiliation, religion or ethnicity without
  its written approval. **Meta** prohibits automated collection without its permission and processing for
  surveillance, including law-enforcement and national-security purposes. **YouTube** offers an official API with a
  daily quota. **TikTok's** research API is not open to commercial entities and does not list Nigeria.
- No written confirmation has been obtained from any platform.

**Decision (NITDA, "document and plan"): no new platform integration is built until the platform has confirmed access
in writing and the Product Owner has approved its scope.** BeeSoft also recommends that production collection from X
and Instagram start only when NITDA holds each platform's written confirmation, or NITDA Legal has accepted the position
in writing. NITDA decides whether production collection may start before the platforms' confirmations.

# 3. Current access: through the BeeSoft Social API (social data provider, C-08 P2)

**What Sentinel does.** For each signal, the social-listening step asks the BeeSoft Social API for one page of recent
or relevant public posts per platform (X, Instagram), with a `POST` request to the service's social search; the
service makes one request to the social data provider (C-08 P2) for it, on BeeSoft's account. The query is the keyword
or hashtag. Sentinel receives, for each post, the URL, text, author handle and name, date, engagement counts, hashtags
and mentions. The service removes the "@author on X" (or Instagram) title the provider adds to each post, and Sentinel
stores only the service's name and request ID as the post's raw data, no longer the provider's full record (C-02
CL-45; posts stored earlier keep theirs until the clean-up is applied). The posts carry no stable identifiers: the post
URL serves as the post ID, the author ID is empty when the provider gives none and, for X, the display name repeats
the handle (A-05, F-10).
Production will reach the provider only through the BeeSoft Social API; NITDA holds no account with it (C-02 CL-44).

This route is implemented and verified locally (1 to 2 December 2026) and not yet deployed: staging still runs the
earlier release, which calls the same provider directly on BeeSoft's account (C-02 CL-42).

| Item | Through the BeeSoft Social API |
|:----------------------|:----------------------------------------------------------------------------------|
| Account holder | BeeSoft; the provider is BeeSoft's sub-processor, and BeeSoft is NITDA's processor for the service (C-02 CL-44) |
| Fees | The provider's list price per page (**$0.006**, only answered requests counted), passed through, plus BeeSoft's service fee; billed monthly by BeeSoft with a usage statement per client key (A-06 section 5, line B1) |
| Rate limits | The BeeSoft Social API's limits for the production client: 1,200 social requests an hour, within a daily quota of 12,000 requests across news, social and AI (A-06 section 11); HTTP 429 when exceeded. The provider's own limits apply behind the service (C-08 P2) |
| Results per page | Not published by the provider |
| Terms | The provider's terms (C-08 P2): access to publicly available social media data; its customer, BeeSoft, is responsible for complying with the terms of service of the underlying platforms; not affiliated with X or Meta; using the data to harass, abuse or harm individuals is prohibited |
| Data source | Not stated: the provider does not say whether it uses the platforms' official APIs or another method (C-08 P2) |
| Privacy | The BeeSoft Social API stores nothing and logs metadata only, never search terms or posts. The provider's privacy terms and sub-processors: C-08 P2. Its optional AI add-on is not used |

**Cost today.** An autonomous run searches up to 20 signals on two platforms: 40 pages, about **$0.24 a run** at the
provider's list price, before BeeSoft's service fee (A-06). **At the planning figure** of 100,000 posts a day, the
number of pages is 100,000 divided by the posts per page. For example, at 20 posts a page, 5,000 pages a day would
cost about $30 a day (about $900 a month; A-06 section 13.1). The real figure depends on the measured page size.

# 4. X

| Item | Detail |
|:----------------------|:----------------------------------------------------------------------------------|
| Current access | Through the BeeSoft Social API (social data provider, C-08 P2; section 3) |
| Official route | X API. Pay-per-use with prepaid credits: **$0.005 per post read**, $0.010 per user read; a resource read twice within 24 hours is charged once; **capped at 3,000,000 post reads per monthly billing cycle**, above which an Enterprise plan is required. Enterprise prices are not published; third parties estimate about $42,000 or more a month (not confirmed by X). Third parties also report that the Basic and Pro plans closed to new sign-ups in February 2026 (not confirmed by X) |
| Search | Recent search: the last 7 days, up to 100 posts per request, queries up to 512 characters. Full-archive search (back to 2006): pay-per-use and Enterprise only, up to 500 posts per request, queries up to 1,024 characters |
| Rate limits | Recent search: 450 requests per 15 minutes per app, 300 per user. Full-archive search: 300 requests per 15 minutes per app and 1 request per second |
| Developer Agreement (27 April 2026) | Self-serve and pay-per-use are for "hobbyists, commercial prototyping, initial development" and applications with few end users; wider use needs Enterprise. **Making X content available to a government end user requires an Enterprise plan**; government users must be identified in X's use-case review and X may refuse; X content may never be served to a government end user "whose primary function or mission includes conducting surveillance or gathering intelligence". Without X's written approval it is prohibited to conduct or provide surveillance or gather intelligence, to monitor sensitive events (protests, rallies, community organising), or to profile individuals by sensitive information, including political affiliation or beliefs, racial or ethnic origin and religion |
| Developer Policy | Only post and user IDs may be redistributed (up to 1,500,000 post IDs per entity per 30 days without permission); rate limits may not be circumvented |
| Terms of Service (9 October 2026) | Crawling or scraping without X's prior written consent is prohibited; access only through published interfaces. Anyone who breaches the terms, or induces or knowingly facilitates others to, is liable for **US$15,000 per 1,000,000 posts** requested, viewed or accessed above 1,000,000 posts in any 24-hour period |

**What it means for NITDA.**

- NITDA is a government end user. Under X's agreement, NITDA needs an Enterprise plan and X's review of its use case,
  whichever route the data takes.
- Some Sentinel functions are close to X's prohibited uses: alerts on incitement and on signs of imminent unrest, and
  sentiment about parties. NITDA's application must describe them plainly, and NITDA needs X's written approval for any
  use X considers prohibited.
- At the planning figure, if all 100,000 posts a day came from X, that is about 3,000,000 reads a month: the
  pay-per-use cap, and about $15,000 a month at $0.005 a read. Pay-per-use is not open to government end users in any
  case.

**Written confirmation required from X Corp.:** an Enterprise agreement naming NITDA as the government end user; written
approval of the use case as described (purposes, alerts, retention, no profiling of individuals); X's position on
collection through a third-party data provider (C-08 P2) until then; its requirements on storing and deleting X
content.
**Status: not obtained.**

# 5. Instagram (Meta)

| Item | Detail |
|:----------------------|:----------------------------------------------------------------------------------|
| Current access | Through the BeeSoft Social API: the social data provider's keyword search (C-08 P2; keywords only, without "#" or "@"). Its records include media links, which expire after about 6 to 24 hours, and can include a geotag location; since C-02 CL-45 Sentinel no longer stores the provider's full record |
| Official route: Instagram Graph API | Hashtag search: **30 unique hashtags per rolling 7-day window** per Instagram Business or Creator account; needs App Review approval for "Instagram Public Content Access" and `instagram_basic`; Story hashtags are not supported; sensitive hashtags return a generic error. From 16 February 2027, `top_media` returns at most 200 results, includes Reels and refreshes hourly |
| Official route: Meta Content Library | For researchers at academic institutions or not-for-profit organisations with research as a primary purpose; applications through the Meta Research Tools Manager, reviewed independently; analysis only in Meta's secure environments, where compute is free. Covers public content from Facebook, Instagram, Threads and WhatsApp Channels. Eligibility of a government agency is not stated; Meta to confirm NITDA's eligibility |
| Terms | Meta's Terms of Service (s.3.2.3): "You may not access or collect data from our Products using automated means (without our prior permission)"; platform APIs are the only allowed means unless Meta gives prior written permission. Meta Platform Terms (3 February 2026, s.3.a.iii): processing platform data "to perform, facilitate, or provide tools for surveillance", including law-enforcement and national-security purposes, is prohibited. The Instagram Terms of Use also prohibit unauthorised automated collection (read from secondary copies) |
| Rate limits | 30 unique hashtags per 7 days per account (Graph API) |
| Fees | Meta to confirm any fees for NITDA's access |

**What it means for NITDA.** Sentinel's autonomous flow creates up to 10 new hashtags a run; the Graph API's limit of
30 unique hashtags a week would require a curated, slowly changing hashtag list. Meta's prohibition on surveillance
tools must be addressed in writing: NITDA's purposes and limits (D-06, section 3.1) are the basis of that request.

**Written confirmation required from Meta:** written permission for NITDA's use case; App Review approval for Instagram
Public Content Access, or Content Library eligibility; Meta's position on collection through a third-party data
provider (C-08 P2). **Status: not obtained.**

# 6. Facebook (Meta)

| Item | Detail |
|:----------------------|:----------------------------------------------------------------------------------|
| Current access | None |
| Official routes | The Meta Content Library (public Facebook content; eligibility as in section 5); Graph API access to public content, subject to Meta's App Review; Meta to confirm the features available for NITDA's use |
| Terms | As for Instagram: no automated collection without Meta's permission; no surveillance uses, including law-enforcement and national-security purposes |
| Rate limits and fees | Meta to confirm the rate limits and fees for Facebook access |

**Written confirmation required from Meta:** as for Instagram, covering Facebook public content. **Status: not
obtained.** No integration exists or will be built before it.

# 7. YouTube (Google)

| Item | Detail |
|:----------------------|:----------------------------------------------------------------------------------|
| Current access | None |
| Official route | YouTube Data API v3 |
| Quota | Default: **100 `search.list` calls a day** (their own allowance, 1 per call), 100 `videos.insert` calls, and 10,000 units a day for all other endpoints combined; list reads cost 1 unit; quotas reset at midnight Pacific Time; more quota through Google's quota extension form (pages updated 12 November 2026) |
| Fees | None recorded in our research; Google to confirm that the quota carries no fee |
| Terms | YouTube API Services terms and policies; NITDA Legal to review them for this use |

**What it means for NITDA.** At 20 searches a run, 100 searches a day allow about five runs: continuous monitoring
needs a quota extension.

**Written confirmation required from Google:** a Google Cloud project owned by NITDA; approval of a quota extension for
the use case; any compliance review Google requires. **Status: not obtained.**

# 8. TikTok

| Item | Detail |
|:----------------------|:----------------------------------------------------------------------------------|
| Current access | None |
| Official route | TikTok Research API. Eligible: academic institutions in the US, EEA, UK, Canada and Switzerland; not-for-profit research bodies in the EU (in beta in the US, UK, Switzerland, Norway, Iceland, Liechtenstein); academic and not-for-profit organisations in Brazil studying youth safety; other not-for-profits with limited access through a virtual compute environment. **Commercial entities are not eligible; government entities are not mentioned; Nigeria is not on the list.** A decision takes about four weeks |
| Rate limits and fees | Not stated |

**What it means for NITDA.** TikTok is in scope like the other platforms, but on 22 November 2026 no published route
admits NITDA, so it carries the highest access risk. NITDA's written enquiry to TikTok (action 6) should go first; as
for every platform, the connector is built once an access route is confirmed in writing, and if TikTok refuses, the
Product Owner decides under A-01 clause T-3.5 whether it is deferred, dropped or replaced.

**Written confirmation required from TikTok:** an access route open to NITDA, with its terms. **Status: not obtained
(not requested).**

# 9. Summary by platform

| Platform | Access today | Official route | Rate limits | Fees |
|:-------------|:-------------------|:------------------------------------|:------------------------------------|:-------------------------|
| X | BeeSoft Social API (social data provider, C-08 P2) | X API; Enterprise for a government end user | Recent search 450 requests per 15 minutes per app; pay-per-use capped at 3,000,000 reads a month | Today: $0.006 a page through the BeeSoft Social API, plus BeeSoft's service fee (A-06); X pay-per-use $0.005 a read (not open to government end users); Enterprise: not published |
| Instagram | BeeSoft Social API (social data provider, C-08 P2) | Graph API hashtag search (App Review) or Meta Content Library (research only) | 30 unique hashtags per 7 days per account | Today: $0.006 a page through the BeeSoft Social API, plus BeeSoft's service fee (A-06); Meta to confirm any fees for NITDA's access |
| Facebook | None | Meta Content Library or Graph API (App Review) | Meta to confirm the rate limits | Meta to confirm the fees |
| YouTube | None | YouTube Data API v3 | 100 searches and 10,000 units a day by default; extension on request | Google to confirm that the quota carries no fee |
| TikTok | None | Research API: not open to NITDA as published | Not stated | Not stated |

| Platform | Terms to resolve | Written confirmation needed | Status |
|:-------------|:----------------------------------------------------------|:------------------------------------------|:--------------|
| X | Government end user needs Enterprise; surveillance, protest monitoring and sensitive profiling prohibited without written approval; no scraping | Enterprise agreement; written approval of the use case; position on third-party collection | Not obtained |
| Instagram | No automated collection without permission; no surveillance uses | Written permission; App Review or Content Library eligibility; position on third-party collection | Not obtained |
| Facebook | As Instagram | As Instagram | Not obtained |
| YouTube | API terms to review | Quota extension; compliance review | Not obtained |
| TikTok | Eligibility | An access route open to NITDA | Not requested |

# 10. Fees and budget

Platform and data fees belong in the BOQ (A-06). Known figures:

| Item | Price (as published) | Note |
|:----------------------------------------|:--------------------------------|:------------------------------------------------|
| X and Instagram search through the BeeSoft Social API (social data provider, C-08 P2) | $0.006 per page, the provider's list price passed through, plus BeeSoft's service fee (A-06 section 5) | Billed monthly by BeeSoft with a usage statement per client key; depends on results per page (section 3) |
| X API, pay-per-use | $0.005 per post read; cap 3,000,000 reads a month | Not open to government end users |
| X API, Enterprise | Not published | — |
| Meta (Graph API, Content Library) | Meta to confirm any fees for NITDA's access | Content Library compute is free |
| YouTube Data API | Google to confirm that the quota carries no fee | |
| TikTok Research API | Not stated | Not open to NITDA as published |

# 11. If access is withdrawn

Sentinel is built to lose a source without stopping:

- **Each search stands alone.** If a platform search fails, the flow records the error for that keyword and platform
  and continues; the other platform, news ingestion and the analysis of what was collected carry on.
- **Operators can drop a platform** from flows and schedules (each flow's platform list), or pause schedules.
- **Sources can be replaced.** Each source sits behind the BeeSoft Social API: a different provider for a capability
  (for example, an official platform API) is added in the service, under its contract, without changing Sentinel's
  flows, and a change of the provider that serves a capability is notified in advance (C-08 section 6.1). Each new
  source still needs this plan's confirmation first.
- **No workaround.** BeeSoft will not scrape, evade blocks or exceed rate limits in breach of a platform's terms.
- **Data already collected** is kept or deleted according to the retention period and anything the platform requires;
  NITDA Legal to confirm the handling of data from a withdrawn platform.
- **Notification.** Loss of a source is a supply-chain incident: BeeSoft notifies NITDA within 24 hours, records the
  change (C-02) and updates the provider list (C-08). Reports covering the period should state the reduced coverage.

# 12. Decision

1. No new integration (Facebook, YouTube, TikTok) is built until the platform confirms access in writing.
2. The platform list in the PRD (A-04) and SRS (B-06) follows this plan: X, Instagram, Facebook, YouTube and TikTok, each
   subject to confirmation.
3. Production collection from X and Instagram before the platforms' confirmations: NITDA decides. BeeSoft's
   recommendation is in section 2.
4. Each confirmation, refusal or change is recorded by the Desk Officer and in the change log (C-02).

# 13. Action plan

| # | Action | Owner | Target date | Status |
|:----|:---------------------------------------------------------------------|:-------------------------------|:--------------|:-----------|
| 1 | Confirm the final platform scope (X, Facebook, Instagram, YouTube, TikTok) | Product Owner | — | Open |
| 2 | Prepare the use-case description for the platforms: purposes and limits, volumes, data handling, retention, DPIA summary | BeeSoft, with the DPO | — | Open |
| 3 | Apply to X for Enterprise access as a government end user and for written approval of the use case | NITDA (end user); BeeSoft (technical details) | — | Open |
| 4 | Write to Meta: permission for the use case; Instagram Public Content Access through App Review; Facebook public-content access; Content Library eligibility | NITDA (end user); BeeSoft (app set-up, technical details) | — | Open |
| 5 | Create a NITDA-owned Google Cloud project; request a YouTube Data API quota extension | NITDA; BeeSoft (technical onboarding) | — | Open |
| 6 | TikTok: written enquiry about an access route for NITDA | NITDA | — | Open |
| 7 | Ask the social data provider (C-08 P2) in writing how it obtains X and Instagram data and whether it holds the platforms' permission | BeeSoft, as account holder | — | Open |
| 8 | Review the platform terms, the third-party route and whether production collection may start before confirmations | NITDA Legal | — | Open |
| 9 | Budget the platform fees and the data and AI services through the BeeSoft Social API (A-06) | Product Owner; BeeSoft (figures) | — | Open |
| 10 | After each confirmation: the route in the BeeSoft Social API (its contract first) and Sentinel's client, platform list, console, tests, AI evaluation on the platform's content, DPIA update (D-06), change log (C-02), provider list (C-08) | BeeSoft; DPO (DPIA) | After confirmation | Not started |
| 11 | File each confirmation and decision in the project folder; update this plan | Desk Officer | On receipt | Ongoing |

# 14. Inputs needed from NITDA

- NITDA (Product Owner, Legal): decision on production collection before platform confirmations.
- Meta, through NITDA: NITDA's eligibility for the Content Library.
- Meta, through NITDA: any fees for NITDA's access.
- Meta, through NITDA: the features available for NITDA's use.
- Meta, through NITDA: rate limits and fees for Facebook access.
- Google, through NITDA: confirmation that the quota carries no fee.
- NITDA Legal Unit: review of the YouTube API terms for this use.
- NITDA Legal Unit: handling of data from a withdrawn platform.
