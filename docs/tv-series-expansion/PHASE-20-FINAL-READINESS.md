# Phase 20 — TV Series development and local qualification

26 October 2026, Asia/Singapore. **Phase 20 COMPLETE for the authorized local scope. Production deployment NO-GO.** Backend and frontend remain PARTIAL for release: the local public workflows pass the selected checks, while private authentication qualification, independent recovery, rights and release approvals remain open.

## Checkpoint and authorization

Read Phase 19 infrastructure decision, Phase 18 blocker resolution and Phase 16 final readiness. No pre-existing Phase 20 report or operations package was found before this work. Existing dirty/untracked work and frozen candidates were preserved; no reset, stash, staging or commit was performed.

The owner's current instruction selects **Path B temporarily** and authorizes development and disposable synthetic testing. This supersedes the earlier stop at infrastructure selection for this local scope only. Independent infrastructure is deferred, not qualified or waived. A possible second PC has not been purchased, provisioned or treated as independent infrastructure.

## Implementation audit

Frontend reviewed: Discover, All Series, reviewed anime/web classification filters, calendar, series detail, season selector/list/detail, episode detail, scoped streaming information, artwork fallback, shared request/resource hooks, responsive CSS and feature switches. Discover/Calendar/All Series are the three advertised sections; unfinished private/recommendation destinations remain hidden. Existing `/anime` and `/series/web` deep links remain available only within the local enabled candidate. Public feature and account switches remain OFF by default; no production configuration changed.

Backend reviewed: existing `TVShow` reuse; normalized season/episode/subject relationships; classification, provenance, release events, availability observations/decisions/offers, user watchlists and episode progress; public and account routers; filter-bound keyset pagination and series-only search. Series APIs do not replace the movie search contract. Date-only events and actual timestamp/timezone events remain distinct. Availability stays country/scope specific; unknown availability is not inferred from broadcast dates. Ingestion, schedules and availability collection remain disabled by default; no provider API was called or artwork downloaded.

The selected API/database tests exercise validation, title/original/alias search, filters, visibility, hierarchy ownership, pagination, calendar ordering/DST/date ranges, accepted availability history, watchlist/progress revisions and user separation. They also exercise synthetic ingestion/provenance/idempotency and series migration upgrade/downgrade preservation. No additional backend application defect was established by these runs, so backend runtime and models were not changed.

## Confirmed defects and fixes — 3 found, 3 fixed

1. **Invalid date presentation.** `airDate` checked only the string shape. February 30 normalized into March; an invalid month could throw during formatting, and year zero was accepted. Added a strict Gregorian ISO-date round trip for years 0001–9999; invalid metadata displays “Date unconfirmed”. Valid leap-day presentation is preserved.
2. **Calendar input and boundary navigation.** Shape-only validation allowed impossible dates, reversed ranges and ranges exceeding the API's 31-day inclusive limit. Week navigation could leave the supported year range. Reuse strict date validation, validate range/order before issuing requests, disable invalid/boundary navigation and explain the allowed range accessibly. Server validation remains unchanged and authoritative.
3. **Spoiler-dependent episode pagination.** The API binds episode cursors to the spoiler setting. Toggling that setting reused the previous cursor, causing a legitimate 422 rejection. The toggle now resets cursor and local pagination history while retaining other URL parameters. No cursor/security check was weakened.

New regression cases reproduced **9 failing cases and 2 passing controls before the fixes**; all 11 pass afterward. Multiple cases cover each of the three defects; nine failing cases are not counted as nine separate defects.

## Exact changed scope

Existing runtime files changed only:

- `frontend/src/features/tv/presentation.js`
- `frontend/src/features/tv/Calendar.jsx`
- `frontend/src/features/tv/Details.jsx`

New regression test: `frontend/src/features/tv/Phase20.test.jsx`.

New local-only tooling under `ops/tv-series-phase20/`:

- `local_qa.py` — source hashes, explicitly isolated test environment, disposable PostgreSQL and ownership-checked cleanup.
- `qa.vite.config.mjs` — isolated ON/OFF build outputs; environment files are not loaded.
- `browser.cjs` — owned loopback server, synthetic API/artwork responses, external browser requests blocked, Chromium/WebKit responsive checks.
- `restore_historical_evidence.py` — one-time, archive-hash-checked repair of the evidence-output mistake described below; not a test or deployment entrypoint.
- Test logs/JSON/JUnit, source and frozen-build verification, cleanup records, and `tv-on/` / `tv-off/` review builds. `ARTIFACT-MANIFEST.json` inventories exact new package paths/hashes.

No authentication/quarantine, backend API/model, migration, movie, game/Chess, Journey or Instagram runtime file was modified. No held migration was executed. The existing test suite exercises direct series migration operations only on synthetic disposable schemas; this is not qualification or authorization of the held full production migration chain.

## Test evidence

- **Existing TV baseline:** 24/24 frontend tests passed before fixes (`frontend-baseline.json`).
- **Defect reproduction:** 2 passed / 9 failed before fixes (`defects-before.json`).
- **Final TV frontend:** **35/35 passed**, including the 11 new regressions (`frontend-final.json`).
- **Movie frontend:** **48/48 passed** across Public, Search and MovieCollections (`movie-frontend.json`).
- **Disposable PostgreSQL selected suite:** **86/86 passed**, 94.08 seconds (`postgres.xml`, `postgres.log`). Suites: series phases 2, 4, 5, 6, 7 and homepage regression. The series fixtures use the owned PostgreSQL 17 container; homepage fixtures retain their own in-memory database/SQL compilation checks.
- **SQLite selected suite:** **77 passed, 9 PostgreSQL-specific skips**, 13.64 seconds (`sqlite.xml`, `sqlite.log`). Those nine cases pass in the PostgreSQL run.
- **Browser/responsive:** **48/48 scenarios passed**: eight TV routes × three widths (320/768/1440) × Chromium and WebKit (`browser-results.json`). Checked no horizontal page overflow, a single TV H1, named controls, noindex, no uncaught page errors and calendar invalid-input denial. API/artwork responses are synthetic, not live ingestion or a live API browser qualification.
- **Production-mode builds:** TV ON and OFF both passed in isolated output directories (`build-on.log`, `build-off.log`). These are review builds, not deployed/pinned release images.

Final automated unit/API/database totals: **246 passing executions**, representing **169 distinct test cases** with 77 repeated across database modes; nine SQLite skips are not passes. Browser scenarios add 48 separately. Baseline and intentionally failing pre-fix runs are excluded from those totals. No benchmark, native Safari/VoiceOver or full accessibility conformance claim is made.

Initial Windows sandbox fixture setup failed with temporary-file PermissionError (86 setup errors); a subsequent sandbox attempt was interrupted after stalling. Vitest also encountered a sandbox temporary-file ENOENT, Vite initially could not write its bundled config outside the workspace, and sandbox Edge startup failed. These were test-environment failures, not established TV application defects. Workspace-local temp files, Vite's runner config loader and approved isolated execution outside the file-permission sandbox produced the final passing results. The sandbox failure evidence is retained. One existing FastAPI/httpx deprecation warning remains.

**Evidence-output correction:** the initial PostgreSQL runner omitted `SERIES_QA_EVIDENCE_DIR`, so existing tests wrote new metrics into seven historical Phase 5/6 outputs. The runner now explicitly directs evidence to Phase 20. New measurements were saved as `measured-phase5-*` / `measured-phase6-*`; those seven historical outputs were restored from their retained review ZIPs after verifying each ZIP's recorded SHA-256 and CRC. All six Phase 6 restored files additionally match its recorded inventory hashes. The Phase 5 performance output matches its archived version; no pre-run hash was captured for that historical output, so byte identity to the immediate pre-run file is not independently established. `historical-evidence-restoration.json` records exact paths, archive identities and restored hashes. No frozen ZIP or candidate build was modified. This was a QA tooling error, not a TV runtime defect or production operation.

## Preservation and cleanup

`protected-before.json` recorded **624** current application/frontend/migration/Phase 16 source paths before runtime changes. Final verification: **621 original paths unchanged**, precisely the three approved TV runtime changes plus one new TV test path, **zero unexpected differences** (`protected-verification.json`). Authentication and migration files within this baseline remain byte-identical. This is a current-task preservation check, not a claim that the pre-existing dirty repository matches Git HEAD.

All **152** files in the retained Phase 9 ON/OFF build manifests still match their recorded hashes (`frozen-build-verification.json`). Frozen candidates were not overwritten. This does not claim a fresh hash verification of every historical package or current production state.

The uniquely labelled PostgreSQL container used temporary storage, no production network/data mounts or named volumes, and a random synthetic credential that is not recorded in reports. Ownership was verified before removal; the container is absent. Browser contexts/server were closed. Workspace-local temporary files, including generated fixture fence databases, were removed. `cleanup.json` confirms zero Phase 20-labelled containers remain. Review builds/evidence are intentionally retained. Production services, databases, protected backups, credentials and media were not accessed for this task; no production drift inspection or health attestation is claimed.

## Remaining issues and next development task

Local success does not clear independent history/admission, zero-loss protected recovery, secure rollback or authentication holds. Real private user/admin sessions and authenticated WebSockets are not requalified by these TV tests: account tests use existing fixture boundaries, and the missing recovery-authority path remains a denial. Protected-backup and held migration launch remain blocked.

Commercial metadata/artwork/provider permissions, reviewed real catalogue data, native assistive-technology acceptance, production image/schema compatibility and operational release authorization remain separate requirements. Live ingestion, public TV activation and all existing production changes remain prohibited.

**Next concrete development task:** add synthetic cross-route browser tests for episode-detail navigation and season changes, including spoiler-state reset and cursor-history isolation; fix only failures those tests reproduce. This can proceed locally without independent infrastructure or modifying quarantined authentication. Do not begin production preparation or remove holds based on this report.

**Final:** Phase 20 COMPLETE (local scope); TV backend PARTIAL; TV frontend PARTIAL; defects 3/3 fixed; independent infrastructure DEFERRED; production deployment NO-GO; production UNCHANGED by this task.
