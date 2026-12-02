---
ref: C-03
title: Secure Development Evidence Report
item: "Secure development evidence: code reviews, SAST and DAST results, dependency scans (including the Month 5 security audit), with a record of fixes"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: "Restricted: NITDA ITSA&G and Contractor"
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Scans of 2 December 2026 over three repositories (section 4.8; the BeeSoft Social API's counts only); open findings updated (a critical console dependency with a fix not yet applied, image findings with no fix, no DAST in this run); record of fixes items 20 and 21; code review state; the back end's CI (section 3); legacy settings module deleted (B-03 P10); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This report gives the security testing done on the release candidate of 22 November 2026 and on the code of
2 December 2026, every finding, and what was done about it (checklist C-03). It is issued for every release and for the
Month 5 security audit (section 8). Issue 1.1 adds the scans of 2 December 2026 (section 4.8), run on the move of news,
social data and AI analysis to the BeeSoft Social API (C-02 CL-42 to CL-50), which is implemented and verified locally
and not yet deployed; the results of 22 November 2026 (sections 4.1 to 4.7) remain as the earlier run, and their DAST
results (section 4.6) are still the latest. The security design is in B-03, the SBOM and its vulnerability review in C-04,
the independent VAPT in D-02.

| Checklist element | Section |
|---|---|
| Code reviews | 3 |
| SAST results | 4.1, 4.2, 4.8 |
| Dependency scans | 4.3, 4.4, 4.8 |
| Secrets scan | 4.5, 4.8 |
| DAST results | 4.6 |
| Record of fixes | 5 |
| Open findings tracked | 6 |
| Month 5 security audit | 8 |

# 2. Method

All checks are scripted and repeatable: `bash compliance/tools/security-scan.sh` runs each tool from a pinned Docker
image and writes the raw reports and a summary to `compliance/evidence/security/<date>/`.

| Check | Tool (version) | Scope |
|---|---|---|
| SAST, Python | Bandit 1.9.4 | Backend source, tests and migrations excluded |
| SAST, multi-language | Semgrep 1.186.0 (rule sets: Python, Django, TypeScript, React, OWASP Top 10) | Backend and web console |
| Dependencies, Python | pip-audit 2.10.1 (PyPI advisory database) | Every package of the API image (`constraints.txt`) |
| Dependencies, console | npm audit | Production dependencies of the console |
| Images | Grype 0.122.1 over the CycloneDX SBOMs (Syft 1.57.2) | All six images of the release |
| Secrets | Gitleaks 8.30.1 | Exactly what a deploy ships (the bundle `make_bundle.sh` builds) |
| DAST | OWASP ZAP 2.17.0: baseline (spider and passive rules) and API scan (active rules on every OpenAPI operation, signed in as an Analyst) | The release candidate on the production-mode stack (never production) |

Since 2 December 2026 the script also scans the **BeeSoft Social API**, BeeSoft's service through which Sentinel
reaches the news, social data and AI providers (C-08 P0): Bandit, Semgrep (Python and OWASP Top 10 rule sets),
pip-audit (its image's lock and its `requirements.txt`), a CycloneDX SBOM of its image (Syft) with Grype over it, and
Gitleaks over its working tree and every commit of its history. Sentinel's evidence keeps only the service's counts
(`social-api-counts.json` and the last section of `summary.md`); the service's raw results stay in its own repository,
available on request.

# 3. Code review

**Current state**: Phase I and the security changes of 22 November 2026 were developed on the main branch by
BeeSoft's developers without a recorded pull-request review. The move to the BeeSoft Social API was developed on the
branch `refactor/beesoft-social-api` of the back end and the console, and on the main branch of the BeeSoft Social
API's repository, also without a recorded pull-request review. Since 2 December 2026 the back end's repository has
CI (`.github/workflows/ci.yml`, GitHub Actions): on every push and pull request it runs Django's system checks, a check
that no migration is missing, the automated tests (with no secrets and no access to the BeeSoft Social API) and the
deploy kit's ShellCheck and tests, but none of the scans of section 2. It was checked by a local emulation on
2 December 2026 (331 tests, OK, one skipped because the service's repository is not checked out beside the back end;
the kit's tests 80 and 133 passed); its runs will be listed in this report. A contributor guide (`CONTRIBUTING.md`), a
security policy for private vulnerability reports (`SECURITY.md`) and a pull-request template came with it. Branch
protection and required review are not yet turned on, and the console's and the BeeSoft Social API's repositories have
no remote and no CI yet. The changes of 22 November were reviewed in
the course of this work: by the automated checks below, by the production-mode verification (C-05 §4), and by a
line-by-line review of the drafts against the code (the review found the defects listed as items 5, 7, 8, 11, 12 and
14 in section 5; item 9 was found by code review during the AI evaluation, item 10 by the load test and item 13 by
Gitleaks). The move to the BeeSoft Social API was checked by the scans of section 4.8 and by its local verification
of 1 to 2 December 2026 (`compliance/evidence/verification/2026-12-02_beesoft-social-api.md`: 322 back-end tests,
1,197 tests of the BeeSoft Social API, the deploy kits' tests, flows end to end, the service's logs), and by a code
review of the move on 2 December 2026, which found 11 defects, five of them security-relevant (memory exhaustion of the
service by one client key, unbounded schema nesting, unmetered schema text, the front door's site-file vetting, a
readable validation stage); all are fixed and tested (C-05 §9.9; 331 back-end and 1,234 service tests pass after them). **From Month 2**:
pull-request review by a second engineer for every change (security-relevant changes by a named security reviewer),
branch protection in the NITDA-controlled repository and CI running the tests and these scans (B-03 P12). Reviews will
be listed in this report from then on.

# 4. Results

Sections 4.1 to 4.7 give the earlier run, on the release candidate of 22 November 2026
(`compliance/evidence/security/2026-11-22/`); section 4.8 gives the run of 2 December 2026.

## 4.1 Bandit (Python SAST)

36 findings, **all low severity**, none medium or high:

| Rule | Count | Assessment |
|---|---|---|
| B105/B106 hard-coded password | 26 | 23 are test fixtures (test passwords in `*/tests/`) and 2 are user-facing messages ("Passwords do not match."): not secrets. One is real but inert: a development secret key in the legacy `project_sentinel/settings.py`, a module Django never loaded (the `settings/` package took precedence); deleted on 2 December 2026 (B-03 P10) |
| B110/B112 try-except-pass/continue | 6 | Reviewed: best-effort paths (optional parsing, flag routing) that must not stop a flow; each logs or has a fallback |
| B311 pseudo-random generator | 2 | Shuffling evaluation data and generating synthetic test data: not security uses |
| B406 XML import | 1 | `xml.sax.saxutils.escape` is used to escape report text, not to parse XML: false positive |
| B101 assert | 1 | In a development-only path |

## 4.2 Semgrep

| Repository | Rules run | Files | Findings |
|---|---|---|---|
| Backend | 191 | 216 | **0** |
| Web console | 563 | 170 | **0** (three files parsed only partly: plain "&" in page text, a Semgrep parser limit; the rest of each file was scanned) |

## 4.3 Python dependencies (pip-audit)

| Scan | Result |
|---|---|
| Before (Django 6.0, DRF 3.16.1) | Django 6.0: 26 advisories, 51 entries in the report (fixed in 6.0.2 to 6.0.8); DRF 3.16.1: 5 advisories, 2 fixed in 3.17.2 and 3 in 3.18.2 |
| Re-scan after the first upgrade (Django 6.0.10, DRF 3.17.2) | Django clean; DRF 3.17.2: the 3 advisories of the first scan that still affected 3.17.2 (fixed in 3.18.2), two of them denial of service by an unauthenticated client (unbounded parsing of the Accept header; a way round the upload memory limit) and one where deleting an authentication token through `TokenProxy` deletes nothing (not used by Sentinel) |
| Final (Django 6.0.10, DRF 3.18.3) | **No known vulnerability** in any of the 52 packages of the API image |

## 4.4 Console dependencies (npm audit, production)

| Scan | Critical | High | Moderate | Low |
|---|---|---|---|---|
| Before (Next.js 16.1.1) | 1 (Next.js: denial of service through the image optimiser and server components) | 7 (axios, form-data, nanoid, postcss, sharp, source-map-js, zod) | 3 (baseline-browser-mapping, fflate, follow-redirects) | 0 |
| After (Next.js 16.4.6, patched packages) | 0 | 0 | 0 | 0 |

## 4.5 Secrets (Gitleaks over the shipped bundle)

**No leaks found** in the bundle a deploy ships (2.2 MB scanned). A first scan flagged two matches inside the
compliance evidence (example text in a vulnerability advisory quoted by the pip-audit report): false positives, but
they showed that the compliance folder was shipped to the server; it is now excluded from the bundle. Secrets are
never in the repository: keys stay in the deployer's local key file and the server's root-only settings. From the
integration release (CL-42) Sentinel holds the BeeSoft Social API's client key and the email key, and no provider key.

## 4.6 DAST (OWASP ZAP)

Against the release candidate on the local production-mode stack, through its front door (never against staging or
production). Results: `compliance/evidence/security/2026-11-22/` (first baseline) and its folder
`after-base-image-refresh/` (the runs after the fixes of CL-34 to CL-38).

**Baseline** (spider and passive rules, not signed in). The first run (ZAP 2.16.1) raised 3 medium alerts (the
Content-Security-Policy's wildcard image source; `'unsafe-inline'` for scripts; and for styles), 3 low (insufficient
isolation against Spectre-class side channels; a timestamp-like number in a script; the scanner's own version, then
superseded by 2.17.0) and 5 informational. The wildcard and the isolation were fixed (CL-35). The final run (ZAP
2.17.0): **0 high, 2 medium, 2 low, 6 informational; 62 passive rules passed.**

| Risk | Alert | Assessment |
|---|---|---|
| Medium | CSP: `script-src 'unsafe-inline'` | Next.js inlines its page-hydration scripts. `connect-src 'self'` still stops an injected script from sending data to another site. Planned: a nonce-based policy (B-03 P14) |
| Medium | CSP: `style-src 'unsafe-inline'` | Inline styles of the interface library; lower risk than scripts; same plan (P14) |
| Low | Cross-Origin-Embedder-Policy missing | Not set on purpose: it would block the Deep Trace preview's sample avatars (KD-01). Cross-Origin-Opener-Policy and Cross-Origin-Resource-Policy are set (CL-35) |
| Low | Timestamp disclosure | A number in a minified script that looks like a date (1560472355); nothing is disclosed (false positive) |
| Informational | Information in browser localStorage | The console keeps its tokens in localStorage; `connect-src 'self'` limits their theft by injected script; planned: refresh token in an HttpOnly cookie (B-03 section 7) |
| Informational | Modern web application; cache-control directives; storable, cacheable and non-storable content (5 alerts) | Descriptive. They concern the sign-in page and static files (scripts, styles, fonts, logo, robots.txt, sitemap.xml), which hold no user data; data comes only from the API |

Table: Final DAST baseline (ZAP 2.17.0)

**API scan** (active rules on every operation of the OpenAPI description, signed in as an Analyst, ZAP 2.17.0):

| Run | Stack | High | Medium | Low | Informational | Server errors during the run |
|---|---|---|---|---|---|---|
| First | the release candidate after CL-34 to CL-36 | 1 (8 SQL-injection instances) | 2 | 3 | 5 | 6,159 HTTP 500 (malformed parameters); 16 HTTP 502 (writes) |
| Second | malformed parameters answered with 400; keep-alive limits aligned | 1 (4 SQL-injection instances) | 2 | 2 | 5 | 2 HTTP 500 (NUL characters); 28 HTTP 502 (writes, each within 2 s of a worker recycle) |
| Final | NUL characters refused; API workers no longer recycled | 1 (4 SQL-injection instances) | 2 | 1 | 5 | **None** |

Table: DAST API scans (ZAP 2.17.0, signed in as an Analyst, every operation of the OpenAPI description)

The first run found two defects, fixed before the second: list filters, lookups and analytics answered HTTP 500 to
malformed values (CL-37), and write requests failed with 502. The second run found NUL characters still reaching the
database, and traced the 502s to gunicorn recycling its workers: all 28 came within 2 seconds of a recycle. Both were
fixed before the final run (CL-37, CL-38), which had no server error at all and 118 rules passed. The server-error
counts are in `after-base-image-refresh/dast-server-errors.md`: the 6,159 HTTP 500 of the first run from the API log,
the 28 HTTP 502 of the second run from the gateway log. The first run's 16 HTTP 502 were read from the gateway log of
that release, which was not kept: the next release replaced the gateway.

| Risk | Alert (final run) | Assessment |
|---|---|---|
| High (medium confidence) | SQL injection: 4 instances, on sign-out, the two-step verification (two parameters) and two-step disabling | **False positive.** ZAP compares the answers to a "true" and a "false" probe, and these endpoints are rate limited (10 a minute): during the run they answered 400 to their first requests and 429 ("too many requests") to the rest (two-step verification 4 and 221, two-step disabling 4 and 230, sign-out 29 and 84), so the two answers differed whatever the probe. In the first runs the alert also hit two update endpoints, whose answers differed only by the 502s since fixed; in the final run they answered 403 every time and were not flagged. No query is built from input: the database is reached through Django's ORM with bound parameters, and the only raw SQL statements are constants (database size and connections, the audit lock, the engagement score). The independent VAPT tests injection again (D-02) |
| Medium | CSP: `'unsafe-inline'` for scripts and for styles | As in the baseline; nonce-based policy planned (B-03 P14) |
| Low | Unexpected content type (227) | Django's HTML "Not Found" page for paths that match no route: the scanner's probes, path variants and placeholders such as `session_id` where a route requires a UUID. No data is disclosed |
| Informational | Client errors (304); authentication requests identified (2); "sensitive information in URL" (5: the parameter names `session_id` and `user_id`, which carry record identifiers, not credentials); cache directives (10) | Descriptive; no action |

Table: Final DAST API scan, alert by alert

## 4.7 Images (Grype over the SBOMs)

Grype over the CycloneDX SBOMs of all six images (details, tables and the assessment of each remaining finding:
C-04 section 5). The first pass found **85 critical and 609 high** matches, **424** of them with
an available fix, mostly in the Caddy binary's Go modules, in Alpine packages of the older Caddy and PostgreSQL images,
in the npm tool bundled with Node.js and in `gosu`. After the fixes (C-02 CL-34 and CL-36; section 5, item 15) the
final images have **5 critical and 171 high** matches. All 5 critical ones are Debian 12 packages that Debian
marks "won't fix" and that the platform does not reach (C-04). Of the high ones, **12** have a fix in a library
compiled into Caddy or Alpine's `age`, which reaches the images only with a new Caddy release or Alpine package; those in
Caddy at worst allow a denial of service of the gateway or the edge, and those in `age` concern SSH connections, which
the backup never opens (C-04 assesses each). The rest have no fix from their distribution yet. The API image built
on 2 December 2026 is in section 4.8.

## 4.8 Scans of 2 December 2026 (the move to the BeeSoft Social API)

`bash compliance/tools/security-scan.sh` ran on 2 December 2026 over three repositories: Sentinel's back end (branch
`refactor/beesoft-social-api`), the web console, and the BeeSoft Social API (BeeSoft's service, C-08 P0), on the code
verified locally on 1 to 2 December 2026 (not deployed). Results: `compliance/evidence/security/2026-12-02/`
(`summary.md`). Not run in this run: DAST, and image scans of Sentinel's images other than the API image; section
4.6 (22 November 2026) remains the latest DAST.

| Check | Scope | Result |
|---|---|---|
| Bandit | Back end | 45 findings, all low (high 0, medium 0) |
| Semgrep | Back end | **0** findings (191 rules run, 225 files; one rule timed out on two files of the AI evaluation harness) |
| Semgrep | Web console | **0** findings (113 rules run, 170 files; two rules timed out on two files; the same three files parsed only partly as on 22 November) |
| pip-audit | Every package of the API image (`constraints.txt`) | **No known vulnerability** in 38 packages |
| npm audit | Production dependencies of the console | **1 critical**, 0 high, 0 moderate, 0 low: `cross-spawn` (below) |
| Grype 0.122.1 (vulnerability database of 1 December 2026) | The API image built on 2 December 2026 (its SBOM: C-04 section 3) | 273 matches: critical 3, high 58, medium 114, low 21, negligible 74, unknown 3; no critical or high match has a fix |
| Gitleaks | The shipped bundle | **No leaks found** |

Table: Sentinel's back end and console, 2 December 2026

Bandit, by rule:

| Rule | Count | Assessment |
|---|---|---|
| B105/B106 hard-coded password | 34 | 31 test fixtures (test passwords and test settings in `*/tests/`), the 2 user-facing messages and the legacy settings module's development key, as on 22 November (the module was deleted after this scan, on the same day: B-03 P10) |
| B110/B112 try-except-pass/continue | 5 | The same best-effort paths as on 22 November, one fewer: the direct client of the social data provider was removed (CL-42) |
| B404/B603 subprocess | 2 | New: a test starts the Python interpreter with fixed arguments to check that the production settings refuse a plain-HTTP address for the BeeSoft Social API; no shell and no outside input |
| B311 pseudo-random generator | 2 | As on 22 November: not security uses |
| B406 XML import | 1 | As on 22 November: false positive |
| B101 assert | 1 | As on 22 November |

**Console dependency (open).** `cross-spawn` 7.0.0 to 7.0.6, a transitive dependency of the console, has a critical
advisory: command injection on Windows when spawning batch files (GHSA-ghv9-86vm-4v8m). A fixed release is available;
it has not yet been applied. The console's package lock did not change with the move to the BeeSoft Social API, and
the audit of 22 November reported no finding. The console's image runs on Linux (Debian 12). Plan: section 6.

**API image.** 264 of the 273 matches are in Debian 12 packages and 9 in the base image's Python 3.13.18 interpreter.
No critical or high match has a fix; Debian marks the 3 critical ones (the C library and SQLite, as on 22 November)
"won't fix". The 9 matches with a fix (6 medium, 2 low, 1 negligible) are the Python ones, fixed only in later Python
versions. Against the final scan of 22 November (3 critical, 65 high), 7 high matches are gone and none is new: PAM
and zlib were updated by the Debian security updates applied at the build, and one OpenSSL advisory is no longer
matched for the same OpenSSL version. The removal of the provider libraries (14 packages, CL-42 and CL-50; C-04)
changed no match: none of the image's matches was in a Python package. C-04 section 5 assesses the remaining ones.

**The BeeSoft Social API** (BeeSoft's service; counts only, from `social-api-counts.json`):

| Check | Result |
|---|---|
| Bandit | 6 findings: high 0, medium 1, low 5 |
| Semgrep | **0** findings |
| pip-audit | **No known vulnerability** in the 35 packages of its image's lock, nor in the 9 of its `requirements.txt` |
| SBOM of its image (CycloneDX, Syft) | 141 packages |
| Grype over that SBOM | 273 matches: critical 3, high 58, medium 114, low 21, negligible 74, unknown 3 (its image is built on the same Python 3.13 base image on Debian 12 as Sentinel's API image) |
| Gitleaks | **No leaks found** over every commit of its history, nor over its working tree |

Table: The BeeSoft Social API, 2 December 2026 (counts only; its raw results stay in its repository, available on request)

# 5. Record of fixes

| # | Finding | Source | Severity | Fix | Verified by |
|---|---|---|---|---|---|
| 1 | Django 6.0 advisories (26) | pip-audit | Up to high | Django 6.0.10 | Re-scan; 179 tests |
| 2 | DRF 3.16.1 advisories (5; 3 of them still affected 3.17.2, the first upgrade) | pip-audit | Up to high | DRF 3.18.3 | Re-scan; 179 tests |
| 3 | Console dependency advisories (1 critical, 7 high, 3 moderate) | npm audit | Up to critical | Next.js 16.4.6, axios, zod and transitive packages | npm audit 0; console walk-through (C-05) |
| 4 | No Content-Security-Policy; tokens in localStorage could be sent away by an injected script | Design review | Medium | CSP with `connect-src 'self'` and framing, plugin and form restrictions | No violation on any page (C-05 §4) |
| 5 | Sign-out did not revoke the refresh token | Review | Medium | `POST /api/v1/auth/logout/` revokes it; console calls it | Test |
| 6 | Audit trail not tamper-evident (only append-only) | NITDA guideline review | Medium | Hash-chained seals every 10 minutes; `verify_audit_chain` | Superuser change detected (C-05 §4) |
| 7 | Author profiling reachable through "Enrich Signal" with profiling off | Review | Medium (data protection) | Endpoint refuses (409); queued tasks skip | Tests |
| 8 | A suppressed author's text could reach the AI in the same run | Review | Medium (data protection) | Left out of the run's later steps | Test |
| 9 | Sentiment results could attach to another author's post | Review | Medium | Paired by post number | Tests |
| 10 | Dashboard aggregates and post lists collapsed under 50 users: ordinary use could deny service to everyone | Load test | Medium | Database aggregation, caching, indexes (D-03) | Load tests |
| 11 | Settings for rate limits, MFA issuer, HSTS and redirect not passed to containers; proxy count fixed | Review | Low | Passed through; `SENTINEL_NUM_PROXIES` | Compose validation |
| 12 | First production backup unencrypted | Review | Low | Public key given at installation | Script check |
| 13 | Compliance evidence shipped to the server | Gitleaks | Low | Excluded from the bundle | Re-scan clean |
| 14 | Create-user dialog accepted 8-character passwords client-side | Review | Low | 12, as the server enforces | Type check |
| 15 | Critical and high vulnerabilities with available fixes in the images: Caddy's Go modules, Alpine packages of the Caddy and PostgreSQL images, the npm tool bundled with Node.js, `gosu` in the PostgreSQL-based images | Grype | Up to critical | Caddy 2.11.9, PostgreSQL 16.16, distribution security updates at every build, npm removed from the console's runtime, database run without its root step and `gosu` (C-02 CL-34, CL-36) | Re-scan (section 4.7; C-04) |
| 16 | Content-Security-Policy allowed images from any HTTPS site; no cross-origin isolation | DAST baseline | Medium, low | Image sources narrowed to DiceBear (Deep Trace preview); Cross-Origin-Opener-Policy and Cross-Origin-Resource-Policy (CL-35) | ZAP re-scan; console walk-through with 0 violations |
| 17 | The database container started as root with Docker's default capabilities | Image-scan follow-up | Low | Runs as `postgres` with no capabilities and a read-only file system (CL-36) | Fresh and existing volumes; production-mode stack |
| 18 | List filters, lookups and analytics answered HTTP 500 to malformed values (a UUID, date or number of the wrong form, or a NUL character) | DAST API scan | Low (no data disclosed) | Parameters read strictly, 400 naming the parameter; Django's validation errors answered with 400; NUL characters refused (CL-37) | 7 tests; DAST re-scans |
| 19 | Write requests failed with 502 when gunicorn recycled a worker under load (all 28 in the second scan within 2 s of a recycle) | DAST API scans | Low | Workers no longer recycled; keep-alive limits aligned: gunicorn 75 s, gateway 60 s (CL-38) | Final DAST API scan |
| 20 | The social data provider's "@author on X" (or Instagram) title, stored at the start of each post's text, carried the author's handle to the AI provider inside the text, although C-08 and D-06 version 1.0 said handles were never sent | Move to the BeeSoft Social API | Medium (data protection) | The BeeSoft Social API removes the title; Sentinel drops such a leading line before any AI request, also for posts stored earlier (CL-45) | Tests; 0 of 427 posts collected through the service began with the line (local verification of 2 December 2026; not deployed) |
| 21 | Each new post and article stored the provider's full raw record (for posts, it can include follower counts and an Instagram location tag) | D-06 known gap; B-03 P13 | Low (data protection) | New records keep only the service name and the request ID (CL-45); records stored earlier keep theirs until `scrub_integration_history` is applied (not applied anywhere) | Flows end to end (local verification of 2 December 2026; not deployed) |

# 6. Open findings and planned work

| Finding | Source | Risk | Plan |
|---|---|---|---|
| `'unsafe-inline'` in the Content-Security-Policy for scripts and styles | DAST baseline | Medium | Nonce-based policy (B-03 P14, Month 4) |
| Cross-Origin-Embedder-Policy not set | DAST baseline | Low | Kept off while the Deep Trace preview loads sample avatars from DiceBear (KD-01) |
| Tokens kept in the browser's localStorage | DAST baseline (informational); design review | Low | Refresh token in an HttpOnly cookie (B-03 section 7) |
| Image vulnerabilities without a fixed release of the affected component: 5 critical, 171 high in all on 22 November (C-04 section 5); in the API image of 2 December, 3 critical and 58 high, none with a fix | Grype | Up to critical; none of the critical ones reachable | ITSA&G's acceptance with this release; fixed in the first build after each fix appears; smaller runtime images (B-03 P15) |
| SQL-injection alert on the rate-limited sign-in endpoints | DAST API scan | False positive (section 4.6) | Injection tested again by the independent VAPT (D-02) |
| `cross-spawn` 7.0.0 to 7.0.6 in the console's dependencies (transitive): critical advisory, fix available, not yet applied | npm audit, 2 December 2026 (section 4.8) | Critical as rated; the advisory concerns Windows, and the console's image runs on Linux | Update the console's lock to the fixed release within the 7 days of section 7; npm audit again |
| DAST, and image scans of the console, gateway, edge, database and backup images, not run on the code of 2 December 2026 | Scope of the run of 2 December 2026 | Not known until run | Image scans over the integration release's SBOMs, produced at its deploy (C-04 section 6); DAST on the next release candidate on the production-mode stack |
| The BeeSoft Social API: Bandit 1 medium and 5 low; its image 3 critical and 58 high matches | Its scans, counts only (section 4.8) | BeeSoft's service (C-08 P0) | For BeeSoft to resolve in the service; the findings are in its repository, available on request |

Planned controls: B-03 section 7 (least-privilege database role, inactivity time-out, refresh token in an HttpOnly
cookie, digest-pinned and signed images, CI of the scans and of the console).

# 7. Severity scheme and remediation times

Critical 7 days, high 14 days, medium 30 days, low the next release (D-02). In the release candidate of 22 November
2026 no critical or high finding was open from the code review, the static analysis, the dependency audits, the
secrets scan or the DAST (its one high alert, possible SQL injection on the rate-limited sign-in endpoints, is a false
positive: section 4.6). The scans of 2 December 2026 found one critical dependency finding in the console
(`cross-spawn`, section 4.8): a fix is available and has not yet been applied, so it is open, with the 7 days this
scheme sets for a critical finding. The image scans leave critical and high findings for which no fixed release of
the affected component exists yet (C-04 section 5): they are listed for ITSA&G's acceptance with the release, as B-03
section 6 provides, and each is fixed in the first build after its fix appears.

# 8. Month 5 security audit and later issues

The Month 5 audit repeats every check above on the release candidate, adds a manual review of authentication,
authorisation and data-protection code against OWASP ASVS (B-03 Appendix C), and precedes the independent VAPT by a
NITDA-licensed testing organisation (D-02). Each release thereafter adds an issue of this report (E-05). Each run also
scans the BeeSoft Social API, whose counts this report gives (section 2).

# Inputs needed from NITDA

- ITSA&G: comments on the severity scheme and remediation times (section 7).
