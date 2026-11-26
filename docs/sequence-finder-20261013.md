# Sequence Finder — local Game #25 candidate

13 October 2026. Implemented and validated locally only. Production remains frozen; no Docker commands, deployments, migrations, production queries, restarts, notifications, or production gameplay mutations were performed.

## Player experience and rules

Sequence Finder has a free, signed-out single-player practice mode and an authenticated private multiplayer mode. Memorize numbered cards, wait while they hide and count down 3 → 2 → 1 → GO, then uncover 1, 2, 3… Correct cards stay revealed and the same player continues. A miss is marked with an X and a written status, reveals the board for 2.5 seconds, blocks input, and passes the multiplayer turn.

- Easy: 6 cards, 6-second preview, stationary board, successful progress retained after a miss.
- Normal: 10 cards, 4-second preview, stationary board, successful progress retained after a miss.
- Hard: 16 cards, 3-second preview; a miss resets the sequence to 1, followed by four adjacent card-slide events.
- Expert: 20 cards, 2-second preview; the same reset behavior, plus one adjacent slide after five seconds of active play.

Easy/Normal use cooperative accumulated sequence progress with a competitive finisher: whoever finds the last required card wins. Hard/Expert require a complete uninterrupted run from 1 after each reset. The four slide events may move the same physical card more than once; they are not four guaranteed distinct cards or a full random permutation.

Movement uses one adjacent card and an empty slot at a time. Other cards remain stationary, trajectories do not cross, and IDs follow the cards. Both server and client lock card actions during movement/reveal/countdown. Transform-only animation uses authoritative movement timestamps so delayed or reconnecting clients can join the slide. Reduced motion and the shared motion-effects toggle remove animation without changing the rules. Normal page scrolling/browser zoom remains available; there is no new overflow-hiding workaround.

The UI/UX and UI Styling skills informed scoped theme tokens, original vector card art, flip/depth effects, non-color-only feedback, native buttons, visible focus, keyboard arrows/Enter, touch cancellation, readable status/progress, and reduced motion. Existing game graphics were not replaced.

## Scoring and persistence

Both modes are unranked. Neither calls the existing arcade session/score submission API or changes Chess ratings. Solo completion points are:

`tier base + round(500 / (1 + mistakes) + 500 / (1 + elapsedSeconds / 30))`

Bases are 1,000 / 3,000 / 6,000 / 10,000. Completion is required; each tier's maximum bonus is 1,000, so an easier tier cannot exceed the next tier's minimum. These are practice points, not comparable ranked records. Future ranking should use server-verified runs and difficulty-separated leaderboards, or a reviewed server-side normalization contract; it must not reuse client-reported practice points as trusted competitive scores.

No schema migration is required. Existing generic multiplayer match/participant tables accept the stable `sequence-finder` key; existing Redis room state stores the private board, and a new namespaced active-room set supports timed phases and AI. Reconnecting to a finished Sequence Finder room does not create a second completion record. Existing generic outcome persistence is reused; extended per-card statistics are available in the room/results, not a new durable statistics table. Room expiration remains the existing 24-hour state TTL.

## Multiplayer and privacy

Two to four seats support human players and optional Easy/Normal/Hard memory AI. All human seats must be ready; changing difficulty resets readiness. Existing room creation, codes, direct links, clipboard, native-share capability, login return, reconnect, voice controls, identity checks, and expiration are reused.

The server owns values, expected value, turn, arrangement, phase/deadlines, mistakes, movement, and winner. Card IDs are random opaque UUIDs, not encoded values. Gameplay accepts only card ID, exact action sequence, and round nonce. Guessed-value/identity fields, stale rounds, repeated sequences, invalid cards, out-of-turn actions and phase-invalid taps are rejected without advancing state. Redis room locks serialize actions and timed movement across API instances. Clients do not randomize multiplayer arrangements.

Public/player-specific/reconnect snapshots omit the values of every face-down card. Authorized preview/reveal/completion phases can disclose all values; successfully found face-up values remain public. Invite HTTP responses contain only game key and room code. Hidden values do not remain in rendered card faces or labels after hiding. As with any memory game, legitimately revealed information can be remembered or recorded; removing hidden values from later payloads does not erase an earlier authorized preview from a user's memory or recording.

AI observes only the authorized preview/reveal calls, retaining approximately 35% / 60% / 85% of observations. It guesses when a remembered identity is unavailable and can lose track of a moving card. Tests deliberately force even Hard AI to forget and make a wrong attempt; it is not a perfect hidden-value oracle. AI actions use the same validated tap path, with visible timed turns.

## Actual validation

- Backend: **177 passed**, including **28 focused Sequence Finder tests**. Scope: all four tiers, preview/hide, full sequence, wrong reveal/reset/turn switch, four-seat/ready guards, duplicate/stale/identity/value injection, old-round replay, serialization/reconnect, HTTP invite privacy, actual broadcast payload masking, 80 Expert moves, all three AI levels, timer storage and completion idempotency. Existing room, voice, Chess, property-name and score contracts also passed.
- Frontend: **766 passed across 46 files**, including **19 focused new tests**. Existing engine simulations, ranked contracts, graphics/components, Chess/Five Lines, room links, voice, camera, touch and route tests passed. Workers were bounded to two; test timeout was 10 seconds for the existing long-running Pixel Studio completion test. No existing game implementation was changed to resolve its earlier concurrency-related timeout.
- Browser: **84 recorded checks passed**, using the production Vite build, two bounded touch-emulated Edge contexts, fake identities, isolated WAL SQLite and memory room storage. **87 WebSocket snapshots** were inspected. Final run: **0 HTTP 5xx**, **0 unexpected console/page errors**. Expected signed-out 401s and intentionally blocked external font requests remain recorded in the results.
- All four solo tiers were completed with correct/wrong feedback, reset, and replay. Multiplayer verified legal continued turns, wrong/reveal/turn pass, finisher winner, rematch, clipboard/code/link, valid open-lobby login return, four-seat layout with two humans/two AIs, and actual two-client synthetic WebRTC opt-in/mute/leave cleanup.
- Hard multiplayer reset slides and Expert live slides were synchronized across two clients; arrangement restoration was checked on browser reload. Moving-phase serialization/privacy restoration is unit-covered; browser reload checks were after slides, not a separate physical in-flight reconnect certification.
- Portrait **320 / 390 / 430**, landscape **740×360**, desktop **1440×900** passed board containment, page-width, readable control and touch-target checks. Smallest measured card target in this run: **63.484 CSS pixels**. Intermediate animation frames were sampled for bounds and overlap. Rotation after movement and reduced-motion Expert play passed.
- All previous 24 routes were checked: the 19 existing solo games were started and received input; the five existing multiplayer setup pages loaded. Existing rules/engine source hashes and all original catalogue metadata are unchanged. These checks do not claim a new end-to-end completion of every existing game edition/multiplayer mode or physical-device certification.
- Production build: **PASS**, 174 modules. Nonfatal existing warnings: React Router module-level `use client` directives and an intentionally external task-owned output directory that Vite does not empty. No dependency was added.

Failures found and retained: the first movement probe exposed DOM reordering that interrupted CSS transitions; stable keyed DOM order and a regression test fixed it. A local login fixture returned 500 because direct route insertion bypassed its disposable database dependency; normal router registration, explicit local SessionLocal and WAL storage fixed the fixture without changing authentication. A catalogue assertion ran before lazy rendering completed; it now waits for the rendered link. An optional media capture initially stopped at the real consent dialog; the successful capture explicitly rejected optional consent. Earlier failure JSONs/video remain in the task evidence, not silently removed.

The pre-existing WebSocket cleanup race was not repaired as part of this task. Voice transport/source was not redesigned. Physical Android/iPhone/Safari, real microphone/speaker audio, real-network TURN traversal, screen-reader certification and mobile hardware frame-rate measurements remain **NOT_VERIFIED**.

## Exact source scope

Runtime files added:

- `app/core/games/sequence_finder.py`
- `frontend/src/games/SequenceFinder.jsx`
- `frontend/src/games/SequenceFinderArt.jsx`
- `frontend/src/games/sequenceFinderEngine.js`
- `frontend/src/games/sequence-finder.css`

Runtime files extended only for registration/integration:

- `app/core/games/__init__.py`
- `app/core/multiplayer.py` — Sequence Finder timer index/ticks, rematch readiness, completion guard; existing game paths preserved.
- `app/api/v1/games.py` — new unranked catalogue item, not a score contract.
- `app/api/v1/games_multiplayer.py` — per-game invite capacity; cleanup/voice lifecycle unchanged.
- `frontend/src/app/App.jsx` — lazy route.
- `frontend/src/games/catalogue.js` — append #25; no ranked score limit.
- `frontend/src/games/GameArt.jsx` — new original vector icon.
- `frontend/src/games/RoomGame.jsx` — Sequence Finder-specific setup, cue and shell branches.
- `frontend/src/games/RoomJoin.jsx` — new allowed invite key.
- `frontend/src/pages/Games.jsx` — new-game-only solo/multiplayer and unranked labels.

Tests added: `tests/test_sequence_finder.py`, `frontend/src/games/SequenceFinder.test.jsx`, `frontend/src/games/sequenceFinderEngine.test.js`.

Existing test expectations extended: `tests/test_games.py`, `tests/test_multiplayer_upgrade.py`, `frontend/src/pages/Games.test.jsx`, `frontend/src/games/gameLogic.test.jsx`. Original six-seat/instant-bot coverage still runs for the original applicable games; new four-seat/timed-bot coverage is separate.

Local-only helpers: `scripts/sequence_finder_preview.py`, `scripts/sequence_finder_browser_qa.cjs`, `scripts/sequence_finder_media.cjs`, `scripts/sequence_finder_scope_check.cjs`.

Evidence: `tmp/sequence-finder-20261013/before.json`, `candidate-scope.json`, `backend-tests.xml`, `frontend-tests.json`, `browser/results.json`, `browser/cleanup.json`, retained failures, and media. The original runtime engines/styles for the previous 24 games remain byte-identical; the changed game-directory files are integration/catalogue/test files listed above.

**This is not authorization to ship the full dirty working tree or its entire QA build.** The build is for local validation. A separate release must reconcile only the Game #25 deltas against the frozen approved production baseline and preserve all newer/unrelated SEO/site work. Expected future scope: API + frontend; no worker replacement, schema migration, or production configuration change. The scoped source manifest includes SHA-256 identities for review.

## Screenshots and recording

Settled preview screenshots:

- [Easy](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/preview-easy.png)
- [Normal](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/preview-normal.png)
- [Hard](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/preview-hard.png)
- [Expert](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/preview-expert.png)
- [Completion](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/solo-completion.png)

Settled multiplayer screenshots:

- [320 portrait](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/multiplayer-stable-320x844.png)
- [390 portrait](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/multiplayer-stable-390x844.png)
- [430 portrait](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/multiplayer-stable-430x844.png)
- [740×360 landscape](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/multiplayer-stable-740x360.png)
- [1440×900 desktop](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/multiplayer-stable-1440x900.png)

[Gameplay recording](C:/Users/anadh/Development/indian-ott-tracker/tmp/sequence-finder-20261013/media/sequence-finder-gameplay.webm). Additional Expert solo, Hard/Expert multiplayer, wrong-reveal and four-seat screenshots are retained under `tmp/sequence-finder-20261013/browser/`.

## Requested final fields

GAME_NAME: Sequence Finder  
GAME_KEY: sequence-finder  
TOTAL_GAMES_BEFORE: 24  
TOTAL_GAMES_AFTER: 25  
ALL_PREVIOUS_24_PRESERVED: YES  
SINGLE_PLAYER: PASS  
MULTIPLAYER: PASS  
MULTIPLAYER_PLAYERS_SUPPORTED: 2–4 human/bot seats; maximum four humans  
AI_SUPPORTED: YES  
AI_DIFFICULTIES: Easy, Normal, Hard  
EASY: PASS  
NORMAL: PASS  
HARD: PASS  
EXPERT: PASS  
HARD_CARD_REPOSITION: PASS  
EXPERT_LIVE_MOVEMENT: PASS  
MOVEMENT_TRACKABLE: PASS (software identity/trajectory checks)  
CARD_OVERLAP_TEST: PASS  
CORRECT_SEQUENCE: PASS  
WRONG_CARD_REVEAL: PASS  
TURN_SWITCH: PASS  
WIN_CONDITION: PASS  
RECONNECT: PASS (scope described above)  
ROOM_LINKS: PASS (native share capability stub; OS sheet not certified)  
VOICE_COMPATIBILITY: PASS (synthetic software checks, not physical audio)  
SERVER_AUTHORITATIVE: PASS  
FACE_DOWN_CARD_VALUES_EXPOSED_TO_CLIENT: NO  
DUPLICATE_ACTION_PROTECTION: PASS  
OUT_OF_TURN_PROTECTION: PASS  
STALE_ACTION_PROTECTION: PASS  
320PX: PASS  
390PX: PASS  
430PX: PASS  
740X360: PASS  
1440X900: PASS  
REDUCED_MOTION: PASS  
BACKEND_TESTS: 177 passed  
FRONTEND_TESTS: 766 passed, 46 files  
FOCUSED_GAME_TESTS: 28 backend + 19 frontend; 84 browser checks  
BUILD: PASS  
MIGRATION_REQUIRED: NO  
MIGRATION_ID: NONE  
PRODUCTION_MODIFIED: NO  
PRODUCTION_DEPLOYED: NO  
KNOWN_LIMITATIONS: unranked; authorized preview can be recorded; physical-device/audio/TURN/accessibility/performance certification outstanding; detailed room statistics use existing TTL, not a new durable stats schema; see validation boundaries above.  
SAFE_TO_PREPARE_SEPARATE_GAME_25_RELEASE: YES — scoped reconciliation and independent release approval still required.

Stop here. Do not deploy.
