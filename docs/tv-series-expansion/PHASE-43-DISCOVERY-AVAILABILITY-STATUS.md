# Phase 43 — Country-aware discovery availability-status filtering

28 October 2026, Asia/Singapore. **PARTIAL.** Country-aware discovery filtering and its selected synthetic checks are implemented, but the mandatory four-status capability cannot honestly be supplied for movies from the current evidence semantics. **Movie Expired is explicitly unsupported**, rather than inferred from missing records or release age. Production deployment remains **NO-GO**; native screen-reader acceptance remains outstanding.

## Review and scope

Read the Phase 40–42 completion reports and inspected movie Discover in Public.jsx, public movie discovery/filter/paging/card helpers, TV Catalogue/public API/repository, offer/observation/decision/release-event models, canonical providers and existing language normalization. Inspected movie canonical availability, OTT observation/reconciliation models and their writers. Preserved the completed calendar provider/language/lifecycle work; no calendar implementation was changed.

Movie discovery currently uses numbered offset pages; TV discovery uses filter-bound keyset cursors. Movie canonical availability and TV accepted offer projections are different evidence contracts. They are not interchangeable, and neither a theatrical/broadcast date nor an original OTT release date proves current streaming availability.

## Evidence-based status contract

The new read-only policy is in `app/services/discovery_availability.py`. Status values are `available_now`, `coming_soon`, `expired`, `unknown`; omission means no status restriction. UI labels are Available Now, Coming Soon, Expired and Unknown. Classifications describe **recorded scoped evidence**, not a live playback probe or guarantee that rights remain active.

| Status | TV-series discovery | Movie discovery |
|---|---|---|
| Available Now | Matching series-wide current offer is PRESENT, linked to ACCEPT decision and complete, matching subject/provider/country/type observation; observation/check times are not future; effective start has begun and explicit end has not passed; manual override remains valid | Canonical record has CONFIRMED/PLATFORM_CONFIRMED verification, an available/confirmed/released status AND actual observed-availability state or observation timestamps; a past date alone is insufficient; contradictory future dates/timestamps are not treated as current |
| Coming Soon | Current CONFIRMED STREAMING_RELEASE event, same series/country/provider and active platform, with future DAY date or TIME instant; original broadcast events, unknown/month precision, cancellation and superseded events do not qualify | CONFIRMED canonical UPCOMING_CONFIRMED record with a future release date in that country/provider scope |
| Expired | Accepted PRESENT offer has an explicit effective_end at/before the evaluation instant and no higher-priority current/future evidence. This is evidence of an ended recorded offer, not proof that every service in the country is unavailable | **Unsupported:** no accepted provider-specific removal/end projection exists in the inspected current movie writer contract. API returns 422 and the control is disabled with an evidence-unavailable explanation |
| Unknown | Missing/incomplete/unaccepted evidence, unsupported dates, expired manual override, conflicting/unknown projection or absence without an explicit ended window. Bare ABSENT does not prove prior availability/expiry | Missing, platform-only, conflicting/needs-review evidence, past-release-date-only records and unsupported conclusions remain Unknown |

Within the selected scope, a conflict takes precedence as Unknown; otherwise the order is Available Now, Coming Soon, then supported explicit Expired, then Unknown. This is deliberately conservative. It does not select whichever conflicting row happens to have a later insertion ID. Without a provider restriction, classifications inspect recorded providers in that country; results do not certify exhaustive provider coverage. TV scope is **series-wide**: an episode/season offer is not silently promoted to availability of the complete series.

### Why movie expiration remains blocked

`OttAvailability` stores release/observation/verification metadata but has no accepted availability-end field. `OttAvailabilityObservation` does contain an available boolean, so that table and its writers were inspected too. The current `_observe_absent` writer creates provider=None, availability_type=UNKNOWN observations with an explicit meaning: no India availability was returned, **not an OTT NOT_FOUND conclusion**. Turning those rows into expiry would contradict their existing semantics. No invented expired status, date-age cutoff, synthetic production fact or new migration was introduced to force completion.

The movie endpoint rejects `availability_status=expired` with an explicit unsupported-evidence 422. The UI disables Expired and explains the capability limit. A direct expired URL shows the error, with no endless loading indicator. An empty successful response would have misleadingly implied that expiry was supported but no titles matched; that initial prototype behavior was replaced by explicit rejection.

## API, country and provider integration

`GET /api/v1/series` adds availability_status, distinct from the existing series lifecycle `status`. Existing provider, original-language, search/classification/year/genre/sort filters remain active. The API normalizes country to uppercase, status to lowercase underscore spelling and provider to canonical lowercase slug. A specific two-letter country is required; ZZ/global or ALL is not an availability-status territory. The calendar's separately implemented ALL option remains unchanged.

`GET /api/v1/discover` adds country (default IN), availability_status and optional cursor. Existing platform alias normalization, language normalization, search/genre/person/credit/release/date/section/sort filters remain integrated. Provider filtering now uses the selected country rather than the previous discovery-specific hardcoded India predicate. No other endpoint's filtering contract was changed.

Both paths apply scoped EXISTS/CASE predicates **in SQL before counts/ordering/pagination**, avoiding multiplicative offer joins. Provider+Unknown intentionally includes titles without evidence for that provider in that country; it does not assert that the title is unavailable there. Future observations are not treated as observed current availability.

Movie discovery card OTT metadata is also scoped to the selected country and provider. It would be incorrect to filter IDs by Singapore but still return the old India-specific card platforms/date. Scoped projection replaces ott_platforms/ott_platform/ott_release_date and adds availability_country on discovery cards; unrelated movie routes retain their contracts. A single returned-page availability query supplies these fields; there is no new per-card query loop.

## Pagination and cursor behavior

TV status predicates are applied before the existing deterministic keyset seek. New status-filter cursors bind country, provider, status, original-language/other existing filters and sort. They carry the evaluation timestamp, keeping time-based window comparisons consistent across their pages. Validation rejects malformed/future/cross-day snapshots. **Unfiltered TV cursor hashes retain the pre-Phase-43 contract**, verified by reconstructing its prior filter binding in a dedicated regression.

Movie discovery retains legacy numbered pages for backward compatibility and adds next_cursor/previous_cursor. The opaque bookmark binds normalized country/status/provider/language plus all existing discovery filters, sort and page size. It carries page position and evaluation timestamp; a page/cursor disagreement, changed filter, malformed token or invalid snapshot returns 422. The frontend carries the token with its existing page URL and resets it on filter edits; Back/Forward restores the entry.

Time-sensitive cursor evaluation uses the captured UTC instant and a same-UTC-day validation boundary. Date-only future comparisons use the UTC reference date; no new country-to-timezone mapping or invented time of day was added. Calendar IANA timezone semantics are untouched. These cursors are encoded filter-bound bookmarks, **not signed authorization tokens**. Country/public-visibility predicates always remain authoritative. A timestamp stabilizes time evaluation, not the database contents: concurrent catalogue changes and PostgreSQL snapshot/load behavior remain unqualified; movie paging remains offset-based.

## Frontend behavior and navigation

TV Catalogue adds a labeled native Availability status select and scoped-evidence help. The control is not exposed on the separate anime-only API mode that does not implement it. Existing country/provider/language controls and form-submit approach are retained. Status/country aliases accepted at the API boundary display normalized selections on shared URLs.

Movie Discover adds Availability country and Availability status controls inside its existing form, with the explicit movie-expiry limitation. It reuses existing platform input, language tabs and pagination. Canonical status/country values persist through Apply, page changes, refresh and browser history. Existing language/genre shortcut changes clear the cursor. Shared URL aliases display correctly.

Movie Discover previously retained old result cards while the next path fetched. That is inappropriate for country/status changes: its local rendering now waits for a current-path snapshot so prior-country availability is not presented as the new filter's result. Filter controls and language choices remain usable while result cards clear, including section-list layouts. A retained regression caught the first attempt hiding section-list controls; the controls were kept outside the loading results branch without weakening that test. Explicit errors no longer display an endless loading component. The shared data hook and unrelated consumers were not redesigned.

## Final synthetic results

- **Frontend: 192 passed, 0 failed.** All 131 retained TV cases, 48 retained movie Public/Search/MovieCollections cases and 13 new discovery cases. New coverage includes controls, canonical/shared aliases, country/status URL state, Back/Forward, pagination reset, combined provider/language persistence, delayed older-country response suppression, explicit unsupported movie expiration and accessible control names/help.
- **Backend: 109 passed, 0 failed, 0 skipped.** Retained 75 Phase 21/22/40/41 contracts plus 34 new SQLite HTTP cases. They exercise current/future/explicitly ended/unknown records, cross-country and provider conflicts, rejected decisions, unknown release dates, platform-only records, future observation rejection, unknown/month/cancelled/superseded streaming events, scoped card metadata, date filters before paging, complete static traversal without duplicate IDs, normalized input, full filter/cursor mismatch, unsupported movie expiry and legacy TV cursor compatibility.
- **New discovery browser matrix: 20 passed, 0 failed.** Movie and TV flows at 320/375/430/768/1024 px in Chromium/Edge and WebKit. Each covers native keyboard control/focus, status change, cursor pagination/reset, real Back/Forward, refresh, held old-country responses, latest-country results, overflow and uncaught page errors. Movie delayed-response completion is explicitly awaited before stale-result assertions; TV cancellation and component late-completion mocks cover its abort/ignore path. Movie disabled expiry capability and enabled TV Expired behavior are checked separately, not counted as implemented movie expiration.
- **Retained calendar browsers: 116 passed, 0 failed** on the final UI build: ten provider, ten language and 96 controlled lifecycle/reload executions. The 96 use the Phase 42 two-engine/two-viewport/two-repetition matrix, with unchanged failure assertions. No settled-page workaround replaces in-flight cases.
- **Total final browser executions: 136 passed, 0 failed.** Repetitions are included in that count; historical/preliminary runs are excluded.
- **Synthetic build and Python syntax PASS.** Existing Starlette TestClient deprecation and React Router build-directive warnings remain. No dependency change was made.

Passing checks establish the implemented subset and preserved regressions. They do **not** satisfy the requested movie Expired feature, qualify real provider data or establish production readiness.

### Initial failures and harness corrections

Initial backend normalization exposed that TV's earlier uppercase-only parameter validator prevented the new normalizer from running; the catalogue-specific boundary was aligned and invalid-country negatives remain. The existing movie section-list test exposed disappearing filters during stale-result clearing; preserving controls fixed it. Initial browser negative assertions ran at the URL update before React committed the new request: request-start and old-card-detachment barriers replaced that timing assumption while keeping the stale-card assertion. The installed browser helper reported a disabled option as enabled; the trace explicitly showed `<option disabled>`, so the test now checks the native disabled property directly. Failure traces/JSON are retained under dedicated initial evidence directories. No production or security safeguard was removed and no existing test was skipped.

## Isolation, files and protection

Existing runtime files changed:

- `app/api/v1/public.py`: movie discovery parameters, country/status filtering, scoped card metadata and bound bookmarks.
- `app/api/v1/series_public.py`: additive TV discovery status parameter and normalized country input boundary.
- `app/repositories/series_repository.py`: pre-pagination status projection and snapshot-bound status cursors, preserving unfiltered legacy binding.
- `frontend/src/features/tv/Catalogue.jsx`: TV status control/help and normalized URL selections.
- `frontend/src/pages/Public.jsx`: movie controls, local current-path result rendering, stable filters and cursor URL handling.

New dedicated files: `app/services/discovery_availability.py`, `tests/test_discovery_phase43.py`, `frontend/src/features/tv/Phase43.test.jsx`, `frontend/src/features/tv/test/discoveryFixtures.js`, this report and `ops/tv-series-phase43/` runners/configs, synthetic build/fixtures/browser drivers, result JSON/log/JUnit, traces/snapshots, hash baselines and artifact inventory.

**6,964 captured task-opening paths; exactly five authorised existing-file changes; zero unexpected differences.** Pinterest, shared Celery, authentication/recovery, protected migrations, production Docker/environment files and captured historical evidence remain unchanged. Calendar source remains byte-identical to the Phase 43 opening state. Existing dirty work was preserved; no reset/stash/checkout/staging/commit or unrelated repair occurred. Frozen historical source manifests were not rewritten to conceal freshness differences.

Frontend tests use envDir:false, narrow synthetic environments and mocked API responses. Backend uses the approved empty-cwd, explicit synthetic settings, in-memory SQLite and network-denying runner; only its owned standard-library Windows socketpair is permitted. No migration suite/app startup was selected. Browser servers are owned loopback-only synthetic servers, with external requests/service workers blocked; contexts, servers and held responses are cleaned up. No production API/database/credential access, live provider call, Docker provisioning, second-PC action, migration execution or deployment occurred. Production unchanged describes task actions, not a live drift/health audit.

Evidence is under `ops/tv-series-phase43/`: frontend-final.json, backend.xml, browser-final.json, browser-phase40.json, browser-phase41.json, reliability-final.json, initial trace directories and protection.json.

## Limitations and Phase 44

**Phase 43 remains PARTIAL because authoritative movie expiration is missing.** Do not enable a guessed expiry rule, repurpose a provider-less negative observation or treat a past release date as proof of present/expired availability. Proposed Phase 44: define and review a provider/country/offer-scoped movie end/removal evidence contract, including proof of prior presence, accepted authority, effective time, corroboration/conflict resolution and provenance; then prepare the minimal read-model/producer design and synthetic tests. Any schema/migration work requires its own applicable scope and must preserve protected migrations. No collection, data write or production change is authorised by this recommendation.

Also unresolved: evidence freshness and cross-provider conflict policy need accountable product/data-owner qualification before release; recorded presence is not a live guarantee. UTC date-only boundary interpretation, concurrent-update paging, real catalogue/provider rights and PostgreSQL performance require isolated QA. Native screen-reader acceptance remains outstanding; native controls, labels/focus and responsive automation are **PARTIAL accessibility qualification**, not WCAG or spoken-output acceptance.

Independent security/exclusivity, qualified infrastructure, migration/rollback, backup/restore and release authorization gates remain held; second-PC setup remains postponed. **Deployment recommendation: NO-GO.** No approval evidence or readiness waiver is created by this report.
