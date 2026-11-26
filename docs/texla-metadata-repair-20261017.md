# Texla controlled metadata repair — 17 October 2026

**SUCCESS — approved production identity repair completed and verified through read-only queries. Discovery improvement is prepared locally, not deployed or scheduled.**

## Fresh preflight

- Correct Compose project `indian-ott-tracker`, services and production mounts confirmed. Database `ott_tracker`, migration revision `c13a2026dream`.
- All eight observed containers matched the investigated baseline: identical IDs/images/starts/restart counts/configuration fingerprints; services running and all configured health checks healthy. No competing transaction or movies writer was observed at preflight. A row lock, serializable transaction and exact before-state comparison guarded the later write.
- Local47999 still mapped to TMDB1642924, titleTexla. Both original-language and original-title values were NULL.
- Fresh official TMDB detail and IMDb-find requests returned the same movie identity, original language `ta`, original title `டெக்ஸ்லா`, IMDb `tt40240465` and director Aishwarya Rajinikanth/TMDB1097386. Indexed [IMDb title evidence](https://www.imdb.com/title/tt40240465/) corroborates principal identity; [Dinamani's Tamil title announcement](https://www.dinamani.com/cinema/cinema-news/2026/Feb/27/the-title-teaser-of-aishwarya-rajinikanths-film-texla-has-been-released) corroborates exact spelling. Indexed pages have freshness limits; the machine identity checks used fresh official TMDB responses.
- External-ID uniqueness constraints inspected; no conflicting owner or custom trigger found. Full row before-state and related identity rows saved before writes.

Evidence: `ops/texla-repair-20261017/preflight-database.json`, `preflight-pass.json`, `project-and-mounts.json`, `runtime-before.json`.

## Verified backup and restore viability

Private, Git-ignored backup directory with inherited permissions removed and explicit current-user access:

`C:\Users\anadh\Development\indian-ott-tracker\backups\texla-20261017T063054Z-00ad91\ott_tracker.dump`

- PostgreSQL custom archive:157,129,186 bytes.
- SHA-256:`94e135ede49a2987c039bb64a4895e382b53a46860a8742a5730a35540ae2c28`.
- Held exported repeatable-read, read-only snapshot for consistent pg_dump and public-table counts.
- Restored successfully into a newly created disposable PostgreSQL instance using the already cached production PostgreSQL image. Network`none`, no host ports or production mounts; no application workers started.
- All88 public-table counts matched the exported snapshot; Texla's identity/before-values were readable and migration revision matched `c13a2026dream`. Archive hash was reread after restore and before repair.
- Disposable instance and its own anonymous volume were removed; cleanup exit0. No existing production service or volume was restarted, replaced or removed.

`verified-backup.json`, `backup-snapshot.json`, `restore-stderr.txt` and `restore-cleanup.json` hold certification evidence. Backup contains database schema/data; `--no-owner --no-acl` means cluster roles/grants and service secrets/configuration must be supplied separately for a full disaster restore. The drill validates schema/data restoration, not a complete application disaster-recovery deployment.

## Exact committed operations

Commit acknowledged at `2026-10-17T06:32:51Z` (14:32:51 SGT).

- **UPDATE movies47999:** `original_language`:NULL → `ta`; `original_title`:NULL → `டெக்ஸ்லா`.
- **INSERT external_ids77820:** movie_id47999, provider`imdb`, external_id`tt40240465`; source_urlNULL; created_at/updated_at`2026-10-17T06:32:51.145817Z`.
- **Totals:** one UPDATE, one INSERT, zero DELETEs. Zero new movies. Zero rating writes.

All other fields on47999 remained byte/value-equivalent in the transaction, including ID, TMDB mapping, English title, overview, status, artwork, dates, runtime, popularity, scores and safety/release-classification fields. Existing relationships were preserved. This deliberately narrows the earlier report's candidate A to the latest authorization: no status/poster/popularity changes, no overview removal and no pending-rating insert.

The pre-existing overview “Texla is upcoming to streaming platforms.” remains unchanged because this authorization required preserving existing metadata. It is still an unsupported placeholder, not verified OTT evidence; correcting it is a separate scope item. No release year/date, real rating, poster or OTT availability was invented.

The write used a short serializable transaction, NOWAIT target-row lock,2-second lock timeout,30-second statement/idle timeouts, global case-insensitive IMDb ownership checks and database uniqueness constraints. A complete before-state was fsynced locally before writes; pending operations and preservation checks were fsynced before commit. `pg_stat_xact_user_tables` confirmed writes only to movies and external_ids, with the exact counts above. Generic enrichment/admin repair/import endpoints were not invoked.

Immutable operation evidence: `repair-before.json`, `repair-pending-commit.json`, `repair-committed.json`; implementation: `repair.py`. Do not rerun the mutation script blindly. It uses exclusive journal creation and rejects drift.

## Read-only production verification

At `2026-10-17T06:33:24Z`, current production API handler code queried real PostgreSQL under a READ ONLY transaction, using a limiter replacement only in the disposable inspection process. No public HTTP search, browser, Redis mutation, movie-detail/Dream Cast request or running-process patch was used.

Observed local47999 as the sole result for:

- `Texla`, all languages.
- `Texla`, Tamil`ta`.
- `Texla`, Indian-language region.
- `டெக்ஸ்லா`, Tamil`ta`.
- Prefix`Texl` and typo`Texlla`, Tamil`ta`.

English-language-only filter correctly returned zero. Tamil SQL identity predicate matched one row. Release-year2026 query remained zero because no release date has been verified; year filtering was not weakened. IMDb and TMDB map uniquely to the same existing local movie.

Complete ordered row fingerprints matched for **all unrelated movies, all OTT availability, all ratings and unrelated external IDs**, both within the repair transaction and in the immediate independent verification. Texla credit/image/release/alternative-title relationship fingerprints were unchanged. This verifies the repair's preservation boundary; normal production jobs may change unrelated data later.

All eight observed production container/runtime fingerprints remained identical after verification, including images, configuration/mount/network identities, starts and restart counts. No migrations, rebuilds, deployments, production restarts or configuration changes occurred.

Evidence: `verification.json`, `runtime-after.json`. Public browser/transport/cache behavior was intentionally not exercised because that would trigger unapproved writes; this is production SQL/handler verification, not a live-browser qualification claim.

## Tests and discovery readiness

- Original requested suite: **108 passed**,5 deprecation warnings,10.63s (`pytest-108.txt`).
- With new local candidate cases: **118 passed**,5 existing deprecation warnings,9.23s (`pytest-final.txt`). Isolated SQLite, fake providers and Redis isolation; no production test writes.
- Initial local candidate tests caught language selection reaching unrelated-language fixtures; the SQL selector was narrowed before the final passing run. No production source was altered during that correction.

The original date-free/new-movie reconciliation tests remain passing. Additional candidate `ops/texla-repair-20261017/undated_existing_candidate.py` provides bounded missing-field-only enrichment of known IDs, including undated movies, preserving populated metadata and rejecting identity conflicts. It defaults to dry-run, caps selection/requests at10, uses the existing rate-delayed client and reconciliation lock, and installs no schedule or implicit commit. The caller must roll back STOPPED runs and commit/checkpoint COMPLETE runs atomically.

The previous refresh-trigger patch remains a reviewed/tested reference, not the complete undated solution. Full preparation, integration gates and remaining PostgreSQL concurrency/scheduler qualification are documented in `ops/texla-repair-20261017/discovery-release-plan.md`. Production source provenance is still unresolved. No discovery code was deployed, no disabled schedule enabled, and no broad discovery/import/reconciliation job run. Reader's Corner, Games, Instagram, Dream Cast and newer production features remain on their existing release.

## Rollback and outstanding limits

No rollback was required or performed. Preserve the backup and journals. Any later reversal must use a fresh row/identity comparison: restore only the two changed fields if still at these values and remove only external_ids77820 if it still has the journaled identity and no later dependency. Never delete47999, restore the whole production database for this narrow repair, or overwrite subsequent legitimate enrichment. Seek approval before a postcommit reversal.

Outstanding: no verified release date/year/runtime/synopsis/OTT provider/rating; existing unsupported overview preserved; artwork remains unmodified; public browser/HTTP/cache verification intentionally omitted. Discovery package requires source-provenance reconciliation, integration and PostgreSQL concurrency/cooldown qualification before separate deployment authorization.

**Stopped after the approved metadata repair, read-only verification and local discovery preparation. Await separate authorization for discovery deployment or further metadata changes.**
