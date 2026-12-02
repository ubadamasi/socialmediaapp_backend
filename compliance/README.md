# DSGF compliance pack

The Contractor's documents and evidence for NITDA's **DSGF Compliance and Close-out Checklist** (engagement
NITDA/ITD/DSGF-ENG/NSMTAP/2026, checklist v1.0 of 20 November 2026), kept next to the code they describe so they
change with it.

```
compliance/
  FACTS.md                 the verified facts every document must agree with (update it first)
  docs/<Ref>-<slug>.md     one Markdown source per document, with front matter (below)
  diagrams/<name>.dot      Graphviz sources; rendered to diagrams/out/<name>.png by the build
  templates/               Word template (reference.docx, generated), page-break and table-width filters
  tools/                   build.py (Markdown → Word → PDF), the tooling image, security-scan.sh, load-test.sh and
                           load/sentinel.js (k6), summarise_scans.py, sbom_summary.py, make_reference_docx.py
  evidence/                verification/, security/, ai-eval/, load/, screenshots/ by date; release SBOMs in
                           evidence/releases/<version>/sbom/ (not committed: delivered with the pack)
  research/                the checklist's text, reference facts with sources (references.md)
  notices/                 advance notices of changes to the Desk Officer (C-08 §6.1), such as N-01; built like
                           the documents (`--only N-01`), listed apart from them
  dist/                    built files (not committed): <engagement>_<Ref>_v<version>.docx and .pdf, INDEX.md
```

## Build

```bash
bash compliance/build.sh                      # every document → compliance/dist/ (Word and PDF)
bash compliance/build.sh --only B-03 A-09     # some
bash compliance/build.sh --no-pdf             # Word only
bash compliance/build.sh --copy-to <folder>   # also copy the files to a submission folder
bash compliance/tools/package_submission.sh  # submission 1 (Stages A-C + required evidence) as a folder and zip
```

It runs in a Docker image (pandoc, LibreOffice, Graphviz; `tools/Dockerfile`), so nothing is installed on the machine.
File names follow the checklist's rule (Section 1.1): `NITDA-ITD-DSGF-ENG-NSMTAP-2026_<Ref>_v<version>.docx` / `.pdf`.

## Writing a document

Front matter (YAML) at the top of `docs/<Ref>-<slug>.md`:

```yaml
---
ref: B-03                                   # the checklist item; the file name uses it
title: Security Design and Threat Model
item: Security design (threat model, RBAC, MFA, audit logs, encryption, secrets, secure SDLC)   # optional
version: "1.0"
date: 2026-11-22
status: Draft for Desk Officer review
classification: Restricted                  # optional; default "Internal: NITDA and Contractor"
history:                                    # optional; default "First issue"
  - {version: "1.0", date: 2026-11-22, change: First issue}
---
```

The build adds the title, a document-control table (engagement, item, version, date, status, classification,
prepared by, submitted to) and the version history, then a page break. Start the body at `#` level for sections.
Pandoc Markdown: pipe tables, lists, **bold**, `code`, footnotes, images (`![Caption](name.png){width=100%}` for a
diagram `diagrams/name.dot`), and `\newpage` on its own line for a page break. No raw HTML.

Rules (FACTS.md §13): British English; plain and exact; say what is implemented and verified (with evidence),
implemented, planned (owner, date) or a NITDA decision; never claim an approval not granted; production is NITDA's
infrastructure, staging is BeeSoft's, the BeeSoft Social API is BeeSoft's service; no secrets or server addresses; no
placeholders in `[square brackets]` except `[service fee]` in A-06, repeated at the end under "Inputs needed". A changed
document of issue 1.1 carries version 1.1 and the date 2026-12-02 and keeps its 1.0 history entry; an unchanged
document stays 1.0.

**Provider and model names.** The names of the providers behind the BeeSoft Social API (the terms listed in its
`ops/legacy-terms.txt`) and of their models appear only in FACTS.md, `research/`, `evidence/` (historical), C-01
(unchanged), `diagrams/data-flow.dot` and the five disclosure documents C-08, D-06, A-09, B-02 and B-05; model names
only in B-05, C-08 and D-06. Every other document, and this README, says "the BeeSoft Social API" and refers to a
provider by its C-08 ID (P1 to P4). Model aliases (`bsa-ai-1`) may appear anywhere. Check, from the back end's root:

```bash
grep -rliF -f ../../beesoft_social_api/ops/legacy-terms.txt compliance --exclude-dir=evidence --exclude-dir=research \
  --exclude-dir=dist    # lists only the files allowed above
```

## Evidence

| Evidence | Command | Where |
|---|---|---|
| Automated tests | `python manage.py test` | console output; summary in C-05 |
| AI evaluation (accuracy, fairness, quality, drift), through the BeeSoft Social API by model alias | `python manage.py evaluate_ai --repeat 2` (`--model <alias>` for a candidate) | `evidence/ai-eval/<date>_<alias>/` (e.g. `2026-12-02_bsa-ai-1`; the runs of 2026-11-22 are named after the model) |
| Security scans (SAST, dependencies, images, secrets, DAST) of three repositories: the back end, the web console and the BeeSoft Social API | `bash compliance/tools/security-scan.sh ...` | `evidence/security/<date>/`; for the BeeSoft Social API only counts (`social-api-counts.json` and a section of `summary.md`): its raw results stay in its own repository (`evidence/security/<date>/`), available on request |
| Load test (seed data first: `manage.py seed_load_data --yes` on a test stack) | `bash compliance/tools/load-test.sh ...` | `evidence/load/<date>_<users>vu/` |
| Audit chain | `python manage.py verify_audit_chain` (server: `bash deploy/dc.sh manage verify_audit_chain`) | console output; record the latest seal hash |
| SBOMs per release | every deploy (`deploy/deploy.sh`), or `bash deploy/dc.sh sbom` | `evidence/releases/<version>/sbom/` |
| Restore test | `bash deploy/dc.sh restore-test --key <file>` | server: `state/restore-tests.log` |
