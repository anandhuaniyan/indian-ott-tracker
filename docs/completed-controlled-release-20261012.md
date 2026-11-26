# Controlled release continuation — stopped before final sign-off

Production frontend deployment and infrastructure gates passed. **Overall release verification is incomplete**: a potentially relevant isolated WebSocket leave/disconnect exception requires classification before final smoke sign-off and the fresh 600-second observation. No application repair, image rebuild, migration, or additional deployment was attempted after this blocker. The accepted API remains running; the frontend candidate is healthy.

## Required status

```text
NGINX_EXPECTED_BYTES: 7114
NGINX_CANDIDATE_BYTES: 7114
NGINX_RAW_EXPECTED_SHA256: 1563f98837e4c5f0e38a8eea8b8f60b4ecf9c0b9be3c0dfdf179dcefe90b39b2
NGINX_RAW_CANDIDATE_SHA256: 1563f98837e4c5f0e38a8eea8b8f60b4ecf9c0b9be3c0dfdf179dcefe90b39b2
NGINX_RAW_FILES_IDENTICAL: YES
ASYMMETRIC_NORMALIZATION_BUG_CONFIRMED: YES
NGINX_COMPARATOR_REPAIRED: YES
COMPARATOR_REPAIR_MINIMAL: YES
NGINX_COMPARATOR_TESTS: PASS (19 fixtures; 4 environment gate integration tests)
FAIL_CLOSED_PRESERVED: YES
SECURITY_ASSERTIONS_PRESERVED: YES
OAUTH_EVENT_CLASSIFICATION: EXPECTED_USER_FLOW_FAILURE / account-provider configuration
OAUTH_RELEASE_RELATED: NO
OAUTH_HTTP_RESULT: 307
OAUTH_DB_WRITE_OCCURRED: NO (the observed failure branch precedes token persistence)
API_IMAGE_FINAL: sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d
API_REDEPLOYED: NO (this continuation)
FRONTEND_IMAGE_FINAL: sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01
FRONTEND_DEPLOYMENT_GATE: PASS
TOTAL_GAMES: 24
ALL_EXISTING_23_PRESERVED: YES
ODIYAN_LIVE: PASS (public API title Odiyan, ID 46958; page 200)
READER_LIVE: PASS (public page and API 200)
FIVE_LINES_LIVE: PARTIAL (deployed assets tested with isolated gameplay)
CHESS_LIVE: PARTIAL (deployed assets tested with isolated gameplay)
ROOM_LINKS_LIVE: PARTIAL (clipboard/invite/join passed; login-return final assertion not completed)
VOICE_SIGNALING_LIVE: PARTIAL (isolated two-peer connection, synthetic microphone; not authenticated production or physical audio sign-off)
PRODUCTION_MIGRATION_EXECUTED: NO
PRODUCTION_REVISION: c12a2026merge
SCHEMA_MUTATED: NO
POSTGRES_RECREATED: NO
REDIS_RECREATED: NO
WORKER_RECREATED: NO
BEAT_RECREATED: NO
CLOUDFLARED_RECREATED: NO
OBSERVATION_DURATION: NOT STARTED — required fresh >=600 seconds outstanding
HTTP_5XX_DURING_OBSERVATION: UNVERIFIED (no required observation window)
UNEXPECTED_RESTARTS: 0 at final identity gate
OAUTH_EVENTS_DURING_OBSERVATION: UNVERIFIED (no required observation window)
OTHER_RELEASE_ERRORS: UNRESOLVED isolated WebSocket disconnect exception; no production API/nginx/DB/Redis/worker/beat error events in the bounded log check
FINAL_MOVIES: 47261
FINAL_USERS: 10
FINAL_GAME_SCORES: 9
FINAL_MULTIPLAYER_MATCHES: 21
FINAL_SUPPORT_CONTRIBUTIONS: 5
FINAL_MOVIE_REQUESTS: 34
FRONTEND_ROLLBACK_REQUIRED: NO (no frontend gate or proven release-related frontend failure)
FRONTEND_ROLLBACK_EXECUTED: NO (this continuation; previous rollback retained in historical evidence)
COMPLETED_POST_RELEASE_BASELINE_RECORDED: NO
PRODUCTION_RELEASE_RESULT: FAIL (incomplete sign-off; not a claim production is down)
```

## Comparator repair and exact scope

Only the nginx-comparison branch of `ops/reconciled-release-20261012/release-gate.cjs` changed: read actual/expected as buffers, invoke symmetric CRLF-only canonicalization, retain raw and canonical diagnostics, assert exact canonical byte equality. All other identity, environment, volume, network, revision, count, health, and schema guards are unchanged. The one-line gate diff is recorded in `ops/reconciled-release-20261012/evidence/nginx-comparator-change.diff`; the pre-change gate is retained beside it.

New comparator/test files: `nginx-comparator.cjs`, `test-nginx-comparator.cjs`. New verification-only helpers: `live-qa-fixture.py`, `live-browser-completion.cjs`, `observe-completed-release.cjs` (not run). No nginx/application source, artwork, rules, SEO, production Compose definition, or image payload changed. Other dirty-tree changes were preserved.

The helper removes only CR immediately followed by LF on both inputs. It does not trim, reorder, remove comments, or ignore ordinary whitespace. Missing/unreadable, empty, NUL, invalid UTF-8, added/removed/changed directives, whitespace, CSP, Permissions-Policy and proxy/WebSocket changes fail closed. The historical asymmetric mismatch is reproduced. Actual files also pass raw byte equality, which is stronger than canonical equality.

## Actual checks and evidence

`live-evidence/frontend.json` and `final.json` both pass. Nginx syntax passes, raw configuration equality preserves all reviewed directives. Seven production services retain running state and zero restarts; the accepted API container remains `9ee1fc6f26229e8e90aa930cf8e30d1c9c2725d3e1118218cdee7e8ec8483198`. All five protected service identities and their volumes/networks remain unchanged. API semantic environment hash remains `e03ad8ae8aac760a7b93df8dfa97b135b73dbd45413511c9eb32ab36657d93ad`; schema hash remains `2bbc746660290aaca1a8040b842a0f7f72e81398cbc3ccc551bc0414bdd4d420`.

Public homepage, Search, Deep Search route, Odiyan detail, Calendar, Request Movie, Donations, Reader and Games pages returned 200. Public Games API returns 24 entries; rendered catalogue retains all original 23 plus Chess. These are page/API smoke checks, not submissions or complete content-workflow certification. Public Chess page has `camera=(), microphone=(self), geolocation=()`. API responses have combined API/frontend policies including the API's preserved `microphone=()`; document policy is the relevant getUserMedia capability.

Deployed production frontend assets were exercised with every gameplay HTTP/WebSocket request diverted to loopback fixtures. Chess: actual two-client e2→e4 synchronization; timer choices 5/10/30/60/No Timer; all five computer setups initialize; 320/390/430 portrait, 740×360 landscape and desktop have no page overflow. Clipboard code and direct production-form invite URL pass. Two synthetic WebRTC peers connect, microphone/incoming mute controls work, and leave-voice ends tracks. Five Lines cards are present, two-row hand layout passes after settling genuine animations, ordinary legal card move receives a server update without a Confirm dialog. Screenshots and per-attempt results are in `live-evidence/browser-completion/`. Failed harness attempts remain visible, not rewritten as successes.

Final harness login-return attempted to join an already-playing Five Lines room whose guest had never joined. The fixture correctly returned 409. This is a test sequencing limitation, not evidence of a login regression; repeat with an open lobby. Earlier hand measurement counted transient card-transform positions as rows; corrected to settled layout positions without disabling animations. Identity endpoint redirects and leave-confirmation behavior were also accounted for in the harness.

## Stop-rule blocker: isolated disconnect exception

Fixture stderr recorded `RuntimeError: WebSocket is not connected. Need to call "accept" first.` at `api/app/api/v1/games_multiplayer.py:123`, after close/leave traffic. The handler catches `WebSocketDisconnect`, not this runtime exception. The baseline before this release also contains a receive loop with only the disconnect catch. The memory fixture delivers room/voice broadcasts inline; production uses Redis pub/sub delivery. A socket whose ASGI send has failed can have its application state marked disconnected before the next receive. The new voice leave path adds inline delivery opportunities. **This evidence does not establish whether production can hit the same race, nor prove the new release caused it.** It must not be suppressed or classified conclusively as fixture-only without a faithful isolated reproduction. No production QA account mutation was attempted to force this race.

Next authorized investigation should reproduce leave, rapid navigation, peer shutdown and reconnect against the exact immutable API in an isolated PostgreSQL/Redis fixture, capture ASGI errors, compare the pre-release behavior, and decide whether an application fix/new candidate is required. Do not rebuild or patch production under the comparator-only authorization. Resume the final smoke checks and fresh 600-second observation only after classification resolves the stop condition.

The bounded production log read since the frontend gate found zero API/frontend/PostgreSQL/Redis/worker/beat error events. Six cloudflared error lines are three paired `Incoming request ended abruptly: context canceled` events on Search/languages/Calendar during QA page navigation; they are retained as request cancellations, not hidden or claimed HTTP 5xx. No required observation result is inferred from this bounded check.

## OAuth evidence

Observed 2026-10-12T14:09:14.550961583Z: provider returned no linked Instagram Business account; callback produced 307 to failure UI, not 5xx. The failure occurs before assignment/commit of tokens. Relevant pre-release, reviewed candidate and reconciled Instagram source share SHA256 `3ad28c4154657f749fc53f28f8d1ae601d2482eabb1e8ded533d4ff766003ca2`. No OAuth flow was initiated or repaired by this task; no secret callback parameters are published.

## Backup and rollback

Previously verified current-c12 archive remains `ops/reconciled-release-20261012/backups/20261012T025143Z/ott_tracker-current-c12.dump`, 151811067 bytes, SHA256 `65d4dd0fb053fd29e7db19425773728d86cf16e9009b8fe00e6889c3c1cafc9d`; full disposable PostgreSQL 16 restore and archive list passed. No new backup, restore into production or migration was performed in this continuation.

Frontend-only rollback, if later authorized/required:

```powershell
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker -f docker-compose.yml -f ops/reconciled-release-20261012/rollback.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 frontend
```

Only `frontend` is targeted despite the file also declaring an API rollback. Old frontend image is `sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1`. Keep the accepted API; do not run the override against all services. Both owned fixture Python processes (48236 and 19684, command lines revalidated) were stopped; browser contexts/upstream sockets were closed. Local fixture SQLite/evidence is retained. Production processes were not stopped.

## Physical-phone checklist — outstanding

After the blocker is resolved, record device, OS, browser and pass/fail for Android Chrome and iPhone Safari: portrait/landscape game layouts and two-row hand, all five Chess clock modes, legal moves, reconnect, room code/link clipboard and login-return, microphone permission opt-in, two-device voice on Wi-Fi/cellular, outgoing/incoming mute and leave cleanup. Use designated QA accounts/isolated fixtures for rating/scoring mutations, not real users. Check rotation, background/resume and network changes; attach screenshots/audio observations. Physical devices, iPhone/Safari, real microphone/speaker quality and TURN traversal are **unverified**. No phone sign-off is claimed.
