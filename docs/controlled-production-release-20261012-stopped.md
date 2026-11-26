# Controlled production release — stopped and API rolled back

2026-10-12. Release stopped at the API environment-fingerprint gate. The scoped API rollback completed successfully. Frontend deployment was never attempted. No production migration was executed.

## PowerShell repair and evidence

Exact Compose JSON: `ops/reconciled-release-20261012/evidence/compose-json-before-ps5-repair.json`.
PowerShell 5.1.26100.9444 parsed it as an outer collection of one `System.Object[]`; its unchanged duplicate predicate falsely matched that array. PowerShell 7.6.5 parsed four individual project objects. Only one was the OTT project.

The production precheck changed only as follows:

```diff
+# PS5 ConvertFrom-Json emits JSON arrays as a single array object. Flatten
+# collection results only; reject scalars/null instead of inventing identities.
+function Normalize-JsonCollection {
+    param([Parameter(ValueFromPipeline = $true)]$Value)
+    process {
+        if ($null -eq $Value) { throw 'Safety check failed: Null JSON collection item' }
+        if ($Value -is [System.Array]) {
+            foreach ($item in $Value) { Normalize-JsonCollection -Value $item }
+        }
+        elseif ($Value -is [System.Management.Automation.PSCustomObject]) { $Value }
+        else { throw 'Safety check failed: Unexpected JSON collection item type' }
+    }
+}
```

Five collection parsing expressions gained `| Normalize-JsonCollection` immediately after `ConvertFrom-Json`: Compose projects, running-container inspect, network inspect, PostgreSQL volume inspect, and final-container inspect. No predicates, counts, pinned identities, endpoint checks, migration behavior, or lifecycle behavior changed. These are all the same PS5 array-shape repair, not application changes.

`test-json-normalization.ps1` extracts only this function through the PowerShell parser AST; it does not execute the production script. Eleven fixtures passed under both engines: object, one-element array, two distinct OTT projects, nested one, nested multiple, empty, malformed, null, scalar, unexpected object, and duplicate same-name project. Invalid/empty identity results fail closed. Both engines parsed the repaired precheck successfully and ran its complete 91 checks successfully.

Full logs:

- `ops/reconciled-release-20261012/evidence/precheck-ps5-after-repair.log`
- `ops/reconciled-release-20261012/evidence/precheck-ps7-after-repair.log`

## Backup reconfirmation

No additional backup was created for this repair. The already verified current c12 archive remains acceptable: no recorded count changed between its snapshot and predeployment revalidation.

Path: `C:\Users\anadh\Development\indian-ott-tracker\ops\reconciled-release-20261012\backups\20261012T025143Z\ott_tracker-current-c12.dump`

Size: 151811067 bytes.
SHA256: `65d4dd0fb053fd29e7db19425773728d86cf16e9009b8fe00e6889c3c1cafc9d`.
Archive listing exit 0; full disposable PostgreSQL 16 restore exit 0; restored revision `c12a2026merge`; all six restored counts equal snapshot counts. Reader nine tables and Chess two tables preserved. Verification details remain in the backup directory's `verified-backup.json`.

## Attempt, gate failure, and rollback

Approved image IDs were re-inspected. API command was `python release_start.py`. Compose config comparison confirmed only API/frontend changed, with no build or pull and preserved environment/mount/network/health policy definitions.

API deployment used:

```powershell
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker -f docker-compose.yml -f ops/reconciled-release-20261012/release.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 api
```

Compose completed with exit 0 and API healthy. An earlier probe while Compose was still waiting saw `starting`; the formal post-completion gate then failed independently on environment fingerprint drift:

- Before: `bc53292e233dce6bc4949e55a9a6109d3f9df42f0e2507b1789646c91bcf4823`
- Candidate runtime: `f98948efe4de3481d0376d5c44db54fe26e567ecddb94a739bb3f37beb378d1e`

Fingerprint hashes the ordered `Config.Env` array. Image-default environment keys/values and order compare equal between old and approved API images. Whether runtime drift represents only ordering or actual configuration differences is **not established**; no guard was weakened, normalized, or bypassed. A separate investigation/authorization is needed before another deployment attempt. No unexpected environment values were printed.

Reviewed API-only rollback used:

```powershell
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker -f docker-compose.yml -f ops/reconciled-release-20261012/rollback.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 api
```

Rollback exit 0. API image restored to `sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5`; command is uvicorn only, with no Alembic. New rollback API container ID: `0834b0fb6f8ceb652902c9ce5e61d04b891e0c22cabe373bf118bae6ab4607d9`. Its health is healthy, restart count 0, `/health` HTTP 200.

Frontend still uses `sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1`, original container unchanged. PostgreSQL, Redis, worker, beat, cloudflared identities/images unchanged. Schema hash remains `2bbc746660290aaca1a8040b842a0f7f72e81398cbc3ccc551bc0414bdd4d420`. Read-only rollback evidence: `ops/reconciled-release-20261012/live-evidence/rollback.json`.

## Requested status report

```text
PS5_JSON_BUG_CONFIRMED: YES
PS5_JSON_REPAIR_SCOPE: JSON collection flattening only; helper plus five collection call sites
PS5_ARRAY_NORMALIZATION: PASS
PS7_ARRAY_NORMALIZATION: PASS
REAL_DUPLICATE_DETECTION_PRESERVED: YES
FAIL_CLOSED_BEHAVIOR_PRESERVED: YES
PRECHECK_AFTER_REPAIR: PASS (91 checks in each engine, before deployment)
COMPOSE_PROJECT_COUNT: 1 OTT production project (4 total, other projects unrelated)
COMPETING_DEPLOYMENT_DETECTED: NO at predeployment inventory
CURRENT_C12_BACKUP_STILL_ACCEPTABLE: YES
CURRENT_C12_BACKUP_PATH: C:\Users\anadh\Development\indian-ott-tracker\ops\reconciled-release-20261012\backups\20261012T025143Z\ott_tracker-current-c12.dump
CURRENT_C12_BACKUP_SHA256: 65d4dd0fb053fd29e7db19425773728d86cf16e9009b8fe00e6889c3c1cafc9d
BACKUP_REVISION: c12a2026merge
API_IMAGE_DEPLOYED: approved 6cd54116... attempted, then rolled back; current 491ff466...
FRONTEND_IMAGE_DEPLOYED: NO; current 91595a946...
PRODUCTION_MIGRATION_EXECUTED: NO
PRODUCTION_REVISION_AFTER_RELEASE: c12a2026merge
SCHEMA_MUTATED_BY_RELEASE: NO
API_DEPLOYMENT_GATE: FAIL — environment fingerprint mismatch
FRONTEND_DEPLOYMENT_GATE: NOT RUN
TOTAL_GAMES: 24 verified candidate; final live catalogue validation NOT RUN
ODIYAN_LIVE: NOT REVALIDATED after rollback
READER_LIVE: NOT REVALIDATED after rollback
FIVE_LINES_LIVE: NOT VALIDATED in this stopped release
CHESS_LIVE: NOT DEPLOYED by this release
ROOM_LINKS_LIVE: NOT VALIDATED in this stopped release
VOICE_SIGNALING_LIVE: NOT VALIDATED in this stopped release
POSTGRES_RECREATED: NO
REDIS_RECREATED: NO
WORKER_RECREATED: NO
BEAT_RECREATED: NO
CLOUDFLARED_RECREATED: NO
WORKER_IMAGE_AFTER: sha256:ff7b605966ce4f1797eab38b0306ab6d1026ec9bdc6794bfe8819ea4424432fd
OBSERVATION_DURATION: required 10-minute release observation NOT STARTED; release stopped
HTTP_5XX_DURING_OBSERVATION: NOT ASSESSED — observation not run
UNEXPECTED_RESTARTS: 0 across seven services at rollback verification
RELEASE_ERRORS: environment safety gate failure
FINAL_MOVIES: 47068
FINAL_USERS: 10
FINAL_GAME_SCORES: 9
FINAL_MULTIPLAYER_MATCHES: 21
FINAL_SUPPORT_CONTRIBUTIONS: 5
FINAL_MOVIE_REQUESTS: 34
ROLLBACK_REQUIRED: YES (API only)
ROLLBACK_EXECUTED: YES (API only; healthy)
PRODUCTION_RELEASE_RESULT: FAIL — safely stopped and rolled back
```

No scores, notifications, test accounts, movie requests, or other production gameplay mutations were submitted. Android/iPhone/Safari and physical audio verification remain outstanding. Disposable backup-restore resources remain isolated with no production network or volume; the verified backup is preserved.
