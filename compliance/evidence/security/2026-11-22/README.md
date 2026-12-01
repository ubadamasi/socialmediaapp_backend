# Security scans of the release candidate, 22 November 2026

Reported in C-03 Secure Development Evidence (all checks) and C-04 Software Bill of Materials Report (images).

| Folder | What it holds |
|---|---|
| `pre-patch/` | The first dependency scans, before Django, DRF and the console's packages were patched (C-03 section 5, items 1-3) |
| this folder | The scans of the patched release candidate: Bandit, Semgrep (backend and console), pip-audit, npm audit, Gitleaks over the shipped bundle, the first image scans (Grype over the SBOMs; `grype-first-pass-summary.md`) and the first DAST baseline (OWASP ZAP 2.16.1). `summary.md` summarises them |
| `after-base-image-refresh/` | The final runs, on the release candidate after the fixes. In order: the base images refreshed (C-02 CL-34) and the cross-origin headers added (CL-35); the database and backup images rebuilt without `gosu` (CL-36), then the DAST baseline with OWASP ZAP 2.17.0 (`zap-baseline.*`), the response headers (`headers.txt`); three signed-in API scans: the first (`zap-api-first.*`), whose findings were fixed (CL-37: malformed parameters answered with 400, not 500; keep-alive limits aligned) and checked through the front door (`malformed-parameters.txt`); the second (`zap-api-second.*`), which found NUL characters still reaching the database and write requests failing when gunicorn recycled a worker, both then fixed (CL-37, CL-38); and the final run (`zap-api.*`); the console walk-through with the Content-Security-Policy (`console-walk.txt`); last, the image scans of the final images (`grype-*.json`, over the SBOMs in `compliance/evidence/releases/2026-11-22-candidate/sbom/`). `base-image-comparison/`: Grype on the published Debian 12 and Debian 13 base images (B-03 P15). `summary.md` summarises the folder |

Every scan ran against a local production-mode stack built by the deploy kit, never against staging or production.
The API scan's access token is replaced by `[token]` in its reports. The SBOMs the image scans read are in
`compliance/evidence/releases/2026-11-22-candidate/sbom/` (the files of the final, refreshed images).
