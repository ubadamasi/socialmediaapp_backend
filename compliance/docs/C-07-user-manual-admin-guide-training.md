---
ref: C-07
title: User Manual, Administrator Guide and Training Material (draft)
item: Draft user manual, administrator guide and training material
version: "1.1"
date: 2026-12-02
status: Draft for Desk Officer review
history:
  - {version: "1.0", date: 2026-11-22, change: First issue}
  - {version: "1.1", date: 2026-12-02, change: "Providers no longer named: news, posts and AI analysis come through the BeeSoft Social API (sections 2.1 and 2.2); dashboard attribution \"News: BeeSoft Social API\" (4.1) and PDF attribution still to be added (4.9); enrichment also refused by the service; the system status entry of the BeeSoft Social API and what to do for each state (5.6); settings table with BEESOFT_SOCIAL_API_URL, BEESOFT_SOCIAL_API_KEY and the SENTINEL_AI_* model aliases, no provider keys (5.8); the evaluation of 2 December 2026 (2.4); glossary; news, social data and AI through the BeeSoft Social API (C-02 CL-42 to CL-50)"}
---

# 1. Purpose and scope

This is the draft user manual, administrator guide and training material for the web console of the NITDA Social
Media Trends Analytics Platform (shown in the console as NITDA-SMTAP; code name Project Sentinel). It is submitted for
review by the Product Owner and the users before UAT, as checklist item C-07 asks. The final version, updated after
UAT, is delivered as D-11.

It describes the console as it is in the release candidate of 22 November 2026, with the changes of issue 1.1
(2 December 2026: news, social data and AI analysis through the BeeSoft Social API, C-02 CL-42 to CL-50; implemented
and verified locally, not yet deployed), page by page, in the console's own words. Where a page does not yet behave
as it should, the text says so and names the open defect (C-01, section 5; summary in section 6 below). Screenshots
will be added from the production-like environment on NITDA's infrastructure before UAT.

This manual replaces the Phase I manual's description of Deep Trace, which described functions that do not exist
(A-05, finding F-09).

| Element of checklist item C-07 | Where |
|:---|:---|
| User manual | Sections 2 to 4 (by role and by console page) and section 6 (known limitations) |
| Administrator guide | Section 5 |
| Training material | Section 7 (plan, exercises, assessment with answers) |
| Contractor provides drafts for review | This document (draft); final version D-11 |
| Desk Officer collects feedback from the Product Owner and users | Section 9, "Inputs needed from NITDA"; feedback form in section 7.5 |

Table: Checklist item C-07 and where this document answers it

| Reader | Read |
|:---|:---|
| Every user | Sections 2, 3 and 6; in section 4 the pages for your role |
| Analysts | Also 4.6 (alerts) and 4.9 (reports) |
| Operators | Also 4.2 to 4.4 (flows, sessions, schedules) and 4.7 (watchlists) |
| Administrators | Everything, and section 5 |
| Trainers | Section 7 |

Table: Who should read what

# 2. About the platform

## 2.1 What the platform does

The platform follows public discussion in Nigeria on social media and in the news.

- A **flow** is one monitoring run. An **autonomous flow** reads recent Nigerian news, asks the AI to propose search
  terms (keywords and hashtags), collects public posts that match them from X and Instagram, and has the AI score each
  post's sentiment, emotion and possible harmful content, and summarise the narratives. A **directed flow** does the
  same from keywords and hashtags that you enter. The news, the posts and the AI analysis come through the **BeeSoft
  Social API**, BeeSoft's integration service; the providers behind it are listed in C-08.
- Each flow creates a **listening session** that holds what it collected.
- A **signal** is a keyword or hashtag the platform follows, with its volume, sentiment and emotion.
- An **alert** groups content flags: posts that the AI scores as likely hate speech, harassment or incitement
  (probability 0.5 or more), or posts that match a **watchlist** of keywords. Analysts review every alert.
- **Reports** turn sessions, signals and trends into PDF, CSV or JSON files.

Only **X and Instagram** are collected today. Facebook, YouTube and TikTok are Phase II work,
subject to written access from each platform (B-04). **Deep Trace** (author-network analysis) is a Phase II
capability: its page is a preview with sample data (section 4.10).

## 2.2 Where it runs

| Environment | Address | Use |
|:---|:---|:----------|
| Production | — | NITDA's infrastructure in Nigeria. Operational use, after the DS Clearance Certificate and Deployment Approval |
| UAT environment | — | NITDA's infrastructure, built like production. Acceptance testing and training |
| Staging | https://sentinel.beesoft.com.ng | BeeSoft's server, for development testing and demonstration only. Never used for NITDA's live data or operational work |

Table: Environments

From the release of issue 1.1 (not yet deployed), the news, the posts and the AI analysis come, in every environment,
through the BeeSoft Social API, BeeSoft's service on its server at Hetzner, Helsinki, Finland. It passes the data on
and stores nothing (C-08).

## 2.3 Roles

Every account has one primary role. What each role can do in the console:

| Function | Viewer | Analyst | Operator | Administrator |
|:----------|:---|:---|:---|:---|
| See the dashboard, signals, alerts, watchlists, analytics and the Deep Trace preview | Yes | Yes | Yes | Yes |
| See sessions, schedules and reports | Own only | Own only | Own only | All users' |
| Start and terminate flows | No | No | Yes | Yes |
| Create, edit, run, pause and delete schedules | No | No | Yes | Yes |
| Acknowledge, resolve and dismiss alerts | No | Yes | Yes | Yes |
| Create and manage watchlists | No | No | Yes | Yes |
| Generate and download reports | No | Yes | Yes | Yes |
| Enrich a signal (author profiles) | Switched off for every role until the DPIA approves it | | | |
| Manage users and roles; reset two-step sign-in | No | No | No | Yes |
| Audit Log (view and export) | No | No | No | Yes |
| System status | No | No | No | Yes |
| Two-step sign-in | Optional | Optional | Optional | Required |

Table: What each role can do

"Own only" means the items you created. Viewers and Analysts do not start flows, so their Sessions page is normally
empty; they follow results through Signals, Alerts, Analytics and Reports. Whether this should change is a NITDA
decision (C-01, decision 13).

The server checks every action against your role. If the console offers a button your role may not use, the server
refuses the action and the console shows an error message.

## 2.4 Rules for every user

1. Use only your own account. Never share your password, your authenticator app or your recovery codes. Everything
   you do is recorded in the audit trail with your name, the time and your network address.
2. The platform holds personal data: public posts, with their authors' handles and names. Post text can reveal
   political opinions, religion or ethnic origin, which are sensitive personal data under the NDPA 2023. Use the data
   only for NITDA's purpose. Download only what you need, keep files only in
   the storage location NITDA approves for downloaded reports, and delete them when no longer needed.
3. AI results (sentiment, emotion, content flags, narratives, proposed keywords) are aids to reading, not findings
   about a person. A person reviews every alert before anything is done. Use sentiment in aggregate (signal,
   session, period). Do not compare political parties, ethnic or religious groups, states or genders on AI
   sentiment alone: the evaluations of 22 November and 2 December 2026 found that the AI does not treat every group
   alike (C-01, section 4.4; B-05 §5.4).
4. If someone asks about, or objects to, the use of their data, pass the request to the NITDA Data Protection Officer.
   Do not act on it yourself.
5. Report a suspected security problem (for example an account you did not use, or data where it should not be) at
   once to NITDA's security contact or service desk.

# 3. Getting started

## 3.1 What you need

- An account, created by a platform administrator, and your first password, given to you through
  the agreed channel for first passwords. The platform does not send it by email.
- A desktop or laptop browser.
- For administrators, and for anyone who turns on two-step sign-in: a phone with an authenticator app (for example
  Google Authenticator, Microsoft Authenticator or Authy), with its clock set automatically.

## 3.2 Signing in

1. Open the platform's production address. The sign-in page shows the NITDA logo, "SOCIAL MEDIA TRENDS ANALYTICS
   PLATFORM (NITDA-SMTAP)", the card "Secure Access" and the notice "Authorised users only. Activity on this system is
   logged and monitored."
2. Enter your email and password and select "Access Command Center".
3. If your account uses two-step sign-in, enter the 6-digit code from your authenticator app and select "Verify".
4. The dashboard opens.

| Message | Meaning | What to do |
|:----------|:----------|:----------|
| "No active account found with the given credentials" | Wrong email or password, or the account is deactivated | Check and try again; ask an administrator if it continues |
| "That code is not valid. Check that your phone's clock is set automatically, then try again." | Wrong or old code | Set the phone's clock to automatic; enter the current code |
| "Too many wrong codes. Wait 15 minutes, then try again." | Five wrong codes in a row | Wait 15 minutes, or ask an administrator |
| "That sign-in step expired. Please enter your password again." | More than five minutes passed after the password | Sign in again |
| "Your session has expired. Please log in again." | Your session ended (see 3.4) | Sign in again |
| A message that the request was throttled | More than 10 sign-in attempts in a minute | Wait a minute |

Table: Sign-in messages

## 3.3 Two-step sign-in

**First sign-in as an administrator.** Two-step sign-in is required for the Administrator role. At your first sign-in
the card "Set up two-step sign-in" appears:

1. Open the authenticator app and add an account by scanning the QR code. If you cannot scan, select the copy button
   and type the key shown in groups of four.
2. Enter the 6-digit code the app shows and select "Confirm and continue".
3. The card "Save your recovery codes" shows ten one-time codes. Select "Download" (file
   `nitda-smtap-recovery-codes.txt`) or "Copy", and keep them somewhere safe, away from the phone. They are not shown
   again.
4. Tick "I have saved these codes somewhere safe." and select "Continue to the command center".

**Other roles** may turn two-step sign-in on in Account & security (section 4.12). It is recommended.

**Every sign-in after that.** After your password, enter the current code from the app and select "Verify". "Back"
returns to the password.

**Recovery codes.** If you do not have your phone, select "Use a recovery code instead" and enter one of your codes
(form XXXXX-XXXXX). Each code works once. Account & security shows how many are left; replace them when few remain.

**Lost phone and no recovery codes.** Ask a platform administrator to reset your two-step sign-in (section 5.4). If
your role requires it, you set it up again at your next sign-in.

## 3.4 Session length and signing out

The console renews your session automatically while you use it. You are asked to sign in again after about a day
without use, within an hour of a password change (on every device, this one included), or as soon as your account is
deactivated. There is no shorter inactivity time-out yet (planned): sign out, or lock the computer, whenever you leave
it.

To sign out, open the profile menu (your name, top right) and select "Logout". The session ends on the server as well
as in the browser, so it cannot be renewed afterwards, and the sign-out is recorded in the audit trail. On a shared
computer, also close the browser.

## 3.5 The screen

- **Sidebar (left).** Dashboard, Flows, Schedules, Sessions, Signals, Alerts (with the number of new alerts), Deep
  Trace, Analytics and Reports. Below them: Users and Audit Log (administrators only) and System. "Collapse" narrows
  the sidebar to icons.
- **Top bar, left.** The platform's state: "System Idle", "Listening" or "Analyzing". While a flow you started is
  running, its current step, a bar for each stage, the percentage done and counts of articles, posts and signals.
- **Top bar, right.** A time-range selector (Last 24h, Last 7 days, Last 30 days, Custom). **In this draft it does not
  change what any page shows (KD-06).** Then the bell (new alerts; section 4.6), the light or dark theme switch, and
  the profile menu with "Account & security" and "Logout".

# 4. Using the console, page by page

## 4.1 Dashboard

**Who:** every role. **What it shows:** "Sentinel Dashboard", "Real-time intelligence monitoring and analysis".

- **Metric cards.** "Active Sessions" and "Signals Detected" are counted from the data. **In this draft "Dominant
  Sentiment", its breakdown and the trend figures show fixed values, and "Platform Coverage" is an estimate (60% X,
  40% Instagram of all posts) (KD-04).** Use the Analytics page for measured sentiment and platform figures. The
  dashboard's figures, like the Analytics page's, are computed at most once a minute, so they can be up to a minute
  old.
- **Signal field.** A three-dimensional view of up to 20 signals. Select one to open its page.
- **Recent News.** The latest articles collected. Select one to open the source in a new tab. Below the articles the
  card shows "News: BeeSoft Social API": the articles come through the BeeSoft Social API, and BeeSoft holds the news
  licence and the attribution it requires (C-08).
- **Recent Posts.** The latest posts collected, each with the platform, the author's name or handle, a sentiment
  colour, the text, the number of engagements and the time. Select one to open it on X or Instagram.
- **View Flow.** Shown while a flow you started is running; opens the flow view (section 4.2).

## 4.2 Flows

**Who:** Operators and Administrators start and stop flows. Other roles see the page, but the server refuses their
attempts with an error message.

The page "Flow Control" shows the stages "Ingest", "Discover", "Listen", "Analyze" and "Enrich", and two buttons.

**Start an autonomous flow.**

1. Select "Autonomous Sentinel Flow" ("AI-driven automatic monitoring").
2. In "Start Autonomous Sentinel Flow", choose the news categories: Politics, Economy, Security, Social, Technology,
   Sports, Entertainment, Other. All are ticked at first; "Deselect All" and "Select All" switch them together. At
   least one is needed. "View pipeline stages" lists the stages.
3. Select "Start Flow" (the button shows the number of categories).

**Start a directed flow.**

1. Select "Directed Sentinel Flow" ("Manual keyword-based monitoring").
2. In "Define Keywords", type a keyword or a hashtag (with #) and press Enter or the plus button. Repeat. Remove a
   term with its cross. At least one is needed.
3. Select "Start Flow".

The session is named after the type and the time, for example `Auto-2026-11-22-1405` or `Directed-2026-11-22-1405`.

**Follow a flow.** The flow view opens: five stages (News Ingestion, Signal Discovery, Social Listening, Sentiment
Analysis, Insight Enrichment) and counters (Articles, Signals, Posts, Analysis, Enriched). "Close" or Esc closes it;
"View Flow" reopens it. The top bar shows the progress meanwhile. While a flow runs in your browser, both start
buttons are disabled. A flow takes a few minutes or longer, depending on the number of posts.

**A flow that finds nothing.** If the BeeSoft Social API cannot be reached, a flow retries and then ends "Completed"
with no articles and no posts. If that happens with search terms that normally find posts, tell an administrator, who
asks the server operator to check the platform's status (section 5.6).

**Enrichment.** The last stage, Insight Enrichment (author profiles), is switched off for the whole platform until the
DPO approves it in the DPIA. It is skipped and collects nothing. The BeeSoft Social API also refuses enrichment for
every client.

**Stop a flow.** Use **Terminate** on the session's page (section 4.3). **In this draft, "Stop Flow" on the Flows page
only stops following the flow in your browser; the flow continues on the server (KD-05).**

## 4.3 Sessions

**Who:** every role sees the sessions they started; administrators see all.

"Listening Sessions", "Track and manage intelligence monitoring operations".

- Cards: "Total Sessions", "Active" (running or pending), "Completed" and "Total Content" (articles and posts).
- Filters: status (Pending, Running, Completed, Cancelled, Failed) and flow type (Autonomous, Directed). Newest first.
- Each session shows its name, type, status, time and counts of articles and posts. Select it to open its page.
  **In this draft the list shows only the first 20 sessions (KD-13).**

**Session page.** "Session Information" (Flow Type, Status, Created By, Created, Started, Completed, Last Updated),
"Content Summary" (Articles, Posts, Total Content), "Duration" and, when the analysis produced one, "Emotion Summary"
(the dominant emotion with its confidence, the breakdown, and "Per signal").

**Terminate a running flow.** On a running session's page select "Terminate", read the message ("This will stop the
running flow ... The currently executing step will finish, but no further steps will run. This action cannot be
undone.") and confirm. The status becomes "Cancelled" once the current step has finished. A flow that stops with an
error shows "Failed". A flow interrupted on the server (for example by a restart) can still show "Running": terminate
it the same way, or ask the server operator (D-07).

## 4.4 Schedules

**Who:** Operators and Administrators create and manage schedules; other roles can only view them. You see your own
schedules; administrators see all. All times are UTC.

"Schedules", "Recurring monitoring operations (UTC)". Cards "Total Schedules", "Active", "Paused". Filters: search,
type, cadence, status. Columns: Name, Type, Cadence, Status, Next Run, Last Run. The menu on each row: "View Details",
"Edit", "Run Now", "Pause" or "Resume", "Delete".

**Create a schedule.** Select "New Schedule" ("Create a recurring Sentinel Flow. Times are interpreted in UTC."):

1. **Basics:** a name (required) and a description.
2. **Flow type:** autonomous ("AI-driven from news categories") or directed ("Manual keywords and hashtags").
3. **Configuration:** for autonomous, the news categories and optional news keywords; for directed, keywords,
   hashtags (with or without #, for example NigeriaDecides) and the platforms (Twitter / X, Instagram).
4. **Cadence:** Daily, Weekly (with a day of the week) or Monthly (with a day of the month, at most 28), and the time
   of day in UTC.
5. **Behaviour:** the overlap policy ("Skip if running": if the previous run is still running, this run is skipped;
   "Queue anyway": every run is queued) and "Active" (when off, the schedule is paused).
6. **Advanced:** country (for example NG), maximum news articles, maximum posts per keyword, and "Enable enrichment".
   **"Enable enrichment" has no effect while enrichment is switched off for the platform.**
7. Select "Create schedule".

**Schedule page.** Tabs "Overview" (all the settings, the next and last run, who created it and when) and "History"
(each run: Session, Status, Started, Duration, Progress). Buttons "Edit", "Pause" or "Resume", "Run Now" (starts a run
at once) and "Delete". Deleting keeps the past runs' sessions.

## 4.5 Signals

**Who:** every role. "Enrich Signal" is refused while author profiling is switched off (see below).

"Signals & Narratives", "Detected keywords, hashtags, and emerging topics".

- Cards: "Total Signals", "Positive", "Neutral", "Negative".
- Search ("Search signals...") and filters: sentiment (Positive, Mixed Positive, Neutral, Mixed Negative, Negative),
  emotion (Anger, Joy, Sadness, Surprise) and platform (Twitter / X, Instagram). Grid or list view.
- Each signal shows its mentions, engagement and platforms. Select it to open its page.

**In this draft the platform filter has no effect (KD-14); the "Engagement" figure is the signal's relevance score
multiplied by 100 twice, not a measure of engagement (KD-15); and the list shows only the first 20 signals (KD-13).**

**Signal page.** The keyword, its sentiment, when it was first detected and how ("AI Discovered", "News Extracted" or
"Manual"), its hashtags; cards "Total Mentions", "Relevance Score" and "Platforms"; "Sentiment Analysis" (dominant
sentiment, a sample positive and a sample negative post); "Emotion Analysis"; "Top Posts" (author, text, engagement,
sentiment); "Related Signals" (select one to open it); "Signal Details".

**"Enrich Signal".** This would collect profiles of the authors of a signal's posts. Profiling is switched off for the
platform until the DPO approves it, so the platform refuses the request with the message "Author enrichment is switched
off on this platform until the data protection impact assessment approves it." and collects nothing; the refused
request is recorded in the audit trail. **In this draft the button is still shown and the console does not display
that message: after "Enriching..." nothing happens (KD-12).**

## 4.6 Alerts

**Who:** every role sees alerts; Analysts, Operators and Administrators triage them.

An **alert** groups the content flags of one signal, one flag type and one day (the "bucket date"). Its **severity**
runs from 0 to 100: Low below 40, Medium from 40, High from 60, Critical from 80. A flag comes from the AI (hate
speech, harassment or incitement, probability 0.5 or more) or from a watchlist ("Watchlist Hit").

**Queue.** "Alerts", "Triage flagged content from AI detection and watchlists". The switch "Queue" and "Watchlists"
at the top right. Cards "Critical", "High", "Medium", "Low". Search ("Search by signal or session...") and filters:
status (New, Acknowledged, Resolved, Dismissed), flag type (Hate Speech, Harassment, Incitement, Watchlist Hit),
severity ("≥ 40 (Medium+)", "≥ 60 (High+)", "≥ 80 (Critical)") and date ("Today (UTC)", "Past 7 days"). Columns:
Severity, Flag type, Signal, Session, Bucket date, Flags, Status, Updated. Select a row to open the alert. **In this
draft "Past 7 days" shows the alerts of a single day (KD-16).**

**The bell.** The bell in the top bar shows the number of new alerts (also shown on "Alerts" in the sidebar, refreshed
every minute) and up to five recent ones. "View all alerts" opens the queue.

**Alert page.** The severity with its band, the flag type and the status; the signal, session and bucket date.
"Summary": severity out of 100, number of flags (AI and Watchlist), and "Last emailed at" a band, or "Not yet emailed".
"Triage log": created, updated, acknowledged and resolved (by whom and when, in UTC) and the resolution note. "Flags":
each flag with its severity, source (AI or Watchlist), confidence, time, an excerpt of the post, its author and
platform, and the matched terms; "Load all" shows every flag.

**Triage (Analyst and above).**

- **Acknowledge** (new alerts): you have seen it and are looking into it. Your name and the time are recorded.
- **Resolve**: action was taken. Add a "Resolution note" ("What was done?"); it appears in the triage log.
- **Dismiss**: not actionable. "The flag rows are preserved but the alert leaves the triage queue."

Resolved and dismissed alerts cannot be triaged again. Read the flags before deciding: the AI's judgement can be wrong,
and its scores are not equally reliable for every group (section 2.4, rule 3).

**Alert emails.** When an alert reaches severity 40 or more, an email goes to the notification list (or to a
watchlist's own addresses). It gives the severity, flag type, date, number of flags, the signal or session and the
alert ID, and **no post text and no author**. Another email follows only if the alert moves to a higher band. In this
draft, duplicate emails are possible (KD-09).

## 4.7 Watchlists

**Who:** every role sees watchlists; Operators and Administrators manage them.

"Watchlists", "Org-wide keyword and regex rules that raise flags". Cards "Total", "Active", "Inactive". Columns: Name,
Flag type, Base severity, Status, Created.

**Create a watchlist.** Select "New Watchlist" ("Define keywords or regex rules that raise content flags at
ingestion."):

1. **Basics:** a name (required) and a description.
2. **Detection rules:** keywords ("case-insensitive substring matches") and regex patterns; at least one rule. An
   invalid pattern is refused.
3. **Classification:** the flag type (Hate Speech, Harassment, Incitement or Watchlist Hit) and the base severity
   (0 to 100; the band is shown). "Engagement and co-occurrence with other flags can add bumps on top of this baseline
   at runtime."
4. **Notifications:** email addresses for this watchlist's alerts; leave empty to use the platform's list.
5. **Status:** "Active" (when off, the rules are not applied).
6. Select "Create watchlist".

Rules apply to posts collected after the change. The row menu offers "Edit", "Deactivate" or "Activate", and "Delete"
(past flags stay in the alert history). Keep watchlists about topics and public harms, not about named private
individuals.

## 4.8 Analytics

**Who:** every role.

"Analytics", "Trends, insights, and data visualizations", for the last seven days:

- "Total Posts Analyzed"; "Avg. Sentiment Score" (from -1 to +1, with "Trending positive", "neutral" or "negative");
  "Active Keywords" ("Being tracked").
- "Sentiment Trends", with tabs "24 Hours" and "7 Days".
- "Platform Distribution", "Top Keywords" and "Overall Sentiment Distribution".

## 4.9 Reports

**Who:** Analysts, Operators and Administrators generate and download reports. You see the reports you generated;
administrators see all.

"Reports", "Generate and manage intelligence reports".

| Template | Content | You choose |
|:---|:----------|:---|
| Session Summary | "Comprehensive overview of a listening session including metrics, posts, and signals." | A session you started (administrators: any) |
| Signal Analysis | "Deep-dive analysis of a specific signal with related posts and trends." | A signal |
| Sentiment Report | "Sentiment analysis report showing positive/negative/neutral distribution." | A session you started (administrators: any) |
| Trend Report | "Report on trending topics and emerging signals over a time period." | A number of days, 1 to 365 |

Table: Report templates

**Generate.** Select a template ("Click to generate") or "New Report". In "Generate Report" choose the template, an
optional name, the format (PDF, CSV or JSON) and the session, signal or number of days; select "Generate". The report
appears under "Generated Reports" with its status (Pending, Generating, Completed, Failed), format, date, size and
session. The refresh button updates the list.

**Download.** "Download" is available once the status is "Completed". In this draft, a failed download shows no
message (KD-12).

Reports contain post text and authors' handles (section 2.4, rule 2). The platform protects the files it produces:
PDF reports print text as text, and in CSV files a cell that begins with `=`, `+`, `-` or `@` cannot run as a formula.
Downloads are recorded in the audit trail. PDF reports that list news articles do not yet show the news attribution
that the dashboard shows; it is to be added (A-05, F-07).

## 4.10 Deep Trace (preview)

**Who:** every role sees the page.

Deep Trace (author-network analysis) is a **Phase II** capability. It depends on author profiling, which is switched
off until the DPO approves it in the DPIA, and on platform terms that permit it (B-04).

The page is a **preview with static sample data**. It is not connected to the data the platform collects, and nothing
entered on it is stored. It is kept as it was delivered in Phase I, and **the page does not say that it is a preview:
its sample entries use the names of real public figures, with categories and illustrative "threat levels", and its
"Add Target" form and buttons (Configure Alerts, Sync Profiles, Pause Tracing, Archive Profile) appear to work but
store nothing (KD-01).** Its avatar pictures are loaded by your browser from an outside service, DiceBear, which
receives your network address. The sample entries are not information about those people. Do not use the page for any
work, and do not show it without explaining that it holds sample data. BeeSoft recommends labelling the page as a
preview, replacing the entries with fictitious ones without threat levels and disabling the inactive controls;
BeeSoft and the Product Owner decide (C-01, decision 4).

## 4.11 System

The System page is meant for administrators, to show the platform's status. **In this draft it shows fixed sample
values (every service "operational", fixed uptimes and resource figures) to every role and does not read the platform
(KD-03). It is not monitoring: never use it to judge whether the platform is working.** Section 5.6 says how the
platform's status is checked.

## 4.12 Account & security

**Who:** every role. Open it from the profile menu.

"Account & security", "Your profile, password and two-step sign-in".

- **Profile:** your name, email and role. Ask an administrator to change your email or role.
- **Two-step sign-in:** "On" or "Off", when it was set up and how many of the ten recovery codes are left.
  - "Set up": scan the QR code, enter the code, select "Turn on", then save the ten recovery codes shown once and select
    "I have saved them".
  - "Replace recovery codes": enter the current code from your app and select "Replace codes"; the old codes stop
    working.
  - "Turn off" (roles other than Administrator): enter your password and a current code.
- **Password:** at least 12 characters; not a common password or close to your name or email. Enter the current
  password and the new one twice, and select "Change password". Your sessions on every device end within the hour;
  sign in again with the new password.

# 5. Administrator guide

## 5.1 Responsibilities

Platform administrators (Administrator role):

- manage accounts and roles (joiners, movers and leavers) and reset two-step sign-in;
- review the audit trail every week and keep the evidence of the review (D-12);
- pass every data-subject request to the DPO and act only on the DPO's instruction (section 5.7);
- ask the server operator for anything that needs the server: settings, the monthly audit-chain check, erasure and
  retention commands (section 5.8).

Two-step sign-in is required for every administrator. Keep at least two active administrators, so that one can reset
the other. The **server operator** is the ITD or BeeSoft engineer with shell access to the server (D-07, D-12).

## 5.2 Users

"Users" opens "User Management", "Manage users and their roles". Cards "Total Users", "Active Users",
"Administrators". Search, a status filter, and the columns User, Role, Status, Last Login, Joined. The row menu offers
"View Details", "Edit User" and "Manage Roles".

**Add a user.**

1. Select "Add User". In "Create New User" enter the email (required), first and last name, a first password twice
   (at least 12 characters: the dialog and the server refuse shorter ones) and the role.
2. Select create. The user appears with status Active and last login "Never".
3. Give the user the first password through the agreed channel for first passwords. **The platform sends no email**,
   as the dialog says. Ask the user to change the password at first sign-in (Account & security).
4. A new administrator sets up two-step sign-in at the first sign-in.

**Edit or deactivate a user.** Open the user ("View Details"). "User Information" shows the email, names, role level,
when they joined, last login and "Two-step sign-in" (On or Off). "Edit" lets you change the email, names and "Active
Status". Switching "Active Status" off stops the account at once: it cannot sign in, and a session already open stops
working. The console does not delete accounts; deactivate them, so the audit trail keeps their history.

**Your own account.** You cannot edit, deactivate or change the roles of your own account in the console; another
administrator does it.

## 5.3 Roles and permissions

On a user's page, "Roles & Permissions" lists the roles with their level; "Manage" shows the actions:

- "Assign New Role": choose a role and assign it.
- "Set as primary": the primary role decides what the user can do.
- "Revoke role": removes it; it can be assigned again later.

The "Permission Level" text summarises the primary role. The server applies a role change at once; the console shows
the new role's menus after the user signs in again. The last active Administrator cannot lose the role.

| Module | Viewer (10) | Analyst (20) | Operator (30) | Administrator (40) |
|:---|:---|:---|:---|:---|
| Alerts | view | view, acknowledge, resolve, dismiss | as Analyst, and manage watchlists | as Operator |
| Analysis | view | view | view, create, edit | as Operator, and delete |
| Enrichment | view | view, enrich (switched off) | view, enrich (switched off) | view, enrich (switched off) |
| Flows | view | view | view, start, schedule, cancel flows and schedules | as Operator |
| Listening | view | view | view, create, edit | as Operator, and delete |
| Reporting | view | view, generate, export, download | as Analyst | as Analyst |
| Signals | view | view, enrich (switched off) | view, create, edit, activate, archive, enrich | as Operator, and delete |
| System | none | none | none | view |
| Users | none | none | none | view, create, edit, delete, manage |
| Audit log | none | none | none | view, export |
| Two-step sign-in | optional | optional | optional | required |

Table: Role matrix (permissions held in the database)

Grant the lowest role that lets the person do their job. Review the user list with
NITDA's user-access review owner at the interval NITDA sets.

## 5.4 Two-step sign-in resets

When a user has lost both the phone and the recovery codes:

1. Confirm the person's identity by NITDA's identity-check procedure for resets.
2. Open the user's page. Next to "Two-step sign-in: On", select "Reset" and confirm ("This removes ... authenticator
   app and recovery codes ... The reset is recorded in the audit log.").
3. Tell the user. If their role requires two-step sign-in, they set it up again at their next sign-in.

If no administrator can sign in (for example the only other administrator is away), the server operator runs
`bash dc.sh manage reset_mfa --email` followed by the user's address. If the administrator's password itself is lost,
the server operator runs `bash dc.sh admin-reset` for the platform's main administrator account, or Django's
`changepassword` command for another account (D-12).

## 5.5 Audit Log

"Audit Log", "Sign-ins and every change or export made in the platform. Kept for at least 12 months." Only
administrators see it.

**What is recorded.** Every sign-in step and sign-out, every change (create, update, delete) and every export or download: the
time (UTC), the user, the action, the outcome (success; failure; denied, meaning refused for lack of permission) with
the HTTP status, the target, the IP address and the browser. Reading a page is not recorded.

| Action | Meaning |
|:---|:----------|
| `auth.login` | Sign-in completed (success) or refused (failure) |
| `auth.logout` | Sign-out: the session revoked on the server |
| `auth.password`, `auth.mfa.verify` | Password step; two-step code step |
| `auth.mfa.setup_started`, `auth.mfa.enrol`, `auth.mfa.recovery_codes`, `auth.mfa.disable` | Two-step set-up, enrolment, new recovery codes, turned off |
| `auth.mfa.reset`, `user.reset_mfa` | An administrator reset someone's two-step sign-in |
| `user.create`, `user.partial_update`, `user.change_password` | Account created, edited, password changed |
| `user-role.assign_role`, `user-role.set_primary`, `user-role.revoke` | Role changes |
| `flows.initiate`, `flows.terminate` | Flow started, terminated |
| `flow-schedules.create`, `flow-schedules.run_now`, `flow-schedules.pause`, `flow-schedules.destroy` | Schedule actions |
| `alerts.acknowledge`, `alerts.resolve`, `alerts.dismiss` | Alert triage |
| `alert-watchlists.create`, `alert-watchlists.partial_update`, `alert-watchlists.destroy` | Watchlist changes |
| `reports.generate`, `reports.download` | Report generated, downloaded |
| `audit-events.export` | The audit trail exported |
| `data.erase_author`, `data.retention_purge` | Data-subject erasure; retention purge |

Table: Common audit actions

**Filter and export.** Filters: "User email", "Action (e.g. auth.login)", outcome (Success, Failure, Denied) and the
"From" and "To" dates; select "Apply". 50 events a page, with "Previous" and "Next". "Refresh" reloads. "Export CSV"
downloads the filtered events (file `sentinel-audit-` with the date and time); the export is itself recorded.

**Weekly review** (D-12). Filter and look at: outcomes "Failure" and "Denied"; sign-ins at unusual hours or from
unusual addresses; two-step resets and enrolments; changes to users and roles; exports and downloads (who took which
data); `data.erase_author` and `data.retention_purge`. Record the date, the period covered and anything followed up in
the audit review record.

**Protection.** Nobody can change or delete events through the platform. The database refuses changes, except one:
when a user account is deleted, the link from its events to the account is removed, every other detail unchanged. It
also refuses the deletion of events younger than 365 days. Events are kept for 400 days, then purged automatically.

**Monthly chain check.** Every 10 minutes the platform seals new events into a hash chain. Once a month the server
operator runs `bash dc.sh manage verify_audit_chain --seal`. The expected result is "Audit chain intact." and the
latest seal hash. The administrator records that hash, with the date, in the monthly service report (D-12), outside
the platform. "AUDIT CHAIN BROKEN" means events were changed, removed or inserted after sealing: treat it as a P1
security incident and follow D-12 ("Broken audit chain"); NITDA is told within 24 hours.

## 5.6 System status and monitoring

The console's System page shows fixed sample values and must not be used for monitoring (KD-03, section 4.11). The
server operator checks the platform's health with `bash dc.sh ps` (every service and its health), the availability
address `/api/v1/system/health/` (it checks the database; availability probes use it), `/health/` (it shows only that
the API process answers), the administrator-only status endpoint `/api/v1/system/status/` (the database, the cache,
the task queue and the BeeSoft Social API, below) and the backup status (D-12, "Monitoring"). Report problems to
BeeSoft's support contact, Ahmad Abbati Bako (+2347031015096, ahmadabbati@beesoft.com.ng), with the priority in D-12
(P1 4 hours, P2 24 hours, P3 5 working days).

**The BeeSoft Social API entry.** `/api/v1/system/status/` has one entry, `beesoft_social_api`, for the service through
which news, posts and AI analysis come. It comes from one request to the service's own status, which calls no
provider.

| Status | Meaning | What to do |
|:---|:----------|:----------|
| healthy | The service is configured and reachable, and every capability granted to the platform works. The entry lists each capability (enrichment shows as scraping "disabled") and the service's version | Nothing |
| degraded | The service answers, but a capability granted to the platform (news, social data or AI) is failing | Flows may end with fewer results or none. Report it to BeeSoft's support contact |
| unavailable | The service cannot be reached or did not answer properly | The server operator checks the server's outbound HTTPS to `social-api.beesoft.com.ng`; report it to BeeSoft's support contact |
| unhealthy | The service refused the platform's client key (or its address) | Report it to BeeSoft's support contact; flows cannot collect data meanwhile |
| unconfigured | `BEESOFT_SOCIAL_API_URL` or `BEESOFT_SOCIAL_API_KEY` is not set | The server operator sets them (section 5.8) |

Table: The BeeSoft Social API entry of the system status

Errors from the service are recorded in neutral words that name the BeeSoft Social API, never a provider. The worker's
log records each failed request with its request ID; give that ID to BeeSoft, which finds the same request in the
service's log.

## 5.7 Retention and data-subject requests

**Retention.** Collected data (sessions with their posts, articles, analysis, reports and alerts) is deleted when it
is older than the period the NITDA DPO sets. Until the DPO decides, nothing is deleted (the proposal is 180 days,
A-09). Once set, the purge runs every day at 03:00 UTC and is recorded as `data.retention_purge`. The server operator
sets the period (`DATA_RETENTION_DAYS`) and can preview a purge with `purge_collected_data --dry-run`.

**Requests from people about their data** (access, erasure, objection) are the DPO's to decide, under the NDPA 2023:

1. Anyone who receives a request passes it to the DPO at once. The DPO logs it with a reference.
2. The DPO identifies the author (platform and handle) and decides.
3. For erasure or objection, the administrator asks the server operator, in writing, to run the erasure for that
   platform and handle, first as a dry run:
   `bash dc.sh manage erase_author --platform twitter --handle HANDLE --dry-run` (or `instagram`).
4. The DPO checks the counts (posts, enrichment, reports) and confirms.
5. The server operator runs it for real, with `--suppress` to stop future collection of that author, `--reason` with
   the DPO's reference and `--requested-by` with the requesting administrator's email.
6. The administrator checks the Audit Log for `data.erase_author` and gives the result to the DPO.
7. The DPO answers the person. The command does not reach excerpts kept in signal summaries and narrative results, or
   copies in backups until they expire after 14 days (A-05, finding F-05); the DPO decides how to treat them. The
   BeeSoft Social API stores nothing, so it holds no copy.

The console has no erasure screen. The details of the procedure are the DPO's (D-06).

## 5.8 Settings that need the server operator

These are set in the server's settings file by the server operator, then applied with `bash update.sh`. Change them
only on the decision of the person named, and record the change (C-02 for changes to design, data or integrations).
D-07 (Technical Documentation) and D-12 describe each one.

| Setting | Effect | Decided by |
|:---|:----------|:---|
| `ENRICHMENT_ENABLED` | Author profiling (enrichment, Deep Trace back end). Off. The BeeSoft Social API also refuses enrichment: it is granted to no client key | NITDA DPO (DPIA) and Product Owner |
| `DATA_RETENTION_DAYS` | Retention of collected data; 0 keeps everything | NITDA DPO |
| `AUDIT_RETENTION_DAYS` | Retention of audit events: 400 days, never less than 366 | ITSA&G |
| `MFA_REQUIRED_ROLE_LEVEL` | Lowest role level that must use two-step sign-in: 40 (Administrator) | ITSA&G |
| `SENTINEL_AI_MODEL`, and per task `SENTINEL_AI_DISCOVERY_MODEL`, `SENTINEL_AI_SENTIMENT_MODEL`, `SENTINEL_AI_NARRATIVE_MODEL` | The AI model, named by the BeeSoft Social API's alias (for example `bsa-ai-1`; B-05 names the model behind each alias). A task's own setting wins over `SENTINEL_AI_MODEL`. Empty by default: the service then uses the default of the platform's client key (`bsa-ai-1`). Changed only after evaluation (`evaluate_ai --model`) and notice (A-01 clause AD-11; C-08 §6.1) | Product Owner; ITSA&G |
| `ALERT_NOTIFICATION_EMAILS`, `DEFAULT_FROM_EMAIL` | Who receives alert emails; the sender address | Product Owner |
| `BEESOFT_SOCIAL_API_URL`, `BEESOFT_SOCIAL_API_KEY` | The address of the BeeSoft Social API (`https://social-api.beesoft.com.ng` by default) and the platform's client key, which BeeSoft issues for each environment. The key is sent with the deploy kit (`deploy.sh --keys`) and never displayed. The platform holds no news, social data or AI provider key | BeeSoft (issues the key); ITD (outbound HTTPS to the address) |
| Email account | Which email account sends alert emails (NITDA's own in production) | Product Owner |
| Rate limits (`SENTINEL_AUTH_RATE`, `SENTINEL_MFA_RATE`, `SENTINEL_ANON_RATE`) | Sign-in and other limits | ITSA&G |
| `SENTINEL_BACKUP_AGE_RECIPIENT` | Backup encryption key (the custodian's public key), given at installation so that the first backup is already encrypted | ITD; backup custodian |
| `SENTINEL_TLS` | How HTTPS certificates are provided | ITD |
| `SENTINEL_NUM_PROXIES` | Number of proxies in front of the platform, so that the audit trail and the rate limits use the client's address: 2; 3 behind NITDA's load balancer (`SENTINEL_TLS` "off") | ITD |
| `DASHBOARD_CACHE_SECONDS` | How long the dashboard's and the Analytics page's figures are kept before they are computed again: 60 seconds (the same figures for every user) | ITD, with the Product Owner |
| Container sizes | Memory and CPU per service (when the worker's memory is raised, `SENTINEL_WORKER_MEMORY_SWAP` is raised above it) | ITD, from the load test (D-03) |

Table: Settings changed by the server operator

## 5.9 Administrator's routine

| When | Task | Where |
|:---|:----------|:---|
| Daily | Look at new and critical alerts and at failed or stuck flows | Alerts; Sessions |
| Weekly | Audit-trail review (section 5.5) | Audit Log |
| Monthly | Chain check by the server operator; record the latest seal hash | Server; monthly service report (D-12) |
| Monthly | Restore test of the backups by the server operator (D-12) | Server |
| At the interval NITDA sets (section 5.3) | Review accounts and roles; deactivate leavers | Users |
| On request | Two-step resets; data-subject requests through the DPO | Users; server operator |

Table: Administrator's routine

# 6. Known limitations of this draft (2 December 2026)

BeeSoft fixes these before UAT (C-01, section 5), except KD-01: the Deep Trace preview is kept as it is until BeeSoft
and the Product Owner decide otherwise (C-01, decision 4). KD-02, KD-07, KD-08 and KD-10, listed in C-01, were fixed
on 22 November 2026 and are described as fixed in this manual. The final manual (D-11) keeps only what is still open
then.

| Defect | What you see | Meanwhile |
|:---|:----------|:----------|
| KD-01 | Deep Trace is not labelled as a preview; its sample entries use the names of real public figures with illustrative "threat levels"; its controls appear to work but store nothing | Do not use the page |
| KD-03 | The System page shows fixed sample values to every role | Do not use it for monitoring; ask the server operator (section 5.6) |
| KD-04 | Dashboard "Dominant Sentiment", its breakdown and the trend figures are fixed; "Platform Coverage" is an estimate | Use Analytics |
| KD-05 | "Stop Flow" on the Flows page does not stop the flow on the server | Use "Terminate" on the session's page |
| KD-06 | The time-range selector in the top bar changes nothing | Ignore it |
| KD-09 | Duplicate alert emails are possible | Treat repeats as one alert |
| KD-11 | The empty Signals page says flows start from the dashboard | Flows start on the Flows page |
| KD-12 | Errors from "Enrich Signal" (among them its refusal while profiling is off) and report downloads are not shown | Do not use "Enrich Signal"; for a download, try again and report it if it continues |
| KD-13 | Lists show only the first 20 items (the Audit Log pages through all its events) | Report to an administrator any item you cannot reach |
| KD-14 | The platform filter on the Signals page has no effect | Open a signal to see its platforms |
| KD-15 | The "Engagement" figure on the Signals page is the relevance score multiplied by 100 twice | Do not rely on it |
| KD-16 | The alerts filter "Past 7 days" shows a single day | Use no date filter and read the bucket dates |

Table: Known limitations

\newpage

# 7. Training material

## 7.1 Training plan

Training follows A-02: users are trained in Month 5, before and during UAT, and the completion is reported in D-11.
Sessions take place on the UAT environment on NITDA's infrastructure, with the agreed UAT data. Before that
environment exists, staging may be used for demonstration only.

| Session | For | Duration | Objectives | Prerequisites |
|:---|:---|:---|:----------|:---|
| TS-0 UAT briefing | UAT testers | 1 hour | Know the UAT plan, the scripts and how to record results and defects (C-06) | TS-1 and the session for their role |
| TS-1 Foundation | Every user | 2 hours | Explain what the platform does and where it runs; sign in with two-step sign-in; find their way around; read the dashboard, signals, analytics and alerts; apply the rules in section 2.4 | An account; a phone with an authenticator app |
| TS-2 Analyst | Analysts (and Operators) | 2 hours | Triage alerts correctly and consistently; generate, download and handle reports; use AI results responsibly | TS-1 |
| TS-3 Operator | Operators | 2.5 hours | Run autonomous and directed flows, follow and terminate them; manage schedules and watchlists; understand alert emails | TS-1, TS-2 |
| TS-4 Administrator | Platform administrators | 3 hours | Manage users and roles; reset two-step sign-in; review and export the audit trail; handle data-subject requests through the DPO; know which settings need the server operator | TS-1 |

Table: Training sessions

Each session: one account per person in the right role, a trainer from BeeSoft and a NITDA co-trainer. Materials:
this manual, the exercise sheet (section 7.2), the assessment (section 7.3) and slides prepared from this material
before the training. The trainer records
attendance and results for D-11.

## 7.2 Hands-on exercises

| No. | Session | Exercise | Done when |
|:---|:---|:----------|:----------|
| E-01 | TS-1 | Sign in; turn on two-step sign-in (Account & security); save the recovery codes; sign out and in with a code | You reach the dashboard with a code, and "10 of 10 recovery codes left" shows |
| E-02 | TS-1 | On the dashboard, open a signal from the signal field and a post from "Recent Posts" | The signal page and the post on its platform open |
| E-03 | TS-1 | Find signals with negative sentiment on Instagram; open one; read its top posts and a related signal | You can say the signal's dominant sentiment and emotion and how it was discovered |
| E-04 | TS-1 | In the alert queue, show High and Critical alerts of the past 7 days; open one and read its flags | You can say why the alert was raised and its severity band |
| E-05 | TS-2 | Acknowledge an alert; resolve it with a note; dismiss another, giving your reason to the trainer | The triage log shows your actions; the dismissed alert leaves the "New" list |
| E-06 | TS-2 | Generate a Signal Analysis as CSV and a 7-day Trend Report as PDF; download both; open the CSV | Both files open; you can say where downloaded reports may be kept |
| E-07 | TS-3 | Run a directed flow with two keywords and a hashtag; follow it in the flow view; open its session | The session is "Completed" with posts; new signals exist |
| E-08 | TS-3 | Start an autonomous flow with two categories; terminate it from its session page | The session shows "Cancelled" |
| E-09 | TS-3 | Create a daily directed schedule; "Run Now"; pause it; delete it | The run appears under "History"; the schedule is gone |
| E-10 | TS-3 | Create a watchlist for a test keyword; run a directed flow on it; find the "Watchlist Hit" alert; deactivate the watchlist | The alert shows the matched term; the watchlist is inactive |
| E-11 | TS-4 | Create a Viewer account; change its role to Analyst; deactivate and reactivate it; reset a colleague's two-step sign-in | Each change shows on the user page and in the Audit Log |
| E-12 | TS-4 | Find last week's failed sign-ins and denied requests in the Audit Log; export them as CSV | The CSV holds the filtered events; the export is listed |
| E-13 | TS-4 | Tabletop: a person asks for their posts to be removed. Walk through section 5.7 with the DPO's form and a server operator's dry run | Each step, its owner and its record are named correctly |

Table: Exercises

## 7.3 Assessment

Each participant answers the questions for TS-1 and for their role, without the manual. A participant who does not
pass repeats the session's exercises and the assessment. Model answers follow each question.

**TS-1 Foundation (every user)**

1. Where does the production platform run, and what is staging for?
   *Answer: On NITDA's infrastructure in Nigeria. Staging is BeeSoft's server for testing and demonstration only; it
   never holds NITDA's live data.*
2. Which social platforms does the platform collect from today?
   *Answer: X and Instagram.*
3. What do you do if you lose the phone with your authenticator app?
   *Answer: Sign in with a recovery code, or ask an administrator to reset your two-step sign-in; then set it up
   again.*
4. How many wrong codes in a row lock the code step, and for how long?
   *Answer: Five; 15 minutes.*
5. Is the sentiment shown on a single post a finding about its author?
   *Answer: No. AI results are aids to reading. Use sentiment in aggregate; a person reviews every alert; never
   compare parties or groups on AI sentiment alone.*
6. Does the Deep Trace page show data the platform collected?
   *Answer: No. It is a preview of a Phase II capability with sample data only; its entries are not information
   about the people they name.*
7. What does the audit trail record?
   *Answer: Every sign-in step, every change and every export or download: who, what, when, from where and the
   outcome.*
8. A member of the public asks you to remove their posts. What do you do?
   *Answer: Pass the request to the NITDA DPO at once and do nothing else with it yourself.*
9. What is the minimum password length?
   *Answer: 12 characters.*

**TS-2 Analyst**

10. What is the difference between "Resolve" and "Dismiss"?
    *Answer: Resolve: action was taken, with an optional note in the triage log. Dismiss: not actionable; the alert
    leaves the queue and its flags are kept.*
11. From what severity is an alert emailed, and what does the email contain?
    *Answer: 40 (Medium) and above. Severity, flag type, date, number of flags, signal or session and the alert ID; no
    post text and no author.*
12. When does the AI raise a content flag?
    *Answer: When it scores a post 0.5 or more for hate speech, harassment or incitement.*
13. Why can an Analyst not generate a Session Summary for a colleague's session?
    *Answer: Session reports are limited to the session's creator and administrators.*
14. A cell in a CSV export begins with "=". Will it run as a formula?
    *Answer: No. The platform neutralises such cells.*
15. Where may you keep downloaded reports?
    *Answer: Only in the storage location NITDA approves for downloaded reports, and only as long as needed.*

**TS-3 Operator**

16. What is the difference between an autonomous and a directed flow?
    *Answer: Autonomous: news is read and the AI proposes the keywords and hashtags to search. Directed: you supply
    the keywords and hashtags.*
17. How do you stop a running flow?
    *Answer: "Terminate" on its session page. (In this draft "Stop Flow" on the Flows page does not stop it on the
    server.)*
18. In which time zone do schedules run?
    *Answer: UTC.*
19. What does the overlap policy "Skip if running" do?
    *Answer: If the previous run is still running when the schedule fires, that run is skipped.*
20. Does "Enable enrichment" on a schedule collect author profiles?
    *Answer: No. Enrichment is switched off for the platform until the DPIA approves it; the option has no effect.*
21. What happens to past flags when you delete a watchlist?
    *Answer: They stay in the alert history; new posts are no longer checked against its rules.*

**TS-4 Administrator**

22. How does a new user receive the first password?
    *Answer: The administrator gives it through the agreed channel; the platform sends no email. The user changes it
    in Account & security.*
23. Can you deactivate your own account or change your own roles?
    *Answer: No. Another administrator does it.*
24. A colleague has lost both phone and recovery codes. What do you do?
    *Answer: Confirm their identity; open their user page; reset two-step sign-in; tell them to set it up at the next
    sign-in. The reset is recorded.*
25. How often is the audit trail reviewed, and how is its integrity checked?
    *Answer: Reviewed weekly in the Audit Log. Monthly, the server operator runs `verify_audit_chain`, and the latest
    seal hash is recorded in the monthly service report.*
26. How long are audit events kept, and can anyone delete them?
    *Answer: 400 days. Nobody can change or delete them through the platform; the database refuses the deletion of
    events younger than 365 days.*
27. Who sets the retention period for collected data, and who applies it?
    *Answer: The NITDA DPO decides; the server operator sets it.*
28. The chain check reports "AUDIT CHAIN BROKEN". What follows?
    *Answer: A P1 security incident under D-12: keep the evidence, NITDA is told within 24 hours, NITDA security leads
    the investigation.*

## 7.4 Training records

Attendance (name, unit, role, session, date, signature) and assessment results are recorded on the sheets in D-11
(Training Completion Report). The Product Owner confirms the completion in D-11.

## 7.5 Feedback on this draft

Reviewers send comments on this draft to the Desk Officer, giving for each: the section, the
text concerned, the comment and the reviewer's name and role. BeeSoft answers each comment and updates the manual for
UAT and for D-11.

# 8. Glossary

| Term | Meaning |
|:---|:----------|
| Alert | A group of content flags for one signal, one flag type and one day, with a severity from 0 to 100 |
| Autonomous flow | A flow that starts from news and lets the AI propose what to search |
| BeeSoft Social API | BeeSoft's integration service, through which the platform receives news, social posts and AI analysis; it stores nothing |
| Bucket date | The day an alert groups flags for |
| Content flag | A post scored by the AI as likely hate speech, harassment or incitement (0.5 or more), or matched by a watchlist |
| Directed flow | A flow that searches keywords and hashtags you supply |
| DPIA | Data protection impact assessment, approved by the NITDA DPO and filed with the NDPC |
| Enrichment | Collecting authors' profiles and threads; switched off until the DPIA approves it |
| Flow | One monitoring run: collection and analysis |
| Model alias | The name by which the platform chooses an AI model through the BeeSoft Social API, for example `bsa-ai-1`; an alias always means the same model |
| Recovery code | A one-time code that replaces the authenticator code once |
| Server operator | The engineer with shell access to the server |
| Session (listening session) | What one flow collected and analysed |
| Signal | A keyword or hashtag the platform follows |
| Two-step sign-in | Sign-in with a password and a code from an authenticator app |
| Watchlist | Keyword or pattern rules that raise flags on collected posts |

Table: Glossary

# 9. Inputs needed from NITDA

- The production and UAT hostnames (section 2.2).
- The approved storage location for downloaded reports (sections 2.4 and 7.3).
- The DPO's contact details and the NITDA security contact or service desk (section 2.4).
- The agreed channel for first passwords (sections 3.1 and 5.2).
- The identity-check procedure for two-step sign-in resets (section 5.4).
- The user-access review owner and the review interval (sections 5.3 and 5.9).
- The location of the audit review record (section 5.5).
- The NITDA co-trainer (section 7.1).
- Comments on this draft (section 7.5).
