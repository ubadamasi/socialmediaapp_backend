# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Project Sentinel is a Django-based social media and news intelligence platform that monitors Nigerian public digital discourse. It runs multi-step "Sentinel Flows" that ingest news, discover signals via AI, listen on social platforms, and analyze the results.

## Commands

```bash
# Setup
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                       # set BEESOFT_SOCIAL_API_URL/KEY (local service: http://127.0.0.1:8088) and the email keys

# Database
python manage.py migrate                   # creates default Roles (Viewer/Analyst/Operator/Administrator) + assigns existing users
python manage.py createsuperuser

# Dev server (note port 8001 is the convention)
python manage.py runserver 8001

# Async worker — REQUIRED for flow execution unless Q_CLUSTER_SYNC=True
python manage.py qcluster

# Tests
python manage.py test                      # all
python manage.py test flows.tests          # one app
python manage.py test flows.tests.SomeTestClass.test_method
coverage run manage.py test && coverage report

# Deploy — backend + web console, one command (deploy/environments/<name>.env)
bash deploy/deploy.sh                      # staging: https://sentinel.beesoft.com.ng (BeeSoft's Hetzner, shared with EFMS UAT)
bash deploy/deploy.sh staging --keys       # also resend the BeeSoft Social API and email keys (SENTINEL_KEYS_FILE)
bash deploy/deploy.sh production           # NITDA's VM (standalone front door); keys from .env.production

# Compliance evidence (DSGF checklist; compliance/README.md)
python manage.py evaluate_ai --repeat 2    # AI accuracy, fairness, output quality, drift, through the BeeSoft Social API → compliance/evidence/ai-eval/<date>_<alias>/
python manage.py evaluate_ai --model bsa-ai-2   # evaluate a candidate model alias (for every task) before pinning it
bash compliance/tools/security-scan.sh     # SAST, dependency, image, secrets (and DAST) scans → compliance/evidence/security/
bash compliance/build.sh                   # compliance/docs/*.md → Word + PDF in compliance/dist/

# Records stored before the BeeSoft Social API (errors naming the old services, old AI provenance, raw payloads, older categories)
python manage.py scrub_integration_history --terms-file ../../beesoft_social_api/ops/legacy-terms.txt \
    --models-file ../../beesoft_social_api/ops/legacy-models.json \
    --categories-file ../../beesoft_social_api/ops/legacy-categories.json   # dry run: prints counts, record ids and the new values
#   --only errors|provenance|payloads|categories; --apply writes, with an audit event before the first write and another
#   at the end, FAILURE on any error or Ctrl-C (refused when the audit trail cannot be written; exits non-zero if the
#   final event could not be recorded): only on request, after a backup
```

The default settings module is `project_sentinel.settings.development` (set in `manage.py`); production containers use `project_sentinel.settings.production` (env-only secrets, PostgreSQL). Deployment lives entirely in `deploy/` — read `deploy/README.md` before changing anything there; this repository has no other Dockerfile or compose file (the web console's image comes from the `Dockerfile` in its own repository). `requirements.txt` holds only direct dependencies; `constraints.txt` is the frozen image lock (regenerate it when you change a pin). The legacy `project_sentinel/settings.py` file exists alongside the `settings/` package — Django uses the package; don't edit the legacy file.

For local debugging without a worker, set `Q_CLUSTER_SYNC=True` in `.env` to run flows synchronously.

## Architecture

### Sentinel Flow Engine (`flows/`)
The core abstraction. A `BaseFlow` (`flows/engine/base.py`) is a list of `FlowStep`s sharing a `FlowContext` dataclass. Two concrete flows:
- `AutonomousSentinelFlow` — news ingestion → AI signal discovery → social listening → sentiment → narrative → enrichment (optional)
- `DirectedSentinelFlow` — keyword-driven variant

`FlowContext` is the data carrier passed between steps; each step mutates it (appending news_articles, discovered_signals, etc.) and returns it. Steps declare `depends_on` and may be `optional=True`.

Flows are dispatched async via Django-Q2. The entry point is `flows.tasks_runner.execute_flow(flow_execution_id, flow_type)`. Each flow has a corresponding `FlowExecution` DB row tracking status/current_step/completed_steps. Re-execution is guarded — only `PENDING` flows actually run; `FlowStateManager.is_terminated()` is checked before each step so external cancellation works mid-flow.

To add a new step: create a module under `flows/tasks/` exporting `execute_step(context: FlowContext) -> FlowContext`, then register it in the relevant flow's `_setup_steps()`.

### Integration service: BeeSoft Social API (`integrations/`)
Sentinel calls exactly one external service for news, social search, AI analysis and scraping: the **BeeSoft Social API** (its own repository, `beesoft_social_api`), with one URL and one client key (`BEESOFT_SOCIAL_API_URL`, `BEESOFT_SOCIAL_API_KEY`). The service holds the upstream accounts (the providers behind it are disclosed in the compliance pack, C-08); Sentinel never calls one directly. Its contract is the service's `docs/openapi.json` and `docs/examples/*.json`; the examples are copied into `integrations/tests/contract/` and `test_contract` flags drift. Email (Resend) is separate and stays in Sentinel.
- `integrations/client.py` — `SocialApiClient` (httpx; `get_client()` is the per-process instance). Sends the bearer key and an `X-Request-ID`. Maps errors by the envelope `code`, then the HTTP status, into `integrations/exceptions.py`; `str(e)` uses fixed neutral wording (the service's own text goes only to `e.detail` and the log). Retries (after 5 s, then 10 s) only connect errors, 502/503/504 without the service's error envelope, and the service's own short refusals `upstream_unavailable/busy` and `rate_limited/client_quota` when their Retry-After is at most 30 s (waiting the longer of the two); never `daily_quota`, `upstream_rate_limited` or any other enveloped answer. Timeouts `BEESOFT_SOCIAL_API_TIMEOUT` 75 s (news, social), `_AI_TIMEOUT` 330 s, `_SCRAPING_TIMEOUT` 210 s are the service's budgets plus 30 s: change them only together with its contract. Never logs bodies or the key.
- `integrations/services/` — `NewsService`, `SocialService`, `ScrapingService` implement the `integrations/base/` interfaces (dataclasses unchanged). The service rejects unknown fields, so requests omit absent keys (no news dates, no social limit). `services/news.py` owns the 8 neutral news categories, the map from older stored values (`business` → `economy`, …), the country rule (lower case, empty means `ng`) and the cap of 10 articles per request (`MAX_ARTICLES_PER_REQUEST`: one provider page; the service bills each page while its quotas count requests).
- `integrations/ai/` — `AIAnalysisService` (`analysis.py`) runs discovery, sentiment and narrative as structured generations (`POST /v1/ai/generate`). The prompts (`prompts.py`), response schemas (`schemas.py`) and the clean-up of answers stay here; the service only runs the model. Posts go into AI requests as text and platform only, never author handles or Sentinel ids (a leading `@handle on X` line is dropped too).
- **Provenance:** every analysis result stores `raw_result["ai"] = {"service": "beesoft-social-api", "task", "model": <alias>, "build"}`, plus `"models": [...]` when more than one model answered one step.
- **Model choice**, first match wins: `evaluate_ai --model`, `SENTINEL_AI_<TASK>_MODEL` (DISCOVERY, SENTIMENT, NARRATIVE), `SENTINEL_AI_MODEL`; with none set no model is sent and the service uses its default for this deployment. Aliases (`bsa-ai-1`, …) are immutable; evaluate a new one with `evaluate_ai --model` before pinning it.
- Flow steps get services from `ProviderRegistry().get_news_provider()` / `get_social_provider()` / `get_ai_provider()` / `get_scraping_provider()` (`integrations/registry.py`): a fresh service on the shared client each call, raising `ServiceConfigurationError` when the URL or key is unset. Tests patch `<module>.ProviderRegistry`, or `integrations.client.get_client` with `integrations.testing.fake_social_api(handler)` (httpx `MockTransport`). `manage.py test` forces the URL and key empty, so no test can reach a real service.
- `system/services.py` reports the service under one status key, `beesoft_social_api` (unconfigured / unhealthy / unavailable / healthy / degraded).
- **Adding or changing a capability starts in the BeeSoft Social API:** change its contract (openapi and examples) there first, then re-copy the examples and adapt the client and services here. Never add a direct upstream call or SDK to Sentinel.

### Apps and Domains
- `users` — custom `AdminUser` model (email-as-username, `AUTH_USER_MODEL=users.AdminUser`); `Role`/`ModulePermission`/`UserRole` implement RBAC
- `core` — enums (`FlowStatus`, `FlowType`, `Module`, `Action`, `RoleLevel`) and constants. **Use these enums** rather than string literals for status/type fields
- `common` — `BaseModel` (UUID PK + timestamps) used by most domain models, plus `FlowExecutionError` and other custom exceptions
- `listening` — `ListeningSession`, `NewsArticle`, `SocialPost`. A `FlowExecution` is OneToOne with a `ListeningSession`
- `signals` — discovered signals (manual / AI / news-extracted)
- `analysis`, `enrichment` — sentiment/narrative results and deep-scrape outputs
- `reporting` — aggregators, PDF generator, exporters for analytics dashboards
- `system` — health/monitoring services

### RBAC
4 hierarchical roles by `level` (Viewer 10 / Analyst 20 / Operator 30 / Administrator 40). Permissions are stored as `ModulePermission` rows (one per role/module) with an `actions` JSON list. Two checking patterns:
- `user.has_module_permission(module, action)` — fine-grained
- `user.has_minimum_role_level(RoleLevel.OPERATOR)` — hierarchical

JWT tokens (simplejwt, 1h access / 1d refresh, rotated) embed `role`, `role_level`, and a `permissions` map in their claims so the frontend can gate UI without extra API calls. DRF permission classes live in `users/permissions.py`.

### URL Structure
All API routes are under `/api/v1/` (see `project_sentinel/urls.py`). Each app owns its sub-router. Auth lives at `/api/v1/auth/token/` and `/api/v1/auth/token/refresh/`. Health check at `/health/`.

### Database
SQLite for dev (the repo ships a `db.sqlite3`). Most domain models use UUID primary keys via `common.models.BaseModel`. Migrations are committed per app under `*/migrations/`.
