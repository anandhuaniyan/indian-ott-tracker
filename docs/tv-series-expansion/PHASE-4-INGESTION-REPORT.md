# TV Series Phase 4 — ingestion implementation

24 October 2026, Asia/Singapore. **GO for isolated fixture-based review and Phase 5 local development; NO-GO for live-source collection, production ingestion, schedules or deployment.** The owner's latest instruction explicitly authorizes synthetic development while permissions are unresolved. The requested real-source pilot is therefore deferred, not represented as completed.

No production connection, deployment, migration, database write, container restart, source collection, artwork download, media-volume access, authentication change, advertising activation or release-hold removal occurred. Chess recovery remains paused. Only owned disposable QA containers and loopback servers were created and removed.

## Review and architecture

All seven existing series design/Phase 2/Phase 3 documents were reviewed, along with the movie transport/pipeline, TV models/public API, series frontend, Celery configuration, provider mappings and observation/decision services. The implementation extends the existing Phase 2 importer and schema. It reuses `TMDbClient` transport and current Celery application, but does not call movie sync/enrichment write paths or repurpose movie foreign keys.

The starter importer only selected metadata on creation and had no registered series task or durable multi-title/season-window resume. Phase 4 adds those capabilities within the existing domain. Source assertions and audit records hold ownership/checkpoints, so no alternative catalogue architecture or new schema migration is needed.

## Exact application/test changes

Modified preexisting files:

- `app/config/settings.py`: OFF-by-default schedule/provider flags, empty rights-reference settings and validated batch/season/request caps.
- `app/services/series_ingestion.py`: bounded season discovery/windows, optional gated provider fetches, source identity checks, duplicate-number rejection, atomic identity serialization, richer assertions, episode guest/crew credits and integration with safe metadata projections.
- `app/workers/celery_app.py`: register the isolated task module/queue and conditional series schedule; exclude series task signals from unrelated movie/operation notifications. Existing movie schedules are unchanged.
- `tests/test_series_phase2.py`: count metadata assertions separately from added projection provenance; make the source fixture satisfy season identity checking; disable SQLite FK enforcement only during final disposable schema teardown because SQLite cannot drop populated self-referencing RESTRICT tables. FK checks remain enabled during tests.

New application/test files:

- `app/services/series_metadata.py`: importer-owned draft refreshes, manual/verified/public protection, taxonomy mapping, scoped artwork/external IDs, date supersession and provider observations.
- `app/services/series_jobs.py`: bounded discovery/batches, PostgreSQL coordination, quotas, per-title transactional checkpoints, safe resume, reason-specific scans and sanitized deferred/failed status.
- `app/workers/series_tasks.py`: `series.refresh` on dedicated `series_ingestion` queue, conditional beat entries and finite task limits.
- `tests/test_series_phase4.py`: ingestion, update, source-confidence, quota, checkpoint, concurrency, worker and movie-sentinel regressions.

Also added this report, `DATA-SOURCE-LICENSING-REVIEW.md` and evidence/tooling under `ops/tv-series-phase4-20261024/`. `inventory.json` and `phase4.patch` are the exact task scope; the repository's preexisting dirty working tree is not a release package. No reset, stash, clean, branch switch or commit was performed.

Of 648 captured existing source/test/migration files, only the four listed files changed; the other 644 remain byte-identical. All frontend source, movie models/APIs/ingestion/search/calendar, game/Chess, auth/recovery, donations, administration, Instagram, Journey and SEO/sitemap source in that captured set is unchanged. Existing migration files are unchanged. This is local scope evidence, not a new live production drift audit.

## Ingestion behavior and data protection

- Positive, TV-namespaced IDs; bounded explicit batches (default 3, maximum 10), season windows (default 2, maximum 6) and per-title request budget. One global discovery page at a time, maximum 20 source candidates; all page-tail candidates are retained across bounded batches.
- Series titles/original/aliases, synopsis, status, first/last air dates, counts, language/country evidence, genres, artwork, external IDs, cast/crew, seasons, episode titles/overviews/dates/runtime/stills are ingested or staged with provenance. Missing dates remain missing; zero runtime is unknown. No air date becomes an OTT premiere.
- External IDs use distinct TV/season/episode namespaces. Conflicting or moved source identities require manual reconciliation. Unique hierarchy constraints and PostgreSQL transaction advisory locking cover concurrent first imports as well as existing records.
- Source fetches finish before entity write transactions begin. Each entity's data and parent progress checkpoint commit atomically. Same job/spec replay resumes committed work; changed specs conflict. Same import key/payload replays without new writes; changed payload under that key conflicts.
- Only importer-owned DRAFT scalar values still equal to their last selected value refresh. Existing unowned, changed/manual, positive-confidence/verified subject values and published projections are preserved. Missing values do not erase known values; source removal does not delete episodes/progress. Accepted/cancelled/postponed dates are protected. Imported unreviewed date corrections supersede earlier ANNOUNCED events with retained history.
- New source assertions are `SOURCE_REPORTED`, confidence 0. They are not independently verified simply because fetched successfully. Different refresh keys intentionally add provenance/observation history; stable entity identities are not duplicated.
- Reviewed genre/provider namespace maps are required. No fuzzy provider merge, numeric TV/movie genre collision or blanket shared-registry overwrite occurs. Existing people/language/country rows are reused unchanged; explicitly new compatible identities may be added. Original-country evidence is not mislabeled as production country.
- No permanent language/country/provider whitelist is imposed. Global discovery and explicit origin/language priority queries are supported; ordered verified IDs can prioritize India, international, web, anime and airing works. The automatic discovery implementation is a bounded TMDB popularity scan, not an exhaustive announcement feed or evidence of announcement time. Editorial prioritization remains a later policy task.
- Animation/Japanese evidence can nominate CANDIDATE classifications only. Anime confirmation and `web_original` distribution require review. Streaming availability alone never confirms web-original distribution.

## Country/provider availability

Optional series and season provider responses retain territory, offer type, observation time, source, source-reported status and source scope. Supported offer types are subscription/free/ads/rent/buy; any correctly mapped provider can participate. Unmapped providers remain in evidence for review. There is no hardcoded brand entitlement or blanket claim about Netflix/Prime/Disney/Apple/HBO/regional coverage.

The source adapter stages PRESENT observations and never automatically overwrites accepted current offers. Missing territories/providers, partial responses and failures are not removals. Existing review locks and the Phase 2 two-complete-absence acceptance mechanism remain intact; no unsupported automatic ABSENT inference was added. No series offer propagates to a season/episode and no observation timestamp is a licensing start date.

Only supplied scoped TMDB links are considered. Exact locale-query links remain in evidence but their actionable link is omitted under the unchanged Phase 3 query-free URL policy; locale context is not stripped or rewritten to manufacture a safe-looking link. Unsupported links fail validation. Real provider-link variants remain to be qualified with permitted source data.

## Automation and operational boundaries

Prepared reasons: announcements/discovery, season premieres, upcoming episodes, recent episodes, metadata corrections, availability, missing series artwork and status. Returning/production/planned titles and nearby episode dates provide bounded reason-specific scans; missing series poster/backdrop scanning is separate. Missing episode-still prioritization is not implemented as a distinct selector.

All new schedules are absent unless both ingestion and schedules are explicitly enabled with a rights reference. Availability additionally requires its own flag/reference. The seven non-provider entries and optional eighth entry route only to `series_ingestion`. Task soft/hard limits are 540/600 seconds; automatic whole-batch Celery retries are disabled. Later ticks resume deferred committed progress instead of unbounded retry/fan-out.

PostgreSQL session leases coordinate batches/scans without a transaction held across network I/O. A separate short transaction reserves each worker source attempt under a finite UTC daily allowance (default 100) and 200ms minimum spacing. The owned worker uses the existing TMDB client with a single HTTP attempt and 250ms delay, so hidden transport retries do not evade its quota. Source 429/5xx/timeouts defer; permanent/invalid data stops the chunk with sanitized codes. Quota and source failures do not become availability absence.

**The quota is shared among series processes, not every existing movie TMDB caller.** Combined account quota/resource headroom must be qualified before enabling automation; existing movie transport was deliberately untouched. No Celery worker or beat was started for these tests. A future dedicated consumer requires series-only queue, concurrency 1 and prefetch 1; do not start generic beat in QA because its existing movie schedule remains present.

## Sources and licensing

[DATA-SOURCE-LICENSING-REVIEW.md](DATA-SOURCE-LICENSING-REVIEW.md) records exact repository evidence paths and the owner's restriction. No independently confirmed TMDB commercial/data/artwork or applicable TMDB/JustWatch usage permission was found in the reviewed evidence. API credential presence is technical access only; no values are disclosed. Official documentation was consulted for metadata/provider endpoints, attribution and rate behavior; no credentialed source request was made.

Keep live imports, provider collection, media downloads and new automated schedules disabled until the applicable permissions and attribution/retention requirements are verified. No additional anime or IMDb data-source importer is introduced.

## Controlled QA pilot

The owner-authorized substitute is explicitly **synthetic**, not a claimed real-source import. Fixture IDs `990001–990004` are not verified TMDB identifiers: Synthetic Indian Serial, Synthetic International Drama, Synthetic Web Original and Synthetic Anime Candidate.

Disposable PostgreSQL results: **4 series, 8 seasons, 16 episodes, 28 subjects, 28 external-ID rows, 24 artwork references, 8 aliases**. Repeat import with a new refresh key leaves all these entity counts unchanged; same-key replay is additionally tested. Pilot credits are empty; separate unit/database tests cover series cast/crew and episode guest/crew credits.

Four explicit synthetic reviewed series-level offers exercise UI presentation. They are not real platform/territory claims and not independently verified availability. QA-only fixture publication/classification/date decisions expose the calendar, web and anime views; the importer itself never auto-publishes or confirms classifications/dates. Real source artwork is not fetched: browser checks use neutral/failure fallbacks while preserving original references.

Eleven public API checks cover catalogue, web/anime, detail, seasons/episodes, scoped availability and calendar. Season offers remain empty when only series-level evidence exists. A same-numbered synthetic movie sentinel remains unchanged.

## Tests and frontend compatibility

Final evidence in `ops/tv-series-phase4-20261024/`:

- **60 passed on disposable PostgreSQL 17**: Phase 2 plus Phase 4, including additive migration/empty reverse/populated reverse guard, constraints, identity concurrency, checkpoint resume, quota admission, discovery-tail/season-window resume, reviewed-value/date protection, unknown runtime and worker isolation — `postgres-results.xml` / `postgres-tests.log`.
- **69 passed, 8 PostgreSQL-only skips** in SQLite plus existing movie search/dedup tests, with reproducible `PYTHONHASHSEED=0` — `sqlite-results.xml`. PostgreSQL-only tests pass in the database suite above; the SQLite skips are not substitutes for those checks.
- **39 passed** in selected public/movie/calendar/trailer/regression tests — `movie-public-results.xml`.
- **20 passed** existing TV frontend tests — `frontend-results.json`.
- **32 passed imported-data browser scenarios**, eight routes × two widths (390/1440) × Chromium/Edge and WebKit, plus two network-containment records — `browser-results.json`. Real loopback FastAPI/PostgreSQL responses feed the frozen Phase 3 frontend; no synthetic response interception replaces the series API. Catalogue/discovery, web/anime, details, season navigation, episodes, calendar and provider rendering are covered. No page errors or horizontal overflow observed.
- No frontend source changed; 19 Phase 3 frontend inventory entries match exactly. Existing successful baseline/OFF/ON optimized builds are retained and the exact TV-ON output reused, not unnecessarily rebuilt — `build-reuse-evidence.json`. This is local compatibility, not a production image or authentication acceptance claim.

Retained failures/limitations:

- An exploratory `-k public` movie selection included an administrator-dependent OTT test: **1 failed, 9 passed**, because existing authentication recovery quarantine returns 503 at login before the OTT flow. No auth change/bypass was made — `movie-api-results.xml`. The prior Phase 2 report already records this boundary.
- An unseeded search fixture generated a duplicate `movies.tmdb_id` before business assertions because existing tests derive IDs from randomized `hash(title) % 1000000`; fifteen dependent setup errors were retained in `sqlite-unseeded-collision.xml`. No movie test/source was edited. The same final suite passes with fixed hash seed 0; this removes fixture nondeterminism, not a failed application expectation.
- Earlier development failures (worker circular import, source fixture identity and SQLite teardown) were fixed and final suites rerun. Existing Starlette/FastAPI deprecation warnings remain.
- No new performance, physical-device, screen-reader, full accessibility or live account/auth recovery qualification is claimed. The Phase 3 native WebKit full-link Tab limitation remains for its separate device check.

The runner removes only its UUID-labelled tmpfs QA container, and the API/browser servers close in `finally`. `postgres-cleanup.json` records removal and zero named volumes. Source keys, production data and media are not present in retained evidence.

## Database, rollback and remaining gates

**No Phase 4 migration.** Existing Phase 2 `s01a2026series` schema is reused; no movie/shared registry schema is altered. Tests invoke the existing series revision directly on fixtures, not the held production migration chain or a restored production backup. Its held-auth parent `c15a2026auth` still requires release-lineage reconciliation; never run an unreviewed production `alembic upgrade head`.

Feature rollback disables schedule admission/ingestion/public flags, drains only series work, and retains additive schema, source history and user progress. Do not restore a whole database or drop populated tables to roll back series. API/worker/frontend release isolation, immutable images, current backup/recovery gates and all existing holds remain prerequisites to any later release.

Remaining work: verified source permissions and real representative pilot; explicit review/publication/admin controls and reviewed provider/genre maps; source-link/attribution qualification; broad taxonomy/facets (the shared spoken-language registry supports two-letter codes, with other supplied codes retained in assertions/original-language fields); episode-still public contract/UI; editorial/discovery priority policy; combined provider budget and realistic resource/performance qualification; crawler/sitemap parity; held authentication/private-state qualification; approved migration lineage and restored-backup rehearsal.

**Phase 5 readiness: GO for isolated review/admin/frontend capability development on this fixture-qualified foundation. Live-source pilot and production readiness: NO-GO.** Next safe action is review of the task patch and local admin/publication workflow, while the owner supplies applicable permission evidence. No production authorization is requested or implied.
