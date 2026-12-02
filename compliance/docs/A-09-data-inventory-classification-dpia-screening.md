---
ref: A-09
title: Data Inventory, Classification and DPIA Screening
item: "Data classification and DPIA screening: data inventory of sources, fields, volumes and retention"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Sources, locations and flows F1 to F5 through the BeeSoft Social API (Finland, in transit; stores nothing); BeeSoft as processor for the service and the providers as its sub-processors; correction on author handles in AI requests; stored raw records; the service's logs (D18); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document prepares the NITDA Data Protection Officer's (DPO) session on Project Sentinel. It lists the data the
platform collects and creates, shows where the data goes, proposes a classification under NITDA's scheme, screens the
processing against the DPIA triggers of the NDPC's General Application and Implementation Directive (GAID) 2025, and
proposes retention periods.

It describes production as designed: NITDA's infrastructure in Nigeria (B-02). Staging (BeeSoft's server in Finland)
holds test data only and is covered where it matters. The classification, the retention periods and the screening
decision are the DPO's; the lawful basis is NITDA Legal's. This document proposes; it decides nothing and is not legal
advice.

Issue 1.1 (2 December 2026) records the move to the BeeSoft Social API (C-02 CL-42 to CL-50): news, social data and AI
analysis now reach the platform only through this BeeSoft service, which runs on BeeSoft's server at Hetzner, Helsinki,
Finland, and stores nothing (sections 3 and 6). The change is implemented and verified locally; it is not yet deployed,
and staging still runs the earlier release, which calls the providers directly.

| Checklist A-09 element | Section |
|:--------------------------------------------------------------|:-----------------|
| Data inventory: sources | 3, 4 |
| Data inventory: fields | 4.1 |
| Volumes | 4.2, 5 |
| Retention | 4.2, 5, 9 |
| "Public posts, handles and engagement data may be personal data" | 4.1, 7 |
| Data-flow diagram (Contractor) | 6 |
| Proposed classification (Contractor) | 7 |
| DPIA screening and the DPO's decision (Desk Officer: book the session, record the decision) | 8, 10 |
| Track the DPIA if one is required | 8 (draft DPIA: D-06) |

# 2. Summary

- Sentinel processes **personal data**. The handle and display name of every collected post identify its author; the
  text can reveal political opinions, religious beliefs or ethnic origin, which the NDPA 2023 (s.65) treats as
  sensitive. The platform also scores posts for hate speech, harassment and incitement, and holds staff accounts and
  an audit trail.
- **Proposed classification: Level 2, "Sensitive"** (National Guideline for Cloud Computing in Nigeria 2026) for the
  collected social data, the analytics derived from it, and staff and audit records; **Level 3, "Highly Sensitive"**, if
  the DPO judges the political-opinion and harmful-content inferences to be highly sensitive. This document reads the
  checklist's "Restricted" as Level 2 and above.
- **Consequence for residency**: all stored data stays in Nigeria, which production on NITDA's infrastructure does.
  External processors abroad need a transfer basis under the NDPA, and possibly NITDA's authorisation (section 7.4): the
  BeeSoft Social API (BeeSoft; Finland: production's requests and answers pass through in memory, nothing is stored)
  and, behind it on BeeSoft's accounts, Google Gemini, API Direct and NewsData.io (Apify refused for every client);
  and Resend, which Sentinel uses directly for email.
- **DPIA screening**: five GAID Art. 28(3) triggers apply (profiling or scoring, systematic monitoring, sensitive data,
  new technology, cross-border transfer). **A full DPIA is required** before processing starts in production. The
  draft is D-06.
- **Proposed retention**: collected data 180 days; audit trail 400 days; backups 14 days.

# 3. Roles and data subjects

| Role | Who | Status |
|:---------------------------|:-----------------------------------------------------------|:-----------------------------|
| Controller | NITDA | To be decided by NITDA Legal |
| Processor (development, deployment, support) | BeeSoft | To be decided by NITDA Legal |
| Processor for the integration service | BeeSoft, which operates the BeeSoft Social API (C-08 P0): one instance on BeeSoft's server at Hetzner, Helsinki, Finland, serving staging and production with separate client keys; it stores nothing | Proposed (C-02 CL-44); to be decided by NITDA Legal; a NITDA–BeeSoft processor agreement is needed before production (NITDA Procurement and Legal) |
| Sub-processors behind the service | Google (Gemini Developer API, P1), API Direct (P2), NewsData.io (P3), on BeeSoft's accounts; Apify (P4, enrichment) refused by the service for every client. NITDA holds no account with them (this supersedes v1.0's "NITDA's own accounts") | C-08 |
| External processor used directly | Resend (P5, email): NITDA's own account in production | C-08 |

Data subjects:

- authors of public X and Instagram posts that match a signal: members of the public, public figures, journalists,
  activists; their ages are unknown, so children may be among them;
- people named or mentioned in posts and in news articles;
- journalists and people named in news articles;
- NITDA staff with console accounts, BeeSoft staff with support accounts, and recipients of alert emails;
- authors who have exercised their rights (the suppression list).

# 4. Data inventory

## 4.1 Data sets, fields and personal data

| ID | Data set (table) and source | Fields | Personal data | Sensitive categories possible (NDPA s.65) |
|:----|:--------------------------|:-------------------------------------------------------|:--------------------|:----------------------|
| D1 | News articles (`news_articles`); NewsData.io, through the BeeSoft Social API | Article ID, title, description, content (empty when the source gives no full text; the analysis then uses the description), source name, URL, publication time, category (one of eight neutral values), keywords, image link; stored raw data: since CL-45 only the service name and the request ID (articles stored earlier keep the provider's raw record, section 5) | Rarely: names of public figures and journalists | Possible in the text, about named people |
| D2 | Social posts (`social_posts`); API Direct (X, Instagram), through the BeeSoft Social API | Post URL (used as the post ID; the author ID is empty when the provider gives none), platform, text, author handle, display name (for X, the handle again), publication time, engagement counts, hashtags, mentions, language (X); stored raw data: since CL-45 only the service name and the request ID. Posts stored earlier keep the provider's raw record (X: the author's follower count and verification, language, views; Instagram: media links and possibly a geotag location) until the clean-up command is applied, and their text begins with the provider's "@author on X" (or Instagram) title line (section 5) | **Yes**: handle and display name identify the author; text and mentions can identify others | **Yes**: political opinions or affiliations, religious beliefs, ethnic origin, health, sex life, as revealed by the text |
| D3 | Signals (`signals`); AI discovery and analysts | Keyword or hashtag, source, status, sentiment and emotion aggregates, post count, up to three 200-character excerpts of posts per sentiment and per emotion | Indirectly: excerpts are post text; a keyword can name a person | Possible (excerpts) |
| D4 | Analysis results (`analysis_results`); Gemini, through the BeeSoft Social API | Discovered keywords, hashtags and topics; session sentiment and emotion aggregates; dominant narratives, themes with evidence, entities (people, organisations, places) with mention counts and sentiment; summaries; provenance (the service, the task, the model alias and its build) | Limited: named entities, evidence excerpts | Possible (entities with sentiment) |
| D5 | Content flags (`content_flags`); Gemini (through the BeeSoft Social API) and keyword watchlists | Link to the post, flag type (hate speech, harassment, incitement, keyword match), AI probability, severity 0-100, matched terms, the AI's short reason | **Yes**: an evaluation attached to an identifiable author's post | **Yes**: an allegation of hate speech, harassment or incitement; inferences about religion, ethnicity or politics are possible |
| D6 | Alerts (`alerts`); derived from flags | Signal or session, flag type, severity, date, flag count, status, the analyst who acknowledged or resolved it and when, resolution note | Yes: staff; authors through the linked flags | Through the linked flags |
| D7 | Keyword watchlists (`keyword_watchlists`); Operators | Name, keywords, regular expressions, flag type, base severity, notification email addresses | Staff email addresses; terms can name a person | Possible, if terms name groups |
| D8 | Sessions, flow executions, schedules (`listening_sessions`, `flow_executions`, `flow_schedules`); analysts | Name, description, configuration (keywords, hashtags, platforms, limits), status, timings, errors, creator | Staff; search terms can name a person | Possible |
| D9 | Reports (`reporting_report`); generated on request | Stored PDF, CSV or JSON content: metrics, posts, top authors, signals | **Yes**: top authors and posts | Possible |
| D10 | Enrichment results (`enrichment_results`); Apify, through the BeeSoft Social API; **off** platform-wide: the flows' enrichment step and the signal page's "Enrich Signal" action (refused since 22 November 2026; queued tasks skip; A-05, F-01 closed); the service also refuses enrichment for every client | Profiles: platform ID, handle, name, biography, location, website, joining date, avatar link, follower, following and post counts, verification; an influence score. Threads: replies and their authors, participants | **Yes: profiling** | Possible |
| D11 | Author suppressions (`author_suppressions`); the DPO through `erase_author --suppress` | Platform, handle, reason (request reference), date | Yes: people who objected or asked for erasure | No |
| D12 | Platform users (`admin_users`, roles and permissions, `mfa_totp_devices`, `mfa_recovery_codes`, token tables) | Name, email, role, last sign-in IP address, encrypted authenticator secret, hashed recovery codes, token identifiers | Yes (staff) | No |
| D13 | Audit trail (`audit_events`, `audit_seals`) | Actor, email, action, outcome, method, path, status, target (for an erasure: platform and handle), IP address, browser, details; seals (hash digests) | Yes (staff; handles of erased authors) | No |
| D14 | Alert emails; Resend | Recipients' addresses; severity, flag type, date, count, signal keyword or session name, alert ID. No post text, no author | Staff email addresses | No |
| D15 | Database backups | A full copy of D1 to D13 | As the source | As the source |
| D16 | Container logs | API access log: client IP address and request line, whose query string can hold a search term or an author filter; application messages (search keywords; handles when enrichment runs) | Yes: staff IP addresses; possibly handles | Unlikely |
| D17 | Worker task records and database cache (Django-Q2 tables, `sentinel_cache`) | Task names and arguments (record identifiers), results, schedule state; rate-limit counters | Minimal | No |
| D18 | Logs of the BeeSoft Social API (BeeSoft's server, not Sentinel's) | Metadata only: time, level, request ID, client ID, method, path, status, durations, capability, upstream call count and status, item count, error code. Never request or response bodies, search terms, prompts, post text, usernames, post URLs or keys | No | No |

## 4.2 Volumes, retention, location and lawful basis

| ID | Volume | Retention: as configured; proposed | Stored; processed abroad | Lawful basis |
|:----|:----------------------------------|:--------------------------------|:-------------------------------------|:-----------------|
| D1 | Up to 50 articles per run as configured by default (500 at most); the BeeSoft Social API fetches them from the news provider 10 at a time, up to 100 per request; signal discovery reads up to 20 of them | Kept until the DPO sets a period; 180 days | Nigeria; received from NewsData.io, and titles and excerpts sent to Gemini, both via the BeeSoft Social API (Finland, in transit) | To be decided by NITDA Legal |
| D2 | **100,000 posts a day sustained (planning figure, B-06)** | Kept; 180 days | Nigeria; received from API Direct, and text and platform sent to Gemini (no handle since CL-45: section 6, F3), both via the BeeSoft Social API (Finland, in transit) | To be decided by NITDA Legal |
| D3 | Up to 20 per autonomous run, plus analysts' signals | With its session; 180 days | Nigeria | To be decided by NITDA Legal |
| D4 | Three per run | With its session; 180 days | Nigeria; produced by Gemini, via the BeeSoft Social API (Finland, in transit) | To be decided by NITDA Legal |
| D5 | — | With its post; 180 days | Nigeria; AI flags produced by Gemini, via the BeeSoft Social API (Finland, in transit) | To be decided by NITDA Legal |
| D6 | At most one per signal, flag type and day | Kept; 180 days | Nigeria; metadata to Resend | To be decided by NITDA Legal |
| D7 | A few, set by Operators | Until an Operator deletes it | Nigeria | To be decided by NITDA Legal |
| D8 | One per run or schedule | Kept; 180 days | Nigeria; search terms to API Direct and NewsData.io via the BeeSoft Social API (Finland, in transit) | To be decided by NITDA Legal |
| D9 | On request | Kept; 180 days | Nigeria | To be decided by NITDA Legal |
| D10 | None while enrichment is off | With its session; 180 days if ever enabled | Nigeria; handles to Apify via the BeeSoft Social API, only if approved (refused today) | To be decided by NITDA Legal |
| D11 | One per objection or erasure | While the objection stands; review period set by the DPO | Nigeria | To be decided by NITDA Legal |
| D12 | — | While the account exists; period after deactivation set by the DPO | Nigeria | To be decided by NITDA Legal |
| D13 | One per sign-in step, change, export or download | 400 days (never below 366) | Nigeria | To be decided by NITDA Legal |
| D14 | One per alert reaching severity 40, again only when its band rises (a duplicate email is possible today: C-01 KD-09) | — | United States (Resend) | To be decided by NITDA Legal |
| D15 | 14 nightly dumps | 14 days on the server; in NITDA backup storage, as set by ITD | Nigeria (server and NITDA backup storage) | As the source |
| D16 | 20 MB × 10 files per container | Oldest entries overwritten at the size limit | Nigeria (server) | To be decided by NITDA Legal |
| D17 | Small | Django-Q2 defaults (recent successful tasks; failed tasks kept) | Nigeria | To be decided by NITDA Legal |
| D18 | About one line per request to the service, from every client (staging, production, development) | 20 MB × 5 files, oldest entries overwritten at the size limit | Finland (BeeSoft's server) | Not applicable (no personal data) |

D-06 (section 4) sets out the lawful-basis options for NITDA Legal.

# 5. Volumes and retention: notes

- **Volumes.** The planning figure is 100,000 posts a day sustained. No production volume exists yet: production is
  not provisioned, and staging holds test data. Measured volumes will follow the load test (D-03) and the first months
  of operation. Today each flow collects one page of results per signal and platform and analyses at most 500 posts per
  session (A-05, G-07).
- **How retention works.** `DATA_RETENTION_DAYS` drives a daily purge at 03:00 UTC. It deletes listening sessions older
  than the period (except those still pending or running) with everything collected in them (posts and their flags,
  articles, signals, analysis, enrichment, the flow record) and stored reports and alerts of the same age. The value is
  0 today: nothing is deleted until the DPO sets a period. The audit trail has its own purge (400 days); a PostgreSQL
  trigger refuses deletion of audit rows younger than 365 days.
- **What retention does not reach.** Purged data stays in backups for up to 14 days, and in NITDA's backup storage for
  as long as that storage keeps it. Copies held by processors follow their own terms (for example, Google keeps Gemini
  prompts and outputs for 55 days for abuse monitoring). The BeeSoft Social API keeps no copy: it has no database, no
  cache and no payload logs, so it holds nothing to purge or erase; its logs hold metadata only (D18). The suppression
  list is not purged, so that objections keep being honoured.
- **Records stored before the change.** Posts and articles stored before CL-45 keep the provider's full raw record
  until `manage.py scrub_integration_history` is applied. A dry run on a copy of the development database found 23,822
  stored values to change; the command has not been applied anywhere, and is applied only on request, after a backup.
  It does not change post text, so posts stored earlier keep the "@author on X" line at the start of their text.
- **Deleted posts.** A post its author later deletes on X or Instagram stays in Sentinel until the retention period
  ends: the platform does not re-check posts.

# 6. Data flows

![Data flows](data-flow.png){width=100%}

| # | Flow | Data | Crosses Nigeria's border |
|:---|:-------------------------------------------|:---------------------------------------------------------|:------------------|
| F1 | Worker → BeeSoft Social API (Finland) → API Direct and back | Out: search terms (keywords, hashtags). Back: public X and Instagram posts (D2), without the provider's "@author on X" title, which the service removes | Yes. Personal data travels back; search terms are personal only when a term names a person |
| F2 | Worker → BeeSoft Social API (Finland) → NewsData.io and back | Out: search terms, category, country `ng`. Back: articles (D1) | Yes |
| F3 | Worker → BeeSoft Social API (Finland) → Google Gemini and back | Out: the task, the prompt and Sentinel's response schema; the prompt holds post text and platform, in requests of 10, or news titles and excerpts of up to 500 characters; never the posts of suppressed authors; no author handle since CL-45 (see below). Back: sentiment, emotion, flag probabilities, keywords, narratives (D3 to D5), with the model alias and build | **Yes: post text can carry sensitive data** |
| F4 | Worker to Resend, then to staff mailboxes | Recipients' addresses and alert metadata (D14) | Yes |
| F5 | Worker → BeeSoft Social API (Finland) → Apify and back | Out: author handles, post URLs. Back: profiles and threads (D10). **Only if enrichment is approved**; the service refuses it for every client today | Yes, if enabled |
| F6 | Front door to Let's Encrypt | The hostname, for a certificate (only with TLS mode "auto") | Yes; not personal data |
| F7 | Users to the console and API (HTTPS) | Everything a user is allowed to see | Depends on where users connect from; network exposure is ITD's decision (B-02) |
| F8 | Database to backup service to NITDA backup storage | Encrypted full dumps (D15) | No: NITDA backup storage in Nigeria |
| F9 | Production to staging | **Nothing.** Sentinel's staging stack (BeeSoft, Finland) uses its own client key and test data and receives no production data. The BeeSoft Social API runs on the same server and relays production's requests and answers (F1 to F3) in memory only, without storing them | No: staging receives nothing; production's requests cross the border as F1 to F3 |

**The BeeSoft Social API** (C-08 P0) is BeeSoft's service. Once deployed, one instance runs on BeeSoft's server at
Hetzner in Helsinki, Finland (EU), the server of Sentinel's staging and BeeSoft's EFMS UAT stack, and serves staging
and production with separate client keys. Flows F1 to F3 (and F5, if ever enabled) pass through it. It stores nothing
(no database, no cache, no payload logs) and logs metadata only (D18). TLS ends in the shared front door on that
server, so BeeSoft staff with root access to the server can technically see the data in transit. Production data thus
transits Finland on a server that also runs test systems (D-06, R15); the alternative is an instance of the service in
Nigeria.

**Correction on author handles (C-02 CL-45).** Until this change the author's handle did reach Gemini inside the post
text: API Direct returned each post with an invented title "@author on X" (or Instagram), which Sentinel stored at
the start of the text. Issue 1.0 of this document said the handle was never sent; that was wrong in this respect. Now
the service removes that title, and Sentinel drops such a leading line before any AI request, which also covers posts
stored earlier. This is implemented and verified locally (0 of 427 posts collected through the service began with an
author line); staging still runs the earlier release until the integration release is deployed.

Where each provider processes data, as the providers publish it: Google's global infrastructure, with no residency
commitment for the Gemini Developer API; API Direct, a UK company that does not publish where it processes; NewsData.io,
a brand of an Indian company hosted on AWS, GCP and DigitalOcean (country not stated); Resend, all account data in the
United States; Apify, mainly the EU and the US. C-08 gives the details; B-02 is the residency record.

# 7. Proposed classification

## 7.1 NITDA's scheme

The National Guideline for Cloud Computing in Nigeria 2026 (version 1.0, approved 4 August 2026, effective
1 January 2027, mandatory) defines four levels. The National Cloud Technical Guideline 2026 uses the same levels:

| Level | Name | Examples in the guideline |
|:-------|:-------------------|:-----------------------------------------------------------------------------------|
| 1 | Open | Open government data, public reports, "personally shared information" |
| 2 | Sensitive | "Personal health and social information" |
| 3 | Highly Sensitive | Regulated-sector data, sensitive personal data affecting the national interest, PPP and CNII data, inter-governmental communications, internal memos |
| 4 | Classified | Military intelligence, CNII, strategic secrets |

None of NITDA's cloud instruments (the Cloud Computing Policy 2019, the National Cloud Policy 2025, the 2026
guidelines) uses the label "Restricted". Checklist B-02 asks for "Restricted data in Nigeria". This document reads
"Restricted" as **data at Level 2 and above**, which the 2026 guideline (s.9.3) requires to be hosted in Nigeria by
default. The DPO confirms or corrects that reading.

## 7.2 Proposal

| Data | Proposed level | Reason |
|:----------------------------------------|:----------------|:--------------------------------------------------------------------------|
| Social posts with authors (D2), signals, analysis, flags and alerts derived from them (D3 to D6), reports (D9), session configurations (D8) | **Level 2** (Level 3 if the DPO so judges) | One public post may look like "personally shared information" (Level 1). The collection is different: a systematic compilation by a government agency, linked to identifiable people and combined with AI inferences about their opinions and about harmful content. Level 3 applies if the DPO judges the political-opinion and harmful-content inferences to be sensitive personal data affecting the national interest. |
| Enrichment results (D10), if ever enabled | **Level 3** | Profiles of individuals with influence scores: profiling |
| News articles alone (D1) | Level 1 | Published content. Stored with Level 2 data, so handled at Level 2 |
| Suppression list (D11) | Level 2 | Identifies people who exercised their rights |
| Platform users, audit trail, logs (D12, D13, D16, D17) | Level 2 | Staff personal data and security records |
| Alert email metadata (D14) | Level 2 | Staff addresses and alert metadata; the National Cloud Policy 2025 does not restrict transfers of "metadata and operational data", and the DPO may decide this metadata is such |
| The platform as a whole, including backups (D15) | **Level 2** (or Level 3) | The highest level of the data it holds |

Anonymous aggregates (counts and percentages with no post text or handle), if NITDA chooses to keep them beyond the
retention period, could be Level 1. They do not exist today.

## 7.3 Why not Level 1 or Level 4

Level 1 would allow public cloud hosting anywhere; it does not fit a collection of identifiable people's opinions held
by a government agency. Level 4 covers classified and national-security data; nothing in Sentinel is classified, and
its purposes are public-discourse analytics, not intelligence.

## 7.4 Consequences of the classification

| Requirement | Level 2 | Level 3 | Sentinel |
|:------------------------|:------------------------------------------|:-------------------------------------|:-------------------------------------|
| Where data is hosted | In Nigeria by default. Hosting abroad only with NITDA's prior authorisation, an NDPA transfer mechanism and an adequate jurisdiction (the guideline's table marks this "Highly Recommended"; its section 15.3 allows hosting abroad subject to the NDPA, which is inconsistent with the table) | Primarily a private or secure hybrid cloud in Nigeria; transfers abroad only through NDPA mechanisms (mandatory) | Production on NITDA's infrastructure in Nigeria (B-02): all stored data stays in Nigeria. Production's requests to the BeeSoft Social API and its answers transit BeeSoft's server in Finland, in memory only (section 6) |
| Disaster recovery and backups | Primary and secondary DR sites both in Nigeria, in different geopolitical zones (Cloud Technical Guideline); an offshore third copy only with NITDA's justification | Backups stay in Nigeria | Encrypted nightly dumps on the server; copy to NITDA backup storage in Nigeria (location and zone to be confirmed by ITD) |
| Retention | Storage limitation (NDPA s.24) | "Strictly necessary", documented and auditable | `DATA_RETENTION_DAYS`; the DPO sets the period (section 9) |
| Processing abroad by external processors | An NDPA transfer basis for each (s.41 to 43); NITDA to decide whether a processor abroad counts as hosting that needs its authorisation | The same, more strictly | The BeeSoft Social API (Finland, in transit) and, behind it, Gemini, API Direct and NewsData.io (Apify if enabled; refused today); Resend: D-06, section 9 and R15 |
| Staging | Test data only; never production data | The same | BeeSoft's staging in Finland holds test data only; the BeeSoft Social API on the same server relays production's requests in memory only and stores nothing |

A later change of classification or hosting counts as a significant change and requires the software to be
recertified (NITDA Software Testing Guideline). The classification should therefore be settled before the VAPT (D-02).

# 8. DPIA screening

GAID 2025 Art. 28(3) makes a DPIA mandatory, and its filing with the NDPC, for listed cases. NDPA s.28 requires one for
any processing likely to result in high risk.

| GAID Art. 28(3) trigger | Applies | Why |
|:---------------------------------------------|:----------------|:----------------------------------------------------------------------|
| (a) Evaluation or scoring, including profiling | **Yes**, limited today | Every analysed post is scored for hate speech, harassment and incitement; scores of 0.5 or more are kept as flags on an identifiable author's post. The analytics rank top authors by engagement. Enrichment (influence scores, off) and Deep Trace (Phase II) would profile individuals. |
| (b) Automated decisions with legal or similarly significant effects | No, as designed | No AI output acts on a person; analysts review every alert. The DPO to confirm, because others could act on an alert. |
| (c) Systematic monitoring | **Yes** | Scheduled, repeated collection of public posts matching signals. |
| (d) Sensitive or highly personal data | **Yes** | Post text can reveal political opinions, religion or ethnic origin; sentiment is computed about parties and groups. |
| (e) Vulnerable data subjects | Possible | Children and other vulnerable people can post publicly; the platform has no age data and cannot exclude them. |
| (f) Innovative processes or new technology | **Yes** | Classification by a generative AI model (Google Gemini, through the BeeSoft Social API). |
| (g) Software for communicating with data subjects | No | Sentinel does not contact data subjects; alert emails go to staff. |
| (h) to (k), (m), (n) Sector cases (finance, health, e-commerce, CCTV, education, hospitality) | No | |
| (l) A legal instrument or policy processing data about the general public | No | Sentinel is a system, not an instrument. The DPO to confirm. |
| (o) Cross-border transfer | **Yes** | Search terms, posts and articles, and AI prompts and answers transit the BeeSoft Social API in Finland (EU), in memory only; behind it, post text to Google Gemini (global) and search terms to API Direct and NewsData.io; staff addresses to Resend (United States); handles to Apify only if enabled (refused today). |

**Screening result: a full DPIA is required.** Under GAID Art. 28 it must:

- be completed before processing starts in production (Art. 28(9));
- be vetted and signed by a DPO accredited by the NDPC (Art. 28(4) and (12));
- be filed with the NDPC and form part of NITDA's compliance audit return (Art. 28(5));
- show privacy by design (Art. 28(11)) and follow the Schedule 4 template (Art. 28(13)).

For AI, GAID Art. 43 also asks the controller to document the technical and organisational parameters with the
compliance audit return and to assess disparate outcomes. D-06 is the Contractor's draft, structured on Schedule 4,
with the AI fairness evaluations of 22 November 2026 and, through the BeeSoft Social API, of 2 December 2026 (B-05,
sections 5.3 and 5.4).

# 9. Proposed retention for the DPO

| Data | Proposed | Reason | How it is set |
|:--------------------------------|:---------------|:------------------------------------------------------------------|:--------------------------|
| Collected data and everything derived from it (D1 to D6, D8 to D10) | **180 days** | Allows comparison over about two quarters and review of alerts. Beyond that, no person-level data is kept. If NITDA needs longer trends, anonymous aggregates can be kept instead (a change through C-02). | `DATA_RETENTION_DAYS=180` |
| Audit trail (D13) | **400 days** | At least 12 months (checklist B-03, D-05), with a margin for the annual review | `AUDIT_RETENTION_DAYS=400` |
| Backups (D15) | **14 days**, on the server and in NITDA backup storage | Purged or erased data leaves the backups within 14 days | `SENTINEL_BACKUP_KEEP_DAYS`; NITDA backup storage settings |
| Container logs (D16) | Size limit as now (20 MB × 10 files per container) | Logs hold staff IP addresses and request lines; the size limit keeps them short-lived | Docker logging settings |
| Logs of the BeeSoft Social API (D18) | Size limit as now (20 MB × 5 files) | Metadata only, no personal data | BeeSoft's Docker logging settings for the service |
| Suppression list (D11) | As long as the objection stands | Needed to keep honouring objections | Not purged |
| User accounts (D12) | Deactivated when the person leaves; deleted after a period set by the DPO | The audit trail keeps the actor's email after deletion | Administrator action |
| Staging data | **30 days** (BeeSoft's proposal) | Staging collects real public posts for testing | `DATA_RETENTION_DAYS=30` on staging |

# 10. DPO session and screening decision

To be completed at the DPO session, which the Desk Officer books.

| Item | Decision |
|:------------------------------------------------------|:-----------------------------------------------|
| Date of the session | |
| Attendees | |
| Reading of "Restricted" (section 7.1) confirmed or corrected | |
| Classification of the collected data and analytics (Level 2 or 3) | |
| Classification of other data sets, if different from section 7.2 | |
| Retention periods (section 9) | |
| DPIA required (screening result, section 8) | |
| DPIA owner at NITDA, accredited DPO and target date | |
| Conditions before data ingestion in production | |
| Production data in transit through the BeeSoft Social API in Finland, or an instance in Nigeria (sections 6, 7.4) | |
| DPO name and signature | |
| Date | |

# 11. Inputs needed from NITDA

- NITDA Legal Unit: the controller and processor roles, and the lawful basis for each data set.
- NITDA DPO: the review period for suppressions.
- NITDA (Product Owner): the number of NITDA user accounts.
- NITDA DPO: the period after an account is deactivated before it is deleted.
- NITDA (account holder), with BeeSoft: Resend's retention for NITDA's plan.
- NITDA ITD: the retention in NITDA backup storage.
- NITDA ITD: the backup storage location and zone.
- NITDA Procurement and Legal: the NITDA–BeeSoft processor agreement for the BeeSoft Social API (section 3).
- NITDA DPO: the decision on production data in transit through the BeeSoft Social API in Finland, or an instance of
  the service in Nigeria (section 6).
