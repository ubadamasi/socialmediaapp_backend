---
ref: D-08
title: Source Code and Asset Deposit Plan
item: Source code (Phase I and Phase II), models, data pipelines, build scripts and credentials deposited in a NITDA-controlled repository
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Integration code is now the BeeSoft Social API client; new interface deposit (the service's contract examples, the client and its contract tests) and new section 2.4 (the service's own source code is not deposited; escrow an option for Procurement and Legal); credentials reduced to the service's production client key and NITDA's email keys; open values stated by owner instead of placeholders; the back end's contributor files and CI (§2.1, §2.2, §4 step 6); expected test result (§5 step 2); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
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
| Supporting: the BeeSoft Social API, BeeSoft's integration service | §2.2 (its interface, deposited); §2.4 (its own source code, not deposited) |

Related documents: A-05 Phase I assets; B-01 High-Level and Low-Level Design (component list, §9; integration client, §11.3); B-03 Security Design and Threat Model; B-05 AI Governance; C-02 Change Log (CL-42 to CL-50); C-03 secure-development evidence; C-04 SBOM Report; C-08 Sub-contractor and Fourth-Party Provider Disclosure (P0, the BeeSoft Social API); D-07 Technical Documentation (deployment manual); D-09 final SBOM; E-07 close-out.

# 2. What is deposited

## 2.1 Repositories

| Repository | Content | History |
|:----------------------------|:--------------------------------------------------------------------------------------------|:-------------|
| `project_sentinel` (backend) | Django applications, flow engine and steps, the BeeSoft Social API client with its contract examples and tests, AI prompts, output schemas and evaluation harness, migrations, tests, deploy kit (`deploy/`), API specification (`docs/openapi.yaml`), compliance pack (`compliance/`), contributor guide and security policy (`CONTRIBUTING.md`, `SECURITY.md`), CI workflow and pull-request template (`.github/`) | Full git history: every branch and tag |
| `project-sentinel-web` (web console) | Next.js console, its Dockerfile, `package.json` and `package-lock.json`, a copy of the API specification | Full git history: every branch and tag |

Phase I and Phase II code are in the same two repositories: Phase II continues the Phase I platform. The history before Phase II, and the IP position on the Phase I code, are confirmed by BeeSoft and NITDA Legal in A-05; BeeSoft's confirmation of the Phase I delivery history and IP position is still to be supplied.

The BeeSoft Social API, BeeSoft's integration service through which the platform reaches news, social data and AI analysis (C-02 CL-42), has its own repository. It is not part of this deposit (§2.4).

## 2.2 Asset inventory

| Asset | Where in the deposit | Notes |
|:-------------------------------|:----------------------------------------------------------------|:--------------------------------------------|
| Application source code | Backend: `alerts/`, `analysis/`, `audit/`, `common/`, `core/`, `enrichment/`, `flows/`, `integrations/`, `listening/`, `mfa/`, `reporting/`, `signals/`, `system/`, `users/`, `project_sentinel/`. Console: `app/`, `components/`, `lib/`, `hooks/`, `store/`, `types/`, `config/`, `public/` | Python and TypeScript |
| Data pipelines | `flows/` (engine, steps, runner, schedules), `integrations/` (the BeeSoft Social API client, the services built on it and the registry), `alerts/services.py`, `listening/retention.py`, `audit/seals.py` | Described in B-01 §6 and §11 |
| Interface of the BeeSoft Social API | `integrations/tests/contract/`: the service's request, answer and error examples (27, with their `index.json`), copied from the examples of its contract (version 1); the client (`integrations/client.py`, `integrations/exceptions.py`), the interfaces (`integrations/base/`) and the services (`integrations/services/`, `integrations/ai/analysis.py`); the tests `integrations/tests/test_contract.py`, `test_client.py`, `test_services.py` and `test_ai_analysis.py`, with the in-process test double `integrations/testing.py` | Every request, answer and error the platform uses (B-01 §7 and §11.3). The contract tests check that every answer example is read and that requests carry only the fields the examples use. With these, a compatible service, from BeeSoft or another supplier, can be put in its place by changing the service's address and key (`BEESOFT_SOCIAL_API_URL`, `BEESOFT_SOCIAL_API_KEY`) (§2.4) |
| AI models | None trained or fine-tuned by Sentinel or by the BeeSoft Social API. Sentinel calls the service's AI capability and names a model only by an immutable alias (`bsa-ai-1` by default); B-05 names the model behind each alias. There are no model weights to deposit | The alias is a setting (B-01 §11.4) |
| AI prompts and output schemas | `integrations/ai/prompts.py`, `integrations/ai/schemas.py` | Versioned in git; unchanged by the move to the BeeSoft Social API |
| AI evaluation harness and datasets | `integrations/evaluation/` (runner, metrics); datasets in `integrations/evaluation/data/`: `sentiment_seed.json`, `counterfactual.json`, `discovery_articles.json`; command `manage.py evaluate_ai` | Synthetic data (B-05); runs through the BeeSoft Social API and evaluates an alias |
| AI evaluation results | `compliance/evidence/ai-eval/` | One folder per run, named by date and, since 2 December 2026, by alias (B-05, C-05) |
| Database schema | `*/migrations/`, including the audit trail's protection triggers | Applied by the `migrate` step |
| Tests | `*/tests/` and `tests.py` files: the backend's automated tests (number per release in C-05) | Run by `python manage.py test` |
| Dependency definitions | `requirements.txt` (direct, pinned), `constraints.txt` (frozen lock of the API image); `package.json`, `package-lock.json` | Exact versions |
| Build scripts and deploy kit | `deploy/`: `compose.yaml`, `compose.standalone.yaml`, Dockerfiles of the api, gateway, edge, backup and db images, `make_bundle.sh`, `deploy.sh`, `setup.sh`, `update.sh`, `dc.sh`, `lib.sh`, `sentinel.env.example`, `environments/`; the console's `Dockerfile` | D-07 is the manual |
| API specification | `docs/openapi.yaml` (and the console's copy) | OpenAPI 3.1 (B-01 §10) |
| Compliance pack | `compliance/`: document sources, diagrams, notices to the Desk Officer (`compliance/notices/`), tools (`security-scan.sh`, `load-test.sh`, the document build), evidence (scans, AI evaluation, verification records) | The built Word and PDF files are delivered through the Desk Officer |
| SBOMs | One CycloneDX file per image per release, copied by each deployment to `compliance/evidence/releases/<version>/sbom/` | Kept out of git by `.gitignore`; deposited as a release archive (§4 step 7) |
| Documentation | `README.md` files, `deploy/README.md`, developer notes; for the back end also `CONTRIBUTING.md` (how changes are made and checked) and `SECURITY.md` (how to report a vulnerability) | Plus this document pack |

## 2.3 What is never in the repository

- **Credentials and secrets**: the keys files (`.env`, `.env.staging`, `.env.production`: the BeeSoft Social API client key and the email keys), the server's settings file (`/opt/sentinel/state/sentinel.env`), the administrator's initial password (`admin-credentials.txt`), the backup private key, SSH keys and TLS private keys.
- **Data**: local databases (`db.sqlite3`, `test_db.sqlite3`) and any collected data.
- **Build output and dependencies**: `venv`, `node_modules`, `.next`, `dist`.

Controls: `.gitignore` in both repositories; `make_bundle.sh` refuses a release bundle that would carry `.env` files, databases, keys or certificates; the shipped bundle is scanned for secrets with Gitleaks (C-03); the full history of both repositories is scanned before the transfer (§4 step 3). Local tool folders (for example `.claude`, `.qodo`, `.vercel`, `.idea`) are never packed into release bundles.

## 2.4 Not deposited: the BeeSoft Social API's source code

The BeeSoft Social API is BeeSoft's own service, with its own repository and deploy kit, operated by BeeSoft as NITDA's processor (C-02 CL-44; C-08 P0). It is not a Deliverable embedded in the platform, so its source code is not part of this deposit. Continuity of the service rests on:

- **the service arrangement**: the NITDA–BeeSoft processor agreement, to be agreed by NITDA Procurement and Legal with BeeSoft before production (C-08 §4.2, P0);
- **the exit and close-out checklist** (E-07), which records whether the service continues or ends at close-out, and what BeeSoft confirms when it ends;
- **the interface deposit** (§2.2): the requests, answers and errors the platform uses, with the client and its contract tests, so that NITDA can have the interface provided by another service if the arrangement ends.

Escrow of the service's source code is an option for NITDA Procurement and Legal to decide with BeeSoft. The service's security scans are summarised, as counts, in C-03; their raw results stay in its repository and are available on request.

# 3. Credentials and accounts

Credentials are not committed to the repository. BeeSoft hands them over through NITDA's secrets custody process, with a custodian NITDA names, as a **sealed list of the accounts and keys** the platform uses, each with its purpose and the place it is configured. No secret value appears in any document of this pack.

Production holds two external keys: the **BeeSoft Social API client key** that BeeSoft issues for production (`sentinel-production`), and the keys of **NITDA's own email account**. The providers behind the BeeSoft Social API (C-08, P1 to P4) are BeeSoft's sub-processors, on BeeSoft's accounts: NITDA holds no account with them, and the platform holds none of their keys (C-02 CL-44). Staging uses its own client key (`sentinel-staging`) and BeeSoft's email account; neither is transferred, and neither is used in production.

| Account or key | Purpose | Configured in | At handover |
|:-------------------------------------------|:------------------------------|:--------------------------------------|:------------------------------------------------|
| BeeSoft Social API client key (`sentinel-production`) | News, public X and Instagram posts, and AI analysis, through the BeeSoft Social API | `BEESOFT_SOCIAL_API_KEY` | Issued by BeeSoft for production at the production gate, straight into the production keys file and never displayed; handed over through NITDA's secrets custody process. The service keeps only a hash of it. Enrichment has no key: the service refuses it for every client (C-08 P4) |
| Resend account, API key and verified sending domain | Alert emails | `RESEND_API_KEY`, `DEFAULT_FROM_EMAIL` | NITDA's own account; domain records in NITDA's DNS |
| Django secret key, database password, field-encryption key | Platform | `/opt/sentinel/state/sentinel.env` | Generated on NITDA's VM at installation; never leave it. The custodian keeps a copy of the field-encryption key with the backup key (D-07 §5.8) |
| Bootstrap administrator account | First sign-in | `/opt/sentinel/state/admin-credentials.txt` | Initial password shown once to the deployer and passed to NITDA's administrator through a secure channel NITDA chooses; changed at first sign-in, with two-step sign-in |
| Backup encryption key pair (`age`) | Backup encryption | `SENTINEL_BACKUP_AGE_RECIPIENT` (public key only), in `deploy/environments/production.env` and, from the installation, in the server's settings | Generated by NITDA's custodian before the first installation, so that the first backup is already encrypted; private key offline |
| TLS certificate and key (mode `files`) | HTTPS | `/opt/sentinel/tls/` | NITDA's PKI |
| SSH access to the production VM | Deployment and operations | `deploy/environments/production.env` (host and key path only; no key material) | NITDA-issued keys for named people |
| Repository accounts | Development and support | NITDA's repository platform | NITDA-issued, named, with two-step sign-in, for the warranty period |
| Domain name and DNS | The production hostname | NITDA's DNS | NITDA |

# 4. Transfer procedure

1. **NITDA prepares the repositories.** On NITDA's repository platform, in a NITDA group or organisation, two private repositories named `project_sentinel` and `project-sentinel-web`, administered by NITDA's repository administrators (platform, group and administrators: NITDA ITD's choice). Two-step sign-in required for every member; the platform's audit log on.

2. **NITDA grants access**: NITDA repository administrators, administration (permanent); ITSA&G reviewers, read (permanent); NITDA ITD operations, read, and pull requests for `deploy/environments/` (permanent); named BeeSoft engineers, write through pull requests, until the end of the warranty period (A-08).

3. **BeeSoft prepares the deposit.** All work committed in both repositories; the release deployed for clearance tagged in both (`release-<version>`); a deposit tag `deposit-<YYYY-MM-DD>` in both; a secrets scan of the full history of both repositories (Gitleaks 8.30.1, `git` mode). Any finding is resolved before the transfer and recorded in C-03. BeeSoft also checks that the copy of the BeeSoft Social API's contract examples is current: the contract tests compare `integrations/tests/contract/` with the service's own examples when its repository is checked out alongside (B-01 §11.3).

4. **BeeSoft pushes both repositories with their full history**, from BeeSoft's master copies, for each repository (the console's repository has no remote yet: its bare clone is made from the master working copy's path). `BEESOFT_URL` is the address or path of BeeSoft's master copy and `NITDA_URL` the address of the NITDA repository:

    ```
    git clone --bare "$BEESOFT_URL" repository.git
    cd repository.git
    git push "$NITDA_URL" --all
    git push "$NITDA_URL" --tags
    ```

5. **NITDA and BeeSoft check the transfer** in a fresh clone from NITDA's repository (`DEPOSIT_TAG` is the deposit tag of step 3):

    ```
    git clone "$NITDA_URL" check && cd check
    git rev-parse "$DEPOSIT_TAG"
    git rev-list --all --count
    git tag
    ```

    The commit of the deposit tag and the number of commits must equal those in BeeSoft's master copy; every tag must be present. The results go in the acceptance record (§7).

6. **NITDA protects the main branch** of both repositories: no direct pushes; changes by pull request with at least one approval by reviewers NITDA designates; no force-push; no deletion of `main`; release and deposit tags protected. Where NITDA's platform runs pipelines, the test suite of §5 step 2 becomes a required check.

    Code review and CI today: **not yet in place**, except the back end's CI. Phase I and the changes of 22 November 2026 were made on the main branch, and the move to the BeeSoft Social API on the branch `refactor/beesoft-social-api` of both repositories, without recorded pull-request review. Since 2 December 2026 the back end's repository has a CI workflow for GitHub Actions (`.github/workflows/ci.yml`: system checks, migration check, the test suite of §5 step 2 and the deploy kit's tests, on every push and pull request; no scans); branch protection and required review are not yet turned on; the console's repository has no CI. Planned (BeeSoft, from Month 2 of Phase II): every change goes through a reviewed pull request, with branch protection and CI running the tests and the scans (C-03); this step carries the same rules into NITDA's repositories.

7. **BeeSoft deposits the release archives** that git does not hold: the SBOMs of each release (`compliance/evidence/releases/<version>/sbom/`) and the built document pack (Word and PDF), as release attachments or in a location NITDA ITD names.

8. **NITDA's repository becomes the system of record.** From the deposit on, every release is built from it and tagged in it (D-07 §5.6). BeeSoft's own copies are kept or deleted as the contract's IP and source-code clauses say (NITDA Legal; A-01).

9. **At close-out** (E-07), NITDA removes BeeSoft's write access and BeeSoft confirms that it holds no residual access.

\newpage

# 5. Clean-build verification from the NITDA repository

The verification shows that the platform can be tested, built, described (SBOM) and packaged from NITDA's repository alone. BeeSoft runs it with ITSA&G as witness, on a build host NITDA provides: Linux or macOS with `git`, `tar`, Docker Engine 25 or later with the Compose v2 plugin, Python 3.13, and access to Docker Hub, PyPI, the npm registry, the Alpine and Debian package repositories and Google Fonts (the console's fonts, fetched when it is built), or NITDA's mirrors.

**Step 1: clone the deposit.** The deploy kit expects the console's repository at the path set in `deploy/deploy.env` (`../../../react_project/project-sentinel-web` from the backend's root), so the clones follow that layout. `NITDA_BACKEND_URL` and `NITDA_WEB_URL` are the addresses of the two NITDA repositories:

```
mkdir -p sentinel-verify/python_project/project_sentinel sentinel-verify/react_project
cd sentinel-verify
git clone "$NITDA_BACKEND_URL" python_project/project_sentinel/project_sentinel
git clone "$NITDA_WEB_URL" react_project/project-sentinel-web
git -C python_project/project_sentinel/project_sentinel checkout "$DEPOSIT_TAG"
git -C react_project/project-sentinel-web checkout "$DEPOSIT_TAG"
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

Expected: result `OK (skipped=1)`, with the number of tests reported in the release's test report (C-05). The one skipped test compares the contract examples with the BeeSoft Social API's own files and runs only where that service's repository is checked out alongside (§4 step 3). The tests use the development settings and SQLite, and need no key: `manage.py test` forces the BeeSoft Social API's address and key empty, and the integration tests answer from the contract examples through the in-process test double, so no test reaches the service. They include the contract tests of the interface deposit (§2.2).

**Step 3: container images.** `PRODUCTION_HOSTNAME` is the production hostname, from NITDA ITD (B-02):

```
docker build -f deploy/api/Dockerfile -t sentinel-api:verify .
docker build -t sentinel-gateway:verify deploy/gateway
docker build -t sentinel-backup:verify deploy/backup
docker build -t sentinel-edge:verify deploy/edge
docker build -t sentinel-db:verify deploy/db
docker build --build-arg NEXT_PUBLIC_API_URL="https://$PRODUCTION_HOSTNAME" \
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

**Reproducibility.** Python and console packages are fixed by `constraints.txt` and `package-lock.json`. Base images are fixed by tag, not by digest, and the backup image's `age` package comes from the Alpine repository, so a rebuild months later can contain newer operating-system packages; each release's SBOM records what it contained. Pinning base images by digest, for bit-for-bit rebuilds, is an option for NITDA ITD to decide.

# 6. Third-party licences

The licence of every component of every image of a release is recorded in that release's CycloneDX SBOM and reviewed in C-04 (final SBOM: D-09). B-01 §9 declares the main components with their versions and licences.

- **Direct dependencies** are under permissive licences (MIT, BSD-3-Clause, Apache-2.0, ISC, PSF-2.0, the PostgreSQL Licence), except the PostgreSQL driver psycopg (LGPL-3.0), which is used unmodified as a library.
- **Base images** (Debian 12 and Alpine Linux, from the official Python, Node.js, Caddy and PostgreSQL images) contain operating-system packages under their distributions' licences, some of them GPL, used unmodified.
- **Tools** used to verify and document the platform, not deployed with it (B-01 §9.5), include Semgrep (LGPL-2.1) and k6 (AGPL-3.0).
- **Sentinel's own code**: its licence and NITDA's rights in it are set by the contract's IP and source-code clause (NITDA Legal; A-01). The API specification currently names its licence "Proprietary (NITDA)"; it will be aligned with the contract.
- **The BeeSoft Social API** is BeeSoft's service and its source code is not deposited (§2.4). The examples of its contract are deposited with the platform as part of the interface (§2.2).

# 7. Acceptance record

To be completed at the deposit, signed and filed by the Desk Officer. The values are entered at the deposit.

| Field | Value |
|:-----------------------------------------------------|:--------------------------------------------------------|
| Deposit reference | |
| Date of deposit | |
| NITDA repository addresses (backend; web console) | |
| Deposit tag; backend commit; web console commit | |
| Release deployed for clearance (`release-<version>`) | |
| History check: commit counts of the backend and the web console, equal to BeeSoft's master copies (yes or no) | |
| Secrets scan of the full history (result; C-03 reference) | |
| Interface deposit: `integrations/tests/contract/` equal to the service's examples; contract tests passed | |
| Access granted (who, what, until when) | |
| Branch protection configured (yes or no; settings) | |
| Release archives deposited (SBOMs, document pack): location | |
| Sealed list of accounts and keys received (custody reference; custodian) | |
| Clean build: tests (number run; OK) | |
| Clean build: images (6 built) | |
| Clean build: SBOMs (6 files; comparison with C-04) | |
| Clean build: bundle (file name; not dirty; commits) | |
| Installation test, if run (result) | |
| Deviations and actions | |
| BeeSoft representative (name, designation, signature, date) | |
| NITDA Desk Officer (signature, date) | Dr. Adamu Sani |
| ITSA&G reviewer, witness of the test build (name, signature, date) | |

# 8. After the deposit

- Every release is built from NITDA's repository, tagged there, and recorded in the change log (C-02).
- Every change reaches `main` through a reviewed pull request, with CI running the tests and scans where NITDA's platform provides it (§4 step 6).
- Every release's SBOMs and the updated document pack are added to the release archives (§4 step 7).
- The SBOMs are refreshed and resubmitted every year, with the VAPT re-test (E-05).
- AI prompts, evaluation datasets and evaluation results stay in the repository, so every change of model alias or prompt can be traced (B-05).
- When the BeeSoft Social API's contract changes, the examples in `integrations/tests/contract/` are copied again from the service and the client adapted in the same release, recorded in C-02, so the interface deposit stays current.

# 9. Inputs needed

| Input | From | Used in |
|:------------------------------------------------------|:------------------------|:------------------|
| Confirmation of the Phase I delivery history and IP position | BeeSoft; NITDA Legal (A-05) | §2.1 |
| Whether the BeeSoft Social API's source code is placed in escrow, and on which terms | NITDA Procurement and Legal, with BeeSoft | §2.4 |
| The NITDA–BeeSoft processor agreement for the BeeSoft Social API | NITDA Procurement and Legal, with BeeSoft (C-08) | §2.4 |
| The `sentinel-production` client key, issued at the production gate | BeeSoft | §3 |
| Secrets custody process and custodian; secure channel for the initial administrator password | NITDA | §3 |
| Repository platform, group or organisation, repository administrators, designated reviewers, CI service (if any), location for release archives | NITDA ITD | §4 |
| Names of the BeeSoft engineers given write access; end of the warranty period | BeeSoft; contract | §4 |
| Addresses of BeeSoft's master copies and of the NITDA repositories | BeeSoft; NITDA ITD | §4, §5, §7 |
| Release version and date of the deposit tag | BeeSoft | §4, §5, §7 |
| IP and source-code clause | NITDA Legal (A-01) | §4, §6 |
| Build host | NITDA ITD | §5 |
| Production hostname | NITDA ITD (B-02) | §5 |
| Decision on base-image pinning | NITDA ITD | §5 |
| Acceptance record entries | BeeSoft, NITDA, ITSA&G | §7 |
