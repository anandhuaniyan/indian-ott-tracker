# Multiplayer + Chess candidate verification — 12 October 2026

## Verdict

The exact candidate images passed the scoped verification below. **Do not deploy yet:** the cross-session production identity gate failed. API, PostgreSQL, Redis and worker containers were recreated between the initial and final snapshots, at approximately 2026-10-11 16:11 UTC. The cause/authorization has not been established. The final precheck passes for the current topology, but that does not establish unchanged production throughout this task. No deployment, production migration, production restart or production data mutation was issued by this candidate-verification work.

Current seven services are running; six are healthy, Cloudflare has no healthcheck. All current restart counters are zero, which does **not** exclude container recreation. Original database/Redis volumes, network, API/frontend image IDs and revision remain intact. Production movie count grew from 46875 to 46876; other checked counts remained 10 users, 9 scores, 21 multiplayer matches, 5 contributions and 34 requests. Ordinary ingestion growth is not a release mutation.

Initial evidence: `tmp/candidate-production-precheck-start-20261011.txt` (85 checks). Final evidence: `tmp/candidate-production-precheck-final-20261012.txt` (84 checks). The one-check difference is conditional: the recreated worker now has canonical Compose provenance instead of requiring the historical-directory junction check. No guard was removed in this continuation.

## Required status report

```text
CANDIDATE_RECONCILED: YES
DIRTY_TREE_BLINDLY_PACKAGED: NO
TOTAL_GAMES_IN_CANDIDATE: 24
ALL_EXISTING_23_PRESERVED: YES
API_CANDIDATE_IMAGE_ID: sha256:0aa856eb5d417062b976ee4df2ded9ab8685682821673a8236df18899cc2b732
API_CANDIDATE_DIGEST: otttracker-multiplayer-chess-api@sha256:0aa856eb5d417062b976ee4df2ded9ab8685682821673a8236df18899cc2b732
API_SOURCE_MANIFEST_HASH: 4bd609bad8bb9d17d5c8a9e0d127e074435935c1ca0bbb2f5e660d86185958f4
FRONTEND_CANDIDATE_IMAGE_ID: sha256:bdaf538ee18adb64c7abdc6651ac75665f91a46d04dd6b440ef188cfe5aaf655
FRONTEND_CANDIDATE_DIGEST: otttracker-multiplayer-chess-frontend@sha256:bdaf538ee18adb64c7abdc6651ac75665f91a46d04dd6b440ef188cfe5aaf655
FRONTEND_SOURCE_MANIFEST_HASH: aa100e7f57b31bd985e93d5156c7cd94d765767645650cfdd0a41408259748bb
CHESS_DEPENDENCY_PRESENT: YES (chess==1.11.2; only dependency difference)
BACKEND_FULL_SUITE: PASS — mixed working tree 676; scoped candidate contract 651
FRONTEND_FULL_SUITE: PASS — mixed working tree 956/73 files; scoped baseline/release contract 603/51 files
FOCUSED_RELEASE_TESTS: PASS — backend 118; frontend 54/8 files; real PostgreSQL concurrency 4 checks
PRODUCTION_BUILD: PASS — scoped frontend build and both exact Docker candidates
DISPOSABLE_MIGRATION_TEST: PASS
MIGRATION_START_REVISION: f1a4c8d20501
MIGRATION_TARGET_REVISION: c11a2026chess
READER_MIGRATION_APPLIED: NO
GENERIC_UPGRADE_HEAD_IN_RELEASE: NO
API_CANDIDATE_STARTUP: PASS
FRONTEND_CANDIDATE_STARTUP: PASS
FIVE_LINES_SMOKE: PASS
CHESS_SMOKE: PASS
ROOM_LINK_SMOKE: PASS
VOICE_SIGNALING_SMOKE: PASS (synthetic desktop media; not physical audio)
UNRELATED_RUNTIME_FILES_INCLUDED: 0
PRODUCTION_PRECHECK_AFTER: PASS (84/84 current topology); cross-session identity gate FAIL
PRODUCTION_MODIFIED: NO by this work; external container recreation observed, cause unverified
PRODUCTION_REVISION_AFTER: f1a4c8d20501
DATABASE_BACKUP_ALREADY_VERIFIED: YES
CANDIDATE_TEST_RECONCILIATION_COMPLETE: YES for documented scope
CANDIDATE_SAFE_TO_DEPLOY: NO pending explanation/revalidation of production recreation
```

## Exact scope and provenance

Candidate tags are `otttracker-multiplayer-chess-api:candidate-20261012` and `otttracker-multiplayer-chess-frontend:candidate-20261012`. Local Docker RepoDigests are recorded above; no remote registry push was performed.

API retains the exact deployed base and changes only these twelve source/config files:

- `app/core/games/chess_game.py`, `app/core/games/__init__.py`, `app/core/multiplayer.py`, `app/core/room_voice.py`
- `app/api/v1/games_multiplayer.py`, `app/api/v1/games.py`
- `app/models/chess.py`, `app/models/__init__.py`, `app/services/chess_results.py`
- `app/config/settings.py`, `requirements.txt`, `alembic/versions/c11a2026chess_chess_ratings.py`

Settings, model imports and dependencies were surgically reconciled with production. Production `app/main.py` is preserved. Reader migration c10 and merge c12 are absent. Installed-package comparison adds only chess 1.11.2; GPL license text and package source remain in the image. Intended hosting is infrastructure controlled by the user.

Exact API command:

```sh
alembic upgrade c11a2026chess && uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*
```

The saved frontend source baseline was older than actual deployed Block Key/movie upgrades. Neither that whole older build nor the dirty current app was shipped. The final frontend preserves the deployed compiled module graph and all 89 original static assets byte-for-byte, retaining them for already-open pages. Fresh module references use a new graph. Only reviewed Games, FiveLines, RoomGame, Chess, ChessArt, RoomJoin, roomLinks and shared games modules are replaced; existing game engines/artwork and nonrelease modules retain production code with reference rebinding only. The production entry receives only Chess/join routes and narrow invite-return expressions. Three reviewed CSS additions are included. This compiled reconciliation is unusual and must remain part of the release provenance rather than being replaced with a whole dirty-tree build.

The only nginx change is `microphone=()` to `microphone=(self)` in Permissions-Policy, required for opt-in voice. All other production nginx/security/SEO configuration is preserved. No TURN or Cloudflare change was made.

Exact manifests live under `ops/multiplayer-release-20261011/`:

- `api-runtime-manifest.json`: 254 runtime source/config paths, hashes, classifications and inclusion reasons.
- `frontend-runtime-manifest.json`: 131 static paths, hashes, classifications and graph reconciliation evidence.
- `frontend-release-input-manifest.json`: reviewed equivalent source inputs, actual production compiled baseline, nginx and QA-only build provenance. App/Auth entries express source intent; the finalizer patches the deployed entry, not the whole intermediate app. QA build helpers are not shipped.
- `candidate-image-verification.json`: independently inspected image hashes, dependency diff, license and startup command.
- `candidate-test-contract.json`, `candidate-focused-test-contract.json`, `frontend-test-contract.json`: test partitions and reconciliation reasons.

Unrelated Reader, Pinterest, local SEO experiments, later single-game upgrades, test files, scripts, screenshots, SQLite fixtures and backups are not newly copied into either runtime. Existing production SEO/art/assets are retained, not classified as unrelated new release work.

Registry: farm-build, bubble-shooter, fruit-merge, color-sort, pixel-art, block-key, snake, neon-lane, tower-drop, orbit-escape, color-rush, meteor-defender, bridge-runner, memory-blitz, gravity-flip, number-merge-rush, laser-maze, movie-rush, cine-guess, property-empire, five-lines, color-clash, reverse-chaos; Chess is added as entry 24. CineGuess is the previously unexpected extra entry and remains. Original routes and catalogue metadata are preserved by the scope reconciliation and route smoke.

## Actual validation and limitations

Full mixed-tree backend: 676 passed, 33 warnings; frontend: 956 passed, 73 files. Candidate backend: 651 passed, 32 warnings. Three unrelated Reader modules are excluded only from the candidate contract and remain covered in the mixed-tree suite. The migration graph assertion is changed to the actual scoped c11-only graph, not skipped. Candidate frontend source-baseline/release suite: 603 passed, 51 files. These source tests complement, but are not a substitute for, exact compiled-image browser checks. All successful final runs had zero failures; earlier permission, selector, fixture networking and missing test-config attempts are retained in logs, not presented as application failures.

Disposable migration restored the already-verified exact backup, started at f1, applied only c11 through the exact candidate startup and retained all original checked counts. Only chess_ratings and chess_results were added. Reader tables were absent. Native restore exit code was zero. No new production backup was taken.

Real PostgreSQL checks exercised eight concurrent same-match finalizations (one award), draw delta zero, AI without rating rows, actual transaction row locking and two concurrent matches sharing a player without lost updates.

Exact-image Edge browser evidence: `tmp/candidate-browser-20261012/results.json`, 50 passing checks, two isolated clients, contexts/browser closed in `cleanup.json`. All original 23 routes load, Games has 24 entries, representative public routes load, and no missing-chunk/page exceptions or HTTP 5xx were observed. Five Lines legal direct play synchronizes, private hands stay private, mobile hand fits at 320/390/430 and ordinary Confirm Move is absent. Human Chess legal moves synchronize and reload reconnects to the same FEN. Initial rating 1000, loss -5, win +10 and no duplicate reload award pass. No Timer, 10/30/60-minute AI sessions make legal replies and remain unrated; 5-minute human mode passes. Exact clock arithmetic, authorization, invalid actions and login-return branches have focused regression coverage; signed-out login-return and invalid-action rejection were not separately driven in this exact-image browser run.

Two browser clients established real RTCPeerConnections with synthetic microphone input. Opt-in, mic/incoming mute controls and leave cleanup pass. This does not certify real microphones, audio output, cellular NAT traversal, TURN availability, background behavior or Safari.

All console errors were retained. There were 41 candidate Google Fonts CSP violations; the same message was reproduced with the untouched production entry/assets under the unchanged production CSP. Unexpected errors and HTTP 5xx were zero. This pre-existing external-font/CSP mismatch is not hidden or fixed in this scoped release. Baseline guest auth also produced its expected unauthorized response.

Candidate service checks were running/zero-restart before cleanup. Only four task-labeled QA containers, the disposable cloned-data volume and two QA-only networks were removed. Their fixture data is not recoverable after removal; original backup, logs, screenshots and candidate images are retained. Production resources were not cleanup targets.

## Production identity blocker

Old → final container IDs (full values in precheck logs):

- API: 3f4600479ede… → 9dbd17352651…
- PostgreSQL: b354b8449e76… → 7b21397a9f6a…
- Redis: be1376c70809… → 5fc03c5c47cc…
- Worker: ff580650876d… → 06643196f6c7…

Frontend, beat and Cloudflare IDs are unchanged. Image IDs, original PostgreSQL volume and network remain unchanged. Do not infer that restartCount=0 means those four were never restarted/recreated. Establish who/what performed this action, reconcile its configuration against the approved baseline and reauthorize/recheck readiness before production backup/migration/deployment.

## Physical-phone checklist — outstanding

Using identified QA accounts only, on physical Android Chrome and iPhone Safari: verify portrait/landscape 320-class narrow layouts; Five Lines two-row hand and touch direct play; copied code/link and WhatsApp draft without sending; signed-out invite login-return; Chess all five clock choices, legal moves, reconnect, resign, AI unrated and human rating idempotence; mic permission acceptance/denial, real two-way voice, separate mic/incoming mutes, leaving and browser background/foreground. Repeat voice over Wi-Fi and cellular/different networks. Do not create production rating test records or send notifications without separate authorization. Physical Android/iPhone/Safari/audio sign-off remains unverified.

## Screenshots and evidence

Mobile screenshots: `tmp/candidate-browser-20261012/five-lines-320.png`, `five-lines-390.png`, `five-lines-430.png`, `chess-320x844.png`, `chess-390x844.png`, `chess-430x844.png`; landscape `chess-740x360.png`; desktop `chess-1440x900.png`.

Final suite logs: `tmp/candidate-local-backend-rerun-20261012.txt`, `tmp/candidate-local-frontend-full-20261011.txt`, `tmp/candidate-api-tests-20261012.txt`, `tmp/candidate-frontend-tests-20261012.txt`, `tmp/candidate-backend-focused-20261012.txt`, `tmp/candidate-frontend-focused-20261012.txt`, `tmp/candidate-rating-qa-20261012.txt`.

This continuation changed only QA verification/provenance helpers and this report. No new feature implementation or production deployment occurred. The UI review skills guided mobile hand/control checks without redesigning the preserved graphics.
