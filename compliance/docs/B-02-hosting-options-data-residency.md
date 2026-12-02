---
ref: B-02
title: Hosting Options and Data-Residency Record
item: "Hosting decision and data-residency record: Restricted data in Nigeria; classification level; hosting options considered"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Five processors abroad, with the BeeSoft Social API in Finland (in transit) and the providers behind it; one outbound destination for news, social data and AI; distinct staging and production client keys; transit row and data-flow figure in the residency record; staging rules restated; alternative of an instance in Nigeria; ITD decision on the outbound rule; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This options paper supports the ITD infrastructure decision on where Project Sentinel runs in production. It compares
the hosting options, proposes a production architecture and records which data stays in Nigeria and which external
processors handle data abroad. It ends with a decision block for ITD.

It covers production only. Staging (BeeSoft's server in Finland) is described in section 8 to make clear what it may
and may not hold. The BeeSoft Social API, BeeSoft's integration service through which the platform reaches news, social
data and AI analysis (C-02 CL-42 to CL-50), runs on that same server; sections 6.4, 7 and 8 record what that means for
production. The move to the service is implemented and verified locally, and not yet deployed: staging still runs the
earlier release, which calls the providers directly.

| Checklist B-02 element | Section |
|:--------------------------------------------------------------|:-------------------|
| "Restricted data in Nigeria" | 3.1, 7 |
| Classification level | 3.1 (proposal in A-09) |
| Hosting options considered (Contractor: options paper) | 4, 5 |
| Proposed architecture (Contractor) | 6 |
| Data-residency record | 7, 8 |
| ITD infrastructure decision (Desk Officer: obtain and file it) | 9 |

# 2. Summary

- **Recommended option: NITDA's own infrastructure** (on-premises, Galaxy Backbone or a NITDA data centre): Linux
  virtual machines with Docker, provided by ITD. This keeps all stored data in Nigeria under NITDA's control and is
  the setting the deployment kit was built for.
- **Starting size**: one VM with 4 vCPU, 8 GB RAM and 100 GB SSD, plus a second VM or NITDA backup storage for the
  backups. The load test (D-03) will confirm the size.
- **Residency**: in production all stored data (database, backups, logs) stays in Nigeria. Five external processors
  handle some data abroad: the BeeSoft Social API (BeeSoft; Helsinki, Finland: production's requests and answers in
  transit, in memory only, nothing stored) and, behind it on BeeSoft's accounts, Google Gemini (post text), API Direct
  and NewsData.io (search terms); and Resend (staff email addresses), which the platform uses directly. Each needs a
  transfer basis under the NDPA and, where NITDA's cloud guideline requires it, NITDA's authorisation, decided by NITDA
  Legal and the DPO (D-06, section 9). Apify would join them only if the DPIA approved enrichment; the service refuses
  it for every client today. The alternative to the transit through Finland is a production instance of the service in
  Nigeria (section 7).
- **Staging** (BeeSoft, Hetzner, Finland) holds test data only and must never receive NITDA's live data, backups or
  production keys. The BeeSoft Social API on the same server relays production's requests in memory only (section 8).

# 3. Requirements and constraints

## 3.1 Classification and residency

A-09 proposes **Level 2, "Sensitive"** for the collected social data, the analytics derived from it and the staff and
audit records, or **Level 3, "Highly Sensitive"**, if the DPO so judges (National Guideline for Cloud Computing in Nigeria
2026, effective 1 January 2027, mandatory). NITDA's cloud instruments do not use the label "Restricted"; this pack reads
the checklist's "Restricted data in Nigeria" as data at Level 2 and above, which the guideline requires to be hosted in
Nigeria by default. The DPO confirms the classification (A-09, section 10).

In this design, residency covers storage: the database, the backups and the logs stay on NITDA's infrastructure in
Nigeria. Processing abroad remains: production's requests to the BeeSoft Social API and its answers pass through
BeeSoft's server in Helsinki, Finland, in memory only; behind the service, post text goes to Google Gemini and search
terms to API Direct and NewsData.io; staff email addresses go to Resend. Each of these transfers needs a transfer basis
under the NDPA and, where NITDA's cloud guideline requires it, NITDA's authorisation, decided by NITDA Legal and the DPO
(section 7; D-06, section 9).

What the levels require:

| Requirement | Level 2 | Level 3 |
|:-------------------------|:-----------------------------------------------------------|:-------------------------------------|
| Hosting | In Nigeria by default; abroad only with NITDA's prior authorisation, an NDPA transfer mechanism and an adequate jurisdiction | Primarily a private or secure hybrid cloud in Nigeria; transfers abroad only through NDPA mechanisms |
| Disaster recovery | Primary and secondary sites both in Nigeria, in different geopolitical zones (National Cloud Technical Guideline 2026) | The same; backups stay in Nigeria |
| Offshore backup | A third copy abroad only with NITDA's justification and NDPA compliance | Not allowed |

The National Cloud Technical Guideline 2026 also expects cloud service providers to run a Zero Trust architecture and an
information-security management system aligned to ISO/IEC 27001, to encrypt with AES-256 at rest and in transit, to
have an annual independent penetration test and continuous vulnerability scanning, and to put a web application
firewall in front of public-facing government applications and APIs. These bind providers; for NITDA-hosted
infrastructure, ITD's own standards apply, and ITD confirms which of these it applies to the VM. Sentinel's own
controls are in B-03.

## 3.2 What the platform needs

- A Linux VM with Docker Engine and Docker Compose v2. The deployment kit builds the images on the server and runs
  eight services: edge, gateway, web, api, worker, a one-off migrate step, db (PostgreSQL 16) and backup.
- A hostname, and a way to issue its TLS certificate (section 6.3).
- Inbound HTTPS from users; SSH (or another route ITD chooses) for deployment and support.
- Outbound HTTPS at run time to the BeeSoft Social API and Resend, and to package registries at build time
  (section 6.4).
- An accurate clock (NTP): two-step sign-in codes depend on it.
- Encryption of the VM's disks: the database volume relies on it.
- Storage for the backups outside the VM.

## 3.3 BeeSoft's proposal

BeeSoft proposes that production runs on NITDA's infrastructure in Nigeria, on Linux VMs with Docker provided by ITD.
The proposal is recorded in the change log as CL-01 (C-02); ITD's decision is recorded in section 9. The deployment kit's
production settings (`deploy/environments/production.env`) hold placeholders until ITD provides the host, the address
and the access and NITDA's backup custodian provides the public key that backups are encrypted to
(`SENTINEL_BACKUP_AGE_RECIPIENT`), and the deployment refuses to run while any is left. Production reaches news, social
data and AI through the BeeSoft Social API with its own client key (`sentinel-production`, issued by BeeSoft at the
production gate), never staging's; the providers behind the service are BeeSoft's sub-processors, on BeeSoft's
accounts (C-02 CL-44, which supersedes the plan of issue 1.0 that production would use NITDA's own provider accounts).
Email uses NITDA's own Resend account.

# 4. Options considered

**Option 1: NITDA's own infrastructure.** Linux VMs with Docker in NITDA's data centre, on-premises, or with Galaxy
Backbone; ITD states which. Data stays in Nigeria under NITDA's administrative control. ITD provides the VMs,
network, disk encryption and backup storage; BeeSoft deploys and supports the platform with the deployment kit. The kit
was built for this case: Sentinel brings its own front door (`SENTINEL_FRONT_DOOR=standalone`) and touches nothing else
on the host.

**Option 2: a cloud provider with facilities in Nigeria.** A VM from a provider whose data centre is in Nigeria; ITD would
identify candidate providers and their certification under NITDA's cloud guidelines. Data stays in Nigeria, but under
a provider contract. A procurement step is needed. The deployment kit works unchanged on any Linux VM with Docker.

**Option 3: a foreign public cloud.** A VM or managed services abroad. For Level 2 data it needs NITDA's prior
authorisation, an NDPA transfer mechanism and an adequate jurisdiction; for Level 3 it does not meet the requirement to
host primarily in Nigeria. BeeSoft's staging server in Finland is an example of foreign hosting; it is acceptable only
because it holds test data. The BeeSoft Social API on that server stores nothing, but production's requests pass
through it (section 7).

# 5. Comparison

| Criterion | 1. NITDA infrastructure | 2. Cloud provider in Nigeria | 3. Foreign public cloud |
|:-------------------------|:--------------------------------|:--------------------------------|:--------------------------------|
| Residency (Level 2 or 3) | Meets: all stored data in Nigeria | Meets if the facility is in Nigeria and the provider meets NITDA's guidelines | Level 2: only with NITDA's prior authorisation; Level 3: does not meet |
| Control | Full NITDA control of hardware, network and access | Shared with the provider, by contract | Provider-controlled, under a foreign jurisdiction |
| Cost | Uses NITDA capacity; no new hosting contract; internal cost to be confirmed by ITD | Subscription | Subscription; authorisation effort |
| Availability (target 99.5% a month, D-12) | Depends on the data centre's power, network and ITD's support hours; reachable with monitoring and a tested restore | Provider's service level (to be confirmed by ITD) | Provider's service level |
| Operations effort | ITD: VM, network, disk encryption, backup storage. BeeSoft: platform | Provider: hardware. BeeSoft: platform | Provider: hardware. BeeSoft: platform |
| Time to start | As soon as ITD provides the VM | Procurement first | Procurement and authorisation first |
| Exit and lock-in | None: open-source stack, Docker | Low: the same kit runs on any Linux VM | Low |
| Fit with the deployment kit | Built for it | Works unchanged | Works unchanged |

**Recommendation: option 1.** It meets the residency requirement for stored data at either level, keeps NITDA in control and needs no
new contract. Option 2 is the fallback if ITD cannot provide the VMs in time.

# 6. Proposed production architecture

## 6.1 Layout

One VM to start. The front door (edge) receives HTTPS on port 443 and plain HTTP on port 80, which it redirects to HTTPS
(in TLS mode `auto` it also answers the certificate authority's checks there), and passes
requests to the gateway, which serves the console, the API and static files and refuses `/admin`. The worker runs the
flows, alert emails, schedules and purges. PostgreSQL 16 stores everything. The backup service writes a nightly dump,
encrypted from the first one to a key kept off the server. The worker reaches news, social data and AI through the
BeeSoft Social API (section 6.4). Only the edge publishes ports. The api, worker, migrate, web, gateway, backup and
database containers run as non-root users with read-only root file systems and no Linux capabilities (the database writes only its data volume, socket folder and temporary files); the edge (writable
certificate store; it keeps only the capability to bind ports 80 and 443) is the exception. Every container has `no-new-privileges` and its own
memory and CPU limit. B-01 gives the full design; A-09 shows the data flows.

## 6.2 Size

| Resource | Proposal | Notes |
|:----------------------|:------------------------------|:------------------------------------------------------------------|
| VM | 4 vCPU, 8 GB RAM, 100 GB SSD | Container limits proposed for this size, set through the kit's settings `SENTINEL_{DB,API,WORKER,WEB}_{MEMORY,CPUS}` (the defaults suit staging): database 2 GB and 1.5 CPUs; API 2 GB and 2 CPUs with 4 web processes; worker 2 GB, with `SENTINEL_WORKER_MEMORY_SWAP` raised above it (D-07, D-12) |
| Backup storage | A second VM or NITDA backup storage in Nigeria | Holds 14 nightly dumps |
| Operating system | A current Ubuntu LTS or another Linux supported by Docker | |

Growth estimate, to be replaced by measurement (D-03): the development database holds about 2.7 KB per post, all tables
included. At the planning figure of 100,000 posts a day kept 180 days (18 million posts), the database would reach
roughly 50 GB. A compressed dump might be a third of that, so 14 dumps would need in the order of 250 GB. Until the
volume grows, 100 GB is enough on the VM; as it grows, the VM keeps only the last few dumps
(`SENTINEL_BACKUP_KEEP_DAYS`) and the backup storage keeps 14 days, or the disk is enlarged. The 2.7 KB per post
includes the provider's raw record; since CL-45 new posts store only the service name and the request ID instead,
which will reduce both figures.

A second VM can later take a standby copy (RTO and RPO in D-12).

## 6.3 Front door and TLS

The edge supports four TLS modes (`SENTINEL_TLS`). ITD chooses one.

| Mode | Certificate | Needs | Data leaving Nigeria |
|:-----------|:----------------------------------------------|:---------------------------------------------------|:----------------------|
| `auto` | Let's Encrypt, obtained and renewed automatically | Public DNS for the hostname; ports 80 and 443 reachable from the internet | The hostname, to Let's Encrypt (not personal data) |
| `files` | NITDA's certificate, placed on the VM | The certificate and key from NITDA | None |
| `internal` | Caddy's own certificate authority | Internal access only; browsers must trust that authority | None |
| `off` | Ends at NITDA's load balancer, which forwards `X-Forwarded-Proto: https` | A NITDA load balancer (and, if NITDA uses one, a web application firewall); `SENTINEL_NUM_PROXIES=3` (default 2), so that the audit trail and the rate limits see the user's address, not the balancer's | None |

If the console is reachable from the internet, a NITDA load balancer or web application firewall in front of the edge
(mode `off` or `files`) gives ITD its usual controls.

## 6.4 Network

| Direction | Purpose | Destination | When |
|:-------------|:------------------------------------------|:------------------------------------------|:--------------------|
| Inbound | Users | Ports 443 and 80 of the VM, from the NITDA network only, a VPN or the internet, as ITD decides | Always |
| Inbound | Deployment and support | SSH or another route ITD chooses | Deployments; support |
| Outbound | News, social posts and AI analysis (enrichment is refused by the service) | `social-api.beesoft.com.ng`, HTTPS: the BeeSoft Social API (BeeSoft; Helsinki, Finland) | Flows |
| Outbound | Alert emails | `api.resend.com` | Alerts |
| Outbound | Certificates | Let's Encrypt | TLS mode `auto` only |
| Outbound | Time | NTP source chosen by ITD | Always |
| Outbound | Build | Docker Hub, the Alpine Linux package repository (the backup image), PyPI, npm, Google Fonts (fetched once when the console is built) | Each deployment |

Since CL-42 the platform calls none of the news, social data, AI or enrichment providers itself: the one destination
`social-api.beesoft.com.ng` replaces the four provider destinations of issue 1.0, and BeeSoft gives ITD the service's
address on request. If ITD wishes, NITDA's egress range can also be set as the only allowed address range of the
production client key in the service (a secondary control). The build-time sources receive download requests only,
never data from the platform. ITD may instead provide internal mirrors. The final outbound allow-list is to be
confirmed by BeeSoft with ITD; the outbound rule to the service is ITD's decision (section 9).

## 6.5 Backups and recovery

- Nightly dump at 01:30 UTC, checked with `pg_restore --list`, encrypted to an `age` public key from the very first
  dump (the custodian's public key is given at installation); the private key stays with the backup custodian off the
  server.
- Copy to NITDA backup storage in Nigeria; ITD states the copy method and retention; 14 days proposed (A-09).
- For Level 2 and above, the secondary recovery site is in Nigeria in a different geopolitical zone; ITD names the
  recovery site and zone.
- Restore test (`dc.sh restore-test`) monthly and after every change to the backup set-up: it restores the newest dump
  into a scratch database, prints the live and restored row counts of the key tables for the operator to compare, and
  fails if a table is missing. First run passed on 22 November 2026 on the production-mode stack.
- RTO, RPO and the recovery procedure: D-12.

## 6.6 Operations and access

- Deployment: `bash deploy/deploy.sh production` from the deployer's workstation, over the route ITD approves. It builds
  the new version while the old one serves, stops if the database migration fails, and keeps the previous version for
  rollback.
- Secrets live only in a root-only file on the VM, generated there or sent once. Among them are the BeeSoft Social API
  client key for production (`sentinel-production`), issued by BeeSoft at the production gate and never displayed, and
  NITDA's email key. Staging and production have distinct client keys (`sentinel-staging`, `sentinel-production`),
  each with its own capabilities, rate limits and daily quotas in the service; production's key never passes through
  BeeSoft's staging. Production holds no provider key: the BeeSoft Social API holds the providers' keys, on BeeSoft's
  server.
- Monitoring: container health checks; `/api/v1/system/health/` for availability probes (it checks the database;
  `/health/` shows only that the API process is alive); the administrators' status and metrics endpoints
  (`/api/v1/system/status/`, which also reports whether the BeeSoft Social API is configured and reachable, each
  capability's state and the service's version; `/api/v1/system/metrics/`); backup freshness (unhealthy after 26
  hours); integration with NITDA's monitoring, as ITD decides. The console's System page shows fixed sample values and is not
  used for monitoring until that defect is fixed (C-01 KD-03).
- BeeSoft's support access to production, if any, is ITD's decision. It should be personal, logged and limited to
  support tasks.

## 6.7 What ITD provides

| Item | Detail |
|:------------------------------|:------------------------------------------------------------------|
| VM | 4 vCPU, 8 GB RAM, 100 GB SSD; Linux with Docker Engine and Compose v2 |
| Disk encryption | On the VM's disks (the database volume relies on it) |
| Hostname and DNS | The production hostname |
| TLS | The chosen mode (section 6.3) and, for `files`, the certificate |
| Network | Inbound and outbound rules (section 6.4); NTP |
| Backup storage and recovery site | Section 6.5 |
| Access | An account for deployment over the approved route |
| Administrator | The NITDA platform administrator's email for the first account |

# 7. Data-residency record

As designed for production, as of 2 December 2026: news, social data and AI analysis through the BeeSoft Social API
(C-02 CL-42 to CL-50; implemented and verified locally, not yet deployed). A-09 (section 6) lists each flow.

![Production data flows and what crosses Nigeria's border](data-flow.png){width=100%}

| Data | Stored | Processed abroad by | What leaves Nigeria | Mitigation or authorisation needed |
|:--------------------------|:--------------------|:-------------------------|:--------------------------------------|:------------------------------------------|
| Production's requests to the BeeSoft Social API and its answers (search terms; posts and articles; AI prompts and answers) | None: the service stores nothing (no database, no cache, no payload logs; its logs hold metadata only, 20 MB × 5 files) | The BeeSoft Social API (C-08 P0; BeeSoft; Hetzner, Helsinki, Finland, on a server that also runs Sentinel's staging and BeeSoft's EFMS UAT stack), in transit, in memory | Everything in the next three rows, on its way to and from the providers | NITDA–BeeSoft processor agreement (NITDA Procurement and Legal); transfer basis (NDPA s.41 to 43); the DPO's decision on transit through Finland (D-06, R15); alternative: a production instance of the service in Nigeria |
| Collected posts and articles, signals, analysis, content flags, alerts, reports, sessions | NITDA VM, Nigeria | Google Gemini (global infrastructure; no residency commitment), through the BeeSoft Social API | Post text and platform, with no author handle since CL-45 (until then the handle reached Gemini inside the post text, through the social data provider's "@author on X" title, although issue 1.0 of this record said it was never sent: C-02 CL-45); news titles and excerpts of up to 500 characters | Transfer basis recorded (NDPA s.41 to 43); a paid project with Google's processor terms (BeeSoft, as account holder, to confirm); NITDA's authorisation if this counts as Level 2 hosting abroad; @mentions masked; in-country model assessed (D-06, M7, M13, M14) |
| Search terms in flow configurations | Nigeria | API Direct (UK company; location not published); NewsData.io (Indian company; AWS, GCP, DigitalOcean); both through the BeeSoft Social API | Keywords, hashtags, country `ng` | No search term names a private individual (D-06, M10); transfer basis if a term is personal data |
| Posts and articles received | Nigeria | Come from API Direct and NewsData.io, through the BeeSoft Social API | None outward | Platform terms (B-04); supplier terms (C-08) |
| Alert emails | Nigeria (the alerts) | Resend (United States), used directly, on NITDA's own account | Recipients' addresses; severity, flag type, date, count, signal keyword or session name, alert ID | Processor agreement and transfer basis, or a NITDA mail relay in Nigeria (D-06, M14) |
| Enrichment results | None (off) | Apify (EU and US), through the BeeSoft Social API, only if approved | Author handles, post URLs | Stays off: Sentinel's switch is off and the service refuses enrichment for every client; DPIA update before any use |
| Users, roles, two-step sign-in data, audit trail, logs | Nigeria | None | None | None |
| Backups | VM and NITDA backup storage, Nigeria | None | None | Recovery site in Nigeria (section 6.5) |
| TLS certificate requests | None | Let's Encrypt (mode `auto` only) | The hostname | None needed (not personal data); modes `files`, `internal`, `off` avoid it |
| Images and packages | None | Build-time registries | Download requests only | Internal mirrors if ITD prefers |
| Console in users' browsers | None | DiceBear (avatar images of the Deep Trace preview's sample data) | Viewers' IP addresses and the sample names in the image addresses, when the preview page is opened | The Phase I page is kept as it is for now; BeeSoft recommends removing the external avatars with the sample data (A-05, F-02); decision: BeeSoft and the Product Owner |

**What stays in Nigeria**: storage. The residency covers all stored data in production: the database, the backups and
the logs, on NITDA's infrastructure in Nigeria. It does not cover the transit through the BeeSoft Social API or
processing by the providers below.

**What is processed abroad**: production's requests and the answers, in transit and in memory only, in the BeeSoft
Social API (Finland); behind it, post text and news excerpts (Google Gemini) and search terms (API Direct,
NewsData.io); staff email addresses and alert metadata (Resend); author handles (Apify, only if enrichment is ever
approved). Each needs a transfer basis under the NDPA and, where NITDA's cloud guideline requires it, NITDA's
authorisation; these are decisions for NITDA Legal and the DPO (D-06, section 9).

**Transit through Finland.** The BeeSoft Social API is BeeSoft's service, not NITDA's infrastructure; BeeSoft operates
it as NITDA's processor (C-02 CL-44). Once deployed, one instance runs on BeeSoft's server at Hetzner in Helsinki, Finland (EU), and serves staging and production with
separate client keys. TLS ends in the shared front door on that server, so BeeSoft staff with root access to the
server can technically see production's requests and answers in transit. The service keeps no copy and logs metadata
only. Since CL-44 the providers behind it are BeeSoft's sub-processors: NITDA holds no account with them.

**Alternative recorded**: a production instance of the BeeSoft Social API in Nigeria. It would keep production's
requests and answers in Nigeria, in line with the guideline's default for Level 2 data (section 3.1); the providers
behind it would still process abroad. This is for the DPO and ITD to weigh, with BeeSoft.

# 8. Staging and development

| | Staging | Development |
|:---------------------|:--------------------------------------------------------|:------------------------------------|
| Owner and location | BeeSoft; Hetzner Cloud, Helsinki, Finland; shared with BeeSoft's EFMS UAT stack and, once deployed, the BeeSoft Social API | A developer's workstation |
| Purpose | Development testing and demonstration | Development |
| Data | Test data: public posts and articles collected by test flows through the BeeSoft Social API with staging's own client key (`sentinel-staging`), on BeeSoft's provider accounts (until the integration release is deployed, staging's earlier release calls the providers directly, with BeeSoft's keys); test users | A development database (A-05, section 6) |
| Rules | Sentinel's staging stack never receives NITDA's live data, production backups or production's keys; no copy of data in either direction between staging and production; its own hostname, client key and email keys. The BeeSoft Social API on the same server is not part of the staging stack (its own container, settings and keys) and serves both environments: it relays production's requests and answers in memory only and stores nothing, but production's data does pass through this server (section 7; D-06, R15) | The same, with the development client key (`local`) |
| Retention | 30 days proposed (A-09); deleted at handover or when the DPO directs | Deleted at handover or when the DPO directs |

The deployment kit keeps the environments apart: each has its own settings file (`deploy/environments/staging.env`,
`production.env`) and its own keys file, holding its own BeeSoft Social API client key, and production refuses to deploy
while ITD's values or the backup custodian's public key are missing. In the service, each client key has its own
capabilities, rate limits and daily quotas.

# 9. Decision block for ITD

| Decision | Entry |
|:------------------------------------------------------------------|:------------------------------------|
| Hosting option selected (section 4) | |
| Data centre and location (city; geopolitical zone) | |
| VM provided (vCPU, RAM, disk); operating system | |
| Disk encryption confirmed | |
| Production hostname | |
| Network exposure (NITDA network only, VPN, internet) | |
| TLS mode (`auto`, `files`, `internal`, `off`); load balancer or web application firewall in front | |
| Outbound access approved (section 6.4) | |
| Outbound rule from the production VM to `social-api.beesoft.com.ng` (HTTPS, section 6.4); NITDA's egress range for the production client key, if wanted | |
| Administration route for deployment and support; BeeSoft's support access | |
| NTP source | |
| Backup storage (location, capacity, retention, copy method); backup custodian | |
| Recovery site (location, zone) | |
| Monitoring integration | |
| Date the VM is available | |
| Classification noted (from the DPO, A-09) | |
| Decided by (name, designation) | |
| Signature and date | |

# 10. Inputs needed from NITDA

- NITDA ITD: which of the National Cloud Technical Guideline's provider expectations it applies to the VM (section 3.1).
- NITDA ITD: for option 1, whether the VMs are in NITDA's data centre, on-premises or with Galaxy Backbone.
- NITDA ITD (only if option 2 is considered): candidate providers and their certification under NITDA's cloud
  guidelines, the cost estimate and the provider's service level.
- NITDA ITD: the internal cost of option 1.
- NITDA ITD: the date the VM will be available.
- NITDA ITD: its standard image for the operating system.
- NITDA ITD: the TLS mode.
- NITDA ITD: network exposure: NITDA network only, VPN or internet.
- NITDA ITD: the administration route.
- NITDA ITD: the NTP source.
- NITDA ITD, with BeeSoft: the final outbound allow-list.
- NITDA ITD: the outbound rule from the production VM to `social-api.beesoft.com.ng` and, optionally, NITDA's egress
  range for the production client key (section 6.4).
- NITDA ITD: the backup custodian.
- NITDA ITD: the backup copy method and retention.
- NITDA ITD: the recovery site and zone.
- NITDA ITD: the monitoring integration.
- NITDA ITD: BeeSoft's support access.
- NITDA ITD: the production hostname.
- NITDA ITD: the NITDA platform administrator's email.
- NITDA DPO: the decision on production data in transit through the BeeSoft Social API in Finland, or a production
  instance of the service in Nigeria (section 7).
- NITDA Procurement and Legal: the NITDA–BeeSoft processor agreement for the BeeSoft Social API (section 7).
