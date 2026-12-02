# Verification of the move to the BeeSoft Social API, 1 to 2 December 2026

What was verified: Project Sentinel calling the BeeSoft Social API for news, social data and AI analysis, instead of
calling the providers itself (C-02, CL-42 onward). Code: back end branch `refactor/beesoft-social-api` (integration
commit `017464c`, deploy kit up to `5d43434`), web console `e8c4f55`, BeeSoft Social API `754c39c` (version 1.0.0).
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

## 8. After the code review (2 December 2026)

A code review of the move (Sentinel's back end and deploy kit, the BeeSoft Social API and its kit) found 11 defects.
A second reviewer confirmed each one with a reproduction. All 11 are fixed, each with a regression test that fails on
the earlier code. The fixes are in the working trees (Sentinel `5d8ed7b`, the BeeSoft Social API `be4ea22`, plus
uncommitted changes); a local branch `release/kit-only` (`63ef092`, not pushed) carries the deploy-kit fixes for the
kit-only staging release. No server was contacted and nothing was deployed.

| # | Finding | Fix |
|---|---|---|
| 1 | Clean-up command: a failed narrative analysis's summary, cut at 200 characters, kept the former service's error text when the term came after the cut | The summary of a failed analysis is redacted together with its error; a second run changes nothing |
| 2 | Clean-up command: an `--apply` run interrupted (Ctrl-C, or the process ended) left committed batches and no audit event | An audit event `data.integration_history_scrub.started` is recorded before the first write (the run refuses to start without it); the final event (SUCCESS, or FAILURE on any error or Ctrl-C) links to it |
| 3 | Clean-up command: the FAILURE event counted rows of a batch that was rolled back | The counts are taken back when a batch rolls back |
| 4 | The service: an AI response body that could not be decoded gave 500 `internal_error` and was not recorded in `/v1/status` | 502 `upstream_error`/`bad_response`, recorded in the status |
| 5 | The service: one client key could exhaust the single worker's memory with slow request bodies, and nothing limited requests in flight | At most 16 requests in flight per client (429 `rate_limited`/`client_quota`, `Retry-After` 2); at most 40 requests in flight for all clients together (503 `upstream_unavailable`/`busy`, `Retry-After` 2; requests are counted, not idle connections); the whole body within 30 s (408 `invalid_request`/`body_timeout`) |
| 6 | The service: a `default` or `example` value nested hundreds of levels deep in a response schema gave 500 and a log line of up to 2.5 MB | 422 `unsupported_schema` above 20 levels, before the value is copied |
| 7 | The service: the text of a response schema reached the AI provider outside the client's daily quota of prompt characters | The quota counts the prompt plus the schema as sent |
| 8 | Sentinel's deploy kit: the site-file vetting skipped comment lines, where the front door still expands a `{$VAR}` placeholder, so a handed-over file could route an allowed host to another upstream | Comment lines are held to the same characters as directives (no `$`, quotes, backslashes, `<`, `>`, `|`, `;`) |
| 9 | Sentinel's deploy kit: the validation stage, holding copies of the front door's environment, was made readable by every local user | The stage stays private (0700; the copies 0600); only its Caddyfile and site files are made readable |
| 10 | Sentinel and the service: a news request of up to 100 articles cost up to 10 provider pages, while the service's limits counted one request | Sentinel asks for at most 10 articles per request (one provider page); the service counts rate limits and the daily request quota in provider pages (news `ceil(limit / 10)`, social its `pages`) and never fetches more pages than it counted |
| 11 | Sentinel: the service's own short refusals (503 `upstream_unavailable`/`busy`, 429 `rate_limited`/`client_quota`) were never retried, so a whole signal's sentiment was dropped | Retried after 5 s, then 10 s (or the longer `Retry-After`) when `Retry-After` is 30 s or less; never `daily_quota` or `upstream_rate_limited` |

Note on finding 11: the service admits an AI request (rate token, daily request, prompt characters) before it waits
for an AI slot, so a retried `busy` is counted again: at most two extra admissions per call, with no extra provider
call.

### Tests after the fixes

| Suite | Result |
|---|---|
| Back end (`python manage.py test`) | 331 passed (integrations 137; the other apps unchanged); `manage.py check`: no issues |
| BeeSoft Social API (`pytest`; `ruff check`; `ruff format --check`) | 1,234 passed; lint clean; 75 files formatted |
| The service's contract export and schema fixtures (`--check`) | Up to date (6 fixtures) |
| Contract examples: Sentinel's copies against the service's | Identical (28 files) |
| Deploy kit, key transport (`deploy/tests/keys-test.sh`) | 80 passed, 0 failed |
| Deploy kit, front-door hand-over rehearsal (`deploy/tests/edge-rehearsal.sh`) | 133 passed, 0 failed (working tree, and the `release/kit-only` branch) |
| BeeSoft Social API kit (`deploy/test_kit.sh`) | 103 passed, 0 failed |
| shellcheck (`-S warning`) | Clean: Sentinel's 8 kit scripts, the service's 8, the `release/kit-only` branch's 7 |
| Provider names in the three repositories (the service's `ops/legacy-terms.txt`, outside `compliance/` and databases) | None found |

### Each finding's reproduction, run again

| # | Before | After |
|---|---|---|
| 1 | Summary kept the error text; dry run counted 0 summaries | Summary redacted; dry run counts 1 summary and 1 error; the session export no longer holds the text |
| 2 | Ctrl-C during payloads: 0 audit events | 1 started event and 1 FAILURE event |
| 3 | Write failing: FAILURE event counted 3 sessions (and 1 task result) | 0 counted; all 3 rows unchanged |
| 4 | 500 `internal_error`; AI status `unknown` | 502 `bad_response`; AI status `degraded`, failure recorded |
| 5 | 220 slow-body connections on a local container with the kit's limits (384 MB): worker killed for lack of memory at about 310 MiB | Peak 124.7 MiB, no worker killed, 0 restarts; 16 requests ended with 408 after 30 s, 23 got 429 `client_quota`, 181 the plain 503; afterwards `/v1/status` answered 200 every time, also after 16 requests reset mid-body |
| 6 | Depths 500 to 9,000: 500, with log lines of 146 KB to 2.5 MB | Depths 300 to 9,000: 422 `unsupported_schema`, log line 453 bytes; 12,000 and more: 400 `malformed_json`; no upstream call |
| 7 | Quota of 10 prompt characters: 6 requests answered, 240,192 schema characters sent upstream each | 429 `daily_quota` for all 6, no upstream call |
| 8 | Probe files accepted by the vetting; the front door loaded a host with no handler, or routed it to another upstream | All refused ("not even in a comment"); the service's rendered site file still accepted |
| 9 | Stage `drwxr-xr-x`, environment copies `-rw-r--r--` | Stage `drwx------`, copies `-rw-------` |
| 10 | One news call with limit 100: 10 upstream calls, 1 request counted | 10 requests and 10 rate tokens counted; Sentinel sends at most 10 |
| 11 | Batch 2 of 3 refused: the call failed after 2 requests | 30 of 30 results for both `busy` and `client_quota` |

### The service rebuilt and run with its kit

`deploy/local.sh up` rebuilt the image and started it, healthy, on a local port. `deploy/local.sh smoke --live`: 10 of
10 checks passed, live calls included: news 200 (1 item), social 200 (23 items), AI 200 (alias `bsa-ai-1`, build
`526886573e99`), scraping 403 `capability_disabled`. Sentinel's own check (`check_beesoft_social_api`) reported
`healthy`: "ai ok; news ok; scraping disabled; social ok".
