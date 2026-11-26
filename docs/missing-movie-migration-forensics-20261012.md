# Missing-movie release versus unexpected production migrations — read-only forensics

Evidence collected 2026-10-11T23:24:55.400442+00:00.

The unexpected API deployment was an Antigravity debug-logging rebuild of the shared workspace. It was separate from the later approved worker-only missing-movie pilot. Its default startup ran `alembic upgrade head`, which applied both Reader and Chess branches and the merge. Image 491ff also contains preliminary missing-movie work, but is not the final approved movie release. Recommended strategy: **C**. Preserve the healthy current schema and legitimate data; prepare a clean reconciled release only after review and new authorization. No deployment, migration, restore, restart, candidate execution, PostgreSQL write or Redis write was performed in this forensic task.

## Direct source evidence

Source: `C:\Users\anadh\.gemini\antigravity-ide\conversations\d6ade00a-e444-44a6-bf96-5e81ad3c6190.db`, opened with SQLite `mode=ro&immutable=1`. Its bounded excerpts, protobuf field paths, UTC timestamps and source SHA256 are preserved in `antigravity-deployment-evidence.json`. This identifies an agent tool invocation, not a claim about a human manually issuing the command.

- Step 3538 requested an API rebuild/restart with debug logging at 16:46:18 UTC using `docker compose build api && docker compose up -d api`.
- Step 3540 at 16:46:25 UTC requested `docker compose build api; docker compose up -d api` in the canonical repository.
- Step 3541 completion contains `exporting manifest list sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5`, `Image indian-ott-tracker-api Built`, and `Container indian_ott_api Recreate`, `Recreated`, `Starting`, `Started`. This directly connects the tool command to the actual image/container, independently of similar timestamps.
- BuildKit history corroborates a completed build from 16:46:44.856885206 to 16:49:01.29929621 UTC.

## Timeline and exact migration graph

- Original Odiyan import (local movie 46958; TMDB 1541720) occurred at approximately 16:24:52 UTC / 00:24:52 SGT, before this API rebuild. The separate existing 2018 Odiyan record 10575 was preserved.
- 491ff image creation: 2026-10-11 16:48:32.135389796 UTC / 2026-10-12 00:48:32.135389796 SGT.
- API container creation: 16:49:01.984803063 UTC / 00:49:01.984803063 SGT; start: 16:49:05.981958176 UTC / 00:49:05.981958176 SGT.
- C11 upgrade log: 16:49:06.840727503 UTC / 00:49:06.840727503 SGT.
- C10 upgrade log: 16:49:06.866623601 UTC / 00:49:06.866623601 SGT.
- C12 upgrade log: 16:49:06.943657784 UTC / 00:49:06.943657784 SGT.
- Uvicorn starts at 16:49:08.303197774 UTC.
- Approved movie worker container creation: 17:32:12.442360233 UTC / 01:32:12.442360233 SGT; start 17:32:15.72588037 UTC / 01:32:15.72588037 SGT.

Migration timestamps are the logged starts of upgrades, not separately measured transaction commit times. Current completed structure/revision corroborates completion. PostgreSQL DDL excerpts and retained Docker events did not supply additional timestamps; their absence is not evidence that migration did not occur.

```text
4301165dabd9 -> f1a4c8d20501
                    |-> c10a2026read --|
                    |-> c11a2026chess -|-> c12a2026merge
```

Exact `down_revision`: f1 = `4301165dabd9`; C10 = `f1a4c8d20501`; C11 = `f1a4c8d20501`; C12 = `(c10a2026read, c11a2026chess)`. The only image migration head is C12. `upgrade head` from f1 necessarily applies both branches, then C12; actual logged order is C11, C10, C12. Branch order is not a general guarantee. C12 upgrade/downgrade bodies are no-ops, so the merge itself adds no schema/data operation.

## API 491ff provenance and startup

Full image: `sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5`; tag `indian-ott-tracker-api:latest`. Full API container: `69d9bdd279ea1358a1d6b936586f1ea007ed354ce7ca5d2baf15b1fed0f19a7f`.

Entrypoint is null. Image and actual container Cmd are identical:

```text
sh -c "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*"
```

Compose project `indian-ott-tracker`, working directory `C:\Users\anadh\Development\indian-ott-tracker`, actual config file only `C:\Users\anadh\Development\indian-ott-tracker\docker-compose.yml`, Compose 5.5.1. Root `Dockerfile` supplies the command. No override redirected it to `upgrade c11a2026chess`. Docker history includes `COPY . .` (~811 MB) and frontend-dist copy, plus requirements installation; the build included unrelated pending workspace code. `.git` is excluded and there is no source-revision image label, so an exact clean source commit cannot be assigned. The repository HEAD alone would not identify this image. App source is not bind mounted; the running container has a read-only root filesystem and media/private-upload volume mounts.

Compose image labels can contain the OCI config digest while inspect returns the manifest/image ID. The different digest forms are not proof of a different deployment. Sanitized image metadata/history, actual labels/mounts, copied startup/Dockerfile/Compose files and source hashes are preserved locally; environment secrets were not printed.

## Missing-movie implementation and deployment audit

Approved deployed image: `sha256:ff7b605966ce4f1797eab38b0306ab6d1026ec9bdc6794bfe8819ea4424432fd`, tag `otttracker-worker:reconciliation-pilot-20261012`. Previous exact worker image: `sha256:f85bd65c9201d167176c5d2ee519515b6161104585e75edefa52040129d61f95`. No API container/image was created by that pilot.

Exact release invocation from the repository root: `.venv/Scripts/python.exe ops/odiyan-reconciliation-20261012/pilot/release.py deploy`. Generated command:

```text
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker -f C:\Users\anadh\Development\indian-ott-tracker\docker-compose.yml -f C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\worker.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
```

Helper `pilot/release.py` lines 109–125 verifies protected-service fingerprints, retained exact image, environment equality, idle worker and rendered configuration, then replaces only the worker and checks all protected identities. Its derived Dockerfile copies only seven approved files onto the exact retained worker base. It does not copy the entire app, rebuild API from the dirty workspace, install new dependencies, run migrations, or recreate PostgreSQL/Redis/API/beat/frontend/tunnel. Worker and rollback overrides disable Compose build and reconstruct existing environment in memory. The broad Antigravity API rebuild did use the dirty shared workspace; these are separate mechanisms.

Pilot before/after fingerprints already show API 491ff and revision C12 before the movie rollout. Five pilot imports 46959–46963 were verified at that time with 37 public checks, details, search modes, sitemap eligibility, identity uniqueness and existing-data integrity. Recurring reconciliation remained disabled. Those historical mutation/QA records are evidence only and were not rerun in this task.

## 491ff compared with approved final movie code

All seven files are present, but all whole-file byte hashes differ. This supports `PARTIAL`: preliminary movie implementation picked up by a separate debug rebuild, not the approved final movie release. Full hashes and per-file diffs are in `movie-source-comparison-final.json` and the seven `.diff` artifacts. Classification distinguishes byte equality from semantic equality:

- `app/config/settings.py` — DIFFERENT_FROM_MISSING_MOVIE_FIX: final bounded Pydantic Field validation is absent in 491ff. Voice settings present only in 491ff are UNRELATED_CHANGE from the Chess/voice work.
  - 491ff SHA256 `f2d97c67484a0fd37a0f301f4680b56b14a87e3313de9781c421fadf6e2bf0f7`; approved SHA256 `1ab8be80d89e820cc56f553239267a29e99ec2580a13aea689984d14f2e3096f`.
- `app/services/movie_discovery.py` — DIFFERENT_FROM_MISSING_MOVIE_FIX: 491ff reserves IMDb before enrichment only for catalogue-only imports; approved final code reserves it for every relevant discovery import.
  - 491ff SHA256 `a43d05825c981435479ec4e89250aa359becb569e82be5ec535576e522099ad4`; approved SHA256 `98be9aba76d2d0cbbef7365e83f743034aaa8970f213b208af82293c7e8283a4`.
- `app/services/tmdb/bulk_importer.py` — DIFFERENT_FROM_MISSING_MOVIE_FIX: approved final code reserves the IMDb unique identity before metadata enrichment; 491ff lacks that reservation.
  - 491ff SHA256 `550dfe8490601b154c46b0e7b6d30f18fcefc34ba87b91aff84bdbf4db58f180`; approved SHA256 `0b4d2e5b68ca6e6a4c7ec0c9c3e1ab6ac23316f978b7f8595f404acaaee4f05c`.
- `app/workers/tasks.py` — DIFFERENT_FROM_MISSING_MOVIE_FIX at byte level; IDENTICAL_TO_MISSING_MOVIE_FIX for parsed function bodies. Difference is placement of existing catalogue lock constants.
  - 491ff SHA256 `4f5084f3a91f7d1b5d56fddb7ccbc1f33c43dc7a235ddb04c392f73d5aadd9fc`; approved SHA256 `e9e9d467cdb12338c646be94239c4c05dd8830c6599c896bc61137c55178d034`.
- `app/workers/celery_app.py` — DIFFERENT_FROM_MISSING_MOVIE_FIX: final failure/success handlers prevent dry-run reconciliation notification/state side effects. Conditional disabled schedule entry is relocated without changing its gate.
  - 491ff SHA256 `5721d9d576862b9a4c732f127161000b5b38a013258224d141eebe2438ac27c9`; approved SHA256 `0e438b68044d469d6d81272560034ae6e05fd9d494a8c265ade8490f95eaebed`.
- `app/services/movie_reconciliation.py` — DIFFERENT_FROM_MISSING_MOVIE_FIX: final code adds source failure isolation, source fairness/changes quota and resumable handling, stronger identity decisions and failure reporting. Formatting differences also exist. Full bounded diff and changed-function names are retained.
  - 491ff SHA256 `5df0e2466045b3e971c72014e9857728e125b3184c184335452a1b5df11bb757`; approved SHA256 `75e02846d9665123db355fa012fbe868681f792ee4ba6071d159a247f442e85c`.
- `scripts/reconcile_missing_movies.py` — DIFFERENT_FROM_MISSING_MOVIE_FIX at byte level; IDENTICAL_TO_MISSING_MOVIE_FIX for parsed function bodies. Formatting only.
  - 491ff SHA256 `c6207e5e4974c8d1d29f2057c08bb806d6b8029f148dddb2b56234b9a3ae16bf`; approved SHA256 `457185a82ea98960d3753516ec30d72ba5f81a5be0042ba0986f024d84946bee`.

## Chess, Five Lines, room links, voice and Reader

All seven requested Chess/room/voice Python backend files are byte-identical to the frozen API candidate. They are present in the actual running API and registered in runtime routes/game registry, not inferred solely from schema. Requirements differ only in the position of the same comment and `chess==1.11.2`; exact installed direct package comparison finds only `pycparser` 3.11 in 491ff versus 3.0 in the frozen candidate. Chess package version is identical.

- `app/core/games/chess_game.py`: IDENTICAL_TO_FROZEN_CANDIDATE; 491ff `012d608516b5a34bd67c05237fc7edcac526ddeafacb8e8aa3e5d63e6aada9ba`; frozen `012d608516b5a34bd67c05237fc7edcac526ddeafacb8e8aa3e5d63e6aada9ba`.
- `app/core/room_voice.py`: IDENTICAL_TO_FROZEN_CANDIDATE; 491ff `93b774b9d8d2197af85852c07c4b05884bce02e18eed7b96332ebdb205c94548`; frozen `93b774b9d8d2197af85852c07c4b05884bce02e18eed7b96332ebdb205c94548`.
- `app/services/chess_results.py`: IDENTICAL_TO_FROZEN_CANDIDATE; 491ff `d4289a1e84b0caef835aa1ef27148dd94b4d1383896774c522acca120d5c69ab`; frozen `d4289a1e84b0caef835aa1ef27148dd94b4d1383896774c522acca120d5c69ab`.
- `app/models/chess.py`: IDENTICAL_TO_FROZEN_CANDIDATE; 491ff `536d13f9ef507bc93f3d90ab6eeb38844609ec3e96e8139a7e33775aafc1e537`; frozen `536d13f9ef507bc93f3d90ab6eeb38844609ec3e96e8139a7e33775aafc1e537`.
- `app/api/v1/games_multiplayer.py`: IDENTICAL_TO_FROZEN_CANDIDATE; 491ff `f28b1d5a28fe339aa49e6174e2c7725644e71c329968cf6a2f9db81b63969bc4`; frozen `f28b1d5a28fe339aa49e6174e2c7725644e71c329968cf6a2f9db81b63969bc4`.
- `app/api/v1/games.py`: IDENTICAL_TO_FROZEN_CANDIDATE; 491ff `4585f5873684835535d1289e467b642e4a7ff1aab9dd742cc053208b44339dbb`; frozen `4585f5873684835535d1289e467b642e4a7ff1aab9dd742cc053208b44339dbb`.
- `app/core/multiplayer.py`: IDENTICAL_TO_FROZEN_CANDIDATE; 491ff `9db995789499b7c2a87f4ebb0570e115b611b9dd50031de767047230747bb374`; frozen `9db995789499b7c2a87f4ebb0570e115b611b9dd50031de767047230747bb374`.
- `requirements.txt`: DIFFERENT; 491ff `ce8129f36b9efe957f4aead321d212c214cf49fc8bb4afafb5fc556b43852f4d`; frozen `87c416e15863569b39b4bbae8dada9973b2dede8cc6cf140b5d877caac93d8d7`.
- `app/core/games/five_lines.py`: IDENTICAL_TO_FROZEN_CANDIDATE; 491ff `c23bce09d65f7afa43403aa6b009d43aaf0386cccd7859d42d90f12cd664ae1e`; frozen `c23bce09d65f7afa43403aa6b009d43aaf0386cccd7859d42d90f12cd664ae1e`.

Chess backend, room-link backend and voice signaling backend were accidentally deployed: YES. Five Lines: PARTIAL. Its game engine file is also byte-identical to the previous production baseline, so there is no evidence of a new Five Lines engine being deployed. Shared multiplayer backend changes including action sequencing are new relative to the old baseline and match the frozen candidate; the planned frontend improvements were not deployed. The old frontend remains image `sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1`.

Reader runtime code: YES. `app/models/reader.py`, `app/services/reader.py`, `app/services/reader_flagship.py`, `app/services/reader_seo.py`, `app/api/v1/readers_corner.py`, model exports, SEO/render integration and main.py router registration are present. This is more than schema-only collateral. All nine Reader tables currently contain zero rows. These Reader files/migrations are UNRELATED_CHANGE relative to the movie release.

## Current database health and retained data

Current revision `['c12a2026merge']`; schema status **PASS**. Probe explicitly executed `SET TRANSACTION READ ONLY` with 15-second statement and 2-second lock timeouts. Expected migration columns/types/nullability/string lengths, primary keys, foreign keys/CASCADE, named indexes, unique constraints and checks were verified against PostgreSQL catalogs. All nine Reader and two Chess tables structurally match their migrations, contain zero rows, and have no invalid indexes or unvalidated constraints. C12 is a completed no-DDL merge, consistent with the current single version.
Chess safeguards: `chess_ratings.user_id` primary key and users FK/CASCADE; rating nonnegative CHECK. `chess_results.match_token` varchar(32) primary key; unique match_id and multiplayer_matches FK/CASCADE.

- movies: 46,971.
- users: 10.
- game_scores: 9.
- multiplayer_matches: 21.
- support_contributions: 5.
- movie_requests: 34.
- Movies created after the historical backup timestamp: 96. Historical backup count 46,875; current movie growth is legitimate evidence of post-backup data, not by itself corruption.
- Users 10, scores 9, multiplayer matches 21, contributions 5, requests 34 match the historical backup; none of those counts decreased. This is an aggregate count check, not proof of every historical row being unchanged.

Do not restore the historical f1 backup merely because C12 exists: that would discard newer legitimate movie data and could discard later activity. No structural failure found here establishes a recovery requirement. Earlier derived schema results contained a local AST parser false failure for positional String(32); the parser was corrected and the final/latest read-only checks pass. Initial evidence was retained.

## Current site and production health

Read-only HTTP checks: **PASS**. API internal `GET http://127.0.0.1:8000/health` returned {'status': 'healthy'}. All six configured container healthchecks are healthy, tunnel is running (no healthcheck configured), restart counts zero. Container IDs, images, creation/start times and restart counts match the initial forensic snapshot: True.

- GET `/`: HTTP 200, expected 200, PASS.
- GET `/movies/46958`: HTTP 200, expected 200, PASS.
- GET `/people/4577`: HTTP 200, expected 200, PASS.
- GET `/games`: HTTP 200, expected 200, PASS.
- GET `/games/five-lines`: HTTP 200, expected 200, PASS.
- GET `/api/v1/games`: HTTP 200, expected 200, PASS.
- GET `/api/v1/games/five-lines/leaderboard`: HTTP 404, expected 404, PASS.
- GET `/api/v1/games/snake/leaderboard`: HTTP 200, expected 200, PASS.
- GET `/api/v1/multiplayer/chess/leaderboard`: HTTP 200, expected 200, PASS.
- GET `/api/v1/multiplayer/chess/profile`: HTTP 401, expected 401, PASS.
- GET `/api/v1/multiplayer/rooms/ABC234`: HTTP 401, expected 401, PASS.
- GET `/api/v1/multiplayer/rooms/ABC234/voice-config`: HTTP 401, expected 401, PASS.

Five Lines is intentionally absent from the arcade score leaderboard API: source `_game()` returns 404 for room games, whose outcomes use multiplayer persistence. This initial wrong expectation was corrected against source; a supported Snake leaderboard was separately checked. Initial result artifact is retained.

Homepage/movie/people/Games GETs return the existing SPA shell with HTTP 200; this is route availability, not a new interactive rendering certification. Games metadata and existing leaderboard return JSON. Unauthenticated multiplayer profile/room/voice-config return expected 401 before room load or side effects. Static old-client/shared-server compatibility inspection found no new required action-sequence request field. CURRENT_OLD_FRONTEND_WITH_491FF_API is PASS for these limited read-only smoke checks. Authenticated gameplay, completed matches, voice connection, JavaScript click-through and every possible route remain untested because they would require broader state-changing checks.

## Frozen candidates and alternative sources

Both exact frozen images still exist locally and were not rebuilt or executed. The API image was exported read-only and its allowlisted source/migration/dependency files extracted offline from tar layers; no candidate container was created. Frozen API startup explicitly targets C11, unlike 491ff’s upgrade head. The frontend candidate was inspected only; old live frontend was not replaced.

- `sha256:0aa856eb5d417062b976ee4df2ded9ab8685682821673a8236df18899cc2b732`, tags ['otttracker-multiplayer-chess-api:candidate-20261012'], created 2026-10-11T16:04:09.790393494Z.
- `sha256:bdaf538ee18adb64c7abdc6651ac75665f91a46d04dd6b440ef188cfe5aaf655`, tags ['otttracker-multiplayer-chess-frontend:candidate-20261012'], created 2026-10-11T16:15:07.77538514Z.

Other evidence sources reviewed: candidate QA and release scripts; local Codex session logs and the Games task summaries; Windows scheduled-task inventory scoped to OTT/Docker/Codex/Antigravity; Codex automation files; PSReadLine history metadata; Docker events and BuildKit history; GitHub CI workflow. CI is test/build-only and supplies no deploy command. PSReadLine history last write predates the incident; retained Docker events did not cover it. Scoped scans do not prove global absence of other automation, but the Antigravity command/result pair positively identifies this deployment, so an unknown-source conclusion is unnecessary. No task was messaged or disabled.

## Exact path inventory

All paths below resolve under `C:\Users\anadh\Development\indian-ott-tracker` unless an absolute external source is stated. The complete preserved movie investigation directory is `ops/odiyan-reconciliation-20261012`; this is not a claim that every file was part of the deployed image.

Reviewed runtime files (only these seven were copied into the movie worker image):

- `C:\Users\anadh\Development\indian-ott-tracker\app\config\settings.py`; reviewed worker copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-candidate\app\config\settings.py`; build copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\build\app\config\settings.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\services\movie_discovery.py`; reviewed worker copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-candidate\app\services\movie_discovery.py`; build copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\build\app\services\movie_discovery.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\services\tmdb\bulk_importer.py`; reviewed worker copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-candidate\app\services\tmdb\bulk_importer.py`; build copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\build\app\services\tmdb\bulk_importer.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\workers\tasks.py`; reviewed worker copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-candidate\app\workers\tasks.py`; build copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\build\app\workers\tasks.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\workers\celery_app.py`; reviewed worker copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-candidate\app\workers\celery_app.py`; build copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\build\app\workers\celery_app.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\services\movie_reconciliation.py`; reviewed worker copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-candidate\app\services\movie_reconciliation.py`; build copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\build\app\services\movie_reconciliation.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\scripts\reconcile_missing_movies.py`; reviewed worker copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-candidate\scripts\reconcile_missing_movies.py`; build copy `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\build\scripts\reconcile_missing_movies.py`.

Release, QA, reports and historical evidence:

- `C:\Users\anadh\Development\indian-ott-tracker\docs\missing-movie-reconciliation-20261012.md`.
- `C:\Users\anadh\Development\indian-ott-tracker\docs\missing-movie-reconciliation-pilot-20261012.md`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\release.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\worker.override.yml`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\rollback.override.yml`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\build\Dockerfile`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\preflight.ps1`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\preflight.log`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\compatibility.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\run_pilot.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\verify_pilot.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\integrity_snapshot.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\backup-database.ps1`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\import_one.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\audit.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\verify.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\final_smoke.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\reconciliation-only.patch`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-reconciliation-only.patch`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\worker-final-tests.log`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\api-final-tests.log`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\postgres-qa.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\backup-full-restore-verification.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\backup-restore.exit.txt`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\backup-restore.log`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\backup-restored-counts.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\compatibility-indian-ott-tracker-beat-1.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\compatibility-indian-ott-tracker-worker-1.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\compatibility-indian_ott_api.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\compatibility-worker-after.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\database-health.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\deploy-after.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\dry-run.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\dry-run.stderr.txt`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\final-health.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\final-state.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\identity-dry-run.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\identity-dry-run.stderr.txt`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\image-qa.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\import-result.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\import.exit.txt`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\import.stderr.txt`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\imported-rows.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\integrity-after.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\integrity-before.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\integrity-comparison.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\preflight.log`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\public-verification.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\release-before.json`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\resource-after.jsonl`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\resource-before.jsonl`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\resource-during.jsonl`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\verification.exit.txt`.
- `C:\Users\anadh\Development\indian-ott-tracker\ops\odiyan-reconciliation-20261012\pilot\verification.stderr.txt`.

Forensic evidence and reproducibility:

- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\antigravity-deployment-evidence.json` (25,823 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\api-compose.yml` (4,511 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\api-Dockerfile` (773 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\api-dockerignore` (486 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\api-installed-packages.json` (2,170 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\api-reconcile-cli.py` (921 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\api-requirements.txt` (1,715 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\api-startup.log` (939 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\app_config_settings.py.diff` (2,342 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\app_services_movie_discovery.py.diff` (422 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\app_services_movie_reconciliation.py.diff` (45,809 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\app_services_tmdb_bulk_importer.py.diff` (520 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\app_workers_celery_app.py.diff` (1,768 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\app_workers_tasks.py.diff` (609 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\build-history.jsonl` (14,025 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\chess-source-comparison.json` (3,177 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\codex-deployment-excerpts.json` (66,305 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\codex-session-index.json` (27,111 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\container_after.py` (1,413 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\containers-after.json` (2,718 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\containers-before.json` (14,145 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\database-probe-stdin.py` (16,086 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\database-schema-health-final.json` (21,550 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\database-schema-health-latest.json` (21,550 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\database-schema-health.json` (21,610 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\database_probe.py` (4,728 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\dependency-differences-final.json` (71 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\dependency-differences.json` (858 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\docker-events.jsonl` (0 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\extract_frozen_image.py` (2,064 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\final-production-health.json` (3,497 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\final-readonly-checks.log` (8,538 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\finish_readonly.py` (3,738 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\frozen-api-image.tar` (753,828,352 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\frozen-api-installed-packages-direct.json` (2,462 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\frozen-api-installed-packages.json` (2,717 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\frozen-api-source-hashes.json` (28,337 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\image-history.jsonl` (7,504 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\image-metadata.json` (5,890 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\inspect_antigravity.py` (2,987 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\migration-expectations.json` (35,893 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\migration-graph-summary.json` (1,480 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\migration_expectations.py` (4,364 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\movie-source-comparison-final.json` (3,328 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\movie-source-comparison.json` (1,939 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\old-backend-comparison.json` (1,663 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\public-health-final.json` (3,710 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\public-health.json` (3,195 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\scan_histories.py` (3,259 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\scheduled-task-inventory.json` (0 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\scripts_reconcile_missing_movies.py.diff` (1,584 bytes).
- `C:\Users\anadh\Development\indian-ott-tracker\ops\missing-movie-migration-forensics-20261012\write_report.py` (20,110 bytes).

## Safe next strategy — recommendation only

Choose C. Treat 491ff as an unreviewed mixed workspace deployment, even though requested Chess source matches the reviewed candidate. Preserve current healthy C12 and legitimate post-backup records. Later create a clean source snapshot explicitly reconciling the final approved movie changes, exact reviewed Chess/room/voice changes, actual deployed Reader schema/runtime and dependency differences; review which Reader runtime should remain exposed. Establish a current verified backup, explicit migration target/no-op plan from C12, exact immutable image digests and matching frontend/server compatibility validation in disposable infrastructure. Obtain deployment authorization only after that concrete release is reviewable. Do not deploy the frozen C11-only API unchanged onto current C12 without reconciliation.

No database rollback is indicated by the collected structural evidence. No candidate deployment is authorized in this read-only task. `SAFE_TO_DEPLOY_NOW: NO`. `PRODUCTION_MODIFIED_BY_THIS_TASK: NO`.
