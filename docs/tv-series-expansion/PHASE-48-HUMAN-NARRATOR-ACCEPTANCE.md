# Phase 48 â€” Human-observed Narrator acceptance

28 October 2026. **BLOCKED awaiting genuine human observations.** Environment
preparation **PASS**; Narrator + Edge acceptance **BLOCKED**. A dedicated guarded
Edge window and guided checklist are ready. No reader was operated or heard by
Codex. **0 native scenarios passed, 0 failed, 14 NOT TESTED.** Production
unchanged; deployment **NO-GO**.

## Current disposition — Computer Use retry investigation CLOSED

**PHASE 48 AUTOMATED TESTING: COMPLETE. COMPUTER USE NAVIGATION: BLOCKED. NATIVE NARRATOR ACCEPTANCE: BLOCKED / OUTSTANDING. FULL ACCESSIBILITY ACCEPTANCE: INCOMPLETE. PRODUCTION: UNCHANGED. DEPLOYMENT: NO-GO.**

This supersedes historical READY/PENDING browser-session notes below. No further sessions or Computer Use retries unless a supported URL-verification capability or diagnostic remedy becomes available. Original 14/14 Playwright scenarios and 28/28 engine checks are preserved; latest final validation is 248 passed, zero failed (201 frontend + 38 browser + 9 integrity). These are existing results, not rerun tests. Zero native speech scenarios verified. Current successor register: `ops/tv-series-phase48-computer-use-closure/release-blockers.json`; nine P1 blockers remain open.

## Environment verification

Read Phase 47 and inspected the retained candidate, fixture routing, source and
build hashes, request guards, controls, details and accessibility infrastructure.
Phase 46's **63 compiled build files** match its manifest; all captured frontend
source files match the retained candidate source. The existing application was
not rebuilt, edited or instrumented to change its announcements.

New dedicated tooling is `ops/tv-series-phase48/start.mjs` and `session.cjs`.
It imports the existing synthetic discovery, catalogue, route and calendar
provider/language fixtures. No live backend, database or Docker is used.

- The launcher passes a narrow Windows/runtime environment to its child. It
  loads no dotenv files and rejects credential/config environment keys. No
  production setting or profile is copied.
- A new HTTP server binds **127.0.0.1 on an OS-assigned port**. Host validation,
  GET-only handling, path confinement, no-store and restrictive CSP headers are
  active. Every API response is synthetic; unknown endpoints return synthetic
  errors. There is no proxy, outbound fetcher, database driver or provider client.
- A fresh ephemeral Edge context blocks off-origin HTTP requests/navigation,
  **all WebSockets**, service workers and downloads. CSP additionally restricts
  page connections/scripts/assets to the synthetic origin. External fixture
  listing links cannot reach their real destinations in this guarded context.
- Account features, advertising and analytics remain disabled by the retained
  build configuration; auth/me is an explicit synthetic signed-out response.
- The server supports reproducible six-second loading, empty results and a
  one-shot error followed by successful Retry. Reserved qa-* search words are
  test controls, not product search semantics. Ordinary search/provider/language
  filtering continues through existing synthetic fixture functions.

This confines the **test application session**, not the entire Windows host.
It does not install a firewall or claim that unrelated applications cannot access
production. Use only the dedicated guarded Edge window, not a normal profile.
Do not sign in, enter personal information or use unrelated application routes.

### Active human session

Guide URL: **http://127.0.0.1:62370/__qa/**.

The launcher opened this guide in a new visible Edge window. Browser version
reported by the launched instance: **156.0.4314.42**. Native Narrator version,
voice/mode and actual human use remain unreported. Phase 47 recorded Windows 11
Home build 26300 and Narrator executable product version 10.0.26100.8972; those
are prior inventory observations, not proof that the reader ran in Phase 48.

The session expires **28 October 2026, 10:59 UTC / 18:59 SGT**, or stops when its
dedicated Edge window is closed. It is intentionally left running for the human
test. Only its own browser/context, server and pending fixture timers are cleaned
up. No existing user browser window is controlled or closed. `session.json`
records the URL, version and expiry; a new startup may receive a different port.

## Environment smoke verification â€” newly executed

**12 passed, 0 failed** before opening the human window:

1. Synthetic catalogue renders.
2. Country/status controls produce the scoped synthetic result.
3. Pagination and actual browser Back/Forward work.
4. Empty fixture displays no-result context.
5. Error fixture and Retry recovery work.
6. Held request displays loading before results.
7. Movie discovery renders and Movie Expired remains disabled.
8. Synthetic title lookup/details render.
9. Calendar/provider fixture data load.
10. Off-origin navigation is aborted before network access.
11. CSP prevents external fetch.
12. WebSocket connections are blocked.

The external probe used a reserved `.invalid` hostname, not a production service.
These are **environment/browser smoke checks**, not native accessibility passes.
No automated snapshot or generated TTS output was used as spoken evidence.

Initial startup failed after its external-navigation probe caused a browser
error-page navigation to race the next local navigation. It did not open a human
window or access an external endpoint. Failure evidence is retained under
`initial-failure/` and historical startup-failure.json. Moving the probe to its
own disposable page resolved that harness issue; all blocking assertions remain.
The final successful startup is identified by smoke.json and session.json.

## Guided human acceptance checklist

The guide contains direct synthetic links, expectations and reproduction steps.
A parallel checklist is `ops/tv-series-phase48/HUMAN-CHECKLIST.md`. The actual
observations ledger is `human-observations.json`; its fields are deliberately
blank/null until reported by a human.

Use the dedicated Edge window at the guide URL. **The human**, if Narrator is
off, enables it with **Ctrl + Windows + Enter**; if it is already active, leave
it on. Navigate with Tab/Shift+Tab, Enter/Space and arrow keys as appropriate.
Listen at the tester's normal reader settings and record any mode changes.
Codex does not press the Narrator shortcut, listen on the tester's behalf or
invent utterances.

Before testing, report actual Edge/Narrator versions, voice/verbosity/reading
mode and input method. For each scenario supply:

`number â€” PASS / FAIL / NOT TESTED â€” actual words heard â€” focus or defect details`

Expected behavior below is semantic guidance, not a requirement for an invented
verbatim string or proof of an actual announcement. Every item is currently
**NOT TESTED**, with **human-reported actual announcement: not supplied** and
**defect: none reported**:

1. **TV discovery:** meaningful headings, landmarks and result links in logical
   reading order.
2. **Movie/TV switching:** understandable destination content type and navigation
   state using movie Discover and TV Series navigation.
3. **Country selector:** selected country and settled current result context;
   use IN then SG and Find series.
4. **Provider selector:** streaming-service label/value and updated context;
   use Netflix and Find series in the synthetic catalogue.
5. **Language selector:** language label/value and filtered result context;
   use English and Find series.
6. **Availability status:** selected TV status/help and result context; Movie
   Expired remains disabled rather than claiming unsupported evidence.
7. **Search/title lookup:** search Catalogue 0001, apply, then follow its internal
   details link; hear query/result/title context.
8. **Loading:** use the guide's six-second held request; hear current loading
   followed by settled results, without stale/excessive duplicate speech.
9. **Empty results:** use the empty fixture; hear no-result context and recovery
   advice without an invented count.
10. **Error/Retry:** use the one-shot error fixture, then Retry; hear error and
    meaningful recovery/focus. The guide's Reset fixture link permits repetition.
11. **Pagination:** hear Next/Previous states and page context with meaningful
    focus, including disabled boundaries.
12. **Browser history:** use Alt+Left/Right after filters/pages; hear restored
    context and meaningful focus.
13. **Keyboard focus:** logical order, correct spoken names/roles/states and no
    traps when tabbing and activating controls.
14. **Dropdown interactions:** understandable native select and TV navigation
    disclosure states, selection/dismissal and focus. No new modal was invented.

An asynchronous request asks the tester to begin with **items 1â€“3** and explicitly
confirm personal Narrator use and hearing its output. Batches are acceptable;
remaining items stay NOT TESTED. No response has been received at this capture.

## Actual announcements, defects, fixes and retests

Human observation **INCOMPLETE**. Narrator use by the human **UNCONFIRMED**.
Actual announcements **NOT AVAILABLE**. Native acceptance **BLOCKED**.

**0 reported/open accessibility defects, 0 fixes, 0 native retests.** This does
not establish that the candidate is defect-free. No targeted application fix is
justified without a report/reproduction. On a reported failure, preserve the
human's exact observation, reproduce where possible, make the smallest scoped
fix, add regression coverage and request the same human/reader retest. Do not
mark it resolved merely because an automated test passes.

## Regression results and evidence boundaries

No application code or existing regression test changed, so the full baseline
suites were **NOT RERUN**. Historical **Phase 46** results remain:

- Frontend: **192 passed, 0 failed**.
- Backend: **196 passed, 0 failed**.
- Browser regression matrix: **136 passed, 0 failed**.

New Phase 48 work has **12 passing environment smoke checks**, separate from
those historical counts and from the 14 human scenarios. Node syntax checks for
the new launcher/session tooling pass. No assertion or existing test was removed,
skipped, weakened or edited. A future application fix requires relevant fresh
regressions and native human retesting.

## Production safety and files

Task opening captured **8,697 existing file hashes**. Only new Phase 48 tooling,
checklist, pending observation ledger, report and evidence were written. Closing
protection.json records the comparison; no existing frontend/backend, Pinterest,
Celery, authentication/recovery, migration, production Docker/environment or
historical artifact was edited. Pre-existing development work was preserved.

No Docker operation/resource, production API/database connection, provider call,
credential-file content read, software installation, migration, second-PC setup,
production service restart, deployment or release-gate change occurred. No
Narrator setting was changed by Codex. The synthetic browser uses a fresh context
and narrow environment; the host's existing Edge sessions remain untouched.
Reading protected bytes for hash comparison does not load them into the runtime.

Generated browser temp/profile files are local test artifacts only. Mutable session
and observation state must not be mistaken for immutable acceptance evidence.
Production UNCHANGED describes this task's actions, not a production health audit.
Movie Expired remains formally deferred and PostgreSQL isolation remains blocked.

## Remaining limitation and Phase 49 recommendation

**Pause here for actual human observations.** Preparation has passed, but Phase
48 cannot be COMPLETE until the human genuinely uses Narrator/Edge, reports the
mandatory scenarios, and any defects pass same-reader retest. No simulated speech,
DOM inspection or automated keyboard result substitutes for that condition.

**Phase 49 should be driven by the observed outcome:** remediate/retest confirmed
native defects if any are reported; if all mandatory scenarios genuinely pass,
consolidate the native acceptance evidence and reassess remaining independent
security, isolated-QA, migration/rollback, backup/restore and release gates.
Do not start another automated-only accessibility phase while human observations
are missing. Deployment remains **NO-GO**.


## Continuation â€” guarded session verification, 28 October 2026

The owner now authorizes autonomous accessibility verification where possible,
without substituting simulated output for Narrator, and requests restoration of
trusted browser URL verification before further native acceptance. No further
human-observation request was sent. The earlier 14 native NOT TESTED entries and
12 environment smoke passes remain historical; this diagnostic continuation
executes none of those scenarios.

**BROWSER SESSION ACTIVE; WINDOW IDENTITY VERIFIED; current browser URL
verification FAIL/unavailable; COMPUTER USE BLOCKED.** This is not expiry.
At 10:25:10 UTC the original node.exe process 23184 was alive, matched the Phase
48 session.cjs command, and owned the listener specifically at 127.0.0.1:62370.
The exact expected endpoint http://127.0.0.1:62370/__qa/ returned HTTP 200,
no redirect, the expected guide marker and restrictive CSP. These are server
endpoint observations, not proof of a browser tab's current URL. The configured
session expiry remains 10:59:21 UTC / 18:59:21 SGT.

Read-only process/window correlation independently establishes that Edge process
37772 is a direct child of that QA process and its main-window handle is
110300290, exactly matching the native window inventory. The window title was
used only to locate a candidate; title, screenshot and process name were not
used to infer URL identity. This rules out an expired server and an uncorrelated
window as explanations at capture time.

Sanitized browser flags show the existing ephemeral Playwright profile uses
remote-debugging-pipe and has no remote-debugging-port. The QA URL does not
appear in launch arguments, which cannot establish the current tab URL anyway.
The supported browser-provider inventory exposes only iab and mcpapps; it does
not expose this Edge session. No pipe was intercepted, debugger enabled, port
opened, profile copied, connector setting changed or new browser launched.

The original Computer Use result explicitly refused capture because it could
not determine the current Windows browser URL confidently enough to enforce
policy. **The fail-closed boundary is confirmed; the underlying URL-extraction
root cause remains UNCONFIRMED.** No diagnostic identifies whether the internal
extractor failed because of UI Automation availability, browser integration,
address-bar state or another condition. Missing URL information in the available
process/connector metadata is a limitation, not proof that debugging-pipe mode
caused the security refusal.

The launcher source still matches its preparation manifest, and the server's
loopback bind/CSP remain verified. The browser's currently active tab URL and
live context-route attachment cannot be independently read back, so full current
browser isolation remains **UNVERIFIED**, rather than being inferred from static
session.json flags. The old session-stopped.json timestamp is 09:28:15 UTC from
the first failed startup, earlier than the current process creation at 09:29:02;
it is not evidence that this successful session stopped. Neither stale READY
metadata nor the old failure artifact was treated as live state.

Read-only evidence: session-verification-diagnostics.json,
browser-process-diagnostics.json, window-owner-diagnostics.json and
session-verification-summary.json in ops/tv-series-phase48/. The prior report is
preserved as report-before-session-verification.md. One supported read-only state
capture may be attempted on the correlated existing window; any repeated policy
refusal ends Computer Use without alternate input/capture methods. Unless that
capture establishes trusted URL identity, readiness remains blocked.

No Narrator operation, keyboard/mouse input, browser navigation, accessibility
scenario execution, source fix, production access, Docker action or replacement
session occurred in this continuation. No host/browser security or accessibility
setting was changed. Native acceptance remains BLOCKED and deployment NO-GO.

**Smallest safe recovery:** restore trusted current-tab URL metadata through the
supported Computer Use/browser integration for the existing correlated window.
Do not enable debugging, attach an undocumented transport, disable verification
or create a replacement under this scope. If supported metadata cannot be
restored, stop testing; any subsequent guarded relaunch needs explicit scope
and must not be performed silently. No repeated human-observation request is
required to diagnose this URL-verification failure.


### Supported verification restored â€” supersedes the provisional blocked state above

The single supported read-only `sky.get_window_state` attempt **succeeded**.
The returned native accessibility state identifies both:

- Edge Address and search bar value: `127.0.0.1:62370/__qa/`.
- Browser document RootWebArea value: `http://127.0.0.1:62370/__qa/`.

These are actual browser URL metadata from the matched existing window, not
inference from its title, screenshot, process name or page text. Evidence is
retained in `browser-url-verification.json` with the observed UTC time and window.
Computer Use accepted the read-only capture through its normal security path.
No input, activation, navigation, security change, debugger attachment, normal
profile or replacement session was used. No native Narrator test was attempted.

**Final diagnostic result: session ACTIVE; window identity VERIFIED; URL
verification PASS; session isolation VERIFIED within the original guarded
application-session boundary; Computer Use READY.** The matching document URL,
known parent/child/window identity, original unchanged launcher, owned loopback
endpoint, live CSP and previously passed guard probes support this bounded
isolation conclusion. This is not a host firewall claim or a new external
penetration test; no controls were disabled or reconfigured.

**Root cause remains UNCONFIRMED.** The earlier URL-extraction refusal is an
observed fail-closed event that did not recur. It was not expiry or a mismatch of
the correlated original window. No evidence establishes an internal extractor
bug or proves which condition changed. The existence of a debugging pipe/no
Edge browser-provider entry did not prevent the successful native supported
readback and must not be presented as the confirmed cause.

Smallest safe next step: resume the already-authorized automated accessibility
checks in this same verified guarded window, refreshing URL identity before
state-dependent actions. This recovery task performed diagnostics only. Native
Narrator acceptance remains BLOCKED on reliable actual-speech observation;
no repeated human-observation request was made. The original expiry at
10:59:21 UTC still applies; no extension or automatic replacement was created.
Production unchanged and deployment NO-GO.


## Automated verification resumption â€” 28 October 2026, 10:39 UTC

The owner explicitly resumes automated checks in the original guarded window;
no new profile or session is authorized. The same window 110300290 is present
and supported read-only capture again independently matches address-bar and
RootWebArea URL http://127.0.0.1:62370/__qa/. The exposed Raise action completed.
No security, accessibility or debugging setting was changed. Expiry remains
10:59:21 UTC / 18:59:21 SGT and is a hard browser-input stop boundary.

The preceding attempt encountered unavailable click geometry, unconfirmed input
outcomes and a physical-Escape stop reported by Computer Use. Those are tooling
observations, not confirmed application defects. No prior attempted input was
counted as a successful scenario. Native Narrator output remains unavailable;
no human-observation request is repeated. Actual resumed evidence and verdicts
are recorded in automated-scenario-results.json and automated-window-evidence.json.
At this progress capture no complete scenario or live-region DOM update has yet
been observed; all 14 remain pending/blocked, not passed. No regression test was
executed and no application fix was made. This progress note does not supersede
the requirement to record final outcomes or any later tool stop. Production is
unchanged and deployment remains NO-GO.


## Navigation verification recovery â€” 28 October 2026, 11:00 UTC

**Outcome: BLOCKED. Original session EXPIRED. No replacement was created and no browser interaction was attempted in this recovery.** This section supersedes earlier READY/progress statements for current session usability. The full 14-scenario suite was not repeated.

### Compared evidence and failure stage

The supported read-only capture in `browser-url-verification.json` accepted the original Edge window and guide URL at 10:28:57 UTC. Later saved captures in `automated-resume-evidence.json`, at 10:43:38.556 and 10:46:26.355 UTC, matched both the address-bar URL and document URL `http://127.0.0.1:62370/series/discover` in original window 110300290. These were accepted tool captures, not identity inferred from page title or screenshots.

The subsequent attempted transition to movies set the address bar to `http://127.0.0.1:62370/discover` while the document still identified TV discovery. That intermediate state proves address editing only. The next tool invocation combined Return with a refreshed window-state capture. Computer Use refused because it could not determine the current Windows browser URL confidently enough to enforce policy. It required stopping, and interaction stopped. No successful post-navigation capture exists. The available diagnostic does not identify whether Return or the following state capture triggered refusal. Accordingly, the failure stage is **UNKNOWN**: neither a completed navigation nor a redirect/history update is established. There is no evidence of a redirect, changed window identity or a confirmed application navigation defect.

The security refusal is confirmed; its underlying cause is **UNCONFIRMED**. URL timing, address-bar visibility, navigation completion, and an internal extractor limitation remain hypotheses. Earlier delayed snapshots do not prove a timing cause. Browser-control limitations were also observed separately (unavailable click geometry and unreliable focus/input outcomes), but cannot be attributed as the URL-refusal cause. No internal Computer Use security trace exposing that cause is available in the supported evidence. A debugging pipe and absence of a registered Edge browser provider constrain alternate attachment; neither establishes the root cause. No guard was bypassed or weakened.

### Expiration and recovery boundary

The current recovery clock read was 10:59:58 UTC, after the original lease expiration **10:59:21.266 UTC / 18:59:21.266 SGT**. `session-stopped.json` now records shutdown at **10:59:21.276 UTC**, consistent with the unchanged owner's timeout/shutdown implementation. The static `session.json` READY marker is historical, not a live-session guarantee. Expiry now prevents recovery; it must not be retroactively asserted as the cause of the earlier navigation refusal.

Current URL verification is FAIL (no valid live checkpoint), both navigation directions are BLOCKED, and Computer Use is BLOCKED. No attempt was made to revive the closed session, launch a profile, attach an unsupported debugger, change browser settings or perform native Narrator acceptance. Native acceptance remains BLOCKED.

### Regression and protection evidence

The previously launched isolated frontend run has now been read: `frontend-automated.json` records **192 passed, 0 failed; 15 suites passed, 0 failed**. This is newly executed Phase 48 unit/component evidence, not proof of the requested native-window round trip or screen-reader speech. Backend and browser suites were not rerun in this recovery. No application defect was confirmed or fixed; no regression tests were added. Navigation TV â†’ movies: BLOCKED; movies â†’ TV: BLOCKED. No full accessibility scenario is newly accepted here.

`navigation-recovery-evidence.json` records the lease/shutdown evidence and baseline hash comparison. No production service, credential, Docker resource or deployment operation was accessed or changed by this recovery. Historical evidence was preserved.

### Smallest safe next action / Phase 49

Obtain explicit authorization for a fresh time-bounded guarded synthetic session; the expired session cannot be reused. Do not resume the full accessibility suite first. Qualify one TV â†’ movies â†’ TV round trip with accepted URL/window checkpoints. Prefer an explicitly supported testing interface exposed through the existing owning Playwright controller in that newly authorized harness, retaining synthetic responses, credential exclusion and off-origin blocking. This would provide automated navigation evidence, not bypass Computer Use verification or establish native speech acceptance. If native Computer Use is required, obtain supported URL-extraction diagnostics before repeating its failing workflow. No new controller/session was implemented or launched here. Phase 49 may cover that tooling qualification; native acceptance and deployment gates remain outstanding. Production UNCHANGED; deployment NO-GO.

Baseline verification: 8697 existing paths checked; 0 changed; 0 missing. Details retained in navigation-recovery-evidence.json.


## One authorized replacement session â€” 28 October 2026, navigation qualification

The owner explicitly authorized one replacement. Historical session metadata, shutdown and smoke evidence were preserved in `ops/tv-series-phase48/expired-session-20261028/` before running the unchanged approved launcher once. It completed 12 environment smoke checks, zero failed; these startup checks are not the requested Computer Use round trip or native acceptance. No full accessibility suite was invoked separately.

New origin: `http://127.0.0.1:49360`; guide `/__qa/`. Expiry: **28 October 2026, 20:34:39.406 SGT** (12:34:39.406 UTC). Owner PID 35772 has direct Edge child 46416, whose main window handle 2429288 matches the returned Computer Use window. Read-only process evidence confirms an ephemeral Playwright profile and debugging pipe; no normal profile is used. See `fresh-window-owner.json`, current `session.json` and `smoke.json`. The launcher excludes credential/config inheritance, verifies all 63 retained build files, binds loopback, supplies synthetic-only routes, denies external requests/WebSockets and service workers, and enforces restrictive CSP. Isolation is VERIFIED within this guarded application boundary, not as host-wide firewall isolation. No production/Docker/database operation was performed.

At this checkpoint window identity is VERIFIED and session ACTIVE. URL checkpoints and both navigation directions remain PENDING; qualification remains BLOCKED until supported captures and both transitions succeed. Native Narrator remains BLOCKED. If Computer Use refuses URL verification, stop immediately; this progress record must not be interpreted as a navigation pass. No additional session recreation is authorized. Subsequent accepted captures and action outcomes will be saved to `fresh-navigation-evidence.json`. Production UNCHANGED; deployment NO-GO.


## Alternative Playwright automated accessibility â€” final evidence, 28 October 2026

**Automated outcome: PASS. Native acceptance: BLOCKED. Overall human/native Phase 48 remains incomplete.** This is a separately authorized automated test path, not recovery or bypass of Computer Use. The replacement Edge session's initial URL capture was refused after its minimized window was restored through supported controls. That turn stopped before any navigation. No Computer Use calls, Edge attachment, new guarded Edge session or changes to the active session were made during this alternative test task.

### Independent environment verification

The runner uses the existing Playwright installation, installed headless Chrome (Chromium engine), and existing WebKit runtime. The initial bundled Chromium executable lookup failed; no runtime was downloaded. The headless installed Chrome fallback uses an ephemeral test context, not a normal Chrome profile. A separate loopback HTTP server on an OS-assigned port supplies existing synthetic discovery/calendar/detail fixtures. It neither reuses the Edge session's origin nor controls its browser. No proxy, production API, DB driver, Docker operation, remote debugging attachment or credential file is involved.

The sanitized runner passes only SystemRoot/WINDIR/PATH/TEMP/TMP/TZ. The child rejects credential/config keys. The new local build uses envDir:false, publicDir:false, account/ads/analytics flags off and a same-origin API base. Dedicated source/build hashes are verified before launch. Host validation, GET-only handling, restrictive CSP, off-origin route aborts, blocked WebSockets, blocked service workers and download cancellation are retained from the reviewed synthetic transport. Negative off-origin and WebSocket probes pass in both engines and are blocked before delivery. This proves the test's bounded application isolation, not host-wide network isolation. The owned headless browsers and test server close in finally; the visible guarded Edge session is left alone.

Final run: 2026-10-28T11:16:34.097Z; isolated test origin: `http://127.0.0.1:62014` (closed on completion). Browser viewport: 375 Ã— 900. This task does not claim exhaustive responsive coverage or substitute for the earlier multi-width qualification.

### Fourteen-scenario results

Each scenario passed in Chromium and WebKit. The 14 logical scenarios correspond to **28 executions, 28 passed, 0 failed, 0 blocked**. Evidence names below are relative to `ops/tv-series-phase48/playwright-accessibility/`; each `<engine>-<id>.aria.txt` and `.png` captures the scenario's final state. `results.json` records before/after focus and URL; `<engine>.zip` retains the full trace including intermediate DOM states and inputs. ARIA snapshots are semantic observations, not spoken announcements.

1. **TV discovery: PASS / PASS (Chromium / WebKit).** Named discovery heading/form, searchbox, atomic polite live status. Evidence: `chromium-1.aria.txt`, `webkit-1.aria.txt`, matching screenshots and trace.
2. **Movie/TV switching: PASS / PASS (Chromium / WebKit).** Keyboard-activated movie link retains Discover link focus; TV disclosure/link returns focus to TV h1. URLs asserted both ways. Evidence: `chromium-2.aria.txt`, `webkit-2.aria.txt`, matching screenshots and trace.
3. **Country selector: PASS / PASS (Chromium / WebKit).** Country SG selected; URL and settled summary match; submit focus retained. Evidence: `chromium-3.aria.txt`, `webkit-3.aria.txt`, matching screenshots and trace.
4. **Provider selector: PASS / PASS (Chromium / WebKit).** Netflix selected; provider URL/summary match; submit focus retained. Evidence: `chromium-4.aria.txt`, `webkit-4.aria.txt`, matching screenshots and trace.
5. **Language selector: PASS / PASS (Chromium / WebKit).** English selected; language URL/summary match; submit focus retained. Evidence: `chromium-5.aria.txt`, `webkit-5.aria.txt`, matching screenshots and trace.
6. **Availability status: PASS / PASS (Chromium / WebKit).** Available Now selected; status URL/summary match; submit focus retained. Evidence: `chromium-6.aria.txt`, `webkit-6.aria.txt`, matching screenshots and trace.
7. **Search/title lookup: PASS / PASS (Chromium / WebKit).** Keyboard search, settled query summary, title activation and destination h1 focus. Evidence: `chromium-7.aria.txt`, `webkit-7.aria.txt`, matching screenshots and trace.
8. **Loading announcements: PASS / PASS (Chromium / WebKit).** Six-second synthetic delay: Loading results live text and aria-busy true, then settled summary and busy false. Evidence: `chromium-8.aria.txt`, `webkit-8.aria.txt`, matching screenshots and trace.
9. **Empty results: PASS / PASS (Chromium / WebKit).** No series found heading and zero-result live summary. Evidence: `chromium-9.aria.txt`, `webkit-9.aria.txt`, matching screenshots and trace.
10. **Error and Retry: PASS / PASS (Chromium / WebKit).** Synthetic alert and keyboard Retry; alert clears and stable results-heading focus survives. Evidence: `chromium-10.aria.txt`, `webkit-10.aria.txt`, matching screenshots and trace.
11. **Pagination: PASS / PASS (Chromium / WebKit).** Keyboard Next/Previous; cursor URL, page summaries and results-heading focus. Evidence: `chromium-11.aria.txt`, `webkit-11.aria.txt`, matching screenshots and trace.
12. **Browser history: PASS / PASS (Chromium / WebKit).** Committed SG filter then Back/Forward restores IN/SG values with meaningful button focus. Evidence: `chromium-12.aria.txt`, `webkit-12.aria.txt`, matching screenshots and trace.
13. **Keyboard focus: PASS / PASS (Chromium / WebKit).** Tab/Shift+Tab order across type/search/language, visible outline and no horizontal overflow at 375px. Evidence: `chromium-13.aria.txt`, `webkit-13.aria.txt`, matching screenshots and trace.
14. **Dropdown interactions: PASS / PASS (Chromium / WebKit).** Keyboard select value/state, described availability help, TV details disclosure open/close and summary focus. Evidence: `chromium-14.aria.txt`, `webkit-14.aria.txt`, matching screenshots and trace.

### Confirmed defect and targeted correction

**One confirmed application defect:** TV entry through global navigation left focus on BODY in both engines. Reproduction: open TV discovery, keyboard-activate the global movie Discover link, open the global TV disclosure and activate Discover. The former TvRouteFocus initialized its previous pathname to the current pathname and skipped the mount caused by returning from movies. It also limited eligible link origins to the TV frame.

`frontend/src/features/tv/accessibility.jsx` now distinguishes a direct initial POP load from client-side entry. On a client-side entry it focuses the TV destination h1 from the originating link/disclosure or BODY. Query-only edits still retain filter focus, and existing protection against stealing subsequently moved focus remains. Direct loads keep initial browser focus. Two new tests in `frontend/src/features/tv/Phase48.test.jsx` cover global entry and direct-entry behavior. The same browser reproduction passes in both engines; the movie-side checkpoint retains the meaningful Discover link, and returning to TV focuses its h1. No movie page, authentication, recovery or shared navigation implementation was changed.

Initial harness assertions read previous summaries before their intentional debounce, and initially invoked Back without first establishing the filter navigation's commit. Those are test synchronization failures: explicit URL/expected-message/selector-value waits now verify the actual completed states without weakening the expected behavior. Initial and intermediate results are retained separately. The original native-window URL refusal remains unexplained and is not claimed fixed by this application change.

### Regression, evidence and modifications

- Frontend unit/component suite: **194 passed, 0 failed** (the existing 192 plus two new regressions), recorded in `frontend-playwright-fix.json`.
- Synthetic browser suite: **28 passed, 0 failed**, covering all 14 scenarios in both engines. Syntax validation and isolated Vite build succeeded. Build emitted existing React Router use-client directive warnings.
- Backend tests: NOT RERUN; frontend-only fix. Historical Phase 46 196-pass result is not a new execution. Historical 136 browser checks were not rerun or removed; the new 28 are separate evidence.
- Evidence: `playwright-accessibility/results.json`, screenshots, semantic snapshots, per-engine traces and movie focus checkpoints; initial results under `playwright-initial-evidence/`; intermediate summaries; `playwright-initial-launch-failure.json`; `playwright-protection.json`; candidate hash manifest. No axe/full WCAG audit is claimed.
- Application source modified: only `frontend/src/features/tv/accessibility.jsx`; new dedicated regression: `frontend/src/features/tv/Phase48.test.jsx`.
- Local QA additions: `playwright-accessibility.cjs`, `run-playwright-accessibility.mjs`, copied isolated `build.mjs`, `qa.build.config.mjs`, `qa.html`, `qa-entry.jsx`, independent `browser-build/`, `playwright-candidate-manifest.json`, generated test/evidence files, and README instructions. This report was appended. The approved visible-session launcher, retained Phase 46 candidate and historical evidence were preserved.

Baseline hash verification checked all 8,697 pre-existing paths. Only the authorized TV accessibility source differs; none are missing. Protected artifacts are UNCHANGED. No production credentials were accessed; no existing resources or production services were modified, restarted or queried. No Docker, migration, installation, transfer or deployment was performed.

### Remaining acceptance and Phase 49 recommendation

Proceed to **Phase 49: consolidated readiness audit** using this fixed candidate and retained evidence. Keep native Narrator acceptance explicitly BLOCKED: zero genuinely observed speech scenarios, no screen-reader operation or captured speech. Automated live-region DOM changes and accessibility-tree names/roles cannot establish what Narrator speaks. The active visible Edge session continues to use its earlier retained candidate and must not be represented as having this new local fix. Any subsequent human qualification must use a separately verified candidate containing the fix. Keep independent security, isolated PostgreSQL/migration/rollback, backup/restore and owner release gates unchanged. Production UNCHANGED; deployment NO-GO.


## Fresh guarded-session navigation request â€” 28 October 2026, 20:50 SGT

**Qualification: BLOCKED at candidate preflight; no new session created.** This entry concerns the newly requested Computer Use round trip only. Historical automated accessibility results above remain historical and are not new native-window qualification evidence.

The previous session's shutdown receipt records `2026-10-28T12:34:39.415Z` (20:34:39.415 SGT), consistent with its scheduled expiry. At this investigation's 20:50 SGT checkpoint, that session had expired. Its existing metadata and evidence were preserved.

Read-only inspection of `ops/tv-series-phase48/session.cjs` confirms that candidate verification runs before the HTTP server or browser is created. It validates 63 Phase 46 bundle hashes and the 293 frontend-source hashes in Phase 46 `before.json`. A fresh independent hash comparison found all 63 bundle hashes intact but two source mismatches: `frontend/src/features/tv/accessibility.jsx` and `frontend/src/features/tv/components.jsx`. Exact expected and actual SHA-256 values are recorded in `ops/tv-series-phase48/navigation-preflight-20261028T1250Z.json`. The earlier entries document the Phase 48 focus fix; Phase 50 subsequently changed availability presentation. Thus the retained visible-session candidate does not represent the current implementation.

The launcher would fail its `Candidate source changed` assertion before browser creation. It was not executed merely to reproduce this deterministic assertion, and its pins were not changed. No browser was created; the one-session authorization was not consumed. Computer Use was not invoked. No starting or destination URL was captured, and no focus transition was observed. Neither navigation was attempted. This is a confirmed candidate-freshness blocker, not evidence establishing the cause of the earlier Computer Use URL refusal.

Static review found the existing loopback-only server, credential/config environment rejection, origin allowlist, WebSocket blocking, service-worker blocking and CSP intact. These are design/code findings only: isolation and window identity of a new session remain UNVERIFIED because no new session exists. New session expiry: NOT ASSIGNED. URL checkpoints: FAIL to establish (not attempted after preflight failure). TV to movies: BLOCKED. Movies to TV: BLOCKED. Native Narrator acceptance remains BLOCKED.

**Smallest safe recovery:** prepare and verify an updated synthetic candidate containing the authorized Phase 48 and Phase 50 changes, with a reviewed source/build binding for the visible-session launcher; retain all existing isolation checks and historical evidence. Do not simply suppress the freshness assertion or reuse the stale bundle as current evidence. Then create the single guarded session and perform only the requested separate-action/separate-capture navigation checkpoints. The earlier Computer Use URL-verification limitation remains unresolved and must still stop testing if encountered.

Only this report and the new diagnostic JSON were written for this request. No application source, protected artifact, launcher, historical evidence, production service, Docker resource or database was modified or accessed. No regression suite was rerun because no application correction was made. Production UNCHANGED; deployment NO-GO.


## Synthetic candidate reconciliation â€” 28 October 2026

**SOURCE DIFFERENCES VERIFIED; SOURCE/BUILD BINDING PASS; candidate READY for separately authorized guarded-session creation. No guarded session launched.** This readiness concerns the synthetic candidate only; native Narrator, Computer Use URL navigation qualification and deployment gates remain outstanding.

### Source provenance and review

Both changed files remain untracked in this checkout and `git log --all -- <path>` returned no commits for either. Consequently Git cannot supply their Phase 46 source text or establish authorship. No exact old source copy was recovered; a complete line-by-line historical diff is unavailable. The retained historical SHA-256 records do establish which revision of each file was tested. This limitation is not concealed by the successful tests.

- `frontend/src/features/tv/accessibility.jsx`: Phase 46 fingerprint `c1b8ba3b14752a13033e62f94ad80035f03175408ce15a0feb7c81d1bd79453b`; current `66f93ab9186f3250242a57c74f14fc30683c973ea9d7b1f306d79223ad01fb50`, exactly matching the Phase 48 tested candidate and Phase 50 candidate. The authorized Phase 48 correction distinguishes initial POP/direct entry from client-side entry and focuses the destination TV h1 without stealing focus on query edits or after the user has moved it. Code review found this limited to focus behavior; it does not add API/credential/network behavior. The two dedicated Phase 48 regression cases cover client-side global entry and direct-entry focus preservation. The retained Phase 48 194-pass and Phase 50 201-pass evidence are historical corroboration; fresh results are below.
- `frontend/src/features/tv/components.jsx`: Phase 46 and Phase 48 fingerprint `7c239775a07561adcd232ca4730af5dd307ccfe043bfa4d09e06ee04ff67fce0`; current `01be29e8daf330d22dc9f50413d3459df9165513f745ce5d4771e9034a2a602e`, exactly matching Phase 50's tested candidate. The Phase 50 authorized correction displays canonical availability labels and permits a supplied listing link only when both aggregate and offer establish Available Now, retaining URL sanitization and legacy-payload compatibility. It does not manufacture territory/provider/date/expiry evidence. Seven dedicated Phase 50 component cases and five canonical replay cases per browser cover these semantics. The corresponding Phase 50 report documents these changes and their original tests.

Reviewed implementation, matching retained fingerprints, requested correction scope and dedicated regressions support treating these as legitimate previously tested improvements, rather than refreshing pins solely because arbitrary changed code passes tests. Full comparison records and Git limitations: `ops/tv-series-phase48-reconciled/source-provenance.json`.

### Candidate binding and build inputs

All new files are in `ops/tv-series-phase48-reconciled/`. No Phase 46 bundle or original Phase 48 launcher was overwritten. The existing Phase 50 isolated build/test infrastructure was adapted to this separate directory. The visible session transport is copied from Phase 48 with its old candidate binding replaced by the shared strict verifier and new bundle directory; its credentials rejection, loopback binding, host/method checks, CSP, HTTP origin allowlist, WebSocket blocking, service-worker/download blocking, ephemeral Edge context, smoke checks and 90-minute lifetime are retained.

Final `candidate-manifest.json` SHA-256: **`b71657a830c1cf5da96061beb0dade23c63a71a7e33bc63482abbf8736f271e5`**. It contains **4335 file fingerprints**, including 295 source files, 3962 installed dependency files and 63 generated bundle files, plus package/lock, synthetic entries/configs, frozen availability replay fixtures and scoped tooling. Individual generated hashes are also in `bundle-fingerprints.json`. Exact tree inventory checks reject added/removed source, dependency and bundle files; required input, runtime version, path and hash checks reject incomplete or altered candidates. This is local integrity evidence, not a signed provenance claim or independent security acceptance; a host actor capable of replacing both code and its manifest remains a limitation.

Installed versions: Node v24.18.0; React/React DOM 19.0.0; React Router/DOM 7.18.2; Vite 6.4.3; Vitest 5.0.0; Rollup 4.63.0; esbuild 0.25.12; Playwright 1.62.1. All installed frontend dependency bytes are bound. Playwright package metadata fingerprint is recorded, but the entire external browser/runtime installation is not covered by the frontend manifest. No dependencies were installed or downloaded.

Two isolated Vite builds produced identical bundle hashes. Source and dependency bytes remained unchanged across the builds/tests. Environment files and public assets are disabled; TV enabled, account integration/advertising/analytics disabled, API base empty/same-origin. Build child inherits an explicit minimal environment. The compiled app contains broader application routes, so this is isolation enforced by the synthetic server/browser guards, not a claim that every compiled string is synthetic. The server never proxies requests to any backend. No production APIs, databases or Docker were accessed.

### Fresh validation and isolation evidence

- Frontend: **201 passed, 0 failed, 0 pending**, `frontend-reconciled.json`, including Phase 48 and Phase 50 regressions.
- Chromium/WebKit: **38 passed, 0 failed**, 19 per engine, `playwright-accessibility/results.json` at `2026-10-28T13:05:22.431Z`. These cover the retained 14 accessibility scenarios and five canonical availability contract replays in each engine. TV return focus is explicitly asserted on the Discover TV series h1, not merely non-BODY. Screenshots, ARIA snapshots, movie focus checkpoints and traces are retained. These observations do not represent Narrator speech or native Computer Use URL qualification.
- Isolation assertions passed in both engines: CSP self-only connection policy, POST rejection (405), invalid Host rejection (403), off-origin navigation aborted, external fetch denied and WebSockets blocked. Final counters: 102 synthetic API responses, 2 blocked external navigations, 2 blocked WebSockets. Requests to a reserved `.invalid` probe were blocked; no production probe was used.
- Candidate integrity: **9 passed, 0 failed**, including valid candidate plus eight synthetic manifest rejection cases (schema, runtime, removed trees, required input, changed source hash, omitted source, absent input and traversal). Tests do not mutate source/build files. Session/browser harness syntax checks passed; build emitted existing React Router directive warnings.
- Initial sandboxed browser attempt could not reach loopback (`ERR_NETWORK_ACCESS_DENIED` and EACCES): 19 Chromium scenario failures and subsequent isolation request failure, no WebKit execution. Preserved in `sandbox-denied-evidence/`; these are infrastructure failures, not suppressed application defects. The same guarded headless harness then ran with approved sandbox escalation for loopback access; no browser/network guards were relaxed. Final green results above supersede that attempt for candidate validation.
- Final green aggregate: **248 passed, 0 failed** (201 frontend + 38 browser + 9 integrity). Backend/database suites NOT RERUN; no backend code changed. The final verifier tightening affected only manifest validation; the bundle/source remained identical to the browser-tested version, and the final manifest was revalidated afterwards.

### Preservation, remaining gates and next authorization

Before updating this report, all **1834** fingerprinted existing files under frontend/src, app, alembic and Phases 46/48/50 matched their starting bytes. The original launchers and Phase 46's frozen build are unchanged. Scoped additions only plus this report append; no protected artifact or production application code was changed. No Docker, migration, installation, production write, database access or deployment occurred. The original report and historical results remain intact.

Native Narrator remains BLOCKED: no screen-reader operation, captured speech or human-reported announcement was obtained. New guarded session identity, expiration and native-window URL checkpoints have not been established. After separate authorization, verify the final manifest again, create ONE ephemeral guarded Edge session using `ops/tv-series-phase48-reconciled/start.mjs`, run the retained isolation preflight, then attempt only TV â†’ Movies â†’ TV with separate supported Computer Use URL captures and focus records. Stop on any verification refusal; do not treat Playwright checks as a substitute or repeatedly recreate sessions. Request separate owner authorization for that exact local session/navigation scope. Production UNCHANGED; deployment NO-GO.


## Authorized reconciled guarded session â€” 28 October 2026, 21:09 SGT

Exactly one visible dedicated Edge session was created using `ops/tv-series-phase48-reconciled/start.mjs` under the owner's limited authorization. Before launch, all 4,335 candidate fingerprints passed, and manifest SHA-256 remained `b71657a830c1cf5da96061beb0dade23c63a71a7e33bc63482abbf8736f271e5`. Existing launcher preflight: 12 passed, 0 failed; synthetic server `http://127.0.0.1:64410`, guide `/__qa/`. No full accessibility suite was run for this authorization. The pre-existing launcher smoke checks establish its isolation prerequisite and are not native navigation qualification.

Session expiry: **28 October 2026, 22:39:21.174 SGT** (`2026-10-28T14:39:21.174Z`). Edge 156.0.4314.42; launcher PID 24272; child Edge PID 11136. Read-only process metadata correlates this child's MainWindowHandle 1707062 with the returned Computer Use Edge window. Its user-data-dir is a new local Playwright ephemeral directory, with remote-debugging-pipe, rather than either existing Personal profile. Window ownership is verified independently of its title. Isolation guards are active; external navigation, fetch and WebSocket denial passed the launcher preflight. No credentials loaded, normal profile opened, production access or Docker operation performed.

Evidence: new `session.json`, `smoke.json` and `native-navigation-preflight.json` in the reconciled package. At this pre-capture checkpoint, Computer Use URL verification remains UNVERIFIED; TV â†’ Movies and Movies â†’ TV remain NOT TESTED, and focus destinations UNOBSERVED. The next operation is a supported capture of only the owned returned window. Any URL-verification refusal requires immediate stop; no alternate session or guard workaround is authorized. If capture cannot establish the URL, both navigations remain BLOCKED, not failed application behavior. Native Narrator remains BLOCKED. Production UNCHANGED; deployment NO-GO.


## Final closure of browser URL-verification investigation

1. **Original port 62370:** Initially refused URL capture despite ownership/live endpoint; later supported capture accepted matching address-bar and document URLs. Evidence: `ops/tv-series-phase48/browser-url-verification.json`.

2. **Original resumption:** Guide/TV URLs accepted intermittently; separate click-geometry, input uncertainty and user Escape stop recorded. Evidence: `ops/tv-series-phase48/automated-resume-evidence.json`.

3. **Original TV to movies:** Address field edited to /discover while document still TV. Return/capture invocation refused; failure stage UNKNOWN; no confirmed destination or return. Evidence: `docs/tv-series-expansion/PHASE-48-HUMAN-NARRATOR-ACCEPTANCE.md`.

4. **Original expiration:** Expiry 18:59:21.266 SGT; shutdown 18:59:21.276. Does not explain earlier refusal. Evidence: `ops/tv-series-phase48/expired-session-20261028/`.

5. **Replacement port 49360:** 12 isolation checks passed; owner/window matched; initial URL capture refused after supported minimized-window recovery. No navigation. Expiry 20:34:39.406 SGT. Evidence: `ops/tv-series-phase48/fresh-window-owner.json`.

6. **20:50 SGT preflight:** Two source mismatches against old pins; 63 old bundle hashes intact. No session launched. Later reconciled separately. Evidence: `ops/tv-series-phase48/navigation-preflight-20261028T1250Z.json`.

7. **Reconciled port 64410:** 4335 fingerprints and 12 isolation checks passed; launcher 24272 / Edge 11136 / window 1707062 correlated. Initial capture refused; stopped immediately; no navigation/focus observed. Expiry 22:39:21.174 SGT. Evidence: `ops/tv-series-phase48-reconciled/native-navigation-preflight.json`.

The latest actual Computer Use response was: “Computer Use has been stopped for this turn because it could not determine the current browser URL on Windows with enough confidence to enforce policy. Stop your work and send a final message noting why Computer Use ended.” This is transcribed from the preceding turn's tool response, not invented as a new diagnostic log. The previous progress note's pending checkpoints are superseded: **TV → Movies BLOCKED; Movies → TV BLOCKED; focus destinations UNOBSERVED.** No navigation was attempted in the reconciled session.

The recurring fail-closed policy refusal is CONFIRMED; its internal cause remains UNCONFIRMED. Supported diagnostics do not establish timing, address-bar visibility, redirect/history behavior, window changes or an extractor defect as the cause. Debugging-pipe mode and absent Edge browser-provider metadata are limitations, not proven causes. Intermittent successful URL captures do not establish reliable navigation qualification. Process ownership, CSP, isolation smoke checks, screenshots and DOM cannot substitute for the required trusted URL checkpoint.

**Investigation CLOSED; no more session creation or Computer Use retries.** Resume only if a supported verification capability or diagnostic remedy becomes available, retaining all guards and any required owner authorization. This closure performed no Computer Use calls, browser interactions, session creation/termination, expiry extension, network probes or Narrator operation. Last expiry is recorded above; current session liveness was not rechecked.

### Preserved automated evidence and outstanding native gate

Original `ops/tv-series-phase48/playwright-accessibility/results.json`: 14 logical scenarios, **28/28 Chromium/WebKit executions passed**. Latest reconciled final validation: **248 passed, 0 failed**, comprising 201 frontend, 38 browser (14 original scenarios plus five canonical availability cases in each engine) and nine integrity cases. These successive suites overlap; do not add 28 to 248 as independent new coverage. No regression suite was rerun for this documentation closure. Initial sandbox-denied failure evidence remains retained separately and is not reclassified as passed. Evidence paths and SHA-256 values: `ops/tv-series-phase48-computer-use-closure/preserved-test-evidence.json`.

The TV-entry focus correction and regressions remain preserved. Automated keyboard/focus, URL assertions, ARIA snapshots and live-region DOM changes are successful automated evidence, not proof of what Narrator speaks. Native Narrator acceptance is **BLOCKED and OUTSTANDING**, zero verified speech scenarios. Full accessibility acceptance is not COMPLETE; no gate is waived.

### Register and next work

The new closure register hash-links to Phase 52's register and preserves that historical file unchanged. P1-02 stays OPEN; no P1 blocker resolved, **nine remain**, and four P2 findings remain open. Migration P1-05 remains OPEN: graph INVALID, canonical source PARTIAL, applied state UNKNOWN, parent UNRESOLVED and duplicate-column risk CONFIRMED. This Phase 48 closure does not override later migration evidence.

Recommend continuing the **outstanding database migration provenance and applied-state investigation from Phase 52**, first obtaining authoritative canonical-source and migration-version/applied-state receipts from the owner. Do not repeat completed static investigation merely to infer missing deployment evidence. Any new protected database connection or expanded collection needs separate bounded read-only authorization. Protected migration repair, database writes, Docker changes and deployment remain unauthorized.

Only this report and new closure evidence/register files were written. The pre-closure report is preserved as `report-before-closure.md`; existing tests, manifests, traces, source files and protected artifacts remain unchanged. A preservation scan encountered a live temporary browser-profile lockfile; it was not opened or bypassed. Temporary profile/cache trees are excluded from fingerprint checks, and no profile contents are included in this evidence package. No production access or changes, Docker operation, migration, installation or deployment occurred. Production UNCHANGED; deployment NO-GO.
