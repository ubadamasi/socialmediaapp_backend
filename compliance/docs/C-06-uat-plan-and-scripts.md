---
ref: C-06
title: User Acceptance Test Plan and Scripts
item: "User acceptance testing: plan, scripts, execution in the target environment, signed UAT report"
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "UAT environment and entry criteria with the BeeSoft Social API client key in place of provider accounts; enrichment also refused by the service (not granted to the client key); AI model by alias bsa-ai-1; transit through Finland in the DPO's test-data decision; expected texts updated (news attribution \"News: BeeSoft Social API\" in UAT-08, system status in UAT-35, no scraping request in UAT-17 and UAT-28, no copy in the service in UAT-39); news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This document is the plan and the scripts for user acceptance testing (UAT) of the NITDA Social Media Trends
Analytics Platform (NITDA-SMTAP; code name Project Sentinel), and the template of the UAT report. It says what NITDA's
business users test, where, with what data, who does what, when UAT may start and end, how defects are handled, and
how the result is signed. The signed acceptance is recorded on the UAT Sign-off Form (D-04).

UAT is acceptance by NITDA's users, by role, of the web console's functions against the acceptance criteria of the
Product Requirements Document (A-04). It does not replace the functional, integration and AI tests (C-05), the
security audit (C-03), the load test (D-03) or the independent VAPT (D-02).

The scripts describe the console as it is in the release candidate of 22 November 2026, with the changes of issue 1.1
(2 December 2026): news, social data and AI analysis come through the BeeSoft Social API, BeeSoft's integration
service (C-02 CL-42 to CL-50), and the dashboard's news attribution reads "News: BeeSoft Social API" (CL-47). These
changes are implemented and verified locally (C-05 section 9), not yet deployed. Where a page does not yet
behave as required, the script states the required behaviour and names the open defect (section 8); BeeSoft fixes
those defects before UAT. The Deep Trace preview (KD-01) is the exception: it is kept as it is until BeeSoft and the
Product Owner decide otherwise (C-01, decision 4), and UAT-28 tests it as it is.

| Element of checklist item C-06 | Where |
|:---|:---|
| UAT plan | Sections 2 to 8 |
| UAT scripts | Section 9 (40 scripts) |
| Execution in the target environment | Section 2.2 (environment); section 4 (entry criteria); section 7 (schedule) |
| Signed UAT report | Section 10 (report template); D-04 (sign-off form) |
| Contractor prepares the environment and scripts | Sections 2.2 to 2.5, 3 and 9 |
| Contractor supports users and fixes defects | Sections 3 and 6 |
| Desk Officer arranges the business users and obtains the Product Owner's signature | Sections 3 and 7; section 10.8; D-04 |

Table: Checklist item C-06 and where this document answers it

# 2. Approach

## 2.1 What is tested

Every page of the web console, by role, and the two server commands an administrator relies on for data-subject
requests and retention. The 40 scripts in section 9 are grouped as follows.

| Group | Scripts | Pages or functions |
|:---|:---|:----------|
| A. Access and account | UAT-01 to UAT-07 | Sign-in, two-step sign-in, recovery codes, lock-out, Account & security |
| B. Dashboard | UAT-08 | Dashboard |
| C. Flows and sessions | UAT-09 to UAT-12 | Flows, flow progress, Sessions, session page |
| D. Schedules | UAT-13, UAT-14 | Schedules, schedule page |
| E. Signals | UAT-15 to UAT-17 | Signals, signal page |
| F. Alerts and watchlists | UAT-18 to UAT-23 | Alert queue, alert page, alert emails, Watchlists |
| G. Analytics and reports | UAT-24 to UAT-27 | Analytics, Reports |
| H. Deep Trace | UAT-28 | Deep Trace (preview) |
| I. Administration | UAT-29 to UAT-35 | Users, roles, two-step resets, Audit Log, System |
| J. Permission checks | UAT-36 to UAT-38 | What each role can and cannot do |
| K. Data protection operations | UAT-39, UAT-40 | Erasure and suppression of an author; retention |

Table: Script groups

## 2.2 Environment

**Target environment.** A production-like environment on NITDA's infrastructure in Nigeria, built with the same
deployment kit, container images and production settings module as production: Sentinel's own front door, TLS as ITD
chooses, PostgreSQL 16. News, social data and AI analysis come through the BeeSoft Social API, with a client key that
BeeSoft issues (C-08, P0); NITDA holds no provider account (C-02 CL-44). The environment needs outbound HTTPS to
`social-api.beesoft.com.ng` (ITD). It may be a separate VM or, if ITD agrees, the production VM before go-live; in
that case the UAT accounts and data are removed before go-live and the removal is recorded (C-01, decision 2).

Settings during UAT:

- Enrichment switched off (`ENRICHMENT_ENABLED` off, the default). The BeeSoft Social API also refuses enrichment: it
  is not granted to the client key.
- Retention period as set by the DPO, or 0 (keep) until then.
- AI model alias `bsa-ai-1`, the client key's default in the BeeSoft Social API (no `SENTINEL_AI_*` setting), unless
  NITDA decides otherwise (C-02, CL-09 and CL-46).
- Alert emails sent to a UAT mailbox, with NITDA's email account.
- Two-step sign-in required for the Administrator role (the default).

**Staging** (BeeSoft's server, https://sentinel.beesoft.com.ng) is used only for a dry run of the scripts and for
the testers' briefing. Results on staging do not count towards acceptance.

## 2.3 Release under test

The release is identified by its deployment bundle (back-end and console commits, recorded by the deployment kit) and
its SBOMs. Both are written in the UAT report and on D-04. During a cycle the environment changes only to deploy
defect fixes, through the deployment kit, as a new recorded release, at times agreed at the daily triage.

## 2.4 Test data

- **If the DPO allows collection on NITDA's infrastructure before the DPIA is approved** (C-01, decision 3): flows
  collect live public posts for agreed test keywords and news categories that concern public topics, not individuals.
  The collection passes through the BeeSoft Social API on BeeSoft's server at Hetzner, Helsinki, Finland (in transit;
  the service stores nothing; C-08, D-06), so the DPO's decision also covers that transit.
- **Otherwise:** BeeSoft loads synthetic data with the `seed_load_data` command (every record is marked "loadtest" and
  none is about a real person). Scripts that need live collection are run as far as the data allows, and the gaps are
  recorded as deviations in the UAT report.
- **Erasure test (UAT-39):** a test author agreed with the DPO: a synthetic "loadtest" author, or an author in the UAT
  data.
- **Alert tests:** a watchlist keyword expected in the test collection, with a base severity that reaches the
  email threshold (40 or more).
- No production data is used. If the environment becomes production, UAT data is removed before go-live.

## 2.5 Accounts and equipment

- One personal UAT account per tester, in the role being tested: Viewer, Analyst, Operator and Administrator. At least
  two Administrator accounts, for the reset tests. No shared accounts.
- Administrators, and any tester who tests optional two-step sign-in, need a phone with an authenticator app (for
  example Google Authenticator or Microsoft Authenticator) and its clock set automatically.
- A desktop or laptop browser.
- For the steps marked "(server operator)", a server operator (BeeSoft DevOps Engineer, with ITD) with shell access
  to the UAT server.

# 3. Roles and responsibilities

| Role | Who | Responsibilities in UAT |
|:---|:---|:----------|
| Product Owner | Engr. Usman Badamasi, Head, Digital Solutions Management, ITD | Owns UAT; approves this plan and the scripts; decides disputed severities and the acceptance of open defects; signs the UAT report and D-04 |
| Desk Officer | Dr. Adamu Sani, ITD | Arranges the business users; receives the UAT report and defect log; witnesses the sign-off; files D-04 |
| Business users (testers) | — | Run the scripts for their role; record results and defects; sign each script |
| NITDA DPO | — | Decides the test data; witnesses UAT-39 and UAT-40 |
| ITD infrastructure | — | Provides the UAT environment, server access, the UAT mailbox; attends UAT-35, UAT-39 and UAT-40 |
| ITSA&G | ITSA&G Division, ITD | May observe; receives the UAT report with the Phase 3 Clearance pack |
| BeeSoft UAT coordinator | QA and Test Engineer | Prepares the environment, accounts and data with ITD; briefs the testers; keeps the defect log; runs the daily triage; writes the UAT report |
| BeeSoft developers | — | Fix defects; deploy fixes through the deployment kit |
| BeeSoft server operator | DevOps Engineer | Runs the server commands in UAT-09, UAT-17, UAT-28, UAT-32, UAT-34, UAT-35, UAT-39 and UAT-40; reads logs where a script needs it |
| BeeSoft trainer | Technical Writer and Trainer | Gives the UAT briefing from the training material (C-07, section 7) |

Table: UAT roles

# 4. Entry criteria

UAT starts when the Product Owner confirms that all of these are met:

1. The test report (C-05) is submitted and every critical defect is closed (checklist C-05).
2. The open defects of C-01 section 5 (section 8 below) are closed, or accepted by the Product Owner for UAT with a
   workaround. KD-03 and KD-04 must be closed. For the Deep Trace preview (KD-01), the decision of BeeSoft and the
   Product Owner (C-01, decision 4) is recorded.
3. The UAT environment runs the release under test on NITDA's infrastructure: every service healthy, HTTPS working at
   the UAT address, the release and its SBOMs recorded.
4. The BeeSoft Social API client key is configured, the environment reaches `social-api.beesoft.com.ng` over HTTPS,
   the system status reports the BeeSoft Social API "healthy", and a test flow completes (BeeSoft smoke test).
5. The DPO's decision on UAT data (including the transit through Finland, section 2.4) is recorded and the test
   keywords are agreed.
6. UAT accounts exist, administrators have enrolled in two-step sign-in, and the testers have had the UAT briefing.
7. The Product Owner has approved the scripts, and each script is traced to A-04.
8. The defect log is ready and the daily triage time is agreed.

# 5. Exit criteria

UAT ends when:

1. Every script has been run, or recorded as not runnable with the reason and the Product Owner's agreement.
2. No Severity 1 defect is open.
3. No Severity 2 defect is open, unless the Product Owner accepts it in writing with a workaround and a fix date
   before go-live.
4. Every Severity 3 defect is recorded with a fix plan; these may remain open.
5. Every fixed defect has been re-tested and passed, and the scripts it affects have been run again.
6. The UAT report is complete and signed (section 10), and D-04 is signed.

UAT is suspended when a Severity 1 defect blocks a group of scripts, when the environment is unavailable for longer
than the period agreed at the UAT briefing, or when the wrong release is found deployed. It resumes once the cause is
fixed, and the affected scripts are run again.

# 6. Defect management

## 6.1 Severity

Severities follow the support priorities proposed in A-08 and D-12 (P1 4 hours, P2 24 hours, P3 5 working days).

| Severity | Meaning | Examples | Fix during UAT | Exit rule |
|:---|:----------|:----------|:---|:---|
| 1, Critical (P1) | A core function fails with no workaround; a security or data-protection control fails; data lost or shown to a role that must not see it | Nobody can sign in; a Viewer can start a flow; an audit event is missing; author profiles collected while enrichment is off | Response within 4 hours; fix or workaround within 1 working day (proposed) | Must be closed |
| 2, Major (P2) | A function fails or gives wrong results, and a workaround exists | A report shows wrong totals; a schedule does not fire; an alert email is not sent | Response within 24 hours; fix within 3 working days (proposed) | Closed, or accepted by the Product Owner with a workaround and a date |
| 3, Minor (P3) | Text, layout or small usability issue; the function works | Wrong wording; a misaligned label | Response within 5 working days; fix by plan | May remain open with a plan |
| Change request | Not a defect: a new or changed requirement | A new report column | Logged by the Product Owner for the backlog and, if it is a change, in C-02 | Not counted |

Table: Defect severity

## 6.2 Defect log

Each defect records: ID; script and step; date and time; tester; release; proposed and agreed severity; what was
done, what was expected and what happened; steps to reproduce; screenshot; status (new, accepted, in fix, ready for
re-test, closed, rejected, deferred); the release with the fix; re-test date and result.

## 6.3 Triage and fixes

A triage meeting is held each UAT day at the agreed time with the Product Owner or a delegate and the BeeSoft
coordinator. It agrees severities and the order of fixes; the Product Owner decides disputes. Fixes reach the UAT
environment only through the deployment kit, as a new recorded release. A finding that is a security or personal-data
incident is also handled under the incident procedure of D-12 (NITDA told within 24 hours).

# 7. Schedule

A-02 plans the UAT environment on NITDA's infrastructure in Month 4 and UAT in Month 5, signed by the end of Month 5
(milestone M7).

| Activity | Who |
|:----------|:---|
| Dry run of the scripts on staging | BeeSoft |
| UAT environment ready on NITDA's infrastructure; smoke test | ITD; BeeSoft |
| Accounts, data, testers' briefing | BeeSoft; testers |
| UAT cycle 1: all scripts | Testers; BeeSoft |
| Fix window | BeeSoft |
| UAT cycle 2: re-tests and regression | Testers |
| UAT report; sign-off (D-04) | BeeSoft; Product Owner; Desk Officer |

Table: UAT schedule

# 8. Open defects that affect the scripts

The expected results in section 9 state the required behaviour. On 2 December 2026 the following open defects (C-01,
section 5) make some steps fail. They are to be fixed before UAT (section 4, criterion 2), except KD-01, on which
BeeSoft and the Product Owner decide; UAT-28 tests the Deep Trace preview as it is. KD-02, KD-07, KD-08 and KD-10 were
fixed on 22 November 2026 (C-01, section 4.3): the scripts that cover them (UAT-01, UAT-12, UAT-17, UAT-29 and
UAT-36) expect the fixed behaviour.

| Defect | Summary | Scripts affected |
|:---|:----------|:---|
| KD-01 | Deep Trace preview kept as it is: no preview label; sample entries name real public figures with illustrative "threat levels"; its controls seem to act but store nothing | UAT-28 |
| KD-03 | System page shows fixed sample values to every role | UAT-35, UAT-36 |
| KD-04 | Dashboard sentiment, trend and platform figures are fixed or estimated | UAT-08 |
| KD-05 | "Stop Flow" does not stop the flow on the server | UAT-11 |
| KD-06 | Top-bar time-range selector changes nothing | UAT-08 |
| KD-09 | Duplicate alert emails possible | UAT-21 |
| KD-11 | Empty Signals page points to the dashboard to start flows | UAT-15 |
| KD-12 | Errors from "Enrich Signal" (among them its refusal while enrichment is off) and report downloads are not shown | UAT-17, UAT-27, UAT-36 |
| KD-13 | Lists show only the first 20 items; only the Audit Log pages | UAT-12, and any list with more than 20 items |
| KD-14 | The Signals platform filter has no effect | UAT-15 |
| KD-15 | The signals' "Engagement" figure is the relevance score multiplied by 100 twice | UAT-15 |
| KD-16 | The alerts filter "Past 7 days" returns one day | UAT-18 |

Table: Open defects and the scripts they affect

\newpage

# 9. Scripts

## 9.1 How to use the scripts

- Run the steps in order. Labels in quotation marks are the console's own words. Times are UTC.
- Mark each step P (pass) or F (fail). A step fails if anything differs from the expected result; record a defect
  and its ID in the step's row.
- A script passes only if every step passes. Sign the result table at the end of each script.
- Steps for the server operator are marked "(server operator)".
- Test values used in the scripts, such as the test keyword, are agreed at the UAT briefing.
- The A-04 user-story references for each script are added when A-04 is baselined.

## 9.2 Group A: access and account

### UAT-01 Sign in and sign out with a password

- Role: Viewer, Analyst and Operator (run once for each role).
- Preconditions: a UAT account for the role, without two-step sign-in; a browser with no open session.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open the UAT address | The browser shows a valid HTTPS certificate. The sign-in page shows the NITDA logo, "SOCIAL MEDIA TRENDS ANALYTICS PLATFORM (NITDA-SMTAP)", the card "Secure Access" and the notice "Authorised users only. Activity on this system is logged and monitored." | |
| 2 | Open the same address with http:// instead of https:// | The browser is sent to the https:// address | |
| 3 | Enter the account's email and a wrong password; select "Access Command Center" | An error message ("No active account found with the given credentials"); the console does not open | |
| 4 | Enter the correct password; select "Access Command Center" | "Sentinel Dashboard" opens. The top bar shows the tester's name and role | |
| 5 | Open the profile menu (name, top right); select "Logout" | The sign-in page opens. The session is ended on the server as well, so it cannot be renewed (step 7) | |
| 6 | Press the browser's Back button | The console does not reopen; the sign-in page shows | |
| 7 | (Administrator, after the test) Audit Log, "User email" = the tester's email | `auth.login` events: one "failure", one "success"; an `auth.logout` event, "success" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-02 Administrator's first sign-in: two-step enrolment

- Role: Administrator.
- Preconditions: a new Administrator account without two-step sign-in; an authenticator app on the tester's phone.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Sign in with email and password | Card "Set up two-step sign-in": "Your role requires a code from an authenticator app each time you sign in." Three numbered instructions, a QR code, the key in groups of four characters with a copy button, and a field "6-digit code from the app" | |
| 2 | Scan the QR code with the app | The app adds an account named NITDA-SMTAP showing a 6-digit code that changes every 30 seconds | |
| 3 | Enter a wrong 6-digit code; select "Confirm and continue" | "That code is not valid. Check that your phone's clock is set automatically, then try again." | |
| 4 | Enter the code the app shows; select "Confirm and continue" | Card "Save your recovery codes" with ten codes in the form XXXXX-XXXXX and buttons "Copy" and "Download". "Continue to the command center" is disabled | |
| 5 | Select "Download" | A file `nitda-smtap-recovery-codes.txt` with the ten codes is saved (keep it for UAT-04) | |
| 6 | Tick "I have saved these codes somewhere safe."; select "Continue to the command center" | The dashboard opens. The sidebar shows "Users" and "Audit Log" | |
| 7 | Profile menu, "Account & security" | "Two-step sign-in" shows "On", "Your role requires a code from an authenticator app at every sign-in." and "10 of 10 recovery codes left." There is no "Turn off" button | |
| 8 | Audit Log, filter by the tester's email | `auth.password`, `auth.mfa.setup_started`, `auth.mfa.enrol` (one failure, one success) and `auth.login` (success) | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-03 Administrator's sign-in with an authenticator code

- Role: Administrator enrolled in UAT-02.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Sign in with email and password | Card "Two-step verification": "Enter the 6-digit code from your authenticator app." | |
| 2 | Enter a wrong code; select "Verify" | "That code is not valid. Check that your phone's clock is set automatically, then try again." The card stays | |
| 3 | Enter the current code; select "Verify" | The dashboard opens | |
| 4 | Log out; sign in with the password; on the code card select "Back" | The password form shows again | |
| 5 | Sign in with the password; wait six minutes; enter a current code; select "Verify" | The password form returns with "That sign-in step expired. Please enter your password again." | |
| 6 | Sign in with the password and a current code | The dashboard opens | |
| 7 | Audit Log, filter by the tester's email | `auth.mfa.verify` events with outcome "failure" and "success" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-04 Sign in with a recovery code

- Role: Administrator, with the codes saved in UAT-02.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Sign in with the password; on the code card select "Use a recovery code instead" | The text changes to "Enter one of the recovery codes you saved when you set up two-step sign-in."; the field shows XXXXX-XXXXX | |
| 2 | Enter one recovery code; select "Verify" | The dashboard opens | |
| 3 | Log out; sign in again using the same recovery code | Refused with an error message; the console does not open | |
| 4 | Enter a different recovery code | The dashboard opens | |
| 5 | "Account & security" | "8 of 10 recovery codes left." | |
| 6 | Log out; sign in; select "Use a recovery code instead", then "Use the authenticator app instead" | The 6-digit code field returns | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-05 Lock-out after five wrong codes

- Role: Administrator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Sign in with the password; enter five wrong codes in a row | After the fifth: "Too many wrong codes. Wait 15 minutes, then try again." | |
| 2 | Enter the current, correct code | Still refused with the same message | |
| 3 | After 15 minutes, sign in with the password and the current code | The dashboard opens | |
| 4 | Audit Log, filter by the tester's email and action `auth.mfa.verify` | The failures are recorded, including the refusals during the lock-out | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-06 Change password

- Role: any (run as Analyst).
- Preconditions: the tester is signed in on two browsers, A and B (or a browser and a private window).

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | In A: profile menu, "Account & security" | Page "Account & security", "Your profile, password and two-step sign-in." The "Profile" card shows Name, Email and Role | |
| 2 | "Password" card: enter the current password and two different new passwords; select "Change password" | "The new passwords do not match." | |
| 3 | Enter a wrong current password and matching new passwords | "Current password is incorrect." | |
| 4 | Enter the current password and a new password of 11 characters, twice | Refused: the password must contain at least 12 characters | |
| 5 | Enter a new password of 12 characters or more, not a common password and not like the name or email | "Password changed." | |
| 6 | Keep using the console in B, and in A | At the next session renewal, at the latest one hour after the change, each browser is sent to the sign-in page ("Your session has expired. Please log in again.") | |
| 7 | Sign in with the old password, then with the new one | The old password is refused; the new one works | |
| 8 | (Administrator) Audit Log, filter by the tester's email | `user.change_password` with outcome "success" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-07 Optional two-step sign-in for other roles

- Role: Analyst without two-step sign-in; an authenticator app on the tester's phone.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | "Account & security", "Two-step sign-in" card | Status "Off"; "Add a code from an authenticator app to every sign-in."; button "Set up" | |
| 2 | "Set up"; scan the QR code; enter the app's code; "Turn on" | "Your new recovery codes (shown once):" with ten codes, "Copy" and "Download"; after "I have saved them", status "On" and "10 of 10 recovery codes left." | |
| 3 | Log out and sign in | A code is asked for after the password; the current code opens the dashboard | |
| 4 | "Replace recovery codes"; enter the current code; "Replace codes" | Ten new codes, shown once. At the next sign-in an old code is refused and a new one works | |
| 5 | "Turn off"; enter the password and the current code; "Turn off" | Status "Off". The next sign-in asks for no code | |
| 6 | (Administrator) Audit Log, filter by the tester's email | `auth.mfa.enrol`, `auth.mfa.recovery_codes` and `auth.mfa.disable`, each "success" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.3 Group B: dashboard

### UAT-08 Dashboard

- Role: Analyst.
- Preconditions: at least one completed flow with posts and signals in the last seven days.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Dashboard" | "Sentinel Dashboard", "Real-time intelligence monitoring and analysis". Cards "Active Sessions", "Signals Detected", "Dominant Sentiment" (with a breakdown) and "Platform Coverage" | |
| 2 | Compare "Signals Detected" with "Total Signals" on the Signals page | The same number | |
| 3 | Compare "Dominant Sentiment" and its breakdown with "Overall Sentiment Distribution" on the Analytics page | They agree with the measured data (KD-04) | |
| 4 | Look at "Platform Coverage" | The counted split of posts between X and Instagram (KD-04) | |
| 5 | In the signal field, select a signal | That signal's page opens | |
| 6 | "Recent News": select an article | The source article opens in a new tab. Below the articles the card shows "News: BeeSoft Social API" | |
| 7 | "Recent Posts": look at a post; select it | Each post shows the platform, the author's name or handle, a sentiment colour, the text, engagements and time. The post opens on X or Instagram in a new tab | |
| 8 | Change the time-range selector in the top bar | The pages show the chosen period, or the selector is absent (KD-06) | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.4 Group C: flows and sessions

### UAT-09 Start an autonomous flow

- Role: Operator; server operator for step 9.
- Preconditions: the BeeSoft Social API client key configured (section 4, criterion 4); enrichment off; no flow running
  in this browser.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Flows" | Page "Flow Control" with the stages Ingest, Discover, Listen, Analyze, Enrich and the buttons "Autonomous Sentinel Flow" and "Directed Sentinel Flow" | |
| 2 | Select "Autonomous Sentinel Flow" | Dialog "Start Autonomous Sentinel Flow" with eight news categories, all ticked (Politics, Economy, Security, Social, Technology, Sports, Entertainment, Other), "Deselect All" and "View pipeline stages" | |
| 3 | Select "Deselect All" | "Select at least one category"; the start button is disabled | |
| 4 | Tick the two categories agreed for UAT | The button reads "Start Flow (2 categories)" | |
| 5 | Select it | The dialog closes. The flow view opens with five stages (News Ingestion, Signal Discovery, Social Listening, Sentiment Analysis, Insight Enrichment) and counters (Articles, Signals, Posts, Analysis, Enriched). The top bar shows "Listening" or "Analyzing", the current step and a percentage. Both start buttons are disabled | |
| 6 | Select "Close" (or press Esc), then "View Flow" | The view closes and reopens | |
| 7 | Wait until the flow ends; open "Sessions" | The top bar shows "System Idle". A session named `Auto-YYYY-MM-DD-HHMM` has status "Completed" and article and post counts | |
| 8 | Open "Signals"; open one of the new signals | New signals from this run; the signal page shows "AI Discovered" | |
| 9 | (Server operator) Worker log for this run | The enrichment step is skipped ("Enrichment is switched off platform-wide"); no enrichment records are created | |
| 10 | (Administrator) Audit Log | `flows.initiate` by the tester, "success" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-10 Start a directed flow

- Role: Operator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | "Flows", "Directed Sentinel Flow" | Dialog "Define Keywords", "Enter keywords or hashtags to monitor in this directed flow."; "Add at least one keyword to start"; "Start Flow" disabled | |
| 2 | Type the test keyword and press Enter; add the test hashtag with the plus button; type the test keyword again and press Enter; remove a chip with its cross | Each term appears once as a chip; the repeated keyword is not added again; the removed chip disappears | |
| 3 | Select "Start Flow" | The flow view opens and shows progress | |
| 4 | Wait until the flow ends; open "Sessions" | A session named `Directed-YYYY-MM-DD-HHMM` has status "Completed" and a post count | |
| 5 | Open "Signals" | Signals for the keywords exist, with mentions, sentiment and emotion | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-11 Stop and terminate a running flow

- Role: Operator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Start a directed flow with the broad test keyword | The flow runs | |
| 2 | On the Flows page select "Stop Flow" | The flow stops on the server and its session shows "Cancelled" (KD-05) | |
| 3 | Start another directed flow; open "Sessions" and the running session | The session page shows "View Flow", "Terminate" and the status "Running" | |
| 4 | Select "Terminate" | Dialog "Terminate Session": "This will stop the running flow for" the session's name, "The currently executing step will finish, but no further steps will run. This action cannot be undone." | |
| 5 | Select "Terminate" | After the current step, the status becomes "Cancelled"; no later step runs | |
| 6 | (Administrator) Audit Log | `flows.terminate` by the tester, "success" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-12 Sessions list and session page

- Role: Operator, then Administrator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Operator: open "Sessions" | "Listening Sessions", "Track and manage intelligence monitoring operations". Cards "Total Sessions", "Active", "Completed", "Total Content"; status filter (All Status, Pending, Running, Completed, Cancelled, Failed); type filter (All Types, Autonomous, Directed); "Latest first". When there are more than 20 sessions, every one can be reached (KD-13) | |
| 2 | Filter "Completed" and "Directed" | Only completed directed sessions | |
| 3 | Open a completed session | "Session Information" (Flow Type, Status, Created By, Created, Started, Completed, Last Updated); "Content Summary" (Articles, Posts, Total Content); "Duration"; "Emotion Summary" (Dominant Emotion with confidence, breakdown, "Per signal") | |
| 4 | Compare the Operator's list with the Administrator's | The Operator sees only the sessions they started; the Administrator sees every session | |
| 5 | Look for sessions whose flow has ended | None shows "Running" after its flow ended; a flow that stopped with an error shows "Failed" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.5 Group D: schedules

### UAT-13 Create, edit and run a schedule

- Role: Operator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Schedules" | "Schedules", "Recurring monitoring operations (UTC)". Cards "Total Schedules", "Active", "Paused"; button "New Schedule" | |
| 2 | "New Schedule"; choose directed with no keyword; "Create schedule". Then choose autonomous, deselect every category, no news keyword; "Create schedule" | Dialog "New Schedule", "Create a recurring Sentinel Flow. Times are interpreted in UTC." Refused with "Add at least one keyword or hashtag.", then "Add at least one category or news keyword." | |
| 3 | Name "UAT daily directed"; directed; the test keyword and the test hashtag; platforms Twitter / X and Instagram; frequency Daily; the agreed time of day; overlap policy "Skip if running"; Active on; under "Advanced" country NG; "Create schedule" | The schedule is listed with type, cadence, status "Active", the next run (UTC) and last run "Never" | |
| 4 | Row menu, "View Details" | "Overview" shows the settings, including the next run and "Enrichment". Enrichment does not run while it is switched off platform-wide, whatever this setting says | |
| 5 | "Edit"; change the time; "Save changes" | The next run is recalculated | |
| 6 | "Run Now" | A flow starts. The "History" tab lists it (Session, Status, Started, Duration, Progress) and the session appears on "Sessions" | |
| 7 | (Administrator) Audit Log | `flow-schedules.create`, `flow-schedules.partial_update` and `flow-schedules.run_now`, each "success" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-14 Scheduled run, pause, resume and delete

- Role: Operator; Analyst for step 6.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Edit the schedule's time to about ten minutes ahead (UTC); wait | At that time a flow starts; "History" lists it; "Last Run" is updated | |
| 2 | "Pause" | Status "Paused"; no flow starts at the next scheduled time | |
| 3 | "Resume" | Status "Active"; the next run is recalculated | |
| 4 | "New Schedule": frequency Weekly, then Monthly | Weekly asks for "Day of week"; Monthly asks for "Day of month" and says "Capped at day 28 to avoid month-end edge cases." | |
| 5 | "Delete" on the test schedule | "Delete schedule?" "This will remove" the schedule's name, "Past executions stay in history but no further fires will occur. This cannot be undone." After "Delete" the schedule is gone; its past sessions stay on "Sessions" | |
| 6 | Analyst: open "Schedules" | No "New Schedule"; the row menu offers only "View Details" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.6 Group E: signals

### UAT-15 Signals list

- Role: Viewer.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Signals" | "Signals & Narratives", "Detected keywords, hashtags, and emerging topics". Cards "Total Signals", "Positive", "Neutral", "Negative" | |
| 2 | Type the test keyword in "Search signals..." | The list narrows to matching signals | |
| 3 | Use the filters: sentiment (Positive, Mixed Positive, Neutral, Mixed Negative, Negative), emotion (Anger, Joy, Sadness, Surprise), platform (Twitter / X, Instagram) | The list narrows with each filter, the platform filter included (KD-14); when nothing matches, "No signals match your filters" | |
| 4 | Switch between grid and list | The layout changes; each signal shows mentions, engagement and platforms. The engagement figure is the engagement measured on the signal's posts (KD-15) | |
| 5 | (On an environment with no signals) look at the empty page | The message tells the user to start a flow on the Flows page (KD-11) | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-16 Signal page

- Role: Viewer.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open a signal | The keyword with a sentiment badge, "First detected" with the date, the discovery method ("AI Discovered", "News Extracted" or "Manual") and the hashtags | |
| 2 | Read the page | Cards "Total Mentions", "Relevance Score", "Platforms"; "Sentiment Analysis" (Dominant Sentiment, Sample Positive, Sample Negative); "Emotion Analysis" (Dominant Emotion); "Top Posts" (author, text, engagement, sentiment); "Signal Details" (Discovery Method, First Detected, Last Updated) | |
| 3 | Under "Related Signals", select one | That signal's page opens | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-17 "Enrich Signal" while enrichment is off

- Role: Analyst; server operator for step 3; Administrator for step 4.
- Preconditions: `ENRICHMENT_ENABLED` off (the default); a signal with posts.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open the signal | "Enrich Signal" is shown, or it is disabled with a note that enrichment is switched off | |
| 2 | If the button is active, select it | The request is refused, and the console shows the server's message "Author enrichment is switched off on this platform until the data protection impact assessment approves it." (KD-12: the console does not show it yet). Nothing is queued | |
| 3 | (Server operator) Check the worker log and the enrichment records | No scraping (enrichment) request to the BeeSoft Social API; no enrichment record created | |
| 4 | (Administrator) Audit Log, filter by the tester's email | If step 2 was run: `signals.enrich` with outcome "Failure" (HTTP status 409) | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.7 Group F: alerts and watchlists

### UAT-18 Alert queue, alert page and notifications

- Role: Viewer.
- Preconditions: alerts exist (from collected posts, or a watchlist hit as in UAT-23).

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Alerts" | "Alerts", "Triage flagged content from AI detection and watchlists"; the switch "Queue" and "Watchlists"; cards "Critical", "High", "Medium", "Low"; columns Severity, Flag type, Signal, Session, Bucket date, Flags, Status, Updated | |
| 2 | Use "Search by signal or session...", and the filters for status (New, Acknowledged, Resolved, Dismissed), flag type (Hate Speech, Harassment, Incitement, Watchlist Hit), severity ("≥ 40 (Medium+)", "≥ 60 (High+)", "≥ 80 (Critical)") and date ("Today (UTC)", "Past 7 days"); then "Clear filters" | The table narrows with each filter ("Past 7 days" shows the alerts of the last seven days, KD-16) and returns to the full list | |
| 3 | Select the bell in the top bar | The number of new alerts, up to five recent alerts (severity, flag type, time, signal) and "View all alerts". The sidebar's "Alerts" entry shows the same number | |
| 4 | Open an alert | Severity out of 100 with its band, flag type, status, signal, session and bucket date; "Summary" (flags, AI and Watchlist counts, last emailed band or "Not yet emailed"); "Triage log"; "Flags", each with an excerpt of the post, author, platform, confidence and matched terms; "Load all" when there are more flags | |
| 5 | Look for triage buttons | None: the Viewer has no "Acknowledge", "Resolve" or "Dismiss" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-19 Acknowledge and resolve an alert

- Role: Analyst.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open an alert with status "New" | Buttons "Acknowledge", "Resolve" and "Dismiss" | |
| 2 | "Acknowledge" | Status "Acknowledged"; the triage log shows "Acknowledged" with the tester's email and the time (UTC); the "Acknowledge" button is gone | |
| 3 | "Resolve" | Dialog "Resolve alert", "Optional note describing the resolution. Visible in the triage log.", field "Resolution note" | |
| 4 | Enter a resolution note; "Resolve" | Status "Resolved"; the triage log shows who resolved it, when, and the note; no triage button remains | |
| 5 | In the queue, filter status "Resolved" | The alert is listed | |
| 6 | (Administrator) Audit Log, action `alerts` | `alerts.acknowledge` and `alerts.resolve` with the alert's ID as target | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-20 Dismiss an alert

- Role: Analyst.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open another "New" alert; select "Dismiss" | "Dismiss alert?", "Marks the alert as not actionable. The flag rows are preserved but the alert leaves the triage queue." | |
| 2 | "Dismiss" | Status "Dismissed"; the flags are still listed | |
| 3 | In the queue, filter status "New" | The dismissed alert is not listed | |
| 4 | (Administrator) Audit Log | `alerts.dismiss` with the alert's ID | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-21 Alert email

- Role: Operator and a reader of the UAT mailbox.
- Preconditions: email sending configured with NITDA's account; the UAT mailbox in the alert notification list or in a
  watchlist's "Notification emails".

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Create a watchlist for the test keyword with a base severity of 40 or more; run a directed flow on that keyword | An alert of severity 40 or more is raised; an email reaches the UAT mailbox within the agreed time. Subject in the form `[Sentinel] MEDIUM keyword_match alert:` followed by the signal or session | |
| 2 | Read the email | It shows the severity, flag type, bucket date, number of flags, the signal keyword or session name and the alert ID. It contains no post text and no author name or handle | |
| 3 | Open the alert in the console | "Last emailed at" shows the band of the email | |
| 4 | Let more flags join the alert without changing its band (run the flow again) | No further email for the same band; exactly one email so far (KD-09) | |
| 5 | (If the band rises during UAT) | One new email for the higher band | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-22 Create and manage watchlists

- Role: Operator; Analyst for step 7.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | "Alerts", then "Watchlists" | "Watchlists", "Org-wide keyword and regex rules that raise flags"; cards "Total", "Active", "Inactive"; button "New Watchlist" | |
| 2 | "New Watchlist" | Dialog "New Watchlist", "Define keywords or regex rules that raise content flags at ingestion." Sections Basics (Name, Description), Detection rules ("Keywords (case-insensitive substring matches)", "Regex patterns"), Classification ("Flag type", "Base severity (0–100)" with a band preview), Notifications ("Notification emails"), Status ("Active") | |
| 3 | Try to create with no keyword or pattern; then add the pattern `(`; then add the email `not-an-email` | "Add at least one keyword or regex pattern."; the invalid pattern is refused; "Not a valid email address" | |
| 4 | Name "UAT watch"; the test keyword; flag type "Watchlist Hit"; a base severity of 40 or more; the UAT mailbox as notification email; Active on; "Create watchlist" | Listed with name, flag type, base severity, status and creation date | |
| 5 | Row menu: "Edit" (change the description; "Save changes"), "Deactivate", "Activate" | Each change shows in the list | |
| 6 | Create a second watchlist; row menu "Delete" | "Delete watchlist?" "This will remove" its name, "New ingest events will no longer be evaluated against its rules. Past flags it raised remain in alert history. This cannot be undone." After "Delete" it is gone | |
| 7 | Analyst: open "Watchlists" | No "New Watchlist" and no row actions | |
| 8 | (Administrator) Audit Log | `alert-watchlists.create`, `alert-watchlists.partial_update` and `alert-watchlists.destroy` | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-23 A watchlist hit raises a flag

- Role: Operator, then Analyst.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | With "UAT watch" active, run a directed flow on the test keyword | An alert of type "Watchlist Hit" appears in the queue | |
| 2 | Open it | The flags show the source "Watchlist" and the matched terms | |
| 3 | Deactivate "UAT watch"; run the flow again | No new flag from that watchlist | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.8 Group G: analytics and reports

### UAT-24 Analytics

- Role: Viewer.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Analytics" | "Analytics", "Trends, insights, and data visualizations". Cards "Total Posts Analyzed", "Avg. Sentiment Score" (with "Trending positive", "neutral" or "negative") and "Active Keywords" ("Being tracked") | |
| 2 | "Sentiment Trends": switch between "24 Hours" and "7 Days" | The chart changes to the chosen period | |
| 3 | Look at "Platform Distribution", "Top Keywords" and "Overall Sentiment Distribution" | Each chart is shown | |
| 4 | Compare the top keywords with the signals that have the most mentions | They agree for the last seven days | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-25 Generate and download PDF reports

- Role: Operator who started a completed session.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Reports" | "Reports", "Generate and manage intelligence reports"; "Report Templates": "Session Summary", "Signal Analysis", "Sentiment Report", "Trend Report" ("Click to generate"); "Generated Reports" with status and template filters | |
| 2 | Select "Session Summary" | Dialog "Generate Report": "Template", "Report Name (optional)", "Format" (PDF, CSV, JSON) and "Session" | |
| 3 | Choose the tester's completed session; PDF; a report name; "Generate" | The report is listed with status "Completed" (after "Generating", if shown, and a refresh), format PDF, date, size and session name | |
| 4 | "Download" | A PDF named after the report downloads and opens; its counts, signals, sentiment and sample posts match the session | |
| 5 | Find a post whose text contains characters such as `<` or `&` in the PDF | They print as plain text | |
| 6 | "Sentiment Report" for the same session, PDF; "Download" | Generated and downloaded | |
| 7 | (Administrator) Audit Log | `reports.generate` and `reports.download` by the tester | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-26 CSV, JSON and trend reports

- Role: Analyst.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | "Signal Analysis", format CSV, choose a signal; "Generate"; "Download" | A CSV file that opens in a spreadsheet program; its content matches the signal page | |
| 2 | Look for cells that begin with `=`, `+`, `-` or `@` | They show as text; no cell runs as a formula | |
| 3 | "Trend Report", "Days (1-365)" = 7, PDF; "Generate"; "Download" | Generated and downloaded | |
| 4 | "Trend Report", format JSON; "Download" | A JSON file downloads | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-27 Who can generate and see reports

- Role: Analyst, Viewer and Administrator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Analyst: "New Report", "Session Summary" | The "Session" list offers only sessions the Analyst started (normally none) | |
| 2 | Analyst: "Generated Reports" | Only reports the Analyst generated | |
| 3 | Administrator: "Generated Reports" | Reports of every user | |
| 4 | Viewer: "New Report", "Trend Report", "Generate" | Refused with an error message in the dialog; no report is created | |
| 5 | Viewer: "Download" on any listed report (if one is listed) | Refused with a message on screen (KD-12) | |
| 6 | (Administrator) Audit Log, outcome "Denied" | The Viewer's refused request is recorded | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.9 Group H: Deep Trace

### UAT-28 Deep Trace preview

- Role: Viewer and Administrator; server operator for step 4.
- Background: Deep Trace (author-network analysis) is a Phase II capability. Its back end depends on enrichment,
  which is switched off until the DPIA approves it. The page is a preview with static sample data, kept as it is in
  the Phase I console (KD-01): it carries no "preview" label, its sample entries name real public figures with
  illustrative "threat levels", and its avatars are loaded from DiceBear by the viewer's browser. The sample entries
  are not information about those people. BeeSoft recommends a preview label, fictitious entries without threat
  levels, disabled controls and no external avatars; decision: BeeSoft and the Product Owner (C-01, decision 4). If
  the page is changed before UAT, this script is updated to the changed page.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Deep Trace" as the Viewer, then as the Administrator; open it again after a flow has run (UAT-09) | The same static sample entries each time, for both roles: nothing on the page comes from data the platform collected | |
| 2 | "Add Target": enter a test name; confirm | The dialog closes and no entry is added; after the page is reloaded the entries are the same as before: nothing is stored | |
| 3 | On a sample profile, select "Configure Alerts", "Sync Profiles", "Pause Tracing" and "Archive Profile"; reload the page | Nothing has changed after the reload; nothing is stored | |
| 4 | (Server operator) Check the database and the worker log | No Deep Trace or enrichment data; no scraping (enrichment) request to the BeeSoft Social API | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.10 Group I: administration

### UAT-29 Create a user and assign a role

- Role: Administrator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Users" | "User Management", "Manage users and their roles"; cards "Total Users", "Active Users", "Administrators"; search and status filter; columns User, Role, Status, Last Login, Joined; button "Add User" | |
| 2 | "Add User" | Dialog "Create New User": Email (required), First Name, Last Name, Password (required), Confirm Password (required), Role (Viewer (Level 10), Analyst (Level 20), Operator (Level 30), Administrator (Level 40)) | |
| 3 | Enter a password of 11 characters, twice | Refused: "Password must be at least 12 characters" (the password field reads "Minimum 12 characters") | |
| 4 | Enter valid details with role Viewer; create | Listed with role Viewer, status Active, last login "Never" | |
| 5 | Give the new user the password through the agreed channel for first passwords; the user signs in | The dialog says that no email is sent ("Give them their sign-in details yourself, through a secure channel: no email is sent."), and the platform sends none. The user signs in and sees the Viewer's pages | |
| 6 | Create an Administrator account; that user signs in | Two-step setup is required at the first sign-in (as UAT-02) | |
| 7 | Audit Log | `user.create` and `user-role.assign_role` | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-30 Edit, deactivate and reactivate a user

- Role: Administrator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open the Viewer created in UAT-29 | "User Information": Email, First Name, Last Name, Role Level, Joined, Last Login, "Two-step sign-in" (On or Off); button "Edit" | |
| 2 | "Edit"; change the last name; "Save" | The new name shows | |
| 3 | "Edit"; switch "Active Status" off; "Save" | Status "Inactive" | |
| 4 | That user tries to sign in | Refused ("No active account found with the given credentials") | |
| 5 | Switch "Active Status" on again | The user can sign in | |
| 6 | Open your own user record | No "Edit", "Manage" or "Reset": an administrator cannot change, deactivate or re-role their own account | |
| 7 | Audit Log | `user.partial_update` events | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-31 Manage a user's roles

- Role: Administrator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | User page, "Roles & Permissions", "Manage"; "Assign New Role": Analyst | Analyst is listed with "Level 20" | |
| 2 | "Set as primary" on Analyst | It shows "(Primary)"; the "Permission Level" text changes to the Analyst's | |
| 3 | The user signs out and in | The Analyst's actions are available (for example alert triage) | |
| 4 | "Revoke role" on Viewer | "Revoke Role": "Are you sure you want to revoke the Viewer role from this user? This action can be undone by reassigning the role." After confirming, Viewer is gone | |
| 5 | Audit Log | `user-role.assign_role`, `user-role.set_primary` and `user-role.revoke` | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

The rule that the last active Administrator cannot be revoked cannot be reached from the console (administrators
cannot change their own roles); it is covered by the automated tests in C-05.

### UAT-32 Reset a user's two-step sign-in

- Role: two Administrators, A and B (B enrolled); server operator for step 5.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | A opens B's user page | "Two-step sign-in" shows "On" and a "Reset" button | |
| 2 | "Reset" | "Reset two-step sign-in": "This removes" B's email "authenticator app and recovery codes, for example after a lost phone. If their role requires two-step sign-in, they set it up again at their next sign-in. The reset is recorded in the audit log." After "Reset" the status is "Off" | |
| 3 | B signs in | The two-step setup card appears (as UAT-02) | |
| 4 | Audit Log | `user.reset_mfa` and `auth.mfa.reset` | |
| 5 | (Server operator) `bash dc.sh manage reset_mfa --email` with B's address | B must enrol again at the next sign-in (used when no other administrator can sign in) | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-33 Audit Log: view and filter

- Role: Administrator, after the scripts above.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Open "Audit Log" | "Audit Log", "Sign-ins and every change or export made in the platform. Kept for at least 12 months." Columns Time (UTC), User, Action, Outcome, Target, IP address; 50 events a page with the count, "Previous" and "Next"; "Refresh"; "Export CSV" | |
| 2 | "User email" = an Analyst's email; "Apply" | Only that user's events | |
| 3 | "Action (e.g. auth.login)" = `auth.login`, outcome "Failure"; "Apply" | The failed sign-ins of UAT-01 | |
| 4 | Set the "From" and "To" dates | Only events between those dates (UTC) | |
| 5 | Look for the events of the earlier scripts | Present: `auth.login`, `auth.logout`, `auth.mfa.enrol`, `auth.mfa.verify`, `user.change_password`, `flows.initiate`, `flows.terminate`, `flow-schedules.create`, `alerts.acknowledge`, `alerts.resolve`, `alerts.dismiss`, `reports.generate`, `reports.download`, `user.create`, `user.reset_mfa`, `data.erase_author` (after UAT-39) | |
| 6 | Look at one event | Time, user, outcome with the HTTP status, target and IP address. The console offers no way to change or delete an event | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-34 Audit Log: export, access and chain check

- Role: Administrator, then Operator; server operator for step 4.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Apply a filter; "Export CSV" | A file `sentinel-audit-YYYYMMDDTHHMM.csv` with the filtered events | |
| 2 | "Refresh" | The export itself is listed (`audit-events.export`) | |
| 3 | Operator: look at the sidebar; open /audit | No "Audit Log" entry. The page shows "Administrators only" and "The audit log is available to the Administrator role." | |
| 4 | (Server operator) `bash dc.sh manage verify_audit_chain --seal` | "Audit chain intact." and the latest seal hash, which is written in the UAT report | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-35 System status

- Role: Administrator, then Viewer; server operator for step 2.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Administrator: open "System" | The page shows the platform's live status from the API (database, cache, task queue, and the BeeSoft Social API "healthy", with its capabilities, scraping disabled, and its version) and its resource use (KD-03) | |
| 2 | (Server operator) `bash dc.sh ps` | The services' health agrees with the page | |
| 3 | Viewer: look at the sidebar; open /system | No "System" entry; no system data is shown (KD-03) | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.11 Group J: permission checks

### UAT-36 What a Viewer cannot do

- Role: Viewer.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Look at the sidebar | Dashboard, Flows, Schedules, Sessions, Signals, Alerts, Deep Trace, Analytics, Reports. No Users, no Audit Log, no System (KD-03) | |
| 2 | "Flows", "Autonomous Sentinel Flow", one category, start | Refused: an error message in the "Flow Control" card; no session is created | |
| 3 | "Flows", "Directed Sentinel Flow", one keyword, "Start Flow" | Refused in the same way | |
| 4 | "Schedules"; "Sessions" | No "New Schedule"; the Sessions list shows only the Viewer's own sessions (none) | |
| 5 | Open an alert; open "Watchlists" | No triage buttons; no "New Watchlist" | |
| 6 | Open a signal; select "Enrich Signal" if it is shown and active | Refused with a message on screen (KD-12); nothing is queued | |
| 7 | "Reports", "New Report", "Generate" | Refused with a message | |
| 8 | Open /users and /audit | No user data ("Failed to Load Users"); "Administrators only" | |
| 9 | (Administrator) Audit Log, filter by the Viewer's email, outcome "Denied" | The refused requests are recorded | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-37 What an Analyst can and cannot do

- Role: Analyst.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Look at the sidebar | As for the Viewer | |
| 2 | Try to start a flow; open "Schedules" | Refused with a message; no "New Schedule" | |
| 3 | Open a "New" alert; open "Watchlists" | Triage buttons present (as UAT-19); no "New Watchlist" | |
| 4 | Generate and download a Signal Analysis and a Trend Report | Both succeed (as UAT-26) | |
| 5 | Open /users and /audit | Refused as for the Viewer | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-38 What an Operator can and cannot do

- Role: Operator.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | Look at the sidebar | As for the Viewer: no Users, Audit Log or System | |
| 2 | Start and terminate a flow; create, pause and delete a schedule; create and delete a watchlist; triage an alert; generate a report for an own session | All succeed | |
| 3 | Look at "Sessions", "Schedules" and "Generated Reports" | Only the Operator's own items | |
| 4 | "Account & security", two-step sign-in on | "Turn off" is offered (two-step sign-in is optional for this role) | |
| 5 | Open /users and /audit | Refused as for the Viewer | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

## 9.12 Group K: data protection operations

### UAT-39 Erase an author's data and stop collecting them

- Roles: Administrator (receives the request through the DPO); server operator (runs the commands); NITDA DPO
  (witness).
- Preconditions: a test author on `twitter` or `instagram` with posts in the UAT data, if possible with a content
  flag and a stored report that names the handle; the request reference.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | (Server operator) `bash dc.sh manage erase_author --platform PLATFORM --handle HANDLE --dry-run` | "Would remove for" the platform and handle, with counts of social_posts, enrichment_results and reports; nothing is deleted | |
| 2 | The DPO checks the counts and confirms | The confirmation is recorded with the request | |
| 3 | (Server operator) the same command without `--dry-run`, with `--suppress --reason "DSR-REFERENCE" --requested-by ADMIN-EMAIL` | "Removed for" the platform and handle, with the counts, and "suppressed from future collection" | |
| 4 | Look for the author's posts in "Recent Posts", in a signal's "Top Posts", in alert flags, and for reports naming the handle in "Generated Reports" | None remains | |
| 5 | Audit Log | `data.erase_author` with the requester's email, target "author" with the platform and handle, and the counts and reference in the details | |
| 6 | Run a directed flow on a keyword the author used | The author's new posts are not stored | |
| 7 | The DPO notes what the command does not reach (A-05 F-05): excerpts in signal summaries and narrative results, and copies in backups until they expire after 14 days. The BeeSoft Social API stores nothing, so it holds no copy | Recorded in the response to the request | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

### UAT-40 Retention check

- Roles: server operator; NITDA DPO.

| Step | Action | Expected result | P/F |
|:--|:----------|:----------|:--|
| 1 | (Server operator) With `DATA_RETENTION_DAYS` = 0: `bash dc.sh manage purge_collected_data --dry-run` | "DATA_RETENTION_DAYS is not set: nothing deleted." | |
| 2 | (Server operator) Set the period the DPO decided in `sentinel.env`; `bash update.sh`; run the dry run again | "Would delete (older than" the period "days):" with counts | |
| 3 | After the next daily purge (03:00 UTC), look at "Sessions" and the Audit Log | Sessions older than the period are gone; if anything was deleted, `data.retention_purge` by "(scheduled purge)" | |

| Result (Pass/Fail) | Tester (name and role) | Date | Defect IDs |
|:---|:---|:---|:---|
|  |  |  |  |

\newpage

# 10. UAT report template

BeeSoft fills in this report at the end of UAT. The Product Owner signs it; D-04 records the formal sign-off.

## 10.1 Identification

| Item | Entry |
|:---|:----------|
| System | NITDA Social Media Trends Analytics Platform (NITDA-SMTAP), Phase II |
| Release under test | Bundle: ; back-end commit: ; console commit: |
| SBOM reference | `compliance/evidence/releases/` (release folder): |
| Environment | UAT environment on NITDA's infrastructure, hostname: ; deployed on: |
| Settings | AI model alias: ; enrichment: off ; retention period: ; alert mailbox: |
| Test data | Live collection / synthetic data (DPO decision of: ) |
| UAT period | Cycle 1: ; cycle 2: |

Table: UAT report: identification

## 10.2 Participants

| Name | Department | Role in the platform | Scripts run |
|:---|:---|:---|:---|
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |

Table: UAT report: participants

## 10.3 Results

| Group | Scripts | Run | Passed | Failed | Blocked | Not run |
|:---|:---|:---|:---|:---|:---|:---|
| A. Access and account | 7 |  |  |  |  |  |
| B. Dashboard | 1 |  |  |  |  |  |
| C. Flows and sessions | 4 |  |  |  |  |  |
| D. Schedules | 2 |  |  |  |  |  |
| E. Signals | 3 |  |  |  |  |  |
| F. Alerts and watchlists | 6 |  |  |  |  |  |
| G. Analytics and reports | 4 |  |  |  |  |  |
| H. Deep Trace | 1 |  |  |  |  |  |
| I. Administration | 7 |  |  |  |  |  |
| J. Permission checks | 3 |  |  |  |  |  |
| K. Data protection operations | 2 |  |  |  |  |  |
| Total | 40 |  |  |  |  |  |

Table: UAT report: results by group

## 10.4 Defects

| Severity | Raised | Fixed and re-tested | Open | Of which accepted by the Product Owner |
|:---|:---|:---|:---|:---|
| 1, Critical |  |  |  |  |
| 2, Major |  |  |  |  |
| 3, Minor |  |  |  |  |
| Change requests |  |  |  |  |

Table: UAT report: defects by severity

| Defect ID | Severity | Summary | Workaround | Fix date | Acceptance condition |
|:---|:---|:----------|:---|:---|:----------|
|  |  |  |  |  |  |

Table: UAT report: open defects

## 10.5 Deviations from this plan

Scripts not run, steps changed, synthetic data used instead of live collection, and any difference between the UAT
environment and production, each with the reason and the Product Owner's agreement.

## 10.6 Audit chain check

Result of `verify_audit_chain` at the end of UAT: ; latest seal hash: ; date:

## 10.7 BeeSoft's statement

BeeSoft states that the release identified in 10.1 was tested as recorded above, that the defect log is complete, and
that the open defects in 10.4 have the workarounds and dates shown.

## 10.8 Sign-off

| Role | Name | Signature | Date |
|:---|:---|:---|:---|
| Product Owner (requesting department) | Engr. Usman Badamasi |  |  |
| NITDA Desk Officer (witness) | Dr. Adamu Sani |  |  |
| Contractor (BeeSoft) |  |  |  |

Table: UAT report: sign-off

The Product Owner's acceptance is recorded formally on D-04 (UAT Sign-off Form). UAT acceptance is not the DS
Clearance Certificate and does not authorise deployment, which needs the Phase 3 Clearance and Deployment Approval
(D-13, E-01).

# 11. Inputs needed from NITDA

- The UAT hostname and the UAT environment on NITDA's infrastructure (C-01, decision 2).
- A UAT mailbox for alert emails.
- The names of the testers, by role; the DPO's name; the names of the ITD infrastructure staff (section 3).
- The DPO's decision on test data (including the transit through Finland, section 2.4), and the agreed UAT keywords
  and categories.
- ITD's outbound rule from the UAT environment to `social-api.beesoft.com.ng` (HTTPS).
- The agreed channel for first passwords for new accounts (UAT-29).
- The A-04 story references for each script, once A-04 is baselined.
