# TV Series Phase 6 — blocker resolution

24 October 2026, Asia/Singapore. **GO for isolated review of the calendar fix. Production, private-feature activation and live-source ingestion remain NO-GO.** All existing release holds remain binding. No production connection, deployment, database operation, container restart, environment change, media operation, advertising activation or Chess recovery was performed.

## 1. Summary and preflight

Read the ten existing documents in this directory, the coordination record and Phase 5 review package before application edits. Git HEAD: `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. The Phase 5 ZIP remains SHA-256 `463211d4961b74f8dc8bdb5c0e0b83738ad438e667e4481242e8d60286bd71c7`; all 283 entries passed ZIP CRC validation.

Evidence directory: `ops/tv-series-phase6-20261024/`. `status-before.txt` records **172,848** porcelain lines with `--untracked-files=all`; this expands untracked directories and is not directly comparable to the earlier condensed 7,024-line status. Git reported inaccessible historical temporary output directories; the status is not claimed exhaustive inside those denied directories. No reset, stash, clean, checkout or broad staging operation occurred. `baseline.json` captures 659 existing source/test/migration/configuration hashes. `preflight.json` records the offline migration graph, source-default flags and holds. Installed production revision and live deployment ownership were not queried.

The dense-calendar refusal is resolved in isolated tests. No new migration, dependency, frontend source change or authentication change was necessary.

## 2. Existing-feature protection

`scope-check.json` confirms **657/659 captured existing files unchanged**. The two changed existing files are the series public API and its Phase 5 test. Movie models/endpoints/ranking/calendar, shared App/header/CSS, all frontend source, Games/Chess/rooms, community, donations, account/auth/recovery, administration, Instagram, SEO/sitemaps, ingestion, workers, migrations and captured infrastructure configuration remain byte-identical. Nothing was deleted.

Movie regression tests and baseline browser comparisons pass within their fixture scope. These checks do not certify live payments, signed-in administration, real multiplayer, external services or current production drift. No production drift inspection was performed; production remains untouched by this task, rather than certified unchanged by every other actor.

## 3. Exact changes

- `app/api/v1/series_public.py`: database-side local-date/ID ordering and continuation filter; fetch at most `limit + 1` events. Only the calendar function and SQLAlchemy `case` import changed.
- `tests/test_series_phase5.py`: replace the obsolete expected 1,001-event refusal with continuation/disjoint-page assertions; add an evidence-directory override so new PostgreSQL measurements do not overwrite Phase 5 evidence.
- `tests/test_series_phase6.py` (new): 100/500/1,000/5,000-event traversal, same-day stress, DST/fractional timezone/tie ordering, before-fix reproduction and transactional migration/data-retention tests.
- This report, `PHASE-6-RELEASE-CHECKLIST.md`, and isolated tooling/evidence under `ops/tv-series-phase6-20261024/`.

`phase6.patch` is the task-specific application/test delta; `inventory.json` identifies retained review files. Do not use the whole dirty working tree as a release package. Existing Phase 2–5 changes are separate prerequisites, preserved in their original packages.

## 4. Dense-calendar cause and fix

The old implementation selected 1,001 matching rows ordered by ID, refused more than 1,000, then converted, sorted and paginated in Python. A single 5,000-event day could not be repaired by narrowing the date range. `calendar-before.json` reproduces that exact **503** using the captured old router against the owned synthetic PostgreSQL database.

The new query retains visibility/hierarchy, precision, accepted state, territory and 31-day bounds. A bounded SQL CASE maps TIME events to the requested local day using at most 31 ZoneInfo-derived UTC intervals; DAY events retain their supplied date. This keeps Python response conversion and database ordering on the same timezone rules, including the 25-hour New York DST day and Kathmandu's fractional offset. No fixed UTC offset is substituted for an IANA timezone.

SQL applies `(local_day, id)` ordering and the existing filter-bound `[ISO date, integer ID]` cursor before `LIMIT limit+1`. The default page remains 24 and maximum 50. Python receives at most 51 events, with bounded select-in hierarchy loading. Cursors and response contracts remain compatible with the previous frontend. No total count, silent truncation, raised range limit or rate-limit bypass was added.

The database still evaluates eligible matches and performs a top-N sort; this is bounded application materialization, **not constant-cost database work for arbitrarily large catalogues**. Existing indexes were retained: measured 5,000-row plans did not justify another schema revision. Worldwide datasets, concurrent traffic and more selective index designs remain future measurement work.

## 5. WebKit text zoom

`zoom-results.json` independently repeats 320px/200% root text sizing against frozen Phase 3 and current builds in both engines. Chromium document/TV widths are 320px. WebKit document width is **328px in both**, while TV content width/scroll width remain 320px. Offscreen elements are the unchanged shared `OTT Tracker` brand spans, reaching approximately 327.72px.

**Investigation PASS; whole-page WebKit zoom FAIL, preexisting and unresolved; TV content PASS.** No shared-header/CSS fix was made without its separate compatibility review. The ordinary 320/768/1440px TV layouts pass. Native WebKit sequential traversal of every link remains UNQUALIFIED under the installed default keyboard policy; explicit focus/Enter works. No screen-reader, physical-device or formal WCAG certification is claimed.

## 6. Authentication status

Private TV features remain OFF by default and blocked for production. The existing series tests retain actual fixture cookie signing, expiry, durable session lookup, revocation, account/ownership, same-origin and revision checks, but mock the **external trusted recovery-admission boundary** for isolated happy paths. Separate tests force quarantine denial and reject revoked/expired cookies.

These are isolated security-boundary tests, not a trusted external-authority integration or actual production sign-in qualification. Earlier real administrator login tests stopped at the existing recovery-quarantine 503; that blocker was not bypassed or reclassified. No quarantined authentication source was changed and unrelated authentication recovery suites were not rerun. Real private watchlist/progress/admin workflows remain **UNQUALIFIED** until their independent workstream closes the security hold.

## 7. Migration validation

There is still one series revision, `s01a2026series`, parent **`c15a2026auth`**, offline head `s01a2026series`, branch `series`. The held authentication parent is a mandatory unresolved release-lineage gate. This task did not run the full historical chain or stamp a database to skip it.

Static review confirms creation of 25 new series tables, their constraints/FKs/indexes, without existing-table ALTER or DML. Disposable PostgreSQL tests exercised:

- Transaction abort after upgrade restores the prior schema and rows.
- Upgrade → empty downgrade → re-upgrade.
- Populated legacy movie, TV and user fixtures; all **88 preexisting tables' row snapshots** remain equal.
- FK, uniqueness, subject/date checks through the Phase 2 suite; index/FK/check inventory retained in `migration.json`.
- Populated TV watchlist/progress retained when destructive downgrade is refused.

**PASS for the directly invoked series revision on synthetic existing schema. UNQUALIFIED for the approved production release graph and fresh production-backup restore.** No production database was accessed. Normal application rollback keeps additive schema/history/progress; dropping populated tables is prohibited as routine rollback. See the checklist's separate disaster-recovery conditions.

## 8. Licensing review

`DATA-SOURCE-LICENSING-REVIEW.md` remains binding. The repository evidence search was repeated; matching document paths are in `licensing-evidence-paths.txt`. Reviewed evidence includes `docs/journey-final-readiness/CONTENT-LICENSING-REVIEW.md`, Journey application/privacy reports, `docs/OTT_RESEARCH.md`, `docs/ADMIN.md`, historical poster-recovery reports and the series architecture/source review. These describe capability, attribution requirements or unresolved rights; none establishes a new commercial grant.

Verified authorization: owner-approved synthetic isolated development only. No independently confirmed applicable TMDB commercial TV metadata/artwork or TMDB/JustWatch provider-feed permission was found in this reviewed scope. This does not prove that a private agreement cannot exist elsewhere. API credentials and a rights-reference string are not legal approval; no credential values were read into reports.

Required: dated rights-register evidence for commercial TV metadata and redistribution/cache/retention scope; posters/backdrops/stills and hosting versus hotlinking; provider/territory/season scope; TMDB approved attribution/non-endorsement and applicable JustWatch attribution/link requirements; expiry/territories/custodian. Any additional anime/IMDb source needs separate approval. No live metadata/provider API request or artwork download occurred. Local synthetic fixtures/tests are allowed; live ingestion, source collection, artwork downloads, schedules and unapproved publication remain prohibited.

## 9. Flags and navigation

Backend defaults remain false: `SERIES_ENABLED`, `SERIES_ACCOUNT_ENABLED`, `SERIES_INGESTION_ENABLED`, `SERIES_SCHEDULES_ENABLED`, `SERIES_AVAILABILITY_ENABLED`; rights references remain empty. Frontend TV/account switches require literal `true`, with account additionally requiring TV. Tests explicitly enable only isolated processes. No beat or Celery worker was started.

OFF API routes return 404 without schema/database access. OFF frontend routes use existing not-found behavior, do not request the TV API/lazy chunk and leave primary navigation unchanged. ON navigation remains exactly **TV Series → Discover / Calendar / All Series**; anime/web discovery stays inside the section. Unfinished personal/recommendation links are not exposed. Deep links, reload, cursor controls, back/forward and native keyboard activation passed locally. Existing movie navigation/search/calendar contracts remain separate.

## 10. Backend tests

- **75 passed** on disposable PostgreSQL 17: Phase 2/4/5/6 suites, including new calendar and migration tests — `postgres-results.xml`/`postgres-tests.log`.
- **14 passed, 1 PostgreSQL-only skip** in the Phase 5/6 SQLite selection — `sqlite-results.xml`. The skipped transactional-DDL case passes on PostgreSQL.
- **56 protected movie/search/dedup/public API tests passed, 16 deselected** — `movie-results.xml`. Selection explicitly excludes admin/request/contact/comment workflows; it is not a full authentication/admin PASS.
- Compile checks pass. Existing FastAPI/Starlette deprecation warnings remain.

The first new migration fixture omitted required season/episode names and was correctly rejected by NOT NULL constraints. The fixture was corrected, not the schema. `initial-migration-fixture-postgres-results.xml` retains **74 passes/1 failure**. An initial continuation test incorrectly omitted bound date parameters and received a cursor error; `sqlite-initial-harness-failure.log` retains it. Final assertions were not weakened.

## 11. Frontend tests and builds

**260/260** selected existing TV/site/protected-game frontend tests pass — `frontend-regression-results.json`, selection file and log. Both optimized OFF/ON Vite builds pass. All **76 files per build are byte-identical to Phase 5**. `build-manifest.json` binds every file and proves equality. React Router's existing ignored `use client` bundling warnings remain.

OFF manifest identity: `83f8a1569faa131a7e5839162b3292c57840d49f153a03ddc9fa86d64ad0c7ce`. ON: `ad5d617e2b867982137298cd001275261370d820db160bda3a5690934a8b7634`. These are SHA-256 values of canonical file-hash manifests, **not Docker image digests**. Builds intentionally blank analytics and disable advertising/private TV for QA; they must not be deployed as production configuration.

## 12. Browser evidence

- **116 protected-route/flag/native-policy/network records pass** against frozen baseline and current OFF/ON builds in Chromium/Edge and WebKit — `compatibility-results.json`. Includes existing movie calendar and OTT, Chess/games/join, home/discovery/search/detail, community, account/admin screens, donations/support and Instagram guarded routing with synthetic APIs.
- **48 ordinary TV functional/responsive scenarios pass** (eight routes × three widths × two engines) using real loopback API/PostgreSQL responses — `browser-results.json`. Its separate whole-page zoom record retains the WebKit FAIL; it is not 52 blanket passes.
- **8 dense/slow/error/sparse scenarios pass** — `dense-browser-results.json`: six calendar combinations at 320/768/1440px and two sparse-metadata checks. They verify disjoint 24-item pages, reload/history, keyboard activation, four separately seeded season premieres and four series premieres, empty dates, explicit 503, retry and a delayed response.
- **4 heavy-season scenarios pass** — `heavy-browser-results.json`: 5,000 published episodes in one season, mobile/desktop, both engines; only 24 episode rows rendered, next/previous pages disjoint and restored.

All external browser traffic is blocked; optional consent is rejected through the actual UI. Poster success uses inert locally generated SVG. The first poster-failure check timed out with context-wide mutable failure injection; explicit per-page abortion then passed. The original timeout is retained in `image-fault-initial-failure.json`; caching is not asserted as its proven cause.

The dense harness first used an exact label locator that found zero elements; `dense-locator-probe.json` confirms the native combobox locator finds one. It was corrected. A subsequent run reached the unchanged 120/minute limiter and received **429**, retained in `dense-rate-limit-failure.json`. Final proxy reads are serialized with at least **650ms spacing**, rather than resetting counters, changing identities or relaxing the limit. Slow-browser times include this deliberate pacing.

## 13. Measurements and limits

Synthetic PostgreSQL calendar measurements: nine serial TestClient samples per workload, limit 50; p95/p99 are nearest-rank maxima at this small sample size. They are not production SLO or concurrent-capacity qualification.

- 100/month: p50 **8.498ms**, p95/p99 **25.745ms**; 10,320-byte maximum page; all 100 IDs across 2 pages.
- 500/month: **11.483 / 150.591 / 150.591ms**; 10,453 bytes; all 500 across 10 pages. The tail outlier is retained; its exact scheduling/resource cause was not established.
- 1,000/month: **11.824 / 29.150 / 29.150ms**; 10,472 bytes; all 1,000 across 20 pages.
- 5,000/month spread: **15.494 / 31.157 / 31.157ms**; 10,776 bytes; all 5,000 across 100 pages.
- 5,000 on one date: **16.107 / 27.819 / 27.819ms**; 10,301 bytes; all 5,000 across 100 pages.

All traversals match expected date/ID order without omissions or duplicates; all sampled requests succeed. Maximum 3 SQL statements/page, maximum 51 event rows materialized. Separate Python tracemalloc request peaks range **353,452–526,272 bytes**; these are Python allocations, not process RSS or database memory. Retained EXPLAIN ANALYZE/BUFFERS first-page execution times range **0.491–6.840ms**. PostgreSQL was capped at 2 CPU/768MiB; the host Python API was not CPU-capped. One early QA sample showed 692MiB/768MiB and 47.54% CPU, including tmpfs/shared/cache costs; this is not ample headroom or a production capacity claim.

Dense browser DOM contains 24 events/about 285 total nodes. Artificial 350ms calendar delay plus rate-respecting proxy pacing produced **880–1,399ms** readiness in the six scenarios; this is not unpaced API latency. Chromium exposed approximately **8.21–8.33MB** JS heap; WebKit heap telemetry was unavailable. Heavy-season initial readiness was **863–887ms**, 24 episode nodes/about 260 total nodes, maximum observed series response **3,306 bytes**, Chromium heap approximately **5.83–5.92MB**. No memory-leak or sustained/concurrent capacity claim follows from these short runs. The previously measured 1,000-title catalogue/1,200-episode benchmark was rerun in the passing backend suite (`performance.json`).

## 14. Remaining blockers

Production release graph/held auth parent; authorized fresh-backup migration rehearsal; actual immutable production API/worker/frontend and rollback image identities; current production compatibility/cache/asset serving and operational holds/owners/window; source/artwork/provider permissions, attribution and real reviewed data; real private authentication; existing global WebKit zoom and full-link keyboard/device/assistive-technology qualification. Admin publication/reconciliation, crawler parity/indexing and combined movie/series source quota also remain separately scoped. All new pages stay noindex. No unresolved gate is converted to approval.

## 15. Release readiness and cleanup

The checklist contains the proposed order, backup/restore and data-preserving rollback requirements. Review snapshot/manifest/patch artifacts are held **local evidence, not an executable production release or approved OCI image**. No production command is authorized. Keep the existing Phase 5 archive intact.

UUID-labelled PostgreSQL containers used tmpfs, random loopback ports, synthetic credentials, no production mounts and no named volumes; ownership was checked before removal. `final-cleanup.json` verifies **zero remaining Phase 6 containers**. API/static servers and browsers completed their finally cleanup. Dense/heavy harness logs initially shared filenames during concurrent runs; final per-scenario JSON remains separate and authoritative, and the runner now gives dense/heavy logs and cleanup files distinct names. No unrelated resource was removed.

## 16. Phase 7 recommendation

Review the scoped calendar patch and held source snapshots. Next technical work should qualify an approved release/migration baseline on an authorized restore, complete the publication/rights workflow and separately review the shared-header accessibility issue. Measure broader title-diverse/concurrent calendar traffic before global scale claims; retain finite paging and rate limits. Resolve private authentication only through its held workstream. Source permissions, release coordination and explicit production authorization remain human gates. **Stop here: isolated remediation complete; production remains NO-GO.**
