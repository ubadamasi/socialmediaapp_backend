---
title: "Vulnerability Assessment and Penetration Test — Readiness Assessment"
subtitle: "Project Sentinel (NITDA Social Media Trends Analytics Platform, AI — Phase II)"
date: 29 November 2026
---

# Document control

| Field | Value |
|---|---|
| Report title | VAPT Readiness Assessment (white-label, CREST-aligned) |
| System under test | Project Sentinel — API (Django 6.0.10, DRF 3.18.3) and web console (Next.js 16.4.6) |
| Build tested | Compliance release candidate of 22–23 November 2026 (the images of C-04) |
| Assessment type | **Internal readiness assessment**, performed by BeeSoft, following CREST penetration-testing methodology and OWASP WSTG / ASVS / API Security Top 10 |
| Assessor | BeeSoft security engineering (internal) |
| Dates | 29 November 2026 |
| Classification | Restricted — NITDA ITSA&G and Contractor |
| Version | 1.0 |

> **What this is and is not.** This is BeeSoft's own dry run to confirm the platform is ready for the independent
> penetration test required by checklist item **D-02**. It follows the same methodology a CREST-accredited tester
> uses, so that the real test holds no surprises. **It is not** the independent VAPT and does not carry CREST
> accreditation or an independent tester's sign-off; D-02 is still performed by a NITDA-licensed, CREST-accredited
> testing organisation on NITDA's production-like VM before go-live. This report may be shared with that tester as a
> pre-assessment.

# 1. Executive summary

BeeSoft tested the Project Sentinel release candidate against the CREST methodology and the OWASP ASVS, Web Security
Testing Guide and API Security Top 10, from the position of an unauthenticated attacker and of authenticated users at
each of the four roles (Viewer, Analyst, Operator, Administrator).

**Verdict: the platform is in a strong position to pass an independent CREST web-application and API penetration
test.** No critical or high application vulnerability was found. Authentication, session management, role-based access
control, injection defences, transport security, security headers, error handling and the data-protection controls
all held under active testing.

One **medium** design-consistency issue was found in object-level authorisation (the contents of a listening session
are reachable across session owners through two list routes, while the session itself is access-controlled). Two
**informational** observations are recorded. The only critical/high items an automated scanner still reports are the
base operating-system package vulnerabilities already assessed in the SBOM report (C-04): they have no fix from the
distribution yet, are not reachable in this configuration, and are accepted pending the upstream fix.

| Severity | Count | Items |
|---|---|---|
| Critical | 0 | — |
| High | 0 | — |
| Medium | 1 | VAPT-01 (object-level authorisation consistency) |
| Low | 0 | — |
| Informational | 2 | VAPT-02 (MFA lock-out status code), VAPT-03 (JWT access-token lifetime after logout) |

Against the D-02 acceptance criterion — *no open critical or high finding at go-live* — the application has **no open
critical or high finding**. The image/supply-chain findings without an upstream fix are carried under the rule agreed
in C-04 and B-03 §6.

# 2. Scope and rules of engagement

| Item | Detail |
|---|---|
| In scope | The deployed stack over HTTPS: the web console, the REST API (94 OpenAPI operations), authentication and two-step sign-in, RBAC, the gateway/edge configuration and TLS |
| Target | A freshly built **release-candidate production-mode stack** (standalone edge, TLS, PostgreSQL 16, gunicorn, the Caddy gateway and edge), built by the deploy kit for this test |
| Not the target | **Staging** (`sentinel.beesoft.com.ng`) was deliberately **not** tested: it runs the pre-compliance build and shares a host with another team's live system; and **production** does not exist yet. D-02's own scope places the VAPT on a release-candidate stack, never on staging or production in service |
| Accounts | One account at each role; two Analyst accounts with separately owned data, for object-level tests; the Administrator enrolled in two-step sign-in through the real flow |
| Method | Black- and grey-box: unauthenticated probing, then authenticated testing with each role's JWT; manual/scripted tests plus automated DAST (OWASP ZAP 2.17.0) and TLS analysis (nmap `ssl-enum-ciphers`) |
| Exclusions | No denial-of-service load testing; no social engineering; no testing of NITDA infrastructure (not yet provisioned); third-party provider APIs out of scope |
| Evidence | Raw results in `compliance/evidence/security/2026-11-29_vapt-readiness/` (`raw/`, `dast/`, `tls/`) |

# 3. Methodology and risk rating

The assessment followed the CREST penetration-testing phases — reconnaissance, configuration review, authentication
and session testing, authorisation testing, input-validation and injection testing, business-logic testing, transport
security, and reporting — mapped to the OWASP ASVS 5.0 verification requirements, the OWASP Web Security Testing Guide,
and the OWASP API Security Top 10 (2023).

Findings are rated by CVSS v3.1 base score: Critical (9.0–10.0), High (7.0–8.9), Medium (4.0–6.9), Low (0.1–3.9),
Informational (no direct security impact).

# 4. Findings

## VAPT-01 — Inconsistent object-level authorisation on session content (Medium)

**CVSS v3.1: 4.3 — AV:N/AC:L/PR:L/UI:N/S:U/C:L/I:N/A:N.** OWASP API1:2023 (BOLA); WSTG-ATHZ-04.

A listening session behaves as an access-controlled container for its owner: a non-owner, non-administrator user
receives **HTTP 404** on `GET /api/v1/sessions/{id}/` and its nested `/posts/` and `/articles/`, and **HTTP 403** on
`GET /api/v1/dashboard/session/{id}/` and its export. The same session's collected content is, however, readable by
any user holding the `listening:view` permission through routes that are not owner-scoped:

| Route (Analyst A → Analyst B's session) | Result |
|---|---|
| `GET /api/v1/sessions/{B}/` | 404 (enforced) |
| `GET /api/v1/dashboard/session/{B}/` | 403 (enforced) |
| `GET /api/v1/posts/by-session/{B}/` | **200 — 20 posts returned** |
| `GET /api/v1/posts/?session_id={B}` | **200 — 20 posts returned** |
| `GET /api/v1/news/by-session/{B}/` | **200 — 5 articles returned** |

**Impact.** One analyst can read the posts and news gathered under another analyst's session, bypassing the ownership
boundary the session-level routes enforce. For an internal monitoring platform whose analysts share a mission this may
be acceptable, but the enforcement is inconsistent: the same data is protected on three routes and exposed on three.
An independent tester will raise this as broken object-level authorisation and ask for the intended model.

**Remediation.** Decide whether a listening session is a per-analyst confidentiality boundary.

- If **yes**: apply the same owner scoping to `SocialPostViewSet` and `NewsArticleViewSet` when filtered by session
  (restrict `session_id` and the `by-session` actions to sessions the caller may see, as `ListeningSessionViewSet`
  already does through `OwnerFilterMixin`).
- If **no** (sessions are shared working data): relax the session-detail 404/403 to match, and document the shared
  model, so the six routes agree.

Either way, make the routes consistent before the independent VAPT. Evidence: `raw/authz_matrix.json`.

## VAPT-02 — MFA lock-out and invalid code are indistinguishable (Informational)

After five wrong authenticator codes the challenge locks for 15 minutes (verified: a subsequently correct code is
refused). Both the wrong-code and the locked state return **HTTP 400**, so a client cannot tell lock-out from an
invalid code. No security impact; a distinct `429`/`423` with a "locked" reason would help clients and testers.
Evidence: `raw/mfa.json`.

## VAPT-03 — Access token valid until expiry after sign-out (Informational)

Sign-out blacklists the refresh token (verified: refresh after logout = 401), but an already-issued access token
remains valid until it expires (at most one hour). This is standard for stateless JWT and is documented; the one-hour
lifetime bounds the exposure. Accept as designed, or move to short-lived access tokens with server-side revocation if
an immediate hard logout is required. Evidence: `raw/mfa.json`.

# 5. Tests performed and results (coverage)

Every assertion below was tested on the live stack. "PASS" means the control behaved securely under active attack.

| Area | Test | Result | |
|---|---|---|---|
| Authentication | JWT forgery (alg=none, payload tamper + original sig, wrong-key re-sign, expired, refresh-as-access, garbage) | All rejected (401) | PASS |
| Authentication | MFA enforced for Administrator; pre-auth challenge token not accepted as bearer | mfa_token -> 401 on /users/, /dashboard, /audit | PASS |
| Authentication | MFA lock-out after 5 failures | Correct code refused after 5 wrong | PASS |
| Authentication | Sign-in brute-force rate limiting | 429 after ~10 attempts/min | PASS |
| Authentication | User enumeration (message + timing) | Identical message; ~5-6 ms both | PASS |
| Session | Sign-out revokes the refresh token | refresh after logout = 401 | PASS |
| Session | Refresh-token rotation + blacklist-after-rotation | old refresh invalid after use | PASS |
| Authorisation (function) | Admin-only endpoints (users, user-roles, roles, audit, system) denied to Viewer/Analyst/Operator | 403 on all | PASS |
| Authorisation | Unauthenticated access to protected endpoints | 401 on all; health public by design | PASS |
| Authorisation (object) | Non-owner access to another user's session / dashboard-session | 404 / 403 | PASS |
| Authorisation (object) | Non-owner access to session posts/news via flat routes | 200 (see VAPT-01) | → VAPT-01 |
| Privilege escalation | Mass assignment on update_profile (is_staff, is_superuser, role) | Ignored; no elevation | PASS |
| Injection | SQLi boolean + time-based on 8 DB-backed parameters (72 payloads) | No 5xx; max 0.06 s; no delay | PASS |
| Injection | Malformed parameters (bad UUID/date/int, NUL byte) | HTTP 400, never 5xx | PASS |
| Injection | Reflected XSS probe on search | Not reflected (JSON API) | PASS |
| Configuration | Admin/browsable-API/schema/.env/.git/static/traversal | All 404 | PASS |
| Configuration | DEBUG off; error pages leak no stack trace | Clean 'Not Found'; DEBUG=False | PASS |
| Configuration | Dangerous HTTP methods (TRACE/TRACK/CONNECT) | 405 | PASS |
| Configuration | Security headers (HSTS, CSP, COOP, CORP, XFO, nosniff, Referrer, Permissions) | All present | PASS |
| Configuration | ALLOWED_HOSTS enforced | Bad Host -> 400 at the API | PASS |
| Configuration | HTTP to HTTPS redirect; no plaintext content | 308 to HTTPS | PASS |
| Configuration | CORS not permissive | No ACAO for foreign Origin | PASS |
| Resource consumption | Request body cap / pagination cap | 12 MB -> 413; page_size capped at 100 | PASS |
| Data exposure | Secrets in serialisers (/users/me, post) | No password/secret/hash fields | PASS |
| Transport | TLS protocols and ciphers | TLS 1.3 only, grade-A AEAD; no SSLv2/3/TLS1.0/1.1 | PASS |
| Data protection | Author-profiling (enrichment) gate | 409 while disabled | PASS |
| Data protection | Audit trail integrity and access | Hash chain verified intact; audit admin-only; security events (incl. denied) recorded | PASS |

# 6. Transport security (TLS)

nmap `ssl-enum-ciphers` against the front door returned **TLS 1.3 only**, with grade-A AEAD cipher suites
(`AES-128-GCM`, `AES-256-GCM`, `CHACHA20-POLY1305`), server cipher preference and a post-quantum key exchange
(X25519MLKEM768). SSLv2, SSLv3, TLS 1.0 and TLS 1.1 are not offered. HTTP Strict Transport Security is set
(`max-age=31536000; includeSubDomains`) and plain HTTP redirects to HTTPS. Evidence: `tls/nmap-ssl.txt`.

The test stack uses Caddy's internal certificate authority (a self-signed CA for local testing). In production the TLS
mode is `auto` (Let's Encrypt) or `files` (a NITDA-provided certificate); the protocol and cipher policy is the same
Caddy default in every mode. The independent VAPT should re-confirm TLS on the production certificate.

# 7. Dynamic application security testing (OWASP ZAP 2.17.0)

OWASP ZAP 2.17.0 was run in two modes against the stack: a **baseline** scan (spider and passive rules,
unauthenticated) and an **authenticated API active scan** (active rules against every operation of the OpenAPI
description, signed in as an Analyst). During the entire scan the API returned **zero server errors (HTTP 5xx)** and
gunicorn performed **zero worker restarts**, confirming that the input-handling and keep-alive fixes (C-02 CL-37,
CL-38) hold under a full active scan.

| Scan | High | Medium | Low | Informational |
|---|---|---|---|---|
| Baseline (passive) | 0 | 2 | 2 | 6 |
| Authenticated API active scan | 1\* | 2 | 1 | 5 |

\* False positive — see below.

| Alert | Risk | Assessment |
|---|---|---|
| SQL Injection (API scan, 9 instances) | High (ZAP) | **False positive.** All nine instances are on the rate-limited sign-in and two-step endpoints (`/auth/token/`, `/auth/mfa/*`). ZAP infers injection by comparing a "true" and a "false" probe; on these endpoints the two answers differ because of the sign-in rate limit (HTTP 429) and authentication logic, not SQL. Independently disproven here: 72 boolean and time-based payloads across eight database-backed parameters produced no server error and no time delay (section 5), and every query uses Django's parameterised ORM. The independent VAPT re-tests injection (D-02). |
| CSP: `script-src`/`style-src` `'unsafe-inline'` | Medium | Known and accepted: Next.js inlines its hydration script and some styles. `connect-src 'self'` still prevents an injected script from exfiltrating tokens. A nonce-based policy is planned (B-03 P14). |
| Cross-Origin-Embedder-Policy missing | Low | Deliberate: COEP would block the Deep Trace preview's sample avatars. Cross-Origin-Opener-Policy and Cross-Origin-Resource-Policy are set. |
| Unexpected content type (227) | Low | The Django "Not Found" HTML page returned for the scanner's probe paths that match no route; no data disclosed. |
| Timestamp disclosure; informational alerts | Low/Info | Descriptive (a build number in a minified asset; cache and content-type notes). No action. |

The DAST result reproduces the independent findings in this report and the earlier scans in C-03: no exploitable
high-risk issue, the two accepted CSP mediums, and no server errors. Evidence: `dast/zap-baseline.{json,html}`,
`dast/zap-api.{json,html}`, `dast/summary.md`.

# 8. Supply chain and known vulnerabilities

Component and image vulnerabilities were assessed in the SBOM report (C-04) and the secure-development evidence (C-03)
of the same release candidate and are not re-run here. In summary: the application's own dependencies have **no known
vulnerability** (pip-audit over 52 packages; npm audit 0; Semgrep and Bandit clean of medium+); the container images
carry base operating-system package vulnerabilities (Debian 12 and Alpine) for which the distribution has **no fix
yet**. Those without a fix are assessed as not reachable in this configuration and are accepted pending the upstream
fix, under the rule in B-03 §6; the twelve high findings that do have an upstream fix live in modules compiled into
Caddy or Alpine's `age` and close when those projects ship a release. An independent tester will see the same image
findings; C-04 provides the assessment they need.

# 9. Readiness verdict

| D-02 criterion | Status at this assessment |
|---|---|
| No open **critical** application finding | **Met** — none found |
| No open **high** application finding | **Met** — none found |
| Authentication, MFA, session management | **Strong** — no bypass found |
| Authorisation (function and object level) | **Strong**, with one medium consistency item (VAPT-01) to close |
| Injection, input validation, error handling | **Strong** — no injection; no information disclosure |
| Transport security and security headers | **Strong** — TLS 1.3, full header set |
| Image / supply-chain findings without an upstream fix | Carried with their C-04 assessment (B-03 §6) |

**BeeSoft's conclusion:** close VAPT-01 (a small, well-understood change or a documented design decision), consider the
two informational items, and the platform should pass the independent CREST test with no critical or high finding. The
independent VAPT (D-02) remains required and runs on NITDA's production-like VM with the production certificate.

# Appendix A — Evidence index

| File | Contents |
|---|---|
| `raw/authz_matrix.json` | 79 authenticated requests across roles; function-level and object-level authorisation |
| `raw/jwt_authn.json` | JWT forgery, logout revocation, brute-force, user-enumeration tests |
| `raw/mfa.json` | MFA enforcement, challenge-token misuse, lock-out, clean logout |
| `raw/input_config.json` | Injection (72 payloads), malformed input, XSS probe, exposed paths, debug/error handling, HTTP methods |
| `raw/bizlogic.json` | Enrichment gate, CORS, cookies |
| `raw/consolidated.json` | Findings and the coverage matrix |
| `tls/nmap-ssl.txt` | TLS protocol and cipher enumeration |
| `dast/zap-baseline.*`, `dast/zap-api.*`, `dast/summary.md` | OWASP ZAP baseline and authenticated API active scan |

*Prepared by BeeSoft (Contractor) as an internal readiness assessment. Not the independent VAPT (D-02).*
