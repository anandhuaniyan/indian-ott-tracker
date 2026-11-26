# API storage and migration safety audit — 4 October 2026

AUDIT RESULT: NEEDS ATTENTION

SAFE TO RESUME FRONTEND-ONLY RELEASE: NO

PRODUCTION MODIFIED BY THIS AUDIT: NO. Only local audit evidence and this report were written. No service restart/recreation, migration, volume modification, media copying, real upload, reminder POST, email, event retry, frontend deployment, or Git reconciliation was performed.

## Observed runtime

API HEALTH: running / healthy. API RESTART COUNT: 0 at the last inspected snapshot.

CURRENT API IMAGE: `sha256:f05bee306283f575cf19c305ab30cd56b965aca1c634d39af686abc31e411033`.

Current API container: `f985ee46bcc0f90c5f896e2cf3b89a3fa2f4ae3a64e54b3a6fcda7d057bcac4f`, `/indian_ott_api`.

An independent operation replaced the API during this audit. The initial container was `f0643ea07bcbec18b321ff128b0e7c4c4c5c326ff35abfd0bd1145f8a6936ff2`, image `sha256:b0b16ce36c7985bc7427a4b4d45d6107564b36c3737ffda6149bc248245d8c1f`. Both inspected generations had the same incorrect storage mounts. No replacement was initiated by this audit. Results are point-in-time observations, not a guarantee against further independent changes.

Worker, beat, PostgreSQL, Redis, and frontend were observed healthy with restart counts 0; cloudflared was running. PostgreSQL retained `indian-ott-tracker_ott_postgres_data`. Frontend remains container `295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc`, image `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`.

## Storage findings

MEDIA STORAGE CLASSIFICATION: NEEDS REPAIR.

SAME UNDERLYING DATA: NO.

Difference categories: D (different, severely incomplete/empty storage) and F (previous persistent storage disconnected from API). These are separate Docker local volume roots, not aliases for the same host path. No evidence establishes an intentional complete copy.

Expected mounts are established from preserved production/recovery evidence and confirmed by the current worker, rather than assuming the current Compose file describes the former runtime:

- PREVIOUS MEDIA MOUNT: named volume `indian-ott-tracker_ott_media_data`, source `/var/lib/docker/volumes/indian-ott-tracker_ott_media_data/_data`, destination `/app/media`, read/write.
- PREVIOUS PRIVATE UPLOAD MOUNT: named volume `indian-ott-tracker_ott_private_uploads`, source `/var/lib/docker/volumes/indian-ott-tracker_ott_private_uploads/_data`, destination `/app/private_uploads`, read/write.
- CURRENT MEDIA MOUNT: named volume `project_ott_media_data`, source `/var/lib/docker/volumes/project_ott_media_data/_data`, destination `/app/media`, read/write.
- CURRENT PRIVATE UPLOAD MOUNT: named volume `project_ott_private_uploads`, source `/var/lib/docker/volumes/project_ott_private_uploads/_data`, destination `/app/private_uploads`, read/write.

Those two current mounts are the API's complete mount list. No additional static-file or temporary-upload mount was present. Canonical media volume creation was 21 August 2026; canonical private volume creation was 11 September 2026. Both project volumes were created 3 October 2026 at 10:06:48 UTC.

Read-only enumeration found:

- Canonical media: 146,578 files; 70,806,979,207 bytes; 10 directories including root. Top-level directories: backdrops, logos, pinterest, posters, profiles.
- Current media: 22 files; 8,104,720 bytes; 4 directories including root. Top-level directories: backdrops, logos, posters.
- Canonical private uploads: 3 files; 42,885 bytes; 2 directories including root.
- Current private uploads: 0 files; 0 bytes; 2 directories including root.

Relative public file paths were compared using SHA256 path tokens: zero common paths. All 146,578 canonical paths are absent from current storage; all 22 current paths are absent from canonical storage. Representative file-content hashes were computed for up to 20 files per root with a 5 MB per-file ceiling. With no shared paths, there was no same-path content comparison. This is not an exhaustive content-hash audit. Enumeration excluded symlinks and reported no read errors. Private filenames are represented by tokens in evidence; private images were neither opened nor displayed.

Representative canonical public filenames include `posters/movie-27156-632817.jpg`, `posters/movie-37326-889169.jpg`, and `posters/movie-21399-389348.jpg`. A read-only request to `https://otttracker.in/media/posters/movie-27156-632817.jpg` returned HTTP 404 although that file exists in canonical storage.

EXISTING MEDIA AVAILABLE: NO for the canonical collection through the current API. The old data still exists on its original volume; disconnected storage is not proof of physical deletion. Current storage contains a separate small collection.

## Application and private-upload paths

Runtime configuration resolves MEDIA_ROOT to `/app/media` and REPORT_ISSUE_UPLOAD_ROOT to `/app/private_uploads/report_issues`. Public media is served from MEDIA_ROOT. Donation proof and issue screenshots share the private upload root. Upload code creates a temporary `.upload_...` file there, fsyncs, atomically replaces it, and applies file permissions. Temporary and final private files therefore use the mounted private volume, not a separate temporary mount.

The frontend PayNow QR is a frontend static asset, `frontend/public/donations/paynow-qr.png`; it does not depend on the API media mount. It was not changed, decoded, regenerated, or re-encoded.

UPLOAD PERSISTENCE: FAIL for correct shared production storage. Mechanical persistence of the current named volume is understood, but the API and worker use different private volumes.

PRIVATE DONATION PROOF STORAGE: FAIL for the shared workflow. There are zero existing DONATION_REPORT screenshot references, so this audit does not claim existing donation-proof loss. Three existing REPORT_ISSUE screenshot references were found; all three files are readable on canonical storage and missing from current API storage.

The authenticated admin screenshot route, `GET /api/v1/admin/contact-requests/{request_id}/screenshot`, requires an admin session, validates the stored basename/path, checks file existence and nonzero size, and returns a private/no-store FileResponse. Source plus file-existence evidence indicates the three existing references would return 404 from the current API. No authenticated private-image GET was performed. No private contents were exposed.

An upload made by the current API would persist in `project_ott_private_uploads`, while the worker reads `indian-ott-tracker_ott_private_uploads`. The worker consequently cannot read a newly uploaded API file from its current private root; the effect on notification attachments depends on the application's attachment-error handling. No upload or notification was triggered to test this.

PRIVATE PROOF PERSISTS ACROSS API RECREATE: YES, conditional on reattaching the same current named volume and retaining the stored paths. This conditional durability does not establish correct canonical/shared storage or restore access to existing files.

## Applied migration

CURRENT ALEMBIC REVISION: `e95e039d8930`.

PREVIOUS KNOWN REVISION: `d06ccd035314`.

MIGRATIONS APPLIED between those revisions: `d06ccd035314 → e95e039d8930`. Application occurred independently before this read-only audit. The exact current image migration source was preserved in local evidence.

DATABASE MIGRATION CLASSIFICATION: POTENTIALLY DESTRUCTIVE / NEEDS ATTENTION.

The upgrade contains 64 operations: 1 table drop, 33 index drops, 16 index creates, 12 unique-constraint drops, 1 column nullability alteration, and 1 column addition. There are no table creates, column drops, foreign-key changes, type conversions/narrowing, default changes, explicit data UPDATE/DELETE/INSERT/backfills, or explicit renames in the inspected upgrade. The table drop itself removes archived data. All 64 operations are enumerated individually below, with current-state checks and classifications. Likely intent is an inference, not evidence of operator authorization.

MOVIES.TMDB_ID CURRENTLY NULLABLE: YES. Current type: integer. Unique btree index `ix_movies_tmdb_id` remains.

Read-only database snapshot: 44,455 movies; MOVIES WITH NULL TMDB_ID: 6; MOVIES WITH NON-NULL TMDB_ID: 44,449.

TMDB_ID CORRECTION METHOD: the replacement changed the migration alteration to `nullable=True` and the current API model allows an optional integer. The retained failing image's migration used `nullable=False`; PostgreSQL rejected it because existing NULL rows were present. The six NULL values remain. The inspected migration contains no backfill. This establishes the corrected migration method without claiming exclusive knowledge of every external action.

DESTRUCTIVE SCHEMA OPERATIONS: YES.

DATA LOSS EVIDENCE: YES for the removed archive. Preserved before/after worker-release snapshots both recorded four rows in `movie_credit_dedup_archive`, fingerprint `6ad1988b5cdd5c57482f1d5f56a26ab1`; the current table is absent and the upgrade explicitly drops it. Previously available archive rows are no longer available through that table. Exact row contents/count at the instant of DROP cannot be reconstructed from the retained aggregate evidence.

No comparable table-count reductions were found for other retained application tables, but totals cannot prove absence of individual deletions/replacements. Historical/current counts include contact_requests 24/26, game_scores 8/8, game_sessions 81/81, movie_comments 2/2, movie_credits 1,618,749/1,620,054, movie_ratings 80,070/80,270, movie_requests 32/32, movie_trailers 71,074/71,148, movies 44,365/44,455, request_notification_deliveries 83/88, support_contributions 1/1. These are different-time snapshots with concurrent background/external writes, not migration-only deltas. For other data the justified conclusion is NO EVIDENCE OF DATA LOSS from the inspected operations/counts, with those limitations.

Two removed integrity protections require review:

- `uq_movie_credit_tmdb_credit` no longer enforces `(movie_id, tmdb_credit_id)` uniqueness. The retained five-column `uq_movie_credit` is not equivalent. The earlier migration described this guard as preventing duplicate TMDB credit imports.
- `uq_movie_requests_active_email_external_id` no longer enforces the partial uniqueness of `(lower(email), external_movie_id)` for non-NULL external IDs in PENDING/REVIEWING/FOUND requests. No equivalent replacement was found.

Read-only grouping found zero current duplicate groups for both removed keys. That does not make their removal safe against future writes. Removed trigram and composite indexes also create performance risk; no load/performance benchmark was run. Other unique-constraint replacements retain equivalent unique indexes, including notification dedupe keys. The archive drop, removed uniqueness guards, and broader index changes prevent a SAFE classification.

## Worker, beat, and frontend compatibility

WORKER SCHEMA COMPATIBLE: YES at the mapped-table/column level; full semantic/performance compatibility UNKNOWN.

BEAT SCHEMA COMPATIBLE: YES at the mapped-table/column level; full semantic/performance compatibility UNKNOWN.

Read-only introspection of each live image's models found no missing mapped tables, columns, or declared unique keys. Both retain a model/database nullability difference: their movies.tmdb_id model declares non-nullable, while the database permits NULL. Existing six NULL rows require consumers to handle NULL values. Model introspection does not test all task paths or detect every previously migration-only integrity guard. No tasks were invoked or services restarted. The currently observed images are recorded in evidence rather than assumed identical to older release images.

REMINDER API CONTRACT COMPATIBLE: YES from current source and OpenAPI inspection. POST `/api/v1/admin/support/users/{user_id}/donation-reminder` remains present, along with GET admin support overview, contributions, donation-reports, and public support config. The handler retains authentication/eligibility/configuration guards, weekly cooldown HTTP 429 with a dated detail before enqueue/write operations, and successful request_id/delivery_status fields used by the frontend. Notification dedupe uniqueness remains enforced. The candidate's existing status handling remains compatible. No reminder POST was invoked; source compatibility does not certify operational storage safety.

EVENT 84: SENT / attempts 7; sent_at `2026-10-04 05:23:17.730715+00:00`. Read-only counts remain one donation reminder and one corresponding delivery, including the original request. Redis PING succeeded. This audit sent no new reminder or email and did not process event 84.

The prepared Donation Reminder frontend image `sha256:d15584f11e697595c38b4a99d5c12ff1eb42622a01ad5405ee0ecf8b72456642` remains NOT DEPLOYED. Existing unrelated working-tree changes were left untouched; no commit, reset, clean, checkout, or reconciliation was performed.

## Recommended next action — separate authorization required

Stop the frontend release. Healthy API probes do not resolve missing media or schema risks.

For storage, obtain authorization for a reviewed API-only recreation using the canonical media and private-upload volumes shared with the worker. Preserve both sets of volumes first. The 22 distinct current public files must be accounted for in a separately reviewed preservation/merge plan; do not blindly overwrite or discard them. Reattaching canonical storage should restore access to existing private references without changing their stored paths. An API recreation is required to change its mounts; no worker/beat/database recreation is proposed. No storage correction was executed in this audit.

For migration, separately review a forward corrective migration restoring the two removed integrity guards and any required search/composite indexes. Recheck duplicates before any authorized DDL and plan locking/performance impact. Determine whether archive retention was intended and investigate an authoritative backup for selective archive recovery. Do not perform a blanket database rollback or blind downgrade: downgrade may reinstate NOT NULL against six NULL TMDB IDs, and recreating an empty archive table does not recover its contents. No corrective migration was created or run here.

After separately authorized repairs, repeat storage existence/public-media checks, inspect private-route accessibility with authorized metadata-only verification, verify worker/API shared paths, review corrected schema and runtime health, then reassess frontend release safety.

## Evidence

Local evidence is under `tmp/api-storage-migration-audit-20261004/`: sanitized runtime snapshots, volume metadata, both storage inventories, path/hash comparison, exact applied migration source, schema/constraints/index definitions, individually classified operations, historical count comparison, duplicate-key checks, live worker/beat model compatibility, source/OpenAPI contract checks, reminder health, and public-media HTTP results. Historical archive evidence is `tmp/reminder-release-20261004/worker-repair-data-before.json` and `worker-repair-data-after.json`; prior incident context is `docs/api-health-incident-20261004.md`.

## Every applied upgrade operation

The following 64 operations are listed individually in source order. Classifications describe observed safety/likely purpose; they do not prove operator intent or authorization. Current schema checks were read-only.

1. **drop_table — movie_credit_dedup_archive — movie_credit_dedup_archive** (POTENTIALLY RISKY). Destructive archive drop; preserved earlier snapshot had four rows. No current table exists. Current: absent.

    `op.drop_table('movie_credit_dedup_archive')`

2. **drop_index — ai_research_audit_runs — ix_ai_research_runs_completed_at** (LIKELY INTENTIONAL). Replaced by corresponding ix_ai_research_audit_runs_* index with the same column. Current: index absent.

    `op.drop_index(op.f('ix_ai_research_runs_completed_at'), table_name='ai_research_audit_runs')`

3. **drop_index — ai_research_audit_runs — ix_ai_research_runs_mode** (LIKELY INTENTIONAL). Replaced by corresponding ix_ai_research_audit_runs_* index with the same column. Current: index absent.

    `op.drop_index(op.f('ix_ai_research_runs_mode'), table_name='ai_research_audit_runs')`

4. **drop_index — ai_research_audit_runs — ix_ai_research_runs_model** (LIKELY INTENTIONAL). Replaced by corresponding ix_ai_research_audit_runs_* index with the same column. Current: index absent.

    `op.drop_index(op.f('ix_ai_research_runs_model'), table_name='ai_research_audit_runs')`

5. **drop_index — ai_research_audit_runs — ix_ai_research_runs_provider** (LIKELY INTENTIONAL). Replaced by corresponding ix_ai_research_audit_runs_* index with the same column. Current: index absent.

    `op.drop_index(op.f('ix_ai_research_runs_provider'), table_name='ai_research_audit_runs')`

6. **drop_index — ai_research_audit_runs — ix_ai_research_runs_started_at** (LIKELY INTENTIONAL). Replaced by corresponding ix_ai_research_audit_runs_* index with the same column. Current: index absent.

    `op.drop_index(op.f('ix_ai_research_runs_started_at'), table_name='ai_research_audit_runs')`

7. **drop_index — ai_research_audit_runs — ix_ai_research_runs_status** (LIKELY INTENTIONAL). Replaced by corresponding ix_ai_research_audit_runs_* index with the same column. Current: index absent.

    `op.drop_index(op.f('ix_ai_research_runs_status'), table_name='ai_research_audit_runs')`

8. **drop_index — ai_research_audit_runs — ix_ai_research_runs_trigger** (LIKELY INTENTIONAL). Replaced by corresponding ix_ai_research_audit_runs_* index with the same column. Current: index absent.

    `op.drop_index(op.f('ix_ai_research_runs_trigger'), table_name='ai_research_audit_runs')`

9. **create_index — ai_research_audit_runs — ix_ai_research_audit_runs_completed_at** (LIKELY INTENTIONAL). Creates corresponding renamed research-audit index; no data mutation. Current: index present.

    `op.create_index(op.f('ix_ai_research_audit_runs_completed_at'), 'ai_research_audit_runs', ['completed_at'], unique=False)`

    Observed definition: `CREATE INDEX ix_ai_research_audit_runs_completed_at ON public.ai_research_audit_runs USING btree (completed_at)`

10. **create_index — ai_research_audit_runs — ix_ai_research_audit_runs_mode** (LIKELY INTENTIONAL). Creates corresponding renamed research-audit index; no data mutation. Current: index present.

    `op.create_index(op.f('ix_ai_research_audit_runs_mode'), 'ai_research_audit_runs', ['mode'], unique=False)`

    Observed definition: `CREATE INDEX ix_ai_research_audit_runs_mode ON public.ai_research_audit_runs USING btree (mode)`

11. **create_index — ai_research_audit_runs — ix_ai_research_audit_runs_model** (LIKELY INTENTIONAL). Creates corresponding renamed research-audit index; no data mutation. Current: index present.

    `op.create_index(op.f('ix_ai_research_audit_runs_model'), 'ai_research_audit_runs', ['model'], unique=False)`

    Observed definition: `CREATE INDEX ix_ai_research_audit_runs_model ON public.ai_research_audit_runs USING btree (model)`

12. **create_index — ai_research_audit_runs — ix_ai_research_audit_runs_provider** (LIKELY INTENTIONAL). Creates corresponding renamed research-audit index; no data mutation. Current: index present.

    `op.create_index(op.f('ix_ai_research_audit_runs_provider'), 'ai_research_audit_runs', ['provider'], unique=False)`

    Observed definition: `CREATE INDEX ix_ai_research_audit_runs_provider ON public.ai_research_audit_runs USING btree (provider)`

13. **create_index — ai_research_audit_runs — ix_ai_research_audit_runs_started_at** (LIKELY INTENTIONAL). Creates corresponding renamed research-audit index; no data mutation. Current: index present.

    `op.create_index(op.f('ix_ai_research_audit_runs_started_at'), 'ai_research_audit_runs', ['started_at'], unique=False)`

    Observed definition: `CREATE INDEX ix_ai_research_audit_runs_started_at ON public.ai_research_audit_runs USING btree (started_at)`

14. **create_index — ai_research_audit_runs — ix_ai_research_audit_runs_status** (LIKELY INTENTIONAL). Creates corresponding renamed research-audit index; no data mutation. Current: index present.

    `op.create_index(op.f('ix_ai_research_audit_runs_status'), 'ai_research_audit_runs', ['status'], unique=False)`

    Observed definition: `CREATE INDEX ix_ai_research_audit_runs_status ON public.ai_research_audit_runs USING btree (status)`

15. **create_index — ai_research_audit_runs — ix_ai_research_audit_runs_trigger** (LIKELY INTENTIONAL). Creates corresponding renamed research-audit index; no data mutation. Current: index present.

    `op.create_index(op.f('ix_ai_research_audit_runs_trigger'), 'ai_research_audit_runs', ['trigger'], unique=False)`

    Observed definition: `CREATE INDEX ix_ai_research_audit_runs_trigger ON public.ai_research_audit_runs USING btree (trigger)`

16. **drop_index — alternative_titles — ix_alternative_titles_title_trgm** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_alternative_titles_title_trgm'), table_name='alternative_titles', postgresql_ops={'lower(title::text)': 'gin_trgm_ops'}, postgresql_using='gin')`

17. **drop_constraint — contact_requests — uq_contact_requests_request_id** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('uq_contact_requests_request_id'), 'contact_requests', type_='unique')`

18. **drop_index — contact_requests — ix_contact_requests_request_id** (LIKELY INTENTIONAL). Index recreated later in this migration; inspect new definition below. Current: name present after recreation.

    `op.drop_index(op.f('ix_contact_requests_request_id'), table_name='contact_requests')`

19. **create_index — contact_requests — ix_contact_requests_request_id** (LIKELY INTENTIONAL). Current unique index enforces the listed key; likely index/constraint normalization. Current: index present.

    `op.create_index(op.f('ix_contact_requests_request_id'), 'contact_requests', ['request_id'], unique=True)`

    Observed definition: `CREATE UNIQUE INDEX ix_contact_requests_request_id ON public.contact_requests USING btree (request_id)`

20. **drop_constraint — editorial_articles — uq_editorial_articles_slug** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('uq_editorial_articles_slug'), 'editorial_articles', type_='unique')`

21. **drop_index — editorial_articles — ix_editorial_articles_slug** (LIKELY INTENTIONAL). Index recreated later in this migration; inspect new definition below. Current: name present after recreation.

    `op.drop_index(op.f('ix_editorial_articles_slug'), table_name='editorial_articles')`

22. **create_index — editorial_articles — ix_editorial_articles_slug** (LIKELY INTENTIONAL). Current unique index enforces the listed key; likely index/constraint normalization. Current: index present.

    `op.create_index(op.f('ix_editorial_articles_slug'), 'editorial_articles', ['slug'], unique=True)`

    Observed definition: `CREATE UNIQUE INDEX ix_editorial_articles_slug ON public.editorial_articles USING btree (slug)`

23. **drop_index — game_scores — ix_game_scores_game_best** (POTENTIALLY RISKY). Dropped then recreated with ordinary best_score ordering; downgrade source describes best_score DESC. Ordering/performance equivalence was not benchmarked. Current: name present after recreation.

    `op.drop_index(op.f('ix_game_scores_game_best'), table_name='game_scores')`

24. **create_index — game_scores — ix_game_scores_game_best** (POTENTIALLY RISKY). Recreates game_key/best_score index with ordinary ascending key definition; review previous descending-key intent. Current: index present.

    `op.create_index('ix_game_scores_game_best', 'game_scores', ['game_key', 'best_score'], unique=False)`

    Observed definition: `CREATE INDEX ix_game_scores_game_best ON public.game_scores USING btree (game_key, best_score)`

25. **drop_constraint — game_sessions — game_sessions_token_hash_key** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('game_sessions_token_hash_key'), 'game_sessions', type_='unique')`

26. **drop_index — keywords — ix_keywords_name_trgm** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_keywords_name_trgm'), table_name='keywords', postgresql_ops={'lower(name::text)': 'gin_trgm_ops'}, postgresql_using='gin')`

27. **drop_constraint — keywords — keywords_name_key** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('keywords_name_key'), 'keywords', type_='unique')`

28. **create_index — keywords — ix_keywords_name** (LIKELY INTENTIONAL). Current unique index enforces the listed key; likely index/constraint normalization. Current: index present.

    `op.create_index(op.f('ix_keywords_name'), 'keywords', ['name'], unique=True)`

    Observed definition: `CREATE UNIQUE INDEX ix_keywords_name ON public.keywords USING btree (name)`

29. **drop_index — movie_comments — ix_movie_comments_movie_status_created** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movie_comments_movie_status_created'), table_name='movie_comments')`

30. **drop_index — movie_credits — ix_movie_credits_movie_role** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movie_credits_movie_role'), table_name='movie_credits')`

31. **drop_constraint — movie_credits — uq_movie_credit_tmdb_credit** (POTENTIALLY RISKY). Removes the specific (movie_id, tmdb_credit_id) uniqueness guard; remaining five-column credit constraint is not equivalent. Current: named constraint absent.

    `op.drop_constraint(op.f('uq_movie_credit_tmdb_credit'), 'movie_credits', type_='unique')`

32. **drop_index — movie_ratings — ix_movie_ratings_source_status_due** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movie_ratings_source_status_due'), table_name='movie_ratings')`

33. **drop_index — movie_requests — ix_movie_requests_status_created_at** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movie_requests_status_created_at'), table_name='movie_requests')`

34. **drop_constraint — movie_requests — movie_requests_request_id_key** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('movie_requests_request_id_key'), 'movie_requests', type_='unique')`

35. **drop_index — movie_requests — uq_movie_requests_active_email_external_id** (POTENTIALLY RISKY). Removes uniqueness on lower(email), external_movie_id for active requests; request_id uniqueness is not equivalent. Current: index absent.

    `op.drop_index(op.f('uq_movie_requests_active_email_external_id'), table_name='movie_requests', postgresql_where="((external_movie_id IS NOT NULL) AND ((status)::text = ANY ((ARRAY['PENDING'::character varying, 'REVIEWING'::character varying, 'FOUND'::character varying])::text[])))")`

36. **drop_index — movie_requests — ix_movie_requests_request_id** (LIKELY INTENTIONAL). Index recreated later in this migration; inspect new definition below. Current: name present after recreation.

    `op.drop_index(op.f('ix_movie_requests_request_id'), table_name='movie_requests')`

37. **create_index — movie_requests — ix_movie_requests_request_id** (LIKELY INTENTIONAL). Current unique index enforces the listed key; likely index/constraint normalization. Current: index present.

    `op.create_index(op.f('ix_movie_requests_request_id'), 'movie_requests', ['request_id'], unique=True)`

    Observed definition: `CREATE UNIQUE INDEX ix_movie_requests_request_id ON public.movie_requests USING btree (request_id)`

38. **drop_index — movie_trailers — ix_movie_trailers_movie_available** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movie_trailers_movie_available'), table_name='movie_trailers')`

39. **drop_index — movie_trailers — ix_movie_trailers_movie_primary** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movie_trailers_movie_primary'), table_name='movie_trailers')`

40. **alter_column — movies — movies** (EXPECTED/INTENTIONAL). Makes TMDB ID nullable; matches the proven startup correction. Existing type is integer; no type conversion or backfill. Current: integer, nullable YES, unique btree ix_movies_tmdb_id retained.

    `op.alter_column('movies', 'tmdb_id', existing_type=sa.INTEGER(), nullable=True)`

41. **drop_index — movies — ix_movies_created_at** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movies_created_at'), table_name='movies')`

42. **drop_index — movies — ix_movies_original_language_release** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movies_original_language_release'), table_name='movies')`

43. **drop_index — movies — ix_movies_original_title_trgm** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movies_original_title_trgm'), table_name='movies', postgresql_ops={'lower(original_title::text)': 'gin_trgm_ops'}, postgresql_using='gin')`

44. **drop_index — movies — ix_movies_popularity** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movies_popularity'), table_name='movies')`

45. **drop_index — movies — ix_movies_title_trgm** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movies_title_trgm'), table_name='movies', postgresql_ops={'lower(title::text)': 'gin_trgm_ops'}, postgresql_using='gin')`

46. **drop_index — movies — ix_movies_vote_average** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_movies_vote_average'), table_name='movies')`

47. **drop_constraint — operation_states — operation_states_name_key** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('operation_states_name_key'), 'operation_states', type_='unique')`

48. **drop_index — ott_availability — ix_ott_availability_provider_date** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_ott_availability_provider_date'), table_name='ott_availability')`

49. **drop_index — ott_availability — ix_ott_availability_status_date** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_ott_availability_status_date'), table_name='ott_availability')`

50. **drop_constraint — ott_provider_health — ott_provider_health_provider_key** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('ott_provider_health_provider_key'), 'ott_provider_health', type_='unique')`

51. **drop_index — ott_provider_health — ix_ott_provider_health_provider** (LIKELY INTENTIONAL). Index recreated later in this migration; inspect new definition below. Current: name present after recreation.

    `op.drop_index(op.f('ix_ott_provider_health_provider'), table_name='ott_provider_health')`

52. **create_index — ott_provider_health — ix_ott_provider_health_provider** (LIKELY INTENTIONAL). Current unique index enforces the listed key; likely index/constraint normalization. Current: index present.

    `op.create_index(op.f('ix_ott_provider_health_provider'), 'ott_provider_health', ['provider'], unique=True)`

    Observed definition: `CREATE UNIQUE INDEX ix_ott_provider_health_provider ON public.ott_provider_health USING btree (provider)`

53. **drop_index — people — ix_people_name_trgm** (POTENTIALLY RISKY). No same-purpose replacement operation in this migration; integrity/performance protection may be lost. Current: index absent.

    `op.drop_index(op.f('ix_people_name_trgm'), table_name='people', postgresql_ops={'lower(name::text)': 'gin_trgm_ops'}, postgresql_using='gin')`

54. **drop_constraint — pinterest_boards — pinterest_boards_pinterest_board_id_key** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('pinterest_boards_pinterest_board_id_key'), 'pinterest_boards', type_='unique')`

55. **add_column — pinterest_oauth_tokens — pinterest_oauth_tokens** (LIKELY INTENTIONAL). Adds optional Pinterest refresh-token-expiry tracking; nullable timestamptz without a default/backfill. Current: column present, nullable YES.

    `op.add_column('pinterest_oauth_tokens', sa.Column('refresh_token_expires_at', sa.DateTime(timezone=True), nullable=True))`

56. **drop_constraint — production_countries — production_countries_iso_3166_1_key** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('production_countries_iso_3166_1_key'), 'production_countries', type_='unique')`

57. **drop_constraint — request_notification_deliveries — uq_request_notification_delivery_dedupe** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('uq_request_notification_delivery_dedupe'), 'request_notification_deliveries', type_='unique')`

58. **drop_index — request_notification_deliveries — ix_request_notification_deliveries_dedupe_key** (LIKELY INTENTIONAL). Index recreated later in this migration; inspect new definition below. Current: name present after recreation.

    `op.drop_index(op.f('ix_request_notification_deliveries_dedupe_key'), table_name='request_notification_deliveries')`

59. **create_index — request_notification_deliveries — ix_request_notification_deliveries_dedupe_key** (LIKELY INTENTIONAL). Current unique index enforces the listed key; likely index/constraint normalization. Current: index present.

    `op.create_index(op.f('ix_request_notification_deliveries_dedupe_key'), 'request_notification_deliveries', ['dedupe_key'], unique=True)`

    Observed definition: `CREATE UNIQUE INDEX ix_request_notification_deliveries_dedupe_key ON public.request_notification_deliveries USING btree (dedupe_key)`

60. **drop_index — research_runs — ix_research_runs_run_id** (LIKELY INTENTIONAL). Index recreated later in this migration; inspect new definition below. Current: name present after recreation.

    `op.drop_index(op.f('ix_research_runs_run_id'), table_name='research_runs')`

61. **create_index — research_runs — ix_research_runs_run_id** (LIKELY INTENTIONAL). Current unique index enforces the listed key; likely index/constraint normalization. Current: index present.

    `op.create_index(op.f('ix_research_runs_run_id'), 'research_runs', ['run_id'], unique=True)`

    Observed definition: `CREATE UNIQUE INDEX ix_research_runs_run_id ON public.research_runs USING btree (run_id)`

62. **drop_constraint — support_contributions — support_contributions_public_id_key** (LIKELY INTENTIONAL). Named unique constraint removed; current equivalent-key unique index remains/replaced it. Constraint-name compatibility still requires care. Current: named constraint absent.

    `op.drop_constraint(op.f('support_contributions_public_id_key'), 'support_contributions', type_='unique')`

63. **drop_index — support_contributions — ix_support_contributions_public_id** (LIKELY INTENTIONAL). Index recreated later in this migration; inspect new definition below. Current: name present after recreation.

    `op.drop_index(op.f('ix_support_contributions_public_id'), table_name='support_contributions')`

64. **create_index — support_contributions — ix_support_contributions_public_id** (LIKELY INTENTIONAL). Current unique index enforces the listed key; likely index/constraint normalization. Current: index present.

    `op.create_index(op.f('ix_support_contributions_public_id'), 'support_contributions', ['public_id'], unique=True)`

    Observed definition: `CREATE UNIQUE INDEX ix_support_contributions_public_id ON public.support_contributions USING btree (public_id)`

No other upgrade operations were found: no CREATE TABLE, DROP COLUMN, foreign-key change, type conversion, default change, explicit data UPDATE/backfill/DELETE/INSERT, or explicit rename. DROP TABLE inherently removes its archived rows; DROP/recreate is not an explicit rename. The downgrade was inspected only as historical-definition context and was never executed.
