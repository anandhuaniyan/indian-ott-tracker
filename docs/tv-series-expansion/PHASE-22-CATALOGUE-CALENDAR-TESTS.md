# Phase 22 — Catalogue, discovery and calendar qualification

27 October 2026, Asia/Singapore. Local Windows development, synthetic data only. Independent infrastructure deferred; production NO-GO.

## Baseline and scope

Read Phase 20 final readiness and both Phase 21 reports. No prior Phase 22 checkpoint was found. Before changes, verified **183 Phase 20 manifest entries, 262 Phase 21 entries and 152 frozen Phase 9 build files** against their recorded hashes. Recorded **6,157** current source/test/document/historical TV package paths in `ops/tv-series-phase22/before.json`.

Supported catalogue/discovery controls: title search, language, country, streaming service, genre, first-air year and relevance/name sorting; Discover additionally has reviewed anime/web type. There is **no availability-status control**. The API's `status` parameter describes series status, not availability, and was not relabelled or exposed as a new feature.

Calendar supports from/to dates, country, event type and display timezone, plus week navigation. It has **no platform or language control**. Those requested combinations are recorded as unsupported, not passing tests of nonexistent capabilities. No filters were added. Month/year coverage uses the existing date fields and week controls; no month-grid UI was invented.

## Confirmed defects — three

1. **Catalogue/discovery cursor trail is local to the mounted component.** Page 1 → 2 → 3 → browser Back → Previous can remain on page 2. Opening a series and returning also loses Previous. Reproduced for both All Series and Discover. Reused the Phase 21 `DetailPager`, whose trail belongs to each history entry and is bound to pathname/non-cursor parameters. Filter submission and Clear still reset the cursor.
2. **Calendar has the same trail failure in its own implementation.** Page 1 → 2 → 3 → Back → Previous can remain on page 2; a series-details round trip loses Previous. Replaced only its local trail with the same existing pager. Country, date, timezone and event-type changes still clear the cursor.
3. **Rapid calendar changes overwrite pending selections.** WebKit changed country to SG and then event type to streaming release, but the final URL contained only `event_type=STREAMING_RELEASE`; subsequent requests used IN. `calendar-lost-update-before.json` records the URL, requests and DOM. Both handlers read a render's old `params` while BrowserRouter deferred its navigation commit. Two new deterministic tests also reproduced loss of a batched country/type edit and loss of a second rapid week click. Calendar now merges edits against a pending-query reference. A small commit queue distinguishes intermediate router commits from external Back/Forward changes; shifts also use pending dates. No navigation deadline or validation rule was relaxed.

Before the pager fixes, the initial valid 18-case suite had **6 failures / 12 passes** (`defects-before.json`). The later isolated rapid-calendar reproduction had **2 failures**, with the other 22 cases intentionally unselected (`calendar-rapid-before.json`). These are eight failing cases spanning three defects, not eight defects. Additional passing edge/race tests brought the final new suite to 24 cases.

## Final component/router tests

`frontend/src/features/tv/Phase22.test.jsx`: **24 passed**.

- Catalogue/Discover initial, Next, Previous, Back, Forward and details round trips.
- Synthetic 2,500-title catalogue, last page of four records, direct paginated URL and simulated refresh; no fabricated Previous trail on a fresh deep link.
- Invalid cursors and recovery through filtering; empty results and Clear filters.
- Combined supported Discover filters, first-page reset, correct outgoing query and fixture membership, and browser restoration of controlled form values.
- Calendar 65 same-date releases, page boundaries, direct later page/refresh, territory and event changes, date-only precision and explicit unknown time.
- December/January and January/February boundaries, empty fixture territory, and preserved distinctions between original/global premieres and country-specific streaming releases.
- Reordered language, platform/country and date-range responses; rapid page/filter changes; a response completing after leaving the route; accurate 503/retry/loading behavior.
- Batched calendar edits and rapid week changes, checking final values rather than suppressing intermediate requests.

All prior Phase 20 and Phase 21 fixes remain covered. Final frontend selection: **130 passed / 0 failed / 0 skipped**: 24 new + 23 Phase 21 + 11 Phase 20 + 24 existing TV + 48 movie Public/Search/MovieCollections tests (`frontend-final.json`).

## Actual API contracts

**19 passed / 0 failed / 0 skipped**, 2.42 seconds (`api-contract.xml`, `api-contract.log`). Actual FastAPI routes use synthetic in-memory SQLite, with default production database/Redis targets disabled.

- Eleven new cases verify catalogue cursors reject changed language, country, provider, genre, year, sorting or anime scope, and calendar cursors reject changed dates, territory, timezone or event type. Fresh filtered requests succeed; original-air events are not silently converted into streaming releases.
- Two Phase 21 episode/spoiler contract regressions remain passing.
- Four existing calendar event-kind/territory cases, one actual series search/filter/anime case and one timestamp/timezone calendar case remain passing.

No backend runtime, schema or migration changes were needed. No PostgreSQL capacity, production data, account authentication or recovery guarantees are inferred from these SQLite tests.

## Browser and accessibility qualification

The final browser matrix passed **40/40** scenarios: ten workflow groups × Chromium/WebKit × 320/1440-pixel viewports. `browser-results.json` records results. Groups cover catalogue history, details round trips, combined discovery filters/reload, last/empty/invalid catalogue pages, calendar history, territory/event type, date-history boundaries, direct/error calendar pages, reordered platform data, and reordered dates plus retry.

The QA-only React Router driver surrounds the actual unchanged `App`. Back/Forward/reload use real browser operations. API data and artwork are synthetic and off-origin requests are blocked. Normal ON/OFF frontend builds do not include the driver entrypoint.

Automated checks cover one TV H1, named controls, no document overflow, uncaught page errors and reachable controls after navigation. Four retained calendar/details scroll observations were equal before/after (Chromium mobile 841/841, desktop 0/0; WebKit mobile 919/919, desktop 403/403 CSS pixels). They are observations, not assertions of general pixel-identical restoration. No scroll-restoration feature was added; broader browser scroll parity remains unqualified. Mobile/desktop calendar screenshots are retained under the reused shell's `season-*.png` filenames; the mobile screenshot was inspected. These checks are not a manual screen-reader, native Safari or comprehensive WCAG qualification.

## Harness limitations and evidence provenance

An initial fixture assertion treated `.tv-card` as a container rather than the anchor itself; it was corrected before the valid defect-baseline run. Browser dropdown selectors were corrected to use accessible combobox roles. Calendar date assertions now wait for the committed form/data state, rather than matching identical event titles in the previous render. These test-harness issues are distinguished from the independently reproduced WebKit lost-update application defect.

Incomplete browser failures, the targeted WebKit diagnostic and pre-fix test results are retained separately. They are not counted as final passes. Historical packages and test outputs were not rewritten. Current evidence, source hashes and new artifacts are bound by `ARTIFACT-MANIFEST.json` in the Phase 22 directory. No production access, infrastructure work or live ingestion was performed.
