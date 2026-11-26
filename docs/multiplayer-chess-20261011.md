# Multiplayer upgrade — 11 October 2026

Latest verification: [final release-readiness report](multiplayer-final-readiness-20261011.md). The backend blocker below is now resolved; earlier results in this document are historical. No production deployment. Physical-device and public-network verification remain outstanding.

EXISTING_GAMES_BEFORE: 23
NEW_GAMES_ADDED: 1 (Chess)
TOTAL_GAMES_AFTER: 24
TOTAL_GAMES: 24
PRODUCTION_DEPLOYED: NO

The user corrected the earlier assumptions: **existing 23 games**, **TOTAL_GAMES = 24**. Those values govern this task; historical release reports are preserved rather than rewritten. No existing game will be removed, renamed, disabled or replaced.

## Exact starting registry, in catalogue order

1. farm-build — Farm & Build — /games/farm-build
2. bubble-shooter — Bubble Shooter — /games/bubble-shooter
3. fruit-merge — Fruit Merge — /games/fruit-merge
4. color-sort — Color Sort — /games/color-sort
5. pixel-art — Pixel Art Puzzle — /games/pixel-art
6. block-key — Block & Key Puzzle — /games/block-key
7. snake — Classic Snake — /games/snake
8. neon-lane — Neon Lane — /games/neon-lane
9. tower-drop — Tower Drop — /games/tower-drop
10. orbit-escape — Orbit Escape — /games/orbit-escape
11. color-rush — Color Rush — /games/color-rush
12. meteor-defender — Meteor Defender — /games/meteor-defender
13. bridge-runner — Bridge Runner — /games/bridge-runner
14. memory-blitz — Memory Blitz — /games/memory-blitz
15. gravity-flip — Gravity Flip — /games/gravity-flip
16. number-merge-rush — Number Merge Rush — /games/number-merge-rush
17. laser-maze — Laser Maze — /games/laser-maze
18. movie-rush — Movie Rush — /games/movie-rush
19. cine-guess — CineGuess OTT — /games/cine-guess
20. property-empire — Property Empire — /games/property-empire
21. five-lines — Five Lines — /games/five-lines
22. color-clash — Color Clash — /games/color-clash
23. reverse-chaos — Reverse Chaos — /games/reverse-chaos

The additional entry relative to the old 18-arcade + four-tabletop assumption is **CineGuess OTT**. `docs/games-local-readiness.md` records the original 18 games; `docs/cineguess-production-release.md` records CineGuess bringing that set to 19. Adding the four existing tabletop entries yields 23. This is a historical count mismatch, not a duplicate or a game to remove.

Full pre-edit metadata, including descriptions/colors/indexes, is saved in `tmp/multiplayer-20261011/baseline/registry.json`. Scoped pre-edit source copies are alongside it. No AGENTS.md was found in project/ancestor or relevant source directories. Existing dirty work, including Reader's Corner, SEO and previous upgrades, remains unrelated and must be preserved.

## Implementation and validation plan

1. Five Lines: immediate server-validated target actions, always-present compact two-row hand, preserve existing card/chip animations and hidden-hand masking.
2. Shared room links: code-only URL, authenticated room resolution/login return, copy/share/WhatsApp, explicit unavailable/full errors.
3. Opt-in room-authorized WebRTC audio/signaling; separate microphone/incoming controls, room lifecycle cleanup and STUN/TURN configuration. Synthetic audio does not certify physical devices or TURN internet traversal.
4. Server-authoritative Chess using a tested rules dependency, five clocks, deterministic bounded AI, original SVG board/pieces, ratings/stats/history in atomic idempotent transactions and a new migration.
5. Focused security/rules tests, isolated browser matches/audio, responsive checks, full frontend/backend suites, migration test and build. No production mutations, scores, notifications, migrations, services or TURN configuration changes.

## Implemented player-facing changes

### Five Lines

Selecting a card then a legal square immediately submits the existing server-validated action. There is no ordinary move-confirmation dialog. The authoritative action revision prevents repeat submissions while awaiting acknowledgement. The hand is always mounted in the main layout, with four columns and two compact rows on phones; selected/blocked cards and tactical/exchange controls remain explicit. Existing suited artwork, replacement-card motion, chip impacts, removal motion, protected sequences and enlarged-board behavior are preserved. Other hands/deck are still masked by the server.

### Room links and authentication

All five room games share code-only `/games/join?code=ABC234` links. The authenticated resolver identifies the correct game without exposing board/hand state. Invalid, missing/expired, full and started rooms have explicit responses; existing human members can reconnect. Copy code, copy link, selectable clipboard fallback, native Web Share payload and WhatsApp URL are provided. No password, cookie, token or hidden room state is embedded in URLs. WhatsApp is a link only; QA did not send messages.

The only authentication edit is a narrowly validated room-invite return destination in `frontend/src/pages/Auth.jsx`. It preserves ordinary user/admin routing but lets an admin return to an authenticated room invite rather than being sent to `/admin`. Existing authentication/session enforcement is unchanged.

### Optional room audio

No microphone request is made until Enable voice. Browser-to-browser WebRTC carries audio; authenticated room WebSockets carry bounded offer/answer/ICE and small status messages. Only current human room members who opt in can signal peers. Sender/connection identities are assigned by the server, removed members are pruned, and SDP/audio is not persisted in the database or Redis room state. Redis pubsub forwards signaling; short-lived Redis metadata tracks voice presence only.

Microphone mute and incoming-audio mute are independent. Speaking, microphone-muted, voice-off and reconnecting statuses are visible. Voice remains mounted through lobby, match and results; reconnect rebuilds peers. Leave/unmount/fatal authorization errors stop tracks, close peer connections, pause audio, close the analyser context and clear timers/requests. Permission denial leaves the game usable.

Optional server settings are `VOICE_STUN_URLS`, `VOICE_TURN_URLS`, `VOICE_TURN_SECRET`; no production settings were changed. Authenticated room members receive short-lived HMAC TURN credentials (600 seconds), not the server secret. Clients refresh configuration before expiry. A mesh is appropriate for the existing small rooms; only two simultaneous audio participants were tested. Six-player voice mesh capacity and real TURN connectivity are NOT certified.

### Chess, rules and results

`/games/chess` is the new 24th entry, not a replacement. The board and six piece forms are original SVG/code-native artwork. Legal targets, distinct capture rings, selection, last move, check status, move history, piece translations/castling, capture fade, promotion choices, flipping and reduced motion are implemented. Local pieces normally appear at the bottom. Touch/click and roving arrow/Space/Enter keyboard controls work; optional desktop drag-and-drop was not added. Illegal target taps preserve the current selection. Promotion/resignation dialogs are portalled outside the disabled gameplay fieldset so cancellation remains available during disconnects.

The server accepts moves, not client FEN/results/clocks/ratings. `chess==1.11.2` provides standard legality, castling, en passant, promotion, checkmate, stalemate, insufficient material, automatic fivefold/75-move draws and claimable threefold/fifty-move draws. Claimability includes an eligible intended next move under the library contract. Timeout uses the library's material-based insufficient-mating-material check, not an exhaustive fortress/dead-position solver. See [python-chess rules documentation](https://python-chess.readthedocs.io/en/latest/core.html).

Two seats support human matches and unrated Easy/Normal/Hard computers. Easy uses a deterministic legal-move choice, Normal a one-ply material heuristic, Hard bounded three-ply alpha-beta (2,500 nodes). This is intentionally not Stockfish or a claimed grandmaster-strength engine. Host White/Black/Random is server-validated; Random uses secure server randomness.

No Timer and 5/10/30/60 minutes are per-player, with no increment. Server epoch timestamps and Redis state govern clocks; disconnect does not pause them. An atomic Redis transaction stores timed/pending-result rooms in a restart-surviving active index. A room-locking watcher completes timeouts without connected clients and retries pending durable results, with outage backoff. Existing 24-hour room retention remains; No Timer does not promise unlimited room lifetime.

Chess ratings are separate from arcade scores: start 1000, human win +10, loss -5, draw 0, clamped at zero. AI never creates/changes rated stats. Profile games/wins/losses/draws and the leaderboard count rated human matches; match history also includes unrated AI games. A unique server match token, ordered PostgreSQL row locks, one database transaction and retry enforce once-only durable match, participant, rating and before/delta/after audit writes. SQLite fixtures use BEGIN IMMEDIATE; a four-thread duplicate-finalization regression passed. Actual PostgreSQL/multi-worker Redis deployment behavior remains unverified. Repeated distinct friend matches remain rated; no unrequested opponent lockout/Elo substitution was introduced.

## Exact final verification evidence

All tests ran locally. Browser QA used one loopback-only server at `127.0.0.1:5197`, built Vite assets without HMR, isolated SQLite/WAL data, in-memory room fixtures and at most two browser contexts. Fake accounts are `player@local.invalid` and `admin@local.invalid`; no production account or score was used. Contexts/media/requests/browser were closed after checks. The task-owned fixture was stopped afterward; production services were not touched.

- **Focused backend: 117 passed**, 24 existing deprecation warnings, 4.61 seconds. Commands cover `test_chess_rules`, `test_chess_results`, `test_chess_migration`, `test_room_sharing_voice`, `test_multiplayer_upgrade`, `test_games`. Raw log: `tmp/multiplayer-20261011/backend-focused-final.log`.
- **Full frontend: 947 passed, 71 files**, 28.24 seconds, `vitest run --maxWorkers=2`. Raw log: `tmp/multiplayer-20261011/frontend-final-bounded.log`. A preceding default 71-worker attempt had an unrelated Pixel Studio five-second timeout (946 passes); the bounded full rerun changed no tests/timeouts/application logic.
- **Full backend: 670 passed, 1 failed**, 32 existing warnings, 78.47 seconds. No skipped failures or changed unrelated assertions. Raw log: `tmp/multiplayer-20261011/backend-final.log`.
- **Production frontend build: PASS**, 1.20 seconds. Raw log: `tmp/multiplayer-20261011/build-final.log`. Existing React Router ignored-`use client` build warnings remain visible; they were not suppressed.
- **Migration: local SQLite upgrade → downgrade → upgrade PASS**, preserving pre-existing tables. `alembic heads` reports one head, `c11a2026chess`. No production migration ran.
- **Scope: PASS**, `scripts/multiplayer_scope_check.cjs`: exact metadata of the original 23 entries preserved, original game routes retained, Chess appended, 120 snapshotted files byte-for-byte unchanged, only allowlisted original files changed. Evidence: `tmp/multiplayer-20261011/scope.json`. This snapshot check is scoped, not a claim that the entire pre-existing dirty repository is a clean release package.
- **Browser evidence:** `tmp/multiplayer-20261011/browser/results.json`, screenshots and `multiplayer-gameplay.webm`. No unexpected page/console errors or HTTP 5xx in the successful run. Three intentional guest-authentication HTTP 401 errors are recorded separately, not silently discarded.

The exact final browser run has **52 passing checks, zero failed checks, zero unexpected console/page errors and zero HTTP 5xx**. Five Lines completed in 24 human actions including one jack action. The final Edge/browser contexts closed; the owned loopback server (PID 51688, port 5197) was stopped and the listener was confirmed absent. A sandbox-restricted PowerShell health request was denied locally; this was not an application HTTP error and is not counted as a successful health probe. A scoped `git diff --check` also identified existing whitespace in unrelated Pinterest settings; it was preserved rather than edited.

The backend's pre-task `GAMES` dictionary contained 19 arcade scoring entries, not 23. Its scoring/session contract is unchanged; catalogue responses append the existing four room metadata entries and new Chess entry to report 24. Chess cannot submit an arcade score. This distinction explains why raw backend arcade-dictionary length is not the total website game count.

### Browser actions actually exercised

Human Chess completed Fool's Mate with +10/-5 durable results and reconnect-preserved position. Easy AI completed a natural 32-human-move checkmate without rating changes. Normal/Hard/Easy with 10/30/60-minute clocks played legal opening/reply actions and finished by confirmed resignation; those are NOT claims of natural checkmates at every difficulty. No Timer was exercised in the full Easy match. The 5-minute timeout check used a clearly isolated accelerated remaining-time fixture, plus restart/no-connected-client clock regression.

Promotion chose a knight and reached an automatic insufficient-material draw. Native CDP touch cancellation did not select or submit a move. Real touch taps drove Chess and a full Five Lines match without move confirmation. A separate non-touch desktop context exercised Space → ArrowUp → Enter, submitted e2e3 and received the computer reply. Castling/en-passant/repetition/fifty/75-move rules and forged payload rejection were tested at the rules layer; not every special-rule animation was separately filmed in the browser.

Chess and the Five Lines hand were geometry/overflow checked and screenshotted at 320/375/390/430/1440 CSS pixels. Chess rotation to 740×360 and back preserved the ongoing game. Every original game route was loaded at 390px; all four original room games also started six-player fixtures at 390px. This is route/layout regression coverage, NOT a claim that every edition of every preserved game was fully replayed in this task.

Real clipboard code/link contents and the WhatsApp URL were checked. Invite resolution reached all five correct game routes through fixtures; actual guest → admin login → original room return was performed. Native OS share-sheet behavior was not available in headless QA; its payload/fallback has component tests.

Two real RTCPeerConnections exchanged incoming/outgoing audio RTP bytes in isolated contexts using Chromium synthetic microphones, not mocked peer connections. Microphone track enable/disable, remote mute/speaking metadata, incoming HTMLAudio mute/unmute, reconnect, lobby → game → results continuity and stopped/closed media cleanup were checked. The default synthetic microphone produced an intermittent silent speaking-status attempt; that failure is retained in `browser/silent-microphone-attempt.json`. Final speaking checks use an authored deterministic WAV through Chromium's real fake-audio capture path. This validates software signaling/audio processing, not physical microphone/speaker quality.

### Full backend blocker and test isolation

`tests/test_pinterest_security.py::test_pinterest_oauth_state_is_single_use_and_callback_url_is_clean` expects `/admin/pinterest?oauth=failed`; the existing unrelated Pinterest implementation returns `/admin/pinterest?oauth=failed&stage=state_validation`. The assertion remains unchanged. This task did not modify Pinterest application/tests to make the suite green. It requires reconciliation by the owner of that work before a green full-suite release verdict.

Existing OAuth tests lacked their Redis test dependency under isolated execution. `scripts/multiplayer_backend_qa.py` supplies an in-memory atomic getdel/TTL store only to those tests; it does not skip tests or alter application responses. The runner clears notification credentials and guards socket/DNS connections from production/external endpoints. An earlier unguarded attempt inherited local SMTP configuration and was interrupted during SMTP hostname resolution before notification delivery; the final runs use the guard. No production notification was intentionally sent, and there was no production database/Redis mutation.

## Requested status fields (PASS means evidence above, not physical sign-off)

```text
FIVE_LINES_UX_UPGRADE: PASS
ROOM_LINK_SHARING: PASS
VOICE_CHAT: PASS (local two-participant synthetic audio)
CHESS_IMPLEMENTED: PASS
EXISTING_GAMES_BEFORE: 23
NEW_GAMES_ADDED: 1
TOTAL_GAMES_AFTER: 24
TOTAL_GAMES: 24
PRODUCTION_DEPLOYED: NO

NORMAL_MOVE_CONFIRMATION_REMOVED: PASS
MY_HAND_ALWAYS_VISIBLE: PASS
TWO_ROW_HAND: PASS
CARD_SIZE_MOBILE: PASS
HIDDEN_HAND_SECURITY: PASS
FULL_MATCH_COMPLETED: PASS

ROOM_CODE: PASS
DIRECT_JOIN_LINK: PASS
COPY_CODE: PASS
COPY_LINK: PASS
WEB_SHARE: PASS (payload/fallback); native share sheet UNVERIFIED
WHATSAPP_SHARE: PASS (encoded URL); external message sending NOT PERFORMED
LOGIN_RETURN_TO_ROOM: PASS
NO_SECRET_IN_JOIN_URL: PASS

WEBRTC_AUDIO: PASS
WEBSOCKET_SIGNALING: PASS
JOIN_VOICE_OPT_IN: PASS
MIC_MUTE: PASS
MIC_UNMUTE: PASS
INCOMING_AUDIO_MUTE: PASS
INCOMING_AUDIO_UNMUTE: PASS
PLAYER_SPEAKING_STATUS: PASS (deterministic synthetic input)
ROOM_AUTHORIZATION: PASS
LEAVE_CLEANUP: PASS
GAME_CONTINUES_WITHOUT_MIC: PASS
TURN_CONFIGURATION_READY: YES (credential/config tests; relay traversal UNVERIFIED)
TESTED_VOICE_PARTICIPANTS: 2
PHYSICAL_AUDIO_DEVICE_SIGNOFF: NO

ROUTE: /games/chess
PROFESSIONAL_UI: PASS (implemented, visually inspected; subjective quality not rated)
SERVER_AUTHORITATIVE_RULES: PASS
HUMAN_VS_HUMAN: PASS
VS_COMPUTER: PASS
RECONNECT: PASS
STANDARD_RULES: PASS
CASTLING: PASS (rules)
EN_PASSANT: PASS (rules)
PROMOTION: PASS
CHECKMATE: PASS
STALEMATE: PASS (rules)
DRAW_RULES: PASS
RESIGN: PASS
DRAW_OFFER: PASS (rules)
5_MIN: PASS
10_MIN: PASS
30_MIN: PASS
60_MIN: PASS
NO_TIMER: PASS
SERVER_AUTHORITATIVE_CLOCKS: PASS
TIMEOUT: PASS

INITIAL_RATING: 1000
WIN_DELTA: +10
LOSS_DELTA: -5
DRAW_DELTA: 0
NEW_PLAYER_RATING: PASS
WIN_RATING_UPDATE: PASS
LOSS_RATING_UPDATE: PASS
DRAW_RATING_UPDATE: PASS
AI_MATCH_UNRATED: PASS
DUPLICATE_AWARD_BLOCKED: PASS (including SQLite concurrency)
SERVER_AUTHORITATIVE_RATING: PASS
GAMES_PLAYED: PASS (rated human stats)
WINS: PASS
LOSSES: PASS
DRAWS: PASS
RATING_LEADERBOARD: PASS

320PX: PASS
375PX: PASS
390PX: PASS
430PX: PASS
DESKTOP_1440: PASS
HORIZONTAL_OVERFLOW: NO (checked scenes)
ROOM_LINK_AUTH_BYPASS: NO
UNAUTHORIZED_VOICE_SIGNALING: NO
CHESS_ILLEGAL_MOVE_ACCEPTED: NO
CLOCK_CLIENT_MANIPULATION_POSSIBLE: NO (tested forged payloads)
RATING_CLIENT_MANIPULATION_POSSIBLE: NO (tested forged payloads)
HIDDEN_CARD_DATA_LEAK: NO (tested masked states)

NEW_MIGRATION_REQUIRED: YES
MIGRATION_REVISION: c11a2026chess
ALEMBIC_HEADS: c11a2026chess (one local head)
MIGRATION_LOCAL_TEST: PASS
BACKEND_FULL_SUITE: FAIL — 670 passed, 1 unrelated Pinterest assertion
FRONTEND_FULL_SUITE: PASS — 947 tests
MULTIPLAYER_SUITE: PASS (included in 117 focused backend checks)
GAMES_SUITE: PASS (included in focused backend/full frontend checks)
PRODUCTION_BUILD: PASS
EXISTING_23_GAMES_BROKEN: NO observed; routes/metadata/tests preserved, not exhaustive replay
EXISTING_OTTTRACKER_FEATURES_INTENTIONALLY_CHANGED: NO
UNRELATED_FILES_MODIFIED: NO (scoped Auth invite-return dependency explained above)

FIVE_LINES_GENUINELY_IMPROVED: YES
ROOM_LINKS_READY: YES (physical native-sharing checks outstanding)
VOICE_READY_FOR_PRODUCTION_REVIEW: NO (physical devices/TURN/mesh checks outstanding)
CHESS_GENUINELY_PLAYABLE: YES
ALL_CHESS_TIME_MODES_AVAILABLE: YES
CHESS_RATING_SYSTEM_COMPLETE: YES (implemented/tested locally; PostgreSQL verification outstanding)
TOTAL_GAMES_NOW_24: YES
READY_FOR_PRODUCTION_REVIEW: NO
```

## Changed/new files attributable to this task

Backend implementation:

- `app/core/games/chess_game.py` (new)
- `app/core/games/__init__.py`
- `app/core/multiplayer.py`
- `app/core/room_voice.py` (new)
- `app/api/v1/games_multiplayer.py`
- `app/api/v1/games.py`
- `app/config/settings.py`
- `app/models/chess.py` (new)
- `app/models/__init__.py`
- `app/services/chess_results.py` (new)
- `alembic/versions/c11a2026chess_chess_ratings.py` (new)
- `requirements.txt`

Frontend implementation:

- `frontend/src/games/FiveLines.jsx`
- `frontend/src/games/five-lines-hand.css` (new)
- `frontend/src/games/RoomGame.jsx`
- `frontend/src/games/useMultiplayer.js`
- `frontend/src/games/roomLinks.js` (new)
- `frontend/src/games/RoomJoin.jsx` (new)
- `frontend/src/games/RoomShare.jsx` (new)
- `frontend/src/games/RoomVoice.jsx` (new)
- `frontend/src/games/useRoomVoice.js` (new)
- `frontend/src/games/room-controls.css` (new)
- `frontend/src/games/Chess.jsx` (new)
- `frontend/src/games/ChessArt.jsx` (new original SVG artwork)
- `frontend/src/games/chess.css` (new)
- `frontend/src/games/catalogue.js`
- `frontend/src/games/GameArt.jsx`
- `frontend/src/pages/Games.jsx`
- `frontend/src/pages/Auth.jsx` (strict invite-return dependency)
- `frontend/src/app/App.jsx`

Tests/documentation/helpers:

- `tests/test_chess_rules.py`, `tests/test_chess_results.py`, `tests/test_chess_migration.py`, `tests/test_room_sharing_voice.py` (new)
- `tests/test_multiplayer_upgrade.py`, `tests/test_games.py`
- `frontend/src/games/Chess.test.jsx`, `FiveLines.test.jsx`, `roomLinks.test.js`, `roomLoginReturn.test.js`, `RoomShare.test.jsx`, `useRoomVoice.test.jsx` (new, same games directory)
- `frontend/src/games/multiplayer.test.jsx`, `gameLogic.test.jsx`
- `frontend/src/pages/Games.test.jsx`
- `scripts/multiplayer_test_store.py` (existing fixture helper extended)
- `scripts/multiplayer_release_preview.py`, `multiplayer_release_qa.cjs`, `multiplayer_backend_qa.py`, `multiplayer_scope_check.cjs`, `chess_qa_plan.py` (new, same scripts directory)
- `docs/multiplayer-chess-20261011.md`

`requirements.txt` was UTF-16LE/BOM and was mechanically normalized to UTF-8 so the dependency could be patched; decoded contents differ only by the pinned Chess dependency and its license comment, confirmed by scope check. [The pinned package metadata](https://pypi.org/project/chess/) identifies GPL-3.0-or-later. Review applicable distribution/license obligations before packaging an API image; no paid/external AI API was added.

## Screenshots and recording

Artifacts under `tmp/multiplayer-20261011/browser/`:

- `chess-320.png`, `chess-375.png`, `chess-390.png`, `chess-430.png`, `chess-1440.png`
- `chess-desktop-keyboard.png`
- `five-lines-hand-320.png`, `five-lines-hand-375.png`, `five-lines-hand-390.png`, `five-lines-hand-430.png`, `five-lines-hand-1440.png`
- `property-empire-six-player.png`, `five-lines-six-player.png`, `color-clash-six-player.png`, `reverse-chaos-six-player.png`
- `multiplayer-gameplay.webm` (the successful QA host recording; not physical-device footage)
- `results.json` (structured actual checks and cleanup)

Historical `failure.png`/random videos in the same QA directory are debugging artifacts, NOT final sign-off screenshots.

## Required future release scope — no deployment performed

This is **NOT frontend-only**. A future authorized release needs reconciled frontend assets, the API implementation, the pinned Python dependency, and the two new Chess tables/migration. Workers, game rules of the old games, production database contents, networks/volumes, Cloudflare and SEO configuration are not changes in this task. Voice server settings are optional but a working TURN service is necessary to verify restrictive-network audio paths.

The new migration descends from the existing local Reader's Corner revision `c10a2026read`. Before any future deployment, compare the actual production head and reconcile that chain; blindly running `alembic upgrade head` could apply unrelated pending migrations. Do not deploy the entire dirty tree or a generic locally built image as if unrelated changes had been approved. No exact production candidate/image was built or promoted here.

## Outstanding physical/browser checks

Until a person performs these, Android/iPhone/Safari/WebKit sign-off is **NO**:

1. On an authorized secure staging origin, use two isolated test accounts on Android Chrome and iPhone Safari. Test an invite while logged out, login return, clipboard-denied fallback, native share sheet and WhatsApp compose; do not actually send messages unless explicitly authorized.
2. In Five Lines, check 320–430px portrait and phone landscape, two-row hand, normal/jack/remove/exchange actions, chip/replacement animations, restart/reconnect and enlarged-board accuracy. Confirm no opponent hand/deck is visible.
3. In Chess, tap/keyboard where available, flip, capture, castling, en passant and all four promotions. Rotate during movement; dismiss promotion/resignation after disconnect. Verify reduced motion, browser bars, scrolling, accessible labels and result/history panels.
4. Start each clock mode, background/disconnect a player and confirm the server clock continues. Use isolated fixtures for timeout/draw checks; verify durable ratings change once after reconnect and remain unchanged against AI.
5. Confirm no microphone prompt before opt-in. Allow/deny permission, mute/unmute microphone and incoming audio independently, speaking indicators, Bluetooth/headphone routing, interruption/background/lock-screen behavior, leaving/kicking and mic indicator shutdown. Check intelligible real audio and echo with physical speakers/microphones.
6. Use different networks and restrictive NAT. Verify STUN direct and forced TURN relay paths with short-lived credentials, expiry/refresh and reconnect. Test 4–6 human voice participants with bounded resources; do not infer mesh capacity from two-user synthetic tests.
7. Run PostgreSQL concurrency and multi-worker Redis/pubsub/restart checks in disposable staging infrastructure, not the original production stack/database.

No game was removed, renamed, disabled or replaced to satisfy the count. No unsupported quality rating or physical-device sign-off is claimed.
