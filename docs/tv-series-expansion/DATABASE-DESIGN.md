# Series database design

Proposed logical schema, 23 October 2026. No executable migration or database change is included. PostgreSQL is authoritative. Existing movie, user, game, donation, media and authentication records are not rewritten by this design.

## Existing records to retain

Retain `tv_shows`, `tv_show_genres`, `tv_show_languages` and `tv_show_ott_availability`. Continue using existing `people`, `languages`, `genres`, `production_companies`, `production_countries`, `ott_platforms` and `users` identities. Movie metadata/ratings/availability tables retain their present ownership and constraints.

`tv_shows.tmdb_id` remains non-null/unique for the first TMDB-based catalogue. Supporting works absent from TMDB later requires a separately reviewed nullable-TMDB migration and external-ID identity rules; do not relax it speculatively. A TMDB movie ID and equal-numbered TV ID are different entities. Existing first/last air dates and counts are upstream summaries, not guarantees that every episode row exists.

## Work hierarchy

Proposed names are consistent across this document and API design:

- `series_seasons`: bigint PK, `tv_show_id` FK, nonnegative `season_number`, provider name/overview, nullable complete `air_date`, poster reference, upstream episode count, ingestion/visibility state, timestamps. Unique `(tv_show_id, season_number)`. Season 0 supports specials; do not count it as regular season 1. A source-specific alternative ordering belongs in separate mappings, not renumbering canonical seasons.
- `series_episodes`: bigint PK, `season_id` FK, nonnegative `episode_number`, name/overview, nullable complete `air_date`, optional `runtime_minutes`, visibility state, timestamps. Unique `(season_id, episode_number)`. Nullable values are not replaced by zero/epoch dates. Runtime must be positive when known. Episode numbers are not immutable identity: preserve the PK and review source remappings to protect progress.
- `series_subjects`: bigint PK and exactly one nullable FK among `tv_show_id`, `season_id`, `episode_id`. `CHECK num_nonnulls(...) = 1`, plus one partial unique index for each non-null FK. This provides one constrained subject per series/season/episode for metadata, evidence, availability and ratings. It is not a loose `(type,id)` foreign key. Derive series/season ancestry through FK joins; do not store contradictory copies of parent IDs on subject rows.
- `series_external_ids`: subject FK, provider namespace, external ID, source URL, verification state. Unique `(provider, external_id)` within that explicit namespace and `(subject_id, provider)` where the provider has one ID per work. Namespace TMDB TV, season and episode identifiers separately. Crosswalks for anime sources require human review when editions/cours differ; title similarity is not an identity key.

Delete policies: hard deletion is a separate explicit operation. Hide/tombstone catalogue works rather than cascading away history and user progress. Hierarchy-to-metadata uses RESTRICT initially; approved erasure/purge jobs delete in a tested order. User-owned state can use `users.id ON DELETE CASCADE` only as part of the existing approved account deletion process; no auth behavior is changed here.

```mermaid
erDiagram
  TV_SHOWS ||--o{ SERIES_SEASONS : contains
  SERIES_SEASONS ||--o{ SERIES_EPISODES : contains
  SERIES_SUBJECTS ||--o{ SERIES_SOURCE_ASSERTIONS : supports
  SERIES_SUBJECTS ||--o{ SERIES_AVAILABILITY_OBSERVATIONS : observed
  SERIES_SUBJECTS ||--o{ SERIES_OFFERS : current_projection
  OTT_PLATFORMS ||--o{ SERIES_OFFERS : provider
  USERS ||--o{ SERIES_USER_STATE : owns
  TV_SHOWS ||--o{ SERIES_USER_STATE : saved
  USERS ||--o{ SERIES_EPISODE_PROGRESS : records
  SERIES_EPISODES ||--o{ SERIES_EPISODE_PROGRESS : watched
```

`series_subjects` has the exact-one-FK relationship described above; the diagram omits that union for readability.

## Shared taxonomy and classification

- Reuse existing genre/language links for series, but resolve provider IDs by namespace before linking. Introduce `series_genre_source_map(source, source_genre_id, genre_id)` with unique source key. TV-only genres may require new shared genre rows after collision review; never overwrite movie genres or bind differing labels just because upstream numeric IDs match.
- `series_production_companies` and `series_production_countries` join existing shared registries with composite PKs. Provider mappings use `series_provider_source_map(source, external_provider_id, platform_id)`; name/brand aliases and mergers are reviewed, not fuzzy auto-merges.
- `series_classifications`: PK, show FK, scheme (`animation`, `anime`, `distribution`), value, review state (`UNKNOWN`, `CANDIDATE`, `CONFIRMED`, `REJECTED`), source assertion FK, reviewer/audit reference, timestamps. One accepted current value per single-valued scheme; distribution can have multiple accepted channels. Retain decision history separately. A `web_original` value requires evidence; being on an OTT platform is insufficient. Japanese origin/language plus animation can nominate a candidate, never auto-confirm anime. Do not infer an age rating from anime classification.
- `series_content_policy`: show FK unique, visibility (`DRAFT`, `PUBLIC`, `RESTRICTED`, `HIDDEN`), classification status, reasons and audit linkage. Default DRAFT until completeness/safety review. Existing movie-only safety jobs are not automatically applicable.

## Metadata and provenance

- `series_localizations`: unique `(subject_id, language_tag)`, localized name/overview, selected-source reference. Use a documented locale fallback; never call a machine translation an official title.
- `series_aliases`: subject FK, locale/country, normalized title, source assertion FK. Distinguish transliteration, original, localized and alternate names.
- `series_credits`: subject FK, existing person FK, source namespace/credit ID, cast/crew type, character/job/department, ordering. Unique source credit identity where present; handle nullable job/character explicitly rather than relying on NULL-sensitive composite uniqueness. Aggregate series credits and episode guest credits remain distinguishable.
- `series_images`: subject FK, provider/source ID, image type, original path/URL, locale, dimensions, selected flag, retrieved time, rights/attribution reference. Unique provider image identity per subject/type. Reserve display aspect ratios. Do not copy original files to media until rights and storage scope are approved; no current media is moved.
- `series_external_ratings`: subject FK, source, score, positive scale maximum, vote count, source assertion FK and checked time. Unique current `(subject_id, source)`; optional history in assertions. Preserve source labels and native scale, and distinguish missing, unavailable and pending.
- `series_source_assertions`: subject FK, source namespace, source URL/external key, field name from a controlled vocabulary, asserted value JSONB, source publication time, `observed_at timestamptz`, confidence 0–100, verification state, ingest-run ID, payload digest and optional bounded permitted evidence. This is an audit/provenance layer, not a substitute for normalized query columns. Credentials, cookies and full sensitive fetch diagnostics are forbidden. Store minimal evidence allowed by source retention terms.
- `series_ingest_runs`: source, job kind, cursor/checkpoint, status, counters, timestamps and sanitized failure code. Unique task idempotency key; resume in bounded chunks. Selected-value decisions reference assertions and an audit record, so manual corrections remain protected on later imports.

Use a separate `series_audit_events` append-only log with nullable existing-user actor FK, actor kind (user/system/admin), entity/operation, sanitized before/after and reason; never store secrets. It avoids overloading movie-specific audit schemas or inventing an admin-user FK where current admin identity has no user row.

## Release events and uncertain dates

`series_release_events`: subject FK, kind (`SERIES_PREMIERE`, `SEASON_PREMIERE`, `EPISODE_AIR`, `STREAMING_RELEASE`), territory, optional provider FK only for provider-specific events, optional audio/subtitle locale, nullable `year`, `month`, `day`, precision (`UNKNOWN`, `YEAR`, `MONTH`, `DAY`, `TIME`), optional `scheduled_at timestamptz`, source timezone/offset, state (`ANNOUNCED`, `CONFIRMED`, `POSTPONED`, `CANCELLED`, `OCCURRED`), accepted assertion FK and `supersedes_event_id`.

Checks require valid component combinations and actual calendar dates, plus timezone/instant for TIME. UNKNOWN has no date components; YEAR/MONTH do not invent a day. An unknown/global territory is stored explicitly distinct from a known ISO country. Validate provider requirements by event kind. Select one accepted current version of a logical event; retractions preserve old history. Date corrections invalidate calendar caches.

Only accepted DAY/TIME events enter exact-day calendars. Partial dates appear in a separate “date not confirmed” list. Preserve original broadcast date separately from regional OTT date. A season premiere is not automatically the minimum known episode date; any derived summary is labelled derived with its inputs, not a verified release. Batch/weekly drops can have several episode-scoped events sharing a timestamp; do not extrapolate a weekly schedule from episode count.

## Availability and history

Use existing `ott_platforms`, but add series-owned tables:

- `series_availability_observations`: subject FK, provider FK, ISO country, offer type (`SUBSCRIPTION`, `FREE`, `ADS`, `RENT`, `BUY`), observed state (`PRESENT`, `ABSENT`, `UNKNOWN`), observed timestamp, source assertion FK, source scope and completeness marker. Unique source observation/idempotency identity. An HTTP error/partial response records UNKNOWN, never ABSENT.
- `series_offers`: accepted current projection per `(subject_id, provider_id, country, offer_type)`, state, first/last observation times, optional evidence-supported effective interval, checked time, current decision/assertion FK, link kind and validated URL, optional review lock/version. `UNIQUE` on the non-null key; `CHECK effective_end >= effective_start` when both exist. No confidence default of 100. Keep independently graded identity/platform/date confidence in the decision, each 0–100.
- `series_offer_decisions`: append-only acceptance/rejection/supersession with policy version, evidence references, reason and manual override expiry. Projection updates and decision insert occur atomically with optimistic version checks.

History reports what was observed and when, not a fabricated precise licensing interval. A series offer says coverage is series-level/unknown; it is not copied to each season or episode. Exact season results may coexist with series results. Provider absence only becomes a removal decision after complete successful observations under a documented corroboration policy. Default refresh SLA proposal: 24 hours for active listings, prioritizing upcoming events; this is a proposed freshness target, not a source guarantee.

The old `tv_show_ott_availability` uniqueness lacks offer type/history. Do not alter or overwrite it in the first migration. If populated, a later dry-run imports its rows as `LEGACY_UNVERIFIED` assertions preserving their original `last_checked_at`; import time must not become evidence of current availability. Do not dual-write both models. Switch new series reads to the new authority only after reconciliation; old data is retained for rollback and audit.

## Private user data

- `series_user_state`: existing user FK + show FK composite PK; `watchlist_status` (`PLAN_TO_WATCH`, `WATCHING`, `ON_HOLD`, `COMPLETED`, `DROPPED`), optional personal note only if later explicitly approved, integer revision and timestamps. For MVP omit notes. Adding/removing the watchlist does not erase episode history unless explicitly requested.
- `series_community_ratings`: user FK + show FK unique, numeric(3,1) rating in 1–10 at half steps, timestamps. Use the same scale as movie community ratings, in a new table. MVP ratings are show-level; no speculative ratings for every scope.
- `series_episode_progress`: user FK + episode FK composite PK, watched boolean, optional explicit `position_seconds`, optional `completed_at`, revision, timestamps. Nonnegative position and sensible bound when runtime is reliable. This site is not a player: progress is user-entered, not inferred from leaving a provider link open. A simple watched toggle is MVP; resume timestamps are a later feature.

Completion is derived from explicit watched state over known published episodes, with denominator completeness reported. Do not auto-complete future/unknown episodes or assume a returning series is finished. Season bulk actions enumerate a bounded snapshot of episode IDs and require confirmation; retries are idempotent. New episodes do not erase old watched records. User-state endpoints must enforce unchanged existing session validation and same-origin protections; account data retention/erasure integration needs separate privacy review, without changing authentication code.

## Index and migration plan

Index all referencing FKs used in joins/deletes. Add `(tv_show_id, season_number)`, `(season_id, episode_number)` unique indexes, partial published catalogue indexes, accepted event indexes by `(country, kind, year, month, day)`, `(provider_id, country, state, checked_at)` offers, `(subject_id, observed_at DESC)` observations, `(user_id, updated_at DESC)` private lists and locale/normalized-alias search indexes. Evaluate full-text/trigram indexes on a restored dataset; reuse `pg_trgm` only after confirming it exists. An extension install is an explicit migration dependency, not a startup side effect.

Migration stages: inventory installed Alembic heads and existing TV rows; add empty new tables/constraints; add only necessary nullable catalogue fields/default-safe draft visibility; seed source mappings in a separately reviewed DML job; dry-run legacy reconciliation; backfill series-only projections in resumable batches; build optional large indexes separately. PostgreSQL transactional DDL is preferred for empty tables. `CREATE INDEX CONCURRENTLY` needs its own nontransactional step, invalid-index detection and retry procedure. No table rewrite or `NOT NULL` scan over movie/user tables is authorized.

Do not run global Alembic autogenerate against this drifted workspace and accept unrelated auth/game changes. Inspect the revision graph offline; produce explicit allowlisted revisions based on the approved release branch. Fresh/restored DB tests must compare all unrelated rows/constraints and ID sequences before/after. New shared catalogue rows are explicit writes in later mapping jobs and must appear in their manifests.

Application rollback disables series routes/jobs and leaves additive schema/data intact. Dropping new user-state/history tables after use is destructive and not a normal downgrade. Test empty-schema downgrade in isolation, but retain schema on production image rollback. No full-database restore may be used as a routine series rollback because it could lose movie/user/security changes. Deployment approval, current backup/recovery qualification and all existing authentication safety gates remain prerequisites.
