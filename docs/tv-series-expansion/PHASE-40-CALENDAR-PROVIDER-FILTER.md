# Phase 40 — TV Series calendar provider filtering

28 October 2026, Asia/Singapore. **COMPLETE for authorised local implementation and synthetic qualification. Production deployment remains NO-GO.** No provisioning, second-PC operation, migration, production service or provider API access occurred.

## Implementation and semantics

Continued from the Phase 39 inventory and inspected the existing calendar, URL commit queue, request hooks, public API, release-event model, canonical OttPlatform model and cursor/query ordering, together with existing synthetic tests. Used the UI/UX skill's native-control, labeling, focus and responsive guidance. No calendar redesign or CSS change.

The canonical platform is the existing `OttPlatform` row, identified externally by its unique slug and internally by its ID. `SeriesReleaseEvent.provider_id` already references that table; its schema permits a provider only on STREAMING_RELEASE events. No table, duplicate platform record, migration, scheduled task or ingestion integration was introduced.

A selected service therefore means **confirmed/current dated streaming-release events attributed to that canonical provider in the selected country**, not broadcast events for shows that might also be available there. This preserves the existing distinction between original/global air dates and country-specific streaming releases. It does not assert current offer availability, subscription rights, playback access or permission to ingest real data.

## API changes

`GET /api/v1/series/calendar/providers` supplies canonical active `{id,name,slug}` choices in the existing page envelope. It is read-only, under the existing OFF-by-default public-series dependency/rate-limit/cache policy. Choices are ordered by name/ID, with at most 500 returned; overflow returns 503 instead of a misleading partial list. The list is a platform catalogue, **not a country-specific availability assertion**. Providers with no confirmed releases for a country/range can be selected and produce an explicit empty result.

`GET /api/v1/series/calendar` adds optional `provider=<canonical-slug>`. Slugs must match the bounded lowercase alphanumeric/hyphen grammar, resolve to an existing active platform, and accompany `event_type=STREAMING_RELEASE`. Unknown/inactive/malformed/empty identifiers and incompatible event types return 422 using FastAPI conventions. Omitting provider preserves the unfiltered event behavior. Country retains the existing uppercase two-letter API validation contract; date/range/timezone/event-type validation stays authoritative. No unrelated endpoint changed.

A single SQL equality on `SeriesReleaseEvent.provider_id` is added after country/event filtering. No offer join or join multiplicity can duplicate events. Streaming events retain **exact country equality**; no other country's or global broadcast record is substituted. Existing public show/season/episode visibility, current state, accepted event states and DAY/TIME precision restrictions remain in force.

The only supported calendar sort is now explicit as `sort=local-date-id-asc` (default); unsupported sort values return 422. It matches the existing SQL local-date/ID ascending order. The UI adds no sort selector and uses that fixed default.

## Cursor binding

The versioned binding includes date range, country, timezone, event type, provider slug, resolved provider ID and fixed sort. Paging still seeks by local date and unique event ID with limit+1 rows. A cursor from another provider, country, range, timezone, event type or unfiltered query fails with 422. Versioning intentionally invalidates old calendar cursors rather than guessing their scope; start a fresh calendar query after upgrading. Other endpoints' cursors are unchanged.

UI filter changes clear the cursor; provider changes use a fresh history entry. Existing history-entry cursor trails remain scoped to the full URL. Browser Back/Forward restores provider selection and its correct page. Next/Previous week preserves the provider and current filter values while clearing pagination.

## Frontend behavior

Added a labeled native **Streaming service** select in the existing responsive filter layout, with **All services** to clear. Selecting a service sets streaming event type, preserving dates/timezone/country. Changing country clears provider and cursor atomically, even if that provider might also have releases in the new territory. The user must explicitly reselect; no availability is inferred. Changing event type away from streaming also clears provider. Help text explains both behaviors.

The existing pending-query merge protects rapid country/provider edits. Resource identity/abort guards immediately suppress prior-filter results; late responses cannot restore stale territory/provider data. The active-filter live summary includes the selected service. Empty provider results mention the service as well as the selected dates. Invalid deep links remain visible and return the normal recoverable error; the UI does not silently turn them into an unfiltered success.

The canonical provider catalogue is fetched once per continuously valid mounted calendar, independent of event pagination/provider/country/date changes. Invalid date ranges issue no request, preserving the earlier safety test. A transition through invalid dates can refetch when valid again. Catalogue loading/error/Retry is separate from release loading/error/Retry; users can still clear a failed selection. No global cache, credentials or authentication behavior changed.

## Synthetic verification

**Frontend: 113 passed, 0 failed.** All prior 103 TV cases retained plus 10 new Phase 40 cases. Coverage includes provider select/clear, auto streaming kind, country reset, page/date/week changes, incompatible event-kind reset, explicit empty results, invalid deep-link recovery, Back/Forward, delayed/rapid filter changes, stale suppression, labeled/focusable control, bounded catalogue requests and catalogue loading/error/retry. Existing discovery/details/seasons/episodes/calendar/pagination/country/spoiler regressions remain passing.

**Backend: 39 passed, 0 failed, 0 skipped.** Retained 13 Phase 21/22 HTTP contracts plus 26 new Phase 40 cases. Synthetic fixture includes two active canonical providers, an inactive provider, multiple same-day events across pages, IN/SG events, hidden subjects, cancelled events and superseded/non-current events. Complete traversal returns all eight matching IN/provider events exactly once, without gaps or duplicates; SG yields only its own event, JP is empty, unfiltered streaming retains both providers. Tests exercise canonical catalogue reads without row creation, malformed/unknown/inactive provider validation, unsupported combinations/sort, country/date/timezone validation, changed-filter cursors and unfiltered-to-provider stale cursors.

**Browser: 10/10 scenarios PASS**, Chromium/Edge and WebKit at **320, 375, 430, 768 and 1024 CSS px**. Each scenario performs native keyboard provider selection, pagination with disjoint stable links, provider-change cursor reset, real browser Back/Forward, country reset/reselection, SG-only rendering, empty and cleared filters, one catalogue fetch, named/described control, no horizontal overflow and no uncaught page errors. Ten ARIA snapshots and two 320px screenshots retained. The Edge 320px screenshot was inspected for stacked usable controls and calendar layout. This is synthetic browser coverage, not a live API/browser integration or physical-device guarantee.

**Build and Python syntax: PASS.** Dedicated envDir:false synthetic App build with disabled external API origin/analytics/ads; Python AST validation of modified API, new tests and backend runner. Existing React Router build warnings and one Starlette TestClient deprecation warning remain.

Initial frontend run: 108 passed/5 failed. Four failures exposed the unnecessary catalogue request for invalid dates, corrected by gating that request; one historical assertion deliberately stated the provider control was absent and was updated to assert its presence. No other existing assertion was weakened. Initial browser harness assertions compared asynchronously resolved names and read select state before React's deferred commit; changed to stable link identities and explicit control-state waits. Both failed harness attempts are retained separately and are not product defects or final passes. Final counts above exclude initial attempts.

## Isolation and protection

Frontend uses synthetic fetch fixtures and a narrow child environment. Backend uses only existing in-memory SQLite fixtures, empty working directory, explicit synthetic settings and network-denying runner; only standard-library-owned Windows asyncio socketpair construction is allowed. It ran outside the Windows sandbox for the established self-pipe restriction. No migration test or application startup selected. Browser runs use an owned random-port loopback static server, synthetic intercepted API/artwork, off-origin request denial and blocked service workers; contexts/server close in finally. No production proxy/environment file was loaded by these runners.

Task-opening baseline **6,954 paths**; closing comparison finds exactly four authorised existing-file differences and **zero unexpected changes**. This preserves pre-existing dirty work and historical artifacts; it does not reconcile old Pinterest/shared-worker/authentication drift or claim Git HEAD release readiness. No reset/stash/checkout/staging/commit, broad cleanup, Docker command, production credential-content access, migration or deployment occurred. Production UNCHANGED describes task actions, not a live health audit.

## Exact files modified/added

Existing implementation changes:

- `app/api/v1/series_public.py`: canonical active provider choices, provider validation/filter, sort validation and versioned calendar binding.
- `frontend/src/features/tv/Calendar.jsx`: selector, loading/error/help states, provider query/summary, reset/preservation behavior.

Existing dedicated test changes:

- `frontend/src/features/tv/Phase22.test.jsx`: replace obsolete no-provider-control assertion with presence assertion; language-filter absence remains asserted.
- `frontend/src/features/tv/test/fixtures.js`: additive synthetic provider-catalogue response for retained tests.

New dedicated tests/fixture: `tests/test_series_phase40.py`, `frontend/src/features/tv/Phase40.test.jsx`, `frontend/src/features/tv/test/providerFixtures.js`.

New local package `ops/tv-series-phase40/`: copied isolated frontend/backend runners/configs, synthetic browser entry/build/runner, before/protection records, unit JSON/log and backend JUnit, initial failure evidence, snapshots/screenshots and build evidence. This report is new. None of Pinterest, shared Celery, authentication/recovery, migrations, production Docker or production environment files was modified.

## Remaining blockers and next task

Provider filtering, country scope and cursor behavior PASS within this synthetic scope. Native screen-reader acceptance remains BLOCKED and overall accessibility PARTIAL; no new spoken-output testing or WCAG claim. Independent security approval, enforced daemon exclusivity, isolated full-stack/PostgreSQL QA, provider rights/reviewed real data, migration/rollback and backup/restore qualification and release authorization remain held/pending. Second-PC setup is postponed. Frozen source-transfer manifests were not changed to conceal source freshness differences.

Next highest-priority Phase 39 local backlog item: **calendar language filtering**, defining language semantics and API/cursor/UI binding with synthetic combined-filter/history tests. Do not start infrastructure or production work to implement it.
