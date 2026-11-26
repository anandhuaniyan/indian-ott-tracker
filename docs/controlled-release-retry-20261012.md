# Controlled release retry — partial API release, frontend rolled back

**Result: FAIL / incomplete.** The exact approved API is deployed and healthy. Its new semantic environment gate passed. The frontend was attempted but its exact nginx-file comparison failed, so only the frontend was rolled back to the original image. No migrations, builds, pulls, database restores, or protected-service recreations occurred.

## Identity reconciliation and prechecks

The current rollback API identity, uvicorn-only command, healthy state, zero restarts, original endpoints, schema hash and c12 revision were independently verified before editing. Rollback evidence and the new environment baseline both identified that container.

Exact functional precheck change:

```diff
- API expected container ID: 69d9bdd279ea1358a1d6b936586f1ea007ed354ce7ca5d2baf15b1fed0f19a7f
+ API expected container ID: 0834b0fb6f8ceb652902c9ce5e61d04b891e0c22cabe373bf118bae6ab4607d9
```

Only that ID literal changed in `precheck-c12.ps1`. Image, predicates and all other identity/network/volume/environment/revision guards remained unchanged. Six fixture cases executed the actual identity/duplicate predicates under PS5 and PS7: exact API identity accepted; wrong API ID/image, wrong PostgreSQL/Redis ID, and duplicate project rejected. Both complete production prechecks passed all 91 checks.

Evidence: `evidence/precheck-ps5-retry.log`, `evidence/precheck-ps7-retry.log`, and `test-identity-pin.ps1` under `ops/reconciled-release-20261012`.

## Backup and release gates before retry

Existing backup size 151811067 and SHA256 `65d4dd0fb053fd29e7db19425773728d86cf16e9009b8fe00e6889c3c1cafc9d` were rechecked. Listing and PostgreSQL 16 full disposable restore evidence still show exits 0, revision c12, nine Reader/two Chess tables, and matching snapshot counts. Movies increased from 47068 to 47171; the other five counts remained unchanged. No new backup was created.

The 76-entry environment baseline semantic hash remained `e03ad8ae8aac760a7b93df8dfa97b135b73dbd45413511c9eb32ab36657d93ad`. No malformed or duplicate entries. No competing Docker deployment command was observed before retry. Exact images and scoped Compose plan were revalidated. API startup is `python release_start.py`; actual deployed startup-file SHA256 equals the reviewed file, `97b51fe7187c471bed6c278bfa01f50b66ef01eee9a3269b9f4c2a45313cdead`. It performs a read-only c12 revision check and execs uvicorn, without migration.

## API deployed and accepted

Image: `sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d`.
Container: `9ee1fc6f26229e8e90aa930cf8e30d1c9c2725d3e1118218cdee7e8ec8483198`.

Actual sanitized candidate environment was persisted before assertions. Count 76, same key set/value hashes/byte lengths, no duplicates/malformed entries, semantic hash identical. Actual ordered hash `7cd4368a74daaa700a88d15920643b4a72ac32f1309d68d1aa00167bb59de8af` differs from the new baseline's ordered hash; validated semantic equality accepted this diagnostic-only order difference. This does not reclassify the historical failed attempt.

API gate passed: exact image/command, healthy, zero restarts, unchanged schema/revision, original PostgreSQL/Redis health/connectivity, Reader/search/Odiyan/Games endpoint HTTP 200, protected-service identities preserved. Evidence: `live-evidence/api.json` and uniquely named `api-environment-*.json` records.

## Frontend gate failure and scoped rollback

The approved frontend `sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01` became healthy and passed `nginx -t`. Its exact config assertion nevertheless failed: runtime output contained CRLF while the gate converted only the expected file to LF. The source expected file itself contains CRLF, with raw SHA256 `1563f98837e4c5f0e38a8eea8b8f60b4ecf9c0b9be3c0dfdf179dcefe90b39b2`; LF-only hash is `aff7419fb1544d16a0fab726838e8403550c65cee8154456e9dacfbd809671bb`.

No automatic gate repair or bypass was applied. The authorized frontend-only rollback completed with exit 0. Current frontend image is `sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1`, container `76e4c720fe30f37a947c5ab6f63a612b0764bcf0a52c0be25ecfe4ca56a97524`. It is healthy, zero restarts, and nginx syntax passes. API remained deployed because no API incompatibility was established.

Future repair of the exact config comparator requires separate authorization; all nginx directives/security configuration must remain checked rather than skipping the assertion.

## Actual bounded live checks

Read-only public HTTP 200: homepage, Search, Deep Search URL, Odiyan movie URL, calendar, Request Movie, Donations, Games, Chess URL, Reader, Reader API, Games API. These HTTP checks do not establish interactive UI behavior; a SPA fallback returning 200 does not prove the Chess frontend is installed.

API Games catalogue contains 24 unique keys: all original 23 plus Chess. Public Chess leaderboard returns 200. Signed-out Chess profile, room resolver, and room voice configuration return expected 401. Public WebSocket upgrade without authentication returns expected 403. No rooms, ratings, scores, fake movie requests, notifications, or QA accounts were created by these checks.

Frontend interactive Chess/Five Lines/cards/invite/login-return and authorized member voice signaling are **not signed off** for this partial release. The restored frontend reports `microphone=()`, so voice microphone opt-in is not fully available. Physical Android/iPhone/Safari/audio remain unverified.

## Observation — failed before ten minutes

Read-only observation began 2026-10-12 14:07:00.655 UTC and stopped at 14:09:42.439 UTC: **161.784 seconds (2m41.784s)**, six samples. It did not meet the required ten minutes.

All sampled identities/health/restart counts were stable, revision remained c12, Redis PONG and API health HTTP 200. No HTTP 5xx were recorded. One API error was retained:

`2026-10-12T14:09:14.550961583Z ERROR:root:Meta OAuth Error: No linked Instagram Business account found`

Read-only classification located this error in the Instagram callback's provider-account check, before its token update/commit. That external request returned 307 to the OAuth failure page, not 5xx. No evidence links it to Chess, but it was not suppressed or converted into a clean observation pass. OAuth query parameters were redacted from diagnostic output. No OAuth configuration repair was attempted.

Evidence: `live-evidence/retry-observation.json`, `retry-observation-failure.json`, and public/API smoke JSON records. The monitor has exited; no observation process remains active.

## Requested final status

```text
API_IDENTITY_BASELINE_RECONCILED: YES
OLD_EXPECTED_API_ID: 69d9bdd279ea1358a1d6b936586f1ea007ed354ce7ca5d2baf15b1fed0f19a7f
NEW_EXPECTED_API_ID: 0834b0fb6f8ceb652902c9ce5e61d04b891e0c22cabe373bf118bae6ab4607d9
IDENTITY_GUARD_WEAKENED: NO
API_IDENTITY_GUARD_PRESERVED: YES
PRECHECK_PS5: PASS (91)
PRECHECK_PS7: PASS (91)
PRECHECK_AFTER_IDENTITY_RECONCILIATION: PASS
CURRENT_C12_BACKUP_STILL_ACCEPTABLE: YES at predeployment gate
ENV_BASELINE_ENTRY_COUNT: 76
ENV_BASELINE_SEMANTIC_HASH: e03ad8ae8aac760a7b93df8dfa97b135b73dbd45413511c9eb32ab36657d93ad
API_IMAGE_DEPLOYED: sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d
ACTUAL_CANDIDATE_ENV_ENTRY_COUNT: 76
ACTUAL_CANDIDATE_ENV_SEMANTIC_HASH: e03ad8ae8aac760a7b93df8dfa97b135b73dbd45413511c9eb32ab36657d93ad
ACTUAL_CANDIDATE_ENV_SEMANTIC_MATCH: YES
ACTUAL_CANDIDATE_ENV_ORDER_MATCH: NO (diagnostic)
API_DEPLOYMENT_GATE: PASS
FRONTEND_IMAGE_DEPLOYED: candidate attempted, rolled back; current sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1
FRONTEND_DEPLOYMENT_GATE: FAIL — exact nginx comparison
PRODUCTION_MIGRATION_EXECUTED: NO
PRODUCTION_REVISION_AFTER_RELEASE: c12a2026merge
SCHEMA_MUTATED_BY_RELEASE: NO
TOTAL_GAMES: 24 in live API catalogue
ALL_EXISTING_23_PRESERVED: YES in live API catalogue
ODIYAN_LIVE: API/route HTTP PASS; interactive UI not signed off
READER_LIVE: API/route HTTP PASS; interactive UI not signed off
FIVE_LINES_LIVE: API entry present; frontend upgrade not completed
CHESS_LIVE: API/leaderboard present; frontend upgrade not completed
ROOM_LINKS_LIVE: resolver auth boundary PASS; interactive link/login return unverified
VOICE_SIGNALING_LIVE: PARTIAL — auth/transport checks only; microphone blocked by restored frontend policy
POSTGRES_RECREATED: NO
REDIS_RECREATED: NO
WORKER_RECREATED: NO
BEAT_RECREATED: NO
CLOUDFLARED_RECREATED: NO
WORKER_IMAGE_AFTER: sha256:ff7b605966ce4f1797eab38b0306ab6d1026ec9bdc6794bfe8819ea4424432fd
OBSERVATION_DURATION: 161.784 seconds; INCOMPLETE
HTTP_5XX_DURING_OBSERVATION: 0 recorded
UNEXPECTED_RESTARTS: 0
RELEASE_ERRORS: frontend gate failure; observation retained one Meta OAuth account error
FINAL_MOVIES: 47171
FINAL_USERS: 10
FINAL_GAME_SCORES: 9
FINAL_MULTIPLAYER_MATCHES: 21
FINAL_SUPPORT_CONTRIBUTIONS: 5
FINAL_MOVIE_REQUESTS: 34
ROLLBACK_REQUIRED: YES (frontend only)
ROLLBACK_EXECUTED: YES (frontend only)
NEW_POST_RELEASE_BASELINE_RECORDED: YES — explicitly partial post-attempt state, not completed-release sign-off
PRODUCTION_RELEASE_RESULT: FAIL — partial API deployment; frontend rolled back; observation incomplete
```

Final read-only state/baseline: `live-evidence/retry-post-attempt-baseline.json`. The original five protected service IDs/images remain unchanged and all seven services have zero restarts; six healthy, cloudflared running without a healthcheck.

## Rollback commands preserved

The current API can be reverted to `491ff466...` using the already-reviewed API-only rollback if subsequently authorized/required by release-related failure:

```powershell
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker -f docker-compose.yml -f ops/reconciled-release-20261012/rollback.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 api
```

Frontend rollback actually executed with the same command ending in `frontend`. Neither command starts another stack, builds/pulls, runs migrations, or restores the database. No further command will be executed without the required authorization.
