# Controlled production release — final sign-off

Software release result: PASS. This sign-off did not deploy, restart, migrate, or alter production. Physical-device certification remains outstanding.

## Evidence and boundaries

Public production GETs and rendered pages passed (23 checks). All 24 catalogue/API entries match the original 23 plus Chess. Exact served JS/CSS bytes match deployed container assets (23 files). Gameplay mutations used isolated SQLite/memory-room fixtures and loopback signaling with those exact production frontend assets; no production scores, ratings, rooms, notifications, requests, or donations were created.

The isolated browser run passed 41 checks, including human Chess move broadcast, all five clock modes with AI replies, Easy/Normal/Hard AI, valid open-lobby login return, clipboard code/link, synthetic two-peer WebRTC, mic/speaker mute and leave cleanup. Native share was capability-stub tested without external sending; it is not an OS share-sheet certification. Chess/Five Lines widths: 320, 390, 430, 740×360 landscape and 1440×900 desktop. Settled card rows, not transient animation transforms, were measured.

Original failures remain retained: a QA-induced image-blocking/network-idle timeout, then two expected guest HTTP 401 responses initially overclassified as unexpected. Source authentication guards and fresh no-cookie 401 responses are recorded in public-smoke-classified.json; original public-smoke.json remains unchanged. CSP-blocked third-party/font requests and deliberately QA-blocked analytics remain listed, not suppressed. No unexpected application browser error or HTTP 5xx was found. Eight exact known cleanup-race occurrences in isolated fixture logs are retained and classified separately; they are not production observation occurrences.

Fresh continuous observation used monotonic time and independent wall timestamps, sampled full identities, health, schema/environment and all seven service logs. No prior observation time was counted. All protected identities/start times/mounts/network aliases and volumes remained unchanged. The existing separately managed discord-bot network member is pinned and accounted for; there is one active OTT Compose stack, with no competing deployment process. All production restart counts stayed zero.

Evidence directory: ops/reconciled-release-20261012/final-signoff-20261012/ — pre-observation.json, pre-observation-error-check.json, browser/results.json, browser/cleanup.json, public-smoke-classified.json, fixture-error-classification.json, observation.json, post-observation.json, completed-controlled-release-baseline.json, final-report.json. Historical partial, failed, comparator and investigation evidence was not overwritten.

## Requested final fields

BASELINE_REVALIDATION: PASS  
API_IMAGE_FINAL: sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d  
FRONTEND_IMAGE_FINAL: sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01  
WORKER_IMAGE_FINAL: sha256:ff7b605966ce4f1797eab38b0306ab6d1026ec9bdc6794bfe8819ea4424432fd  
PRODUCTION_REVISION: c12a2026merge  
SCHEMA_HASH_FINAL: 2bbc746660290aaca1a8040b842a0f7f72e81398cbc3ccc551bc0414bdd4d420  
SCHEMA_UNCHANGED: YES  
ENVIRONMENT_SEMANTIC_HASH_FINAL: e03ad8ae8aac760a7b93df8dfa97b135b73dbd45413511c9eb32ab36657d93ad  
ENVIRONMENT_SEMANTIC_HASH_MATCH: YES  
TOTAL_GAMES: 24  
ALL_EXISTING_23_PRESERVED: YES  
HOMEPAGE: PASS  
NORMAL_SEARCH: PASS  
DEEP_SEARCH: PASS  
ODIYAN_46958: PASS  
CALENDAR: PASS  
REQUEST_MOVIE: PASS  
DONATIONS: PASS  
READER: PASS  
READER_API: PASS  
GAMES_API: PASS  
CHESS_FRONTEND: PASS  
CHESS_BOARD: PASS  
CHESS_5_MIN: PASS  
CHESS_10_MIN: PASS  
CHESS_30_MIN: PASS  
CHESS_60_MIN: PASS  
CHESS_NO_TIMER: PASS  
CHESS_AI_EASY: PASS  
CHESS_AI_NORMAL: PASS  
CHESS_AI_HARD: PASS  
CHESS_AUTH_BOUNDARY: PASS  
FIVE_LINES_FRONTEND: PASS  
FIVE_LINES_CARDS: PASS  
FIVE_LINES_TWO_ROW_HAND: PASS  
FIVE_LINES_NO_CONFIRM: PASS  
FIVE_LINES_RESPONSIVE: PASS  
ROOM_CREATE_JOIN: PASS  
COPY_CODE: PASS  
COPY_LINK: PASS  
INVITE_URL: PASS  
LOGIN_RETURN_OPEN_LOBBY: PASS  
VOICE_CONTROLS: PASS  
MICROPHONE_POLICY: PASS  
OUTGOING_MUTE: PASS  
INCOMING_MUTE: PASS  
VOICE_LEAVE_CLEANUP: PASS  
ANDROID_CHROME_PHYSICAL: NOT_VERIFIED  
IPHONE_SAFARI_PHYSICAL: NOT_VERIFIED  
REAL_MIC_SPEAKER_AUDIO: NOT_VERIFIED  
TURN_REAL_NETWORK_TRAVERSAL: NOT_VERIFIED  
WEBSOCKET_CLASSIFICATION: BENIGN_CLEANUP_RACE  
WEBSOCKET_RELEASE_INTRODUCED: NO  
WEBSOCKET_OCCURRENCES_DURING_OBSERVATION: 0  
OAUTH_OCCURRENCES_DURING_OBSERVATION: 0  
OBSERVATION_START: 2026-10-12T15:55:50.674Z  
OBSERVATION_END: 2026-10-12T16:05:56.045Z  
OBSERVATION_DURATION_SECONDS: 605.3713029  
OBSERVATION_SAMPLE_COUNT: 19  
UNEXPECTED_HTTP_5XX: 0  
UNEXPECTED_RESTARTS: 0  
NEW_UNCLASSIFIED_ERRORS: NONE  
API_HEALTH_FINAL: healthy  
FRONTEND_HEALTH_FINAL: healthy  
POSTGRES_HEALTH_FINAL: healthy  
REDIS_HEALTH_FINAL: healthy / PONG  
WORKER_HEALTH_FINAL: healthy  
BEAT_HEALTH_FINAL: healthy  
CLOUDFLARED_FINAL: running (no configured healthcheck)  
PRE_OBSERVATION_MOVIES: 47261  
FINAL_MOVIES: 47261  
PRE_OBSERVATION_USERS: 10  
FINAL_USERS: 10  
PRE_OBSERVATION_GAME_SCORES: 9  
FINAL_GAME_SCORES: 9  
PRE_OBSERVATION_MULTIPLAYER_MATCHES: 21  
FINAL_MULTIPLAYER_MATCHES: 21  
PRE_OBSERVATION_SUPPORT_CONTRIBUTIONS: 5  
FINAL_SUPPORT_CONTRIBUTIONS: 5  
PRE_OBSERVATION_MOVIE_REQUESTS: 34  
FINAL_MOVIE_REQUESTS: 34  
PRE_OBSERVATION_CHESS_RESULTS: 0  
FINAL_CHESS_RESULTS: 0  
PRE_OBSERVATION_CHESS_RATINGS: 0  
FINAL_CHESS_RATINGS: 0  
PRODUCTION_MIGRATION_EXECUTED: NO  
SCHEMA_MUTATED_BY_RELEASE: NO  
POSTGRES_RECREATED: NO  
REDIS_RECREATED: NO  
WORKER_RECREATED: NO  
BEAT_RECREATED: NO  
CLOUDFLARED_RECREATED: NO  
PRODUCTION_CODE_CHANGED_BY_SIGNOFF: NO  
PRODUCTION_DEPLOYMENT_PERFORMED_BY_SIGNOFF: NO  
COMPLETED_POST_RELEASE_BASELINE_RECORDED: YES  
WEBSOCKET_MAINTENANCE_ITEM_RECORDED: YES  
ROLLBACK_REQUIRED: NO  
PHYSICAL_DEVICE_CERTIFICATION_OUTSTANDING: YES  
PRODUCTION_RELEASE_RESULT: PASS

## Physical phone checklist — outstanding

Use Android Chrome and iPhone Safari separately; record device/OS/browser, date and outcomes. Check Chess and Five Lines at portrait/landscape, browser-bar resize, board/card taps, readable controls/dialogs and no horizontal page movement. Use identified QA accounts only for controlled play: open-lobby invite → login → join, two-row hand, legal move, reconnect/background/resume, Chess human/AI and all clocks. Do not fabricate production ratings, scores, requests or donations.

With two physical phones and consent, verify opt-in permission, denied-permission recovery, actual microphone/speaker audio, mic mute, incoming mute, leave cleanup and no microphone after leaving. Test separate Wi-Fi/mobile networks and record selected ICE candidate type; a local/direct peer connection does not certify TURN traversal. Check Safari behavior explicitly. Physical Android/iPhone/audio/TURN fields remain NOT_VERIFIED until results are supplied.

Future maintenance is recorded in docs/multiplayer-websocket-lifecycle-maintenance.md, referencing docs/websocket-disconnect-investigation-20261012.md. No lifecycle fix was implemented.
