# Movie fingerprint audit — 4 October 2026

AUDIT RESULT: **NEEDS ATTENTION**. Existing WAL proves six movie updates during the release window. Fingerprint instability is not indicated. Exact changed columns, old values, and the executing client remain unproven; no production repair was attempted.

## Required findings

- BEFORE MOVIE COUNT: 44,365.
- AFTER MOVIE COUNT: 44,365.
- COUNT CHANGED: NO.
- BEFORE FINGERPRINT: `c26d5f159a6ed9747c1ea76977df43ad`.
- AFTER FINGERPRINT: `ac32ec62d9ee0be9654a72f8b34ee473`.
- FINGERPRINT CHANGED: YES.
- FINGERPRINT METHOD DETERMINISTIC: YES, for unchanged visible rows, schema and serialization settings.
- FINGERPRINT SCOPE: every physical column of `movies`, separately from related tables; details below.
- SNAPSHOT WINDOW: original file completion timestamps 2026-10-04 **05:21:17.803815–05:24:02.890423 UTC**, or **13:21:17.803815–13:24:02.890423 SGT**. These are file timestamps, not instrumented SQL snapshot timestamps.
- CHANGED MOVIE ROWS IDENTIFIED: six UPDATE records, transaction **2066921**, committed **05:22:10.509215 UTC / 13:22:10.509215 SGT**.
- CHANGED COLUMNS: UNKNOWN from retained evidence. Current values are preserved separately; they must not be treated as proven changed values.
- BACKGROUND MOVIE JOB DURING WINDOW: NO observed in the available worker/beat logs and task records. Absence of records does not prove absence of every external process.
- TASK/JOB: no original-window movie task identified. A later scheduled metadata job is documented below.
- ADMIN/API MOVIE WRITE DURING WINDOW: UNKNOWN; no matching retained audit entry or mutation request was found.
- DONATION WORKER CODE TOUCHES MOVIES: NO for the reviewed donation-reminder/contact-request delivery path. The worker also hosts ordinary movie tasks.
- WORKER STARTUP CAUSED MOVIE WRITE: UNPROVEN; reviewed startup code and observed logs provide no explanation for these writes.
- MOST LIKELY CAUSE: **D, unrelated external production process**, associated with a contemporaneous October OTT/Instagram backfill workflow. This is an inference; definitive attribution remains **F, unable to determine from retained evidence**.
- DATA CORRUPTION EVIDENCE: UNPROVEN. A fingerprint difference and six UPDATE records alone do not establish incorrect data.
- REPAIR REQUIRED: UNDETERMINED; no blind restoration recommended.
- PRODUCTION DATA MODIFIED BY THIS AUDIT: **NO**.
- EVENT 84 STILL SENT: YES; attempts **7**, sent_at **2026-10-04 05:23:17.730715+00**.
- DONATION REMINDER REPAIR HEALTHY: YES; candidate worker healthy, existing reminder and notification-event counts remain one each. Nothing was resent.
- RECOMMENDED NEXT ACTION: obtain confirmation from the operator of the independent October workflow about the six updates and their intended columns. Evaluate any correction separately against authoritative movie evidence. Consider reliable update timestamps and row-level auditing in a separately authorized task.

## Preserved originals and method

The exact original files remain under `tmp/reminder-release-20261004/`:

- `worker-repair-data-before.json`
- `worker-repair-data-after.json`
- `fingerprint.py`

Byte-identical copies were saved under `tmp/movie-fingerprint-audit-20261004/` as `original-before.json`, `original-after.json`, and `original-fingerprint.py`. SHA-256 equality was checked for all three. No regenerated current snapshot was labeled historical.

The original movie query is:

```sql
SELECT count(*), md5(coalesce(string_agg(h, '' ORDER BY h), ''))
FROM (SELECT md5(row_to_json(t)::text) h FROM "movies" t) s;
```

Explicit ordering of row hashes removes dependence on SQL scan order. NULLs are represented by PostgreSQL JSON serialization. Python dictionary ordering does not contribute to this digest. `row_to_json` uses table attribute order; textual timestamps, floats and JSON representations can depend on schema/session settings. Historical settings were not saved, so equivalence of those settings cannot be independently established. MD5 is a change indicator, not a cryptographic proof of data integrity.

Three identical reads in one REPEATABLE READ READ ONLY transaction, followed by three reads in separate fresh READ ONLY sessions, all returned count **44,365** and current fingerprint **`55671dd8c581b9814f091ea314bd9417`**. Current settings were TimeZone `Etc/UTC`, DateStyle `ISO, MDY`, extra_float_digits `1`. The later hash is current evidence, not the original after-release hash.

The original script queried tables sequentially in a read-only READ COMMITTED transaction. Each statement has its own snapshot; the entire multi-table report is not one atomic database snapshot.

## Exact scope

The `movies` fingerprint covers these 35 physical columns:

```text
id, tmdb_id, title, original_title, overview, release_date,
runtime_minutes, poster_path, backdrop_path, popularity,
vote_average, vote_count, original_language, adult, created_at,
updated_at, status, tagline, budget, revenue, collection_tmdb_id,
collection_name, collection_poster_path, collection_backdrop_path,
release_status_code, theatrical_release_date, ott_research_eligibility,
release_classified_at, safety_classification, safety_risk_score,
safety_reasons, safety_public_visibility, safety_classification_source,
safety_classified_at, safety_manual_override
```

This is not a joined movie/OTT/cast/gallery fingerprint. The original script selected tables starting with movie/game/multiplayer/support, plus users, contact_requests, request_notification_deliveries and alembic_version. Consequently movie_credits, movie_images, movie_genres, movie_ott_availability, movie_ratings, movie_release_dates, movie_trailers and other selected movie associations had separate digests. Tables such as ott_availability, ott_evidence, external_ids, people, genres and languages were not incorporated into the `movies` digest through relationships or included by that name-selection rule. IMDb identifiers in another table do not contribute to this digest.

## Six confirmed updates

Existing PostgreSQL WAL identifies the movies relation (tablespace 1663, database 16384, relfilenode 16416), six UPDATE records and transaction 2066921's commit timestamp. Current rows with `xmin = 2066921` matched all six WAL new-tuple block/offset positions:

- **115 — Bethlehem Kudumba Unit**, tuple `(561,10)`. Current TMDB ID NULL; release_date 2026-08-21; runtime 155; updated_at `2026-07-31 06:26:02.75405+00`.
- **6174 — Sardar 2**, tuple `(925,21)`. Current TMDB ID NULL; release_date 2026-09-10; runtime 165; updated_at `2026-07-31 07:55:21.149059+00`.
- **6316 — Romanchakam**, tuple `(1938,18)`. Current TMDB ID NULL; release_date 2026-09-02; runtime 140; updated_at `2026-07-31 07:57:00.834575+00`.
- **30572 — Eyes**, tuple `(2642,17)`. Current TMDB ID NULL; release_date 2015-06-06; runtime 95; updated_at `2026-09-10 19:38:23.923994+00`.
- **44446 — #Love**, tuple `(1063,25)`. Current TMDB ID NULL; release_date/runtime NULL; updated_at `2026-10-04 05:16:21.629787+00`.
- **44447 — Mahendragiri Varahi**, tuple `(1064,25)`. Current TMDB ID NULL; release_date/runtime NULL; updated_at `2026-10-04 05:16:35.833877+00`.

All six currently have status Released. The shared commit time is the strongest modification-time evidence. Their current NULL TMDB IDs do **not** prove that tmdb_id was changed by this transaction. WAL descriptors do not establish the exact changed columns or before values. Old updated_at values also cannot be reconstructed from the aggregate release fingerprints.

Full current rows and repeat samples are saved in `tmp/movie-fingerprint-audit-20261004/current-rows-and-final-check.json`. Compact row identities are in `changed-movies-xid2066921.json`. WAL descriptors/commit evidence are in `movie-wal-records.txt`, `transaction-wal-records.txt` and `movie-wal-analysis.json`; attribute layout is in `movie-attribute-layout.json`.

An attempt to recover tuple attributes from WAL full-page images could not finish: segment `0000000100000008000000C8` was recycled during the investigation before its raw images could be extracted. Saved descriptors remain available, but no column-difference report was produced. No retention settings, logging, extensions or backups were changed/restored to recover this evidence.

## Why updated_at did not reveal these writes

No current movie rows had created_at, updated_at, release_classified_at or safety_classified_at within the original completion window. Nevertheless WAL independently proves six updates.

`app/models/mixins.py` declares updated_at with `server_default=func.now()` and `server_onupdate=func.now()`. The latter declares expected server behavior; it does not create a PostgreSQL update trigger. The production movies table has no non-internal triggers. Thus updated_at is not a reliable universal write timestamp in this installation. This audit did not change the model, database or timestamps.

## Attribution and background activity

The deployed image was verified as `sha256:20a9e807a86e6293911a6eebfe0f5a18e2d22206d61ceb605f9c7966346f8f30`. Compared with the immediately preceding worker, its reviewed application-code difference was contact_requests.py, covering reminder labels, event registration and the email template. Donation delivery loads the request/outbox records, sends email and updates their notification state; it does not load or update Movie.

Reviewed Celery construction/task discovery showed no startup movie mutation or reconciliation hook. Task-success/failure bookkeeping runs after tasks rather than as a startup movie mutation. The authorized recovery invoked the contact-request service directly, not a Celery task signal path.

Replacement worker connected at 05:21:23.094 UTC and became ready at 05:21:24.116. Available original-window worker logs show no movie task received/executed before the 05:22:10 commit. Beat at 05:20:59 scheduled request Discord/email recovery, with no recorded movie job in that interval. No matching admin audit, operation completion/success/failure, or backfill-attempt timestamp was found. Available API logs for 05:20–05:25 contained no POST/PATCH/PUT/DELETE request lines. These are evidence limitations, not proof that no outside client wrote data.

Existing PostgreSQL settings had log_statement none, log_min_duration_statement -1 and track_commit_timestamp off. WAL still supplies the transaction commit record, but not the client/actor. Historical Docker events returned no retained entries for the interval and could not identify an executing CLI process.

The local independent `backfill_october_audit.py`, timestamped 05:16:27 UTC, contains exactly these six titles and an October manual OTT/Instagram-candidate workflow. It supports an association with a contemporaneous external operation. It does not prove that this specific script executed transaction 2066921, which columns it updated, or whether those updates were intended. The script also contained a hard-coded database credential accidentally displayed during its initial tool read; the value is omitted from this report and was not copied into audit evidence. No credentials were changed in this task.

### Later scheduled activity must not be confused with the original change

Unchanged beat scheduled tmdb.metadata_enrichment and operations.data_health at **05:30:59.642 UTC / 13:30:59.642 SGT**, outside the release snapshot window.

- Metadata task `76501e21-1805-4b2f-87c8-2f6204bb94a0`: received 05:30:59.644; finished 05:31:20.214 UTC; processed 20, failed 0, cursor 41372.
- Data-health task: received 05:30:59.645; finished 05:31:10.342 UTC; scanned 250, created_or_open 704, cursor 4500. These metrics are not a count of changed movies.

Later WAL activity correlates with that maintenance. This explains subsequent current-state fingerprint changes, but cannot explain the six original-window updates at 05:22:10.

## Donation health and audit boundaries

Final read-only verification found event 84 SENT, attempts 7, sent_at populated, one matching reminder and one notification event. The deployed candidate worker remained healthy. No delivery method was called, no reminder/event was created and no cooldown was changed by this audit.

Production operations in this investigation were reads: SELECT/read-only transactions, container inspection/log reads, code reads and existing WAL inspection. No UPDATE/INSERT/DELETE, deployment, restart, migration, schedule/configuration change, backup restore or Git reconciliation was performed. Local evidence files and this report were created only. Existing unrelated working-tree changes were left untouched.

The next decision requires the independent workflow operator's evidence. Do not restore any of these rows solely because the release fingerprints differ. Exact actor/column attribution remains unresolved, while the Donation Reminder repair remains healthy.
