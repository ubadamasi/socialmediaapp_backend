# Verification on a production-mode stack, 22 November 2026

Release candidate: backend and console working trees of 22 November 2026 (Django 6.0.10, DRF 3.17.2, Next.js 16.4.6),
deployed on a local Docker host with the project's own deploy kit (`deploy/lib.sh` functions), in the production
configuration: `project_sentinel.settings.production`, standalone front door (`SENTINEL_FRONT_DOOR=standalone`, TLS
`internal`), PostgreSQL 16, every container hardened as in production. Test data only.

## 1. Build and start

`build_and_start`: all images built; `migrate` applied every migration on PostgreSQL, including the audit guard
trigger (`audit.0002`), the audit seals and their guard (`audit.0004`, `audit.0005`), and `check --deploy` passed;
all seven services healthy (edge, gateway, web, api, worker, db, backup). `ensure_admin` created the administrator;
`wait_https` confirmed the console (`/login`) and the API (`/health/`) answer over HTTPS through the front door.

Response headers at the front door: `strict-transport-security: max-age=31536000; includeSubDomains`;
`content-security-policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';
img-src 'self' data: blob: https:; font-src 'self' data:; connect-src 'self'; worker-src 'self' blob:;
frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'`; `x-frame-options: DENY`;
`x-content-type-options: nosniff`; `referrer-policy: strict-origin-when-cross-origin`.

## 2. Sign-in, two-step sign-in and audit (through the front door): 17 of 17 passed

| # | Check | Result |
|---|---|---|
| 1 | Wrong password refused | PASS (HTTP 401) |
| 2 | Administrator must enrol two-step sign-in; no tokens yet | PASS (`mfa_setup_required`, `mfa_token` only) |
| 3 | Setup returns secret, otpauth URI and QR code | PASS |
| 4 | otpauth URI names the issuer NITDA-SMTAP | PASS |
| 5 | Wrong enrolment code refused | PASS (HTTP 400) |
| 6 | Enrolment confirmed: 10 recovery codes and tokens | PASS |
| 7 | Status shows two-step sign-in on and required | PASS |
| 8 | Next sign-in asks for a code; no tokens yet | PASS |
| 9 | Wrong code refused | PASS (HTTP 400) |
| 10 | Recovery code signs in | PASS |
| 11 | A used recovery code is refused | PASS (HTTP 400) |
| 12 | Audit trail readable by the administrator | PASS (12 events) |
| 13-16 | Audit has failed sign-in, enrolment success and failure, verification failure | PASS |
| 17 | Audit API refused without a token | PASS (HTTP 401) |

## 3. Audit trail integrity in PostgreSQL

| Attempt (as the database owner) | Result |
|---|---|
| `UPDATE audit_events SET action='tampered' ...` | ERROR: audit_events is append-only: UPDATE refused |
| `DELETE FROM audit_events WHERE ...` (row of today) | ERROR: audit_events rows are kept at least 12 months: DELETE of a row from 2026-11-22 ... refused |
| `TRUNCATE audit_events` | ERROR: audit_events cannot be truncated |
| `UPDATE / DELETE / TRUNCATE audit_seals` | ERROR: audit_seals is append-only: UPDATE / DELETE / TRUNCATE refused |
| `manage.py verify_audit_chain --seal` | 1 seal, 13 events verified; latest seal hash `4bf28fb7949d4266c8f7b213d9b8a9e61de1e3c27fc82045bb4cc0846b1093ff`; "Audit chain intact." |
| Superuser disables the trigger and rewrites a failed sign-in (HTTP 401) as a success, then `verify_audit_chain` | Exit status 1: "AUDIT CHAIN BROKEN: seal 1 (events 2026-11-22 20:25:15 to 2026-11-22 20:31:38): 13 event(s) now, 13 sealed, content different: events were changed, removed or inserted after sealing" |
| Original value restored, `verify_audit_chain` | "Audit chain intact." |
| Django-Q2 schedules | "Audit seal" every 10 minutes; "Audit retention purge" daily; "Collected data retention purge" daily |

## 4. Backups and restore

`SENTINEL_BACKUP_AGE_RECIPIENT` set to an age public key (private key kept outside the server):
`sentinel-backup now` wrote `sentinel-20261122T202614Z.dump.age`. `restore_test` with the private key: restored into a
scratch database in 1 s; row counts matched for admin_users (1), listening_sessions, social_posts, news_articles,
signals, alerts (0 each: no collected data) and audit_events (12); logged in `state/restore-tests.log`. Without the
key: refused ("is encrypted: give the age private key").

## 5. SBOMs

`generate_sboms`: CycloneDX JSON for all six images (sentinel-api, sentinel-web, sentinel-gateway, sentinel-backup,
sentinel-edge, sentinel-db) in 39 s; Syft 1.57.2 run without network or Docker socket.

## 6. Defects found by this verification and fixed

1. The audit guard migration failed on PostgreSQL (psycopg read the `%` in the trigger's message as a placeholder):
   fixed (`params=None`), regression test added.
2. The deploy kit's HTTPS check ignored a non-standard published port: fixed (`published_port`).
3. Sentiment results could attach to the wrong post when the model skipped one: fixed (pairing by post number), tests.
4. Hashtags in other scripts were accepted from the model: fixed (Latin-script words only), test.

## 7. Console with the Content-Security-Policy (headless Chrome over the DevTools protocol)

Control: a page with `script-src 'none'` produced one recorded violation, so violations are detected. Sign-in through
the console's own login form as an Analyst (no two-step sign-in required for that role), then each page opened in
turn (6 s each), collecting security messages and script exceptions:

| Page | CSP violations | Script errors |
|---|---|---|
| /login, /dashboard | 0 | WebGL context could not be created (the 3D scene; headless Chrome has no GPU: a test-browser artefact) |
| /sessions, /flows, /schedules, /signals, /alerts, /analytics, /reports, /deep-trace, /system, /audit | 0 | 0 |
| /account | 0 | 0 (one accessibility recommendation from Chrome: hidden username field on the password form) |

Next.js runtime present on every page (scripts ran). Signed-in navigation landed on /dashboard.

## 8. Rebuild after the image scans (C-02 CL-34, CL-35, CL-36), 22-23 November 2026

The same stack, rebuilt by the deploy kit (`build_and_start`) on the refreshed images, keeping its data volume:

| Check | Result |
|---|---|
| Versions in the running containers | Django 6.0.10, DRF 3.18.3, Python 3.13.18; Caddy v2.11.9 (gateway, edge); PostgreSQL 16.16; Node.js v22.23.5 with no npm in the console image |
| Services | All seven healthy after each rebuild; migrations applied by the release gate |
| Database container (CL-36) | `user=postgres read_only=true cap_drop=[ALL] cap_add=[]`, tmpfs `/tmp` and `/var/run/postgresql`; every process runs as `postgres`; effective capabilities `0000000000000000`; no `gosu` in the database or backup image |
| Data kept through the PostgreSQL minor upgrade and the user change | 200,000 posts and 5,576 audit events before and after; `verify_audit_chain`: 8 seals verified, chain intact |
| New database image on volumes it did not create | Separate test: a fresh volume (read-only root, no capabilities) initialised and served queries; a volume created by the official image's root start-up served its data unchanged |
| Encrypted backup and restore test | Backup `sentinel-20261122T234225Z.dump.age` written; `restore_test` with the private key restored it in 9 s; admin_users 3, listening_sessions 100, social_posts 200,000, news_articles 5,000, signals 300, alerts 290, audit_events 5,576: all equal to the live database |
| Response headers (CL-35) | `cross-origin-opener-policy: same-origin`, `cross-origin-resource-policy: same-origin`; Content-Security-Policy `img-src 'self' data: blob: https://api.dicebear.com` (`compliance/evidence/security/2026-11-22/after-base-image-refresh/headers.txt`) |
| SBOMs and image scans | Six SBOMs regenerated; Grype: 5 critical and 171 high matches remain (first pass: 85 and 609); C-04 section 5 |
| Fixes after the DAST API scans (CL-37, CL-38), rebuilt the same way | gunicorn in the running API: `max_requests 0`, `keepalive 75` (settings passed through compose); through the front door, `posts/?session_id=session_id`, `trending/?days=S4feV4lu3`, `posts/by-signal/signal_id/`, `alerts/?bucket_date=bucket_date` and `sessions/?status=%00` each answered 400 (`malformed-parameters.txt`); 179 automated tests passed |
| Final DAST API scan (ZAP 2.17.0) | No server error: 0 HTTP 5xx in the API's log, no 502 at the gateway, no worker restart; 118 rules passed; the one high alert (SQL injection, 4 instances) only on rate-limited sign-in endpoints whose answers turned to 429 during the run: false positive (C-03 section 4.6) |
| Console walk-through after the last rebuild | Sign-in through the form, then 13 pages including a Deep Trace profile: 0 Content-Security-Policy violations; only the 3D scene's WebGL message (no GPU in headless Chrome) and Chrome's accessibility hint on the password form |
