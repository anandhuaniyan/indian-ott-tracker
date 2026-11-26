# Multiplayer + Chess deployment — stopped at pre-deploy gate

11 October 2026, Asia/Singapore. **No deployment, migration, production backup or production gameplay mutation was performed.** The user authorized deployment but required stopping on a new candidate test failure. That gate stopped this attempt before any production replacement.

## Exact blocker

The historical 674-pass backend run used the mixed local working tree, which contains unreleased Reader's Corner. Production has neither Reader source in its API payload nor Reader tables. A release-only API source candidate was assembled from the actual deployed API, with a hash-checked 12-file overlay and 485 baseline files preserved. Reader source and migration were excluded deliberately, as required.

Running the complete guarded backend suite with imports explicitly bound to that candidate failed collection:

```text
ERROR tests/test_reader_cinematic_schema.py — app.api.v1.readers_corner missing
ERROR tests/test_reader_edge_cases.py — app.models.reader missing
ERROR tests/test_readers_corner.py — app.models.reader missing
3 errors, 5 warnings; exit code 2
```

This is a release-scope/test-contract mismatch, not evidence that production is broken or Chess rules fail. However, it prevents claiming the requested full candidate suite is green. No tests were skipped or suppressed, and Reader was not added to make them pass. Resolve the test contract before promotion: keep the unreleased Reader suite independently tested against its own implementation, and define/run the entire production-supported regression suite against the narrow candidate. This is a change to the requested acceptance scope and requires user direction before resuming.

Evidence: `ops/multiplayer-release-20261011/candidate-backend.log`; import origin is printed at its beginning. The prior 674/951 passing results remain local-tree evidence, **not exact candidate sign-off**. No candidate Docker image was built/promoted; frontend reconciliation and candidate tests remain unfinished.

## Precheck and baseline

```text
CORRECT_PROJECT_DIRECTORY: PASS
GIT_ROOT: C:/Users/anadh/Development/indian-ott-tracker
GIT_SHA: aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1
COMPOSE_PROJECT: indian-ott-tracker
SINGLE_PRODUCTION_STACK: PASS — seven services
ORIGINAL_DATABASE_CONFIRMED: PASS — ott_tracker, original named volume
DATABASE_BACKUP: NOT RUN — stopped before migration preparation
PRODUCTION_REVISION_BEFORE: f1a4c8d20501
TARGET_REVISION: c11a2026chess
MIGRATIONS_APPLIED: NONE
GENERIC_UPGRADE_HEAD_USED: NO
PRODUCTION_REVISION_AFTER: f1a4c8d20501
CHESS_TABLES_CREATED: NO — not attempted
UNRELATED_READER_MIGRATION_APPLIED: NO
```

The original PostgreSQL volume is `indian-ott-tracker_ott_postgres_data`, mounted at `/var/lib/postgresql/data`. Network `indian_ott_network` ID is `6196bfb9e1ecb4c48c3c7145446ed63aba34df74fecb82550a2214a415ac7947`. Redis retains its original `/data` volume `15b98648ea4df261b525740a3fdb3f4341c6f97a40a3dad1697f2241ac7c3416`. Media/private-upload volumes are unchanged. All eight network members were accounted for: the seven OTTTracker services plus existing Discord bot; no conflicting API/frontend/database/Redis aliases were found.

Historical worker/beat Compose labels point to `C:/Users/anadh/indian-ott-tracker/project`, verified to be a junction to the canonical repository. They belong to the same `indian-ott-tracker` project, not a second running OTT stack. No Compose command was invoked to reconcile/recreate them.

The supplied `scripts/safe-production-deploy.ps1` is malformed (PowerShell parser reports a missing `if` condition) and contains a broad `up --build api frontend worker beat`. It was inspected, not executed or silently weakened. Required topology/volume/network/identity safeguards were checked read-only independently. The script was left unchanged; it is not a safe deployment entry point.

Read-only database baseline:

```text
MOVIES_BEFORE: 46785
USERS_BEFORE: 10
EXISTING_GAME_SCORES_BEFORE: 9
MULTIPLAYER_MATCHES_BEFORE: 21
SUPPORT_CONTRIBUTIONS_BEFORE: 5
MOVIE_REQUESTS_BEFORE: 34
READER_TABLES: NONE
CHESS_TABLES: NONE
```

No post-deployment count comparison exists because deployment did not occur. Normal background activity may change counts independently; do not treat the baseline as frozen. Public backend `/api/v1/games` returned 19 arcade entries; this is not the complete frontend catalogue count (the existing four room games are separate). Final live 24-game catalogue verification was not reached.

## Recorded production identities

```text
API container: 3f4600479ede90eac79302200b35a1b41c7bdbda3d6dbd6cabd98b3dcb28a69c
PREVIOUS_API_IMAGE: sha256:d15aad0d72dc1e184d774dcb92dbf02df87b0f0e1e7bd5320fa98be2242d0142
Frontend container: d290e62702e4505de7c9d0929749e3459e5deed4462d322bd517f352a3cbd24e
PREVIOUS_FRONTEND_IMAGE: sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1
PostgreSQL container: b354b8449e76bf33729127b416aa84d19b846d1d585b4871d3104883dc0be440
Redis container: be1376c7080966851786f1552980c442251e2190ed0e44a7b489ef0bd2272750
Worker container: ff580650876dbada6af4eb0c89a539018a957996fdcd85788af58c75f263c3c7
Beat container: a260cf5da975fc4b31428d7795ae8e2c2cfe44bf08be977a06e44d49bf7cf93b
Cloudflared container: 4f7cea3fb0cb32d41a728cae018521df8594380a7c6cbf1ffb80a2664ad6b1ea
```

All six services with Docker healthchecks remained healthy, restart counts 0. Cloudflared remained running with restart count 0 and has no Docker healthcheck. API `/health` returned healthy; Redis returned PONG. Existing API startup still contains generic `upgrade head`, but **was not executed**. The reviewed explicit-target override remains unapplied.

No rollback was necessary. Before any future promotion, create pinned rollback overrides for these exact images with an API **no-migration** startup command; do not blindly execute the previous image's generic-head CMD after Chess migration. Do not downgrade or restore the database merely to roll back additive application changes. No backup path, rollback execution or candidate image ID is claimed here.

## Requested deployment status

```text
BACKEND_FULL_SUITE: BLOCKED — exact source candidate collection failed
FRONTEND_FULL_SUITE: NOT RUN AGAINST A RELEASE CANDIDATE
MULTIPLAYER_SUITE: PRIOR LOCAL PASS; CANDIDATE NOT SIGNED OFF
GAMES_SUITE: PRIOR LOCAL PASS; CANDIDATE NOT SIGNED OFF
PRODUCTION_BUILD: PRIOR LOCAL PASS; RELEASE IMAGE NOT BUILT
API_DEPLOYED: NO
FRONTEND_DEPLOYED: NO
POSTGRES_RESTARTED: NO
REDIS_RESTARTED: NO
WORKER_RESTARTED: NO
BEAT_RESTARTED: NO
CLOUDFLARED_RESTARTED: NO
HOMEPAGE / SEARCH / DEEP_SEARCH / MOVIE_DETAIL / CALENDAR: POST-DEPLOY NOT RUN
AUTH / REQUEST_MOVIE / DONATIONS / GAMES_PAGE: POST-DEPLOY NOT RUN
TOTAL_GAMES: 24 — local release target, not verified live
ALL_EXISTING_23_PRESERVED: YES IN LOCAL REGISTRY; NO PRODUCTION REPLACEMENT
HAND_VISIBLE / TWO_ROW_MOBILE_HAND / NORMAL_MOVE_CONFIRMATION_REMOVED: LIVE UNVERIFIED
SERVER_VALIDATION / HIDDEN_HAND_SECURITY: LIVE UNVERIFIED
ROOM_CODE / COPY_CODE / COPY_LINK / WHATSAPP_LINK: LIVE UNVERIFIED
DIRECT_JOIN / LOGIN_RETURN: LIVE UNVERIFIED
CHESS_ROUTE / HUMAN_VS_HUMAN / VS_AI: NOT DEPLOYED
5_MIN / 10_MIN / 30_MIN / 60_MIN / NO_TIMER: LIVE UNVERIFIED
RATING_INITIAL_1000 / WIN_PLUS_10 / LOSS_MINUS_5 / AI_UNRATED: LIVE UNVERIFIED
DUPLICATE_RATING_AWARD: LIVE NOT TESTED — NO PRODUCTION QA MATCH
PRODUCTION_TURN_CONFIGURED: NO
VOICE_TWO_BROWSER / MIC_MUTE / INCOMING_AUDIO_MUTE: LIVE UNVERIFIED
PHYSICAL_ANDROID_AUDIO: UNVERIFIED
PHYSICAL_IPHONE_AUDIO: UNVERIFIED
MOVIES_AFTER / USERS_AFTER / EXISTING_GAME_SCORES_AFTER: NO POST-DEPLOY SNAPSHOT
UNEXPECTED_DATA_LOSS: NO OBSERVED; NO MUTATIONS BY THIS RELEASE
OBSERVATION_DURATION: NO POST-DEPLOY WINDOW — DEPLOYMENT DID NOT START
API_RESTARTS / FRONTEND_RESTARTS / WORKER_RESTARTS / BEAT_RESTARTS / CLOUDFLARED_RESTARTS: 0
CRITICAL_ERRORS: CANDIDATE TEST COLLECTION BLOCKER; NO NEW PRODUCTION FAILURE OBSERVED
PRODUCTION_DEPLOYMENT_COMPLETE: NO
PRODUCTION_HEALTHY: YES IN READ-ONLY PREFLIGHT
CHESS_LIVE: NO
FIVE_LINES_UPGRADE_LIVE / ROOM_LINKS_LIVE / VOICE_LIVE: NOT DEPLOYED BY THIS RELEASE
PHYSICAL_PHONE_SIGNOFF_STILL_REQUIRED: YES
READY_FOR_USER_PHONE_TESTING: NO — NEW RELEASE NOT DEPLOYED
```

Production voice STUN URLs, TURN URLs and TURN secret environment values were all absent; only booleans were printed. No credentials were invented and no secret was exposed. Restrictive-NAT voice remains uncertified.

## Files created by this attempt

- `ops/multiplayer-release-20261011/prepare-api.cjs`: offline, refuse-overwrite release-only overlay preparation.
- `ops/multiplayer-release-20261011/test-api.py`: guarded complete suite with explicit candidate import origin.
- `ops/multiplayer-release-20261011/api-scope.json`: exact 12 changed-file SHA256 manifest, 485 preserved files.
- `ops/multiplayer-release-20261011/candidate-backend.log`: actual blocker evidence.
- `ops/multiplayer-release-20261011/baseline/`: non-secret deployed application/migration/static source copies; no `.env` or database contents.
- `ops/multiplayer-release-20261011/candidate-api/`: unbuilt release-only source candidate, not promoted.
- This report.

All existing dirty-tree changes, SEO/configuration, production images, services, volumes and data were preserved. Authorized live gameplay QA still needs two identified QA accounts; no real user's account or durable rating was used. Physical checklist remains in [the final local readiness report](multiplayer-final-readiness-20261011.md).
