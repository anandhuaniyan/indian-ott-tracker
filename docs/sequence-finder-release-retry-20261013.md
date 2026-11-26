# Sequence Finder #25 — exact-image QA retry

Application verification passed. Release preparation remains **blocked** by the unexecuted Compose environment gate. No production deployment, migration, restart, database write, Redis write, or candidate rebuild occurred.

## Immutable candidates

API: `sha256:c991c222d78e02fa43036ff951d41108093a2a0f17923ba1dfe6586851b7189c`.

Frontend: `sha256:6e3408f4fdf6daf0f82d101863d63bfb23ca1d6b8a7a50a5e76944f70835d17d`.

Both exact IDs were independently inspected before testing. Existing filesystem verification/manifests were retained. Candidate application files and nginx were not changed.

## Harness and evidence

New evidence: `ops/sequence-finder-release-20261013/qa-retry-runtime/`. Original `qa-runtime/browser-smoke-failure.json`, `qa-runtime/cleanup.json`, `STATUS.md`, manifests and image verification remain intact.

The QA launcher overrides every inherited Compose label, using project `otttracker-seq25-qa-20261013` and non-production service identities. Ownership labels include `otttracker.qa=sequence-finder-release-20261013`, `otttracker.qa.task=sequence-finder-release-20261013-retry`, and `otttracker.qa.disposable=true`. The task-name ownership value is deliberate; it is not the illustrative Boolean value in the request. No production gate exception was added. The unchanged production gate passed before QA, while QA ran, and after cleanup.

Backend fixtures used a new internal network, PostgreSQL 16 with tmpfs storage, and fresh Redis with persistence disabled and tmpfs storage. To avoid Docker's internal-only-network published-port failure, **only the QA frontend** also joined a dedicated disposable ingress bridge with inter-container communication disabled. Docker independently reported exactly `127.0.0.1:5260 -> 80/tcp`. The host fetched candidate HTML successfully before any browser run. No QA resource joined `indian_ott_network`; no production volume was mounted. See `final-qa-evidence.json` for exact IDs, topology, labels and mappings.

Candidate startup accepted c12 without schema mutation. The normalized disposable schema hash before/after was `710cd7d6998a1a4db129a6a7524e0fd3c4c588fd568b3c30c9827afe46c9cdd3`. Separate missing/wrong-revision QA databases caused the exact API startup command to exit 1 without migration or schema change. Redis returned PONG; API health and nginx syntax passed. Catalogue was 25, with static metadata of all original 24 unchanged. `top_scorer` was intentionally not compared across databases: clean QA has no production leaderboard data.

## Actual test results

- Exact API image: **177 passed**, including **28 focused Sequence Finder tests**. Tests were read-only mounts; runtime imports came from `/app` in the exact image. Test container had no network. Covered privacy, action protections, all AI tiers (controlled forgotten/wrong attempts including Hard), generic persistence, existing multiplayer/voice/Chess/property/scoring contracts.
- Manifest-verified new frontend sources: **19 passed**. Tests resolve Sequence Finder and engine imports to the reconciled source that produced the immutable game assets.
- Retained-source frontend regressions: **342 passed in 26 files**. These are supporting source-scaffold tests, **not a claim that the entire scaffold was recompiled or corresponds wholesale to the served graph**. The exact frozen compiled graph was preserved; served behavior is checked in the browser.
- Fresh supplemental local regression: **766 passed in 46 files**. This is explicitly local evidence, not 766 exact-candidate tests. Earlier local development evidence remains separately 177 backend / 766 frontend / 84 browser.
- Exact served-asset browser suite: **84 functional checks passed**, plus **5 browser preflight/smoke checks**. Additional live HTTP/WebSocket suite: **44 checks passed**, inspecting **307 snapshots**. Total new browser checks: **89**; wire checks are reported separately rather than inflated into browser count.

Browser coverage: Easy/Normal/Hard/Expert preview/countdown, correct/wrong taps, reveal/reset, completion/replay, movement, reduced motion, card bounds and 44px targets; 320/390/430 portrait, 740×360 landscape, 1440×900 desktop; rotation after movement; four-seat/two-human/two-AI layout; login return, copy code/link, invite, reconnect, synthetic voice opt-in/two-peer connection/outgoing and incoming mute/leave cleanup. All original 24 routes loaded, all 18 arcade games started and accepted initial keyboard input, CineGuess started, and five existing multiplayer setup pages loaded.

Additional live transport coverage: two-, three-, and four-human matches, preview/reveal locks, ready/turn switch/winner/rematch; all three human-plus-AI levels; malformed/guessed-value/injected-identity/invalid-card/stale-sequence/old-round/out-of-turn/duplicate attempts rejected without changing progress; Hard exactly four authoritative adjacent slides, Expert live slides, movement action rejection, delayed-client arrangement restoration, reconnect slots/identities; original Chess/Five Lines/Property Empire/Color Clash/Reverse Chaos create/join/ready/start/reconnect. Existing-game private-state/action/voice contracts are additionally covered by the exact-image backend suite.

Hidden values were absent in normal hidden-phase snapshots, reconnect payloads, DOM faces/accessible labels, and invite responses. Authorized preview/reveal/completion values are allowed. IDs are random 32-character UUID hex, not value encodings. AI-private memory is not broadcast. Controlled fallibility uses existing unit-test monkeypatches, not a runtime hook or application modification.

## Retained failures and classification

The raw 84-check browser run failed its final console assertion on **35 inherited Google-font CSP errors**. Original failure remains in `browser/failure-1791882499736.json`; `browser/classified-results.json` retains and classifies every error. Exact inherited font link and byte-identical frozen nginx CSP demonstrate the same incompatibility already exists in the baseline. No CSP relaxation, font change, blanket console suppression, or application repair occurred. There were **0 HTTP 5xx and 0 unexpected application errors**. All 84 functional assertions ran before that final console assertion.

Other harness-only attempt failures were retained: omitted cookie-consent fixture blocked a tap; test-tool config/import resolution; wire test assumed a six-card board despite the default Normal tier; UUID test expected hyphenated rather than hex format; QA metadata comparison initially included production-only leaderboard values. These were corrected only in disposable orchestration/testing expectations, never candidate code. Source/config import startup errors are retained in the chat tool outputs; structured browser/wire failures remain in new evidence. QA API/frontend logs contain no exceptions or HTTP 5xx. No WebSocket lifecycle repair was made.

## Cleanup and production

Exact task-owned container IDs/labels, network memberships, absence of durable volumes and non-production IDs were verified before cleanup. Four QA containers and both empty QA networks were removed. Tmpfs and disposable writable fixture storage were discarded, including the startup-gate databases. No durable QA volumes were created. Images/evidence remain. See `qa-retry-runtime/cleanup.json`.

Final read-only production gate: `production-retry-after.json` — PASS. Original seven service identities, approved API/frontend/worker images, restart counts, mounts, network membership/aliases, schema hash, semantic environment fingerprint and c12 revision remain unchanged. Production catalogue is still 24 with no Sequence Finder. No competing deployment was detected.

## Release-plan blocker — STOP

Draft release/rollback overrides contain exact immutable API/frontend IDs only. They were **not executed**. Compose config comparison preserves all other service definitions and API startup command. However, proposed serialized API environment fingerprint was `2067758464af062cae21c710d7f79430da987110f8578013d24c1ee7d5682775`, versus frozen running fingerprint `e03ad8ae8aac760a7b93df8dfa97b135b73dbd45413511c9eb32ab36657d93ad`. Mismatch name: `ADMIN_PASSWORD_HASH`. No value was printed or saved in evidence.

This is a fail-closed **serialized-plan comparison**, not proof of an actual production change or a Sequence Finder defect. Equivalence through Compose serialization/interpolation has not been proven in this retry. See `qa-retry-runtime/release-plan-failure.json`. No automatic normalization, environment repair, guard exception, or deployment was attempted. Release/rollback drafts are not execution-ready. Final deployment procedure/precheck completion is stopped pending narrowly authorized investigation of this plan mismatch; do not weaken the existing production gate.

## Required status report

```text
QA_HARNESS_REPAIR: PASS
ORIGINAL_CONNECTION_REFUSED_FAILURE_RETAINED: YES
CANDIDATE_IMAGES_REBUILT: NO
API_CANDIDATE_IMAGE: sha256:c991c222d78e02fa43036ff951d41108093a2a0f17923ba1dfe6586851b7189c
FRONTEND_CANDIDATE_IMAGE: sha256:6e3408f4fdf6daf0f82d101863d63bfb23ca1d6b8a7a50a5e76944f70835d17d
QA_LABELS_NEUTRALIZED: YES
QA_PRODUCTION_NETWORK_MEMBERSHIP: NO
QA_BROWSER_BIND_ADDRESS: 127.0.0.1
QA_BROWSER_PORT: 5260
QA_HOST_HTTP_PREFLIGHT: PASS
QA_API_HEALTH: PASS
QA_FRONTEND_HEALTH: PASS
QA_POSTGRES: PASS
QA_REDIS: PASS
QA_REVISION: c12a2026merge
QA_SCHEMA_MUTATED_BY_STARTUP: NO
CANDIDATE_GAME_COUNT: 25
ALL_PREVIOUS_24_PRESERVED: YES
SEQUENCE_FINDER: PASS
SINGLE_PLAYER: PASS
MULTIPLAYER: PASS
EASY: PASS
NORMAL: PASS
HARD: PASS
EXPERT: PASS
AI_EASY: PASS
AI_NORMAL: PASS
AI_HARD: PASS
FACE_DOWN_CARD_VALUES_EXPOSED_TO_CLIENT: NO
DUPLICATE_ACTION_PROTECTION: PASS
STALE_ACTION_PROTECTION: PASS
OUT_OF_TURN_PROTECTION: PASS
RECONNECT: PASS
HARD_MOVEMENT: PASS
EXPERT_MOVEMENT: PASS
ROOM_LINKS: PASS
VOICE_SOFTWARE_COMPATIBILITY: PASS
320PX: PASS
390PX: PASS
430PX: PASS
740X360: PASS
1440X900: PASS
EXACT_CANDIDATE_BACKEND_TESTS: 177 passed
EXACT_CANDIDATE_FRONTEND_TESTS: 19 focused reconciled-source tests passed
RETAINED_SOURCE_FRONTEND_REGRESSION: 342 passed (separate scaffold evidence)
NEW_SUPPLEMENTAL_LOCAL_FRONTEND_REGRESSION: 766 passed (not exact candidate)
LOCAL_DEVELOPMENT_EVIDENCE: 177 backend / 766 frontend / 84 browser
EXACT_CANDIDATE_BROWSER_CHECKS: 89 functional checks passed; raw 84-check console gate failed on 35 classified baseline font/CSP errors
ADDITIONAL_EXACT_CANDIDATE_WIRE_CHECKS: 44 passed
EXISTING_24_REGRESSION: PASS
QA_CLEANUP: PASS
CURRENT_PRODUCTION_API_UNCHANGED: YES
CURRENT_PRODUCTION_FRONTEND_UNCHANGED: YES
CURRENT_PRODUCTION_WORKER_UNCHANGED: YES
CURRENT_PRODUCTION_REVISION: c12a2026merge
CURRENT_PRODUCTION_CATALOGUE_COUNT: 24
CURRENT_PRODUCTION_SCHEMA_UNCHANGED: YES
CURRENT_PRODUCTION_RESTARTS_UNCHANGED: YES
PRODUCTION_MODIFIED_BY_RETRY: NO
PRODUCTION_DEPLOYED: NO
MIGRATION_REQUIRED: NO
WORKER_REPLACEMENT_REQUIRED: NO
RELEASE_OVERRIDE_PREPARED: YES (draft; plan gate failed; do not execute)
ROLLBACK_OVERRIDE_PREPARED: YES (draft; not executed)
FINAL_RELEASE_PRECHECK_PREPARED: NO (existing production precheck retained; final plan gate unresolved)
ANDROID_CHROME_PHYSICAL: NOT_VERIFIED
IPHONE_SAFARI_PHYSICAL: NOT_VERIFIED
REAL_MIC_SPEAKER_AUDIO: NOT_VERIFIED
TURN_REAL_NETWORK_TRAVERSAL: NOT_VERIFIED
MOBILE_HARDWARE_PERFORMANCE: NOT_VERIFIED
SEQUENCE_FINDER_RELEASE_PREPARATION: FAIL (release-plan blocker)
SAFE_TO_REQUEST_CONTROLLED_PRODUCTION_RELEASE: NO
```

Physical checklist remains outstanding: on Android Chrome and iPhone Safari verify each tier, portrait/landscape rotation during movement, accurate taps after slides/reconnect, readable room/voice controls, real two-phone microphone/speaker mute and leave behavior, hardware responsiveness, and cross-network audio/TURN. Synthetic browser results do not certify these.

Changes in this retry are limited to new QA helpers/configs/evidence, draft overrides, the read-only plan validator and this report. Existing runtime, production configuration and original preparation evidence were not edited. STOP — do not deploy.
