---
ref: N-01
title: "Notice of Change: Provider Arrangement through the BeeSoft Social API"
item: "Advance written notice of a change to integrations, hosting and processors (C-08 §6.1, C-02)"
version: "1.0"
date: 2026-12-02
status: For sending to the Desk Officer
history:
  - {version: "1.0", date: 2026-12-02, change: First issue}
---

| | |
|:---|:---------|
| To | Dr. Adamu Sani, Desk Officer, Information Technology Department, NITDA |
| From | Ahmad Abbati Bako, Project Manager, BeeSoft (Contractor) |
| Date | 2 December 2026 |
| Engagement | NITDA/ITD/DSGF-ENG/NSMTAP/2026 |
| Subject | Advance written notice: news, social data and AI analysis through the BeeSoft Social API |
| References | Checklist Section 1, rule 6; A-01 clause AD-2.4; C-08 §6.1; C-02 §2 and entries CL-42 to CL-50 |

# 1. Purpose

BeeSoft gives the Desk Officer advance written notice of a change to the platform's integrations, hosting and
processors. The notice is given before the change is implemented on staging. Production follows NITDA's decisions
(section 10).

# 2. What changes

Sentinel will no longer call the news, social data, AI and enrichment providers itself. It will call one BeeSoft
service, the **BeeSoft Social API**, which relays its requests to the same providers listed in C-08 version 1.0 (P1 to
P4), now under BeeSoft's accounts. The providers themselves do not change. Email (C-08 P5), the hosting of the platform
(staging on BeeSoft's infrastructure, production on NITDA's) and the certificates do not change. C-02 records the
change in nine entries, CL-42 to CL-50.

The change is implemented and verified on a developer machine (1 to 2 December 2026): automated tests, end-to-end
flows through the service, and an AI evaluation through the service that gave the same label as the 22 November 2026
baseline for 80 of 80 seed posts (B-05). The proposed fairness targets are still not met: no flip was systematic, but
three of five dimensions exceed the target of 0.10 for the largest gap between group means (ethnicity 0.223, state
0.162, party 0.106; B-05 §5.4). Nothing is deployed yet.

# 3. Why

- **One controlled outbound connection.** Production will need one allow-listed destination,
  `social-api.beesoft.com.ng` (HTTPS), instead of one per provider (B-02).
- **A stable interface.** BeeSoft handles the providers' and models' lifecycle behind a documented interface. Models
  are named by fixed aliases (`bsa-ai-1`), and every AI result records the alias that produced it (CL-46).
- **Notice still applies.** A change of provider no longer needs a change to Sentinel's code, but it still needs
  advance notice (C-08 §6.1, as amended in version 1.1).

# 4. Roles

NITDA is the controller. BeeSoft becomes NITDA's processor for the BeeSoft Social API. The providers behind it
(C-08 P1 to P4) become BeeSoft's sub-processors, on BeeSoft's accounts; NITDA holds no account with them. In production
NITDA keeps its own email account. This supersedes the arrangement of version 1.0, under which NITDA was to hold its
own provider accounts in production (CL-44).

A NITDA–BeeSoft processor agreement is needed before production. It should cover the sub-processor list, advance
notice of changes, no storage, audit, deletion and return. BeeSoft, as account holder, will confirm paid tiers and
processor terms with each provider (C-08 §9).

# 5. Data

**What passes through the service, in transit only:** search terms and country; the returned news articles and public
posts (posts include handles and display names); AI prompts (news titles and excerpts of up to 500 characters; post
text and platform) and the AI's structured answers. Author handles and post URLs for enrichment do not pass: the
service refuses enrichment for every client, and the platform's own enrichment switch stays off until the DPIA
approves it.

**What is kept: nothing.** The service has no database, cache or file storage and logs no request or response content.
Its logs hold metadata only (time, request ID, client, method, path, status, durations, capability, upstream status,
item counts, error code), rotated at 20 MB × 5 files. New posts and articles no longer store the provider's raw record
(CL-45).

# 6. Correction: author handles

Version 1.0 of the pack (C-08, D-06, A-09, B-02, B-05 and other documents) stated that author handles were never sent
to the AI provider. That was wrong. The social data provider (C-08 P2) returned each post with an invented title of the form "@author on X" (or Instagram),
which Sentinel stored at the start of the post text. Until this change, the author's handle therefore reached the AI
provider (C-08 P1) inside the post text. The service now always removes that title, and Sentinel drops such a line
before any AI request, also for posts stored earlier (verified locally: 0 of 427 posts collected through the service
began with it). Staging keeps the earlier behaviour until the integration release is deployed. The reissued documents
carry the correction (CL-45).

# 7. Location

The service will run as one instance on BeeSoft's server in Helsinki, Finland (C-08 P6). The same server hosts Sentinel's
staging environment and another BeeSoft test system, behind a shared front door where TLS ends. The instance serves
staging and production. Production data will therefore also pass through Finland (EU), in memory only, on a server
that also runs test systems; BeeSoft staff with root access to that server could technically see it in transit (D-06,
R15). The transfer basis is a decision for NITDA Legal and the DPO. An instance in Nigeria is an alternative.

# 8. Separation

Staging and production will each have their own client key, capabilities, rate limits and daily quotas at the service.
Sentinel's staging stack never receives production data: production's requests pass through the service and are not
stored.

# 9. Documents

**Reissued at version 1.1, superseding version 1.0:** A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-08, A-09; B-01,
B-02, B-03, B-04, B-05, B-06, B-07; C-02, C-03, C-04, C-05, C-06, C-07, C-08; D-01, D-02, D-03, D-05, D-06, D-07, D-08,
D-09, D-10, D-12, D-13; E-01, E-02, E-03, E-04, E-05, E-07. C-01, B-08, D-04, D-11 and E-06 are unchanged.

**Attached to this notice (version 1.1):** C-08 (Sub-contractor and Fourth-Party Provider Disclosure), D-06 (Data
Protection Impact Assessment, draft for the NITDA DPO), A-09 (Data Inventory, Classification and DPIA Screening), B-02
(Hosting Options and Data-Residency Record), B-05 (AI Governance) and C-02 (Change Log).

**Contract and continuity.** Proposed clause AD-3.6 of A-01 (provider accounts) needs amending. The commercial
treatment of the providers' costs is in A-06. Exit and continuity: E-07 and the source-code deposit (D-08).

# 10. Requests and timeline

BeeSoft asks:

1. The Desk Officer to file this notice and route CL-42 to CL-45 (proposed material) to ITSA&G, and to classify
   CL-42 to CL-50.
2. The DPO to decide on production data in transit through Finland, or an instance in Nigeria, before any production
   use (C-08 §6.3; D-06).
3. Procurement and Legal to settle the processor agreement and the amendment of clause AD-3.6.
4. ITD, when production is prepared, to allow outbound HTTPS from the production VM to `social-api.beesoft.com.ng`.

**Timeline.** BeeSoft will release the integration to staging only after the Desk Officer has received this notice.
Production will use the service only after NITDA's decisions above.

# 11. Contact and signature

BeeSoft: Ahmad Abbati Bako, Project Manager, +2347031015096, ahmadabbati@beesoft.com.ng.

| | Name | Signature | Date |
|:----------------------------------|:---------------------------|:------------|:--------|
| For BeeSoft (Project Manager) | Ahmad Abbati Bako | | 2 December 2026 |
| Received for NITDA (Desk Officer) | Dr. Adamu Sani | | |
