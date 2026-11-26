# Phase 42 — WebKit in-flight reload reliability

28 October 2026, Asia/Singapore. **COMPLETE for the authorised local lifecycle correction and bounded synthetic qualification. WebKit in-flight reload PASS; root cause CONFIRMED. Production deployment remains NO-GO.** No settled-page-only workaround is used for the primary acceptance matrix.

## Preflight and initial failure

Read the Phase 40 and 41 reports and inspected Calendar, optional title lookups, tvRequest/useTvResource cleanup, URL/filter commits, existing browser drivers and retained WebKit reload diagnostics. The calendar requests event IDs first, then resolves at most 24 unique series titles through three workers. Optional lookup failures retain a generic details link. Main event requests have their own resource/abort identity guard.

Phase 41 had reported WebKit access-control errors for title requests 4–6 during reload. A fresh replay of its shorter natural-timing browser matrix passed 4/4 before correction, illustrating intermittency rather than disproving the failure. The controlled pre-fix run subsequently reproduced the exact messages and request sequence. No root cause was inferred solely from prior logs or a passing settled reload.

## Confirmed root cause

The original worker loop tested only remaining queue length. React effect cleanup aborted a controller on unmount, but full document reload does not guarantee React unmount. During WebKit teardown, active requests 1–3 rejected as TypeError while `signal.aborted` was still false. The catch treated these as ordinary optional lookup failures and continued to dequeue 4–6 in the departing document. Those new requests produced the reproduced access-control page errors.

`original-reproduced-smoke-webkit-1024-immediate-1.json` records title starts 1–3, TypeError rejections with aborted=false, then starts 4–6 and the corresponding three WebKit page errors. Its retained Playwright trace/screenshot supports the reproduction. This is an application queue-lifetime defect exposed by browser-specific cancellation timing, not evidence of a production CORS policy problem.

There was a second path through the same queue guard: if a transport ignored abort and later resolved after component unmount, active=false prevented state updates but did not stop queued requests from starting. New deterministic mocks reproduced that behavior too.

A pagehide-only intermediate correction was insufficient. Its fixed-size 96-case matrix produced **79 passed / 17 failed**, with WebKit again cancelling before pagehide could run. This evidence prompted an earlier lifecycle stop; it is preserved in `pagehide-only-evidence/`, with failure traces and its exact build retained separately. No failed attempt was relabeled as a pass or hidden behind automatic retries.

## Targeted correction

Only the title-lookup hook in `frontend/src/features/tv/Calendar.jsx` changed:

- One idempotent stop operation marks the generation inactive and aborts its controller.
- The worker loop checks both active generation and non-aborted signal before dequeuing every request. Late completion cannot update state or start another batch.
- While title work is active, beforeunload stops it before WebKit teardown rejection; pagehide remains an additional stop boundary. Effect cleanup covers URL-derived lookup-key changes and component unmount.
- The beforeunload listener neither prevents navigation nor returns a confirmation value, performs no asynchronous wait and creates no prompt. It is removed when the workers finish; cleanup removes all owned listeners.
- A persisted pageshow resumes a fresh bounded generation after a back-forward-cache restore. Stopped generations remain unable to publish names or continue their queues.
- Existing optional-failure generic links, three-worker bound, 24-ID cap and no automatic retry policy remain. No shared request helper, API semantics, provider/language/country logic, cursor format or authentication implementation changed.

No global error suppression or broad new catch was introduced. Genuine HTTP failure is still visible to diagnostics and uses the existing optional-title fallback policy. This does not introduce or qualify a general API request timeout policy.

## Controlled browser methodology

The new `ops/tv-series-phase42/browser.cjs` serves only owned static assets and synthetic fixture JSON from a random-port 127.0.0.1 server. Per-case headers identify independent contexts; the server records document generations and holds title responses behind explicit barriers. Browser operations begin only when the required request-start/pending/response condition is observed. Ten-second deadlines detect broken barriers; arbitrary sleeps and infinite retries are not used to manufacture timing.

Scenarios exercise a six-title synthetic page under the real three-worker hook. Existing tests and normal baseline fixtures retain the 24-ID/page behavior. Pending/body gates remain held while reload starts; only the new document is allowed to complete. The before-response case sends headers and an incomplete body before reload; slow-body holds a flushed response body. Server-close records, browser failed-request events, fetch/AbortSignal observations, console/page errors and request/response timelines are retained per case. Instrumentation observes native fetch and rethrows rejections; it does not make requests succeed or suppress app errors.

The matrix includes **12 scenarios × Chromium/Edge and WebKit × 320/1024 px × two repetitions = 96 executions**. Each scenario/configuration runs twice; each named scenario totals eight executions. Rapid-reload executions each perform three consecutive in-flight reloads. These are bounded repeats, not retry-until-pass.

| Scenario | Passed | Failed |
|---|---:|---:|
| Reload immediately after lookup begins | 8 | 0 |
| Reload with three pending lookups | 8 | 0 |
| Reload before held response body arrives | 8 | 0 |
| Reload after response completion | 8 | 0 |
| Three rapid consecutive reloads | 8 | 0 |
| Reload with slow/flushed response body | 8 | 0 |
| Reload during intentional lookup HTTP failure | 8 | 0 |
| Change language while lookups are pending, then reload | 8 | 0 |
| Navigate away while lookups are pending | 8 | 0 |
| Return through browser history after interruption | 8 | 0 |
| Reload during paginated title loading | 8 | 0 |
| Out-of-order title response completion | 8 | 0 |

Final engine totals: **Chromium 48 passed/0 failed; WebKit 48 passed/0 failed**. No pre-reload title-settling wait is used for the interrupted scenarios. The completed-response control intentionally waits for completion and is counted separately within the matrix.

## Error classification and cancellation

Final 96-case evidence contains **zero page errors and zero unhandled promise rejections**. Raw errors were retained and classified rather than broadly ignored:

**A — application defect:** the pre-fix old-generation dequeue sequence and insufficient pagehide-only cancellation described above. Both are corrected by the earlier stop plus queue guard. Any unexplained page/console error fails the new harness. In particular the reproduced 4–6 access-control messages did not match the actually cancelled 1–3 requests, and therefore failed rather than being whitelisted as cancellation.

**B — expected browser behavior:** **312 failed/cancelled title requests**, 156 Chromium `net::ERR_ABORTED` and 156 WebKit `Load request cancelled`, correlate with intentional navigation/filter cancellation and **312 cancelled server responses**. These are expected aborted operations, not successfully completed title lookups. **392 AbortSignal event observations** include notifications on already-completed requests and are not claimed as 392 active network cancellations. New documents complete fresh lookups; abandoned queue entries do not restart in the old document.

**C — synthetic infrastructure/control evidence:** the full App shell makes a signed-out session probe, answered locally by an explicit synthetic 401. There are **184 such 401 responses** in the matrix, not real authentication requests. The failed-title scenario deliberately emits **eight 503 responses**. The **192 captured console errors** correspond to those 184 known fixture 401s plus eight deliberate 503s. The harness checks URLs/statuses and fails unexplained console messages; it does not suppress arbitrary error text.

Early harness issues are distinct from the application defects: an initial stalled run was interrupted and counted as no reliability result; exact label matching was corrected to accessible role/name lookup; a missing signed-out fixture originally produced unrelated local 404s and was replaced by the explicit synthetic response. Failure diagnostics and traces are retained. No product test was deleted, skipped or weakened to hide these issues.

## Request lifecycle, filters and stale results

Six new component tests cover pagehide cancellation, beforeunload cancellation, ignored-abort late completion after unmount, out-of-order title mapping, idempotent cleanup/filter preservation and persisted-pageshow restart. The initial four-case reproduction had **one control pass / three failures**; adding the earlier stop regression to the intermediate implementation reproduced **five passes / one failure**. All six pass in the final suite.

Browser request gates verify interrupted work, unmount/navigation, three rapid reloads, slow/failed reads, out-of-order reads, pagination and history return. Combined country/provider/language/date URL state remains unchanged across reload; individual-country results do not acquire another territory. Changing language during pending work retains country/provider and the destination selection. Existing current-request guards and title-key association keep stale data out of the new view.

The new controlled matrix uses a synthetic IN/provider/Malayalam combination and a pending switch to Tamil. Retained frontend/backend/browser suites provide broader provider/language/SG/ALL-country and date/timezone/cursor coverage. It is not a claim that live Netflix/Prime/JioHotstar catalogue rights or availability were tested. No cursor change was necessary: the retained backend contracts continue rejecting incompatible/tampered filter cursors and preserving deterministic paging.

## Final regression results

- **Frontend: 131 passed, 0 failed** — all 125 Phase 41 cases plus six dedicated lifecycle cases.
- **Backend: 75 passed, 0 failed, 0 skipped** — retained synthetic Phase 21/22/40/41 HTTP contracts; no backend implementation changed.
- **New reliability/repetition matrix: 96 passed, 0 failed**, including 48 executions per engine and two repetitions per scenario/engine/viewport.
- **Retained Phase 40 and Phase 41 browser regressions: 20 passed, 0 failed** on the final build: ten provider and ten language flows across five widths per engine.
- **Total final browser executions: 116 passed, 0 failed.** The 96 repetition executions are a subset of 116, not an additional count to add again. Focused smoke runs, pre-fix and intermediate failures are excluded.
- **Synthetic review build PASS.** Separate pre-fix, pagehide-only and final builds/hashes are retained; no production build/image/deployment was produced.

Evidence: `frontend-final.json`, `backend.xml`, `reliability-final.json`, `final-*.json`, `classification-summary.json`, `browser-phase40.json`, `browser-phase41.json`, original reproduction trace/JSON, intermediate failure traces and candidate build hash inventories, all under `ops/tv-series-phase42/`.

## Performance and accessibility

The change adds synchronous lifecycle cancellation and a queue condition, not a network wait, retry, timer or render loop. Title concurrency stays at three, unique-ID cap stays 24, and obsolete queued reads are avoided. Intentional title failures permit the remaining work and generic links rather than disabling navigation. No new cache, duplicate request retry or global timeout behavior was added. This is a bounded request-lifecycle observation, not a live latency/load benchmark.

Existing keyboard/focus/labels/loading/error/spoiler/filter tests and the retained responsive browser matrices pass. The new matrix asserts one result-status region after recovery; no second announcement region was introduced. **Accessibility PARTIAL**: native NVDA/Edge and real Safari/VoiceOver spoken-output acceptance remain outstanding/BLOCKED. The controlled tests do not qualify real-device scheduling, every browser version or all native back-forward-cache policies; persisted-pageshow behavior has a synthetic component regression, while browser history tests exercise the actual router/history flow.

## Files modified and production safety

Existing runtime file changed: **`frontend/src/features/tv/Calendar.jsx` only**, limited to useCalendarNames. New source/test artifact: `frontend/src/features/tv/Phase42.test.jsx`. New report: this file. New tooling/evidence: `ops/tv-series-phase42/` isolated frontend/backend runners/configs, synthetic builds, controlled browser driver, copied regression drivers, logs/JSON/JUnit, traces/screenshots, classifications and hash records.

Task-opening baseline **6,962 captured paths**: exactly that one authorised runtime difference, **zero unexpected changes**. Existing protected Pinterest, shared Celery, authentication/recovery, migrations, production Docker/environment files and captured historical evidence remain unchanged. Existing dirty work was preserved. No reset/stash/checkout/staging/commit or unrelated cleanup occurred. Historical source manifests were not updated to conceal freshness differences.

Frontend runners disable environment-file discovery and use synthetic fetch/narrow child environment. Backend retains empty cwd, explicit synthetic settings, in-memory SQLite and socket denial except its standard-library-owned Windows socketpair; no migration suite or app startup selected. Its known sandbox self-pipe limitation requires the same approved outside-sandbox execution. Browser tests block off-origin traffic and service workers; only owned servers and test browser contexts are opened/closed. Held responses are destroyed during test cleanup. No production API/database/provider call, credential access, Docker resource creation/modification, second-PC setup, migration or deployment occurred. Production unchanged describes task actions, not a fresh production health audit.

## Remaining risks, deployment decision and Phase 43

In-flight reliability PASS applies to the pinned local candidate, installed test engines and stated bounded scenarios. Genuine independent security approval, enforceable QA isolation/exclusivity, qualified PostgreSQL/full-stack runtime, current source/image/dependency and migration/rollback/backup/restore evidence, content rights, native screen-reader acceptance and production release authorization remain held/pending. No gate is waived; deployment stays **NO-GO**.

Recommended Phase 43: resume the Phase 39 local backlog with **discovery availability-status filtering**, first defining country/scope-aware known/unknown semantics and a distinct API contract (do not reuse series lifecycle status), then synthetic query/cursor/UI/history tests. Native browser/assistive-technology and actual back-forward-cache qualification remain separate acceptance tasks; do not restart postponed infrastructure or production work.
