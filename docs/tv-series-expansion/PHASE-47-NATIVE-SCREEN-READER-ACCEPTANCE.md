# Phase 47 — Native screen-reader acceptance

28 October 2026. **BLOCKED. Native acceptance was not performed.**
Narrator and Edge executables exist, but this session cannot independently
observe Narrator's spoken output. No usable NVDA/Speech Viewer or authorized
macOS/VoiceOver environment was identified. **Zero native reader sessions,
zero reader input actions, zero observed utterances.** Production unchanged;
deployment remains **NO-GO**.

## Preflight and candidate safety

Read the Phase 42–46 reports, Phase 24 screen-reader protocol and Phase 38
accessibility findings. Inspected current TV navigation, Catalogue, Calendar,
Details, shared components/resource hooks and the retained synthetic build/test
configuration. No application or test implementation was changed.

Phase 46's candidate uses envDir:false, synthetic settings, owned loopback fixture
servers, service-worker blocking and off-origin request blocking. The browser
drivers provide synthetic API JSON; simply opening the static build in an
ordinary browser does not reproduce those interception/fixture safeguards.
Normal Vite configuration, the production site and live APIs must not be used
as a fallback. No server, browser context or application service was started.

Verified **63 retained build files** against the Phase 46 artifact manifest and
**293 frontend source paths** against its captured source hashes. Both match.
Candidate manifest SHA-256:
`8778b337a2c87c7422d797efc2bb8ef35abcf071c01749a26f59c567cdd97ccf`.
This identifies the retained synthetic candidate; it is not native acceptance.

## Environment inventory and native capability

- OS: **Microsoft Windows 11 Home, version 10.0.26300, build 26300, 64-bit**,
  read from local OS inventory. The sandbox initially denied CIM access; the
  read-only query succeeded through the execution permission mechanism. No
  hostname, serial number, credential or unrelated personal file was collected.
- Narrator: `C:\Windows\System32\Narrator.exe` exists, on-disk product version
  **10.0.26100.8972**. It was not launched; a running reader/About version,
  voice, verbosity, reading mode and keyboard layout were not established.
  The reader file version is recorded separately from the OS build.
- Edge: executable exists, on-disk product version **156.0.4314.42**. Native app
  inventory reported Edge running with four windows. No existing window was
  selected, activated, navigated or controlled. No acceptance browser session
  was used, so this is an executable-version inventory rather than a test run.
- Chrome: conventional executable exists, on-disk product version
  **156.0.8078.48**; not launched or used.
- NVDA: not found at the checked Program Files, Program Files (x86), actual
  user-local Programs or previously supplied `C:\Tools\NVDA-Portable\nvda.exe`
  locations, in the relevant app inventory, or on PATH. This is a bounded check,
  not proof that no portable copy exists anywhere. No Speech Viewer was opened.
- Firefox: not found at the checked conventional Program Files path or on PATH;
  no exhaustive disk search or installation was attempted.
- Safari/VoiceOver: no authorized macOS host/session was identified. Automated
  WebKit is not Safari with VoiceOver and cannot supply this evidence.

The computer-use skill was consulted and its prescribed `@oai/sky` initialization
and `list_apps()` call succeeded. **Native window control is available**; the
blocker is not an assumed lack of UI tooling. Relevant inventory was filtered
to app names/running status/counts without capturing window titles or contents.
The supported API returns window screenshots/accessibility text and accepts UI
input; it exposes no reader-generated speech/audio output. Enabled tool metadata
also supplied no system-audio observation channel.

No Narrator utterance log or independent human observation was available. With
NVDA/Speech Viewer unavailable in the checked locations, there was no established
reader-generated text channel either. DOM/UI Automation text, ARIA inspection,
focus coordinates, TTS-generated expectations or screenshots cannot establish
what Narrator actually said. The reader was therefore **not started** and no
global reader hotkey, speech setting, installation or recording helper was used.

## Scenario matrix

All entries below are **BLOCKED / NOT RUN**. Expected behavior is a test target,
not a quoted or inferred observation. Input was NONE; observed speech, actual
focus, reader/browser versions used and retest results are unset/not run.
The machine-readable matrix records these fields per scenario in
`ops/tv-series-phase47/scenario-matrix.json`.

1. **Discovery navigation:** hear meaningful page headings, landmarks and title
   links in logical order.
2. **Movie/TV switching:** hear the destination content type and meaningful
   selected/expanded navigation state.
3. **Country selection:** hear the control name/value and settled results for
   the selected country without stale territory information.
4. **Provider filtering:** hear the selected streaming service and updated result
   context after applying the filter.
5. **Language filtering:** hear language label/value and settled discovery/calendar
   filter context.
6. **Availability-status filtering:** hear selected TV status/help; understand the
   disabled Movie Expired capability. The deferred feature remains disabled.
7. **Search/title lookup:** hear query controls, results and correctly named title
   links; optional lookup failure must remain understandable.
8. **Loading announcements:** hear current loading context with no stale or
   excessive duplicate announcements while synthetic requests are held.
9. **Empty results:** hear no-result context and useful recovery advice without
   a fabricated total.
10. **Error announcements:** hear the synthetic error, Retry affordance and recovery
    with meaningful focus.
11. **Pagination:** hear Next/Previous states and updated page context, with
    appropriate focus and understandable disabled boundaries.
12. **Back/Forward:** hear restored route/filter context with meaningful focus.
13. **Keyboard focus management:** hear correct names/roles/states through a logical
    Tab/Shift+Tab and activation sequence without traps.
14. **Dropdown/disclosure/modal interaction:** verify native selects and TV
    navigation disclosure states, dismissal and focus. No dedicated TV modal
    was identified in the inspected source; do not invent a modal or mark its
    native acceptance passed. Exercise any dialog actually encountered later.
15. **Mobile accessibility:** use an authorized supported native touch/reader
    environment; hardware/mode applicability remains unverified. Desktop
    viewport emulation does not establish mobile AT acceptance.
16. **Supplemental season/episode navigation:** hear season/episode identity and
    context after selection, route changes and return navigation.
17. **Supplemental spoiler controls:** ensure hidden text is not read prematurely
    and reveal/hide state is understandable.

**Native totals: 0 passed, 0 failed, 17 blocked/unexecuted** (15 requested plus
two retained TV acceptance scenarios). No scenario was relabeled N/A to clear
the gate. Screen-reader announcements and reader-active keyboard/focus behavior
remain **UNVERIFIED**.

## Actual observations, defects and remediation

Actual observations are limited to OS/executable/app inventory, tooling capability,
candidate/configuration inspection and hash verification. No reader speech,
reader-active focus movement, browse/focus mode, native dropdown interaction,
mobile interaction or error/loading announcement was observed.

**Confirmed new accessibility defects: 0. Fixes: 0. Native retests: 0.**
This means no defect could be confirmed with the required native evidence;
it does not mean the candidate is defect-free. No speculative redesign, ARIA
change or unrelated repair was justified. Existing automated focus/keyboard
passes are retained evidence, not confirmation of native spoken behavior.

## Regression evidence and stop condition

The user explicitly instructed:

> If native assistive-technology testing is unavailable, document the blocker and stop rather than substituting simulated acceptance.

That stop condition was reached during capability qualification. **No frontend,
backend or browser suite was rerun in Phase 47.** No automated audit, accessibility
snapshot or simulated keyboard run was substituted. No fix occurred that would
require a new regression run. Existing tests and assertions remain unchanged.

Preserved **Phase 46 results**, not new Phase 47 executions:

- Frontend: **192 passed, 0 failed**.
- Backend: **196 passed, 0 failed, 0 skipped**.
- Browser: **136 passed, 0 failed**, including discovery/calendar and controlled
  in-flight lifecycle matrices.

Keyboard accessibility and focus management have **PASS for those retained
automated scenarios only**. Their native-reader acceptance is blocked. Do not
translate those historical passes into native acceptance or full accessibility
qualification. Candidate evidence records the baseline source and zero new test
executions explicitly; historical logs/manifests were not regenerated.

## Files and production safety

Only this report and `ops/tv-series-phase47/` evidence were added: opening hashes,
reviewed report references/hashes, OS and bounded executable inventory, native
capability findings, candidate evidence, unexecuted scenario matrix, protection
comparison and artifact manifest. No frontend/backend application or test source
was edited. Closing protection comparison covers **8,687 existing paths**.

Pinterest, shared Celery, authentication/recovery, protected migrations,
production Docker/environment files and historical development evidence remain
unchanged relative to this phase's opening capture. This does not clear the
separate historical ownership/security findings. Existing dirty work was
preserved; no reset/stash/checkout/staging/commit occurred.

No Docker command/resource action, database/API connection, production-site
navigation, credential/environment-file content access, reader launch, system
setting change, software installation, existing browser-window interaction,
second-PC setup, migration, service restart or deployment occurred. Hash checks
read bytes for integrity without exposing protected contents. Production
UNCHANGED describes task actions, not a production health/drift audit.

## Remaining blocker and Phase 48 recommendation

**Native acceptance remains BLOCKED**, including the Phase 24 manual acceptance
gate. Narrator + Edge, NVDA and VoiceOver are **NOT TESTED**. No release gate was
waived. Movie Expired stays formally deferred; PostgreSQL isolation remains
blocked; production deployment remains **NO-GO**.

**Phase 48: owner-observed Narrator + Edge acceptance on the hash-bound synthetic
candidate.** The existing Narrator installation avoids a new software-installation
step. Establish an actual human observer of the reader's output, or a separately
authorized reliable reader-output channel, before beginning. Prepare a headed,
loopback-only fixture session with production/off-origin access blocked; do not
open an unguarded static build or production page as a shortcut.

Record actual browser/reader versions, input/mode/voice, timestamp, action,
reader-generated words, focus destination and pass/fail for the matrix above.
Only reproducible native defects should prompt scoped fixes, new regression
coverage and same-reader retests. NVDA and genuine Safari/VoiceOver remain
separate combinations requiring usable authorized environments. Do not create
another automated-only phase to imply this manual gate has passed.
