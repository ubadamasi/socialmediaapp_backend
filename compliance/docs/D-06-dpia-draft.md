---
ref: D-06
title: Data Protection Impact Assessment (draft for the NITDA DPO)
item: "DPIA completed and filed (where the screening says it is required)"
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# 1. Purpose and scope

**This is a draft prepared by the Contractor (BeeSoft) for the NITDA Data Protection Officer (DPO). It is not an
approved DPIA.** It gives the DPO the description of the processing, the data, the flows, the risks and the controls
that a DPIA needs. The assessment of risk, the decisions and the verdict are the DPO's. Under the NDPC's General
Application and Implementation Directive (GAID) 2025, Art. 28, the DPIA must be vetted and signed by a DPO accredited
by the NDPC, filed with the NDPC, and completed before processing starts. Nothing in this draft is legal advice; legal
positions are marked as matters for NITDA Legal or the DPO.

The screening in A-09 found that a full DPIA is required: the processing involves systematic monitoring, sensitive
data, evaluation of posts, a new technology (generative AI) and transfers abroad.

The DPIA covers Project Sentinel in production on NITDA's infrastructure in Nigeria, as designed on 22 November 2026,
with its external processors. Processing already done in development and on staging is described in section 3.8.
Author enrichment, Deep Trace and any new platform are outside the scope of this DPIA (section 3.9).

| Requirement | Section |
|:---------------------------------------------------------------|:---------------------|
| Checklist D-06 (Contractor): data inventory, flows and controls for the DPIA | 3, 10, 11; A-09 |
| Checklist D-06 (Desk Officer): DPO approval and filing | 14, 15 |
| NDPA s.28(4)(a): systematic description of the processing and purposes | 3 |
| NDPA s.28(4)(b): necessity and proportionality | 5 |
| NDPA s.28(4)(c): risks to the rights and freedoms of data subjects | 8 |
| NDPA s.28(4)(d): measures to address the risks | 10, 11 |
| GAID Schedule 4: general background; nature of the processing | 2; 3 |
| GAID Schedule 4: lawful basis and context; necessity and proportionality | 4; 5 |
| GAID Schedule 4: stakeholder consultation; identified or potential vulnerabilities | 7; 8 |
| GAID Schedule 4: cross-border transfer; general evaluation | 9; 12 |
| GAID Schedule 4: mitigation recommendations and sandbox; final verdict; review frequency | 11, 13; 14 |
| Data subjects' rights (NDPA ss.34 to 38) | 6 |
| GAID Art. 43: AI, disparate outcomes | 8 (R2, R3); B-05 |

# 2. General background

**The controller.** The National Information Technology Development Agency (NITDA). The DPO is [NITDA DPO name and NDPC
accreditation]. Data subjects' requests and questions go to the DPO.

**The project.** The NITDA Social Media Trends Analytics Platform (AI) Development, Phase II (ToR June 2026; engagement
NITDA/ITD/DSGF-ENG/NSMTAP/2026). The platform, known in code as Project Sentinel, was built in Phase I and is extended
in Phase II by BeeSoft. Product Owner: Engr. Usman Badamasi (Head, Digital Solutions Management, ITD). Under the DSGF,
Phase 3 Clearance is due before deployment; this DPIA is one of its conditions (checklist D-06).

**Why NITDA processes this data.** NITDA's Framework and Guidelines for the Use of Social Media Platforms in Public
Institutions (2019), s.2.11, says: "PIs are to monitor and analyse all information available, created, processed,
and/or stored on the Social Media for planning and decision making." The framework describes a practice; it is not
itself a lawful basis (section 4).

**Environments.** Production runs on NITDA's infrastructure in Nigeria (B-02); it is not yet provisioned. Staging runs
on BeeSoft's server in Finland, with BeeSoft's provider accounts, for testing and demonstration only, and never receives
production data.

**NITDA's wider obligations.** As a data controller of major importance, NITDA's registration and its compliance audit
return should reflect this processing, its processors and the countries of transfer (NDPA s.44; GAID Arts. 7, 10 and
28(5)). The DPIA forms part of that return.

# 3. Nature of the processing

## 3.1 Purposes

Sentinel helps NITDA understand public digital discourse on national topics. Its purposes are:

1. to detect emerging public narratives early, from news and public social-media posts;
2. to measure public sentiment and emotion around national topics and policies, in aggregate;
3. to see how news narratives spread to social media;
4. to bring posts that may be hate speech, harassment or incitement to violence to an analyst's attention for review;
5. to produce reports that support NITDA's planning and decision-making.

This draft proposes that NITDA adopt, in writing, what Sentinel is **not** for:

- identifying, tracking or profiling individuals, or building files on them;
- law enforcement, intelligence gathering or the investigation of persons;
- monitoring protests, rallies or community organising for intelligence purposes;
- decisions about individuals, or any automated action against an account;
- disclosing person-level data outside NITDA without a new assessment;
- contacting, replying to or posting for data subjects.

## 3.2 Processing operations

| Step | What happens | Personal data involved | Where |
|:-------------------------|:------------------------------------------------------------------|:-----------------------------|:------------------|
| 1. Configuration | An Operator starts a flow or a schedule: an autonomous flow from news categories or keywords, or a directed flow from keywords and hashtags | Staff identity; search terms (a term can name a person) | Nigeria |
| 2. News ingestion | NewsData.io returns Nigerian news articles for the search terms (country `ng`) | Names in articles | NewsData.io, then Nigeria |
| 3. Signal discovery | News titles and excerpts (up to 500 characters each) go to Google Gemini, which returns keywords, hashtags and topics; up to 10 keywords and 10 hashtags become signals | Names in articles | Gemini, then Nigeria |
| 4. Social listening | For each signal, API Direct returns one page of public posts per platform (X, Instagram). Posts by suppressed authors are not stored and are not passed to the later steps, so their text never reaches Gemini. Keyword watchlists are matched against each stored post | Post text, handle, display name, engagement, mentions, the provider's raw record | API Direct, then Nigeria |
| 5. Sentiment, emotion and content flags | Post text and platform, never the handle, go to Gemini in requests of 10. Per-post results feed aggregates per signal and per session; per-post sentiment is not stored. Hate-speech, harassment and incitement probabilities of 0.5 or more become content flags on the post. Up to three excerpts per sentiment and emotion are kept with the signal | Post text (can carry sensitive data) | Gemini, then Nigeria |
| 6. Narrative analysis | Post text and news excerpts go to Gemini, which returns narratives, themes with evidence, entities and a summary | Post text; named entities | Gemini, then Nigeria |
| 7. Enrichment | **Switched off** (`ENRICHMENT_ENABLED`, default off), in the flows and, since 22 November 2026, in the signal page's "Enrich Signal" action too: the API refuses it with HTTP 409 while the switch is off, and a task queued earlier does nothing (A-05, F-01, closed). As a second safeguard, production holds no Apify key until the DPIA approves enrichment (M4) | None while off | (Apify, if ever approved) |
| 8. Alerts | Flags are grouped per signal, flag type and day; alerts of severity 40 or more are emailed to staff through Resend, without post text or author | Staff email addresses | Resend (United States) |
| 9. Review and use | Analysts read posts, signals and analytics; acknowledge, resolve or dismiss alerts; generate and export reports | Everything above, by role | Nigeria |
| 10. Housekeeping | Retention purge (once the DPO sets a period); nightly encrypted backups; audit trail | All stored data | Nigeria |

## 3.3 Data and data subjects

A-09 (section 4) lists the 17 data sets with their fields. In short:

- **Collected**: news articles; public X and Instagram posts with the author's handle and display name, text,
  engagement counts, hashtags, mentions and the provider's raw record.
- **Derived**: signals with sentiment and emotion aggregates and short excerpts; analysis results (narratives,
  themes, entities); content flags on individual posts; alerts; reports.
- **Staff**: accounts, roles, authenticator data, the audit trail, alert email recipients, access logs.
- **Data subjects**: authors of matching public posts (members of the public, public figures, journalists, activists;
  ages unknown, so possibly children); people named or mentioned; journalists; NITDA and BeeSoft staff.
- **Sensitive data** (NDPA s.65): post text can reveal political opinions or affiliations, religious beliefs, ethnic
  origin, health or sex life. Sentinel does not look for these categories, but it processes text that contains them
  and computes sentiment about topics that include parties and groups.

## 3.4 Scale

- Planning figure: **100,000 posts a day, sustained** (SRS, B-06); [measured volumes to follow].
- Platforms: X and Instagram. Facebook, YouTube and TikTok are Phase II scope subject to platform
  access (B-04).
- Geography: news is filtered to Nigeria; posts are selected by search terms, not by where the author lives.
- Users: [number of NITDA user accounts], in four roles.
- Duration: continuous, through scheduled flows, for the life of the platform.

## 3.5 Recipients and access

| Who | Sees | Basis |
|:----------------------------|:------------------------------------------------------------------|:--------------------------|
| Viewers | Signals, posts (including authors), alerts, analytics | Role permissions (B-03) |
| Analysts | As Viewers, plus report generation, export and download, alert triage | Role permissions |
| Operators | As Analysts, plus flows, schedules, signals and watchlists | Role permissions |
| Administrators | Everything, plus users, system status and the audit log; two-step sign-in required | Role permissions |
| External processors | Only what each needs (section 9; C-08) | Processor terms |
| BeeSoft support staff | Production only as ITD allows ([ITD decision on BeeSoft's support access]) | Contract |
| Others outside NITDA | [NITDA to state any recipients of reports outside NITDA] | |

Session summaries, exports and report generation are limited to the session's creator below Administrator. Post
lists, author search, alerts and the top-authors analytics are open to every role (A-05, F-03; risk R4).

## 3.6 Data flows

![Data flows](data-flow.png){width=100%}

All stored data stays in Nigeria. Data leaves Nigeria to four processors today: API Direct and NewsData.io (search
terms), Google Gemini (post text and news excerpts) and Resend (staff email addresses and alert metadata). Apify would
receive author handles if enrichment were ever approved. Section 9 assesses these transfers. In addition, the Deep
Trace preview page (section 3.9) makes the viewer's browser load its sample avatars from DiceBear, which receives the
staff member's IP address and the sample names in the image addresses; no collected data is sent.

## 3.7 Technology

- Django REST API, a background worker and a Next.js console in Docker containers on a Linux VM (B-01, B-02).
- AI: Google Gemini Developer API with structured (JSON-schema) output. Default model `gemini-3.5-flash-lite`, chosen
  on 22 November 2026 after evaluation, because Google shuts down `gemini-2.5-flash` on 1 December 2026. A different
  model can be set per task (`GEMINI_DISCOVERY_MODEL`, `GEMINI_SENTIMENT_MODEL`, `GEMINI_NARRATIVE_MODEL`). Sentinel
  trains no model. Prompts are versioned in the code. Every stored AI result records the provider and model that
  produced it. B-05 documents the models and the evaluation.
- No automated decision acts on a person. Content flags create alerts for human review.

## 3.8 Processing to date

Production has never run. Before this DPIA, personal data was processed for development and testing:

- **Development (Phase I)**: a development database on a developer's workstation holds 66 listening sessions, 22,531
  posts (X and Instagram), 964 news articles and 5 author-profile enrichment results, collected between 31 December
  2025 and 14 May 2026. The enrichment results come from one test on 14 May 2026, before the enrichment switch
  existed.
- **Staging**: test and demonstration flows collect public posts and articles with BeeSoft's provider accounts on
  BeeSoft's server in Finland: [BeeSoft to report staging row counts]. Staging posts were sent to Gemini on BeeSoft's
  account: [BeeSoft to confirm that staging and evaluation use a paid (billing-enabled) Gemini project]. Until
  22 November 2026 the prompts also carried each post's author handle; they no longer do.
- **AI evaluation**: synthetic posts only; no real person's post or handle.

Proposed: none of these data move to production; staging keeps 30 days of data; the development and staging data are
deleted at handover, or earlier if the DPO directs (control M18).

## 3.9 Outside the scope of this DPIA

Each of the following needs an update of this DPIA, approved by the DPO, before it is built or switched on:

- **Author enrichment** (profiles, follower counts, influence scores, threads through Apify): profiling of individuals.
- **Deep Trace** (Phase II): network analysis of authors. Its console page is a preview with static sample data, not
  connected to collected data. The preview carries no on-screen "preview" label, its sample data names real public
  figures with illustrative "threat levels", and its avatars load from DiceBear in the viewer's browser. It is kept as
  it is in the Phase I console; BeeSoft recommends a change before further demonstrations (M5).
- **New platforms** (Facebook, YouTube, TikTok), new processors, new purposes or new recipients.

# 4. Lawful basis and context

## 4.1 Lawful basis

The lawful basis is a decision for NITDA Legal: [NITDA Legal decision]. The options under NDPA s.25(1) are:

| Basis | Fit | Notes for NITDA Legal |
|:-----------------------------|:---------------|:------------------------------------------------------------------------------|
| Consent | Not practicable | Posts are collected indirectly and at scale; consent cannot be sought or managed. |
| Contract | Not applicable | No contract with data subjects. |
| Legal obligation | Only if a law requires it | Applies only if a law obliges NITDA to carry out this monitoring. |
| Vital interests | Not applicable | Not a purpose of the platform. |
| Public interest or official authority | **Most likely candidate** | Requires a statutory function of NITDA that this processing serves: [statutory function relied on, per NITDA Legal]. GAID Art. 25 allows reliance on public interest where there is a public health or humanitarian emergency, a "clear and present danger to public safety", or dire destitution, with the Art. 23 safeguards (necessity, proportionality, sections 37 and 45 of the Constitution). Whether official authority stands apart from these limits is for NITDA Legal. |
| Legitimate interests | Poor fit | A Legitimate Interest Assessment is mandatory (GAID Schedule 8), and the controller must "identify and eliminate data processing … that may lead to behavioural monitoring or profiling" (GAID Art. 26), which is hard to reconcile with systematic monitoring. |

## 4.2 Sensitive data

Processing sensitive data needs one of the conditions in NDPA s.30, which include consent and a substantial public
interest on the basis of a law. Our research found no exemption in the NDPA for personal data that people make public,
and no NDPC guidance on social listening. The condition relied on is for NITDA Legal: [NITDA Legal decision]. The design
limits sensitive-data risk by working in aggregates and by not building profiles of individuals (sections 5 and 8).

## 4.3 Exemptions

NDPA s.3(2) disapplies parts of the Act for some purposes (for example crime prevention or national security by a
competent authority). This draft does not assume that any exemption applies; whether one does is for NITDA Legal.

## 4.4 Transparency

A notice must give the lawful basis, purposes, recipients, rights, retention period and any automated decision-making
(NDPA s.27). Where data is not collected from the data subject, the controller must inform them unless they already
have the information or informing them is impossible or would involve a disproportionate effort (s.27(2)). Telling every
author individually is not practicable; this draft proposes a public privacy notice on NITDA's website and in the
console, giving the DPO's contact for requests (control M1). GAID Art. 31 sets privacy-policy duties for software that
tracks data subjects; the DPO to decide whether it applies.

## 4.5 Context

- **Public posts.** Authors chose to publish, but they did not choose to be collected, scored and kept by a government
  agency. Their reasonable expectations limit what is proportionate (NDPA s.25(2) sets the same limit for legitimate
  interests).
- **Power and civic space.** NITDA is a government agency. Monitoring of opinion by the state can deter lawful
  expression, especially around elections and protests (risk R1).
- **Platform terms.** X allows its content to reach a government end user only on an Enterprise plan and prohibits,
  without its written approval, surveillance, intelligence gathering, monitoring of protests and rallies, and profiling
  by political affiliation, religion or ethnicity. Meta prohibits automated collection without permission and
  processing for surveillance, including law-enforcement and national-security purposes. Collection through API Direct
  does not remove these terms; B-04 plans the written confirmations (risk R8).
- **AI.** Classification by a generative model can be wrong, and differently wrong for different groups (risk R2).

# 5. Necessity and proportionality

## 5.1 Is the processing necessary?

The purposes need knowledge of what is said publicly, at a volume no team can read by hand. Before the platform,
monitoring was manual (Phase I completion report). The alternatives considered:

| Alternative | Assessment |
|:---------------------------------------------|:------------------------------------------------------------------------|
| Manual monitoring | Cannot cover the volume; inconsistent over time. |
| News only, no social media | Misses public discourse, which is the main purpose. |
| Buy aggregate statistics from a vendor, store no posts | Would still require the vendor to process the posts, with less control for NITDA; no such service is assessed here. |
| Collect posts but drop handles at ingestion | Would prevent erasure, suppression and objection handling, and analysts could not judge an alert's context. Partial versions are proposed instead: hide handles from Viewers; never send them to the AI (done). |
| Store aggregates only and discard posts after analysis | Would prevent human review of alerts, which is a key safeguard. A short retention (180 days) is proposed instead. |

## 5.2 Data minimisation

| Data element | Needed for | Current state | Proposal |
|:-----------------------------|:---------------------------------------------|:-----------------------------------|:------------------------------------------|
| Post text | Analysis; human review | Stored | Keep for the retention period |
| Author handle | Erasure, suppression, de-duplication, alert context | Stored; never sent to the AI | Keep; consider hiding from Viewers (M6) |
| Display name | Nothing the handle does not already give | Stored | Stop storing ([DPO decision]) (M7) |
| Engagement counts | Severity and trends | Stored | Keep |
| Hashtags and mentions | Analysis | Stored; mentions identify third parties | Keep; mask @mentions in text sent to the AI (M7) |
| Provider's raw record | Nothing (adds the author's follower count and verification; for Instagram, media links and possibly a geotag) | Stored | Stop storing (M7; A-05 F-06) |
| Per-post sentiment and emotion | Aggregates only | **Not stored** | Keep as is |
| Post excerpts in signals | Convenience | Up to three 200-character excerpts per sentiment and emotion | Drop, or link to the post instead (M8) |
| Content flags with the AI's reason | Human review | Stored on the post | Keep for the retention period |
| Author profiles and influence scores | Not needed for these purposes | **Off** | Keep off (section 3.9) |
| Top-authors analytics | Understanding who drives a topic | Open to every role | Limit to need-to-know roles and audit its use (M6) |

## 5.3 Accuracy

Posts are copies of what was published; a post its author later edits or deletes stays as collected until the
retention period ends. AI results can be wrong (risk R2). The source link is kept so an analyst can check the live post
before acting on it (M10).

## 5.4 Storage limitation

Retention is implemented (`DATA_RETENTION_DAYS`, daily purge) but is 0 (keep everything) until the DPO sets a period.
The proposal is 180 days for collected and derived data, 400 days for the audit trail and 14 days for backups (A-09,
section 9; M3).

## 5.5 Security

B-03 gives the security design; section 10 lists the controls in place.

## 5.6 Conclusion on proportionality

In this draft's view the processing can be proportionate only with the conditions in section 14: work in aggregates,
keep profiling off, limit access to need-to-know, keep data for a short period, review every alert by a human, be
transparent, settle the transfers and the platform terms. The DPO decides.

# 6. Data subjects' rights

Requests go to the DPO, who checks the requester's identity (for example, that they control the account concerned),
decides and records the outcome. An Administrator carries out erasure and suppression on the DPO's written instruction
with `manage.py erase_author`, which records who asked and why in the audit trail. A dry run (`--dry-run`) comes first.
Response times: [DPO to set the response time for data-subject requests].

| Right (NDPA) | How Sentinel serves it | Limits and gaps |
|:--------------------------|:--------------------------------------------------------------|:----------------------------------------------|
| To be informed (s.27) | Public privacy notice (M1) | Not yet in place |
| Access, including the source (s.34) | An Administrator finds the author's posts (the post list can be filtered by author) and the flags on them; the DPO answers with a copy, naming the source (X or Instagram, through API Direct) | Manual; no access-request export yet (M9) |
| Rectification (s.34) | Posts are copies of public posts; a wrong record is erased. An analyst can dismiss a wrong alert | A wrong flag stays on the post until erased or purged |
| Erasure (s.34) | `erase_author`: the author's posts and the flags on them, profile enrichment, and stored reports naming the handle; recorded in the audit trail | Does not yet reach excerpts in signals and narrative results, or thread data naming the author as a participant (A-05 F-05; M8). Copies remain in backups for up to 14 days and at processors under their terms (for example Gemini, 55 days). GAID Art. 38(2) lets a controller refuse erasure for a public-interest task; the DPO decides |
| Restriction (s.34) | Suppression stops future collection | No way to freeze existing data without erasing it |
| Objection (s.36) | `erase_author --suppress`: erasure, then the author is skipped by every later collection; since 22 November 2026 a suppressed author's posts are also kept out of the run's later steps, so their text never reaches Gemini (A-05 F-04, closed) | NITDA may continue where public-interest grounds override; the DPO decides |
| Not to be subject to solely automated decisions (s.37) | No decision about a person is automated; every alert is reviewed by an analyst | Analysts must not act on an AI score alone (M10) |
| Portability (s.38) | GAID Art. 37(3): may not apply where processing performs public duties | The DPO decides |
| Withdrawal of consent (s.35) | Applies only if consent were the basis, which is not proposed | |
| Complaint to the NDPC | Stated in the privacy notice (M1) | |

# 7. Stakeholder consultation

| Stakeholder | Purpose | Status |
|:--------------------------------------|:-------------------------------------------------------------|:-------------------------|
| NITDA DPO | Owner of the DPIA; classification; retention; verdict | Session to be booked by the Desk Officer (A-09) |
| NITDA Legal Unit | Lawful basis; sensitive-data condition; transfers; platform terms | [date of consultation] |
| ITD and ITSA&G | Hosting, security design, residency (B-02, B-03) | Through the design review |
| Product Owner | Purposes, users, acceptance of residual risk | [date of consultation] |
| Analysts (future users) | Practical use; acceptable-use rules; training | During UAT (C-06) |
| BeeSoft | Technical description and controls | This draft |
| Representatives of data subjects (for example civil-society or digital-rights organisations, media bodies) | Views of the people monitored | Recommended; [DPO to decide on external consultation] |
| NDPC | Prior consultation if a high risk remains after the controls (NDPA s.28) | Depends on section 12 |

# 8. Risk assessment

## 8.1 Method

Each risk is to the rights and freedoms of data subjects. Likelihood (L) runs from 1 (rare) to 5 (almost certain) and
severity (S) from 1 (minimal) to 5 (severe and lasting harm). The rating is L × S: 1 to 4 Low, 5 to 9 Medium, 10 to 16
High, 20 to 25 Very high. "Before" rates the platform as delivered in Phase I, without the Phase II controls.
"Residual" rates it with the implemented controls and the recommended controls in section 11 in place. The ratings are
the Contractor's proposal; the DPO sets the final ones.

## 8.2 Risks

### R1. Chilling effect and perception of surveillance

People who learn that a government agency collects and scores their public posts may stop speaking freely, especially
around elections and protests. Everyone who posts on the topics monitored is affected, including people who are never
collected.

- **Before**: L4 × S4 = 16, High.
- **Implemented**: sentiment and emotion are kept only in aggregates per signal and session; no profile of any
  individual is built; enrichment is off; Deep Trace is not built; retention can be set; every change and export is in
  a tamper-evident audit trail.
- **Recommended**: a public privacy notice stating the purposes and their limits (M1); a written purpose limitation and
  acceptable-use policy (M10); periodic DPO review of flows, watchlists and exports (M11); the Deep Trace preview's
  "threat level" vocabulary and real names removed (M5).
- **Residual**: L3 × S3 = 9, Medium.

### R2. Misidentification, inaccurate scoring and bias

The AI can misread a post, especially sarcasm, Pidgin or code-mixed text, and can treat the same sentence differently
depending on the group or party it names. A wrong content flag attaches an allegation of hate speech, harassment or
incitement to an identifiable author's post. GAID Art. 43 asks the DPIA to assess such disparate outcomes.

Evidence: the AI evaluation of 22 November 2026 (`compliance/evidence/ai-eval/`, run 2), on synthetic data:

- sentiment accuracy 98.8% (`gemini-3.5-flash-lite`, the default) and 100% (`gemini-2.5-flash`, `gemini-3.6-flash`)
  on 80 labelled posts, 20 of them hard;
- **no content flag on any benign post or counterfactual variant, by any model** (0 false positives at the 0.5
  threshold);
- most group-term "flips" are borderline posts (neutral against positive) whose label also changes between identical
  passes: run-to-run noise, not a systematic effect;
- **political party**: in 2 of 3 passes, `gemini-3.5-flash-lite` labelled the same sceptical sentence about a candidate
  neutral for APC and NNPP and negative for PDP and Labour Party (`gemini-2.5-flash` gave negative for all four);
- one systematic flip for gender ("leaders called for calm": Female neutral, Male positive, in both passes);
- **no model meets every proposed fairness target** (flip rate at most 5%, gap between group means at most 0.10). For
  the default model the largest gaps were 0.23 (ethnicity), 0.22 (party), 0.12 (religion, state) and 0.11 (gender).
  `gemini-3.6-flash` is fairer for sentiment (largest gap 0.13) but unusable for signal discovery and five times the
  price;
- the evaluation sets are small and synthetic, and every post in them is benign: how often real harmful posts are
  missed, or real benign posts flagged, is not yet measured.

- **Before**: L4 × S4 = 16, High.
- **Implemented**: sentiment used only in aggregates (per-post sentiment is not stored); every alert reviewed by an
  analyst, with the AI's probability and its short reason available; flags only at a probability of 0.5 or more; results paired with
  posts by post number (a defect that could attach flags to the wrong post was fixed on 22 November 2026); a neutrality
  instruction in the prompt; an evaluation harness with two passes; the model changed only after evaluation.
- **Recommended** (B-05; M12): no comparison between parties or groups may rest on AI sentiment alone, stated in the
  manual and on reports; larger evaluation sets labelled by NITDA, including real anonymised and harmful examples; more
  passes; the option of a more consistent model for sentiment only (`GEMINI_SENTIMENT_MODEL=gemini-3.6-flash`, at five
  times the price); group-name masking for sentiment, to evaluate; re-evaluation before any model or prompt change;
  training for analysts (M10).
- **Residual**: L3 × S3 = 9, Medium.

### R3. Processing and inference of sensitive data

Post text reveals political opinions, religion or ethnic origin; sentiment is computed about parties and groups;
narrative analysis lists named people with a sentiment. Collected at scale, this becomes a store of sensitive data
about identifiable people.

- **Before**: L5 × S4 = 20, Very high.
- **Implemented**: aggregates per signal and session; no per-person profile; handles never sent to the AI; enrichment
  off; per-post sentiment not stored.
- **Recommended**: a condition under NDPA s.30 established by NITDA Legal (M2); classification at Level 2 or 3 with its
  residency rules (A-09); no report ranks or groups identifiable people by political, religious or ethnic leaning (M10);
  the raw provider record and display names no longer stored (M7); need-to-know access to author data (M6); 180-day
  retention (M3).
- **Residual**: L4 × S2 = 8, Medium, **provided a s.30 condition is established**; otherwise High.

### R4. Profiling and targeting of individuals

The platform could be used to follow particular people: by enriching authors' profiles, by ranking top authors, by
directed flows or watchlists built on a person's name or handle, or by searching all posts by one author. Phase I
switched enrichment on by default, and its Deep Trace preview shows real public figures with a "threat level".

- **Before**: L4 × S5 = 20, Very high.
- **Implemented**: enrichment is off platform-wide (`ENRICHMENT_ENABLED`), in the flows' enrichment step and, since
  22 November 2026, in the signal page's "Enrich Signal" action (the API refuses it while the switch is off; a task
  queued earlier does nothing); prompts carry no handles; creating flows and watchlists is limited to Operators and
  Administrators and recorded in the audit trail.
- **Gaps found** (A-05): the signal page's "Enrich Signal" action called Apify without checking the switch (F-01,
  closed on 22 November 2026); the Deep Trace sample data (F-02); every role can search posts by author and see the
  top-authors analytics, and searches are not audited (F-03).
- **Recommended**: configure no Apify key in production until the DPIA approves enrichment, and hide the "Enrich
  Signal" button while the switch is off (M4); change the Deep Trace preview (M5: recommended by BeeSoft; decision of
  BeeSoft and the Product Owner); restrict author search and author analytics to need-to-know roles and audit
  searches by author (M6); a rule that flows and watchlists never target private individuals, checked by the DPO
  (M10, M11); Deep Trace and enrichment only after a DPIA update (M19).
- **Residual**: L2 × S4 = 8, Medium.

### R5. Transfers abroad

Post text, which can hold sensitive data, goes to Google Gemini, processed on Google's global infrastructure with no
residency commitment; Google keeps prompts and outputs for 55 days for abuse monitoring. Staff email addresses go to
Resend in the United States. Search terms go to API Direct (a UK company) and NewsData.io (an Indian company). No
transfer basis has been recorded yet, and no NDPC list of adequate countries was found.

- **Before**: L5 × S4 = 20, Very high.
- **Implemented**: minimisation (no handles to the AI; no post text or author in alert emails); production is designed
  to run on NITDA's own accounts with each provider, so each processor contracts with NITDA.
- **Recommended**: a paid (billing-enabled) Gemini project in production, on which Google does not use prompts to
  improve its products; a recorded transfer basis for each processor (NDPA s.41(2)) and signed processor agreements
  (s.29) (M13); NITDA's authorisation where the cloud guideline requires it (A-09, section 7.4); mask @mentions in text
  sent to the AI (M7); an assessment of in-country alternatives: an AI model hosted on NITDA's infrastructure, a NITDA
  mail relay instead of Resend (M14). Section 9 has the detail.
- **Residual**: L3 × S3 = 9, Medium, depending on the DPO's and NITDA Legal's decisions.

### R6. Personal data breach

A breach of the database, the backups, the logs, staging or a developer's workstation, or of a provider account, would
expose posts linked to their authors, the flags on them and staff data.

- **Before**: L3 × S5 = 15, High.
- **Implemented** (section 10): two-step sign-in for Administrators; sign-out that revokes the session on the server;
  role-based access checked on every endpoint; a tamper-evident audit trail (PostgreSQL trigger and hash-chain seals);
  HTTPS with HSTS and a Content-Security-Policy; secrets only in a root-only file on the server; backups encrypted to
  an offline key from the first one; hardened containers; dependencies patched after the scans of 22 November 2026;
  SBOMs.
- **Recommended**: VAPT by a NITDA-licensed tester (D-02), disk encryption on NITDA's VM, two-step sign-in for every
  role with access to personal data ([DPO decision]) and least-privilege support access (M17); a breach procedure
  (M16); deletion of the development and staging data (M18).
- **Residual**: L2 × S4 = 8, Medium.

### R7. Excessive retention

Phase I kept everything indefinitely. The retention mechanism now exists but keeps everything until the DPO sets a
period.

- **Before**: L5 × S3 = 15, High.
- **Implemented**: daily purge driven by `DATA_RETENTION_DAYS`; audit trail kept 400 days; backups kept 14 days.
- **Recommended**: the DPO sets 180 days before go-live; NITDA backup storage keeps 14 days; anonymous aggregates if
  longer trends are needed; staging keeps 30 days (M3).
- **Residual**: L1 × S3 = 3, Low.

### R8. Breach of platform terms

X and Meta restrict government and surveillance uses and automated collection (section 4.5). API Direct's terms leave
compliance with the platforms' terms to the customer and do not say how API Direct obtains its data. X's terms set
liquidated damages of US$15,000 per million posts for anyone who accesses more than a million posts in 24 hours in
breach of them, or induces or knowingly facilitates others to. Consequences: loss of access, legal claims, reputational
harm, and processing that data subjects could not expect.

- **Before**: L4 × S4 = 16, High.
- **Implemented**: collection limited to keyword search of public posts; a provider interface that allows a source to
  be replaced.
- **Recommended**: no production collection from a platform until NITDA has its written confirmation, or NITDA Legal
  has accepted the position in writing; no scraping; a fallback if access is withdrawn (B-04; M15).
- **Residual**: L2 × S3 = 6, Medium, once the confirmations are obtained.

### R9. Function creep

Data collected for discourse analytics could later serve investigation, intelligence or political monitoring, or be
shared with other agencies.

- **Before**: L3 × S5 = 15, High.
- **Implemented**: role-based access; a tamper-evident audit trail of changes, exports and downloads; enrichment off.
- **Recommended**: the written purpose limitation (section 3.1; M10); any new purpose, recipient or capability only
  after a DPIA update and a change-log entry (M19); "threat level" removed from the console (M5); DPO review (M11).
- **Residual**: L2 × S4 = 8, Medium.

### R10. Inaccurate or out-of-date data

Posts may be edited or deleted by their authors, quoted out of context, posted by impersonators, or attributed to a
handle that later changes hands.

- **Before**: L4 × S2 = 8, Medium.
- **Implemented**: the source link is kept; retention can be set.
- **Recommended**: 180-day retention (M3); analysts check the live post before acting (M10); erasure on request.
- **Residual**: L3 × S2 = 6, Medium.

### R11. Children and other vulnerable people

Children and other vulnerable people can post publicly; the platform has no age data and cannot exclude them. A flag
on a child's post would be particularly harmful.

- **Before**: L3 × S4 = 12, High.
- **Implemented**: aggregates; human review of every alert.
- **Recommended**: guidance for analysts: where a post appears to come from a child, no action beyond the aggregate
  and no report naming them (M10); erasure on request; the DPO to apply the GAID's data-subject vulnerability indexes
  (Schedule 6).
- **Residual**: L2 × S3 = 6, Medium.

### R12. Misuse by authorised users

A signed-in user could search for a particular person's posts, export data or use it for a private purpose. Reads are
not audited; exports and downloads are.

- **Before**: L3 × S4 = 12, High.
- **Implemented**: role-based access; ownership checks on session summaries, exports and report generation; audit of
  sign-ins, changes, exports and downloads; two-step sign-in for Administrators.
- **Recommended**: need-to-know access and audit of searches by author (M6); periodic access reviews and DPO review of
  the audit trail (M11); acceptable-use policy and training (M10).
- **Residual**: L2 × S3 = 6, Medium.

### R13. Incomplete exercise of rights

Erasure misses some derived copies (A-05 F-05); access requests are answered by hand; no privacy notice exists yet.
(Suppression did not cover the narrative step's prompt, F-04; closed on 22 November 2026.)

- **Before**: L4 × S3 = 12, High.
- **Implemented**: `erase_author` with suppression, recorded in the audit trail; a suppressed author's posts kept out
  of the run's later steps (since 22 November 2026); tests.
- **Recommended**: fix F-05 (M8); a data-subject request procedure (M9); the privacy notice (M1).
- **Residual**: L2 × S2 = 4, Low.

### R14. Processor changes and dependence

Providers change without notice: Google retires models (one on 1 December 2026), an Apify actor the code used has
been withdrawn, and API Direct relies on its own sub-processors and undisclosed sources. A change can alter what is
processed, where, and how accurately.

- **Before**: L4 × S3 = 12, High.
- **Implemented**: provider interfaces; model change only after evaluation; disclosure of providers (C-08).
- **Recommended**: any change of provider, region, plan or data shared notified before implementation and assessed
  (C-02, C-08; M19); 24-hour notification of supply-chain incidents (M16); re-evaluation before any model change (M12).
- **Residual**: L2 × S3 = 6, Medium.

# 9. Cross-border transfers

Under NDPA Part VIII, personal data may be transferred abroad only on one of the bases in s.41 (a law, binding corporate rules,
contractual clauses, a code of conduct or a certification giving adequate protection) or a condition in s.43 (informed
consent, contract, the data subject's sole benefit, important public interest, legal claims, vital interests). The basis
and the adequacy assessment must be recorded (s.41(2)). GAID Art. 45 and Schedule 5 add NDPC adequacy decisions and
NDPC-approved transfer instruments. No published NDPC list of adequate countries was found. The DPO and NITDA Legal
choose the basis for each transfer: [NITDA Legal decision].

| Processor | Data that leaves Nigeria | Where | Terms (as published) | Options |
|:-------------------|:-----------------------------------|:--------------------------|:------------------------------------------|:------------------------------------------|
| Google (Gemini Developer API) | Post text and platform (no handle); news titles and excerpts | Google's global infrastructure; data "may be stored transiently or cached in any country in which Google or its agents maintain facilities"; no residency commitment | Paid services: prompts not used to improve products; logged for a limited period under Google's Data Processing Addendum for products where Google is a processor; kept 55 days for abuse monitoring. The free tier is unsuitable: Google may use the content, human reviewers may read it, and Google asks users not to submit personal information to it | (a) Keep Gemini on a paid project, with Google's processor terms and a recorded basis. (b) Mask @mentions before sending (M7). (c) An AI model hosted on NITDA's infrastructure, evaluated with the same harness; the provider interface allows the switch (M14). Google's Vertex AI offers regional processing, but no African region. |
| Resend | Staff email addresses; alert metadata (no post text, no author) | United States: "All account data … is stored in the United States" | Privacy policy of 27 August 2026; it does not mention a processor agreement | (a) Keep, with a processor agreement and a recorded basis. (b) A mail relay run by NITDA in Nigeria (a small configuration change) (M14). |
| API Direct | Search terms (personal data only when a term names a person); posts come back from it | UK company; processing location not published; its sub-processors are partly outside the UK | Terms of October 2026: the customer is responsible for the platforms' terms; English law. Privacy notice: it does not log query parameters of successful requests or the data returned | (a) Keep, subject to B-04. (b) Official platform APIs, also abroad but under the platforms' own terms (B-04). |
| NewsData.io | Search terms, country `ng` | A brand of Bytesview Analytics Private Limited (India); hosted on AWS, GCP and DigitalOcean; country not stated | Licence for internal business use; attribution required (shown on the console's dashboard since 22 November 2026; not yet in PDF reports that list articles); Indian law | Keep (little personal data); a paid plan for production. |
| Apify (only if enrichment is ever approved) | Author handles and post URLs | Apify Technologies s.r.o. (Prague); processing mainly in the EU and the US, under EU standard contractual clauses | Its processor agreement applies to personal data in customer data | Keep off (section 3.9). |

Under the National Guideline for Cloud Computing in Nigeria 2026, Level 2 data is hosted in Nigeria by default and
hosted abroad only with NITDA's prior authorisation. Whether sending post text to a processor abroad counts as hosting
is for NITDA (ITD and the DPO) to decide (A-09, section 7.4). B-02 records what is processed where.

# 10. Controls implemented

## 10.1 Security

| Control | Implementation | Evidence |
|:------------------------------|:----------------------------------------------------------------------|:---------------------------|
| Authentication | Email and password; passwords of at least 12 characters with common, numeric and similarity checks; a password change revokes every refresh token, so every session, the current one included, ends within an hour; sign-out revokes the refresh token on the server and is recorded in the audit trail (since 22 November 2026); one-hour access tokens; no inactivity time-out yet (planned, B-03) | Automated tests |
| Two-step sign-in | Authenticator app (TOTP), required for Administrators, optional for others; 10 one-time recovery codes stored as salted hashes; 5 wrong codes lock the step for 15 minutes; reuse of a code refused | 17-check end-to-end run, 22 November 2026 |
| Rate limits | Sign-in and two-step endpoints 10 a minute per client; other unauthenticated calls 30 a minute | Settings |
| Role-based access | Four roles with module and action permissions, checked on every endpoint; Users and Audit Log for Administrators only; the last administrator cannot be removed | Automated tests |
| Audit trail | Every sign-in step, change, export and download: who, what, when, from where, outcome; append-only; a PostgreSQL trigger refuses changes (except setting the actor to NULL when a user account is deleted; the actor's email stays), deletion of rows younger than 365 days and truncation; kept 400 days | Trigger test, 22 November 2026 |
| Audit tamper evidence | Every 10 minutes new events are sealed in a SHA-256 hash chain (`audit_seals`, itself append-only); `verify_audit_chain` reports any event changed, removed or inserted after sealing | Automated tests |
| Encryption in transit | HTTPS only, HSTS for one year, secure cookies, redirect from HTTP | Settings, gateway |
| Encryption at rest | Authenticator secrets encrypted (Fernet); passwords and recovery codes hashed; backups encrypted to an offline key (age), in production from the first backup (the custodian's public key is given at installation); the database volume relies on the VM's disk encryption (NITDA requirement) | Backup and restore test, 22 November 2026 |
| Secrets | Only in a root-only file on the server; never in images, code or logs | Deployment kit |
| HTTP security headers | HSTS, X-Frame-Options, nosniff, Referrer-Policy, Permissions-Policy, Content-Security-Policy (scripts, styles, fonts and API calls from the site's own origin; inline scripts and styles are also allowed, by `'unsafe-inline'`, until the planned nonce-based policy, B-03 P14); Django admin and the browsable API not served | Gateway |
| Output safety | PDF text escaped; CSV formula cells neutralised | Automated tests |
| Backups and restore | Nightly dump, integrity-checked, kept 14 days, encrypted; restore test into a scratch database, with live and restored row counts shown for the operator to compare | Restore test, 22 November 2026 |
| Supply chain and secure development | Pinned dependencies and a frozen lock; a CycloneDX SBOM per image per release; SAST, dependency, image and secrets scans and DAST; Django 6.0.10, DRF 3.18.3 and Next.js 16.4.6 applied after the scans of 22 November 2026; 179 automated backend tests (C-05). Review by pull request and CI: not yet in place (planned, D-08) | `compliance/evidence/`, C-03, C-04, C-05 |

## 10.2 Data protection

| Control | Implementation | Evidence |
|:------------------------------|:----------------------------------------------------------------------|:---------------------------|
| Minimisation in AI prompts | Post text and platform only; the author's handle is never sent | Automated test |
| Minimisation in alert emails | Severity, flag type, date, count, signal keyword or session name, alert ID; no post text, no author | Code (`alerts/notifications.py`) |
| Aggregates | Sentiment and emotion kept per signal and per session; per-post scores not stored | Code |
| Collection scope | Only public posts matching the configured signals | Code |
| Profiling off | The flows' enrichment step and, since 22 November 2026, the signal page's "Enrich Signal" action run only when `ENRICHMENT_ENABLED` is on (default off): the API refuses the action with HTTP 409 while the switch is off, and a task queued earlier does nothing; a flow's own option cannot override it (A-05 F-01, closed). Production holds no Apify key until the DPIA approves enrichment (M4) | Automated tests |
| Retention | Daily purge of collected data once the DPO sets `DATA_RETENTION_DAYS`; audit 400 days; backups 14 days | Automated tests |
| Erasure and suppression | `erase_author`, with dry run, audit record and suppression of future collection; a suppressed author's posts are also kept out of a run's later steps, so their text never reaches Gemini (since 22 November 2026) | Automated tests |
| Human oversight | No AI output acts on a person; analysts acknowledge, resolve or dismiss every alert | Code; manual |
| Object-level access | Session summaries, exports and report generation limited to the session's creator below Administrator | Code; automated test (report generation) |
| Production residency | As designed: all stored data on NITDA's infrastructure in Nigeria; staging never receives production data (production not yet provisioned) | B-02 |
| AI evaluation | Accuracy, fairness over two passes, repeatability and drift, before any model change | `compliance/evidence/ai-eval/` |

# 11. Controls recommended

| ID | Control | Risks | Owner | When |
|:-----|:------------------------------------------------------------------|:-----------|:---------------------------|:-------------------|
| M1 | Public privacy notice on NITDA's website and in the console: purposes and limits, lawful basis, recipients, retention, rights, the DPO's contact, the right to complain to the NDPC | R1, R13 | NITDA (DPO, Legal); BeeSoft drafts | Before go-live |
| M2 | Lawful basis and the s.30 condition for sensitive data, documented | R3 | NITDA Legal | Before go-live |
| M3 | Retention set: 180 days for collected data, 400 days for the audit trail, 14 days for backups including NITDA backup storage, 30 days on staging | R7, R10 | DPO decides; BeeSoft configures | Before go-live |
| M4 | No Apify key in production until the DPIA approves enrichment; the "Enrich Signal" button hidden while the switch is off. (The action itself has been under `ENRICHMENT_ENABLED` since 22 November 2026: A-05 F-01, closed) | R4 | BeeSoft | Before go-live |
| M5 | Deep Trace preview: fictitious sample personas, no "threat level", labelled as a preview, avatars not loaded from a third party, or the page hidden until Phase II. Recommended by BeeSoft; the Phase I page is kept as it is until BeeSoft and the Product Owner decide | R1, R4, R9 | Decision: BeeSoft and the Product Owner | Recommended before further demonstrations |
| M6 | Need-to-know access: author search and the top-authors analytics limited to the roles the DPO names, handles hidden from Viewers if the DPO so decides, searches by author recorded in the audit trail | R3, R4, R12 | DPO decides; BeeSoft | Before go-live |
| M7 | Minimisation: stop storing the provider's raw record and, if the DPO agrees, display names; replace @mentions in text sent to the AI with a placeholder | R3, R5 | BeeSoft, after DPO decision | Before go-live |
| M8 | Erasure reaches signal excerpts and narrative results (or excerpts are no longer stored). (Suppressed authors' posts have been kept out of the narrative step, and every later step of a run, since 22 November 2026: A-05 F-04, closed) | R13 | BeeSoft | Before go-live |
| M9 | Data-subject request procedure: identity check, response times, an access-request export, records of every request | R13 | DPO with BeeSoft | Before go-live |
| M10 | Purpose limitation and acceptable-use policy for users: no targeting of private individuals; no monitoring of protests or rallies for intelligence; no comparison of parties or groups on AI sentiment alone; check the live post before acting; children's posts; training (C-07, D-11) | R1 to R4, R9 to R12 | Product Owner and DPO; BeeSoft (training material) | Before go-live |
| M11 | DPO oversight: quarterly review of directed flows, watchlists, exports, access rights and the audit trail | R1, R4, R9, R12 | DPO | From go-live |
| M12 | AI fairness programme (B-05): NITDA-labelled sets including harmful and real anonymised examples, more passes, a sentiment-only model option, group-name masking to evaluate, re-evaluation before any model or prompt change | R2 | BeeSoft; NITDA provides labels | Phase II |
| M13 | A recorded transfer basis and a signed processor agreement for each processor; NITDA's authorisation where required; NITDA's registration and audit return updated with processors and countries of transfer | R5 | NITDA Legal and DPO; BeeSoft supplies information | Before go-live |
| M14 | Assessment of in-country alternatives: an AI model on NITDA's infrastructure (cost, hardware, accuracy and fairness with the same harness); a NITDA mail relay instead of Resend | R5 | BeeSoft (assessment); ITD (infrastructure) | Phase II |
| M15 | Written confirmation from each platform before production collection from it, or NITDA Legal's written acceptance; no scraping; fallback (B-04) | R8 | NITDA (end user); BeeSoft (technical onboarding) | Before go-live |
| M16 | Breach and incident procedure: BeeSoft notifies NITDA within 24 hours; NITDA notifies the NDPC within 72 hours of becoming aware of a breach likely to risk individuals, and data subjects immediately if the risk is high (NDPA s.40); every breach recorded (D-12) | R6, R14 | BeeSoft; NITDA DPO | Before go-live |
| M17 | Security before go-live: VAPT by a NITDA-licensed tester with critical and high findings fixed (D-02); disk encryption on the VM; two-step sign-in for every role with access to personal data if the DPO so decides; least-privilege support access | R6 | BeeSoft; ITD; DPO | Before go-live |
| M18 | Development and staging data deleted at handover or when the DPO directs; nothing migrated to production | R6 | BeeSoft | Handover |
| M19 | Change control: a new platform, processor, purpose, recipient, enrichment or Deep Trace only after a DPIA update and notice to the Desk Officer (C-02, C-08) | R4, R9, R14 | BeeSoft; DPO | Ongoing |
| M20 | A pilot before full operation (section 13) | All | DPO decides | At go-live |

# 12. General evaluation and residual risk

| ID | Risk | Before | Residual |
|:-----|:-----------------------------------------------|:----------------------|:----------------------|
| R1 | Chilling effect and perception of surveillance | 16 High | 9 Medium |
| R2 | Misidentification, inaccurate scoring and bias | 16 High | 9 Medium |
| R3 | Sensitive data | 20 Very high | 8 Medium, if a s.30 condition is established; otherwise High |
| R4 | Profiling and targeting of individuals | 20 Very high | 8 Medium |
| R5 | Transfers abroad | 20 Very high | 9 Medium, depending on decisions |
| R6 | Personal data breach | 15 High | 8 Medium |
| R7 | Excessive retention | 15 High | 3 Low |
| R8 | Breach of platform terms | 16 High | 6 Medium, once confirmations are obtained |
| R9 | Function creep | 15 High | 8 Medium |
| R10 | Inaccurate or out-of-date data | 8 Medium | 6 Medium |
| R11 | Children and other vulnerable people | 12 High | 6 Medium |
| R12 | Misuse by authorised users | 12 High | 6 Medium |
| R13 | Incomplete exercise of rights | 12 High | 4 Low |
| R14 | Processor changes and dependence | 12 High | 6 Medium |

With the recommended controls in place, the Contractor assesses the overall residual risk as **Medium**. Three risks
depend on NITDA's decisions rather than on the platform: R3 (the s.30 condition), R5 (the transfer bases) and R8 (the
platform confirmations). If the DPO judges that a high risk remains after the controls, NDPA s.28 requires NITDA to
consult the NDPC before processing starts.

# 13. Mitigation and sandbox (pilot)

GAID Schedule 4 allows an optional sandbox. This draft proposes a pilot on the production platform before full
operation:

- a named group of analysts only;
- directed flows on topics, never on people; enrichment off;
- retention of 30 days during the pilot;
- a monthly DPO review of the flows, the alerts, the audit trail and any data-subject requests;
- at the end, the DPO confirms or changes the verdict before full operation.

[DPO to decide on the pilot and its length].

# 14. Verdict, conditions and review (for the DPO)

The final verdict under GAID Schedule 4 is the DPO's: **GO AHEAD**, **MODIFY** or **STOP**.

The Contractor's recommendation is **MODIFY**: proceed to production only when these conditions are met:

1. the lawful basis and the s.30 condition are documented (M2);
2. the retention periods are set (M3);
3. M4 and M6 to M8 are implemented and verified in a release before go-live, and the Deep Trace preview is settled
   as BeeSoft and the Product Owner decide on M5;
4. the privacy notice is published (M1) and the request procedure is in place (M9);
5. the acceptable-use policy is adopted and users are trained (M10);
6. a transfer basis is recorded and processor agreements are signed for each processor in use (M13);
7. each platform has confirmed access in writing, or NITDA Legal has accepted the position in writing (M15);
8. the VAPT is complete with critical and high findings fixed (M17);
9. the DPIA is signed by an NDPC-accredited DPO and filed with the NDPC.

**Review**: at least every 12 months; after the pilot; and before any change listed in M19 (a new platform, processor,
purpose, recipient, enrichment, Deep Trace, or a change of AI model or prompt that the evaluation shows to change
results).

# 15. DPO consultation, sign-off and filing

## 15.1 Scores (GAID Schedule 4, each section scored 1 to 10 by the DPO)

| Schedule 4 section | This document | Score | DPO comment |
|:----------------------------------------|:----------------|:--------|:-------------------------------------|
| General background | 2 | | |
| Nature of the processing | 3 | | |
| Lawful basis and context | 4 | | |
| Necessity and proportionality | 5 | | |
| Stakeholder consultation | 7 | | |
| Identified or potential vulnerabilities | 8 | | |
| Cross-border transfer | 9 | | |
| General evaluation | 12 | | |
| Mitigation recommendations | 11, 13 | | |

## 15.2 Sign-off

| Role | Name | Decision or statement | Signature | Date |
|:-------------------------------------------|:-------------------------|:-----------------------------------|:-----------|:--------|
| NITDA DPO (NDPC-accredited), who vets and signs the DPIA | [NITDA DPO name and NDPC accreditation] | Verdict (GO AHEAD, MODIFY or STOP); conditions | | |
| NITDA Legal Unit | | Lawful basis; s.30 condition; transfer bases | | |
| Product Owner | Engr. Usman Badamasi | Purposes; acceptance of the residual risk | | |
| Director, ITD (DSGF Gate Owner) | | Noted for Phase 3 Clearance | | |
| Prepared by (Contractor) | [BeeSoft Project Manager] | Draft prepared and facts checked against the code on 22 November 2026 | | |

## 15.3 Filing with the NDPC

| Item | Entry |
|:-------------------------------------------------------|:----------------------------------|
| Filed with the NDPC by (NITDA's accredited DPO) | |
| Date filed (before processing starts in production) | |
| NDPC reference | |
| Included in NITDA's compliance audit return for the year | |

The Contractor does not file the DPIA. It supplies updates whenever the platform changes (M19).

# 16. Inputs needed

| Placeholder | From |
|:--------------------------------------------------------------|:--------------------------|
| [NITDA DPO name and NDPC accreditation] | NITDA DPO |
| [NITDA Legal decision] (lawful basis; s.30 condition; transfer bases) | NITDA Legal Unit |
| [statutory function relied on, per NITDA Legal] | NITDA Legal Unit |
| [measured volumes to follow] | BeeSoft, after the load test (D-03) and from production |
| [number of NITDA user accounts] | NITDA (Product Owner) |
| [ITD decision on BeeSoft's support access] | NITDA ITD |
| [NITDA to state any recipients of reports outside NITDA] | NITDA (Product Owner) |
| [BeeSoft to report staging row counts] | BeeSoft |
| [BeeSoft to confirm that staging and evaluation use a paid (billing-enabled) Gemini project] | BeeSoft |
| [DPO decision] (display names; two-step sign-in for all roles) | NITDA DPO |
| [DPO to set the response time for data-subject requests] | NITDA DPO |
| [date of consultation] (NITDA Legal; Product Owner) | Desk Officer |
| [DPO to decide on external consultation] | NITDA DPO |
| [DPO to decide on the pilot and its length] | NITDA DPO |
| [BeeSoft Project Manager] | BeeSoft |
