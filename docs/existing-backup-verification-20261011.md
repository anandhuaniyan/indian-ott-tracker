# Existing PostgreSQL backup verification

11 October 2026, Asia/Singapore. **The exact existing archive is intact and fully restorable.** No new production backup, migration, deployment, service restart, Redis mutation or Cloudflare change occurred.

One supplied expectation was stale: the restored archive contains **46,875 movies**, not 46,785. This was reconciled by read-only production queries: 46,785 current rows were created by the earlier precheck time, another 90 were created between that precheck and the backup, and none were created after the backup. Current production and the restored archive both contain 46,875 movies. The verification did not add those movies. The writer/process responsible for ordinary production additions was not investigated or changed.

## Requested results

```text
BACKUP_PATH: C:/Users/anadh/Development/indian-ott-tracker/ops/multiplayer-release-20261011/backups/20261011-233419/ott_tracker-before-chess.dump
BACKUP_SIZE_EXPECTED: 151466495
BACKUP_SIZE_ACTUAL: 151466495
BACKUP_SHA256_EXPECTED: 96b9610dcc93086c92d2b76123eada27f51d9c9d0795efc48641a33f244ad8e4
BACKUP_SHA256_ACTUAL: 96b9610dcc93086c92d2b76123eada27f51d9c9d0795efc48641a33f244ad8e4
BACKUP_HASH_MATCH: YES
PG_RESTORE_LIST: PASS
PG_RESTORE_LIST_EXIT_CODE: 0
DISPOSABLE_RESTORE: PASS — native full pg_restore succeeded
RESTORE_EXIT_CODE: 0
RESTORED_MOVIES: 46875 — supplied older expectation 46785; +90 reconciled
RESTORED_USERS: 10
RESTORED_GAME_SCORES: 9
RESTORED_MULTIPLAYER_MATCHES: 21
RESTORED_SUPPORT_CONTRIBUTIONS: 5
RESTORED_MOVIE_REQUESTS: 34
RESTORED_ALEMBIC_REVISION: f1a4c8d20501
CHESS_TABLES_IN_BACKUP: NO
READER_TABLES_IN_BACKUP: NO
BACKUP_SCRIPT_PIPE_BUG_CONFIRMED: YES
BACKUP_SCRIPT_REPAIRED: YES — verification section only
POWERSHELL_5_PARSE: PASS
POWERSHELL_7_PARSE: PASS
PRODUCTION_PRECHECK_AFTER: PASS — 85 checks
PRODUCTION_MODIFIED: NO — by this task
PRODUCTION_REVISION_AFTER: f1a4c8d20501
DATABASE_BACKUP_VERIFIED: YES — identity, listing, complete restore and schema/data readability
EXACT_ORIGINAL_MOVIE_COUNT_EXPECTATION_MATCH: NO — stale baseline reconciled, not hidden
MIGRATION_EXECUTED: NO
DEPLOYMENT_EXECUTED: NO
NEW_PRODUCTION_BACKUP_CREATED: NO
```

## Actual restore and evidence

Both listing and restoration consumed a seekable, **read-only mounted copy of the same original file**; no copied/re-exported archive was substituted. SHA-256 and size were checked before and after verification. `pg_restore --list` stdout, stderr and actual process exit code were captured completely into separate files. Its table-of-contents includes data for all seven required tables, including `alembic_version`, and no Chess/Reader tables.

Full restore used PostgreSQL 16 image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`, a labelled QA container with `--network none`, no published ports and no production volumes. The successful attempt used a dedicated labelled QA data volume, 768 MB memory limit, one CPU, and `pg_restore --exit-on-error --verbose --no-owner --no-acl`. Native restore exit was 0; the complete verbose stderr contains **zero ERROR/FATAL lines**. It was retained rather than discarded.

Queries read three representative rows from each of the six requested application tables without printing their private contents; all readability assertions were true. The schema exposed 914 public columns. The restored revision was exactly `f1a4c8d20501`; no Chess/Reader tables existed.

The first attempt used 2 GB tmpfs and failed with native restore exit 1 while creating a unique index: insufficient disposable disk space. That stderr remains in `verification/full-restore.stderr.txt`. The retry used isolated disk storage instead; no production storage was changed. The successful retry's QA wrapper initially exited 1 on its literal old movie-count assertion, **after** native restore and queries had succeeded. That mismatch was not suppressed or rewritten; it was subsequently reconciled read-only as described above. Native restore success is distinguished from the stale assertion failure.

After each attempt, only the ownership-label-verified QA container/storage was removed. Private restored test data was discarded; the original archive and all logs remain protected under the existing backup directory. No restore was ever directed at production.

Protected evidence directory:

`C:/Users/anadh/Development/indian-ott-tracker/ops/multiplayer-release-20261011/backups/20261011-233419/verification-disk/`

- `archive-list.stdout.txt`, `archive-list.stderr.txt`, `archive-list.exit.txt`: complete successful listing.
- `full-restore.stdout.txt`, `full-restore.stderr.txt`, `full-restore.exit.txt`: complete successful native restore; exit 0.
- `restored-query.stdout.txt`, `restored-query.stderr.txt`, `restored-query.exit.txt`: counts, revision, absent tables, schema/readability results; exit 0.
- `legacy-pipe-diagnosis.json` and its stdout/stderr/exit files: controlled isolated reproduction.
- `cleanup-*.txt`: labelled QA container/volume cleanup evidence.

These contain schema metadata and belong alongside the protected production backup, not in public release assets. The archive itself retains its original Windows-account/SYSTEM-only access policy.

## Pipe diagnosis and narrowly scoped script repair

An isolated diagnostic reproduced the original binary-stdin method. The writer received the identical `The pipe has been ended` error after reading only 2,359,296 of 151,466,495 bytes. Meanwhile, `pg_restore --list` exited **0**, stderr was empty, and its complete stdout matched the mounted-file listing. This demonstrates early metadata-consumer closure, not archive corruption. The diagnostic is separate from the successful verification method.

Only the verification section of `ops/multiplayer-release-20261011/backup-database.ps1` changed:

- Replaced binary stdin streaming into the production container with a network-isolated, read-only, resource-limited, one-shot `pg_restore` tool container using the original archive as a seekable read-only file.
- Fully consume stdout/stderr, save each to a file, and record/check the actual exit code.
- Fail closed on nonzero exit, error stderr, missing required table-data entries, changed size or changed SHA-256.
- Compare hash/size before and after listing.

Backup creation, ACL setup, `pg_dump`, and existing report generation were not changed. No automatic database restore, migration or deployment was added. The fixed section was executed separately against the existing archive using a helper that excludes and never executes `pg_dump` or backup creation; it passed with exit 0 and unchanged hash. Both requested parser versions passed; actual runtime testing used PowerShell 7, not a claim of PowerShell 5 runtime compatibility.

New task-only QA helpers: `verify-existing-backup.ps1`, `reproduce-list-pipe.ps1`, `test-verification-section.ps1`, under `ops/multiplayer-release-20261011/`. They are verification artifacts, not production runtime changes.

## Production remained unchanged by this task

The final repaired safety precheck passed all 85 checks. All seven original container IDs/images/start times and restart counts remained unchanged; six healthchecked services were healthy and cloudflared remained running without a Docker healthcheck. All restart counts were zero. PostgreSQL retained its original named volume; Redis retained its original data volume. Actual revision remained `f1a4c8d20501` and production had no Chess/Reader tables.

Complete sanitized final precheck:

`C:/Users/anadh/Development/indian-ott-tracker/tmp/safe-production-precheck-backup-verified-20261011.txt`

The old 46,785-movie baseline was from 20:45:29 SGT. The existing archive was created at 23:34:19 SGT. Exactly 90 current movies have creation times in that interval, explaining the expected-count mismatch without alleging data loss or altering the backup. All other requested counts match exactly.

Verification is finished. **STOP: no migration or deployment is authorized in this verification turn.** Candidate test/release-scope issues from earlier work are not claimed resolved by this backup check.
