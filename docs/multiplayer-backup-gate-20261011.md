# Authorized release — backup gate stopped

11 October 2026, Asia/Singapore. No migration or deployment occurred.

`pg_dump` completed with exit code 0 and retained an archive outside the container. The backup helper's extra verification step failed at line 48 while streaming that archive to `docker exec -i ... pg_restore --list`: `The pipe has been ended`. The archive-list success code and required table-data entries were not certified, so this attempt is **not marked as a verified backup**. An early consumer close while listing only archive metadata is a possible transport explanation, not a proven diagnosis of archive corruption or PostgreSQL failure.

The user's backup-failure STOP condition was honored. No automatic retry, restore, migration, replacement, restart or destructive cleanup was performed.

```text
DATABASE_BACKUP: FAIL — verification incomplete, dump itself exited 0
BACKUP_PATH: C:/Users/anadh/Development/indian-ott-tracker/ops/multiplayer-release-20261011/backups/20261011-233419/ott_tracker-before-chess.dump
BACKUP_SIZE: 151466495 bytes
BACKUP_CREATED_SGT: 2026-10-11 23:34:19 +08:00
BACKUP_SHA256: 96b9610dcc93086c92d2b76123eada27f51d9c9d0795efc48641a33f244ad8e4
BACKUP_ACCESS: current Windows account and SYSTEM only
PRECHECK_AFTER_VERIFIED_BACKUP: NOT RUN — backup gate did not pass
REVISION_BEFORE: f1a4c8d20501
REVISION_AFTER: f1a4c8d20501 — re-read from production after stop
MIGRATIONS_APPLIED: NONE
GENERIC_UPGRADE_HEAD_USED: NO
READER_MIGRATION_APPLIED: NO
API_RECREATED: NO
FRONTEND_RECREATED: NO
POSTGRES_RESTARTED: NO
REDIS_RESTARTED: NO
WORKER_RESTARTED: NO
BEAT_RESTARTED: NO
CLOUDFLARED_RESTARTED: NO
PRODUCTION_DEPLOYMENT_COMPLETE: NO
READY_FOR_USER_PHONE_TESTING: NO — new release not deployed
```

Read-only checks after the stop confirmed API/frontend/PostgreSQL/Redis still have their original container IDs, are running and have zero restarts. No production data was written by the backup or verification; normal application activity is independent. Candidate builds, candidate test reconciliation, live QA and the ten-minute post-deployment observation were not reached. Earlier candidate-test acceptance issues are not claimed resolved.

Files added by this attempt: `ops/multiplayer-release-20261011/backup-database.ps1`, the protected retained archive, and this report. Existing source, production configuration, volumes and services were unchanged. Keep the archive protected: it contains private production data and is not a shareable release asset.
