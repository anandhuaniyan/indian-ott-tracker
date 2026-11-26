# WebSocket disconnect investigation

Verdict: **BENIGN_CLEANUP_RACE**, pre-existing in the actual previous production API image. The exact exception can occur with real Redis pub/sub, so it must not be dismissed as memory-fixture-only. In the tested sequences it does not corrupt state, leak connections/voice entries, break reconnect, or strand another player's turn. No application code was changed. No deployment, production restart, migration, restore, or formal sign-off observation was performed.

## Requested final fields

```text
WEBSOCKET_EXCEPTION_FOUND: YES (isolated QA; not found in available production logs)
EXCEPTION_TIMESTAMP: original UNKNOWN; Redis reproduction 2026-10-12T23:06:17.869446+08:00 (15:06:17.869446Z)
EXCEPTION_TYPE: RuntimeError
EXCEPTION_SOURCE: app/api/v1/games_multiplayer.py:123 websocket_endpoint -> starlette/websockets.py:118 receive_text
EXCEPTION_TRIGGER: proven reproduction: intentional peer close racing LEAVE_ROOM/voice publication; original exact action correlation UNKNOWN
CLIENT_INTENTIONAL_DISCONNECT: YES in reproduction; preceding QA client intentionally closes on leave/navigation, original individual event not timestamp-correlated
SERVER_INITIATED_DISCONNECT: NO in reproduction; original close-frame details unavailable
RECONNECT_OCCURRED: YES in isolated reconnect/replacement/post-exception tests; original individual exception's reconnect UNKNOWN
ROOM_STATE_CLEAN_AFTER: YES in tested sequences (seats retained intentionally on transient disconnect)
CONNECTION_REGISTRY_CLEAN_AFTER: YES (0 remaining after every final scenario)
REDIS_STATE_CLEAN_AFTER: YES in isolated state checks; production room/voice keys both 0 at read-only inspection
VOICE_STATE_CLEAN_AFTER: YES (0 entries after every final scenario)
STALE_PLAYER_CREATED: NO attributable to the exception in tested scenarios
GHOST_CONNECTION_CREATED: NO in tested scenarios
STUCK_TURN_CREATED: NO in tested scenarios
RECONNECT_BROKEN: NO in tested scenarios
RESOURCE_LEAK_FOUND: NO in tested bounded scenarios
DB_MUTATION_FROM_EXCEPTION: NO (legitimate explicit Chess resignation persisted normally in disposable SQLite; no exception-induced extra write)
DATA_CORRUPTION: NO found
HTTP_5XX_FROM_EXCEPTION: NO found; established WebSocket exception is not an HTTP request 500
API_HEALTH_IMPACT: NONE observed
RESTART_FROM_EXCEPTION: NO observed
REDIS_ERROR_FROM_EXCEPTION: NO observed
POSTGRES_ERROR_FROM_EXCEPTION: NO observed
EXCEPTION_CODE_ORIGIN: PRE_EXISTING
OFFLINE_REPRODUCED: YES (approved image, Starlette 1.3.1, memory and real isolated Redis)
REPRODUCTION_SEQUENCE: accept -> join -> voice join -> LEAVE_ROOM + peer close -> outgoing publication send OSError -> Starlette application_state DISCONNECTED -> receive_text RuntimeError -> finally cleanup
CLEANUP_IDEMPOTENT: YES for registry removal and voice-owner cleanup in tested cases; full receive/send lifecycle is not race-safe
DOUBLE_CLEANUP_RESULT: no exception, voice state unchanged on second call, unrelated peer preserved, registry eventually empty
SEVERITY_CLASSIFICATION: BENIGN_CLEANUP_RACE
USER_VISIBLE_IMPACT: NO attributable to this exception in tested intentional-close sequences
RELEASE_RELATED: NO (all three relevant deployed source files byte-identical to previous production image)
APPLICATION_FIX_REQUIRED_BEFORE_SIGNOFF: NO on present evidence for this benign pre-existing race; an optional narrow transport-lifecycle fix is recommended separately
CURRENT_API_IMAGE: sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d
CURRENT_FRONTEND_IMAGE: sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01
CURRENT_WORKER_IMAGE: sha256:ff7b605966ce4f1797eab38b0306ab6d1026ec9bdc6794bfe8819ea4424432fd
CURRENT_REVISION: c12a2026merge
SCHEMA_UNCHANGED: YES
CURRENT_SERVICE_HEALTH: API/frontend/PostgreSQL/Redis/worker/beat healthy; cloudflared running without a healthcheck; every restart count 0
HTTP_5XX_SINCE_FRONTEND_DEPLOY: 0 in available service logs, 2026-10-12T14:31:45.899895617Z through final read 15:08:44Z
WEBSOCKET_EXCEPTION_RECURRENCE_COUNT: 0 in available production logs; timestamps NONE
PRODUCTION_MODIFIED_BY_INVESTIGATION: NO
FINAL_10_MIN_OBSERVATION_STARTED: NO
SAFE_TO_BEGIN_FINAL_OBSERVATION: NO overall yet (finish outstanding smoke checks and obtain separate authorization); this classified exception is no longer an unknown safety blocker
RECOMMENDED_NEXT_ACTION: keep currently healthy approved images; complete remaining isolated login-return/final smoke checks and seek separate final-observation authorization, or authorize the optional narrow transport repair first
```

These findings describe the tested failure mode and available production evidence, not a universal absence-of-races guarantee. No real-user room was modified, no production score/rating was submitted, and physical phone/Safari/audio certification remains outstanding.

## Exact diagnostic preservation

The original fixture emitted this exact exception; the retained original excerpt is `ops/reconciled-release-20261012/ws-investigation/original-exception-excerpt.txt`. Its exact original timestamp and full framework stack were not archived by the earlier fixture. Local evidence files contain the excerpt/report but not a complete original stderr log. The original exact preceding action, close code and reconnect cannot honestly be reconstructed from those files; these are marked unknown, not invented.

The matching Redis-backed reproduction has full timestamped events and stack in `ws-investigation/reproduction-final.json`, scenario `redis / race_voice_leave`:

```text
Traceback (most recent call last):
  File "/evidence/reproduce.py", line 87, in run
    with Session() as db:await transport.websocket_endpoint(self.socket,'QA2345',db)
  File "/app/app/api/v1/games_multiplayer.py", line 123, in websocket_endpoint
    raw = await websocket.receive_text()
  File "/usr/local/lib/python3.12/site-packages/starlette/websockets.py", line 118, in receive_text
    raise RuntimeError('WebSocket is not connected. Need to call "accept" first.')
RuntimeError: WebSocket is not connected. Need to call "accept" first.
```

The room literal above is a synthetic, publicly defined QA fixture value, not a production room secret. The endpoint template is `/api/v1/multiplayer/ws/{ROOM}`. The direct harness uses isolated synthetic identity/database dependencies, the actual immutable transport functions and the actual Starlette ASGI state machine. It injects a deterministic failed transport send; this is not a claim of a naturally timed physical-network reproduction. No real credentials/cookies are published.

## Proven throwing path

1. The handler accepts the authenticated QA socket and registers its UUID. CREATE/JOIN persists the room under the Redis room lock. The prior database session is closed rather than pinned for the match.
2. A client sends `LEAVE_ROOM`, then closes immediately; the frontend already intentionally sends leave and closes its socket in `useMultiplayer.leave()`/`disconnect()`.
3. The handler's voice leave/publication or room-state publication attempts an outgoing send while the peer is gone. ASGI send raises `OSError`.
4. Starlette `WebSocket.send()` catches this, marks `application_state = DISCONNECTED`, and raises `WebSocketDisconnect(code=1006)`.
5. Room/voice delivery catches the send exception and returns. The room action can complete; the transport loop is not told to stop.
6. At its next iteration `receive_text()` checks application state before consuming the queued client disconnect. It raises the exact `RuntimeError`. The endpoint catches only `WebSocketDisconnect`, so this runtime error escapes.
7. The endpoint's `finally` still invokes owner-scoped `VOICE_LEAVE` and UUID-scoped `manager.disconnect`. Both complete in the reproductions. The next event is handler completion; the other client's registry entry and room state remain intact.

Injected client disconnect code is 1000. Starlette's failed-send exception uses internal code 1006; the tests do not invent an actual server close-frame code or HTTP failure. In real Redis mode asynchronous pub/sub changes timing, not the underlying state hazard. The exact receive exception reproduced during voice leave even with Redis. A related variant—publication fails while a receive is already waiting, then a queued PING arrives—raises `RuntimeError: Cannot call "send" once a close message has been sent.` at PONG send (`games_multiplayer.py:153`). Both are the same transport-state root cause, not independent failures.

The race is not a double removal, Redis-set absence, deleted room lookup, KeyError, or identity replacement bug. Registry removal uses `pop(..., None)`. Voice cleanup first validates the current connection, and only removes voice ownership when the stored connection UUID matches. Iteration over local recipients uses a snapshot. Production Redis pub/sub is handled by its listener task; the memory preview delivers inline. Both paths use the same Starlette socket state machine.

## Origin comparison against actual previous production image

An offline, no-network container inspected prior image `sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5` without application startup. These hashes match both approved image and deployed production reads:

- `app/api/v1/games_multiplayer.py`: `f28b1d5a28fe339aa49e6174e2c7725644e71c329968cf6a2f9db81b63969bc4`
- `app/core/multiplayer.py`: `9db995789499b7c2a87f4ebb0570e115b611b9dd50031de767047230747bb374`
- `app/core/room_voice.py`: `93b774b9d8d2197af85852c07c4b05884bce02e18eed7b96332ebdb205c94548`

Both runtimes contain Starlette 1.3.1. The same earlier diagnostic matrix was also run on that actual prior image: it reproduces the same failed-receive and failed-PONG exceptions with clean registry/voice cleanup. Evidence is `prior-image-source.json` and `prior-reproduction.json`. An older pre-Chess source baseline also had the unguarded receive loop and disconnect-only catch, but the actual immediately previous immutable image is the stronger origin evidence. The present release did not introduce this transport, voice, room-link, Five Lines, Reader or reconciliation path.

## Isolated tests and impact

Final matrix: **32 scenarios completed, zero harness failures**, 16 scenarios each using memory storage and dedicated real Redis/pub/sub. Five exact receive-state errors and four related already-closed PONG send errors were deliberately induced and retained, not suppressed. Every final scenario ended with registry count 0 and voice count 0. State and expected durable-result assertions passed. Intermediate runs remain in `reproduction.json` and `reproduction-v2.json`; the final harness waits for actual game-state messages rather than counting a voice notification as game initialization.

Required flows covered in both storage modes:

- connect → leave;
- disconnect without leave;
- leave → immediate disconnect;
- refresh/disconnect → reconnect, with PONG;
- new socket for the same player → old socket disconnect, new socket still answers PING (multiple tabs are permitted; there is no automatic UUID replacement);
- room deletion → socket disconnect;
- two voice peers → signal → leave → disconnect;
- two clients → one leaves, other still answers PING;
- two clients → both leave near-simultaneously;
- double voice cleanup and double UUID removal, preserving the other participant;
- forced close during leave, including voice;
- failed pub/sub send while receive waits, followed by PING;
- active Five Lines leave/close: the leaving seat becomes a bot, turn progresses to the remaining human, remaining private hand is visible after reconnect, and an actual legal move receives a newer authoritative action sequence;
- active human Chess leave/close: explicit leave legitimately resigns, winner is recorded, and exactly one result/match is persisted to disposable SQLite;
- reconnect after a deliberately induced transport exception.

Transient disconnect deliberately retains a game seat; its existing serialized `connected` boolean is not recalculated by UUID registry cleanup. This pre-existing presence-model limitation also occurs in no-exception control cases and is not an exception-created ghost connection. Explicit lobby leave removes that player, active Five Lines leave converts only that seat to a disconnected bot, and Chess leave finishes by resignation. A room key can remain until its normal 24-hour TTL even when empty; intentional room retention is not an exception-created resource leak. Tests do not certify unbounded sessions or every possible deployment/network schedule.

No lobby/Five Lines error scenario writes durable matches. Chess explicit resignation produces the single expected match/result; the exception follows committed state rather than altering or repeating rating finalization. QA users remain unchanged. Production counts remain movies 47261, users 10, game_scores 9, multiplayer_matches 21, support_contributions 5, movie_requests 34, chess_results 0, chess_ratings 0. The original UI harness diverted all gameplay mutations to loopback, so its exception could not modify production durable data. SQLite tests establish the causal transport/cleanup behavior, not PostgreSQL concurrency certification; existing release tests cover that separate contract.

## Read-only production evidence

Final inspection at 2026-10-12T15:08:44.333Z: all seven exact container/image identities equal the previously accepted final gate. Six healthchecks are healthy, cloudflared is running without a healthcheck, all restart counts are 0. API `/health` is 200; Redis is PONG. Source hashes match reviewed source; revision remains c12. Schema hash remains `2bbc746660290aaca1a8040b842a0f7f72e81398cbc3ccc551bc0414bdd4d420`.

A bounded read-only Redis SCAN/GET/TTL aggregate check found 0 room keys and 0 voice keys, hence no duplicate-player room entries, orphan voice keys, expired voice entries, or invalid room TTLs at that instant. No room identifiers, hidden hands or personal data were output. An external process cannot directly inspect the production API's in-memory socket registry without instrumentation; production registry emptiness is not claimed from a fresh Python process. Registry correctness is demonstrated by the isolated direct tests.

Available Docker service logs from frontend start `2026-10-12T14:31:45.899895617Z` contain 0 instances of the exact receive-state exception and 0 recorded HTTP 5xx. Six cloudflared error lines are three paired client-request cancellations during earlier QA navigation; one broad diagnostic match is an INFO worker `already_running` result, not a worker failure. These are retained in sanitized `production-readonly.json`, not silently dropped. No PostgreSQL/Redis/API restart or health degradation is observed. Docker logs do not constitute complete Cloudflare-edge telemetry or proof of activity outside the available log retention.

## Smallest safe fix recommendation — NOT applied

Address the transport lifecycle, not game rules or error suppression: terminate when Starlette's application state is disconnected before the next receive, and handle the specific already-closed condition at transport-only sends (including PONG and validation responses). Preserve the existing `finally` owner/UUID cleanup and let unrelated RuntimeErrors propagate. Do not add a blanket `except RuntimeError: pass` around room actions or database finalization. Add regressions for failed outgoing broadcast before receive, failure while receive waits, explicit leave/voice cleanup, concurrent peers and repeat cleanup.

This would improve disconnect robustness and remove genuine lifecycle exceptions rather than merely filtering logs. The evidence does not require rolling back the healthy current release: the previous image contains the identical bug and reproduces it. No optional fix is implemented or deployed by this investigation. Final release sign-off remains incomplete until outstanding smoke checks and a separately authorized fresh continuous observation complete.

## Changed files and cleanup

Only investigation helpers/evidence and this report were added/edited: `investigate-ws-production.cjs`, `ws-investigation/reproduce.py`, `prior-image-source.py`, `redis-readonly.py`, sanitized evidence JSON/excerpt, and this document. Application source, release gates, nginx, Compose production definition and image payloads were not modified. Unrelated dirty-tree work remains preserved.

The two task-labeled diagnostic containers and dedicated internal QA network were removed only after checking exact names, labels, mounts and network membership. They had no production network, exposed ports, PostgreSQL connection or production volume. Disposable in-memory SQLite/Redis state is intentionally discarded and is not recoverable; diagnostic outputs and scripts are retained for reproduction. No production service or prior backup/disposable restore resource was a cleanup target. Formal ten-minute observation was not started. Stop here for separate authorization.
