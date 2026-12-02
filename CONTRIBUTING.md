# Contributing to Project Sentinel

Project Sentinel is developed by BeeSoft for NITDA. This guide is for everyone who works on this repository: BeeSoft's
developers and the NITDA staff and contractors given access to it. Set up a working copy first ([README](README.md),
"Setup", steps 1 to 8).

## Branches and pull requests

- `main` is the branch everything is built from. Never push to it directly: every change reaches it through a pull
  request.
- Branch from an up-to-date `main` and name the branch after the change: `fix/flow-cancel-race`,
  `feature/alert-digest`, `docs/setup-windows`.
- Keep a pull request to one topic, and its commits small and focused. A commit message says what changed and why: a
  short first line naming the area (for example `Alerts: resolve keeps the reviewer's note`), and a body when the
  reason is not obvious.
- Open the pull request into `main` and fill in its template. The checks below run automatically (GitHub Actions,
  `.github/workflows/ci.yml`) and must pass. A BeeSoft reviewer approves and merges it.
- While a pull request is open, bring it up to date with `main` by rebasing or merging; resolve conflicts on your
  branch, never on `main`.

## Before you open a pull request

```bash
python manage.py check
python manage.py makemigrations --check --dry-run   # "No changes detected", or your migration is missing
python manage.py test                               # OK (skipped=1)
```

The tests need no network and no key (README, "Tests"); the one skipped test runs only at BeeSoft.

- A change to a model comes with its migration (`python manage.py makemigrations <app>`). Never edit a migration that
  is already on `main`; add a new one. A data migration needs a reverse step.
- A change to the API (routes, fields, answers, errors, permissions) updates [`docs/openapi.yaml`](docs/openapi.yaml)
  in the same pull request. The web console relies on it.
- A change to the deployment kit (`deploy/`) passes ShellCheck (`shellcheck -S warning` on the kit's scripts) and the
  kit's own tests: `bash deploy/tests/keys-test.sh` and `bash deploy/tests/edge-rehearsal.sh` (Docker needed).
- A new setting is read in `project_sentinel/settings/` and described in `.env.example` (development) and, if
  production needs it, in `deploy/sentinel.env.example`.

## How the code is written

- Follow the code around you: Django and Django REST framework conventions, one app per domain, `services.py` for
  logic that views and tasks share, tests in each app's `tests/` package. No formatter is enforced; keep to the
  existing style (PEP 8, lines up to 120 characters).
- Use the enums in `core/enums.py` (`FlowStatus`, `FlowType`, `Module`, `Action`, `RoleLevel`, ...) for statuses,
  types, modules and roles, never string literals.
- Read settings through python-decouple (`config('NAME', default=..., cast=...)`) in `project_sentinel/settings/`,
  with a safe development default. A secret has no default in production (`required(...)` in `production.py`).
- Check permissions with the classes in `users/permissions.py`, `user.has_module_permission(module, action)` or
  `user.has_minimum_role_level(level)`, never `is_superuser` alone. A new module or action adds its `ModulePermission`
  rows in a data migration.
- Record security-relevant actions (sign-in steps, changes to users and roles, exports, downloads) in the audit trail
  with `audit.services.record`.
- Logs carry identifiers, counts and statuses only: never passwords, tokens, keys, request or response bodies, post
  text or author handles.
- A new flow step is a module under `flows/tasks/` exporting `execute_step(context) -> context`, registered in the
  flow's `_setup_steps()` (`flows/engine/`).
- Every change in behaviour comes with tests. Tests never reach the network: give the code a fake service with
  `integrations.testing.fake_social_api(handler)` (patch `integrations.client.get_client`), or patch
  `<module>.ProviderRegistry`.

## The BeeSoft Social API

- All news, social media, AI and scraping traffic goes through the BeeSoft Social API, by way of the client and the
  services in `integrations/` (`ProviderRegistry` in flow steps). Never add a direct call to an outside data or AI
  service, or its SDK, anywhere in Sentinel.
- The service's interface (its contract) belongs to BeeSoft, which operates the service. A new capability, or a change
  to what a request or an answer carries, starts as a change to the service's contract: raise it with BeeSoft. Once
  BeeSoft publishes the new contract examples, they are copied into `integrations/tests/contract/` and the client and
  services are adapted. Never edit the examples there by hand.
- The prompts, the response schemas and the checks of the AI's answers stay in `integrations/ai/`. Posts go to the AI
  as text and platform only, never with author handles or Sentinel ids.
- Code, configuration, tests and technical documents refer to the BeeSoft Social API and its capabilities (news,
  social data, AI analysis, scraping), not to the providers behind it. The providers are disclosed in compliance
  document C-08 (and in the other disclosure documents listed in [`compliance/README.md`](compliance/README.md));
  other documents refer to a provider by its C-08 ID (P1 to P4). Model aliases such as `bsa-ai-1` may appear anywhere.

## What never goes into the repository

- Secrets of any kind: keys, passwords, tokens, certificates, SSH keys.
- `.env` and the deployment keys files (`.env.staging`, `.env.production`), or a server's `sentinel.env`.
- Databases and dumps (`db.sqlite3`, `*.dump`), collected data (posts, articles, exports, reports), logs, and
  screenshots that show personal data.

`.gitignore` covers the usual cases; check `git status` and `git diff --cached` before every commit. Deleting a file
in a later commit leaves it in the history, so if a secret or personal data reaches a commit you have pushed, report
it privately at once ([SECURITY.md](SECURITY.md)).

## The compliance pack

`compliance/` holds BeeSoft's documents and evidence for NITDA's DSGF checklist
([`compliance/README.md`](compliance/README.md)).

- `compliance/FACTS.md` is the fact base every document must agree with. When a change alters something it records
  (a feature, a control, a setting, a version, a test count), update FACTS.md first; the documents follow, and are
  rebuilt with `bash compliance/build.sh`.
- Never mark a checklist item "Verified", and never claim an approval, clearance or certification that has not been
  granted. Only NITDA (the Desk Officer, with the ITSA&G reviewer) verifies an item.
- A change to scope, design, hosting, integrations, data categories or the AI model is notifiable: it gets an entry in
  the change log (`compliance/docs/C-02-change-log.md`), and BeeSoft notifies the Desk Officer before it is
  implemented. Say so in the pull request, and link the entry.
- Documents are in British English, plain and exact, and hold no secrets and no server addresses.

## Reporting a security issue

Never in an issue or a pull request: follow [SECURITY.md](SECURITY.md).
