# Atomic manual discovery pilot — local qualification

Completed: 2026-10-20T11:01:18.108920+08:00 (SGT).

**GO for local transaction qualification and requesting separate one-movie execution approval. No production pilot is approved or executed by this report.** A fresh production backup/preflight and an explicitly approved corrected execution path remain required.

## Root cause and exact correction

The manual-pilot exception handler previously rolled back identity changes, then committed a separate HELD audit. The correction removes that second transaction entirely. Failure evidence is logged locally by run UUID and exception type, without provider payloads, credentials or SQL error text.

The identity and COMPLETE audit now flush in the same PostgreSQL transaction before a single COMMIT. Any pre-commit failure rolls back both. A newly appearing audit name is inserted, never updated: the unique constraint rejects concurrent reuse and rolls back the identity. KeyboardInterrupt/SystemExit also roll back before being re-raised. A failed rollback invalidates the unusable Session. No unrelated scheduled-reconciliation or audit service was changed.

## Transaction-path review

- Invalid allowlist, UUID, language scope or non-fresh Session: rejected before mutation.
- Empty scope, no eligible metadata, advisory-lock contention and successful replay: no new writes.
- Snapshot/provider/type/title/language/reverse-IMDb failure: rollback, no failure audit.
- Table/row lock conflict, ownership conflict, target drift, insert/flush or audit uniqueness failure: rollback of the complete write transaction.
- Successful IMDb-only Garividi case: one external_ids INSERT and one operation_states INSERT, one COMMIT, no UPDATE or DELETE.
- Cancellation before commit: rollback, then preserve cancellation semantics.
- Lost COMMIT acknowledgement: UNKNOWN, no automatic retry, no failure audit. PostgreSQL has either the complete pair or neither. Read-only verification of the exact run UUID and identity is mandatory before further action.
- Failure of the separate shared advisory-lock connection or its release can propagate. It does not create a separate audit transaction; if it occurs after COMMIT it must also be treated as unresolved until read-only inspection. No success is inferred from process failure.

**Limit:** no client can guarantee zero committed writes when the connection is lost after the server commits but before acknowledgement. The tests deliberately reproduce this with two committed inserts and UNKNOWN. This is distinguished from pre-commit failure, where zero committed application-row mutations are verified. PostgreSQL sequence allocation may leave gaps after rollback; no sequence reset is attempted. No promise of zero server-side sequence movement is made.

## Exact changed/local files and hashes

The sole application source changed is app/services/manual_discovery_pilot.py. Existing 24 regression tests, production configuration, worker images, shared reconciliation/audit code and deployment wrappers were not edited. The remaining files are new isolated QA/read-only evidence helpers:

- `app/services/manual_discovery_pilot.py` — SHA-256 `4b4c1115b100363572df6770247fbd927ce76ef748a5e4a8ca567a593781bcd4`.
- `ops/atomic-pilot-20261020/backup_check.py` — SHA-256 `2f0c0d1dfcfe60bc1325d602a8e5643076b6d36d3a6e862836d7603b665c14a5`.
- `ops/atomic-pilot-20261020/captured_preservation.py` — SHA-256 `5706772809aa5ea5515feddd3186c88212123265d0297ecdce438edf893329d1`.
- `ops/atomic-pilot-20261020/identity_readonly_payload.py` — SHA-256 `8d8f7263ea8da29911de2940e7d35a72b96416893b6572ab4fae50cbaec937ac`.
- `ops/atomic-pilot-20261020/preservation_runner.py` — SHA-256 `8f3e3c71e3b33d6cfda224ea8e63ec9561ccdb9387948c94f4373baaf3b2cba4`.
- `ops/atomic-pilot-20261020/qualify.py` — SHA-256 `ca23378a52153926aacf14dd15eff5b3b6a74ce17bf205d34d2b6e02bf5cb5a7`.
- `ops/atomic-pilot-20261020/regressions.py` — SHA-256 `dba960974bf1fe8764ef9b448fb0e537e467641b6dda23fa32ab4476f1d33e54`.
- `ops/atomic-pilot-20261020/state.py` — SHA-256 `d768f5bd469d6017487e9c5b886be3cc5670095b5e89e90a178e04ca9c02296d`.
- `ops/atomic-pilot-20261020/test_atomic_pilot.py` — SHA-256 `c28bd583b93488954a6629b4e090826bc62c60f35e7d2631b2113757e36ca01b`.
- `ops/atomic-pilot-20261020/verify_readonly.py` — SHA-256 `6d0d2c8753124cef24da67b15347fab7ee6d8f7917a5c128db37f9c6714d2d93`.

The manifest is ops/atomic-pilot-20261020/source-hashes.json. This qualification used a read-only file overlay on the exact approved image; it did not rebuild or alter that image. The corrected source is NOT installed in the running worker.

## Test results — final corrected source

- **20 new real PostgreSQL tests passed twice** (11.08s and10.59s), zero failures/errors/skips. Covers two-insert success, both insert failure points, case-insensitive ownership conflicts, real audit uniqueness race, advisory concurrency, row/table contention, same/new UUID replay, terminated backend before identity/audit insertion, provider/scope failures, missing movie, lost commit acknowledgement and cancellation.
- **24 existing discovery regression tests passed**, independently (1.47s), unmodified.
- **387 existing worker regressions passed** (28.91s; includes those24), zero failures/errors/skips. Existing dependency deprecation warnings remain; no new warning category is claimed resolved.
- Offline captured-public-record test passed using the original full movie and relationship snapshots: Garividi is the only success target; only external_ids and operation_states changed across87 application tables. Its existing fields, artwork references, rating, credits, release-date metadata and unrelated audit sentinel remained unchanged. Same UUID replay and a fresh UUID on an already-complete record were write-free.
- Captured conflict-batch simulation rolled back every attempted change, including the audit; all87 table hashes matched. No HELD audit survived. These were offline clones, not production writes or approval for held movies.
- Transactional QA triggers on all87 application tables count committed row mutations. Success has INSERT2/UPDATE0/DELETE0. Tested pre-commit failures have INSERT0/UPDATE0/DELETE0. The concurrency audit-race case has only the independently committed competing writer's one audit insert; the pilot adds no committed change and does not overwrite it.

Commands: `python ops/atomic-pilot-20261020/qualify.py`, `python ops/atomic-pilot-20261020/regressions.py`, `python ops/atomic-pilot-20261020/preservation_runner.py`. Complete subprocess commands/exits/stdout/stderr are retained in commands.jsonl. The first broad-regression attempt had two fixture-path collection errors from the local mount layout; correcting the mount to preserve repository-relative fixture paths produced the passing runs. No test assertions were removed or skipped. An initial deployed-source hash comparison mixed raw CRLF bytes and normalized inspect.getsource; comparison using the original normalized method confirms the unchanged source.

## Isolated backup and restoration evidence

Only uniquely named disposable QA containers/internal networks were created; no production volumes, ports, database credentials or queues were attached. All created QA databases/containers/networks were removed at the end.

A synthetic PRE-pilot PostgreSQL database was dumped using pg_dump custom format. The two-insert pilot then ran locally and was checked as INSERT:2. The archive was restored with pg_restore --exit-on-error into a separate clean discovery_restore QA database. All87 application-table hashes exactly matched the pre-pilot database, demonstrating restoration of the pre-pilot state. Truncated archive input was rejected.

Archive: ops/atomic-pilot-20261020/isolated-discovery-qa.dump; 396478 bytes; SHA-256 `e8953e289ecfac05c9330a000be64579ab8a6b4290a45202bc02afb76daae2b7`. Restore exit0. Evidence: backup-restore.json and restore-process.json.

**This is synthetic isolated restore qualification, not a current production backup.** No live database backup or restoration was performed. Future production execution must verify its own fresh recoverable backup; never restore a whole database over newer production changes automatically. Post-commit corrective writes require their own approved scope.

## Fresh read-only identity and production checks

Production49219 remains Garividi Lakshmi, TMDB1555847, language te, original title గరివిడి లక్ష్మి. No external-ID row exists for it; no other owner of tt37645628 was found. TMDB detail imdb_id and external_ids.imdb_id both equal tt37645628; official reverse lookup returns only1555847. [IMDb's primary title record](https://www.imdb.com/title/tt37645628/) returned through web search independently corroborates the title, Telugu, director Gowri Naidu Jammu and Kayal Anandhi. Direct title-page fetching returned403; this is recorded as a retrieval limit, not identity evidence against the movie. No ratings, dates, credits or posters were copied from these sources.

Fresh full target fields and all eight relationship hashes match the previous closing snapshot. Evidence: identity-fresh.json, production-preservation.json, independent-imdb-evidence.json.

All eight production fingerprints match the successful baseline. Worker remains healthy on `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Registrations/schedule match; both new discovery paths remain disabled and no manual queue consumer exists. Normal scheduled jobs were not interrupted.

Deployed service normalized-source SHA-256 remains `147ea7ec58bf0756d13881de0812b9211d1bb0c4c14b9c068616514727030a57`; its raw file SHA is `65e9f990935c7faf39897ee4eb6c0552436798e1c1d5e421377fb3649d88d52f`. These use different newline-normalization methods and are not interchangeable. The local corrected file is separately pinned above. No worker redeployment occurred.

Both hold-owner replies remain PILOT PERMITTED for the exact earlier one-movie exception, with their general holds active and pending work preserved. No release message was sent. Games turn01a15725-341a-7d40-9ca0-30f4575a10e1; September OTT turn01a15725-3f9b-7d43-abab-fad69e4e6503. This local-only authorization does not reactivate the stopped production attempt.

## Decision and boundaries

Local correction, PostgreSQL atomicity and isolated restoration are qualified. No production inserts, updates, deletes, migration, deployment/restart/replacement, discovery activation, business task dispatch, consumer activation or hold release was initiated. No other proposed movie was repaired.

Request separate explicit approval before executing movie49219 only, using the exact corrected source/procedure and fresh identity/ownership, hold-owner, backup and preservation checks. Do not invoke the unchanged deployed manual task as though it contained this correction. Any eventual one-shot execution must preserve disabled discovery settings and avoid a manual consumer. An ambiguous commit must stop for read-only resolution, never automatic retry or deletion. The current local QA harness cannot execute a production pilot and is not a production execution approval.
