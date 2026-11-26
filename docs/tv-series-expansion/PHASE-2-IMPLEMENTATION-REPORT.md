# TV Series — Phase 2 implementation report

23 October 2026. **GO for isolated backend review and local Phase 3 frontend work. NO-GO for production release.** All series flags default OFF. No production deployment, database write/migration, container restart, media change or release-hold removal occurred. No Journey or Chess recovery work occurred.

All five planning documents were read before application changes. The implementation extends existing `tv_shows` and shared identities; it does not create an alternative universal movie/title architecture.

## Files and isolation

New application files:

- `app/models/series.py` — 25 additive tables, constraints, indexes and hierarchy relationships.
- `app/schemas/series.py` — bounded catalogue/detail/hierarchy/private-state contracts.
- `app/repositories/series_repository.py` — public visibility, original/alternative-title search, filters, projections and filter-bound keyset pagination.
- `app/api/v1/series_public.py` — catalogue, anime, hierarchy, availability/history and upcoming calendar.
- `app/api/v1/series_account.py` — private watchlist/progress using unchanged authentication/origin checks.
- `app/services/series_ingestion.py` — explicit bounded TMDB adapter and transactional fixture/import application.
- `app/services/series_availability.py` — scoped observations, decisions, stale/outage protection and current-offer projection.
- `alembic/versions/s01a2026series_add_series_domain.py` — frozen series-only migration.
- `tests/test_series_phase2.py` — database, API, security-boundary, lifecycle, ingestion, concurrency and movie compatibility tests.

Exactly three existing files have task additions:

- `app/models/__init__.py`: register the series models.
- `app/config/settings.py`: add `SERIES_ENABLED`, `SERIES_ACCOUNT_ENABLED`, `SERIES_INGESTION_ENABLED`, all `False`.
- `app/main.py`: import/register the two new routers.

Removing only those known additions reproduces each original file's pre-task SHA-256 exactly. Of 388 baseline files inspected, these are the only three changed existing files; the other 385, including frontend, movie endpoints/models and authentication source, remain byte-identical. This matters because the workspace already contains unrelated uncommitted changes: the whole working-tree Git diff is **not** the Phase 2 release scope. See `ops/tv-series-phase2-20261023/scope-check.json`, `phase2.patch` and `inventory.json` for the task-specific evidence/artifacts.

The `ops/tv-series-phase2-20261023/` directory contains local baseline/evidence, the owned disposable PostgreSQL runner, JUnit reports, logs, patch and inventory. Test-only media-directory creation was redirected inside that directory. No production media path or volume was used.

## Database implementation

Migration: `s01a2026series`, parent **`c15a2026auth`**, branch label `series`. The parent is the actual single offline repository head found before implementation. Existing revisions were not rewritten. **This parent belongs to the held authentication work: do not run an unreviewed `alembic upgrade head` on production or implicitly bundle those migrations.** Release-branch/migration lineage reconciliation remains mandatory.

The migration contains only new `series_*` table/index/constraint creation; no ALTER/UPDATE/DELETE/seed operation targets an existing table. Existing `tv_shows`, `tv_show_ott_availability`, movies and shared registries retain their ownership/constraints.

Implemented tables:

- Hierarchy: `series_seasons`, `series_episodes`, `series_subjects`, `series_external_ids`.
- Publication/taxonomy: `series_content_policy`, `series_classifications`, `series_genre_source_map`, `series_provider_source_map`, `series_production_companies`, `series_production_countries`.
- Metadata/provenance: `series_localizations`, `series_aliases`, `series_credits`, `series_images`, `series_external_ratings`, `series_source_assertions`, `series_ingest_runs`, `series_audit_events`.
- Dates/availability: `series_release_events`, `series_availability_observations`, `series_offer_decisions`, `series_offers`.
- Private state: `series_user_state`, `series_episode_progress`, `series_community_ratings`.

Bigint series IDs use an Integer variant only in SQLite fixtures. JSON is JSONB on PostgreSQL. Subjects enforce exactly one real series/season/episode FK, with partial unique indexes. The portable CASE-based exact-one check is equivalent to the design's PostgreSQL `num_nonnulls(...) = 1`, without requiring a fake SQLite SQL function. Hierarchy and season/episode numbering constraints preserve specials (season 0).

Release events retain precision, partial components, actual instants/timezones, territory, evidence and supersession. Database checks reject impossible dates, including non-leap February 29 and missing components. Unknown dates are never replaced by January 1/epoch. Imported source air dates are **ANNOUNCED**, not automatically accepted streaming dates. Exact-day calendars expose only current CONFIRMED/OCCURRED DAY/TIME events.

Availability has separate country/provider/offer/scope observations and current accepted projections. UNKNOWN/incomplete fetches do not remove offers. Two earlier/later complete ABSENT observations are required before accepting absence. Stale observations and review locks cannot override newer/locked current state. Subject row locks serialize offer creation/decision application across workers. No observation time is presented as a confirmed licensing start or OTT premiere. Old TV availability is not dual-written or silently treated as current evidence.

Watchlist and episode progress have distinct ownership and revisions. Deleting list membership does not delete progress. Existing user/session records are reused; no authentication schema or code changed.

## Endpoints implemented

All paths below are under `/api/v1`. Public routes require `SERIES_ENABLED`; account routes require it **and** `SERIES_ACCOUNT_ENABLED`. Flags do not bypass authentication. Public reads are rate-limited and bounded; personal responses and validation/auth denials are private/no-store.

Public:

- `GET /series` — catalogue/discovery and series search.
- `GET /anime` — confirmed anime-classified series projection.
- `GET /series/calendar` — upcoming episode/series/season/streaming events, explicit country/timezone, `from`/`to`, event type and cursor.
- `GET /series/{series_id}` — bounded detail, genres/languages, credits, images, external ratings, season preview and scoped availability.
- `GET /series/{series_id}/seasons`.
- `GET /series/{series_id}/seasons/{season_number}`.
- `GET /series/{series_id}/seasons/{season_number}/episodes`.
- `GET /series/{series_id}/seasons/{season_number}/episodes/{episode_number}`.
- `GET /series/{series_id}/availability` — explicit optional season/episode scope.
- `GET /series/{series_id}/availability/history` — accepted, sanitized observation history.

Authenticated account:

- `GET /me/series/watchlist`.
- `PUT /me/series/{series_id}/watchlist`.
- `DELETE /me/series/{series_id}/watchlist`.
- `GET /me/series/{series_id}/progress`.
- `PUT /me/series/episodes/{episode_id}/progress`.

List limits default to 24, maximum 50. Filters/cursors are validated and bound together; cursors cannot be reused against another filter/user/hierarchy. Series catalogue searches canonical, original and sourced alternative titles, and filters language, genre, first-air year, provider/country, status, distribution and confirmed anime classification. Exact/prefix ranking is deterministic with ID tie-breakers. Wildcards are escaped. Existing movie search/ranking/response groups remain untouched. Full fuzzy series search and the later opt-in mixed `/catalogue/search` contract remain future enhancements; series support currently lives at `/series?q=...` as the initial design prescribes.

Hierarchy lookups enforce parent ownership/public visibility. Draft/adult series and unpublished seasons/episodes do not leak. Episode summaries are spoiler-safe unless requested. Series-level availability does not populate season/episode offers. Anime is never inferred solely from animation, language or origin; web distribution is an independent confirmed facet.

Private writes use existing `require_user` and `require_user_same_origin`, strict payloads, row locks and expected revisions (0 means create). Stale writes return 412; creation conflicts return 409. Caller-supplied user IDs are rejected. Current published catalogue ownership is checked before progress writes. Watched is explicitly user-entered; no video/player tracking is implied.

## Ingestion preparation

`fetch_bundle()` accepts the existing TMDB-compatible client, bounded season list/request budget, explicit rights reference and mandatory shared-quota admission callback. It fetches TV namespaces only, before any database transaction. Existing movie workers/schedules were not modified. There is no production command, bulk importer, enabled schedule or live provider call in this task.

`apply_bundle()` is caller-transaction-owned, idempotent by run key and payload digest, bounded to 2 MB/19 seasons/1,000 episodes. It creates draft TV hierarchy, source assertions, namespace-qualified external IDs, aliases, cast/crew references, image URLs and staged air-date events. It does not download files, publish automatically, infer availability or create confirmed anime labels. New people may be inserted; existing shared people and movie records are not overwritten. Changed external episode identities require reconciliation instead of silently reassigning progress. Existing published metadata is staged rather than overwritten.

A rights reference is an audit input, not proof of a commercial licence. Live sourcing remains prohibited until source permission, quota integration and the later admin/publication workflow are approved. No new external facts or provider permissions were assumed.

## Tests and observed results

Final evidence:

1. **33 passed, 0 failed/skipped on disposable PostgreSQL 17** — `postgres-results.xml`, `postgres-tests.log`. Includes migration upgrade → empty downgrade → re-upgrade; nonempty destructive downgrade refusal; subject/date/uniqueness constraints; model relationships; full new API fixtures; search, country/scope/history; watchlists/progress; real cookie/session-ledger/fence checks with the external admission boundary mocked; quarantine, revocation, expiry and inactive-user rejection; two concurrent PostgreSQL watchlist writers yield one success and one 412; IANA timezone/day-boundary calendar pagination; old/new movie public API equivalence.
2. **49 passed, 1 skipped, 0 failed** — `sqlite-regression-results.xml`: new series suite plus existing `test_search_relevance.py` and `test_public_dedup.py`. The skip is the row-lock contention case, which passed on PostgreSQL; SQLite is not used to claim concurrency qualification.
3. **34 passed, 21 deselected, 0 failed** — `movie-public-final-results.xml`: existing movie home, discovery/language filters, OTT/detail/calendar/source-evidence/trailer regressions. Selection is recorded in the command below.
4. Static Pyflakes checks on the seven new application modules passed; compile checks passed. Formatting was limited to new files. No frontend build was run because no frontend code changed.

Across final runs, repeated tests are not distinct additional coverage: there are 33 new series cases plus 17 existing search/dedup cases and 34 selected public movie cases. The PostgreSQL case exercises a fixture boundary, not production traffic/capacity.

The disposable PostgreSQL uses a unique owned container, tmpfs storage, random loopback port and no production mounts/networks. The runner verifies ownership before deleting it. `postgres-cleanup.json` confirms removal and zero named volumes. No QA container remains from this task. `pg_trgm` was bootstrapped **only in the disposable QA database** because unchanged movie search requires it; the series migration does not install extensions.

Observed failures and limitations are not hidden:

- Initial restricted tests could not create the existing temporary fence fixture. A permitted isolated run resolved that host permission issue. Windows test-owned thread-cached fence handles needed same-thread cleanup in the new test fixture; authentication source was not changed.
- SQLite string boolean defaults and a frozen migration rendering import were corrected; new migration/API tests then passed on both databases.
- Initial PostgreSQL movie-equivalence testing failed because the fresh QA DB lacked `pg_trgm`; that prerequisite was added to the owned QA bootstrap, not production/migration code. Failed evidence is retained in `postgres-before-extension.xml`/`.log`.
- A broader first selection also ran `test_admin_manual_ott_verification_provenance_and_public_upcoming`. It failed at the existing admin-login **503 authentication recovery quarantine**, before OTT verification. `movie-v1-results.xml` retains **34 passes / 1 failure / 20 deselected**. The final public-only selection excludes that administrative test and does not claim it passed. Authentication/recovery files are byte-identical to baseline. A full admin/auth end-to-end run requires the independently qualified trusted recovery authority; this remains outside this phase and remains a release blocker.
- New account tests explicitly mock the **external recovery-admission boundary**; they retain actual signing/expiry, durable per-test session lookup, revocation fence and account/ownership logic. They also force quarantine denial and verify revoked/expired cookie rejection. This does not qualify real external checkpoint durability, authentication disaster recovery or production login availability.

Reproduction (isolated only):

```powershell
# Creates only an owned disposable database, runs new tests, then deletes that QA container.
.venv/Scripts/python.exe ops/tv-series-phase2-20261023/run_postgres.py

# Unreachable default services prevent accidental use of a developer's configured DB/Redis.
$env:DATABASE_URL = 'postgresql+psycopg://fixture:fixture@127.0.0.1:1/fixture_never_connect'
$env:REDIS_URL = 'redis://127.0.0.1:1/0'
$env:ENVIRONMENT = 'test'
$env:SECRET_KEY = 'isolated-series-test-key-not-a-production-secret'
$env:MEDIA_ROOT = 'ops/tv-series-phase2-20261023/test-media'
.venv/Scripts/python.exe -m pytest tests/test_series_phase2.py tests/test_search_relevance.py tests/test_public_dedup.py -q
.venv/Scripts/python.exe -m pytest tests/test_v1_features.py -k '(home or language_filter or public or calendar or primary_ott or missing_imdb or low_confidence or invalid_date_range or trailer) and not admin_manual' -q
```

No production Alembic, Compose, import, restart or session-reset command is provided or authorized.

## Compatibility and rollback

Existing movie endpoint/model and ingestion source files are unchanged. A same-database before/after-router comparison checks search, detail, discovery and calendar response equality, including a movie and TV series with equal-numbered TMDB IDs. Existing movie ranking tests pass. Migration testing preserves a preexisting movie sentinel and its column schema. This is synthetic populated-database evidence, **not a fresh restored production backup or full historical Alembic-chain rehearsal**.

Empty-schema downgrade drops only the 25 new tables in dependency order. A nonempty schema refuses downgrade to avoid silently losing progress/provenance/history. Once used, normal rollback is application/worker flags OFF and qualified previous images with the additive schema retained. Never restore the whole database or cross the authentication checkpoint downgrade boundary as a series rollback. Existing movie/user/security data must remain current.

Migration testing invokes the new revision's Operations in disposable existing-schema fixtures; it never applies `c15a2026auth` or the whole pending chain to any real environment. Before a future release, reconcile that dependency with the approved deployment branch, rehearse on an authorized restored backup, and obtain separate production authorization. Current holds remain binding.

## Known limits and Phase 3 handoff

- Calendar supports up to 31 days and materializes at most 1,000 matched accepted events before timezone-aware chronological pagination. More returns explicit 503 requesting a narrower range rather than truncating/omitting events. This deliberate bounded implementation should become an SQL timezone/keyset projection before larger-scale rollout; it is not a demonstrated capacity target.
- History pagination is ID/cursor-based; additional time-window/provider filtering is future work. Offer previews cap at 50. No Redis projection cache or production workload/load qualification is claimed.
- Localized metadata, external-rating, production-country/company, source mapping, audit and community-rating tables exist; full editing/acceptance services, ratings endpoints, bulk progress/idempotency receipts, complete progress denominator summaries and mixed search are not implemented in this phase. Current progress is paginated episode state. No auto-publication or automated genre/provider reconciliation is enabled.
- Ingestion preserves existing selected values and adds assertions; a reviewed correction/promotion workflow is still needed to apply later metadata changes. New hierarchy stays draft. Existing legacy TV availability needs a separately reviewed dry-run reconciliation. Specialist anime sources and commercial permissions remain unqualified.
- Frontend catalogue/detail/season/episode/provider/calendar/anime/watchlist UI, lazy routes, navigation/accessibility/responsive tests, crawler HTML, series sitemaps and Nginx route eligibility remain Phase 3/later work. Do not index empty placeholders or expose flags prematurely.
- User data retention/account erasure integration, full security-admission integration tests, restored-backup migration rehearsal, source licensing, production resource checks, immutable release/rollback images and operator authorization remain release gates.

Phase 3 can begin locally against fixture data and the disabled-by-default backend. Production remains **NO-GO**. No advertising, recovery, authentication or unrelated feature holds were removed.
