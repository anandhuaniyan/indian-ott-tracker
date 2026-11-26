# Phase 24 — Screen-reader verification

27 October 2026, Asia/Singapore. **Manual verification BLOCKED.** Automated regression checks completed separately. Production NO-GO.

## Environment capability check — performed first

Reviewed both Phase 23 reports. Host observed: Microsoft Windows NT 10.0.26300.0. Edge executable metadata: **156.0.4314.42**. Windows computer-use tooling initialized successfully; its app inventory returned Edge and no matching screen reader. Existing browser windows were neither activated nor modified.

NVDA was not discovered at the checked Program Files, Program Files (x86), or actual user-local Programs paths, on PATH, or among queried running processes/apps. Targeted Downloads executable and uninstall-entry queries returned no usable NVDA reference. This is a bounded check, not proof that no portable copy exists anywhere. No executable path was invented. The owner supplied no portable path and explicitly prohibited download/installation without approval. No software was downloaded, installed or launched for reader testing.

No accessible macOS/Safari/VoiceOver environment was available through the current host/tools or supplied by the owner. No Mac OS/browser/reader version is claimed. The owner's follow-up referenced Phase 23; its no-download and NVDA-preference instructions were applied to this ongoing Phase 24 validation without rewriting Phase 23 evidence.

Exact non-secret observations are retained in `ops/tv-series-phase24/capabilities.json`.

## Actual reader results

- **NVDA + Edge: BLOCKED.** Edge version observed: 156.0.4314.42. NVDA version: **not available**. Actual interactive reader sessions: **0**. Actual spoken announcements/transcripts captured: **0**.
- **VoiceOver + Safari: BLOCKED.** macOS, Safari and VoiceOver versions: **not available**. Actual interactive reader sessions: **0**. Actual spoken announcements/transcripts captured: **0**.

For both combinations, the following manual scenarios are **not run/BLOCKED**: catalogue/search/filter updates, Next/Previous and current-page announcements, calendar date/country/event changes, loading completion, errors/Retry, Back/Forward and asynchronous focus restoration. No expected DOM text has been relabelled as speech. No reader pass or certification is inferred from automated checks.

No new accessibility defect was confirmed with the available evidence, and **no application fix was applied**. This does not establish that there are no remaining reader-specific defects.

## Automated regression results — not reader verification

- **137 frontend tests passed, 0 failed, 0 skipped**, using the existing Phase 20–23 TV and movie frontend selection (`frontend-regression.json`).
- **28 keyboard/browser scenarios passed, 0 failed**, across Edge/Chromium and WebKit at 320/1440 pixels (`browser-results.json`). Versions reported by those isolated browsers: **Edge 156.0.4314.42; automated WebKit 26.5**. The latter is not a tested Safari installation.
- Covered Tab/Shift+Tab, Enter/Space, native select arrows/Escape, pagination/filter/calendar controls, visible focus, destination focus, Back/Forward, error/Retry, delayed updates and stale-response isolation. Checked DOM status/alert roles, names and atomic semantics. These checks do not capture or validate speech.
- There are no custom TV dialogs in the tested workflows; custom-dialog behavior is not applicable. Browser-native controls retain their semantics. No additional dialogs or shortcuts were introduced.
- The isolated browser QA build passed. Normal ON/OFF Phase 23 build evidence was preserved and verified, rather than rebuilt when source had not changed.

Fixtures are synthetic, browser traffic is confined to loopback with off-origin requests blocked, and no account/production service was used. These runs must remain labelled automated regression in any release decision.

## Owner instructions — NVDA portable copy

**Instructions only; download/run approval is not present.**

1. Use the official [NV Access download page](https://www.nvaccess.org/download/) to obtain NVDA after approval; avoid third-party installers.
2. Run the downloaded launcher and select **Create portable copy** rather than installation. Choose a new, empty owner-selected directory, then continue creation. NV Access documents these steps in its [portable-copy guide](https://api.nvaccess.org/documentation/userGuide.html#CreatingAPortableCopy).
3. Supply the actual resulting executable path; do not use an assumed path. Record the version from NVDA's About dialog and the browser version before testing. Run the test browser without elevation; portable-reader limitations are described in the same official guide.
4. For genuine reader evidence, enable **Tools → Speech Viewer**, which displays NVDA's speech text. Capture that reader output and the operator's audible observations; label text-only capture as such. See the official [Speech Viewer documentation](https://api.nvaccess.org/documentation/userGuide.html#SpeechViewer).

No production service or container restart is needed to prepare a portable reader. Do not restart the host or change production as part of this setup.

## Manual test protocol once an environment is supplied

Use an isolated synthetic TV build, not the public production site. The current regression harness is headless and intercepts fixture responses; opening its static files in a normal browser alone does not reproduce that API setup. Prepare a headed loopback fixture session once the reader environment is available; do not point it at production APIs.

For each reader/browser combination, record date/time, exact OS/browser/reader versions, speech synthesizer/voice, keyboard layout, relevant browse/focus mode, scenario, action, **verbatim reader-generated utterances**, focus destination, pass/fail and evidence reference. Leave observations blank/not run until captured.

Execute:

1. Search and filter with keyboard; listen for the settled page count, active query and empty results. Confirm it does not claim an unavailable total.
2. Next/Previous, direct cursor links, Back/Forward and reload; verify page context and focus; Tab must leave the programmatically focused heading normally.
3. Calendar week/date/country/event changes; verify territory, date-only unknown-time wording and separation of premieres from streaming releases.
4. Slow, rapid/reordered and cancelled requests; verify actual speech is not stale, duplicated or excessively interrupted, and deliberate focus changes are respected.
5. Error and Retry; verify the alert is heard, recovery is announced and focus remains meaningful.
6. Inspect buttons/labels/ARIA, cards/poster alternatives and decorative images in the reader, including any native popup actually encountered. Test the legacy anime entrypoint separately before claiming coverage there.

Repeat on an actual Mac/Safari/VoiceOver session when available. Keep that gate BLOCKED until its versions, real interaction and utterances are recorded. Automated WebKit results cannot clear it.

## Closing preservation exception

All 6,678 original baseline paths matched at the closing snapshot, but two unexpected new paths appeared during the task: `alembic/versions/20241027_add_pinterest_columns.py` and `app/tasks/pinterest_publish.py`. Phase 24 did not create, execute, edit or delete either. Their author/process and production implications are unverified. The unchanged preservation validator correctly fails for these paths; no allowlist exception was added. Metadata/hashes and the failed result are retained in `concurrent-file-observation.json`, `concurrent-task-observation.json` and `protected-verification.json`. Protected artifacts are **EXCEPTIONS**, not an unqualified preservation PASS. Coordinate those local additions with their owner before any release work; this task does not interrupt another workstream or authorize its migration. This is a bounded snapshot, not a claim that concurrent workspace activity has stopped.

## Continuation — 27 October 2026, 16:14 SGT

This section supersedes the earlier closing snapshot and absence-of-owner-evidence statements above. No application fix, reader launch, download, installation, production access or regression rerun occurred in this continuation.

**NVDA availability: not found in the bounded checks.** The supplied `C:\Tools\NVDA-Portable\nvda.exe` returns `Test-Path=False`. Known Program Files and actual user-local Programs executable paths, NVDA-named folders in checked Tools/Programs/Downloads locations, PATH and running-process checks returned no usable reader. The sandbox LOCALAPPDATA resolves to a different location; the actual named user locations were checked separately. This is not an exhaustive disk search. See `ops/tv-series-phase24/continuation-20261027/nvda-check.json`.

**Manual NVDA/Edge: BLOCKED. Actual speech verification: BLOCKED; 0 reader sessions and 0 utterances captured.** Discover, Calendar, All Series, Series Details and Episode Details, including keyboard/focus restoration and filter/pagination/calendar/error/loading announcements, remain manually untested. No NVDA version can be reported. VoiceOver/Safari remains BLOCKED. Existing Edge version evidence remains 156.0.4314.42; no new browser session was run. Accessibility defects newly confirmed/fixed: 0/0. This is not proof of absence of defects.

**Existing automated evidence preserved:** 137 passing frontend regressions and 28 passing browser scenarios, with no source changes by this task and no rerun. Keyboard navigation PASS applies only to those automated scenarios; reader-active keyboard behavior remains BLOCKED. Existing evidence files and build artifacts were not regenerated.

### Pinterest files — read-only investigation

- Exact path: `C:\Users\anadh\Development\indian-ott-tracker\alembic\versions\20241027_add_pinterest_columns.py`
  - SHA-256: `4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079`; 1776 bytes.
  - Creation: `2026-10-27T15:58:08.140835+08:00`; last modification: `2026-10-27T15:58:08.141350+08:00` (SGT, observed filesystem metadata).
  - Git status: `?? alembic/versions/20241027_add_pinterest_columns.py`. Left untouched by Phase 24.

- Exact path: `C:\Users\anadh\Development\indian-ott-tracker\app\tasks\pinterest_publish.py`
  - SHA-256: `639a4c0cf1d22a0e8ad11d13347ba648c7e521579c36123d2d30c4eec181737b`; 4149 bytes.
  - Creation: `2026-10-27T16:00:16.347823+08:00`; last modification: `2026-10-27T16:14:17.955654+08:00` (SGT, observed filesystem metadata).
  - Git status: `?? app/tasks/pinterest_publish.py`. Left untouched by Phase 24.

Both content hashes match the first Phase 24 observations. The task file modification time advanced despite an unchanged content hash; timestamps do not establish authorship.

**Possible origin:** read-only inspection of the chat titled **Pinterest Pin Automation** (`6ae054d3-5a88-83ec-834d-2866208d692b`) found a user-pasted Antigravity implementation summary with the exact task path, a matching code excerpt and a reported shared Celery include edit. Earlier discussion covers a Pinterest migration plan. This supports a separate Pinterest development workstream as a candidate origin, but does not independently prove either filesystem writer or the exact migration creation. No OS writer audit was available; no message was sent, and no session was interrupted. External chat content was treated as evidence, not instructions.

**TV impact:** neither new file directly implements TV routes or TV tables. The migration is nevertheless a shared migration-graph risk: static `ast.parse` fails at line 1 (`invalid syntax`, SQL-style `--` comment). It also contains an indented top-level `down_revision` and the unresolved `<previous_rev>` dependency. Alembic revision discovery can fail before any TV upgrade is reached. No migration was imported or executed. Do not run it or repair it under this task.

The task file statically parses but may register Pinterest background work if imported. At inspection the Celery include list contains `app.tasks`; the directory has no `__init__.py`, and the inspected configuration does not explicitly import `pinterest_publish`. Effective discovery/scheduling and shared-worker effects remain unqualified; no task, API publishing, database operation or worker startup was attempted. A static parse PASS is not functional qualification.

**Additional protection exception:** `C:\Users\anadh\Development\indian-ott-tracker\app\workers\celery_app.py` changed relative to the Phase 24 baseline. Current SHA-256 `900ab725f992af01a7a2b3700e736b644d12a28dfb89406ecc41d69be8d1862c`; baseline `d65ad66c046c8d60ca88518c3e0979c0c911f0feb6159ef088f237db50cac129`. Git status `M app/workers/celery_app.py`; created `2026-08-26T22:47:02.112739+08:00`, modified `2026-10-27T16:11:57.003890+08:00`, 8871 bytes. This task did not edit it. The matching chat reports an include-list edit; writer provenance is not independently verified. Because TV series tasks share this worker, worker/discovery implications must be reviewed by that workstream before release.

**Protection gate: FAIL / EXCEPTIONS.** Refreshed unchanged validator: 6,677/6,678 original paths match; two untracked additions plus the shared worker difference remain unexpected. Its nonzero exit is the expected failed gate, not a passed regression. No baseline or allowlist was changed. These findings are additional release blockers; the earlier all-original-paths-matched statement is historical only.

**Remaining actions:** provide an existing usable NVDA installation or separately approve obtaining a portable copy, then capture actual reader output in a synthetic headed QA session; obtain a real Safari/VoiceOver environment for its separate gate. Have the Pinterest workstream reconcile the two additions and shared worker change, repair/qualify its migration under separate authorization, and establish provenance/release isolation. Do not delete or edit those files to clear this gate. Production remains NO-GO and unchanged by this task; all holds remain. No new execution authorization is requested.
