# Multiplayer + Chess final release-readiness — 11 October 2026

Software/staging verification passed. **Do not deploy yet:** physical Android/iPhone checks, public-network TURN validation, and exact candidate packaging/startup verification remain outstanding. The user will perform physical checks and confirmed API images stay only on infrastructure they control. No production writes, migrations, scores, notifications or deployment occurred.

## Required status

```text
BACKEND_FULL_SUITE: PASS — 674 tests, 33 warnings
FRONTEND_FULL_SUITE: PASS — 951 tests, 72 files
MULTIPLAYER_SUITE: PASS — included in focused 118-test run
GAMES_SUITE: PASS — included in focused 118-test run
PRODUCTION_BUILD: PASS
PINTEREST_BLOCKER_RESOLVED: YES
PRODUCTION_ALEMBIC_HEAD: f1a4c8d20501
CHESS_TARGET_REVISION: c11a2026chess
MIGRATION_CHAIN_SAFE: YES — explicit Chess target only, not generic head
UNRELATED_MIGRATIONS_WOULD_APPLY: NO — explicit target; YES with forbidden generic head
POSTGRESQL_CHESS_CONCURRENCY: PASS
DUPLICATE_RATING_AWARD: NO — observed in tested concurrent scenarios
MULTI_WORKER_REDIS: PASS — two actual API processes
CROSS_WORKER_RECONNECT: PASS
CHESS_CLOCK_MULTI_WORKER: PASS
TURN_DIRECT_TEST: PASS — local direct connection plus STUN discovery
TURN_RELAY_TEST: PASS — forced TCP relay, two participants, actual RTP
TURN_CREDENTIAL_REFRESH: PASS — accelerated client refresh, real refreshed credentials
VOICE_2_PARTICIPANTS: PASS — synthetic microphone, direct
VOICE_4_PARTICIPANTS: PASS — synthetic microphone, direct
VOICE_6_PARTICIPANTS: PASS — synthetic microphone, direct
MAX_VERIFIED_VOICE_PARTICIPANTS: 6 direct; 2 forced relay
PHYSICAL_ANDROID: UNVERIFIED — user will perform
PHYSICAL_IPHONE_SAFARI: UNVERIFIED — user will perform
REAL_MICROPHONE_AUDIO: UNVERIFIED
REAL_SPEAKER_AUDIO: UNVERIFIED
CHESS_DEPENDENCY_LICENSE_REVIEWED: YES
REQUIRED_LICENSE_ACTIONS: retain source/license/notices; verify eventual image
TOTAL_GAMES: 24
EXISTING_GAMES_BEFORE: 23
NEW_GAMES_ADDED: 1
ALL_RELEASE_BLOCKERS_RESOLVED: NO
READY_FOR_PRODUCTION_DEPLOYMENT: NO
PRODUCTION_DEPLOYED: NO
```

All original 23 registry entries/routes remain preserved; Chess is entry 24. CineGuess accounted for the earlier unexpected extra entry. The scope check retained 120 baseline files byte-for-byte. No artwork, gameplay, SEO, existing editions or games were removed.

## Blocker investigation and repairs

Pinterest's staged failure redirects are already deployed and covered by newer exchange tests. Read-only production inspection confirmed `&stage=` in the deployed callback. Four outdated security assertions were reconciled with `state_validation`/`missing_params`; single-use state and no-code/state-leak assertions remain. Application OAuth behavior was not changed or rolled back.

Production's actual database revision and image head remain `f1a4c8d20501`. The previous local path routed Chess through unrelated pending Reader migration `c10a2026read`. The **unapplied** Chess migration now branches directly from production revision; a no-op merge `c12a2026merge` preserves the independent Reader branch and one local head. Applied migration history was not edited.

Safe production-to-Chess path: `f1a4c8d20501 → c11a2026chess`, with no intermediate revisions. Local generic head is `c12a2026merge`; **`alembic upgrade head` would also apply Reader and is forbidden for this release**. The existing deployed API startup uses generic head. An unapplied, read-only-resolved Compose override at `ops/chess-readiness-20261011/migration-command.override.yml` changes only API startup to explicit `alembic upgrade c11a2026chess`, retaining its uvicorn flags. Future deployment must re-read the actual revision and use the verified targeted startup; no Compose deployment was performed.

Actual PostgreSQL migration testing found missing server timestamp defaults that metadata-created tables had masked. Chess migration defaults were fixed; a regression inserts through the actual migrated schema. Disposable upgrade/downgrade/re-upgrade passed and added only Chess tables, not Reader tables.

Voice status previously could report connected before media peers connected. It now derives connecting/reconnecting/connected from all actual peer connections; a focused regression covers failed-peer status and heartbeat recovery without falsely declaring success. No voice UI redesign or new feature was added.

## Actual isolated runtime checks

Real PostgreSQL tests used disposable tmpfs storage, not production: eight simultaneous finalizations of one match produced exactly one result, one match audit, two participant rows and one rating award per player. Ordered row-lock blocking, separate concurrent matches sharing a player, draws and unrated computer matches passed. Ratings matched +10/-5/0 and no lost updates were observed.

Two real API processes used disposable PostgreSQL and Redis with real pubsub/session authentication. No-client Chess timeout and indexed pending-result retry finalized exactly once, cleaned the active index and preserved expected ratings. The pending-result fixture used a documented three-second gate; it was not a claim of complete database outage/failover testing.

Sequential 2/4/6-participant browser runs used isolated Edge contexts and synthetic audio. All peers exchanged actual RTP across the two API workers. Microphone mute, incoming audio mute, speaking status, cross-worker reconnect, host kick and leave cleanup passed. Six participants established 30 endpoint peer connections (15 pairs). Every context/track/connection closed afterward. No unexpected console errors or HTTP 5xx occurred in the final clean run.

Six-participant measurement: approximately 18.42 aggregate browser CPU seconds over the short scenario, host JS heap 8.13 MB and sampled animation-frame response 0.2 ms. Four-participant CPU 6.53 seconds; two-participant CPU 3.68 seconds. These are bounded desktop synthetic checks, **not sustained mobile capacity guarantees or a long soak**. Six-party relay remains unverified.

A disposable coturn service accepted actual HMAC credentials. Two browsers forced relay, selected relay candidates over TCP and exchanged RTP. Accelerating only the client refresh interval from eight minutes to five seconds produced a later-expiring credential, applied it to peer configuration, and retained relay/reconnect. Server credential lifetime remained 600 seconds. A deliberately expired timestamp credential was rejected with expected 401 authentication errors; secrets were not returned to the client.

Initial relay runs failed: advertising loopback as the relay address was invalid for the container bind; the subsequent UDP-only Windows Docker path gathered no relay candidates within ten seconds. Both attempts remain recorded, not suppressed. Correct container relay addressing and staging TCP fallback yielded the clean passing run. A fresh UDP STUN-only endpoint produced a server-reflexive candidate and successful direct data-channel traffic; the selected direct pair may use host candidates. **Public internet NAT traversal, production TURN, TLS relay and UDP relay are not signed off.** No production TURN configuration was changed.

## Test evidence

Evidence directory: `tmp/multiplayer-final-20261011/`.

- `backend.log`: 674 passed, 33 warnings, 77.98 seconds; guarded against external/production writes.
- `frontend.log`: 951 passed across 72 files, 29.06 seconds, bounded workers.
- `focused.log`: 118 passed, 25 warnings, 4.59 seconds; Chess rules/results/migrations, room sharing/voice, multiplayer and games.
- `build.log`: production build passed. Existing React Router module-directive warnings remain warnings, not hidden failures.
- `postgres.json`, `worker-clocks.json`, `migration-plan.json`: actual database/concurrency/workers and safe graph evidence.
- `voice-mesh.json`, `voice-relay.json`, `voice-final.log`, `relay-final.log`: clean mesh/relay/refresh evidence.
- `turn-probe.json`, `stun-direct.json`: actual relay/expired credential and STUN discovery; expected negative authentication errors are explicitly recorded.
- `voice-mesh-first-attempt.json`, `voice-mesh-second-attempt.json`: failed attempts retained for diagnosis.
- `license.json`: installed pinned dependency, source/license presence and license hash.

Earlier game interaction screenshots/recording remain in `tmp/multiplayer-20261011/browser/`, including `multiplayer-gameplay.webm`; these are emulated browser evidence, not physical-device screenshots. Existing unrelated work was preserved, so increases in full-suite counts are not attributed solely to these repairs.

## Changed files in this final pass

- `tests/test_pinterest_security.py`
- `alembic/versions/c11a2026chess_chess_ratings.py`
- `alembic/versions/c12a2026merge_reader_chess.py`
- `tests/test_chess_migration.py`
- `frontend/src/games/useRoomVoice.js`
- `frontend/src/games/useRoomVoice.test.jsx`
- `scripts/chess_postgres_release_qa.py`
- `scripts/multiplayer_staging_worker.py`
- `scripts/multiplayer_voice_release_qa.cjs`
- `scripts/chess_worker_clock_qa.py`
- `scripts/turn_probe_release_qa.cjs`
- `scripts/stun_direct_release_qa.cjs`
- `scripts/chess_migration_plan.py`
- `ops/chess-readiness-20261011/migration-command.override.yml` — unapplied
- `docs/chess-dependency-license-20261011.md`
- This report and the historical implementation report's latest-verification link.

The release requires **API + frontend**, not frontend-only. Prepare a scoped candidate from the reviewed multiplayer/Chess payload, retaining current production SEO/mobile fixes; do not package the whole unrelated dirty tree. Verify candidate dependency notices and targeted API startup before authorizing deployment. See [dependency packaging review](chess-dependency-license-20261011.md); reviewed is not legal-compliance certification.

## Production preservation and cleanup

Final read-only inspection: all original services remained running, with zero restarts and start times on 9 October. API revision still `f1a4c8d20501`.

```text
API:      sha256:d15aad0d72dc1e184d774dcb92dbf02df87b0f0e1e7bd5320fa98be2242d0142
Frontend: sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1
Database: sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20
Redis:    sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2
```

Only the two task-owned QA API workers and four running, ownership-label-verified QA containers were stopped. The earlier QA TURN container was already stopped. Ports 5198/5199 no longer had listeners. Containers were not pruned/deleted; disposable PostgreSQL tmpfs test data was discarded on stop, with evidence retained. Production database volumes, workers, networks, configuration and services were untouched.

## Physical Android/iPhone checklist — outstanding

Use isolated test accounts and a staging deployment; do not submit production scores or send notifications. Record device, OS, browser, date, network and pass/fail evidence. The user has volunteered to perform these checks.

1. Android Chrome and actual iPhone Safari: 320/390/430-equivalent portrait where available; small-phone landscape; rotate during play. Check no clipped board, cards, dialogs or controls and usable normal page scrolling.
2. Open/copy/share/join each multiplayer room link, including signed-out return and invalid/expired links; confirm no token leakage.
3. Five Lines: select/place a normal card and jack, cancel, scroll the hand and rotate. Confirm one placement per tap and preserved rules.
4. Chess: human and computer moves, castling/promotion where applicable, timer, resignation/draw, reconnect during movement and completed-result display. Check no duplicate rating award using staging accounts.
5. Two actual phones: permit microphone, hear intelligible remote audio through speakers/headphones, toggle microphone and incoming mute, verify speaking indicator. Test denial and later permission recovery.
6. With available devices, repeat four/six-player mesh; document heat, battery, sustained audio, responsiveness and disconnect/rejoin/kick cleanup. Do not infer six-phone success from desktop emulation.
7. Test different networks (Wi-Fi/mobile data), forced relay on the staging TURN service, credential refresh and network change/background-return. Record Safari autoplay/permission behavior and route failures; public-network verification remains open until observed.
8. Leaving the room must stop microphone use and audio, including navigation/fullscreen/background transitions. Record any failure before release authorization.

No Android, iPhone, Safari, physical microphone or speaker sign-off is claimed.
