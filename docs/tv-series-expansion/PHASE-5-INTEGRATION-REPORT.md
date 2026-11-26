# TV Series Phase 5 — local integration and release preparation

24 October 2026, Asia/Singapore. **GO for bounded synthetic functional review. NO-GO for production deployment, real-source ingestion or private-feature activation.** One whole-page accessibility check remains failed on an unchanged baseline, and the dense-calendar limit, licensing, authentication and release-safety gates remain open. No production authorization is requested or implied.

## 1. Baseline, scope and holds

All nine prior series architecture/design/Phase 2–4/licensing documents and the actual backend, ingestion, frontend, tests and worker integrations were reviewed. Git HEAD was `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`; **7,024 status lines** were captured before changes. No reset, stash, clean, branch switch, commit or unrelated working-tree overwrite occurred.

Evidence is under `ops/tv-series-phase5-20261024/`. `baseline.json` captures 657 existing source/test/migration/configuration files. **Six existing files changed; the other 651 remain byte-identical.** Changes are confined to the TV frontend and its README/tests:

- `frontend/src/features/tv/Navigation.jsx`: one main **TV Series** disclosure, containing only Discover, Calendar and All Series.
- `frontend/src/features/tv/components.jsx`: the same three section links with active-page semantics.
- `frontend/src/features/tv/Catalogue.jsx`: All Series heading and a dedicated Discover mode with reviewed anime/web filters.
- `frontend/src/features/tv/TvApp.jsx`: additive `/series/discover` route; existing series/anime/web/account deep links remain.
- `frontend/src/features/tv/Tv.test.jsx`: updated navigation expectations and three added discovery/navigation tests.
- `frontend/src/features/tv/README.md`: current navigation, isolation and QA documentation.

New application file: `frontend/src/features/tv/sections.js`, the small shared section registry. New backend-test file: `tests/test_series_phase5.py`. No backend application, shared App/shell, global CSS, package/lockfile, infrastructure, migration, authentication, game, movie, media, Journey or Instagram implementation was changed. The remaining new files are this report and isolated QA/release artifacts. See `inventory.json`, `scope-check.json` and `phase5.patch` for exact hashes/deltas.

Production execution, all existing workstream holds, authentication recovery restrictions, paused Chess recovery and advertising restrictions remain in force. `holds.json` records these limits. Historical coordination evidence is referenced, not misrepresented as a newly confirmed owner/window. No production inspection or external deployment-conflict clearance is claimed by this local task.

## 2. Integrated functionality

The existing Phase 4 importer, PostgreSQL persistence and Phase 2 APIs feed the current Phase 3/5 frontend through a real loopback API. The synthetic pilot imports and reimports **4 series, 8 seasons, 16 episodes, 28 subjects, 28 external IDs, 24 artwork references and 8 aliases**, preserving stable entity counts and a same-numbered movie sentinel. Thirty additional public synthetic database fixtures exercise actual browser cursor navigation; they are clearly distinguished from the four imported titles.

Verified locally: catalogue/discovery, separate series title search, details, seasons/episodes, reviewed anime/web classification, calendar projection and scoped OTT display. The pilot's publication/classification/date/offer decisions are explicit **synthetic review fixtures**, not an automatic publication policy or verified facts about real programmes. Source assertions/provenance and draft/verification rules remain unchanged.

Navigation now has one new main entry, **TV Series**, with **Discover / Calendar / All Series**. Discover provides reviewed anime and web-series filters using existing backend contracts. Legacy `/anime` and `/series/web` links still work. Watchlist, Continue Watching and Recommendations are not advertised as completed sections. The section registry can grow after their independent gates are satisfied. Existing primary navigation links remain unchanged.

Movie search URLs/ranking/contracts stay separate. TV search uses `/api/v1/series?q=...`; series responses retain `kind=series`, canonical series paths and reviewed classification. No title is injected into a movie result group, and no existing movie page is edited.

## 3. Calendar and availability

New backend tests independently verify SERIES_PREMIERE, SEASON_PREMIERE, EPISODE_AIR and STREAMING_RELEASE, complete dates and country scope. Broadcast/global `ZZ` events remain visible alongside the chosen territory; streaming events match their explicit country only. Existing timezone, midnight/DST, date precision, invalid-date and hierarchy tests remain in the passing series suites. No broadcast date is inferred as an OTT release date.

The UI supports event type, date range, country and timezone. **Calendar provider filtering is not implemented by the existing contract and is not advertised as supported.** Provider filtering is available in the separate series catalogue; scoped provider IDs/evidence are preserved. This task does not invent a calendar filter or exact provider date.

Four synthetic reviewed series-level offers exercise provider display. Season/episode views do not inherit those offers. Checked time is not called a verified streaming premiere; missing evidence remains unknown. No real TMDB/JustWatch response or artwork is fetched.

## 4. Authentication limitations

Watchlist, episode progress and explicit watched/unwatched controls remain behind existing server/client account flags, OFF by default. The inherited Phase 2 tests exercise actual test signing/session/revocation/ownership/revision behavior while mocking the **external trusted recovery-admission boundary**, and separately verify fail-closed denials. Frontend tests cover mocked successful writes, quarantine denial and no fallback/retry writes. No authentication source or security check was changed.

**Real production login, external checkpoint continuity, end-to-end trusted account writes and administrator operations remain UNQUALIFIED.** The prior administrator-dependent regression failed at login with the known recovery-quarantine 503 before its business flow. That failure is recorded in the Phase 2/4 reports; it was not repeatedly rerun or converted into a PASS here. Production private feature flags must remain false until the separate authentication workstream qualifies them.

## 5. Tests and browser evidence

- **67/67 passed on disposable PostgreSQL 17** — Phase 2, Phase 4 and seven Phase 5 cases, including migration/empty reverse/populated reverse refusal, relationships/constraints, ingestion/idempotency, source protection, worker/quota isolation, API/account fixture checks, calendar country/kind checks, OFF without database access, large-data pagination and dense-calendar refusal. Evidence: `postgres-results.xml`, `postgres-tests.log`.
- **7/7 new Phase 5 cases passed on SQLite** — `sqlite-integration-results.xml`. SQLite does not establish PostgreSQL concurrency; that remains covered by the database suite.
- **56/56 existing movie/search/calendar/public regressions passed**, 16 administrative/request/contact/comment cases deselected — `movie-search-calendar-results.xml`. Fixed Python hash seed 0 preserves reproducibility of the existing movie fixture's hash-derived IDs. No movie tests/source were edited.
- **260/260 frontend tests passed** — the existing site/movie and protected game/Chess selection plus 23 TV cases. Exact selection and results: `frontend-test-selection.json`, `frontend-regression-results.json`. This is not a claim of live multiplayer, payment, publishing or actual account acceptance.
- **116 protected-browser records passed** — 96 existing-route comparisons across frozen baseline/current OFF/current ON and two engines, eight OFF-route checks, six native-keyboard diagnostics and six network-containment records. Existing main content/title/links and primary navigation match. The added movie calendar/OTT fixtures use their actual response contracts. Evidence: `compatibility-results.json`.
- **48 TV functional/responsive scenarios passed** — eight routes × 320/768/1440px × Chromium/Edge and WebKit. Actual local PostgreSQL/FastAPI responses, cursor next/previous, reviewed anime/web filters, one TV entry/three section links, unique H1/named controls, bounded card count, no normal-size horizontal overflow, reduced-motion context, noindex, keyboard activation and supplied-provider rendering. Evidence: `browser-results.json`.
- Four review screenshots were recaptured after correcting only the QA server's SVG MIME type; the unchanged branding asset then rendered correctly. Synthetic poster success and deliberate failure/fallback are tested; no real image download occurs. The desktop catalogue and mobile detail/fallback were visually inspected.

### Accessibility failure retained

At **320px and 200% root text size, WebKit's document is 328px wide**. The overflowing nodes are the existing `OTT Tracker` brand spans. The frozen Phase 3 baseline reproduces identical dimensions; the current TV content itself is 320px wide with no internal overflow. The Chromium whole-page zoom case passes.

`browser-results.json` deliberately records the WebKit whole-page item as **`pass:false`**, separate from the 48 TV functional scenarios. `zoom-probe.json` contains the baseline comparison. It has not been relabeled a global accessibility PASS, and shared header/CSS was not changed under this TV-only task. A separately scoped baseline-header fix/review is required before closing that gate.

Default WebKit full-link sequential Tab traversal also remains **UNQUALIFIED under the installed native keyboard policy**, reproduced on a native two-link/button page. Explicit link focus/Enter activation works. No screen-reader, physical-device, comprehensive contrast/axe or formal WCAG certification is claimed. These limits remain visible rather than being bypassed with custom tabindex or browser settings.

### Development failures and corrections

The first TV test run caught a Windows case-insensitive module-resolution collision: `navigation.js` competed with `Navigation.jsx`. The registry was renamed to `sections.js`; final frontend tests/builds pass. No shared router fix was needed.

Browser harness issues were diagnosed and corrected without application/security changes: newly added movie calendar/OTT fixtures initially lacked required response fields; the real consent dialog intercepted pagination until the test clicked **Reject optional**; exact label-text matching included native option text, while the accessibility tree correctly named the combobox “Series type”; and a filter assertion ran against the old 24-card DOM before the specific filtered response committed. Tests now wait for that response/current one-result state without changing expected counts. Retained diagnostic files distinguish those failures from the final checks. Completed backend suites were not repeated for browser-only harness repairs.

## 6. Performance findings

Bounded dataset: **1,000 series, 24 seasons and 1,200 episodes**. Serial FastAPI TestClient measurements use nine samples per endpoint, including the first request, with a real disposable PostgreSQL connection. The database container has a 2-CPU/768MiB cap; the host-side API process is not container CPU-limited. This is a small synthetic benchmark, not concurrent sustainable capacity, production latency, field Core Web Vitals or an SLO qualification.

- Catalogue (24 rows): p50 **4.082 ms**, p95/p99 **18.423 ms**, maximum **2 SQL statements**, 7,205 response bytes.
- Exact synthetic title search: p50 **4.228 ms**, p95/p99 **8.041 ms**, maximum **2 statements**.
- Series detail: p50 **8.634 ms**, p95/p99 **14.340 ms**, maximum **10 statements**.
- Season detail: p50 **5.625 ms**, p95/p99 **6.706 ms**, maximum **6 statements**.
- Episode page (24 rows): p50 **3.198 ms**, p95/p99 **3.454 ms**, maximum **3 statements**.

With n=9, nearest-rank p95 and p99 both equal the largest sample; they are not precise tail estimates. No errors occurred in these sampled requests. Complete catalogue traversal returned 1,000 distinct IDs and a heavy-season traversal returned 50 distinct episodes without omissions/duplicates. Responses stay paginated instead of serializing the full 1,200-episode dataset. PostgreSQL EXPLAIN ANALYZE/BUFFERS evidence is retained in `performance.json`.

**Dense-calendar limitation:** 1,001 accepted events within the selected range cause the existing explicit 503 budget refusal. A single dense day cannot be repaired by narrowing the range. This is a passed safety/refusal assertion, **not passed high-density calendar capacity**. SQL chronological/timezone keyset pagination remains required before a worldwide/high-density launch. No rate limit, deadline, authentication gate or query cap was weakened to obtain a PASS.

Both optimized Vite review builds pass. The ON TV JavaScript chunk is **27,823 bytes / 8,248 gzip**, with TV CSS **6,343 / 1,856 gzip**. All JS/CSS outputs together are **1,553,155 / 475,504 gzip** for ON and **1,552,589 / 475,372 gzip** for OFF; these totals include lazy game/site modules and are not initial transfer size. The TV chunk is still emitted in OFF output, but all four OFF-route browser checks per engine confirm it is not requested and no TV API call occurs. No dependency was added.

Posters have reserved dimensions/lazy loading, and browser checks exercise generated SVG image success plus deliberate failure. Screenshot/image tests do not establish real-media permission or field layout-shift metrics.

## 7. Licensing and production protection

`DATA-SOURCE-LICENSING-REVIEW.md` remains binding. No applicable TMDB commercial/data/artwork or TMDB/JustWatch permission is independently verified. API key presence is technical access only. Live ingestion, provider collection, artwork downloads and automated production schedules remain disabled. Existing provenance, review state and confidence requirements are unchanged. All third-party browser traffic is blocked; known synthetic artwork URLs are fulfilled in-process with generated SVG.

No production data, media volume, container, configuration, cache, signing key or session state was accessed for mutation. No production load test or migration ran. The QA database uses a unique ownership label, tmpfs, a random loopback port and synthetic credentials, with no production mounts/networks. `postgres-cleanup.json` and `pilot-cleanup.json` confirm removal; API/browser servers close in `finally`, and no named volume was created.

## 8. Review candidate, migration and rollback

`RELEASE-PLAN.md` defines migration/feature-flag order, backup/restore requirements, compatibility checks, smoke tests, monitoring, stop conditions and rollback. `build-manifest.json` binds all OFF/ON files; `asset-retention-manifest.json` binds 152 baseline/current hashed asset names with no equal-name/different-byte conflict. This is a local retention proposal, **not verification of production Nginx/Cloudflare/cache behavior**.

The content-addressed `review-snapshot.zip` contains the four phase patches, allowlisted series sources/tests, reports/manifests and local static outputs. Its SHA-256 is in `archive-manifest.json`. It is an independently reviewable held snapshot, **not an approved production OCI image**. Review builds intentionally blank analytics configuration and disable advertising/private TV; they must not be deployed as production configuration. Preserve the approved production analytics/consent behavior in any separately qualified actual release.

No Phase 5 migration exists. Existing `s01a2026series` depends on held **`c15a2026auth`**. Its lineage must be reconciled against the actual installed production revision and rehearsed on an approved fresh restored backup before any production migration. Fixture tests of the series revision do not qualify the full held chain. Never use an unreviewed `alembic upgrade head`.

Future order: approved baseline/backup/recovery qualification → approved additive schema → compatible API/worker OFF → frontend OFF → independently approved public data/API/UI exposure. Account flags remain OFF until auth qualification. Source and schedule flags remain OFF until licensing, mappings, combined movie/series source quota and resource qualification. No generic beat/worker start is proposed here.

Rollback disables only series exposure/admission, drains only bounded series work and restores separately qualified pinned images while retaining additive schema/history/progress and old/new client assets. Do not restore the whole database, drop populated tables or regress the independent authentication recovery gate. Exact production forward/rollback image digests, owner/window/hold acknowledgements and current production baseline remain required inputs; none is invented from Git or bundle hashes.

## 9. Readiness and next phase

**Local functional integration: GO within the tested synthetic/bounded scope. Whole-page accessibility: one retained FAIL and native WebKit full-link Tab UNQUALIFIED. Production release/live sources/private activation: NO-GO.**

Remaining blockers: verified source/artwork/provider permissions and real-data review; authentication recovery/private-flow qualification; approved production baseline/images, operational ownership/holds and rollback asset serving; migration lineage and fresh-restored-backup rehearsal; dense-calendar SQL pagination; the preexisting zoom/header issue and remaining device/assistive-tech checks. Existing admin/publication controls, comprehensive taxonomy/facets, episode-still public UI, crawler parity/indexing and combined provider budgets remain separately scoped work, not silently marked complete.

Recommended next phase: review the held source/static snapshot, resolve the calendar/query and baseline accessibility limits under explicit scope, and prepare the review/publication workflow while owners resolve rights, authentication and release lineage. Do not activate schedules or fill production with synthetic titles. Production remains unchanged and all existing holds remain binding. Stop here; no deployment approval is sought while mandatory gates are open.
