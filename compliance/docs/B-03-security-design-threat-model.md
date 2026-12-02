---
ref: B-03
title: Security Design and Threat Model
item: "Security design: threat model, RBAC, MFA for administrators, audit logs kept at least 12 months, encryption, secrets management, secure SDLC (OWASP ASVS, NIST SSDF)"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: "Restricted: NITDA ITSA&G and Contractor"
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Trust boundaries TB4 (worker to the BeeSoft Social API, client key), TB8 (the service to the providers, BeeSoft) and TB9 (shared front door); new threat T28 (shared intermediary server) and planned item P16; client key in the secrets table; handle correction (T11); AI model by alias (T23); P13 done for new records; secure development state with the back end's CI (section 6, P12); P10 done; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document gives the security design of the NITDA Social Media Trends Analytics Platform ("Sentinel") and the
threat model it answers, for review by the ITSA&G Division before the development of the affected modules
(checklist B-03, DSGF Phase 2 conditions). It covers the platform as built on 2 December 2026 (the Phase I assets
plus the security controls added for Phase II) in both environments: **production** on NITDA's infrastructure in
Nigeria, and **staging** on BeeSoft's infrastructure (test data only). Since issue 1.1 it also covers the **BeeSoft
Social API**, BeeSoft's service through which the platform reaches news, social data and AI (C-02 CL-42 to CL-50;
C-08 P0): implemented and verified locally on 1 to 2 December 2026, not yet deployed (staging still runs the earlier
release, which calls the providers directly). Architecture and data flows are in B-01; the data inventory and
classification in A-09; the DPIA in D-06; the evidence that the controls work in C-03 and D-05.

| Checklist element | Where it is answered |
|---|---|
| Threat model | §3 (assets and boundaries), §4 (threats and controls) |
| RBAC | §5.2 and Appendix A (role matrix) |
| MFA for administrators | §5.1 |
| Audit logs kept at least 12 months | §5.3 |
| Encryption | §5.4 |
| Secrets management | §5.5 |
| Secure SDLC (OWASP ASVS, NIST SSDF) | §6 and Appendices B and C |
| Residual risks and planned work | §7 |

# 2. Security objectives and classification

Sentinel collects public social-media posts and news about Nigerian public discourse and analyses them with AI. Its
security objectives, in order:

1. **Confidentiality** of collected data and its analysis. Collected posts include handles and display names; their
   text and the AI's inferences can reveal political opinion, religion or ethnicity, which the NDPA 2023 treats as
   sensitive personal data. A-09 proposes NITDA classification Level 2 (Sensitive) with residency in Nigeria.
2. **Integrity and accountability**: every action by a platform user is attributable and the record cannot be
   altered unnoticed (the audit trail, kept at least 12 months).
3. **Availability** of the service at the agreed level (99.5% monthly; B-06, D-12).
4. **Responsible AI**: AI output informs analysts; it never acts on a person on its own (B-05).

# 3. System, assets and trust boundaries

## 3.1 Components

![Containers and trust boundaries (B-01 has the full C4 model)](c4-containers.png){width=100%}

| Component | Role | Exposure |
|---|---|---|
| Edge (production) or EFMS's Caddy (staging) | TLS termination, ports 80/443 | Internet (or NITDA's network) |
| Gateway (Caddy) | Routing, security headers, body-size cap, blocks `/admin` and the browsable API | Front door only |
| Web console (Next.js) | User interface | Through the gateway |
| API (Django REST Framework, gunicorn) | Business logic, authentication, authorisation, audit | Through the gateway (`/api/`, `/health/`); outbound HTTPS to the BeeSoft Social API for the system status only |
| Worker (Django-Q2) | Flows (news, social data and AI through the BeeSoft Social API), alert emails, retention jobs, audit sealing | Outbound HTTPS to the BeeSoft Social API and the email API only |
| Database (PostgreSQL 16) | All data | Internal network only |
| Backup | Nightly encrypted dumps | Internal; files on the host |
| BeeSoft Social API (BeeSoft's service, outside the platform; C-08 P0) | Relays news, social data and AI requests to the providers behind it (C-08, P1 to P4); stores nothing; refuses scraping for every client | One instance on BeeSoft's server at Hetzner, Helsinki, behind the front door that server shares with Sentinel's staging and BeeSoft's EFMS UAT stack; HTTPS at `social-api.beesoft.com.ng`; every call except the public liveness check needs a client key |

## 3.2 Assets

| Asset | C | I | A | Notes |
|---|---|---|---|---|
| Collected posts, articles, signals, analysis, reports, alerts | High | Medium | Medium | Personal and possibly sensitive data (A-09) |
| User accounts, password hashes, TOTP secrets, recovery codes | High | High | Medium | |
| Audit trail and its seals | Medium | **High** | Medium | Accountability; kept ≥ 12 months |
| BeeSoft Social API client key, email key | High | Medium | Medium | Misuse spends the client's quotas and BeeSoft's provider budgets and exposes queries. Sentinel holds no provider key: BeeSoft holds those in the BeeSoft Social API (§5.5) |
| Requests and answers in transit through the BeeSoft Social API (search terms; articles; posts with handles and display names; AI prompts and answers) | High | Medium | High | Not stored by the service; every flow depends on it (T28) |
| Platform secrets (Django key, database password, field-encryption key) | High | High | High | |
| Backups and the backup decryption key | High | High | High | The key is held offline |
| AI outputs (sentiment, flags) | Medium | High | Low | Feed alerts reviewed by people |
| Source code, images, deploy kit | Low | High | Medium | Supply-chain integrity |

## 3.3 Trust boundaries

| ID | Boundary | Crossing |
|---|---|---|
| TB1 | Internet or NITDA network → front door | HTTPS from users' browsers |
| TB2 | Front door → gateway → API/console | Internal Docker network on the host |
| TB3 | API/worker → database | Internal network, password authentication |
| TB4 | Worker (and the API, for the system status) → BeeSoft Social API; worker → email API | Outbound HTTPS. To the BeeSoft Social API with the environment's client key as a bearer token: POST JSON requests (search terms and text never appear in URLs) with an `X-Request-ID`; production settings refuse any address but `https://` (except localhost or a Docker network alias). On staging only, an optional fallback (`SENTINEL_BEESOFT_SOCIAL_API_INTERNAL`) calls the service over plain HTTP on the host's Docker `edge` network, which never leaves the host. To Resend with the email key. Sentinel holds no provider key |
| TB5 | Operator → server | SSH (key only) by named administrators; NITDA controls production access |
| TB6 | Deployer's workstation → server | SSH; bundle upload; the BeeSoft Social API client key and the email key sent to a root-only file (first deploy, and `deploy.sh --keys`) |
| TB7 | Collected content → AI prompts and the console | Untrusted text from the public crosses into the AI and into pages |
| TB8 | BeeSoft Social API → providers (BeeSoft) | Outbound HTTPS from BeeSoft's service to the providers behind it (C-08, P1 to P4) with BeeSoft's provider keys, on BeeSoft's accounts; BeeSoft controls it as NITDA's processor (C-08), outside Sentinel's code and settings. Scraping (the enrichment provider, P4) is refused for every client |
| TB9 | Shared front door → BeeSoft Social API, on BeeSoft's server | TLS from Sentinel ends in the front door that the server shares with Sentinel's staging and BeeSoft's EFMS UAT stack (EFMS's Caddy); the front door reaches the service over plain HTTP on the host's Docker `edge` network. Whoever has root on that host can see requests and answers in transit (T28) |

# 4. Threat model

Method: STRIDE per element and trust boundary, with likelihood and impact rated 1 (low) to 3 (high) before controls;
residual risk after the implemented controls. "Implemented" means in the code on 2 December 2026 (for the BeeSoft
Social API: in its code, verified locally, not yet deployed); "verified" cites the evidence in C-03/D-05 and, for the
move to the BeeSoft Social API, the verification record of 2 December 2026 (C-05).

| ID | Threat (STRIDE) | Element | L×I | Controls implemented | Residual | Further action |
|---|---|---|---|---|---|---|
| T01 | Password guessing, credential stuffing (S) | Sign-in | 3×3 | 10 attempts/min per client; passwords ≥ 12 characters with common-password, numeric and similarity checks; two-step sign-in **required for administrators**; every failure in the audit trail | Low (admins); Medium (other roles without two-step) | Recommend `MFA_REQUIRED_ROLE_LEVEL=10` (two-step for every role) in production: a setting, no code change |
| T02 | Stolen access token reused (S, E) | API | 2×3 | 1-hour access tokens; HTTPS only; HSTS; tokens never logged (gunicorn logs omit headers) | Low | — |
| T03 | Token theft through injected script (I) | Console | 2×3 | React escapes all output; no raw HTML rendering in the console; external links filtered to http(s); **Content-Security-Policy**: scripts, styles and API calls from the site's own origin only (`connect-src 'self'` stops a script sending tokens elsewhere), no framing, no plugins | Low-Medium | Tokens are kept in the browser's localStorage; consider moving the refresh token to an HttpOnly cookie (Phase II backlog) |
| T04 | Refresh-token replay (S) | API | 2×2 | Rotation on every refresh; the old token is blacklisted; sign-out revokes the refresh token on the server; a password change revokes every refresh token | Low | Inactivity time-out in the console (§7) |
| T05 | Bypassing the second step (S, E) | Two-step sign-in | 2×3 | No tokens before the second step; signed, purpose-bound challenge valid 5 minutes and void after a password change; 5 wrong codes lock the step for 15 minutes; a code cannot be replayed; recovery codes single-use, stored hashed | Low | — |
| T06 | Privilege escalation through the API (E) | API | 2×3 | Server-side permission check on every endpoint (role level and module × action); user and role management for administrators only; an administrator cannot deactivate their own account; the last active administrator cannot be revoked | Low | Independent VAPT (D-02) to test authorisation exhaustively |
| T07 | Access to another user's objects (I) | Sessions, flows, reports | 2×2 | Listening sessions, flow runs and schedules, and stored reports are filtered by owner: users below Administrator see only their own; report generation checks session ownership. Collected posts, articles, signals, alerts and the dashboard aggregates are shared by every role holding the view permission (an analytic workspace) | Low | Confirm the sharing model with the Product Owner (A-04) |
| T08 | SQL injection (T, I) | API | 1×3 | Django ORM with bound parameters throughout; no SQL built from input | Low | — |
| T09 | Malicious content in collected posts reaching reports (T) | Reports | 2×2 | PDF text escaped (no markup injection); CSV cells beginning `= + - @` neutralised (formula injection) | Low | — |
| T10 | Prompt injection through collected posts (T) | AI | 2×2 | The model only returns structured data (JSON schema); it has no tools and takes no action; flags only open alerts for human review; posts are matched to results by number | Low | Track in AI evaluation (B-05) |
| T11 | Disclosure of personal data to AI and other providers (I) | Worker → BeeSoft Social API → providers (TB4, TB8) | 3×2 | Data minimisation: prompts carry post text and platform only, with no author handle; the BeeSoft Social API removes the line naming the author that the social data provider (C-08 P2) puts at the start of each post, and Sentinel drops such a leading line before any AI request, which also covers posts stored earlier (since 2 December 2026, CL-45; verified locally: 0 of 427 posts collected through the service began with it). **Correction:** until then the handle reached the AI provider (C-08 P1) inside the text of posts that began with that line, although issue 1.0 said it was never sent; staging still runs that earlier release until the integration release is deployed. Alert emails carry no post text or author; only search terms and the country go to the news and social data capabilities; the BeeSoft Social API stores nothing; author profiling (enrichment) switched off until the DPIA approves it, and refused by the BeeSoft Social API for every client | Medium (cross-border processing by the providers behind the BeeSoft Social API, C-08 P1 to P4; transit through Finland, T28) | DPIA (D-06), transfer basis and provider terms (C-08), NITDA–BeeSoft processor agreement, hosting options (B-02) |
| T12 | Secrets disclosed (I) | Server, images, logs | 2×3 | Secrets only in a root-only settings file on the server (0600); none in code, images or logs; DEBUG off; generic error responses | Low | §5.5 procedures |
| T13 | Audit trail altered or erased (T, R) | Database | 2×3 | Append-only in the application; PostgreSQL trigger refuses UPDATE, DELETE of rows younger than 365 days and TRUNCATE; **hash-chained seals every 10 minutes**, checked by `verify_audit_chain`; kept 400 days | Low | Separate, least-privilege database role for the application (§7); record the latest seal hash outside the platform monthly |
| T14 | Backup theft (I) | Backups | 2×3 | Dumps encrypted with age (X25519) to a public key; the private key is kept offline; root-only directory | Low | Copy to NITDA backup storage (D-12) |
| T15 | Denial of service (D) | Front door, API | 2×2 | 10 MB request-body cap; rate limits on unauthenticated endpoints; per-container CPU and memory caps; request timeouts | Medium | NITDA network protection (DDoS filtering, WAF) in production |
| T16 | Compromised dependency or base image (T) | Build | 2×3 | Pinned direct dependencies and a frozen lock file; official base images; SBOM per image per release; dependency and image vulnerability scans; patching after each scan (22 Nov 2026: Django, DRF, Next.js and others; base images Caddy 2.11.9 and PostgreSQL 16.16); the distributions' security updates applied at every build; the providers' client libraries removed from Sentinel on 2 Dec 2026 (14 pins fewer; CL-42, CL-50) | Low-Medium | Pin base images by digest; sign images (§7) |
| T17 | Container breakout or host compromise (E) | Host | 1×3 | Non-root processes (uid 10001; the database and backup as `postgres`); read-only root file systems and no Linux capabilities for the API, worker, console, gateway, backup and database (the edge is the exception, by necessity: it binds ports 80/443); no privilege escalation anywhere; only the front door publishes ports | Low | Host hardening on NITDA's VM (§5.6) |
| T18 | Interception in transit (I, T) | TB1, TB4, TB8 | 1×3 | TLS on every external connection, including Sentinel → BeeSoft Social API (production settings refuse any other scheme) and the service → providers; HSTS one year; HTTP redirected to HTTPS; internal traffic stays on the host's private Docker network. Exposure on BeeSoft's server, where TLS ends in the shared front door, is T28 | Low | — |
| T19 | Insider misuse of monitoring capability (I, R) | Whole platform | 2×3 | Role-based access; every action audited and attributable; retention limits; human review of alerts | Medium | Acceptable-use policy, training and periodic audit review by NITDA (D-10, D-12) |
| T20 | Orphaned or excessive accounts (E) | Users | 2×2 | Administrators manage accounts in the console; deactivation ends access; audit of every change | Low-Medium | Quarterly access review (E-05) |
| T21 | Clickjacking (T) | Console | 1×2 | X-Frame-Options DENY; CSP `frame-ancestors 'none'` | Low | — |
| T22 | Cross-site request forgery (T) | API | 1×2 | API authentication by bearer token, not cookies; Django admin not served | Low | — |
| T23 | AI model change or retirement degrades results (T, D) | AI | 3×2 | Sentinel names a model only by an immutable alias of the BeeSoft Social API (`bsa-ai-1`, the default; an alias never points to another model, a new model gets a new alias; B-05 maps aliases to models), set per task if needed (`SENTINEL_AI_<TASK>_MODEL`) or left to the client's default in the service; every result records service, task, alias and build (the build changes when the provider serves another version under the same alias); every candidate alias evaluated with `evaluate_ai --model` before use; a change of alias, in Sentinel or of a client's default in the service, is a model change: evaluated, notified (C-08 §6.1) and logged (C-02); the AI provider's shutdown of the earlier default model on 1 December 2026 was handled by a deliberate change on 22 November 2026 | Low | E-05 change procedure |
| T24 | Biased AI output harming groups (T) | AI | 2×3 | Aggregates only; alerts reviewed by people; fairness evaluation (B-05; through the BeeSoft Social API on 2 December 2026, `bsa-ai-1` did not meet the proposed group-gap target for ethnicity, state and party, with no systematic flip); no decision about a person rests on AI output | Medium | B-05 mitigation plan |
| T25 | Loss of the database (D) | Database | 1×3 | Nightly integrity-checked dumps, 14 days, encrypted; tested restore (`restore-test`) | Low | Off-host copies (D-12) |
| T26 | Malicious release bundle from a compromised deployer workstation (T) | TB6 | 2×3 | The bundle is built from git (committed files and the changes git does not ignore); its `BUNDLE` file records the commit ID of each repository and marks uncommitted changes (`deploy/make_bundle.sh`); upload over SSH with key authentication | Medium | Image signing (P4); CI with pull-request review and branch protection (P12) |
| T27 | Stolen deployer SSH key or compromised workstation gives root on the VM (S, E) | TB5, TB6 | 2×3 | SSH with key authentication only (the deploy kit never uses a password); settings and secrets in a root-only file (0600) | Medium | SSH only from NITDA's administration network or VPN, and root or a sudo-based variant as ITD decides (§5.6); BeeSoft's SSH keys removed at handover (E-07) |
| T28 | Shared intermediary server: production requests and answers in transit on BeeSoft's server, shared with test systems, are read, altered or stopped there (I, T, S, D) | BeeSoft Social API (TB4, TB8, TB9) | 2×3 | In the BeeSoft Social API (implemented and verified locally; not yet deployed): **stores nothing** (no database, cache, file storage or payload logs; answers carry `Cache-Control: no-store`); logs hold metadata only, with a redaction filter on every log handler (verified locally: 156 log lines for 134 requests, no search term, post or article text, prompt or key); POST JSON bodies, so search terms and text never appear in URLs or proxy logs; the front door's site for the service writes no access log; **one client key per environment** (staging and production), of which the service holds only a SHA-256 hash, compared in constant time; per-client capabilities, rate limits and daily quotas, so staging cannot use production's share; at most 16 requests in flight per client and 40 for all clients together, and 30 s for a request body, so one client key cannot exhaust the single worker's memory (since the code review of 2 December 2026); scraping refused for every client; its own Docker Compose project, in a hardened container (non-root, read-only root file system, no Linux capabilities, `no-new-privileges`, memory and CPU caps, no published port). Between Sentinel and the front door: HTTPS. A failure of the service does not touch the console or stored data: flows record it and continue where they can (B-06 NFR-17) | Medium. TLS ends in the shared front door on the same host, which reaches the service over plain HTTP on the host's Docker `edge` network, so BeeSoft staff with root on that server can see production requests and answers in transit, and a compromise of any system on the host, test systems included, could expose them; production data transits Finland on a server that also runs Sentinel's staging and BeeSoft's EFMS UAT stack; the per-client address allowlist (`allowed_ips`) is not a strong control there, as any container on the `edge` network can claim any client address, so only the client key authenticates a caller; one instance with one worker: a fault or memory pressure on the shared host stops every flow (its container is the kernel's first choice should the host run out of memory) | P16: NITDA–BeeSoft processor agreement (sub-processor list, advance notice, no storage, audit, deletion and return); the DPO's decision on production data in transit through Finland (D-06 R15), or a BeeSoft Social API instance in Nigeria (B-02); ITD's outbound rule limited to `social-api.beesoft.com.ng`; optionally NITDA's egress range for the production client's allowlist |

There are no file uploads anywhere in the platform, and the server fetches no URL supplied by a user.

# 5. Security controls

## 5.1 Authentication and two-step sign-in (MFA)

- **Passwords**: Django's PBKDF2-SHA256 hashing; at least 12 characters (the console's forms say the same); checks
  against common passwords, all-numeric passwords and similarity to the user's details. Changing a password revokes
  every refresh token, so every session ends when its access token expires (within the hour).
- **Tokens**: JSON Web Tokens (simplejwt). Access tokens last 1 hour, refresh tokens 1 day; refresh rotates the token
  and blacklists the old one; **sign-out revokes the refresh token on the server** (`POST /api/v1/auth/logout/`,
  audited), so a signed-out session cannot be renewed. Tokens carry the user's role, level and permissions so the
  console can shape its menus; the API never trusts them for authorisation without its own checks. No inactivity
  time-out yet (planned, §7).
- **Two-step sign-in (TOTP, RFC 6238)**: **required for Administrators** (role level 40,
  `MFA_REQUIRED_ROLE_LEVEL`); optional for other users from Account & security. At first sign-in an administrator scans
  a QR code into an authenticator app (issuer "NITDA-SMTAP") and receives ten single-use recovery codes. Sign-in: the
  password step returns only a signed challenge (5 minutes, purpose-bound, void after a password change); tokens are
  issued only after a valid code. Five wrong codes lock the step for 15 minutes; a used code cannot be replayed;
  recovery codes are stored as salted SHA-256 hashes. A lost authenticator is reset by another administrator (console)
  or by the server operator (`reset_mfa`), and the reset is audited.
- **Rate limits**: sign-in 10 per minute per client; two-step endpoints 10 per minute; every other unauthenticated
  call (including token refresh) 30 per minute.
- **Verified**: 17 of 17 end-to-end checks through the production-mode front door on 22 November 2026 (D-05).

## 5.2 Authorisation (RBAC)

Four roles, ordered by level: Viewer (10), Analyst (20), Operator (30), Administrator (40). Each role holds a set of
actions per module (Appendix A). Every API view checks either a module action (`has_module_permission`) or a minimum
level (`has_minimum_role_level`); administrators alone manage users and roles, view system status and read or export
the audit trail. Guards: an administrator cannot deactivate their own account; the last active administrator cannot
lose the role; report generation for a session checks that a non-administrator owns it.

## 5.3 Audit logging (kept at least 12 months)

- **What**: every sign-in step (success and failure), every two-step action, every change made through the API
  (POST, PUT, PATCH, DELETE) and every export or download. Each event records time (UTC), actor and the actor's email,
  action, outcome (success, failure, denied), method, path, status code, target, client IP address (the proxy chain is
  trusted only from the gateway) and user agent, plus details. Passwords, tokens and codes are never recorded.
- **Integrity**: append-only in the application. On PostgreSQL a trigger refuses any UPDATE (except detaching a deleted
  user), any DELETE of rows younger than 365 days and any TRUNCATE (verified, D-05). **Tamper evidence**: every 10
  minutes a job seals the new events with a SHA-256 digest chained to the previous seal (`audit_seals`, itself
  protected by a trigger); `manage.py verify_audit_chain` recomputes the chain and names the first seal whose events
  were changed, removed or inserted, and prints the latest seal hash so it can be recorded outside the platform. This
  answers the requirement for tamper-evident (cryptographic) audit trails in NITDA's software development guideline.
- **Retention**: `AUDIT_RETENTION_DAYS` = 400 (the code refuses less than 366); purged daily at 02:30 UTC.
- **Access and review**: administrators only, in the console (filters and CSV export). Review: weekly for failed
  sign-ins, denied actions and administrative changes; monthly chain verification (D-12).
- **Clock**: UTC throughout; the host keeps time by NTP.

## 5.4 Encryption

| Where | How |
|---|---|
| In transit, users | TLS by Caddy (TLS 1.2 and 1.3, modern cipher suites by default); HSTS one year with subdomains; HTTP redirected to HTTPS; secure cookies |
| In transit, external services | HTTPS to the BeeSoft Social API (production settings refuse any other scheme, except localhost or a Docker network alias) and to the email API. TLS to the BeeSoft Social API ends in the shared front door on BeeSoft's server, which reaches the service over plain HTTP on that host's Docker network (T28); the service calls the providers behind it over HTTPS. On staging only, the optional fallback of TB4 uses plain HTTP over the host's Docker `edge` network |
| In transit, inside the host | Private Docker networks on a single host (no traffic leaves the host unencrypted) |
| At rest, secrets of two-step sign-in | Fernet (AES-128-CBC with HMAC-SHA256) under `FIELD_ENCRYPTION_KEY` |
| At rest, passwords and recovery codes | PBKDF2-SHA256 (passwords); salted SHA-256 (high-entropy recovery codes) |
| At rest, backups | age (X25519 + ChaCha20-Poly1305) to an offline key |
| At rest, database volume | **Host disk encryption on NITDA's VM** (a hosting requirement, B-02); the application does not encrypt whole tables |

Key management: the Django secret key, database password and field-encryption key are generated on the server at
installation (random, 256 bits or more) and kept in the root-only settings file; the backup key pair is generated
offline by NITDA's backup custodian, who gives only the public key to the server.

## 5.5 Secrets management

| Secret | Generated by | Stored | Who can read it |
|---|---|---|---|
| Django secret key, database password, field-encryption key | The deploy kit, on the server | `/opt/sentinel/state/sentinel.env` (root, 0600) | Server administrators |
| BeeSoft Social API client key (one per environment: `sentinel-staging`, `sentinel-production`) | BeeSoft, with the service's kit, which writes it straight into the environment's keys file on the deployer's machine without displaying it; the service holds only its SHA-256 hash | Same file; sent from the deployer's machine (first deploy, and `deploy.sh --keys`), never stored in the repository | Server administrators |
| Email API key | The email account owner (NITDA in production) | Same file; sent the same way | Server administrators |
| Provider API keys (C-08, P1 to P4) | BeeSoft, as account holder | Not in Sentinel: in the BeeSoft Social API's root-only settings file on BeeSoft's server | BeeSoft's administrators of that server |
| First administrator password | The deploy kit | Shown once to the deployer; root-only file | The named administrator |
| Backup private key | NITDA's backup custodian | Offline (not on the server) | Custodian |

Until handover, the production client key and NITDA's email key are also kept by BeeSoft's deployer in
`.env.production` on the deployer's workstation. Git ignores that file, so it is never in the repository or in a
release bundle; `deploy/deploy.sh` reads it (`SENTINEL_KEYS_FILE` in `deploy/environments/production.env`) to send the
keys to the server's root-only settings file. At handover NITDA takes custody of the keys and BeeSoft deletes its copy
(E-07).

No secret is in source code, images, logs or the compliance documents. Secrets are changed when a person with access
leaves, on suspicion of compromise, and at least once a year (E-05). Production holds no provider account of its own:
news, social data and AI come through the BeeSoft Social API on BeeSoft's accounts (C-08 P0; CL-44); production uses
NITDA's own email account. With the integration release (not yet deployed) Sentinel's settings file holds no provider
key on staging either.

## 5.6 Hosting and network (production requirements for NITDA's VM)

Inbound: ports 443 and 80 (redirect) only, from the networks NITDA chooses; SSH by key only, from NITDA's
administration network or VPN (the deploy kit runs as root over SSH; NITDA ITD decides whether that is acceptable or
asks for a sudo-based variant). Outbound: HTTPS to the BeeSoft Social API at `social-api.beesoft.com.ng` (one rule
from ITD for news, social data and AI; BeeSoft's server at Hetzner, Helsinki), to the other services in C-08 (email;
certificates when Sentinel's edge obtains them) and to the package registries during deployment. If ITD provides
NITDA's egress range, BeeSoft can bind the production client key to it in the service (`allowed_ips`); on the shared
host that binds the key only against callers from outside the host (T28). Host: supported Linux release with automatic security updates, disk encryption, NTP, a host firewall,
Docker Engine and Compose from the official repositories, no other services exposed. Network protection (DDoS
filtering, web application firewall) and log forwarding to NITDA's monitoring are recommended (D-12).

## 5.7 Application and platform hardening

- Security headers: HSTS, Content-Security-Policy (scripts, styles, fonts and API calls from the site's own origin;
  images also from DiceBear, which serves the Deep Trace preview's sample avatars), Cross-Origin-Opener-Policy and
  Cross-Origin-Resource-Policy same-origin, X-Frame-Options DENY, X-Content-Type-Options nosniff, Referrer-Policy
  strict-origin-when-cross-origin, Permissions-Policy (no camera, microphone, geolocation); server banners removed.
- Django `check --deploy` must pass with no warning for a release to proceed (deploy kit); DEBUG off; allowed hosts
  restricted to the platform's hostname; Django admin and the browsable API not served publicly.
- Containers: the API, worker, console, gateway, backup and database run as non-root users with read-only root file
  systems and no capabilities (the database writes only its data volume, socket folder and temporary files); the
  production edge (binds ports 80/443) is the exception; all have privilege escalation blocked and memory and CPU caps.
- Input validation by DRF serializers, and query and path parameters read strictly (a malformed value is answered
  with HTTP 400 naming it, never a server error: CL-37); output encoding by React and by the report generators.

## 5.8 AI-specific controls

Structured output only; no tool use; results tied to posts by number; minimised prompts (no author handle, including
the leading line naming the author: CL-45); model choice by an immutable alias of the BeeSoft Social API after
evaluation, with service, task, alias and build recorded on every result; fairness and accuracy evaluation before any
model, alias or prompt change; human review of every alert. The prompts and response schemas stay in Sentinel; the
BeeSoft Social API only runs the model. Details: B-05.

# 6. Secure development lifecycle

BeeSoft follows NIST SP 800-218 (SSDF) version 1.1; Appendix B maps each practice to what BeeSoft does. Verification
targets OWASP ASVS 5.0.0 **Level 2**, or **Level 3** if ITD classifies Sentinel as Class A under NITDA's software
testing guideline (D-02 proposes the class); Appendix C gives the status per ASVS chapter.

**Current state, stated plainly**: Phase I and the security changes of 22 November 2026 were developed on the main
branch, and the move to the BeeSoft Social API on the branch `refactor/beesoft-social-api` (back end and console) and
on the BeeSoft Social API's main branch, without a recorded pull-request review. Since 2 December 2026 the back end's
repository runs continuous integration (`.github/workflows/ci.yml`: system checks, migration check, automated tests and
the deploy kit's tests on every push and pull request; no scans yet), and has a contributor guide, a security policy
for reporting vulnerabilities privately and a pull-request template; branch protection and required review are not
yet turned on. The console's and the BeeSoft Social API's repositories have no remote and no CI yet; the tests and
scans below were run by the developers and their results kept as evidence. **From Month 2** (P12), every change:

1. is reviewed in a pull request before merging (security-relevant changes by a second engineer), with branch
   protection in the NITDA-controlled repository (D-08);
2. passes the automated tests (331 back-end tests on 2 December 2026, including the contract tests against the BeeSoft
   Social API's published examples) and the console's type check, run by CI;
3. passes the release scans (`compliance/tools/security-scan.sh`, which since 2 December 2026 also scans the BeeSoft
   Social API's repository and image; counts in C-03): SAST (Bandit, Semgrep), dependency audit
   (pip-audit, npm audit), image vulnerabilities from the SBOMs (Grype), secrets in the shipped bundle (Gitleaks) and
   DAST (OWASP ZAP) against a release candidate; critical and high findings are fixed before release. A finding with
   no fix yet (typically a base-system package awaiting its distribution's patch) is assessed (reachable or not,
   mitigation) and listed for ITSA&G's acceptance with the release, and fixed in the first release after the fix
   appears (C-04);
4. ships with a CycloneDX SBOM per image (C-04), generated by the deploy kit;
5. is deployed only through the deploy kit, after the Go-Live Gate for production (E-01), and recorded in the change
   log (C-02).

The month-5 security audit and the independent VAPT by a NITDA-licensed testing organisation (D-02) verify the result;
critical and high findings are fixed and re-tested before clearance.

# 7. Residual risks and planned work

| ID | Item | Owner | Target |
|---|---|---|---|
| P1 | Two-step sign-in for every role in production (`MFA_REQUIRED_ROLE_LEVEL=10`) | NITDA decision; BeeSoft sets it | Before go-live |
| P2 | Least-privilege database role for the application (the migration role owns the tables; the API and worker get only the data rights they need, so not even a compromised application can disable the audit triggers) | BeeSoft | Month 4 |
| P3 | Refresh token in an HttpOnly cookie instead of localStorage | BeeSoft | Phase II backlog, before VAPT |
| P4 | Base images pinned by digest; image signing | BeeSoft | Month 4 |
| P5 | Log forwarding to NITDA's monitoring (SIEM) and alerting on failed sign-ins and broken audit chain | NITDA ITD with BeeSoft | Before go-live |
| P6 | Network protection (DDoS, WAF) in front of production | NITDA ITD | Before go-live |
| P7 | Cross-border processing by the providers behind the BeeSoft Social API (C-08, P1 to P4) and by the email provider (T11) | NITDA DPO/Legal decision (D-06, B-02) | Before data ingestion |
| P8 | Fairness of AI sentiment (T24) | BeeSoft with NITDA analysts (B-05) | Ongoing; before UAT |
| P9 | Independent VAPT and re-test | BeeSoft, licensed tester agreed with ITD (D-02) | Month 5 |
| P10 | Remove the unused legacy settings module, which held a development key (never loaded by Django). **Done**: deleted on 2 December 2026 | BeeSoft | Done |
| P11 | Inactivity time-out in the console (sign out after a proposed 30 minutes without activity) | BeeSoft | Month 3 |
| P12 | Pull-request review with branch protection, and CI running the tests and scans on every change (since 2 December 2026 the back end's CI runs its checks and tests; not yet the scans, the console or the review) | BeeSoft | Month 2 |
| P13 | Store only the provider fields the platform uses (not the full raw record, which can include follower counts and an Instagram location tag). **Done for new records** (CL-45, implemented and verified locally): new posts and articles store only the service name and the request ID. Records stored earlier keep the full raw record until `manage.py scrub_integration_history` is applied (dry run by default; not applied anywhere; `--apply` only on request, after a backup) | BeeSoft (code); applying the clean-up: on NITDA's request | New records: implemented 2 December 2026, in effect once the integration release is deployed (not yet); earlier records: on request |
| P14 | Nonce-based Content-Security-Policy, removing `'unsafe-inline'` for scripts and styles (the DAST baseline's three medium findings; Next.js supports per-request nonces) | BeeSoft | Month 4 |
| P15 | Smaller runtime images for the API and the console, to remove the Debian packages that carry most of the remaining image findings (C-04 section 5): evaluate a minimal ("distroless") runtime and Debian 13. Measured on 22 Nov 2026, the Debian 13 base images had no critical finding but more high ones than Debian 12 (84-85 against 62-65), so Debian 12 was kept | BeeSoft | Month 2 |
| P16 | Production requests in transit on BeeSoft's shared server in Finland (T28): the NITDA–BeeSoft processor agreement for the BeeSoft Social API; the DPO's decision on production data in transit through Finland (D-06 R15), or a BeeSoft Social API instance in Nigeria; ITD's outbound rule to `social-api.beesoft.com.ng` | NITDA Procurement and Legal (agreement); NITDA DPO (transit); NITDA ITD (outbound rule); BeeSoft (an instance in Nigeria, if chosen) | Before production |

# Appendix A: role and permission matrix

| Module | Viewer (10) | Analyst (20) | Operator (30) | Administrator (40) |
|---|---|---|---|---|
| Alerts | view | view, acknowledge, resolve, dismiss | + manage watchlists | as Operator |
| Analysis | view | view | view, create, edit | + delete |
| Enrichment | view | view, enrich | view, enrich | view, enrich |
| Flows | view | view | view, initiate, schedule, cancel flow, cancel schedule | as Operator |
| Listening (sessions, posts, articles) | view | view | view, create, edit | + delete |
| Reporting | view | view, generate, export, download | as Analyst | as Analyst |
| Signals | view | view, enrich | view, create, edit, activate, archive, enrich | + delete |
| System status | — | — | — | view |
| Users and roles | — | — | — | view, create, edit, delete, manage |
| Audit log | — | — | — | view, export |
| Two-step sign-in | optional | optional | optional | **required** |

Enrichment actions have no effect while author profiling is switched off platform-wide (`ENRICHMENT_ENABLED`).

# Appendix B: NIST SSDF 1.1 practices

| Practice | How BeeSoft meets it on this project |
|---|---|
| PO.1 Define security requirements | This document, B-06 (security NFRs), the checklist and NITDA's guidelines |
| PO.2 Roles and responsibilities | A-02 delivery team; named reviewers for security-relevant changes |
| PO.3 Supporting toolchains | Scripted scans (`security-scan.sh`), SBOM generation in the deploy kit, tests |
| PO.4 Criteria for security checks | Release gate: no open critical/high finding; `check --deploy` clean; tests pass |
| PO.5 Secure development environments | Separate staging (test data only); no production data on developer machines; keys outside the repository |
| PS.1 Protect code from tampering | Git repositories with access control (the console's and the BeeSoft Social API's repositories are to be given protected remotes); deposit in NITDA's repository (D-08) |
| PS.2 Verify release integrity | Bundles record the exact commits; SBOM per release; image signing planned (P4) |
| PS.3 Archive releases | Last three bundles kept on the server; SBOMs and commits in the evidence folder |
| PW.1 Design to meet security requirements | Threat model (§4), reviewed with ITSA&G |
| PW.2 Review the design | ITSA&G architecture review (B-01, B-03) |
| PW.4 Reuse well-secured software | Mature frameworks (Django, DRF, Next.js, PostgreSQL, Caddy); dependency scans |
| PW.5 Secure coding practices | ORM only, output encoding, validation by serializers, no secrets in code; Bandit and Semgrep |
| PW.6 Secure build configuration | Reproducible image builds from a lock file; non-root, read-only containers |
| PW.7 Code review and analysis | SAST on every release; pull-request review from Month 2 (P12) |
| PW.8 Test executable code | Automated tests; DAST; independent VAPT |
| PW.9 Secure defaults | Two-step sign-in for administrators, enrichment off, HTTPS only, DEBUG off by default in production settings |
| RV.1 Identify vulnerabilities continuously | Scans each release; advisories for the stack monitored; annual VAPT re-test (E-05) |
| RV.2 Assess and remediate | Critical 7 days, high 14 days, medium 30 days, low next release (D-02) |
| RV.3 Root-cause analysis | Post-incident and post-finding reviews recorded in the change log |

# Appendix C: OWASP ASVS 5.0.0 chapters

| Chapter | Status on 2 December 2026 |
|---|---|
| V1 Encoding and Sanitization | ORM parameterisation; React output encoding; PDF and CSV output protection |
| V2 Validation and Business Logic | DRF serializers; business rules (e.g. last administrator) enforced server-side |
| V3 Web Frontend Security | CSP, framing protection, nosniff, HSTS; tokens in localStorage (P3) |
| V4 API and Web Service | Versioned REST API (`/api/v1/`), OpenAPI 3 description, JSON only, authentication on all but sign-in and health |
| V5 File Handling | Not applicable for uploads (none); generated reports are served only to authorised users |
| V6 Authentication | Password policy, two-step sign-in for administrators, lockout, recovery codes, rate limits |
| V7 Session Management | Short-lived access tokens, rotating refresh tokens with blacklist, revocation at sign-out and on password change; inactivity time-out planned (P11) |
| V8 Authorization | Server-side RBAC on every endpoint; object ownership on report generation |
| V9 Self-contained Tokens | Signed JWTs (HS256 with the server's secret); expiry enforced; claims re-checked server-side |
| V10 OAuth and OIDC | Not used (NITDA single sign-on could be added in Phase II if ITD requires) |
| V11 Cryptography | Standard libraries only (cryptography, Django, age); no custom algorithms |
| V12 Secure Communication | TLS everywhere externally; HSTS |
| V13 Configuration | Settings from the environment; `check --deploy` gate; hardened containers |
| V14 Data Protection | Minimisation, retention, erasure, encryption of secrets and backups (A-09, D-06) |
| V15 Secure Coding and Architecture | SBOM, dependency scanning, pinned versions; one integration service (the BeeSoft Social API) behind interfaces, with no provider library in Sentinel |
| V16 Security Logging and Error Handling | Audit trail with tamper evidence; generic errors; no secrets in logs |
| V17 WebRTC | Not applicable |

The independent VAPT (D-02) verifies these against the agreed level.

# Inputs needed from NITDA

- NITDA: decision on two-step sign-in for every role in production (P1).
- NITDA ITD: production VM, network controls, disk encryption, monitoring integration (P5, P6).
- NITDA DPO/Legal: decision on cross-border processing by providers (P7).
- NITDA Procurement and Legal: the NITDA–BeeSoft processor agreement for the BeeSoft Social API (P16).
- NITDA DPO: decision on production data in transit through BeeSoft's server in Finland, or a BeeSoft Social API
  instance in Nigeria (P16; D-06 R15).
- NITDA ITD: the outbound rule from the production VM to `social-api.beesoft.com.ng` (HTTPS) and, optionally, NITDA's
  egress range for the production client's address allowlist (§5.6).
- ITSA&G: software class for testing (A, B or C) and so the ASVS level.
