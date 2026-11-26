# Phase 41 — Calendar language filtering

28 October 2026, Asia/Singapore. **COMPLETE for authorised local implementation and selected synthetic qualification. Production deployment NO-GO.** This completion does not establish production-quality runtime acceptance or waive earlier security, accessibility and infrastructure gates.

## Preflight and implementation

Read the Phase 40 completion report and inspected its API/provider implementation, calendar URL/pending-query state, canonical models, existing cursor logic and synthetic suites. Reused the UI/UX skill's native-control/label/focus guidance; preserved the existing calendar layout and Phase 40 provider behavior. No production environment, credentials, Docker resources, second-PC setup or migration operation was used.

The language filter means **series original language**. Existing series discovery filters `TVShow.original_language`; the separate `TVShow.languages` relationship represents spoken/audio metadata and is not territorial dubbing availability. The calendar now follows original-language semantics for series, season and episode events through their parent series. No audio, subtitle or provider-country language availability was inferred.

## API and normalization

Added `GET /api/v1/series/calendar/languages` in the existing feature-gated public router and page envelope. It derives distinct normalized original-language codes from public, non-adult catalogue series, excluding hidden-only values, blanks and malformed codes. Names come from existing shared language definitions/name helpers and existing Language rows where available. No Language record is inserted or modified.

Options are data-driven, not a fixed supported-language list. Existing public catalogue codes, including supported three-letter values such as Cantonese, remain distinct. Available Malayalam, Tamil, Telugu, Hindi, Kannada and English appear first in that order; remaining options sort by display name/code. Codes are deduplicated after normalization. Languages without calendar events can still appear because this is a catalogue-language list, not a release or audio-availability claim. Only the six requested priority positions are fixed.

`GET /api/v1/series/calendar` accepts optional `language`. It reuses the existing pure `normalize_language_code` helper: trim, lowercase, and the existing limited unambiguous aliases, e.g. ENG → en. Omission, empty and whitespace-only values mean no language restriction. Other values must be bounded two/three-letter normalized codes present in the public series catalogue; malformed, unknown or hidden-only codes return 422. No movie language configuration or normalization helper was edited. No broad Chinese/Cantonese/Mandarin folding was introduced.

For legacy stored aliases/casing, a SQL CASE/lower/trim expression mirrors the shared normalizer. Filtering is applied to the public parent-series subquery **before** hierarchy filtering, sorting and limit/seek pagination. No many-to-many language join can multiply events. A filtered request adds one indexed-subquery-style existence validation query; provider validation retains its existing query. The language-options endpoint uses distinct public codes and an optional registry-name query, not per-event lookups. No live performance benchmark is claimed.

## Combined filters and country scope

Language changes preserve country, provider, dates, timezone and event type, while clearing the cursor. Provider changes retain language. Week/month/date changes retain provider and language. Language can be cleared independently with **All Languages**.

Phase 40's explicit safety rule remains: changing country clears provider/cursor and requires provider reselection; language is retained. Changing event type away from streaming clears provider. Existing help explains this, so no provider availability is silently carried into another territory. Selecting a provider continues to select STREAMING_RELEASE events. A provider filter does not convert a broadcast event into a streaming event.

Added the request's explicit **All Countries** case as `country=ALL`, only for this calendar API and the opt-in calendar country control. Other country endpoints and selectors retain their existing contract. ALL intentionally removes the country restriction and displays each event's actual territory; it is not an assertion of global availability. A selected individual country still uses exact equality for streaming events. Broadcast handling retains its original/global ZZ semantics. ALL and individual-country cursors cannot be interchanged. All Providers is represented by the existing All services choice (provider omitted).

Synthetic cases verify single/combined language-provider-country-date results, including IN originals and SG English, empty IN English, all-provider German and All Countries/All Providers Hindi. Existing canonical provider identities are reused; no new real platform record was created. Tests use invented records, not live Netflix/Prime/JioHotstar content or rights evidence.

## Cursor behavior

The new versioned binding covers normalized language, country (including ALL), provider slug/resolved ID, date range, timezone, event type and the existing fixed local-date/ID ascending sort. The SQL seek key and stable ordering remain unchanged. No language, country or provider post-pagination filtering occurs. Full traversal of synthetic series/season/episode events proves no missing/duplicate events and deterministic same-day ID order.

Changed filter bindings, malformed tokens, altered version/binding and invalid key types/dates return 422. Normalized equivalent aliases can use the same continuation. The binding-version change intentionally rejects earlier calendar cursor identities; start a fresh query after upgrading. Omitted language preserves unfiltered result semantics, not old versioned cursor bytes.

Important security boundary: the existing opaque cursors are encoded filter-bound keysets, **not signed authorization tokens**. No expiry mechanism exists in the inspected series cursor format; none was invented or claimed tested. Existing format/key validation is retained. Public visibility and country/provider query predicates remain authoritative even for cursor requests. This phase does not supply independent security acceptance.

## Frontend and navigation

Added a labeled native Language selector with All Languages and help explicitly distinguishing original language from dubbing/audio tracks. Catalogue loading/error/Retry is visible and independent of release/provider loading; failed or unsupported URL selections do not silently broaden results. The live atomic result summary includes original language, and empty results mention the language constraint.

The existing URL state and pending-commit merge remain the only navigation system. Language participates in request identity, stale suppression, filter-page reset and history scope. Shared URLs, refresh, Back/Forward and pagination restore it. Options are fetched independently of event pages, once per continuously valid mount; invalid dates issue no filter-catalogue or release request. Retry/remount or returning from invalid dates may refetch.

Added the explicitly requested Previous month/Next month controls beside existing week controls. Month movement clamps the starting day to the target month's end and preserves the original date-window duration (at most 31 days), including year boundaries; provider/language/country/timezone/event type survive and cursors reset. Unsupported year boundaries stop navigation. Existing week behavior and rapid edits remain covered. No alternative month-grid UI was introduced.

## Verification results

**Frontend: 125 passed, 0 failed.** Retained all 113 Phase 40/prior TV cases plus 12 Phase 41 cases. New cases cover dynamic/nonduplicate/prioritized options, selection and URL/API synchronization, combined filters/announcements, independent clear and cursor reset, week/month/year-end/month-end state, Back/Forward/shared remount, country/provider reset policy, rapid language/provider changes and late response suppression, empty/unsupported selections, catalogue loading/error/retry and explicit All Countries. Discovery/details/seasons/episodes/spoilers and existing calendar regressions remain passing.

**Backend: 75 passed, 0 failed, 0 skipped.** Retained 39 existing HTTP contracts plus 36 Phase 41 cases. New fixtures include public originals, a legacy ENG alias, spoken Tamil attached to a Malayalam original, hidden-only language, series/season/episode release subjects and separate countries/providers. Coverage includes combined results, blank/omitted language, invalid/unavailable codes, dynamic catalogue integrity, alias-compatible cursors, complete deterministic hierarchy pagination, full filter mismatch, malformed and structured cursor tampering, backward unfiltered results, independent Chinese/Cantonese results and explicit ALL scope.

**Browser: 20 passed, 0 failed in final selected runs.** Ten new language scenarios plus ten retained Phase 40 provider scenarios, each at **320, 375, 430, 768 and 1024 CSS px in Edge/Chromium and WebKit**. The language matrix checks native keyboard selection, visible computed focus outline, selector height at least 44 px, labels/descriptions, combined filters, stable/disjoint pagination links, provider reset, browser Back/Forward, refresh, month navigation, empty/clear, explicit All Countries, no horizontal overflow and no uncaught page errors in the final runs. The existing provider matrix passes against the new candidate. Browser fixtures are synthetic; these are not tests of a live PostgreSQL/API/provider deployment.

**Synthetic build and Python syntax: PASS.** Dedicated envDir:false build; AST parsing of modified API/new tests/runner. Existing React Router build directives and Starlette TestClient deprecation warnings remain; no dependency upgrade was attempted.

Initial implementation/test observations are retained rather than included in final counts. The first 124-test/70-test pass preceded the added All Countries case. Its negative run (124 passed/1 failed) found a missing UI option despite the opt-in prop; insertion fixed it without weakening the test. The historical Phase 22 absence assertion now asserts the newly implemented Language control exists. The copied Phase 40 browser harness briefly had a UTF-8 expected-text encoding error; correcting that copy restored its unchanged territory assertions.

### Browser reload limitation

Early WebKit runs intermittently emitted access-control errors for synthetic title reads during reload. Focused reruns sometimes passed; changing intercepted fixture fulfillment to direct owned-localhost JSON alone did not eliminate it. Captured diagnostics locate the errors at reload. The final language matrix waits for all 24 current-page titles to resolve before reload and passes all ten scenarios, retaining the no-page-error assertion. **Reload while title reads remain active is not qualified**; no claim that the underlying browser/runtime cancellation issue was fixed is made. This timing case should be reproduced separately before broader browser release acceptance. Rapid filter stale-response behavior is covered by component mocks and existing browser filter flows, not by relabeling the failed reload attempts. Failure JSON and focused diagnostic evidence remain under the Phase 41 package.

## Accessibility status

**PARTIAL.** Native select semantics, names/help, keyboard operation, visible computed outline, touch-height checks, overflow checks, ARIA snapshots and existing polite status semantics pass within the selected automated scope. Retained screenshots include full pages and current-view captures; automated dimensions do not constitute every physical-device, zoom, contrast or focus-order check. Native NVDA/Edge and genuine Safari/VoiceOver acceptance remain BLOCKED/unperformed; WebKit automation is not VoiceOver. No WCAG or spoken-output acceptance claim.

## Exact modified files and protection

Existing runtime files changed:

- `app/api/v1/series_public.py`: normalized language expression/options, validation/filter/cursor binding and calendar-only ALL country scope.
- `frontend/src/features/tv/Calendar.jsx`: language selection/states/summary/URL preservation and month navigation; opt-in All Countries.
- `frontend/src/features/tv/components.jsx`: optional allowAll country option, default false for existing consumers.

Existing test files changed:

- `frontend/src/features/tv/Phase22.test.jsx`: replace obsolete language-control absence assertion with presence assertion.
- `frontend/src/features/tv/test/fixtures.js`: additive synthetic language-catalogue response for retained tests.

New dedicated files: `tests/test_series_phase41.py`, `frontend/src/features/tv/Phase41.test.jsx`, `frontend/src/features/tv/test/languageFixtures.js`, this report, and `ops/tv-series-phase41/` isolated runners/configs, synthetic build/browser drivers, test results/log/JUnit, snapshots/screenshots, diagnostic failures, baseline/protection and artifact inventory.

**6,958 captured task-opening paths:** precisely five authorised existing-file changes, zero unexpected differences. Pinterest, shared Celery, authentication/recovery, protected migrations, production Docker/environment files and captured historical evidence remain unchanged relative to that baseline. Existing dirty work was preserved; no reset/stash/checkout/staging/commit or unrelated edits. Historical source manifests were not rewritten to hide new candidate identities.

Frontend tests use synthetic fetch and a narrow environment. Backend uses empty cwd, explicit synthetic settings and in-memory SQLite with socket denial except standard-library-owned Windows socketpair construction; no migration test/startup selected. Backend executes outside the known Windows sandbox self-pipe restriction. New browser tests serve fixture JSON from an owned random-port loopback server; retained provider tests intercept synthetic JSON. Both block off-origin application requests/service workers and close browsers/server. No production proxy, database, provider API or real credential was accessed. No Docker resources created/started/modified, no second-PC operations and no deployment occurred. Production unchanged refers to task actions, not a fresh live-state audit.

## Remaining gates and Phase 42

Language/provider/country filtering, cursor binding and settled navigation PASS in the stated synthetic scope. Production still requires genuine independent security review, enforceable QA exclusivity/isolation, current pinned image/source/dependency qualification, PostgreSQL/migration/rollback and protected backup/restore acceptance, content/provider rights and explicit release authorization. Second-PC setup stays postponed. Phase 24 native acceptance remains blocked. Do not bypass any gate or treat COMPLETE as production release readiness.

Recommended Phase 42: a **focused synthetic investigation of WebKit reload while calendar title lookups are active**, with reliable diagnostics and bounded cancellation/request tests; fix only a reproduced application defect. If established as an automation-only limitation, document its evidence and proceed to Phase 39's next functional backlog item: discovery availability-status semantics/filtering. Do not add speculative cache/SEO changes or broaden authentication/infrastructure scope.
