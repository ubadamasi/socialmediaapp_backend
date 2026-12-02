# Project Sentinel

Social Media and News Intelligence Platform for monitoring Nigerian public digital discourse.

## Overview

Project Sentinel provides automated intelligence gathering through:
- **Autonomous Sentinel Flow**: News-driven discovery that automatically identifies trending topics
- **Directed Sentinel Flow**: Keyword-driven monitoring for specific topics of interest

## Features

- Real-time news article monitoring and analysis
- Social media post collection (Twitter, Instagram)
- News, social search, AI analysis and scraping through one integration service, the BeeSoft Social API
- Signal detection and trend analysis
- Sentiment analysis
- Emotion analysis (anger, joy, sadness, surprise) bundled with sentiment
- Automated alerts for flagged content (hate speech, harassment, incitement, keyword/regex watchlist hits) with severity prioritization and email notifications via Resend
- Report generation and data export
- Role-based access control

## Role Hierarchy

Project Sentinel uses a hierarchical role-based access control system:

| Role | Level | Description |
|------|-------|-------------|
| **Viewer** | 10 | Read-only access to signals, posts, articles, analytics |
| **Analyst** | 20 | + Generate reports, trigger enrichment, export data |
| **Operator** | 30 | + Initiate/cancel flows, archive/activate signals, manage sessions |
| **Administrator** | 40 | Full access including user management and system settings |

### Permission Matrix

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

## Requirements

- Python 3.11+
- Django 5.0+
- PostgreSQL (production) or SQLite (development)

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd project_sentinel
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` with your settings. Sentinel gets news, social posts, AI analysis and scraping from one external
service, the BeeSoft Social API, so it needs only that service's address and this deployment's client key:

```bash
BEESOFT_SOCIAL_API_URL=http://127.0.0.1:8088   # a local instance (see the beesoft_social_api repository)
BEESOFT_SOCIAL_API_KEY=bsa_...                  # the client key issued for this deployment
```

Without them every flow step that needs the service fails, and `GET /api/v1/system/status/` reports it as
`unconfigured`. The optional `SENTINEL_AI_MODEL` (or, per task, `SENTINEL_AI_DISCOVERY_MODEL`,
`SENTINEL_AI_SENTIMENT_MODEL`, `SENTINEL_AI_NARRATIVE_MODEL`) pins the AI model to one of the service's model aliases;
left empty, the service's default for this deployment applies. With the production settings the URL must use https
(plain http only for localhost or a Docker network alias). The test suite never calls the service.

### 5. Run migrations

```bash
python manage.py migrate
```

This will create the database tables and set up default roles:
- Viewer, Analyst, Operator, Administrator

Existing users will be assigned roles based on their current permissions:
- `is_superuser=True` -> Administrator
- `is_staff=True` -> Operator
- Others -> Viewer

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver 8001
```

## API Documentation

API documentation is available at:
- OpenAPI spec: `docs/openapi.yaml`
- Swagger UI (when enabled): `/api/docs/`

### Authentication

The API uses JWT (JSON Web Token) authentication:

1. Obtain tokens: `POST /api/v1/auth/token/`
2. Include in requests: `Authorization: Bearer <access_token>`
3. Refresh tokens: `POST /api/v1/auth/token/refresh/`

JWT tokens include role information in claims:
- `role`: Role code (e.g., "analyst")
- `role_level`: Numeric level (10-40)
- `permissions`: Module-action permission map

### Key Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /api/v1/auth/token/` | Obtain JWT tokens |
| `GET /api/v1/users/me/` | Current user profile |
| `GET /api/v1/roles/` | List available roles (admin) |
| `POST /api/v1/user-roles/assign_role/` | Assign role to user (admin) |
| `POST /api/v1/flows/initiate/` | Start a Sentinel flow |
| `GET /api/v1/flows/schedules/` | List recurring flow schedules |
| `POST /api/v1/flows/schedules/` | Create a recurring schedule (daily/weekly/monthly, UTC) |
| `POST /api/v1/flows/schedules/{id}/run_now/` | Fire a schedule immediately |
| `GET /api/v1/signals/` | List detected signals |
| `GET /api/v1/news/` | List news articles |
| `GET /api/v1/posts/` | List social posts |
| `GET /api/v1/dashboard/overview/` | System metrics |
| `GET /api/v1/alerts/` | List flagged-content alerts (severity-ordered) |
| `POST /api/v1/alerts/{id}/resolve/` | Resolve an alert with an optional note |
| `GET /api/v1/alerts/watchlists/` | List org-wide keyword/regex watchlists |
| `POST /api/v1/reports/generate/` | Generate a report |

## Deployment

Production (https://sentinel.beesoft.com.ng) runs both this backend and the web console in Docker on one server.
From this repository, one command builds, uploads and rolls out a new version:

```bash
bash deploy/deploy.sh
```

Everything about it (architecture, first install, updates, operations, backups, the front door) is in
[`deploy/README.md`](deploy/README.md).

## Project Structure

```
project_sentinel/
├── analysis/          # AI analysis components
├── common/            # Shared models and utilities
├── core/              # Core enums and constants
├── docs/              # API documentation
├── enrichment/        # Data enrichment services
├── flows/             # Sentinel flow engine
├── integrations/      # BeeSoft Social API client (news, social, AI, enrichment)
├── listening/         # News and social listening
├── project_sentinel/  # Django settings
├── reporting/         # Reports and analytics
├── signals/           # Signal detection
├── system/            # System monitoring
└── users/             # User management and RBAC
```

## Testing

Run the test suite:

```bash
python manage.py test
```

Run with coverage:

```bash
coverage run manage.py test
coverage report
```

## License

Proprietary - All rights reserved.
