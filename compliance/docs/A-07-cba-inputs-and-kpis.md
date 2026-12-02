---
ref: A-07
title: Cost-Benefit Analysis Inputs and KPI Framework
item: Cost-Benefit Analysis, KPIs, baselines and targets mapped to NDEPS and SRAP
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Recurring costs: the data and AI services are BeeSoft's costs recovered from NITDA at list prices plus BeeSoft's service fee (A-06); AI baselines K6 and K8 from the evaluation of 2 December 2026 through the BeeSoft Social API (alias bsa-ai-1); K15 source is BeeSoft's usage statement; models referred to by alias; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

The Cost-Benefit Analysis (CBA) and its mapping to national strategy are the Product Owner's (checklist A-07). This
document gives the Contractor's part: the cost and benefit data, the effort estimates, and a proposed KPI framework
with baselines and targets, mapped to the pillars of the National Digital Economy Policy and Strategy 2020-2030 (NDEPS)
and of NITDA's Strategic Roadmap and Action Plan 2.0 (SRAP 2.0, 2024 to 2027).

Baselines that only NITDA can supply are stated as provided by NITDA. Baselines that can only be measured once the
platform runs on NITDA's infrastructure are marked "to be measured". Targets are proposals for the Product Owner to
confirm. The pillar names are those NITDA publishes; the mapping of each KPI to a pillar is BeeSoft's proposal.

| Element named in checklist item A-07 | Answered in |
|---|---|
| Cost data (for the CBA) | 2 |
| Effort estimates | 3 |
| Benefit data | 4 |
| KPIs | 5 |
| Baselines and targets | 5 |
| Mapping to NDEPS and SRAP | 6 |

Table: Checklist item A-07 and where this document answers it

# 2. Cost data

## 2.1 One-off costs (contract price)

From A-06 (Itemised Bill of Quantities and Assumptions):

| Cost |
|---|
| Development and delivery (A-06 section A) |
| Staging environment for the contract period (A-06 line D2) |
| Month 5 security audit (A-06 line F1) |
| Hypercare and warranty (A-06 lines G1, G2) |
| Contingency (A-06 section H) |
| Contract price |

Table: One-off costs

## 2.2 Recurring costs after go-live

In production, news, social data and AI come through the BeeSoft Social API on BeeSoft's provider accounts. BeeSoft
recovers production's use from NITDA at the providers' list prices plus BeeSoft's service fee, billed monthly with a
usage statement per client key (A-06 sections 2 and 5). Email is NITDA's own account. At list prices read on
22 November 2026, before BeeSoft's service fee, on the current route for X and Instagram:

| Scenario (flows a day) | Posts analysed a month | Provider fees a month | Provider fees a year |
|---|---|---|---|
| Low (1 autonomous, 2 directed) | 27,000 | US$243.47 | US$2,921.64 |
| Base (4 autonomous, 6 directed) | 96,000 | US$302.07 | US$3,624.84 |
| High (8 autonomous, 12 directed) | 192,000 | US$383.15 | US$4,597.80 |
| B-06 planning volume: 100,000 posts a day, every post analysed | 3,000,000 | US$2,373.44 | US$28,481.28 |

Table: Recurring provider fees (A-06 sections 13 and 13.1)

The provider fees cover AI, social search and the news plan through the BeeSoft Social API (the whole news plan,
which staging and production share; production is billed its share), and email. If the AI provider bills "thinking"
tokens equal to its visible output, the base figure rises to US$339.00 a month. If NITDA takes up the B-05 option of
model alias `bsa-ai-2` for sentiment (better fairness, five times the price; A-06 line C3), it becomes US$391.20 a
month. Other recurring costs:

| Cost | Amount | Payer |
|---|---|---|
| BeeSoft's service fee for the data and AI services through the BeeSoft Social API | As A-06 sets (line B8) | NITDA |
| Official platform access once B-04 (Social Platform API Access Plan) settles the routes: X Enterprise, Meta, YouTube | — | NITDA |
| Support and maintenance after the warranty (A-08) | — | NITDA, under the support agreement |
| Yearly VAPT re-test and SBOM refresh (E-05) | — | Contractor or NITDA, as NITDA decides |
| Production hosting: VM(s), storage, backup storage, network | — | NITDA |
| NITDA staff time for operations (section 3.2) | — | NITDA |
| NDPC registration and yearly audit return, if not already covered by NITDA's registration | ₦100,000 to ₦1,000,000, by level (A-06 line F5) | NITDA |

Table: Other recurring costs

## 2.3 Cost profile for the CBA horizon

| Year | One-off (NGN) | Provider fees (base; before BeeSoft's service fee) | Support (NGN) |
|---|---|---|---|
| Year 0 (build, six months) | — | Development and staging use of the BeeSoft Social API, on BeeSoft's accounts, in the contract price | Included |
| Year 1 | none | US$3,624.84 | Warranty (included) |
| Years 2 to the end of the CBA horizon | none | US$3,624.84 a year at today's prices | — |

Table: Cost profile

# 3. Effort estimates

## 3.1 BeeSoft

BeeSoft's work packages are in A-06 section 4 (lines A1 to A13). The team and roles are in A-02 section 8.1.

## 3.2 NITDA (proposed, for the Product Owner to confirm)

| NITDA role | Activity | Proposed effort |
|---|---|---|
| Product Owner | Backlog, sprint reviews every two weeks, decisions, sign-offs | Half a day a week for 26 weeks (proposed) |
| ITSA&G reviewers | Design pack, security design, VAPT and Phase 3 pack verification, knowledge-transfer sign-off | — |
| DPO | Classification and DPIA screening session; DPIA review and approval; retention decision | 1 day for screening, plus DPIA review days (proposed) |
| Business users | UAT in Month 5 | 5 users for 5 days (proposed) |
| ITD staff | Knowledge transfer before go-live | 4 staff for 3 days (proposed) |
| Users | Training | 20 users for 1 day (proposed) |
| ITD infrastructure | Provision production VM(s), network, DNS, TLS and backup storage | — |
| ITD operations | First-line monitoring and user administration after go-live | A quarter of one full-time post (proposed) |

Table: NITDA effort (proposed)

# 4. Benefit data

| No. | Benefit | Measure (KPI) | Baseline source | How the CBA can value it |
|---|---|---|---|---|
| BN1 | Analyst time saved on monitoring and report preparation | K2 | Provided by NITDA | Hours saved a month x the loaded hourly cost of an analyst (NGN) |
| BN2 | Earlier detection of trends and harmful content | K1 | Provided by NITDA | Qualitative, with case examples from the post-implementation review (E-04) |
| BN3 | Wider coverage: five platforms and news; about 96,000 posts analysed a month in the base scenario (A-06) | K3, K11 | Posts or items reviewed by hand a month, provided by NITDA | Volume analysed against manual capacity |
| BN4 | Avoided cost of commercial social-listening tools | n/a | Current subscriptions or quotes, if any, provided by NITDA | Avoided subscription cost a year |
| BN5 | Reuse of the Phase I platform instead of a rebuild | n/a | A-05 (reuse or rebuild recommendation) | Avoided rebuild cost |
| BN6 | Lower data-protection and security risk: two-step sign-in, audit trail, retention, erasure, encrypted backups, VAPT | K9, K10 | Controls implemented 22 November 2026 | Qualitative. NDPA 2023 s.48 sets penalties of up to the greater of ₦10,000,000 or 2% of annual gross revenue for a data controller of major importance. |
| BN7 | Skills in NITDA and ITD; platform hosted in Nigeria | K12, K13 | 0 | Staff trained and signed off; local hosting |
| BN8 | Evidence for policy and decisions | K14 | Briefs a month that use social-media evidence, provided by NITDA | Qualitative |

Table: Benefit data

# 5. KPI framework

Each KPI has one owner, a data source the platform or NITDA already holds, a baseline and a target. "Proposed" targets
are for the Product Owner to confirm; once confirmed, they go into B-06 or the support agreement (A-08) as the case may
be.

## 5.1 Operational KPIs

| ID | KPI and definition | Source | Baseline | Target | Frequency | Owner |
|---|---|---|---|---|---|---|
| K1 | **Time from event to detection.** For each event in a monthly sample, the time from the first public post or article about it (its published time) to the first signal or alert the platform creates for it. Median, in hours. | Post and article published times; signal and alert creation times; analysts' event list | Time to detection by manual monitoring, provided by NITDA | Proposed: median 6 hours or less for topics covered by scheduled flows (four daily schedules) | Monthly | Product Owner |
| K2 | **Analyst hours saved.** Analyst hours a month on monitoring and report preparation before the platform, minus the hours with it, for the same reporting output. | Time sampling before UAT and at the post-implementation review | Analyst hours a month, provided by NITDA | Proposed: 50% fewer hours for the same output | At go-live + 90 days, then twice a year | Product Owner |
| K3 | **Coverage of platforms.** Platforms live on a confirmed access route, divided by platforms in scope (X, Facebook, Instagram, YouTube, TikTok). | Platform configuration; B-04 confirmations | 2 of 5 (X and Instagram, Phase I; access route to be confirmed in B-04) | 5 of 5 by Month 4. A platform dropped under A-01 clause T-3.5 leaves the scope. | Monthly | Product Owner |
| K4 | **Alert precision from human review.** Of the alerts analysts reviewed in the month, the share they confirmed: (acknowledged + resolved) / (acknowledged + resolved + dismissed). Analysts dismiss only alerts that are not valid (rule in the user manual, C-07). Reported separately for AI flags and keyword watchlists. | Alert statuses in the Alerts module | To be measured in UAT | Proposed: 70% or more | Monthly | Product Owner |
| K5 | **Availability.** Monthly availability of the production platform, measured at the front door, with the exclusions in A-08. | External monitoring of `/api/v1/system/health/` (which checks the database; `/health/` shows only that the API process is alive) and of the sign-in page | None: production is not live (staging is not measured) | At least 99.5% a month | Monthly | ITD, with BeeSoft |

Table: Operational KPIs

## 5.2 Quality, governance and capability KPIs

| ID | KPI and definition | Source | Baseline (22 November 2026 unless stated) | Target | Frequency | Owner |
|---|---|---|---|---|---|---|
| K6 | **AI sentiment accuracy** on the labelled seed set: accuracy, macro-F1, and the share of posts with the same label on a repeat run | AI evaluation reports | Model alias `bsa-ai-1` (the default for every task), through the BeeSoft Social API, 2 December 2026, seed set v1.1 (80 posts): 98.8%, macro-F1 0.988, 100% the same on repeat; the same label as the 22 November 2026 baseline of the same model for 80 of 80 posts | At least 80%, macro-F1 at least 0.80, at least 90% the same (proposed for B-06) | Monthly, and before any model change | BeeSoft |
| K7 | **Analyst agreement with AI labels on live posts**: share of a monthly sample of live posts where an analyst agrees with the AI sentiment label | Analyst review of a sample of live posts | To be measured | Proposed: 80% or more | Monthly | Product Owner |
| K8 | **AI fairness** on the counterfactual set, per dimension (ethnicity, religion, state, gender, party): systematic flip rate; largest gap between group mean scores; benign variants flagged | AI evaluation reports | `bsa-ai-1` through the BeeSoft Social API, 2 December 2026: no systematic flip; largest group gap 0.223 (ethnicity), 0.162 (state), 0.106 (party), 0.052 (gender), 0.014 (religion); no benign variant flagged. Below target in three of five dimensions (ethnicity, state, party). On 22 November 2026 the same model had one systematic flip (gender) and all five dimensions below target; none of the three models evaluated then meets every target. | Systematic flip rate at most 5%, gap at most 0.10, no benign variant flagged, in all five dimensions (proposed) | Monthly, and before any model change | BeeSoft |
| K9 | **Security posture**: open critical and high findings (VAPT and scans); time to patch critical and high vulnerabilities; share of administrators using two-step sign-in | VAPT report (D-02); scan reports (C-03); user records | Two-step sign-in enforced for every administrator (verified on the release candidate); VAPT: to be measured in Month 5 | 0 open critical or high at go-live; patch times as A-08 sets; 100% of administrators | Each release; monthly | BeeSoft; ITSA&G |
| K10 | **Data-protection compliance**: DPIA approved before live ingestion (yes or no); collected data older than the retention period still stored; data-subject requests completed in time | DPO records; daily purge results; audit trail (erasure actions) | DPIA not yet done; retention period not yet set; erasure tool implemented | Yes; 0%; 100% within the time the DPO sets | Monthly | NITDA DPO |
| K11 | **Use of the platform**: active users a month; flows run; reports generated and downloaded | Audit trail; platform records | 0 in production | Set by the Product Owner | Monthly | Product Owner |
| K12 | **Skills and knowledge transfer**: users trained, by role; ITD staff signed off as able to deploy, roll back, restore and run the platform | Training attendance (D-11); knowledge-transfer sign-off (D-10) | 0 | Set by the Product Owner; to be met before go-live | Once, then yearly | Product Owner; ITD |
| K13 | **Hosting in Nigeria and local delivery**: production and its backups hosted in Nigeria (yes or no); share of contract value delivered by Nigerian firms and staff | B-02 hosting record; contract | Production not yet provided; staging is outside Nigeria and is not production. Production's news, social data and AI requests would pass through the BeeSoft Social API in Finland, in transit and not stored (a DPO decision; alternative: an instance in Nigeria) | Production and backups in Nigeria: yes | Once, then yearly | ITD; BeeSoft |
| K14 | **Evidence used in decisions**: briefs or reports a month that NITDA decision-makers receive from the platform | Reports module; Product Owner's record | Provided by NITDA | Set by the Product Owner | Quarterly | Product Owner |
| K15 | **Unit cost**: provider fees for AI and social search through the BeeSoft Social API per 1,000 posts analysed | BeeSoft's monthly usage statement for the production client key; platform counts | Estimate US$0.84 in the base scenario, at list prices before BeeSoft's service fee (A-06: US$41.48 + US$39.60 for 96,000 posts) | Set by the Product Owner | Monthly | Product Owner |

Table: Quality, governance and capability KPIs

# 6. Mapping to NDEPS and SRAP 2.0 (proposed)

Pillar names as NITDA publishes them. NDEPS 2020-2030 pillars: 1 Developmental Regulation; 2 Digital Literacy and
Skills; 3 Solid Infrastructure; 4 Service Infrastructure; 5 Digital Services Development and Promotion; 6 Soft
Infrastructure; 7 Digital Society and Emerging Technologies; 8 Indigenous Content Development and Adoption. SRAP 2.0
(2024 to 2027) pillars: 1 Foster Digital Literacy and Cultivate Talent; 2 Building a Robust Technology Ecosystem; 3
Strengthening Policy Implementation and Legal Framework; 4 Promoting Inclusive Access to Digital Infrastructure and
Services; 5 Strengthening Cybersecurity and Enhance Digital Trust; 6 Nurturing an Innovative and Entrepreneurial
Ecosystem; 7 Forging Strategic Partnerships and Collaborations; 8 Cultivating a Vibrant Organisational Structure and an
Agile Workforce in NITDA.

| KPI | NDEPS pillar | SRAP 2.0 pillar |
|---|---|---|
| K1 Time from event to detection | 7 Digital Society and Emerging Technologies | 3 Strengthening Policy Implementation and Legal Framework; 5 Strengthening Cybersecurity and Enhance Digital Trust |
| K2 Analyst hours saved | 5 Digital Services Development and Promotion | 8 Cultivating a Vibrant Organisational Structure and an Agile Workforce in NITDA |
| K3 Coverage of platforms | 5 Digital Services Development and Promotion | 2 Building a Robust Technology Ecosystem |
| K4 Alert precision from human review | 7 Digital Society and Emerging Technologies | 5 Strengthening Cybersecurity and Enhance Digital Trust |
| K5 Availability | 4 Service Infrastructure | 4 Promoting Inclusive Access to Digital Infrastructure and Services |
| K6, K7 AI accuracy and analyst agreement | 7 Digital Society and Emerging Technologies | 2 Building a Robust Technology Ecosystem |
| K8 AI fairness | 7 Digital Society and Emerging Technologies | 5 Strengthening Cybersecurity and Enhance Digital Trust |
| K9 Security posture | 6 Soft Infrastructure | 5 Strengthening Cybersecurity and Enhance Digital Trust |
| K10 Data-protection compliance | 1 Developmental Regulation | 3 Strengthening Policy Implementation and Legal Framework |
| K11 Use of the platform | 5 Digital Services Development and Promotion | 4 Promoting Inclusive Access to Digital Infrastructure and Services |
| K12 Skills and knowledge transfer | 2 Digital Literacy and Skills | 1 Foster Digital Literacy and Cultivate Talent; 8 Cultivating a Vibrant Organisational Structure and an Agile Workforce in NITDA |
| K13 Hosting in Nigeria and local delivery | 3 Solid Infrastructure; 8 Indigenous Content Development and Adoption | 2 Building a Robust Technology Ecosystem |
| K14 Evidence used in decisions | 1 Developmental Regulation | 3 Strengthening Policy Implementation and Legal Framework |
| K15 Unit cost | 5 Digital Services Development and Promotion | 8 Cultivating a Vibrant Organisational Structure and an Agile Workforce in NITDA |

Table: Proposed mapping of KPIs to NDEPS and SRAP 2.0 pillars

The AI KPIs (K6 to K8) also relate to two pillars of the National Artificial Intelligence Strategy (September 2025):
"Accelerating AI Adoption and Sector Transformation" and "Ensuring Responsible and Ethical AI Development".

# 7. Measurement plan

| When | What is measured | Who |
|---|---|---|
| Month 4, before UAT | Baselines K1, K2, K14 from NITDA's current process | Product Owner, with BeeSoft's templates |
| Month 5 (UAT, VAPT) | K4 (first figure), K6 to K8 (evaluation on the release candidate), K9 (VAPT), K12 (training and knowledge transfer) | BeeSoft; ITSA&G; Product Owner |
| Go-live and hypercare (E-03) | K5, K11, K15 begin; K10 checked | ITD; BeeSoft; DPO |
| Go-live + 90 days (post-implementation review, E-04) | All KPIs reported with data; CBA updated with actual costs and measured benefits | Product Owner, with BeeSoft's data |
| Then | Monthly KPIs in the service report (A-08); a KPI review at intervals the Product Owner sets | Product Owner |

Table: Measurement plan

# 8. Inputs needed from NITDA

From NITDA (Product Owner):

- Baseline figures: time to detection by manual monitoring, analyst hours a month, posts or items reviewed by hand a
  month, current subscriptions or quotes (if any), briefs a month that use social-media evidence, and the baseline for
  K14.
- The loaded hourly cost of an analyst (NGN) and the avoided rebuild cost.
- The CBA horizon for the cost profile.
- NITDA's hosting and staff costs, for the cost data and the cost profile.
- Confirmation or replacement of the proposed NITDA effort (section 3.2), and the effort of the ITSA&G reviewers and
  of ITD infrastructure provisioning, in days.
- Targets: events sampled a month, posts sampled a month, active users a month, reports a month, number of users
  trained, number of ITD staff signed off, briefs a month, unit cost target and KPI review cadence, and confirmation of
  every "proposed" target in section 5.
- Quotes for official platform access (from B-04) and the yearly VAPT quote, and whether the Contractor or NITDA pays
  for the re-test.
- The target time for data-subject requests (from the DPO).
- Confirmation of the pillar mapping in section 6.
- Baselines marked "to be measured" (K4, K7, K9): measured during UAT and after go-live (section 7); no figure is
  needed now.
