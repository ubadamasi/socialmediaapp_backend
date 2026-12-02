# Project Sentinel

Project Sentinel is the back end of NITDA's Social Media Trends Analytics Platform, which monitors Nigerian public
digital discourse. Analysts run **Sentinel flows**: a flow collects news articles and public social media posts on a
topic, uses AI to find the signals (trending topics and hashtags) in them, and analyses the sentiment, emotions and
narratives of the posts. Flagged content (hate speech, harassment, incitement, watchlist hits) raises alerts, and
dashboards, reports and exports summarise the results. Access is role-based, administrators sign in in two steps, and
every sign-in, change and export is recorded in an audit trail. BeeSoft builds and supports the platform for the
National Information Technology Development Agency (NITDA).

This repository is the back end: the Django REST API and its worker. The web console (Next.js) is a separate
repository, not part of this one; everything it does goes through the API documented in
[`docs/openapi.yaml`](docs/openapi.yaml).

- [Architecture](#architecture)
- [The BeeSoft Social API](#the-beesoft-social-api)
- [Requirements](#requirements) and [Setup](#setup)
- [Signing in to the API](#signing-in-to-the-api) and [Key endpoints](#key-endpoints)
- [Running flows](#running-flows)
- [Tests](#tests)
- [Management commands](#management-commands)
- [Deployment](#deployment), [Compliance pack](#compliance-pack)
- [Contributing and security](#contributing-and-security)

## Architecture

```
web console (separate repository)
        │ HTTPS, JWT
        ▼
REST API (Django 6, Django REST framework) ──┬──▶ database: SQLite (development), PostgreSQL 16 (production)
        │ queues flows and emails            │
        ▼                                    │
worker (Django-Q2) ──────────────────────────┘
        ├──HTTPS, client key──▶ BeeSoft Social API: news, social search, AI analysis, scraping
        └──▶ email (Resend)
```

The worker calls the BeeSoft Social API for everything a flow needs; the API calls it only to report its status.

### Apps

| App | What it holds |
|---|---|
| `flows` | The Sentinel flow engine, flow executions and recurring flow schedules |
| `integrations` | The BeeSoft Social API client and the services built on it: news, social search, AI analysis (prompts, response schemas), scraping |
| `listening` | Listening sessions, news articles and social posts; retention of collected data; erasure of an author's data |
| `signals` | Discovered signals (manual, AI-discovered, extracted from news) |
| `analysis` | Sentiment, emotion and narrative results |
| `enrichment` | Author profiles and threads from the enrichment step (off by default, below) |
| `alerts` | Flagged-content alerts, keyword and regular-expression watchlists, alert emails |
| `reporting` | Dashboard and analytics aggregates, reports (PDF), exports |
| `users` | Accounts (`AdminUser`, signed in by email), roles and permissions (RBAC), JWT sign-in |
| `mfa` | Two-step sign-in (TOTP authenticator apps, recovery codes) |
| `audit` | The append-only audit trail and its hash-chained seals |
| `system` | Health, service status and system metrics |
| `core` | Enums for statuses, flow types, modules, actions and role levels |
| `common` | Shared base model (UUID primary key, timestamps), field encryption, pagination, errors |

Settings are in `project_sentinel/settings/`: `development` (the default of `manage.py`) and `production` (the
containers; every secret from the environment, PostgreSQL).

### Flows

A flow is a list of steps that share one context object (`flows/engine/`). Each step is a module under
`flows/tasks/` with `execute_step(context) -> context`; a step declares the steps it depends on and may be optional.

| Flow | Steps |
|---|---|
| Autonomous (news-driven) | news ingestion → AI signal discovery → social listening → sentiment → narrative → enrichment (optional) |
| Directed (keyword-driven) | social listening → sentiment → narrative → enrichment (optional) |

`POST /api/v1/flows/initiate/` creates a listening session and a flow execution and queues
`flows.tasks_runner.execute_flow` for the worker. The execution records its status, current step and completed steps;
only a pending execution runs, and cancellation is checked before every step. Author enrichment is switched off on the
whole platform until NITDA's Data Protection Officer approves it (`ENRICHMENT_ENABLED`, below); while it is off, flows
skip the step.

### Roles

| Role | Level | Can |
|------|-------|-----|
| **Viewer** | 10 | Read signals, posts, articles, analytics and alerts |
| **Analyst** | 20 | + generate reports, export data, trigger enrichment, handle alerts |
| **Operator** | 30 | + start, cancel and schedule flows, manage sessions, signals and watchlists |
| **Administrator** | 40 | + manage users and roles, system status, the audit trail |

Permissions are checked by role level (`has_minimum_role_level`) or per module and action (`has_module_permission`,
backed by `ModulePermission` rows). The administrator-only endpoints check the role level alone, so a superuser
without the Administrator role cannot use them. Access tokens carry `role`, `role_level` and a `permissions` map, so
the console can adapt its pages without extra calls.

| Module | Action | Viewer | Analyst | Operator | Admin |
|--------|--------|:------:|:-------:|:--------:|:-----:|
| signals | view | Y | Y | Y | Y |
| signals | create/edit | - | - | Y | Y |
| signals | archive/activate | - | - | Y | Y |
| signals | enrich | - | Y | Y | Y |
| listening | view | Y | Y | Y | Y |
| listening | create/edit | - | - | Y | Y |
| flows | view | Y | Y | Y | Y |
| flows | initiate/cancel | - | - | Y | Y |
| flows | schedule/cancel_schedule | - | - | Y | Y |
| reporting | view | Y | Y | Y | Y |
| reporting | generate/export | - | Y | Y | Y |
| alerts | view | Y | Y | Y | Y |
| alerts | acknowledge/resolve/dismiss | - | Y | Y | Y |
| alerts | manage_watchlist | - | - | Y | Y |
| users | all actions | - | - | - | Y |
| system | view_system | - | - | - | Y |
| audit trail | view/export | - | - | - | Y |

Two-step sign-in is required for Administrators and for every superuser; other users may enrol by choice.

## The BeeSoft Social API

Sentinel gets news, social media posts, AI analysis and scraping from one external service, the **BeeSoft Social
API**. BeeSoft operates it, and it holds the accounts with the upstream data and AI providers; Sentinel never calls a
provider itself and holds no provider key. The service's source code belongs to BeeSoft and is not in this
repository, so you cannot run the service yourself. This repository holds Sentinel's side of the interface:

- `integrations/client.py`: the HTTP client. It sends the client key and a request id, maps the service's errors to
  `integrations/exceptions.py`, retries only connection failures and gateway errors, and never logs bodies or the key.
- `integrations/services/` (news, social search, scraping) and `integrations/ai/` (signal discovery, sentiment and
  narrative: the prompts, the response schemas and the checks of the answers stay in Sentinel).
- `integrations/tests/contract/`: the service's request, answer and error examples (listed in `index.json`), which
  the tests use.

Sentinel needs two settings to reach the service, `BEESOFT_SOCIAL_API_URL` and `BEESOFT_SOCIAL_API_KEY`. Without
them, sign-in, users, roles, the data views, alerts and reports all work; a flow fails at its first step that needs the
service (`BeeSoft Social API is not configured`), and `GET /api/v1/system/status/` reports the service as
`unconfigured`. The tests never need them (see [Tests](#tests)).

**To run flows, ask BeeSoft for a development client key**: contact BeeSoft's Project Manager (email and telephone
in section 7 of `compliance/docs/C-08-subcontractor-fourth-party-disclosure.md`). BeeSoft issues the service's
address and the key together; each key belongs to one named client, with its own rate limit and daily quota. Put both
in your `.env` (git-ignored) and never commit them.

The AI model is chosen by the service unless you pin one of its model aliases (`bsa-ai-1`, ...):
`SENTINEL_AI_MODEL`, or per task `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL`,
`SENTINEL_AI_NARRATIVE_MODEL`. Every analysis result records which service, task, model alias and build produced it
(`raw_result["ai"]`). With the production settings the service's address must use https (plain http only for
localhost or a Docker network alias).

Email (alert notifications) is separate: Sentinel sends it itself through Resend (`RESEND_API_KEY`); by default it
is printed to the console.

## Requirements

- Python 3.13 (the production image's version; 3.12 is the oldest that Django 6 accepts)
- The packages pinned in `requirements.txt` (Django 6.0, Django REST framework, Django-Q2, ...); `constraints.txt`
  pins every package, including indirect ones, exactly as in the production image
- SQLite for development (nothing to install); PostgreSQL 16 in production (Docker, `deploy/`)
- No key and no external service are needed to migrate, run the server or run the tests

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/BeeSoft-Office/project_sentinel.git
cd project_sentinel
```

### 2. Create a virtual environment

```bash
python3.13 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt -c constraints.txt
```

### 4. Configure the environment

```bash
cp .env.example .env
```

As copied, every setting is optional and everything except running a flow works. `.env.example` explains each
setting; those that matter for development:

| Setting | Development | Production |
|---|---|---|
| `BEESOFT_SOCIAL_API_URL`, `BEESOFT_SOCIAL_API_KEY` | Only to run flows; from BeeSoft ([above](#the-beesoft-social-api)) | Set by the deployment kit |
| `Q_CLUSTER_SYNC` | `True` runs flows inside the request, without a worker (debugging only) | Not read |
| `SECRET_KEY`, `FIELD_ENCRYPTION_KEY` | Optional (an insecure development default; the encryption key is derived from it) | `DJANGO_SECRET_KEY` and `FIELD_ENCRYPTION_KEY`, generated by the kit |
| `EMAIL_BACKEND`, `RESEND_API_KEY` | Empty: emails are printed to the console | Set by the deployment kit |
| `ENRICHMENT_ENABLED`, `DATA_RETENTION_DAYS` | Off and 0 (keep everything) | Decided by NITDA's Data Protection Officer |

Production does not read `.env`: its settings are listed in `deploy/sentinel.env.example`.

### 5. Create the database

```bash
python manage.py migrate
```

This creates `db.sqlite3` in the repository root (git-ignored), the four roles (Viewer, Analyst, Operator,
Administrator) with their permissions, and the worker's schedules (the daily retention purges, an audit seal every
10 minutes).

### 6. Create an administrator

```bash
read -rs SENTINEL_ADMIN_PASSWORD && export SENTINEL_ADMIN_PASSWORD   # type a password of at least 12 characters
python manage.py ensure_admin --email you@example.org
unset SENTINEL_ADMIN_PASSWORD
```

This creates an active superuser with the Administrator role. Use it rather than `createsuperuser` alone: the
administrator-only endpoints check the role, and an account made by `createsuperuser` has none, so its role level is
that of a Viewer (`/api/v1/users/`, `/api/v1/roles/` and `/api/v1/system/status/` answer 403). To give such an
account the role: `python manage.py ensure_admin --email <its email> --repair`. Further users are created through the
API (`POST /api/v1/users/`) or the console.

### 7. Run the development server

```bash
python manage.py runserver 8001
```

The API's routes are under `http://localhost:8001/api/v1/` (port 8001 is the convention; the web console expects
it), and `GET http://localhost:8001/health/` answers `{"status": "healthy", ...}`.

### 8. Run the worker

Flows, alert emails, scheduled flows and the daily purges run in a Django-Q2 worker. Start it in a second terminal,
with the same virtual environment:

```bash
python manage.py qcluster
```

Without a worker, a started flow is queued and stays pending. For local debugging you can set `Q_CLUSTER_SYNC=True`
in `.env` instead: each flow then runs inside the request that starts it.

## Signing in to the API

The API uses JWT bearer tokens.

1. Sign in: `POST /api/v1/auth/token/` with `email` and `password`. Users without two-step sign-in get the token
   pair (`access`, `refresh`) and a user summary.
2. Two-step sign-in (TOTP). It is required for Administrators and every superuser, so the administrator from setup
   step 6 gets, on the first sign-in, `{"mfa_setup_required": true, "mfa_token": "..."}` instead of tokens:
   - `POST /api/v1/auth/mfa/setup/` with the `mfa_token` returns the `secret`, an `otpauth://` URI and a QR code for an
     authenticator app;
   - `POST /api/v1/auth/mfa/setup/confirm/` with the `mfa_token` and a current `code` returns ten recovery codes (shown
     once) and the token pair.

   Later sign-ins answer `{"mfa_required": true, "mfa_token": "..."}`; send the token and a code (or a recovery code)
   to `POST /api/v1/auth/mfa/verify/`. `python manage.py reset_mfa --email <email>` removes an account's
   authenticator (it enrols again at its next sign-in). For scripts in development, this prints the current code:

   ```bash
   python -c "import pyotp; print(pyotp.TOTP('<secret>').now())"
   ```
3. Call the API with `Authorization: Bearer <access>`. Access tokens last 1 hour.
4. Refresh with `POST /api/v1/auth/token/refresh/` and `refresh`: refresh tokens rotate, last 1 day and are used once.
   Sign out with `POST /api/v1/auth/logout/` and `refresh`, which revokes it.

Sign-in and its second step are limited to 10 requests a minute per client.

## Key endpoints

[`docs/openapi.yaml`](docs/openapi.yaml) (OpenAPI 3.1) describes every route, with its request and answer; open it in
any OpenAPI viewer. The API itself serves no documentation pages. All routes are under `/api/v1/`; lists are paged
(`?page=`, `?page_size=` up to 100).

| Endpoint | Description |
|----------|-------------|
| `POST /api/v1/auth/token/` | Sign in |
| `POST /api/v1/auth/mfa/verify/` | Complete two-step sign-in |
| `POST /api/v1/auth/logout/` | Sign out (revokes the refresh token) |
| `GET /api/v1/users/me/` | Current user |
| `GET /api/v1/roles/` | Roles and their permissions (admin) |
| `POST /api/v1/user-roles/assign_role/` | Assign a role to a user (admin) |
| `POST /api/v1/flows/initiate/` | Start a Sentinel flow |
| `GET /api/v1/flows/{id}/progress/` | A flow's progress and results so far |
| `POST /api/v1/flows/{id}/terminate/` | Cancel a running flow |
| `GET`, `POST /api/v1/flows/schedules/` | Recurring flow schedules (daily, weekly or monthly; UTC) |
| `POST /api/v1/flows/schedules/{id}/run_now/` | Fire a schedule now |
| `GET /api/v1/signals/` | Discovered signals |
| `GET /api/v1/news/`, `GET /api/v1/posts/` | Collected news articles and social posts |
| `GET /api/v1/dashboard/overview/` | Dashboard figures (sessions, articles and posts, signals, analyses, flows) |
| `POST /api/v1/dashboard/reports/generate/` | Generate a report |
| `GET /api/v1/alerts/` | Flagged-content alerts, most severe first |
| `POST /api/v1/alerts/{id}/resolve/` | Resolve an alert, with an optional note |
| `GET /api/v1/alerts/watchlists/` | Keyword and regular-expression watchlists |
| `GET /api/v1/system/status/` | Status of the database, cache, worker and the BeeSoft Social API (admin) |
| `GET /api/v1/audit/events/` | The audit trail (admin) |
| `GET /health/` | The API process is alive (no sign-in) |

## Running flows

With the service's address and a client key in `.env` ([The BeeSoft Social API](#the-beesoft-social-api)), the
server and the worker running, sign in as an Operator or Administrator and start a flow:

```bash
curl -X POST http://localhost:8001/api/v1/flows/initiate/ \
  -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json" \
  -d '{"name": "Fuel price", "flow_type": "directed", "keywords": ["fuel price"], "platforms": ["twitter"]}'
```

An autonomous flow takes `news_categories` and `news_keywords` instead of `keywords`. Follow it with
`GET /api/v1/flows/{id}/progress/`. `GET /api/v1/system/status/` shows whether the service is reachable (`healthy`,
`degraded`, `unhealthy`, `unavailable` or `unconfigured`).

## Tests

```bash
python manage.py test        # ends with: OK (skipped=1)
```

The tests need no network, no key and no `.env`. `manage.py test` empties `BEESOFT_SOCIAL_API_URL` and
`BEESOFT_SOCIAL_API_KEY` whatever `.env` holds (`project_sentinel/settings/base.py`), so no test can reach a real
service. The tests that exercise the service answer in-process through `integrations.testing.fake_social_api` (an
httpx `MockTransport`) with the contract examples in `integrations/tests/contract/`. The one skipped test compares that
copy with the service's own examples; it runs only where the service's repository is checked out next to this one (or
`BEESOFT_SOCIAL_API_REPO` points at it), that is, at BeeSoft. Some tests provoke failures on purpose (refused keys,
unreadable AI answers); the development settings silence logging under `manage.py test`, so only the result shows.

```bash
python manage.py test flows                                                # one app
python manage.py test flows.tests.test_engine.FlowStepTests                # one class
python manage.py test flows.tests.test_engine.FlowStepTests.test_step_creation   # one test
python manage.py check && python manage.py makemigrations --check --dry-run      # also run by CI
```

Coverage (a development tool, not in `requirements.txt`):

```bash
pip install coverage==7.13.1
coverage run manage.py test
coverage report
```

The deployment kit has its own tests, with no server and no secrets (Docker needed): `bash deploy/tests/keys-test.sh`
and `bash deploy/tests/edge-rehearsal.sh`. On every push and pull request, GitHub Actions runs the checks and the
tests above, ShellCheck on the kit's scripts and the kit's tests (`.github/workflows/ci.yml`).

## Management commands

| Command | Purpose |
|---|---|
| `ensure_admin --email <email> [--reset-password \| --repair]` | Create or repair the administrator (password from `SENTINEL_ADMIN_PASSWORD`) |
| `reset_mfa --email <email>` | Remove an account's authenticator (lost phone) |
| `erase_author --platform <platform> --handle <handle> [--suppress] [--dry-run]` | Erase an author's collected data (data-subject request) |
| `purge_collected_data [--dry-run]`, `purge_audit_events [--dry-run]` | The retention purges (the worker runs them daily) |
| `verify_audit_chain [--seal]` | Check the audit trail's hash chain |
| `seed_load_data --yes` | Synthetic data for load tests (test stacks only) |
| `evaluate_ai [--model <alias>] [--repeat <n>]` | The AI evaluation (needs a client key; `compliance/README.md`) |
| `scrub_integration_history` | BeeSoft only: one-off clean-up of records stored before the BeeSoft Social API |

Each takes `--help`.

## Deployment

The platform runs in Docker. This back end provides the API, worker, database, backup and gateway; the web console
comes from its own repository. Staging, for test and demonstration only, is on BeeSoft's infrastructure
(https://sentinel.beesoft.com.ng); production is a VM on NITDA's infrastructure. Both are deployed with
`bash deploy/deploy.sh staging|production` from an operator's workstation, which needs SSH access to the target, the
web console's repository at the path in `deploy/deploy.env` and the environment's keys file. Everything about it
(architecture, first install, updates, operations, backups, the front door) is in
[`deploy/README.md`](deploy/README.md).

## Compliance pack

`compliance/` holds BeeSoft's documents and evidence for NITDA's DSGF Compliance and Close-out Checklist: the
Markdown sources of the documents, diagrams, test and scan evidence, and the tools that build them into Word and PDF
(`bash compliance/build.sh`, in Docker). [`compliance/README.md`](compliance/README.md) explains the layout and the
rules. A change that alters what the documents describe updates them too ([CONTRIBUTING.md](CONTRIBUTING.md)).

## Project structure

```
project_sentinel/
├── .github/           # CI workflow, pull request template
├── alerts/            # Flagged-content alerts and watchlists
├── analysis/          # Sentiment and narrative results
├── audit/             # Audit trail and its hash-chain seals
├── common/            # Shared base model and utilities
├── compliance/        # DSGF compliance documents, diagrams and evidence (compliance/README.md)
├── core/              # Enums
├── deploy/            # Docker deployment kit (deploy/README.md)
├── docs/              # OpenAPI specification
├── enrichment/        # Author enrichment
├── flows/             # Sentinel flow engine, executions and schedules
├── integrations/      # BeeSoft Social API client: news, social search, AI analysis, scraping
├── listening/         # Listening sessions, news articles and social posts
├── mfa/               # Two-step sign-in (TOTP)
├── project_sentinel/  # Django settings and URLs
├── reporting/         # Dashboards, analytics, reports and exports
├── signals/           # Signals
├── system/            # Health, status and metrics
└── users/             # Users, roles and permissions (RBAC)
```

## Contributing and security

- [CONTRIBUTING.md](CONTRIBUTING.md): branches, pull requests, checks, and the project's rules.
- [SECURITY.md](SECURITY.md): how to report a vulnerability (privately, never in an issue or pull request).

## License

Proprietary - All rights reserved.
