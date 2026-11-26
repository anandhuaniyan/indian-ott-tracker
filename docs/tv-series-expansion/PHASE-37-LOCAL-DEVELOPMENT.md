# Phase 37 — Local TV Series development and quality improvements

28 October 2026, Asia/Singapore. **COMPLETE for authorised local development/testing. Three verified user-facing defects fixed. Production deployment remains NO-GO.** No second-PC access, Docker operation, production database connection or migration was required.

## Review and feature completeness

Reviewed the Phase 20–24 development/final-readiness reports and current Phase 34–36 preparation/diagnostic status, then inspected the actual TV catalogue/discovery, details, seasons/episodes, calendar, shared components, URL/resource hooks, presentation, accessibility and styles. Preserved the existing interface and completed work; no redesign, new infrastructure or repetition of completed provisioning phases.

The implementation already contains all nine requested public feature categories: series overview, season selection/list/detail, episode information, country/scope-specific platform availability, release dates, series-only search, supported filters, calendar integration and URL-scoped episode spoiler protection. Existing pagination/history/error/loading tests cover their established contracts. Local test success is not live catalogue/provider correctness or a full standalone application qualification.

Supported discovery filters include title, language, genre, year, country, provider, reviewed anime/web classifications and title/name sorting where exposed. Calendar supports date range, country, display timezone and event type. Calendar provider/language controls and a discovery availability-status UI are genuinely not implemented, as earlier reports already noted; no new feature was added or claimed tested. Live ingestion/provider rights, reviewed real metadata and private-account/authentication qualification remain separately held. The season selector's first page links to the complete paginated season list; this is not a missing-season implementation.

## Verified defects and corrections — 3 fixed

1. **Selected country lost on drill-down.** A catalogue/discovery/calendar selection such as country=SG linked to `/series/1` without that territory. Series/season/episode navigation and back links similarly reset to the default India scope. Added a small `withCountry` helper and carried only the explicit country across result, hierarchy and selector links. Cursors and spoiler opt-ins are deliberately not copied into a new route, preserving the earlier spoiler/history safety contract. Backend country validation and availability logic were not changed.
2. **False empty season state while loading.** Season pages initially displayed “Season information is not yet available” while the independent season-choice request was still pending. The selector now announces “Loading season choices...” when no usable data is present, retains a valid embedded first page where available, and shows absence only after a successful empty response. A failed request shows its error/retry instead of also asserting absence.
3. **Calendar default day used the browser timezone.** At 2026-10-27T23:30Z with a UTC browser and Asia/Singapore selected, the date default incorrectly remained 27 October instead of 28 October. Default date and week-shift fallback now derive the Gregorian day through the selected display timezone. Explicit URL dates are preserved. A frozen-clock east/west timezone regression verifies rollover and a same-day control; server calendar/date/cursor validation remains authoritative and unchanged.

Pre-fix reproduction: **9 new cases, 8 failed and 1 control passed**, representing the three defects, not eight independent defects. All nine pass after corrections. The legacy Phase 22 filter assertion was adjusted to parse an ID from the URL pathname, rather than converting the entire ID-plus-query string to a number; filter expectations were retained.

## Tests and safe isolation

Frontend: **98 passed, 0 failed**, comprising the retained TV cases plus nine Phase 37 cases. Used installed Vitest/jsdom via the dedicated `ops/tv-series-phase37/qa.vitest.config.mjs`; envDir is false, API origin is explicitly empty, test environment is constructed from a narrow host allowlist, TZ=UTC and workspace-local scratch paths. API responses are synthetic fetch fixtures. No production Vite proxy or environment file was used. The shared production Vite config and feature defaults remain unchanged.

Backend: **13 passed, 0 failed, 0 skipped** from the existing Phase 21 and Phase 22 HTTP contract suites. Existing fixtures create/dispose only in-memory SQLite schemas and call ASGI TestClient; no migration test or migration chain was selected. The runner uses an empty working directory, explicit synthetic settings, isolated evidence/temp paths and no inherited service credentials. It denies socket connections except during construction of Python's own standard-library loopback socketpair for Windows asyncio; that helper creates and authenticates its own ephemeral pair. Application/DB/Redis connections remain prohibited. No production endpoint was used.

Backend coverage includes default spoiler omission, opt-in payloads, episode/season cursor separation, catalogue filter/country binding and calendar country/date/timezone/event-type cursor binding. SQLite fixture success does not qualify PostgreSQL behavior, concurrency, migrations or production accounts. Backend application/model/repository files were not changed because no backend defect was established.

The separate synthetic App/browser production-mode review build **PASS**. It writes only `ops/tv-series-phase37/browser-build/`, disables environment-file discovery and uses explicit local feature/API/analytics settings. This is not a production release image or deployment build.

Harness issues are separated from product defects: Vite's default bundled-config loader initially attempted a forbidden shared-user temp path; runner config loading resolved it. A new loading-label encoding issue and the legacy query-bearing-ID test assumption were corrected before the final passing run. The initial backend network guard denied asyncio's self-pipe, producing 13 setup errors; allowing only owned pair construction still hit the Windows sandbox restriction and timed out. The same network-guarded runner passed outside that sandbox after approval. Headless Edge likewise failed sandbox profile setup; the owned fixture browser run succeeded outside it. No service isolation safeguard was removed. A FastAPI/Starlette TestClient deprecation warning and Vite React Router `use client` warnings remain; no dependency upgrade was attempted.

Final selected unit/HTTP tests total **111 passing executions**, with browser scenarios counted separately below. Historical passing results, initial reproduction failures and harness failures are not added to the final pass count.

## Mobile and keyboard verification

**70/70 browser scenarios PASS**: seven public routes (catalogue, discovery, calendar, series, season list, season detail, episode detail) at **320, 375, 430, 768 and 1024 CSS px**, in Chromium/Edge and WebKit. Each width has 14 route/engine scenarios. Browser tests use an owned random-port server bound to 127.0.0.1, intercept API/artwork with synthetic responses, block external application requests and service workers, and close contexts/server in finally. The server never proxies API requests to a real service.

Checks: no horizontal page overflow, exactly one TV H1, named links/controls, no uncaught page errors, country-preserving keyboard card activation and keyboard Space reveal/hide of episode descriptions. **18 additional long-title/provider stress observations** within those 70 scenarios also have no page overflow. These observations are not counted as extra complete scenarios. Screenshots at 320 px were inspected for calendar, season and series layouts. Stress screenshots deliberately contain very long repeated synthetic strings; their tall pages demonstrate wrapping rather than real catalogue aesthetics.

No mobile layout defect was reproduced at the requested widths, so **no CSS was changed**. MOBILE RESPONSIVENESS PASS applies to this synthetic route/engine/viewport matrix, not every device, zoom or native browser. Browser assertions do not claim every possible target-size/contrast/focus-order requirement.

**ACCESSIBILITY PARTIAL.** Tested names/headings, route keyboard activation and spoiler toggles pass, and loading now has appropriate status feedback. The prior native NVDA/Edge and Safari/VoiceOver manual qualification remains BLOCKED/unperformed; no new reader installation or actual spoken-output acceptance occurred. WebKit automation is not native Safari/VoiceOver qualification. No blanket WCAG conformance claim is made.

## Exact changed files

Existing runtime changes only:

- `frontend/src/features/tv/presentation.js`: country-link and timezone-day helpers.
- `frontend/src/features/tv/components.jsx`: country-aware card links.
- `frontend/src/features/tv/Catalogue.jsx`: explicit country passed to cards.
- `frontend/src/features/tv/Calendar.jsx`: country links and selected-timezone defaults.
- `frontend/src/features/tv/Details.jsx`: country-aware hierarchy/selector links and correct selector pending/error state.

Existing dedicated test changed: `frontend/src/features/tv/Phase22.test.jsx`, query-aware pathname parsing only. New dedicated test: `frontend/src/features/tv/Phase37.test.jsx`.

Added local tooling/evidence under `ops/tv-series-phase37/`: hash baselines, isolated frontend/backend runners and configs, synthetic browser entry/build/runner, pre-fix/final JSON/log/JUnit outputs, screenshots, protection/cleanup records and artifact manifest. No shared router, global CSS, auth, production environment, Docker configuration or backend implementation was edited. No staging/commit/reset/stash/checkout or unrelated cleanup was performed.

## Preservation and remaining blockers

Opening broad baseline: **6,949 paths**; closing comparison finds exactly the five authorised TV runtime edits plus the one existing TV-test adjustment, **zero unexpected differences**. A second 883-path source/evidence snapshot confirms the same six differences. Existing protected migrations, Pinterest, shared Celery, authentication/recovery, production configuration and historical phase evidence remain byte-identical to their task-opening state. This preserves the pre-existing dirty repository; it does not claim Git HEAD or other held work is release-ready.

Owned scratch directories were removed only after verifying resolved absolute paths remain under the new Phase 37 package. Synthetic build/log/screenshot evidence is retained. No Docker resource was created/started/modified, no migration ran, no protected database or credential was accessed, and production was not changed by task actions. No fresh production health/data audit is claimed.

Earlier provisioning/transfer packages pin the previous TV source hashes. These authorised development edits intentionally invalidate those freshness comparisons; **do not edit frozen historical baselines or bypass their gate**. A future transfer/provisioning review must explicitly capture/review these new source identities. The existing default external-exclusivity denial, second-PC diagnostic PENDING status and all G1–G7/production release holds remain in force.

Highest-priority remaining qualification task: perform the isolated, owner-assisted native screen-reader review of actual announcements, loading/error recovery, focus transfer and widgets, using this candidate and synthetic routes. This remains a separately gated/manual environment requirement, not permission to install software or deploy. Public feature automation may continue locally, but real providers/catalogue rights, account/auth/recovery, PostgreSQL, second-PC setup and production release remain unqualified or held.

Final: PHASE 37 COMPLETE for local scope; TV SERIES FEATURES PARTIAL for overall qualification (requested public capabilities present); DEFECTS FIXED 3; FRONTEND 98 PASS; BACKEND 13 PASS; MOBILE PASS for tested matrix; ACCESSIBILITY PARTIAL; PROTECTED ARTIFACTS UNCHANGED outside authorised TV edits; PRODUCTION UNCHANGED; DEPLOYMENT NO-GO.
