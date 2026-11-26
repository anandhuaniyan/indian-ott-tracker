# Missing movie reconciliation — approved production pilot

12 October 2026, Asia/Singapore. **Completed successfully: exactly five movies imported; recurring reconciliation disabled.** The user explicitly approved a monitored five-movie deployment and prohibited bulk imports or routine scheduling without further approval.

## Release and compatibility

Only the worker was replaced. API, beat, frontend, PostgreSQL, Redis and tunnel retained their exact container IDs, images, start times and configuration fingerprints. All original schedules and every worker environment value, command, entrypoint, volume, tmpfs, network and security user were preserved.

- API: `sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5` (unchanged).
- Previous worker / retained rollback: `sha256:f85bd65c9201d167176c5d2ee519515b6161104585e75edefa52040129d61f95`.
- Deployed worker: `sha256:ff7b605966ce4f1797eab38b0306ab6d1026ec9bdc6794bfe8819ea4424432fd`, tag `otttracker-worker:reconciliation-pilot-20261012`, container `1c9394082a1b`.
- Beat: `sha256:183733abe5a9feb3d93dd2f14ac8f4f90ae0bc78517574110f5f0d93733f7574` (unchanged).

The worker image derives from the exact retained live image with only the seven reviewed runtime files copied in. Built-file hashes match the previously tested candidate; no dependency updates or unrelated working-tree changes were included. Runtime imports and task registration passed. All three services' required movie/discovery/operation ORM columns exist in the live database; TMDB/IMDb unique indexes were verified. No migration was applied.

The existing read-only safe-release precheck was adapted in a **separate pilot copy** to the freshly audited API image and existing `c12a2026merge` Reader/Chess schema; the original helper was preserved. All 84 topology/data/drift checks passed. The Compose configuration gate checked exact environment and resolved production mounts before release, and actual post-release Docker configuration matched. Compose renders literal dollars escaped; the established release-helper normalization was used without changing the stored password hash. Rollout used worker-only `--no-deps --no-build --pull never --wait`. The worker was idle before replacement.

## Backup and rollback

Fresh archive: `ops/odiyan-reconciliation-20261012/backups/20261012-012615/ott_tracker-before-reconciliation.dump`, **151,507,141 bytes**, SHA256 `26312d76e31bbc03a6be836a510f3b5cf21dde8e19a38e345b7a109a611bff0e`. Backup ACLs grant only the Windows account and SYSTEM. Native dump and archive-list checks passed.

This fresh archive was also fully restored with `pg_restore --exit-on-error` into a disposable PostgreSQL 16 instance with **network disabled and no production data volume**. Restore exited zero. Restored counts: 46,876 movies, 10 users, 34 movie requests, 9 game scores, 21 multiplayer matches, 5 support contributions; revision `c12a2026merge`. The exact isolated test container was stopped and removed after verification. Evidence: `pilot/backup-full-restore-verification.json` and `pilot/backup-restore.exit.txt`.

Worker and beat immediate pre-release images remain retained under `otttracker-worker:rollback-reconciliation-20261012` and `otttracker-beat:rollback-reconciliation-20261012`. Beat did not change. The guarded worker-only rollback helper and override were validated before rollout. From the repository root, the rollback command is:

```powershell
.venv/Scripts/python.exe ops/odiyan-reconciliation-20261012/pilot/release.py rollback
```

It checks protected-service drift and the exact retained image, reconstructs current environment values **in memory**, restores only the worker and checks health/configuration afterward. It refuses unknown baselines. Do not invoke the override YAML directly: its environment placeholders must be supplied by the helper. No actual rollback was necessary or executed. Rollback preserves the five imported movies and all newer user data; it does not restore the whole database, delete records or reverse a migration.

## Pilot identities and public verification

Each identity was absent from the local catalogue, passed title/original-title/alternate-title conflict checks, and had an IMDb Find response resolving **only** to the same TMDB movie, with no TV resolution. The existing discovery/metadata workflow performed the imports; a one-off pilot guard required both identifiers. No persistent enablement setting was changed.

- **46959 — [Kothay Pabo Tare](https://otttracker.in/movies/46959)**; Bengali; TMDB `1787726`, IMDb `tt21412598`; release 2010-08-29. Normal and language search, Deep Search, Live local matching, details, browser route, crawler-rendered page and sitemap: **PASS**.
- **46960 — [Four Rooms](https://otttracker.in/movies/46960)**; English; TMDB `5`, IMDb `tt0113101`; release 1995-12-09. All the same checks: **PASS**.
- **46961 — [Judgment Night](https://otttracker.in/movies/46961)**; English; TMDB `6`, IMDb `tt0107286`; release 1993-10-15. All the same checks: **PASS**.
- **46962 — [Life in Loops (A Megacities RMX)](https://otttracker.in/movies/46962)**; English; TMDB `8`, IMDb `tt0825671`; release 2006-01-01. All the same checks: **PASS**.
- **46963 — [Star Wars](https://otttracker.in/movies/46963)**; English; TMDB `11`, IMDb `tt0076759`; release 1977-05-25. All the same checks: **PASS**.

All five are `FULL` visibility and present in the live `/sitemap-movies-5.xml`. There were 37 successful public HTTP checks, plus the actual API health endpoint. Both existing Odiyan records remain searchable. Public verification used API responses, browser-route HTTP responses and crawler-rendered HTML; it did not perform an interactive browser click-through.

Provider omissions were preserved: Kothay Pabo Tare has no supplied poster or synopsis; its 11 cast and 8 crew entries, genres and release date were imported. The Life in Loops documentary has zero cast entries in both source and local detail responses; crew, poster and synopsis are present. The other three films have posters, synopses, cast and crew. No missing metadata was invented, and no OTT availability was inferred.

## Integrity, load and health

- Final movie count **46,881**, exactly five above the pre-pilot **46,876**.
- Content hashes/counts for **50 existing-data scopes** matched before/after: all old movies and their owned metadata, external IDs, OTT availability/evidence, community ratings/comments, user/auth/support records, and Reader/Chess/game/multiplayer data. Old movie IDs were bounded at 46958 to exclude only new inserts. Shared cast/crew/studio entities may be upserted by existing enrichment, as documented before approval; the unchanged claim applies to the checked scopes.
- Zero duplicate TMDB identities and zero duplicate provider/external identities; every imported IMDb identity belongs to exactly its corresponding local movie. Zero checked external-ID orphans. The reconciliation advisory lock was released.
- Pilot: **40 candidates, 5 imports, 15 already local, 8 eligible deferred, 11 exclusions, 1 recent-check skip; zero ingestion/API failures**. The eight deferred candidates were not imported or queued for further reconciliation.
- Persisted discovery run **100** is `COMPLETE`, with five imports and zero failures. Operation status `BOUNDED` records the intentionally exhausted sample budget; it is not an ingestion failure. Final inspection found no active, reserved or scheduled reconciliation tasks.
- Pilot report measured **39 bounded TMDB requests and 44.903 seconds**, including identity Find checks. The two earlier read-only samples and later public verification made additional read requests; 39 is the pilot-run counter, not the entire session's total.
- All six containers with healthchecks were healthy; tunnel was running; **zero restart counts**. Worker answered Celery ping. API/beat and every other protected service retained their exact pre-release identities. Only the approved worker replacement occurred.
- PostgreSQL final sample: 6 sessions, **zero lock waits and zero transactions older than 60 seconds**. Final sampled CPU percentages: API 0.20%, worker 0.09%, beat 0%, PostgreSQL 0%, Redis 0.31%. Memory: API 224.1 MiB, worker 588.4 MiB, beat 97.77 MiB, PostgreSQL 726.6 MiB, Redis 23.89 MiB. These are observations, not measured peak guarantees.
- `MOVIE_RECONCILIATION_ENABLED=false` in the deployed worker and API; live beat has no new reconciliation entry. Existing schedules were preserved. No bulk-import mode or full automatic scheduling was enabled. No further imports are authorized by this pilot.

## Evidence

All pilot evidence is under `ops/odiyan-reconciliation-20261012/pilot/`: `preflight.log`, compatibility probes, `image-qa.json`, release/rollback helper and overrides, `release-before.json`, `deploy-after.json`, `identity-dry-run.json`, `import-result.json`, integrity snapshots/comparison, `public-verification.json`, `final-health.json`, `database-health.json`, resource samples and `final-state.json`. Original regression evidence remains in the parent directory: 95 passing tests locally and in each scoped API/worker candidate, plus five PostgreSQL concurrency/ingestion checks.
