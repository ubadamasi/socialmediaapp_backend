---
ref: D-08
title: Source Code and Asset Deposit Plan
item: Source code (Phase I and Phase II), models, data pipelines, build scripts and credentials deposited in a NITDA-controlled repository
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
---

# 1. Purpose and scope

This document is the Contractor's plan for checklist item D-08 (DSGF reference Ph3 D). It says what BeeSoft deposits in a NITDA-controlled repository, how the transfer is made, how a clean build from NITDA's repository is verified, where the licences of third-party components are recorded, and how the deposit is accepted.

The checklist asks the Contractor to "transfer all assets and confirm a clean build from the NITDA repository", and the Desk Officer to "verify access and a test build with ITSA&G".

| Checklist element | Where |
|:-------------------------------------------|:-------------------------------------------------------------|
| Source code, Phase I and Phase II | §2.1, §2.2 |
| Models | §2.2 (no model is trained; prompts and evaluation sets are deposited) |
| Data pipelines | §2.2 |
| Build scripts | §2.2 |
| Credentials | §3 (never in the repository; sealed list through NITDA's custody process) |
| Transfer to a NITDA-controlled repository | §4 |
| Clean build from the NITDA repository | §5 |
| Third-party licences | §6; per component in the SBOMs (C-04) |
| Acceptance (access and test build verified with ITSA&G) | §7 |

Related documents: A-05 Phase I assets; B-01 High-Level and Low-Level Design (component list, §9); B-03 Security Design and Threat Model; B-05 AI Governance; C-03 secure-development evidence; C-04 SBOM Report; D-07 Technical Documentation (deployment manual); D-09 final SBOM; E-07 close-out.

# 2. What is deposited

## 2.1 Repositories

| Repository | Content | History |
|:----------------------------|:--------------------------------------------------------------------------------------------|:-------------|
| `project_sentinel` (backend) | Django applications, flow engine and steps, provider integrations, AI prompts, output schemas and evaluation harness, migrations, tests, deploy kit (`deploy/`), API specification (`docs/openapi.yaml`), compliance pack (`compliance/`) | Full git history: every branch and tag |
| `project-sentinel-web` (web console) | Next.js console, its Dockerfile, `package.json` and `package-lock.json`, a copy of the API specification | Full git history: every branch and tag |

Phase I and Phase II code are in the same two repositories: Phase II continues the Phase I platform. The history before Phase II, and the IP position on the Phase I code, are confirmed by BeeSoft and NITDA Legal in A-05 ([BeeSoft confirmation of the Phase I delivery history and IP position]).

## 2.2 Asset inventory

| Asset | Where in the deposit | Notes |
|:-------------------------------|:----------------------------------------------------------------|:--------------------------------------------|
| Application source code | Backend: `alerts/`, `analysis/`, `audit/`, `common/`, `core/`, `enrichment/`, `flows/`, `integrations/`, `listening/`, `mfa/`, `reporting/`, `signals/`, `system/`, `users/`, `project_sentinel/`. Console: `app/`, `components/`, `lib/`, `hooks/`, `store/`, `types/`, `config/`, `public/` | Python and TypeScript |
| Data pipelines | `flows/` (engine, steps, runner, schedules), `integrations/` (provider adapters and registry), `alerts/services.py`, `listening/retention.py`, `audit/seals.py` | Described in B-01 §6 and §11 |
| AI models | None trained or fine-tuned by Sentinel. Sentinel calls the Google Gemini API; there are no model weights to deposit | The model is a setting (B-01 §11.4) |
| AI prompts and output schemas | `integrations/ai/prompts.py`, `integrations/ai/schemas.py` | Versioned in git |
| AI evaluation harness and datasets | `integrations/evaluation/` (runner, metrics); datasets in `integrations/evaluation/data/`: `sentiment_seed.json`, `counterfactual.json`, `discovery_articles.json`; command `manage.py evaluate_ai` | Synthetic data (B-05) |
| AI evaluation results | `compliance/evidence/ai-eval/` | One folder per run (B-05, C-05) |
| Database schema | `*/migrations/`, including the audit trail's protection triggers | Applied by the `migrate` step |
| Tests | `*/tests/` and `tests.py` files: the backend's automated tests (number per release in C-05) | Run by `python manage.py test` |
| Dependency definitions | `requirements.txt` (direct, pinned), `constraints.txt` (frozen lock of the API image); `package.json`, `package-lock.json` | Exact versions |
| Build scripts and deploy kit | `deploy/`: `compose.yaml`, `compose.standalone.yaml`, Dockerfiles of the api, gateway, edge, backup and db images, `make_bundle.sh`, `deploy.sh`, `setup.sh`, `update.sh`, `dc.sh`, `lib.sh`, `sentinel.env.example`, `environments/`; the console's `Dockerfile` | D-07 is the manual |
| API specification | `docs/openapi.yaml` (and the console's copy) | OpenAPI 3.1 (B-01 §10) |
| Compliance pack | `compliance/`: document sources, diagrams, tools (`security-scan.sh`, `load-test.sh`, the document build), evidence (scans, AI evaluation) | The built Word and PDF files are delivered through the Desk Officer |
| SBOMs | One CycloneDX file per image per release, copied by each deployment to `compliance/evidence/releases/<version>/sbom/` | Kept out of git by `.gitignore`; deposited as a release archive (§4 step 7) |
| Documentation | `README.md` files, `deploy/README.md`, developer notes | Plus this document pack |

## 2.3 What is never in the repository

- **Credentials and secrets**: the provider keys files (`.env`, `.env.production`), the server's settings file (`/opt/sentinel/state/sentinel.env`), the administrator's initial password (`admin-credentials.txt`), the backup private key, SSH keys and TLS private keys.
- **Data**: local databases (`db.sqlite3`, `test_db.sqlite3`) and any collected data.
- **Build output and dependencies**: `venv`, `node_modules`, `.next`, `dist`.

Controls: `.gitignore` in both repositories; `make_bundle.sh` refuses a release bundle that would carry `.env` files, databases, keys or certificates; the shipped bundle is scanned for secrets with Gitleaks (C-03); the full history of both repositories is scanned before the transfer (§4 step 3). Local tool folders (for example `.claude`, `.qodo`, `.vercel`, `.idea`) are never packed into release bundles.

# 3. Credentials and accounts

Credentials are not committed to the repository. BeeSoft hands them over through NITDA's secrets custody process ([NITDA secrets custody process and custodian]) as a **sealed list of the accounts and keys** the platform uses, each with its purpose and the place it is configured. No secret value appears in any document of this pack. Every provider key used in production is **issued under NITDA's own provider accounts**; BeeSoft's accounts, used on staging, are not transferred and are never used in production.

| Account or key | Purpose | Configured in | At handover |
|:-------------------------------------------|:------------------------------|:--------------------------------------|:------------------------------------------------|
| NewsData.io account and API key | News ingestion | `NEWSDATA_API_KEY` | NITDA opens its own account (paid plan, A-06); key issued under it |
| API Direct account and API key | X and Instagram post search | `APIDIRECT_API_KEY` | NITDA's own account; key issued under it |
| Google Cloud project with billing; Gemini API key | AI analysis (paid tier) | `GEMINI_API_KEY` | NITDA's own project; key issued under it |
| Resend account, API key and verified sending domain | Alert emails | `RESEND_API_KEY`, `DEFAULT_FROM_EMAIL` | NITDA's own account; domain records in NITDA's DNS |
| Apify account and API token | Enrichment | `APIFY_API_KEY` | Only if the DPIA approves enrichment; NITDA's own account |
| Django secret key, database password, field-encryption key | Platform | `/opt/sentinel/state/sentinel.env` | Generated on NITDA's VM at installation; never leave it. The custodian keeps a copy of the field-encryption key with the backup key (D-07 §5.8) |
| Bootstrap administrator account | First sign-in | `/opt/sentinel/state/admin-credentials.txt` | Initial password shown once to the deployer and passed to NITDA's administrator through [NITDA's secure channel]; changed at first sign-in, with two-step sign-in |
| Backup encryption key pair (`age`) | Backup encryption | `SENTINEL_BACKUP_AGE_RECIPIENT` (public key only), in `deploy/environments/production.env` and, from the installation, in the server's settings | Generated by NITDA's custodian before the first installation, so that the first backup is already encrypted; private key offline |
| TLS certificate and key (mode `files`) | HTTPS | `/opt/sentinel/tls/` | NITDA's PKI |
| SSH access to the production VM | Deployment and operations | `deploy/environments/production.env` (host and key path only; no key material) | NITDA-issued keys for named people |
| Repository accounts | Development and support | NITDA's repository platform | NITDA-issued, named, with two-step sign-in, for the warranty period |
| Domain name and DNS | The production hostname | NITDA's DNS | NITDA |

# 4. Transfer procedure

1. **NITDA prepares the repositories.** On [NITDA repository platform], in [NITDA group or organisation], two private repositories named `project_sentinel` and `project-sentinel-web`, administered by [NITDA repository administrators]. Two-step sign-in required for every member; the platform's audit log on.

2. **NITDA grants access**: NITDA repository administrators, administration (permanent); ITSA&G reviewers, read (permanent); NITDA ITD operations, read, and pull requests for `deploy/environments/` (permanent); named BeeSoft engineers ([names]), write through pull requests, until [end of warranty].

3. **BeeSoft prepares the deposit.** All work committed in both repositories; the release deployed for clearance tagged in both (`release-[version]`); a deposit tag `deposit-[YYYY-MM-DD]` in both; a secrets scan of the full history of both repositories (Gitleaks 8.30.1, `git` mode). Any finding is resolved before the transfer and recorded in C-03.

4. **BeeSoft pushes both repositories with their full history**, from BeeSoft's master copies, for each repository (the console's repository has no remote yet: its bare clone is made from the master working copy's path):

    ```
    git clone --bare [BeeSoft URL of the repository] repository.git
    cd repository.git
    git push [NITDA URL of the repository] --all
    git push [NITDA URL of the repository] --tags
    ```

5. **NITDA and BeeSoft check the transfer** in a fresh clone from NITDA's repository:

    ```
    git clone [NITDA URL of the repository] check && cd check
    git rev-parse deposit-[YYYY-MM-DD]
    git rev-list --all --count
    git tag
    ```

    The commit of the deposit tag and the number of commits must equal those in BeeSoft's master copy; every tag must be present. The results go in the acceptance record (§7).

6. **NITDA protects the main branch** of both repositories: no direct pushes; changes by pull request with at least one approval by [NITDA-designated reviewers]; no force-push; no deletion of `main`; release and deposit tags protected. Where NITDA's platform runs pipelines, the test suite of §5 step 2 becomes a required check ([NITDA CI service, if any]).

    Code review and CI today: **not yet in place**. Phase I and the changes of 22 November 2026 were made on the main branch without recorded pull-request review, and neither repository has CI. Planned (BeeSoft, from Month 2 of Phase II): every change goes through a reviewed pull request, with branch protection and CI running the tests and the scans (C-03); this step carries the same rules into NITDA's repositories.

7. **BeeSoft deposits the release archives** that git does not hold: the SBOMs of each release (`compliance/evidence/releases/<version>/sbom/`) and the built document pack (Word and PDF), as release attachments or in [NITDA location for release archives].

8. **NITDA's repository becomes the system of record.** From the deposit on, every release is built from it and tagged in it (D-07 §5.6). BeeSoft's own copies are kept or deleted as the contract's IP and source-code clauses say ([NITDA Legal: IP and source-code clause]).

9. **At close-out** (E-07), NITDA removes BeeSoft's write access and BeeSoft confirms that it holds no residual access.

\newpage

# 5. Clean-build verification from the NITDA repository

The verification shows that the platform can be tested, built, described (SBOM) and packaged from NITDA's repository alone. BeeSoft runs it with ITSA&G as witness, on a build host provided by [NITDA build host]: Linux or macOS with `git`, `tar`, Docker Engine 25 or later with the Compose v2 plugin, Python 3.13, and access to Docker Hub, PyPI, the npm registry, the Alpine and Debian package repositories and Google Fonts (the console's fonts, fetched when it is built), or NITDA's mirrors.

**Step 1: clone the deposit.** The deploy kit expects the console's repository at the path set in `deploy/deploy.env` (`../../../react_project/project-sentinel-web` from the backend's root), so the clones follow that layout:

```
mkdir -p sentinel-verify/python_project/project_sentinel sentinel-verify/react_project
cd sentinel-verify
git clone [NITDA URL of project_sentinel] python_project/project_sentinel/project_sentinel
git clone [NITDA URL of project-sentinel-web] react_project/project-sentinel-web
git -C python_project/project_sentinel/project_sentinel checkout deposit-[YYYY-MM-DD]
git -C react_project/project-sentinel-web checkout deposit-[YYYY-MM-DD]
cd python_project/project_sentinel/project_sentinel
```

If BeeSoft changes `SENTINEL_WEB_REPO` in `deploy/deploy.env` to a simpler layout before the deposit, the paths change accordingly.

**Step 2: automated tests.**

```
python3.13 -m venv /tmp/sentinel-venv
. /tmp/sentinel-venv/bin/activate
pip install -r requirements.txt -c constraints.txt
python manage.py test
deactivate
```

Expected: result `OK`, with the number of tests reported in the release's test report (C-05). The tests use the development settings and SQLite, and need no provider key.

**Step 3: container images.**

```
docker build -f deploy/api/Dockerfile -t sentinel-api:verify .
docker build -t sentinel-gateway:verify deploy/gateway
docker build -t sentinel-backup:verify deploy/backup
docker build -t sentinel-edge:verify deploy/edge
docker build -t sentinel-db:verify deploy/db
docker build --build-arg NEXT_PUBLIC_API_URL=https://[production hostname] \
  -t sentinel-web:verify ../../../react_project/project-sentinel-web
```

Expected: six images built without error (the gateway and edge builds also check their Caddy configurations). The API image installs exactly the versions in `constraints.txt`; the console image installs exactly those in `package-lock.json`.

**Step 4: SBOMs**, made as the deploy kit makes them (Syft without network access):

```
mkdir -p /tmp/sbom-in sbom-verify
for name in api web gateway backup edge db; do
  docker save sentinel-$name:verify -o /tmp/sbom-in/$name.tar
done
for name in api web gateway backup edge db; do
  docker run --rm --network none -v /tmp/sbom-in:/in:ro -v "$PWD/sbom-verify:/out" anchore/syft:v1.57.2 \
    docker-archive:/in/$name.tar -o cyclonedx-json=/out/sentinel-$name.cdx.json -q
done
```

Expected: six CycloneDX files. The Python and console packages, with their versions, must equal those in the release's SBOMs (C-04). Operating-system packages may be newer, because each build applies the distributions' latest security updates and base-image tags such as `python:3.13-slim-bookworm` move to the latest patch release.

**Step 5: release bundle**, which also runs the bundle's checks for secrets and local data:

```
bash deploy/make_bundle.sh
```

Expected: the last line names `dist/sentinel-<backend>-<web>.tar.gz`, without `-dirty`, and the `BUNDLE` file inside records the commits of the deposit tag. `make_bundle.sh` works with the `tar` of a Linux build host (GNU tar) as with that of macOS; it chooses the options for the one it finds.

**Step 6 (recommended): installation test.** Install the bundle on a NITDA test VM with `deploy.sh` (an environment file naming the test VM, TLS mode `internal` and a backup public key, as in D-07 §5.3) and run the checks of D-07 §5.5.

**Step 7: document pack.** `bash compliance/build.sh` builds the Word and PDF files of the pack into `compliance/dist/`.

| Criterion | Expected |
|:----------------------------------------------|:---------------------------------------------------------------|
| Clones from NITDA's repository | Deposit tag present in both repositories |
| Automated tests | `OK`; number of tests as in C-05 |
| Images | Six images built, no error |
| SBOMs | Six CycloneDX files; application packages equal to the release's SBOMs (C-04) |
| Bundle | Built, not `-dirty`, commits equal to the deposit tag; no refusal |
| Installation test (if run) | All services healthy; checks of D-07 §5.5 passed |

**Reproducibility.** Python and console packages are fixed by `constraints.txt` and `package-lock.json`. Base images are fixed by tag, not by digest, and the backup image's `age` package comes from the Alpine repository, so a rebuild months later can contain newer operating-system packages; each release's SBOM records what it contained. Pinning base images by digest, for bit-for-bit rebuilds, is an option for NITDA ([NITDA decision on base-image pinning]).

# 6. Third-party licences

The licence of every component of every image of a release is recorded in that release's CycloneDX SBOM and reviewed in C-04 (final SBOM: D-09). B-01 §9 declares the main components with their versions and licences.

- **Direct dependencies** are under permissive licences (MIT, BSD-3-Clause, Apache-2.0, ISC, PSF-2.0, the PostgreSQL Licence), except the PostgreSQL driver psycopg (LGPL-3.0), which is used unmodified as a library.
- **Base images** (Debian 12 and Alpine Linux, from the official Python, Node.js, Caddy and PostgreSQL images) contain operating-system packages under their distributions' licences, some of them GPL, used unmodified.
- **Tools** used to verify and document the platform, not deployed with it (B-01 §9.5), include Semgrep (LGPL-2.1) and k6 (AGPL-3.0).
- **Sentinel's own code**: its licence and NITDA's rights in it are set by the contract ([NITDA Legal: IP and source-code clause]; A-01). The API specification currently names its licence "Proprietary (NITDA)"; it will be aligned with the contract.

# 7. Acceptance record

To be completed at the deposit, signed and filed by the Desk Officer.

| Field | Value |
|:-----------------------------------------------------|:--------------------------------------------------------|
| Deposit reference | [deposit reference] |
| Date of deposit | [date] |
| NITDA repository URLs | [NITDA URL of project_sentinel]; [NITDA URL of project-sentinel-web] |
| Deposit tag and commits | deposit-[YYYY-MM-DD]: backend [commit]; web [commit] |
| Release deployed for clearance | release-[version] |
| History check (commit counts equal to BeeSoft's master copies) | Backend: [count]; web: [count]; equal: [yes or no] |
| Secrets scan of the full history | [result; C-03 reference] |
| Access granted (who, what, until when) | [list] |
| Branch protection configured | [yes or no; settings] |
| Release archives deposited (SBOMs, document pack) | [location] |
| Sealed list of accounts and keys received | [custody reference; custodian] |
| Clean build: tests | [number run; OK] |
| Clean build: images | [6 built] |
| Clean build: SBOMs | [6 files; comparison with C-04] |
| Clean build: bundle | [file name; not dirty; commits] |
| Installation test (if run) | [result] |
| Deviations and actions | [list] |
| BeeSoft representative | [name, designation, signature, date] |
| NITDA Desk Officer | Dr. Adamu Sani; [signature, date] |
| ITSA&G reviewer (witness of the test build) | [name, signature, date] |

# 8. After the deposit

- Every release is built from NITDA's repository, tagged there, and recorded in the change log (C-02).
- Every change reaches `main` through a reviewed pull request, with CI running the tests and scans where NITDA's platform provides it (§4 step 6).
- Every release's SBOMs and the updated document pack are added to the release archives (§4 step 7).
- The SBOMs are refreshed and resubmitted every year, with the VAPT re-test (E-05).
- AI prompts, evaluation datasets and evaluation results stay in the repository, so every model or prompt change can be traced (B-05).

# 9. Inputs needed

| Placeholder | From | Used in |
|:------------------------------------------------------|:------------------------|:------------------|
| [BeeSoft confirmation of the Phase I delivery history and IP position] | BeeSoft; NITDA Legal (A-05) | §2.1 |
| [NITDA secrets custody process and custodian]; [NITDA's secure channel] | NITDA | §3 |
| [NITDA repository platform]; [NITDA group or organisation]; [NITDA repository administrators] | NITDA ITD | §4 |
| [names] of BeeSoft engineers; [end of warranty] | BeeSoft; contract | §4 |
| [BeeSoft URL of the repository]; [NITDA URL of the repository], [NITDA URL of project_sentinel], [NITDA URL of project-sentinel-web] | BeeSoft; NITDA ITD | §4, §5, §7 |
| [version]; [YYYY-MM-DD] of the deposit tag | BeeSoft | §4, §5, §7 |
| [NITDA-designated reviewers]; [NITDA CI service, if any] | NITDA ITD | §4 |
| [NITDA location for release archives] | NITDA ITD | §4 |
| [NITDA Legal: IP and source-code clause] | NITDA Legal (A-01) | §4, §6 |
| [NITDA build host] | NITDA ITD | §5 |
| [production hostname] | NITDA ITD (B-02) | §5 |
| [NITDA decision on base-image pinning] | NITDA ITD | §5 |
| Acceptance record fields: [deposit reference], [date], [commit], [count], [yes or no], [result; C-03 reference], [list], [yes or no; settings], [location], [custody reference; custodian], [number run; OK], [6 built], [6 files; comparison with C-04], [file name; not dirty; commits], [result], [name, designation, signature, date], [signature, date], [name, signature, date] | BeeSoft, NITDA, ITSA&G | §7 |
