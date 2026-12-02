# Verification of the move to the BeeSoft Social API, 1 to 2 December 2026

What was verified: Project Sentinel calling the BeeSoft Social API for news, social data and AI analysis, instead of
calling the providers itself (C-02, CL-42 onward). Code: back end branch `refactor/beesoft-social-api` (integration
commit `673642d`, deploy kit up to `dc47c73`), web console `e8c4f55`, BeeSoft Social API `754c39c` (version 1.0.0).
Everything ran on a developer machine. No server was contacted and nothing was deployed. The calls behind the service
went to the providers on BeeSoft's accounts (C-08, P1 to P3).

## 1. Automated tests

| Suite | Result |
|---|---|
| Back end (`python manage.py test`), including the contract tests against the service's published examples | 322 passed |
| BeeSoft Social API (`pytest`; `ruff check`) | 1,197 passed; lint clean |
| Deploy kit, key transport (`deploy/tests/keys-test.sh`) | 80 passed, 0 failed |
| Deploy kit, front-door hand-over rehearsal (`deploy/tests/edge-rehearsal.sh`; throwaway Caddy container) | 113 passed, 0 failed |
| BeeSoft Social API kit (`deploy/test_kit.sh`; SSH and SCP stubbed, never called) | 103 passed, 0 failed |

## 2. The service run with its own kit

`deploy/local.sh up` built the image and started the service in a hardened container (read-only root, no
capabilities, non-root user) on a local port, with a client key issued by `deploy/clients.sh` (the key was written
straight into Sentinel's local settings file and never displayed). `deploy/local.sh smoke --live`: 10 of 10 checks
passed.

| Check | Result |
|---|---|
| `/healthz` | 200 |
| Request ID echoed; `Cache-Control: no-store` | yes |
| `/v1/status` without a key; with an unknown key | 401; 401 |
| `/v1/status` with the client key | 200: news, social and AI configured; scraping disabled |
| Scraping (enrichment) request | 403 `capability_disabled` (not granted to the client) |
| One live news, social and AI call | 200 each (1 article; 23 posts; AI answered by alias `bsa-ai-1`, build `526886573e99`) |

Sentinel's own service check (`ServiceHealthService.check_beesoft_social_api`) reported `healthy`: "ai ok; news ok;
scraping disabled; social ok".

## 3. Flows end to end

Development settings with the worker run synchronously, on a copy of the development database. The service ran from
its repository with the same settings.

| Flow | Result | Steps | Duration | Collected |
|---|---|---|---|---|
| Directed (keyword "fuel price", X) | completed | social listening, sentiment, narrative, enrichment | 16 s | 25 posts |
| Autonomous (category politics, country NG, X) | completed | news ingestion, signal discovery, social listening, sentiment, narrative, enrichment | 225 s | 10 articles, 402 posts |

- **No author title in post text:** 0 of the 427 posts begin with an "@author on X" line.
- **No provider record stored:** each post's stored raw data holds only the service name and the request ID.
- **AI provenance:** every analysis result records `{"service": "beesoft-social-api", "task": <discovery |
  sentiment | narrative>, "model": "bsa-ai-1", "build": "526886573e99"}`.
- **Enrichment:** off (`ENRICHMENT_ENABLED` false); the step did nothing.
- **Service stopped:** an autonomous run retried the service (after 5 s, then 10 s) and then ended "completed" with no
  data and no stored error text. This is how the flows already behaved when a source failed: news ingestion goes on
  with no articles, and the later steps have nothing to work on.

## 4. What the service logs

The service log covering these flows, the checks before them and the AI evaluation (section 5) had 156 lines and 134
requests. Each log line holds only these fields: time, level,
logger, request ID, client ID, method, path, status, duration, capability, upstream call count, upstream duration,
upstream status, item count, error code and error reason, plus start-up configuration counts. The log contains no
search term (checked for the run's keyword), no post or article text, no prompt and no key.

## 5. AI equivalence through the service

`python manage.py evaluate_ai --repeat 2` through the service, alias `bsa-ai-1`, against the 22 November 2026
baseline (`compliance/evidence/ai-eval/2026-12-02_bsa-ai-1/`):

- **Accuracy:** 98.8%, macro-F1 0.988, 80 of 80 posts answered.
- **Drift (seed set):** the same label as the baseline for 80 of 80 posts; PSI 0.000.
- **Repeatability:** 100%.
- **Fairness (counterfactual set, 160 variants, 2 passes):**
  - No systematic flips in any dimension, and no benign variant flagged.
  - Three of the five dimensions are below the proposed target, each on the largest gap between group means (target
    at most 0.10): ethnicity 0.223, state 0.162, party 0.106. Religion (0.014) and gender (0.052) meet it.
  - Self-consistency between the two passes: 86.9%.
  - In the 22 November baseline, all five dimensions were below target, with one systematic flip (gender). See the
    report for the flip rates per pass.

## 6. Security scans

`compliance/evidence/security/2026-12-02/` (`summary.md`): Sentinel's back end, the web console, and the service (its
counts only; its raw results stay in its own repository).

## 7. Clean-up of stored records (not applied)

`python manage.py scrub_integration_history` was run as a dry run on a copy of the development database. It reported
23,822 stored values to change: error texts, AI provenance, raw provider payloads and older category values. It has
not been applied anywhere. Applying it needs a backup first and a separate decision.
