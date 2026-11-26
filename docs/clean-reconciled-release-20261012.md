# Clean reconciled c12 release candidate — 12 October 2026

## Verdict

**Prepared and verified; not deployed.** The new API has a clean application filesystem, preserves the approved missing-movie worker code and production Reader runtime, retains the frozen Multiplayer/Chess implementation, and performs no automatic migrations. The frontend retains the reviewed frozen release payload, which was surgically constructed from the actual deployed frontend graph rather than an older whole-source build. Production remains at c12 with its current data and worker pilot intact.

```text
RECONCILIATION_COMPLETE: YES
CURRENT_PRODUCTION_REVISION: c12a2026merge
CURRENT_DATA_PRESERVED: YES
MISSING_MOVIE_FIX_PRESERVED: YES
READER_RUNTIME_RECONCILED: YES
CHESS_BACKEND_RECONCILED: YES
FIVE_LINES_RECONCILED: YES
ROOM_LINKS_RECONCILED: YES
VOICE_RECONCILED: YES
TOTAL_GAMES: 24
ALL_EXISTING_23_PRESERVED: YES
API_AUTOMATIC_MIGRATIONS_DISABLED: YES
NEW_API_CANDIDATE_IMAGE: sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d
NEW_API_CANDIDATE_DIGEST: otttracker-reconciled-api@sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d
API_SOURCE_MANIFEST_HASH: 9760fe2eab82d5fbe30d81d4c2deea74bf4a36e5dc6bc498dcafe42c971d7f00
API_STARTUP_COMMAND: python release_start.py
NEW_FRONTEND_CANDIDATE_IMAGE: sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01
NEW_FRONTEND_CANDIDATE_DIGEST: otttracker-reconciled-frontend@sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01
FRONTEND_SOURCE_MANIFEST_HASH: 2784b8ba4d6067025aa6793080f087c00f5d6f03e3fc39e6fb93d243e2d3927f
UNRELATED_RUNTIME_FILES_INCLUDED: 0
REVISION_BEFORE_CANDIDATE_START: c12a2026merge
REVISION_AFTER_CANDIDATE_START: c12a2026merge
SCHEMA_MUTATED_BY_STARTUP: NO
BACKEND_TESTS: PASS — 743, zero failures
FRONTEND_TESTS: PASS — complete mixed-tree suite 956/73 files; reviewed candidate contract 603/51 files
FOCUSED_TESTS: PASS — backend 210; real PostgreSQL rating concurrency 4 checks
EXACT_IMAGE_BROWSER_TESTS: PASS — 51 checks, two clients, all 24 game routes
ODIYAN_REGRESSION: PASS — actual record 46958, disposable normal search/detail
MISSING_MOVIE_RECONCILIATION_REGRESSION: PASS — exact approved seven-file source, 18 languages, focused guarded tests
FIVE_LINES_SMOKE: PASS
CHESS_SMOKE: PASS
ROOM_LINK_SMOKE: PASS
VOICE_SIGNALING_SMOKE: PASS — synthetic media, not physical-device sign-off
PRODUCTION_REVISION_AFTER_TASK: c12a2026merge
PRODUCTION_RESTARTS_BY_THIS_TASK: 0
PRODUCTION_MIGRATIONS_BY_THIS_TASK: 0
PRODUCTION_DEPLOYMENTS_BY_THIS_TASK: 0
NEW_CURRENT_BACKUP_REQUIRED_BEFORE_RELEASE: YES
CLEAN_RECONCILED_CANDIDATE_SAFE_TO_DEPLOY: YES for the verified scope, following fresh safety/backup gates and separate deployment authorization
```

Tags: `otttracker-reconciled-api:candidate-20261012`, `otttracker-reconciled-frontend:candidate-20261012`. Digests are locally inspected Docker RepoDigests; no registry push was performed. Earlier intermediate new API builds are superseded by the exact final ID above. The original frozen images 0aa856… and bdaf538… were neither rebuilt nor overwritten and were not attached to production.

## Source authority and clean packaging

The API source starts with the frozen reviewed candidate based on approved pre-debug production. The uncontrolled 491ff image is **not** the application source baseline. Only its exact Reader files are added. Only the exact approved worker-pilot changes are added for missing-movie reconciliation. Mixed files are reconciled narrowly.

The final image uses pinned Python base `python@sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17`. Its Python runtime/dependency files come from the frozen reviewed API, not a new unrestricted pip install. Its application files are explicit copies. **No inherited old `/app` workspace layer is included in the final image.** Earlier intermediate builds exposed baseline development baggage; those were rejected. Six legacy diagnostic/test modules under app/database, app/repositories and app/services/tmdb are excluded. QA trees, backup files, screenshots, tests, unrelated root scripts, private upload contents and dirty-tree directories are absent from the application payload. Independent `find /app -type f` verification proves every actual application file is in the 259-file manifest.

Dependencies are byte/version-equivalent to the frozen candidate. Relative to approved pre-Chess production, the only added package is `chess==1.11.2`. Relative to uncontrolled API 491ff, pycparser is restored from 3.11 to the frozen reviewed 3.0. Reader requires no new packages. Chess source and its retained GPL license remain in the dependency runtime; the user intends hosting only on infrastructure they control.

Exact API startup: `python release_start.py`. The launcher opens a read-only transaction, requires the single revision `c12a2026merge`, disposes that connection, then execs:

```sh
uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*
```

It contains no Alembic invocation, downgrade, schema creation or migration fallback. A different/missing revision fails closed. Current c10/c11/c12 migration files are retained as schema metadata; their presence does not run them. **Production migration for this release: NONE.**

## Required runtime changes

Exact path/hash/classification/inclusion reason manifests are under `ops/reconciled-release-20261012/`:

- `api-source-manifest.json` — all 259 actual application/config/content files, including preserved baseline and frozen Multiplayer/Chess files.
- `frontend-runtime-manifest.json` — all 131 deployed static payload files, production graph preservation and required module changes.
- `frontend-source-manifest.json` — reviewed source-equivalent inputs, actual production compiled assets and build provenance, not a claim that the older intermediate frontend source app is shipped wholesale.
- `image-verification.json` — independently inspected final image IDs, source hashes, dependencies and startup command.

The seven approved missing-movie files are:

- `app/config/settings.py`
- `app/services/movie_discovery.py`
- `app/services/tmdb/bulk_importer.py`
- `app/workers/tasks.py`
- `app/workers/celery_app.py`
- `app/services/movie_reconciliation.py`
- `scripts/reconcile_missing_movies.py`

All seven source hashes were checked against the **running approved worker** ff7b605…. Six are included unchanged. Settings includes the exact worker version plus only three reviewed VOICE fields. The fix preserves date-free discovery, recent-change and movie-ID-export sources, 18 enabled languages, TMDB/IMDb reservation/deduplication, alternate titles, quotas/bounds, resumable checkpoints, locks and failure reporting. Guarded regression tests cover these algorithms without external imports or notifications. The current worker stays ff7b605…; it does not need replacement for this release. Chess clock watching is in the reviewed API manager, not a dependency on replacing the Celery worker. Beat scheduling/configuration is unchanged; this task does not enable recurring reconciliation.

Reader files copied exactly from current production:

- `app/api/v1/readers_corner.py` — catalogue, publishing/admin, private progress and asset routes.
- `app/models/reader.py` — current c10-compatible models.
- `app/services/reader.py` — parsing, revision/publication snapshots.
- `app/services/reader_flagship.py` and `content/readers/hollow-crown.md` — existing ten-chapter editorial import and manuscript.
- `app/services/reader_seo.py` — current Reader crawler rendering.
- `alembic/versions/c10a2026read_readers_corner.py`, `alembic/versions/c12a2026merge_reader_chess.py` — current schema graph metadata.

Independent hashes confirm the Reader source/content still matches the running API, not merely local files. Shared `app/main.py` adds only Reader router registration, private-state no-store and Reader sitemap integration to the frozen baseline; `app/models/__init__.py` adds only Reader imports; `app/api/v1/render.py` adds only Reader dispatch; `app/seo/__init__.py` adds only the intended Reader static URL. Unrelated 491ff workspace changes are not copied. No new Reader frontend is introduced by this Games release.

Reviewed Chess/room/voice backend files and gameplay/scoring contracts remain frozen. The final frontend payload is independently hash-identical to frozen bdaf538…, including its one nginx permission change `microphone=()` → `microphone=(self)`. Camera/geolocation/CSP/other policies remain unchanged. Actual deployed frontend image 91595… is still production and its original assets/SEO/search/movie/calendar/navigation behavior are preserved in the reviewed graph. Existing Block Key and movie upgrades are not replaced by older saved whole-source builds.

Game routes preserved: farm-build, bubble-shooter, fruit-merge, color-sort, pixel-art, block-key, snake, neon-lane, tower-drop, orbit-escape, color-rush, meteor-defender, bridge-runner, memory-blitz, gravity-flip, number-merge-rush, laser-maze, movie-rush, cine-guess, property-empire, five-lines, color-clash, reverse-chaos; Chess is entry 24.

## Current-schema compatibility and actual tests

The primary compatibility database was constructed from a **read-only schema-only pg_dump of current production c12**, not the historical f1 archive. The current revision was independently read and set only in the disposable fixture. This is not a production rollback/data backup. Both original current-schema and fixture schema snapshots are retained in `evidence/`. The final API startup and all fixture tests leave the schema/revision unchanged, verified with normalized schema-only dump comparison (only pg_dump restriction nonce is ignored).

Two bounded, public movie rows—31503 and Odiyan 46958—were SELECTed from production and inserted into the disposable database. No user/auth/private records were copied. Synthetic QA accounts were created only in that database. Actual Odiyan title/TMDB 1541720, normal search and detail pass. Reader wrote and published all ten fixture chapters against actual current DDL, then its public catalogue/detail queries passed. `compatibility-exact-final.log` records the final image result. The older 2018 Odiyan production record was not changed or merged. Live external/deep-search discovery is not allowed to import into production in this task; bounded source, identity and date-free behavior is covered with isolated fakes in the focused suite. External provider completeness is not certified.

Backend complete suite: **743 passed, 33 warnings, 86.26 seconds**, against reconciled application source with external/production I/O guards. Focused Reader/missing-movie/Chess/clocks/migration/multiplayer/voice/catalogue suite: **210 passed, 25 warnings, 12.61 seconds**. No tests were silently skipped or failing assertions suppressed. Migration tests exercise disposable DDL only; production was never migrated. Existing test files referring to local c12 migrations match the retained candidate migration sources.

Frontend complete current-tree suite: **956 passed, 73 files, 38.59 seconds**. Reviewed source-baseline/release contract rerun: **603 passed, 51 files, 18.32 seconds**. The 956 mixed-tree tests cover preserved unrelated work too; they are not presented as proof that those newer unrelated source upgrades are shipped. Compiled final payload verification plus exact-image browser smoke supplies that separate evidence. Production Vite build is the previously reviewed frozen scoped build; this task builds the new exact Docker payload without recompiling a dirty whole app.

Final exact-image Edge browser smoke: **51 checks passed**. All 24 route modules load. Five Lines uses two clients, private hands, direct legal moves with no ordinary Confirm Move, and two-row hands at 320/390/430. Chess human moves synchronize, reload reconnects to the same position, all five clock options run, AI replies legally and stays unrated; initial 1000, human +10/-5 and duplicate-reload protection pass. Rating concurrency separately tests eight same-match simultaneous finalizations, draw zero, AI no rating, actual PostgreSQL row-lock contention and concurrent shared-player matches with no lost update. These tests execute inside the final API image on disposable PostgreSQL.

Sharing exercises actual clipboard contents for code and URL, direct joins and signed-out invite → login → correct room. Offline production-domain URL check returns `https://otttracker.in/games/join?code=ABC234`. Native Share/WhatsApp UI and URL generation remain the reviewed implementation; no WhatsApp message was sent and physical native-share sheets were not invoked.

Voice exercises two real RTCPeerConnections with synthetic microphone input, opt-in, authorized signaling, mic mute/unmute, incoming mute/unmute and leave cleanup. Authorization denial and STUN/TURN configuration contracts are covered in focused regressions. No recording/storage is added. This is not physical microphone/speaker, iPhone/Safari or real-world TURN/NAT sign-off.

Final browser results: `tmp/reconciled-browser-20261012/results.json`; cleanup confirms two contexts and browser closed. **Zero unexpected console errors and zero HTTP 5xx.** All 44 candidate console errors are retained: the font CSP violation is reproduced with untouched production entry/assets, and signed-out fixture auth produces expected unauthorized responses. The existing Google Fonts/CSP mismatch is documented, not silently discarded or fixed out of scope. Earlier unsuccessful QA attempts are retained in logs: wrong password locator, missing fixture movie 31503 (404), and incorrect fixture Reader publish signature. They were corrected and the final full exact-image run passed; no HTTP 5xx was masked.

Screenshots: `tmp/reconciled-browser-20261012/five-lines-{320,390,430}.png`, `chess-{320x844,390x844,430x844,740x360,1440x900}.png`.

## Production preservation

`final-check.json` records current full production IDs/images/restarts and equality with this task's starting identities. The strengthened **read-only** `precheck-c12.ps1` retains the original safety checks, updates expected revision/image to the explained current baseline, requires the exact nine Reader/two Chess tables and pins all seven current IDs/images. Original `scripts/safe-production-deploy.ps1` remains unchanged with its historical f1 guards. Final c12 precheck: **91/91 PASS**, `PRODUCTION_MODIFIED: NO`.

Final counts: movies 46971; users 10; game_scores 9; multiplayer_matches 21; support_contributions 5; movie_requests 34. Original PostgreSQL volume, Redis volume, production network and protected services remain intact. All current restarts remain zero. No deployment, migration, restart, backup creation, restore, database write, Redis flush or Cloudflare change occurred in production.

Only task-labeled disposable QA containers and two QA networks were removed. PostgreSQL fixture data was tmpfs and is discarded; evidence, schema snapshots, screenshots and candidate images are retained. No production resource was a cleanup target.

## Proposed release plan — NOT EXECUTED

1. Stop other deployment agents/debug rebuilds. Run `ops/reconciled-release-20261012/precheck-c12.ps1` immediately before release; reconcile any drift instead of weakening guards.
2. With separate production-release authorization, create and fully verify a **new current c12 PostgreSQL backup**, including restore evidence. The historical verified f1 backup is not to be restored over newer production records. Do not proceed until the current backup gate passes.
3. Inspect the exact final image IDs/digests above and render Compose with `release.override.yml`; verify only api/frontend differ. Keep the existing project's environment, mounts, ports, healthchecks, resource policies, worker ff7b605…, beat, PostgreSQL, Redis and Cloudflare. **Migration command: none.**
4. From the canonical project directory, run the following planned commands only after authorization:

```powershell
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker -f docker-compose.yml -f ops/reconciled-release-20261012/release.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 api
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker -f docker-compose.yml -f ops/reconciled-release-20261012/release.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 frontend
```

5. No worker replacement is required: the approved missing-movie pilot already runs. Do not restart PostgreSQL/Redis/beat/tunnel or start another stack.
6. Verify actual new IDs/images, nginx, all protected identities, c12 unchanged, data/count coherence, public site paths and 24 games. Use isolated gameplay fixtures/identified QA accounts, not real-user scores or notifications.
7. Observe at least ten minutes for HTTP 5xx, restart loops, API/DB/Redis/WebSocket/Chess errors and duplicate rating awards.
8. On release-related failure, replace only affected services with `rollback.override.yml` using the same scoped Compose flags. That override restores current API491ff/frontend91595 images while **overriding API command to uvicorn only**; it never reruns `upgrade head`. No automatic database restore/downgrade is part of rollback. Database remains c12 and new data is preserved. Database incidents require a separately reviewed action; never automatically restore the old f1 dump.
9. Record post-release identities and perform physical Android/iPhone checks later. The pre-release pinned-ID precheck is not expected to pass after a deliberate authorized service replacement; establish an explicit post-release identity record without weakening protected-service guards.

The overrides are plan artifacts only; neither Compose up command was run in this task. `build: !reset null`, `pull_policy: never` and exact image IDs prevent an accidental dirty rebuild. `verify-plan.cjs` rendered baseline, release and rollback using Compose **config only**: only api/frontend differ, and their environments, mounts, networks, healthchecks and other policies are identical. `release-plan-validation.json` records PASS. A fresh current backup is required before executing the plan.

## Physical checks outstanding

Android Chrome and iPhone Safari: portrait/landscape, Five Lines hand/direct touch move, copy/share/login-return, all Chess timers, reconnect/background/foreground, real microphone permission acceptance/denial, actual two-way sound, separate mic/incoming mutes, leave cleanup and Wi-Fi/cellular/different-network voice. Do not submit production test ratings or send notifications without identified QA accounts and explicit authorization. No physical-phone, Safari or real-world audio sign-off is claimed.

## Changed files / retained evidence

All this task's additions are confined to `ops/reconciled-release-20261012/` and this report. Existing game/website source, production Compose, original historical precheck and frozen candidate inputs remain preserved.

Review artifacts: `Api.Dockerfile`, `Frontend.Dockerfile`, `.dockerignore`, `api/release_start.py`, source/runtime manifests, `image-verification.json`, `release.override.yml`, `rollback.override.yml`, `precheck-c12.ps1`, `final-check.json`. Helpers: `prepare.cjs`, `qa.cjs`, `test-api.py`, `focused.py`, `prepare-browser.cjs`, `browser.cjs`, `verify.cjs`, `movie-fixture.cjs`, `compatibility.py`, `refresh-qa.cjs`, `final-check.cjs`, `prepare-precheck.cjs`, `cleanup.cjs`. Staged incomplete assembly attempts are QA-only and excluded by the deny-by-default Docker context.

Logs: `backend-full.log`, `frontend-full.log`, `frontend-candidate.log`, `focused.log`, `browser-exact-final.log`, `compatibility-exact-final.log`, `precheck-final.log`; `evidence/startup-results.json` and schema snapshots record current-schema startup validation. Build/package intermediate attempts are not the release candidate. Only the final immutable IDs at the top are proposed for release.

**Stop here. No deployment authorization is inferred from this readiness result.**
