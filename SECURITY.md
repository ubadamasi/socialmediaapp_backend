# Security policy

## Reporting a vulnerability

Report a suspected vulnerability **privately to BeeSoft**. Never report it in a GitHub issue, pull request, discussion
or commit message: everyone with access to the repository can read those.

- Write to BeeSoft's Project Manager. The email address and telephone number are in section 7 of
  `compliance/docs/C-08-subcontractor-fourth-party-disclosure.md`, and in the document-control table ("Prepared by")
  of every document built from `compliance/docs/` (`bash compliance/build.sh`). If a running environment is being
  attacked, also telephone.
- If this repository's **Security** tab offers "Report a vulnerability" (GitHub's private vulnerability reporting),
  you may use that instead.

This applies to this repository (the back end, the deployment kit and the compliance tools), and equally to the web
console and the BeeSoft Social API, which live in separate repositories.

## What to include

- What is affected: the file, endpoint, setting or component, and the commit (`git rev-parse HEAD`) or release.
- Where you saw it: a local copy, staging or production.
- How to reproduce it, step by step, with made-up data.
- What an attacker could do with it, and what is needed first (an account, a role, network access).
- Whether anyone else knows of it, and how BeeSoft can reach you.

## What not to include or do

- **No secrets in a report**: no passwords, tokens, keys, session cookies or values from `.env` files. If you found a
  secret, say where it is (file and line, or the endpoint), not what it is.
- No personal data from the platform (posts, author handles, user accounts) beyond the minimum needed to show the
  problem; redact it where you can.
- Test on your own local copy. Do not test, scan or load-test BeeSoft's or NITDA's environments, and do not read or
  change other people's data, without written permission from BeeSoft and NITDA.

## What happens next

- BeeSoft acknowledges the report, assesses it and keeps you informed until it is resolved.
- If the report reveals a security or supply-chain incident affecting the solution (for example, the vulnerability has
  been exploited), BeeSoft notifies NITDA (the Desk Officer) **within 24 hours** of becoming aware of it
  (`compliance/docs/C-08-subcontractor-fourth-party-disclosure.md`, section 7; the incident procedure is in D-12).
  NITDA, as data controller, decides on any notification to the Nigeria Data Protection Commission.
- The fix goes through a normal pull request; until it is deployed, the pull request and the commit messages describe
  the problem only as far as the reviewers need.

The platform's security design (threat model, access control, two-step sign-in, audit trail, encryption, secrets) is
described in `compliance/docs/B-03-security-design-threat-model.md`.
