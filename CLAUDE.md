# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Project Sentinel is a Django-based social media and news intelligence platform that monitors Nigerian public digital discourse. It runs multi-step "Sentinel Flows" that ingest news, discover signals via AI, listen on social platforms, and analyze the results.

## Commands

```bash
# Setup
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                       # populate API keys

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
bash deploy/deploy.sh staging --keys       # also resend provider/email keys from .env
bash deploy/deploy.sh production           # NITDA's VM (standalone front door); keys from .env.production

# Compliance evidence (DSGF checklist; compliance/README.md)
python manage.py evaluate_ai --repeat 2    # AI accuracy, fairness, output quality, drift → compliance/evidence/ai-eval/
bash compliance/tools/security-scan.sh     # SAST, dependency, image, secrets (and DAST) scans → compliance/evidence/security/
bash compliance/build.sh                   # compliance/docs/*.md → Word + PDF in compliance/dist/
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

### Provider Registry (`integrations/`)
External services (news, social, AI, scraping) are abstracted behind interfaces in `integrations/base/` and registered at app-ready time in `integrations/apps.py`. The active provider per capability is selected by `settings.PROVIDER_CONFIG`:
```python
PROVIDER_CONFIG = {'news': 'newsdata', 'social': 'apidirect', 'ai': 'gemini', 'scraping': 'apify'}
```
Code should request providers via `ProviderRegistry.get_*_provider()` (singleton, instances cached). Adding a new provider means: implementing the interface, calling `ProviderRegistry.register_*` in `integrations/apps.py:ready()`, and updating `PROVIDER_CONFIG`.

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
