# Missing movie reconciliation — implementation and release review

12 October 2026, Asia/Singapore. Reference: Odiyan, TMDB 1541720, IMDb tt43588013, local movie 46958. The 2018 film remains local movie 10575 / TMDB 461166 / IMDb tt6707906.

## Status

- Subsequent approved five-movie worker-only production pilot: **complete and verified**; see [pilot release report](missing-movie-reconciliation-pilot-20261012.md). Recurring reconciliation remains disabled. The following bullets record the preparation evidence before that pilot.
- Implemented locally; automatic imports and the new beat entry are disabled by default.
- Local regression suite: 95 passing tests, including existing discovery, backfill, Deep Search and local search.
- Service-specific API and worker candidates: 95 passing tests each. The worker test-copy fixture accepts an absent multiplayer `close` helper; no production multiplayer code was changed.
- Disposable PostgreSQL: five checks passed, covering overlapping-session locks across commits, TMDB uniqueness, rollback of a losing IMDb reservation, real undated ingestion, and an actual concurrent IMDb reservation race through the existing ingestion workflow.
- Production dry run: read-only PostgreSQL session, no checkpoint/candidate/movie writes and no Discord messages. No production deployment/restart was performed by this task.
- Important concurrent-release observation: the API image changed independently during this work and picked up a preliminary snapshot of local reconciliation code. Worker/beat retained older code, and the new schedule was absent. The API's reconciliation flag was false. Therefore this is **not an enabled or completed production rollout**. Reinspect live image identities before any approved release.

## Audit findings

The original exclusion occurs before ingestion: scheduled regular discovery supplies primary-release-date bounds for the current year and next two years; weekly discovery supplies a bounded past/future date window; catalogue discovery supplies primary-release-year filters. Undated records cannot satisfy those filters. Import validation already accepts corroborated in-production records without a date, but those records never reach it through dated scans.

Other coverage gaps:

- Regular discovery uses eight priority languages. Manual/weekly and bulk ingestion use the eleven primary-language codes. Seven additional enabled language definitions are omitted from those lists. The new job uses all enabled definitions.
- Weekly/manual international discovery applies vote floors (English 20; several other languages 5). The scheduled catalogue reconciler overrides vote floors to zero. Malayalam has no vote floor. These are different intentional quality policies; none explains Odiyan.
- Manual/weekly scans are capped by `MOVIE_DISCOVERY_MAX_PAGES_PER_LANGUAGE`; regular discovery samples page 1 plus a rotating continuation page per year. These are bounded samples, not completeness guarantees.
- Bulk catalogue history begins in 2011. The older completed Malayalam checkpoint began in 2015. Its zero-error completion only establishes completion of that bounded, dated scan.
- `tmdb.catalogue_reconciliation` runs every six hours with independent current/future/history checkpoints and `restart_completed=False`. Already-completed segments can miss later additions to older years. The new date-free scan can also reconcile dated omissions.
- Legacy manual `tmdb.sync_movies` uses an India watch-market filter for international films. Legacy incremental sync restricts origin country to India and stops after a page containing no new IDs. Neither is used by the new job. These legacy commands also update existing metadata, so they are unsuitable for this additive reconciliation.
- Existing title conflict detection requires a known year and caps candidate rows at 500. The new resolver indexes all local original and alternate titles, checks language/year and treats uncertain collisions as review items.
- Existing metadata enrichment can skip a duplicate external ID. Reserving the unique IMDb identity **before enrichment commits** now protects both active discovery and bulk import from leaving a second movie without its IMDb ID when concurrent importers race.

Adult/video exclusion and the existing sub-40-minute feature-film policy remain intentional. TV endpoints are not queried. Sparse or malformed identities are rejected or reviewed with a recorded reason rather than admitted merely to increase counts.

Individual export, changes-feed or language-feed failures are recorded as partial runs without advancing the failed cursor; other sources continue within the request budget. Provider rate limits stop the run, and pending work remains resumable.

## Sources and coverage

1. `/movie/changes`, with a configurable 1–14-day lookback and resumable page/item offsets, gives recently changed records bounded priority. Changes do not prove announcement dates.
2. Date-free `/discover/movie`, filtered only by each enabled original language, rotates popularity pages without country, year, release-date, watch-market or vote filters. It is capped at 500 pages and has a changing result order; it cannot guarantee all undated movies.
3. The official daily **movie-only ID export** adds an ascending ID sweep independent of date, popularity, language and country. It is streamed from a compressed temporary file, with compressed/expanded size caps and a bounded selection heap. Only selected IDs receive detail calls. Files are deleted automatically on exit. Cursor progress is independent of export line ordering; IDs added below the cursor are considered on the next sweep.

TMDB documents Discover filters and [daily ID exports](https://developer.themoviedb.org/docs/daily-id-exports). The export is an ID inventory, not full metadata. No nonexistent “undated-only” API parameter is assumed. Search, Upcoming and Find are not relied on as exhaustive announcement feeds.

Supported enabled languages: Malayalam, Tamil, Telugu, Hindi, Kannada, Bengali, Marathi, Punjabi, Gujarati, Odia, Assamese, English, Korean, Japanese, Chinese, Spanish, French and Thai. All countries are eligible. Disabled language definitions remain disabled.

The real movie export contained both 1541720 and 461166. An automated export-source regression uses Odiyan's actual TMDB/IMDb identity and imports it without a title query or manual movie request. The real first bounded sample does not happen to select that ID, and it is already local; importing another copy would be incorrect.

Limitations are explicit: the full export exceeds 1.25 million IDs, and its fields do not provide original language or release dates. At the conservative default of ten export IDs per six-hour run, a complete metadata sweep is very slow (roughly 86 years at the observed size), although language and changes feeds cover relevant records sooner. This is a safety-first initial rate, not a promise of exhaustive coverage or a deadline for every film. Increase it only after monitoring and provider-budget review. Discover ordering can shift, changes windows move, and external deletions or inaccurate provider metadata require review. Films absent from TMDB's movie inventory/API cannot be discovered by these sources; no universal list of such films is exposed. Provider movie/TV misclassification also cannot be corrected from missing evidence alone.

## Identity, validation and persistence

TMDB ID is the primary key for an already-local movie; that movie is not refreshed. A matching IMDb ID attached to a different TMDB record goes to `NEEDS_REVIEW`; it is never silently reassigned or merged. Original and alternate titles are normalized with the existing transliteration helper. Known different years distinguish films. When dates are unknown, distinct IMDb identities plus distinct directors can distinguish the two Odiyan films; otherwise a title collision requires review. Titles alone never merge records.

Missing IMDb IDs are permitted when other evidence corroborates identity. Automatic eligibility needs at least three independent metadata signals and an identifier, crew or production-company signal. Missing date/year/synopsis remain missing. The new job reuses `_process_tmdb_candidate` and `MovieMetadataService`, with `catalogue_only=True`, artwork caching off and OTT ingestion/research enqueueing off. Existing movies, verified OTT records, community ratings and user data are not updated.

Decisions are stored in existing discovery candidates/runs. Admin dispositions are preserved. Eligible overflow stays `DISCOVERED`; failures retry after an hour, other recent checks after seven days. Existing `/admin/discovery` exposes reasons and review items; `/api/v1/admin/jobs` exposes checkpoints, counters, duration and last success/failure. Discord uses the existing notification service, a one-day summary cooldown and serious-failure alerts; dry runs send nothing.

PostgreSQL session advisory locking prevents overlapping new reconciliation runs, including across candidate commits. TMDB's unique index and unique `(provider, external_id)` constraint protect identity reservations. Source/candidate progress is saved per item. A process interruption replays only unfinished items; committed identifiers are recognized on resume. No new database tables or migrations are required.

## Configuration and load

Defaults:

- `MOVIE_RECONCILIATION_ENABLED=false`; interval 21,600 seconds (six hours).
- Candidate batch 40; maximum 100 TMDB HTTP attempts; one rotating page per language visit.
- Maximum five imports per run; import cap can be zero.
- Seven-day recent-check cooldown; seven-day changes lookback.
- Request delay 0.5 seconds; one HTTP attempt per request. 429 stops the run and defers work to the next invocation. Other temporary failures are checkpointed for later retry.
- Export enabled; 64 MiB compressed / 300 MiB expanded hard caps. Default source shares reserve attention for pending retries, changes, history and language discovery so a large changes page cannot starve language scans.
- Celery soft/hard time limits 840/900 seconds. Original schedules are retained.

Settings validate limits; candidate batches are capped at 200, request budgets at 500, imports at 20, request spacing at a minimum 0.25 seconds and schedules at a minimum hourly interval. Those are ceilings, not proposed production settings. The job uses a lightweight local title/ID index and queries directors only for actual title collisions. No Redis lease can expire underneath a running job.

## Final production dry run

Evidence: `ops/odiyan-reconciliation-20261012/permanent-fix-dry-run-final.json`.

The bounded sample examined 40 candidates: 13 eligible missing movies, 15 already local, zero ambiguous matches, eleven documented exclusions and one recent check skipped. It used 26 TMDB requests in 27.549 seconds, with zero transient API failures. No import occurred. Before/after movie counts were both 46,876; PostgreSQL `transaction_read_only` remained `on`.

The export download was 28,114,594 bytes; expansion 129,762,340 bytes; 1,256,109 rows. Each default run downloads/scans an export; four daily runs would download approximately 112 MB/day, plus small detail responses. These are sample measurements, not global missing-movie counts or import-time estimates. An import run additionally writes up to five movies and their metadata and may upsert shared cast/crew/studio entities through existing enrichment. It does not fetch artwork or run OTT research. Monitor those writes during the initial batch.

## Changed files and release material

Runtime changes: `app/services/movie_reconciliation.py`, `app/services/movie_discovery.py`, `app/services/tmdb/bulk_importer.py`, `app/config/settings.py`, `app/workers/tasks.py`, `app/workers/celery_app.py` and `scripts/reconcile_missing_movies.py`.

Tests/helpers: `tests/test_movie_reconciliation.py`, `scripts/reconciliation_postgres_qa.py`, `scripts/prepare_reconciliation_dry_run.py`, `scripts/prepare_reconciliation_release.py` and this document. Existing unrelated working-tree changes remain in place. Service-specific manifests and patches under `ops/odiyan-reconciliation-20261012` derive from deployed sources; they exclude unrelated local changes.

## Approval gate, backup and rollback

The user subsequently approved a monitored five-movie pilot. Its worker-only deployment and verification are documented in [the pilot release report](missing-movie-reconciliation-pilot-20261012.md). Recurring reconciliation remains disabled; mass imports and full scheduling remain unapproved. The following preparation and rollback rules still apply: reinspect current immutable API/worker/beat image identities, source hashes, Compose project `indian-ott-tracker` and PostgreSQL volume `indian-ott-tracker_ott_postgres_data`. Do not build from the dirty repository wholesale. Use each service's own baseline plus its scoped patch; the existing API can display persisted discovery records and need not restart solely to schedule this job.

A fresh protected logical archive exists at `ops/odiyan-reconciliation-20261012/backups/20261012-010551/ott_tracker-before-reconciliation.dump`: 151,506,787 bytes, SHA256 `6cdd8a3714716ec19d57b6d0cb8f450f332b1ffb17512628600ab4a77bd63716`. Native `pg_dump` and `pg_restore --list` exited zero; required table-data entries and stable hash/size were checked. This verifies archive structure, not a full restore of this new archive. The older 11 October archive has a separately documented successful full restore. Backup ACLs restrict access to the Windows account and SYSTEM. Refresh the archive if the approved rollout occurs after material production changes.

Approved pilot procedure: deploy worker code with reconciliation disabled; repeat the read-only sample; run one explicitly authorized process with `dry_run=False` and a five-import cap while keeping recurring worker/beat configuration disabled. Verify exact identity uniqueness, search/details, sitemap eligibility, PostgreSQL load and worker health. Enabling the separate six-hour beat entry requires further user approval even after a successful pilot. Preserve all existing jobs.

Rollback: disable the new beat entry and stop new task dispatch; let the current bounded task finish or release its advisory lock by terminating that task. Restore only the worker/beat images retained immediately before release. Preserve all imported movies and candidate/checkpoint history; no deletion or database restore is part of rollback. Do not restore an entire database over newer user data. No migration rollback is needed. API, frontend, PostgreSQL, Redis and tunnel containers should remain untouched unless a separately verified issue requires action.
