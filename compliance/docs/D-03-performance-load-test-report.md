---
ref: D-03
title: Performance and Load Test Report
item: Performance and load test report against the SRS targets (report and raw results)
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: "Internal: NITDA and Contractor"
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Ingestion test with the BeeSoft Social API stubbed on the VM and the real service in UAT; the load scenario calls no outside service; AI latency through the service; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This report gives the performance and load tests run on the release candidate of 22 November 2026, the bottlenecks
they found, the fixes made, and the results against the proposed SRS targets (B-06), with the raw results (checklist
D-03). It is a **baseline on a production-mode test stack**, not the formal acceptance test: that runs on NITDA's
production-like VM before go-live (section 8), with this report's method and scripts.

Since this test, flows reach news, social data and AI only through the BeeSoft Social API, BeeSoft's service (C-02
CL-42 to CL-50; implemented and verified locally on 1-2 December 2026, not yet deployed). The load scenario (section 3)
reads the platform's own database through the console and the API and calls no outside service; the formal test
(section 8) repeats it on the release that includes the change.

| Checklist element | Section |
|---|---|
| Report against the SRS targets | 2, 6, 7 |
| Raw results | 9 |
| Method and environment | 3, 4 |
| Defects found and fixed | 5 |

# 2. Targets (proposed in B-06, for the Product Owner to agree)

| Measure | Target |
|---|---|
| Concurrent console users | 50 sustained, 100 at peak (NFR-07) |
| API response time, list and detail endpoints | 95th percentile ≤ 1.0 s with 50 users (NFR-08) |
| API response time, dashboard and analytics aggregates | 95th percentile ≤ 2.0 s with 50 users (NFR-09) |
| Console pages | 95th percentile ≤ 1.5 s with 50 users (NFR-10) |
| Failed requests | < 1% with 50 users (NFR-11) and at the peak of 100 users (NFR-12) |
| Response times at the peak of 100 users | Measured and reported; no target (NFR-12) |
| Ingestion | 100,000 posts a day sustained, 300,000 at peak (not load-tested here: section 8) |

# 3. Method

**Tool**: k6 1.8.3 in Docker (`compliance/tools/load-test.sh`, scenario `compliance/tools/load/sentinel.js`).

**Scenario**: each virtual user is a signed-in analyst repeating a typical visit, with 2-5 seconds of reading time
between pages: (1) the dashboard page and its six API calls (overview, trending, sentiment trends, recent posts, recent
news, alert statistics); (2) four lists (a random page of posts, sessions, signals, new alerts); (3) four analytics
views (keywords, platforms, engagement, timeline). Users ramp up over one minute, hold for the plateau, and ramp down
over 30 seconds. All users share one access token (sign-in is rate limited by design).

**Data**: production-scale synthetic data made with `manage.py seed_load_data`: 100 listening sessions, **200,000
posts**, 5,000 news articles, 300 signals, 290 alerts, analysis results; database 167 MB. No real person's data.

# 4. Environment

| Item | Value |
|---|---|
| Host | Local Docker host (10 vCPUs, 8 GB memory available to containers), the same host running k6 |
| Stack | Production-mode stack from the deploy kit: edge (TLS), gateway, console, API (gunicorn, gthread), worker, PostgreSQL 16, backup; `project_sentinel.settings.production` |
| Staging-size limits (runs 1-2) | API 1 CPU, 768 MB, 2 gunicorn processes × 4 threads; database 1 CPU, 512 MB |
| Production sizing (runs 3 onwards, as proposed in D-07 for a 4 vCPU / 8 GB VM) | API 2 CPUs, 2 GB, 4 processes × 4 threads; database 1.5 CPUs, 2 GB; worker 2 GB |

The host has more processors than the proposed production VM, and k6 runs on it too, so absolute numbers are
indicative; the formal test runs on NITDA's VM. The containers were capped as listed, so no service could use more
than its share.

# 5. Bottlenecks found and fixed

| # | Finding | Cause | Fix | Evidence |
|---|---|---|---|---|
| 1 | At 50 users, 30% of requests failed and the analytics took over a minute | Engagement analytics summed every post in the window in Python (6 s for 200,000 posts, alone) | Summed in the database (one GROUP BY over the JSON fields, same rules); aggregates cached 60 s, as they are the same for every user (`DASHBOARD_CACHE_SECONDS`) | Run 1 vs run 2; tests |
| 2 | Session list slow | Two COUNT queries per session row | Counts in the page's query (subqueries) | Test: query count independent of the number of sessions |
| 3 | With more API processors (run 3) nothing improved; the database sat at its CPU limit | Post lists and recent posts sorted all 200,000 posts on every request (the only date index started with the platform); dashboard counts scanned the table | Indexes on posts (published date, descending; creation date) and on articles (creation date) | Run 5 |
| 4 | Top-engaged posts loaded the whole window into memory (not in the scenario; found in the review) | Ranking in Python | Ranked in the database on PostgreSQL | Test |

# 6. Results

| Run | Build | Sizing | Users (plateau) | Requests | Failed | Throughput | API p95 (median) | Aggregates p95 (median) | Console p95 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Before fixes | Staging | 50 (5 min) | 1,551 | **29.7%** | 3.7/s | 37.6 s (1.52 s) | 60 s, timed out (7.0 s) | 97 ms |
| 2 | Fixes 1-2 | Staging | 50 (5 min) | 9,733 | 0% | 23.5/s | 5.0 s (0.49 s) | 4.1 s (0.41 s) | 58 ms |
| 3 | Fixes 1-2 | Production | 50 (5 min) | 9,541 | 0% | 23.4/s | 6.7 s (0.47 s) | 5.1 s (0.18 s) | 227 ms |
| 4 | Fixes 1-2 | Production | 100 (3 min) | 4,795 | 0.04% | 16.2/s | 19.0 s (2.0 s) | 18.7 s (1.2 s) | 155 ms |
| 5 | Fixes 1-4 | Production | 50 (5 min) | 21,646 | **0%** | **54.3/s** | **0.58 s** (0.02 s) | **0.50 s** (0.007 s) | **32 ms** |
| 6 | Fixes 1-4 | Production | 100 (3 min) | 19,036 | 0.01% | 68.3/s | 2.3 s (0.18 s) | 2.3 s (0.09 s) | 40 ms |

During run 4 the database used its full 1.5 CPUs while the API used 0.3-0.5 of its 2: the database queries, not the
application servers, set the limit; hence fix 3.

# 7. Assessment against the targets

| Target | 50 users (run 5) | 100 users, peak (run 6) |
|---|---|---|
| Failed requests < 1% | **Met** (0%) | **Met** (0.01%: 2 of 19,036) |
| API p95 ≤ 1.0 s (50 users) | **Met** (0.58 s) | No target (NFR-12); reported: 2.3 s (median 0.18 s) |
| Aggregates p95 ≤ 2.0 s (50 users) | **Met** (0.50 s) | No target (NFR-12); reported: 2.3 s (median 0.09 s) |
| Console pages p95 ≤ 1.5 s (50 users) | **Met** (32 ms) | No target (NFR-12); reported: 40 ms |

At the sustained load the SRS proposes (50 users) every target is met, with ample margin. At the peak (100 users) the
one target, failed requests under 1%, is met (0.01%). The response times at the peak are reported for information: the
platform stays available, its median responses stay fast, and one request in twenty takes more than two seconds: it
degrades gracefully rather than fails. The database was again the busiest component at the peak; if faster responses
at the peak are wanted, the levers are more database CPU on the VM (the proposed 1.5 CPUs), a read replica, or a
longer cache period for the aggregates. The formal test on NITDA's VM (section 8) repeats these measurements.

# 8. Not covered here; next steps

- **Formal test on NITDA's production-like VM** before go-live (BeeSoft with ITD; Month 5), same scripts and data
  volumes, and a one-hour soak test at 50 users; results added to this report.
- **Ingestion throughput** (100,000 posts a day): flows depend on the BeeSoft Social API, on the production client's
  rate limits and daily quotas in it, and on the providers behind it (C-08, P1 to P3); it is measured with the service
  stubbed on the production-like VM and with the real service in UAT (B-04 limits apply).
- **AI request latency** is reported in B-05 (§5.2 and §5.4): median 4.1 s per request of 10 posts for the default model on
  22 November 2026, when the platform called the AI provider directly (C-08 P1), and 3.5 s through the BeeSoft Social
  API (alias `bsa-ai-1`) on 2 December 2026.

# 9. Raw results

`compliance/evidence/load/2026-11-22_<users>vu_run<n>-<label>/`: `k6.txt` (k6's full summary) and `summary.json`
(every metric). Scenario: `compliance/tools/load/sentinel.js`; runner: `compliance/tools/load-test.sh`; data:
`manage.py seed_load_data`.

# Inputs needed

- NITDA ITD: a production-like VM and a test window for the formal performance test and soak test (section 8).
- Product Owner: agreement of the targets in section 2 (B-06).
