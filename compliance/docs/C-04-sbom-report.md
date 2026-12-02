---
ref: C-04
title: Software Bill of Materials Report
item: "Software Bill of Materials (SPDX or CycloneDX) for each release, with licence and vulnerability review"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
classification: "Internal: NITDA and Contractor"
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "SBOM of the API image of 2 December 2026, without the provider libraries (14 packages removed; sections 3 to 5); the BeeSoft Social API's image, counts only, for information (section 7); the full SBOM set follows at the integration release's deploy; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This report delivers the Software Bill of Materials of the release candidate of 22 November 2026 and reviews its
licences and known vulnerabilities (checklist C-04). Issue 1.1 adds the SBOM of the API image built on 2 December 2026
with the move of news, social data and AI analysis to the BeeSoft Social API (C-02 CL-42 to CL-50; implemented and
verified locally, not yet deployed): the API image no longer contains the providers' client libraries. The other five
images were not rebuilt for this issue (their build files, and the console's package lock, did not change with the
move), so their SBOMs of 22 November 2026 remain the latest; the full SBOM set of the integration release is produced
at its deploy (section 6). Every release gets an SBOM and an issue of this report; the final release's SBOM is D-09.

| Checklist element | Section |
|---|---|
| SBOM in SPDX or CycloneDX, for each release | 2, 3 |
| Licence review | 4 |
| Vulnerability review | 5 |
| Routing to ITSA&G for review and acceptance | 6 |
| The BeeSoft Social API's image (BeeSoft's service; for information) | 7 |

# 2. How the SBOMs are produced

The deploy kit writes the SBOMs on every release (`generate_sboms` in `deploy/lib.sh`, also `bash deploy/dc.sh sbom`):
each image of the release is saved to a file and catalogued by **Syft 1.57.2** in a container with no network and no
Docker socket, producing **CycloneDX 1.7 JSON**, one file per image. `deploy.sh` copies them back to
`compliance/evidence/releases/<version>/sbom/`. Grype 0.122.1 then matches every component against current
vulnerability data (section 5). Syft also lists every file in each image as a component of type "file"; the counts
below are packages.

The SBOM of the API image of 2 December 2026 was made with the same tool (Syft 1.57.2 over the saved image; CycloneDX
1.7 JSON), from the API image built on the development machine after the integration change (C-02 CL-42). Its Python
packages are exactly those of `constraints.txt` as refrozen from that image on 2 December 2026 (38), plus pip.

# 3. The SBOMs of this release

Files: `compliance/evidence/releases/2026-11-22-candidate/sbom/sentinel-{api,web,gateway,backup,edge,db}.cdx.json`,
with their SHA-256 checksums in the submission (`SHA256SUMS`). They describe the final images of the release candidate,
after the fixes of section 5 and the last fixes of the DAST scans (C-02 CL-34 to CL-39).

| Image | Base | Packages | By type (package URL) | Files also listed |
|---|---|---|---|---|
| api | Debian 12.15 | 158 | deb 97, pypi 53, other 7, generic 1 | 3338 |
| backup | Alpine 3.24.4 | 71 | apk 46, golang 23, generic 1, other 1 | 822 |
| db | Alpine 3.24.4 | 47 | apk 45, generic 1, other 1 | 818 |
| edge | Alpine 3.24.4 | 182 | golang 149, apk 32, other 1 | 222 |
| gateway | Alpine 3.24.4 | 182 | golang 149, apk 32, other 1 | 222 |
| web | Debian 12.15 | 164 | deb 88, npm 74, generic 1, other 1 | 3062 |

Table: Packages per image (804 in all; the layers images share are counted in each)

**API image of 2 December 2026.** File:
`compliance/evidence/releases/2026-12-02-candidate/sbom/sentinel-api.cdx.json`, with its SHA-256 checksum in the
submission (`SHA256SUMS`). It supersedes the API row above for this issue; the other five images keep their SBOMs of
22 November 2026.

| Image | Base | Packages | By type (package URL) | Files also listed |
|---|---|---|---|---|
| api (2 December 2026) | Debian 12.15 | 144 | deb 97, pypi 39, other 7, generic 1 | 3301 |

Table: Packages of the API image of 2 December 2026

What changed in the API image since 22 November 2026:

- **Python packages, 52 to 38** (`constraints.txt`; C-02 CL-42 and CL-50): removed, 14 packages: the client libraries
  of three providers (C-08 P1, P3 and P4) and the 11 packages that only they required. Updated: `certifi` 2026.10.23
  to 2026.11.20, `charset-normalizer` 3.5.2 to 3.5.3, `packaging` 26.3 to 26.4. None added. Sentinel now reaches the
  providers only through the BeeSoft Social API, over `httpx`, which was already in the image.
- **Debian packages, 97 as before**: the Debian security updates applied at the build updated PAM (four packages, to
  1.5.2-6+deb12u3), zlib (to 1:1.2.13.dfsg-1+deb12u1) and the zstd library (to 1.5.4+dfsg2-5+deb12u1).

The images of this report were built on an arm64 (Apple silicon) workstation. Production builds on NITDA's x86-64 VM
produce the x86-64 variants of the few platform-specific packages (for example the image library of `sharp`, which
Next.js uses), with the same versions; the final SBOM (D-09) is generated on the production VM itself.

# 4. Licence review

| Licence family | api | backup | db | edge | gateway | web | Total |
|---|---|---|---|---|---|---|---|
| Permissive | 73 | 30 | 25 | 20 | 20 | 91 | 259 |
| Weak copyleft (LGPL, MPL) | 5 | 1 | 1 | 4 | 4 | 5 | 20 |
| Strong copyleft (GPL) | 72 | 18 | 18 | 9 | 9 | 64 | 190 |
| Not declared | 8 | 22 | 3 | 149 | 149 | 4 | 335 |

Table: Components by licence family (a dual licence counts under its most permissive option)

The API image of 2 December 2026: permissive 59, weak copyleft 5, strong copyleft 72, not declared 8 (144 in all). The
14 packages removed were all under permissive licences and none was added, so the assessment below is unchanged.

Without a declared licence: the Go modules compiled into Caddy (148 in each of the gateway and edge images) and into
`age` (19 in the backup); the language runtimes and the database server, identified from their programs (Python
3.13.18, Node.js 22.23.5 and PostgreSQL 16.16, under the PSF, MIT and PostgreSQL licences); the console itself (the
platform's own code); one npm package whose metadata Syft could not read (`busboy`, MIT, inside Next.js); pip's
Windows launcher stubs; and the entries that describe each image's operating system.

Assessment:

- **The platform's own dependencies** (the Python packages of the API and the npm packages of the console) are under
  permissive licences (MIT, BSD, Apache-2.0, ISC and similar), with two weak-copyleft exceptions, both used
  unmodified: `certifi` (MPL-2.0; the bundle of trusted certificate authorities used by the HTTP clients) and the
  `libvips` binaries of `sharp` (LGPL-3.0-or-later; the image library that Next.js loads as a shared library for its
  image optimiser). Both licences allow this use without extending to the platform's code, provided the libraries are
  passed on unmodified with their licence notices, which the images do.
- **The GPL and LGPL components** are Debian and Alpine base-system packages (shell, core utilities, system libraries)
  inside the container images, used as unmodified separate programs or system libraries; the platform's own code does
  not modify them or link them in a way that would extend those licences to it, and their source is available from
  Debian and Alpine.
- **Components without a declared licence** in the SBOM are mostly the Go modules compiled into Caddy (the gateway and
  edge) and into `age` (the backup), whose licences Syft cannot read from a compiled program; they are open-source
  modules (Apache-2.0, BSD and MIT for the most part) listed by name and version in the SBOM files for ITSA&G's
  review.

No component's licence restricts NITDA's use of the platform. NITDA Legal should confirm this reading for the deposit
(D-08).

# 5. Vulnerability review

Grype 0.122.1 (vulnerability database of 22 November 2026) matched every component of the six SBOMs. The first pass,
on the release candidate as first built, found critical and high vulnerabilities for which fixes existed, mostly in
the Caddy binary's Go modules, in Alpine packages of the older Caddy and PostgreSQL images, in the npm tool bundled
with the Node.js image, and in `gosu`, a helper program of the official PostgreSQL image built with an old Go
release. They were removed by refreshing and pinning the base images, applying the distributions' security updates at
every build, removing npm from the console's runtime image and running the database without its root step, which
removed `gosu` (C-02 CL-34 and CL-36). The table gives both passes (first pass:
`compliance/evidence/security/2026-11-22/grype-*.json`; final: its folder `after-base-image-refresh/`).

| Image | First pass: critical / high | First pass: critical or high with a fix | Final: critical / high | Final: critical or high with a fix |
|---|---|---|---|---|
| api | 3 / 65 | 0 | 3 / 65 | 0 |
| web | 2 / 62 | 10 | 2 / 52 | 0 |
| gateway | 37 / 186 | 159 | 0 / 13 | 2 |
| edge | 37 / 186 | 159 | 0 / 13 | 2 |
| db | 3 / 51 | 44 | 0 / 10 | 0 |
| backup | 3 / 59 | 52 | 0 / 18 | 8 |
| **All six** | **85 / 609** | **424** | **5 / 171** | **12** |

Table: Critical and high matches per image, first pass and final

| Image | Critical | High | Medium | Low | Negligible | Unknown | With a fix (any severity) |
|---|---|---|---|---|---|---|---|
| api | 3 | 65 | 114 | 23 | 70 | 0 | 8 |
| web | 2 | 52 | 93 | 20 | 64 | 0 | 0 |
| gateway | 0 | 13 | 14 | 0 | 0 | 1 | 8 |
| edge | 0 | 13 | 14 | 0 | 0 | 1 | 8 |
| db | 0 | 10 | 7 | 0 | 0 | 0 | 0 |
| backup | 0 | 18 | 15 | 0 | 0 | 4 | 20 |
| **All six** | **5** | **171** | 257 | 43 | 134 | 6 | 44 |

Table: Final matches per image by severity (a component found in several places in an image counts once per place)

| Severity | Packages (type) | Version | Fixed in | Vulnerabilities | Images |
|---|---|---|---|---|---|
| Critical | libc-bin, libc6 (deb) | 2.36-9+deb12u14 | no fix yet | CVE-2026-5450 | api, web |
| Critical | libsqlite3-0 (deb) | 3.40.1-2+deb12u2 | no fix yet | CVE-2025-7458 | api |
| High | bsdutils (deb) | 1:2.38.1-5+deb12u3 | no fix yet | CVE-2026-53613, CVE-2026-53615, CVE-2026-78410 | api, web |
| High | gcc-12-base, libgcc-s1, libstdc++6 (deb) | 12.2.0-14+deb12u1 | no fix yet | CVE-2026-102010, CVE-2026-95619 | api, web |
| High | github.com/go-jose/go-jose/v3 (go-module) | v3.0.5 | no fix yet | GHSA-mgcc-cww5-fp2q | edge, gateway |
| High | github.com/klauspost/compress (go-module) | v1.20.1 | 1.20.2 | GO-2026-6865 | edge, gateway |
| High | golang.org/x/crypto (go-module) | v0.55.0 | 0.56.0 | GO-2026-6354, GO-2026-6355 | backup |
| High | golang.org/x/net (go-module) | v0.60.0 | 0.62.0 | GO-2026-6860 | edge, gateway |
| High | gzip (deb) | 1.12-1 | no fix yet | CVE-2026-41992 | api, web |
| High | libacl1 (deb) | 2.3.1-3 | no fix yet | CVE-2026-54369, CVE-2026-54370 | api, web |
| High | libblkid1, libmount1, libsmartcols1, libuuid1, mount, util-linux, util-linux-extra (deb) | 2.38.1-5+deb12u3 | no fix yet | CVE-2026-53613, CVE-2026-53615, CVE-2026-78410 | api, web |
| High | libc-bin, libc6 (deb) | 2.36-9+deb12u14 | no fix yet | CVE-2026-19499, CVE-2026-5435, CVE-2026-5928 and 1 more | api, web |
| High | libcrypto3, libssl3 (apk) | 3.5.9-r1 | no fix yet | CVE-2026-107493, CVE-2026-107494, CVE-2026-121482 and 2 more | backup, db, edge, gateway |
| High | libncursesw6 (deb) | 6.4-4 | no fix yet | CVE-2025-69720 | api |
| High | libpam-modules, libpam-modules-bin, libpam-runtime, libpam0g (deb) | 1.5.2-6+deb12u2 | no fix yet | CVE-2025-6020 | api, web |
| High | libsqlite3-0 (deb) | 3.40.1-2+deb12u2 | no fix yet | CVE-2026-11824, CVE-2026-119373, CVE-2026-119374 and 1 more | api |
| High | libssl3, openssl (deb) | 3.0.22-1~deb12u2 | no fix yet | CVE-2026-107493, CVE-2026-107496, CVE-2026-121482 and 1 more | api |
| High | libtasn1-6 (deb) | 4.19.0-2+deb12u1 | no fix yet | CVE-2025-13151 | api, web |
| High | libtinfo6, ncurses-base, ncurses-bin (deb) | 6.4-4 | no fix yet | CVE-2025-69720 | api, web |
| High | perl-base (deb) | 5.36.0-7+deb12u4 | no fix yet | CVE-2026-82560, CVE-2026-9538 | api, web |
| High | zlib1g (deb) | 1:1.2.13.dfsg-1 | no fix yet | CVE-2026-85091 | api, web |

Table: Critical and high findings remaining in the final images

**API image of 2 December 2026** (Grype 0.122.1, vulnerability database of 1 December 2026, over the image of section
3; `compliance/evidence/security/2026-12-02/grype-sentinel-api.json`):

| Image | Critical | High | Medium | Low | Negligible | Unknown | With a fix (any severity) |
|---|---|---|---|---|---|---|---|
| api (2 December 2026) | 3 | 58 | 114 | 21 | 74 | 3 | 9 |

Table: Matches in the API image of 2 December 2026 by severity

264 of the 273 matches are in Debian 12 packages and 9 in the Python 3.13.18 interpreter. No critical or high match
has a fix; the critical ones are those of the table above (CVE-2026-5450 in the C library, CVE-2025-7458 in SQLite),
which Debian marks "won't fix". Seven high matches of 22 November are gone and none is new: PAM (CVE-2025-6020, four
packages) and zlib (CVE-2026-85091) were fixed by the Debian updates applied at the build, and CVE-2026-121482 is no
longer matched for the same OpenSSL version (3.0.22-1~deb12u2). The 9 matches with a fix are the Python interpreter's
(6 medium, 2 low, 1 negligible). The Python packages removed from the image carried no match. The assessment below
applies to this image unchanged.

Assessment of what remains:

- **Debian 12 packages in the API and console images** (the 5 critical and 117 of the high findings): Debian has
  published no fix for Debian 12. It marks the five critical ones and 44 of the 117 high ones "won't fix" (issues it
  does not patch in a stable release); the others are not fixed yet.
  - The critical ones are not reachable through the platform: CVE-2026-5450 needs a program that calls the C
    library's `scanf` with a `%mc` format wider than 1,024 characters, which neither Python, Node.js nor the
    platform's code does with outside input; CVE-2025-7458 needs the ability to run arbitrary SQL in SQLite, while
    production keeps everything in PostgreSQL and SQLite is present only as part of Python.
  - Most of the high ones are in programs and libraries the running services do not use: util-linux, PAM, ncurses,
    Perl, gzip, ACL and SQLite (the platform's code runs no external commands, nobody logs in inside the containers,
    and the data is in PostgreSQL).
  - The rest are in libraries the services do load: OpenSSL 3.0 and (on 22 November) zlib in the API image, used by
    its outgoing HTTPS connections, since CL-42 only to the BeeSoft Social API and the email API (whose certificates
    are verified), and the GCC runtime used by Python and Node.js. These are the ones to watch: each is fixed in the
    first build after Debian publishes a fix.
  - In place: the processes run as unprivileged users without capabilities, on read-only file systems; the platform
    accepts no file uploads; the distribution's updates are applied at every build. Planned: smaller runtime images
    (B-03 P15).
- **Alpine's OpenSSL 3.5 packages** (`libssl3`, `libcrypto3` 3.5.9-r1; 5 high, in the gateway, edge, database and
  backup images): no fixed Alpine package yet. Nothing exposes them to outside input: Caddy implements TLS in Go
  without OpenSSL, and PostgreSQL's TLS is off on the internal network (`ssl = off`).
- **Go modules compiled into Caddy 2.11.9** (gateway and edge; 3 high): `klauspost/compress` (a crash on crafted
  compressed frames; fixed in 1.20.2) and `golang.org/x/net` (slow processing of crafted HTML; fixed in 0.62.0) have
  fixed module releases that no Caddy release ships yet; `go-jose` v3 (slow parsing of crafted RSA keys in JSON Web
  Keys) has no fix; it belongs to Caddy's certificate-management code, which in this configuration parses no keys sent
  by clients (no ACME server or similar endpoint is enabled). The worst case of each is a denial of service of the
  gateway or the edge (a crash, which Docker restarts, or a slowdown, within the container's CPU cap); no data is
  exposed. They are removed by moving the Caddy pin to the first release that ships the fixes (monthly check,
  D-12).
- **`golang.org/x/crypto` in `age`** (backup; 2 advisories, counted 8 times for its 4 programs): fixed in 0.56.0, not
  yet in Alpine's `age` 1.3.2 package. Both concern SSH connections, which the backup never opens: `age` only reads
  keys and encrypts files. Not reachable; removed when Alpine rebuilds `age`.
- **Lower-severity findings with a fix**: the Python interpreter 3.13.18 (8; 9 in the API image of 2 December 2026;
  medium at most, listed as fixed only in later Python versions; Python 3.13 receives security fixes until October
  2029) and medium findings in the Go runtime and modules of Caddy and `age`, which follow the Caddy and Alpine
  releases as above.

The remaining findings are listed for ITSA&G's acceptance with this release, as B-03 section 6 provides for a finding
with no fix available, and are checked again at every release and every monthly scan (D-12): each is fixed in the first
release after its fix appears.

# 6. Review and acceptance

BeeSoft submits the SBOM files with this report to the Desk Officer for ITSA&G's review. Each release thereafter adds
its SBOMs and a new issue of this report; the annual refresh follows E-05. The full SBOM set of the integration
release (all six images, with the Grype report of each) is produced by the deploy kit at that release's deploy, which
has not yet taken place, and is reported in the next issue.

# 7. The BeeSoft Social API's image (for information)

The BeeSoft Social API is BeeSoft's own service, operated by BeeSoft (C-08 P0); its image is not one of the platform's
images. For information, the counts from the scans of 2 December 2026 of its image, built locally on the development
machine (`compliance/evidence/security/2026-12-02/social-api-counts.json`; C-03 section 4.8):

| Item | Count |
|---|---|
| Packages in its SBOM (CycloneDX, Syft) | 141 |
| Grype matches | 273: critical 3, high 58, medium 114, low 21, negligible 74, unknown 3 |
| pip-audit | No known vulnerability in the 35 packages of its image's lock |

Table: The BeeSoft Social API's image, 2 December 2026 (counts only)

The image is built on the same Python 3.13 base image on Debian 12 as Sentinel's API image. Its SBOM and the scan
results stay in the service's repository, available from BeeSoft on request.

# Inputs needed from NITDA

- ITSA&G: review and acceptance of the SBOM and its vulnerability assessment.
- NITDA Legal: confirmation of the licence reading in section 4.
