# Games mobile release verification — 9 October 2026

## Subsequent authorized deployment

The exact candidate below was subsequently deployed frontend-only on 9 October at 01:30 Singapore after fresh compatibility/rollback guards. See [the production release report](games-mobile-production-release-20261009.md) for actual live checks, known pre-existing CSP warning, restart interruption, isolated deployed-file rechecks and exact frontend rollback. Physical Android/iPhone sign-off remains **OUTSTANDING**. The following is the preserved **pre-deployment verification snapshot**, not a claim that this candidate is still undeployed.

## Verdict

**Automated mobile and desktop production-build gates PASSED; frontend-only candidate prepared, not deployed. Physical Android/iPhone sign-off remains outstanding.** The final clean mobile run completed 9 October, 00:40:34–00:49:28 Singapore. The additional native desktop pass also exited 0. Earlier partial/failed runs are retained, not treated as the release gate. The per-game table and screenshots are in [the audit](games-mobile-audit-20261008.html); physical checks are in [the outstanding checklist](games-mobile-physical-checks-20261008.md).

The mobile runtime source is unchanged during this verification phase. Changes in this phase are QA harness, isolated fixture and evidence/documentation only. Upgraded artwork, effects, rules, score saving, authentication and unrelated edits are preserved. No production scores, notifications, database resets or migrations were issued.

## Socket / fixture HTTP 500 investigation

- Windows System event 4227 (Tcpip), 8 October at 16:48:27 Singapore, reports an outgoing connection failure because a recently used local endpoint could not be reused under a high connection open/close rate. This supports local TCP resource pressure; it is not evidence of a production database failure. The diagnostic snapshot and socket counts are in [the read-only probe](../tmp/games-release-20261008/evidence/fixture-probe.json).
- Reproduced HTTP 500 on `/api/v1/auth/me` while using a file-WAL fixture database, not the earlier shared single SQLite connection. Vite preview logged `connect ENOBUFS 127.0.0.1:8021 - Local (undefined:undefined)` at 17:29:08 and again at 17:51:26 Singapore. The fixture backend error log was empty: those requests did not reach it. The failed reports are retained as [production-smoke.json](../tmp/games-release-20261008/evidence/production-smoke.json) and [production-proxy-failed.json](../tmp/games-release-20261008/evidence/production-proxy-failed.json).
- Installed Vite/http-proxy defaults to `agent = options.agent || false` and `Connection: close` without an agent. A QA-only HTTP agent bounded to two reusable upstream sockets improved the probe (160 requests, concurrency two, 80 HTTP 200 and 80 expected guest 401, zero 5xx) but did **not** eliminate the later proxy ENOBUFS. It is not represented as a complete fix.
- Removing Vite did not fully cure the host condition: a later direct run passed all 54 arcade editions and all three CineGuess modes but failed Five Lines lobby connection and its final console gate for browser `ERR_NO_BUFFER_SPACE` (one native room socket, one local icon). Zero HTTP 5xx/page exceptions; all contexts/fixture room sockets closed. [Retained direct resource-failure report](../tmp/games-release-20261008/evidence/production-direct-resource-failed.json). The observed Windows counts (828 Bound, 141 TimeWait, 135 Established; normal 16,384-port dynamic range) do not prove simple total port exhaustion at the snapshot time. Exact kernel/driver cause remains unproven. No OS resets or unrelated process termination were attempted.
- Final topology removes the extra Vite proxy entirely: the isolated FastAPI fixture serves the exact compiled production dist on `127.0.0.1:5192`, plus the real Games API/WebSocket handlers with fake identities and MemoryRoomStore. No HMR, source-module imports or second production stack. The final harness forwards actual HTTP responses through Playwright `route.fetch`, at most two in flight, starts separated by at least 60ms, `maxRetries:0`, `maxRedirects:0`. It preserves response status/headers/body, including errors; all HTTP 5xx and unexpected console/transport errors still fail. Multiplayer sockets remain browser-native. This intentionally changes HTTP transport under QA, not game behavior, and is not native browser HTTP stress/load certification. File-WAL SQLite supports independent fixture sessions. These adaptations do not claim to repair Windows system-wide resource pressure.
- [Direct fixture probe](../tmp/games-release-20261008/evidence/fixture-direct-probe.json): 80 requests, at most two in flight, 40 HTTP 200 and 40 expected guest 401, zero 5xx. [Static fixture regression](../tmp/games-release-20261008/evidence/fixture-static-check.json): `/`, `/games` and a deep game route exactly match the production index SHA256; absent assets/API/fixture routes return real 404s, never successful SPA HTML. Windows native path separators needed normalization in this **QA-only** fallback and were fixed before the final run.
- Original earlier intermittent fixture 500 traces were not retained at the backend, so their individual cause cannot be proved retrospectively. The earlier claim that shared SQLite necessarily caused them was an unproven hypothesis. The later proxy failure is directly evidenced; no backend application defect was reproduced by these requests. Real production concurrency, Redis/PostgreSQL behavior and external services remain outside the isolated fixture's coverage.

Only confirmed task-owned stale QA processes were stopped: 46736 (QA npm launcher), 56804 (Vite 5191), 14092 (Python preview wrapper), 40568 (preview 8020). Command lines and listener ownership were checked first. Subsequently created 8021/5192 QA sessions were closed before switching topology. Other preview 8018, user browser/dev 5188 and all production services were left alone. No OS port-range/tuning, network reset or broad process kill was performed.

After final verification, the confirmed direct fixture PID 44736 (5192) was closed via its own Ctrl+C session. Ports 5191/5192/8020/8021 have no remaining listeners and no Playwright headless browser remained. Final [production-after.json](../tmp/games-release-20261008/evidence/production-after.json) verifies all seven protected production container/image identities match the reconciled pre-run snapshot. The API/frontend changes made by the separate earlier SEO task were preserved, as were the original DB/Redis/worker/beat/tunnel identities. This task issued no production database writes; this is not a full database-content snapshot comparison.

## Harness corrections, not gameplay changes

Failed gates were kept rather than ignored. [Initial production harness report](../tmp/games-release-20261008/evidence/production-harness-debug.json) retained source-import and room-join/fieldset test assumptions; [direct harness report](../tmp/games-release-20261008/evidence/production-direct-harness-failed.json) retained the cancellation timing and duplicate-card selector failures.

An attempted native-request concurrency queue also exposed canceled pre-reload requests whose completion events did not arrive before the reload needed queued scripts; its timeout is retained in [the queue harness report](../tmp/games-release-20261008/evidence/production-queue-harness-failed.json). The final forwarding queue releases slots in its own `finally` instead of depending on canceled browser event ordering. Explicit CDP detach, API-context disposal and browser-context closure prevent QA connection leaks. The focused bounded transport recheck passed all three Movie Rush editions with zero errors/leaks; it is supplemental, not the full release gate.

The first forwarded full run passed all arcade/CineGuess entries but the four multiplayer sockets were blocked by Chromium `ERR_BLOCKED_BY_LOCAL_NETWORK_ACCESS_CHECKS`, retained in [the bounded LNA failure](../tmp/games-release-20261008/evidence/production-bounded-lna-failed.json). Fulfilled documents do not carry the normal native HTTP remote-address classification; that is the inferred trigger in this QA topology. Final ephemeral contexts grant `local-network-access` only to `http://127.0.0.1:5192`. The grant is documented by [Playwright BrowserContext.grantPermissions](https://playwright.dev/docs/api/class-browsercontext#browser-context-grant-permissions); Chrome documents the [local network access permission model](https://developer.chrome.com/blog/local-network-access). No global security-disabling flag, user profile or production permission changed. All failures remain visible; the grant must pass the focused native-socket recheck before the full gate is accepted.

CDP acknowledges touch dispatch before React necessarily consumes the pointer event. Cancellation checks now wait up to two seconds for the original engine's observed held/holding state to clear; they do not inject releases or mutate the engine. Five Lines uses two decks and can legitimately deal identical rank/suit cards. The test now selects the exact server hand index and verifies its accessible label before tapping, then verifies the accepted server action. No rule, card order or application UI was altered.

Property's ordinary-move test now waits for separate purchase/end-turn server acknowledgements before returning its action revision. Previously it could snapshot the remote turn before the still-pending End turn completed, then incorrectly attribute that ordinary turn change to reconnect. The focused failure was retained; reconnect still strictly verifies seats, private hand, turn, offline actions and reload, with no assertion exemption.

Production observation reads the mounted React engine reference only. It never imports development game modules into the browser, replaces prototypes, invokes game actions or modifies rules. All plays use trusted browser taps/drag/swipe/hold/cancel input.

## Actual test/build results

- Candidate frontend Vitest: **575 passed, zero failed**, 45 test files, exit 0, rerun 9 October. [JSON report](../tmp/games-release-20261008/evidence/candidate-vitest.json).
- Backend Games/multiplayer pytest: **79 passed**, 24 existing deprecation warnings, 3.50s, exit 0, rerun after fixture changes. [JUnit report](../tmp/games-release-20261008/evidence/backend-results.xml).
- Candidate Vite production build: **120 modules**, 998ms, exit 0, entry `index-D-Y1O_Vk.js`, 51 generated/static files. Existing React Router `use client` directives ignored with warnings. Rebuilding produced the same payload verified against the candidate image.
- Undeployed candidate image: nginx `-t` **passed** in a temporary no-network container with dummy upstream DNS aliases; no production ports/volumes attached. Image payload SHA256 verification passed; copied inspection container was removed.
- Fixture routing check: six read-only route regressions passed; local-health identity confirms `production:false`, file-WAL SQLite. Node harness syntax/Python compile checks passed.
- Final evidence validator: **exit 0**, exact 23-row registry coverage, **1,081 recorded mobile/desktop layout checks** with zero page overflow, sideways movement, clipped primary controls or below-target primary controls (43.5px rounding tolerance). All required modes/difficulties/reconnect flags, error gates, cleanup, image scope and 24 local audit links verified. [Summary](../tmp/games-release-20261008/evidence/release-verification.json). Board squares remain smaller; details/confirmation/optional zoom are the intended alternatives.
- Final read-only fixture probe: **80 requests passed**, concurrency two, 40 HTTP 200/40 expected guest 401, zero 5xx. [Probe/Windows diagnostic report](../tmp/games-release-20261008/evidence/fixture-final-probe.json). Its two retained Tcpip 4227 events occurred 8 October at 16:48:27 and 21:57:39 Singapore, before the final clean 9 October run; none appears during that final bounded observation window. This is not a guarantee of future socket availability.
- Final complete browser run: **exit 0, PASSED**, all 54 arcade edition entries, three CineGuess modes, four multiplayer game entries and native Pixel zoom-pan. All 23 registered games were checked. Zero unexpected console errors, page errors, HTTP 5xx, fixture transport failures or score attempts. Expected recorded console errors: **156 guest 401**, **89 rapid-restart session-limiter 429**, **21 blocked external asset errors**; zero warnings. Peak three contexts; 4,352 forwarded HTTP requests, peak two, no retries; zero contexts/HTTP leases/queued requests/room sockets at end; browser closed successfully. [Final machine-readable evidence](../tmp/games-release-20261008/evidence/production-results.json).
- Separate native desktop suite: **exit 0, PASSED**, all 23 routes at 1440×900 with a non-mobile/no-touch context, mouse start/pause, CineGuess text entry, Movie keyboard movement/release and six-seat multiplayer lobby/start layouts. Zero unexpected errors/HTTP 5xx, zero remaining contexts/requests/room sockets; browser closed. [Native desktop report](../tmp/games-release-20261008/evidence/production-desktop-results.json). The additional V9 landscape/tablet/desktop-size measurements inside the mobile pass retain its touch context; they are not falsely labeled native desktop input.

Browser coverage: 18 arcade games × Classic/Remix/Daily (54 edition entries), CineGuess Showdown/Daily/Marathon (three), four multiplayer games, and Pixel zoom-pan. Each arcade edition/CineGuess mode includes actual touch gameplay at widths 320, 360, 375, 390, 412 and 430 CSS px, then landscape 812×375, tablet 768×1024 and desktop 1440×900 resizing/layout. Every game is checked for page overflow/clipped primary controls, not just screenshots. Earlier implementation reports retain additional historical measurements.

Multiplayer: two isolated human fixture contexts, six-width UI create/invite/join and host-only start, genuine action broadcast, six-width Normal quick-computer matches, rare mechanics fixtures, plus six-seat lobby and in-game layouts at all nine sizes on **Easy/Normal/Hard** (two humans plus four bots). Shared Leave confirmation fits portrait and short landscape. Normal six-seat rooms exercise server close code 1012, disabled actions while offline, touch Reconnect, preserved seats/private hand/turn and reload auto-rejoin. This does not certify six simultaneous real-human sockets, real network loss, every strategy or complete long matches.

Suites run sequentially in one browser, at most three contexts and two forwarded HTTP requests. CDP sessions, API contexts, pages/contexts and room connections are closed in `finally`; the final report records peak/remaining context/request counts and fixture socket count. Unexpected console errors and every HTTP 5xx fail the run. Expected guest-auth 401, unchanged rapid-restart session-limiter 429 and deliberately blocked external poster errors are retained and separately classified. External posters/score submission are not certified; score writes and all foreign HTTP/WebSocket traffic are blocked.

## Scope / exact frontend-only release artifacts

Production changed independently while verification was paused: the authorized SEO query release deployed on 8 October at 22:47 Singapore. [Separate release evidence](seo-query-production-release-20261008.md). This task did not deploy it. The latest frontend/API pins were reconciled and are preserved:

- Existing frontend base: `sha256:9fb8b80426f8892ee8ddf69f808f14106a217d42769db698de8f13abefa49e73`.
- Existing API, **not part of this release**: `sha256:338d1f62472f1568d0554b0a53b6a2a453b8923f0019ba683d90313bf67c53fb`.
- Undeployed frontend candidate: **`otttracker-games-mobile:candidate-20261009`**, immutable ID **`sha256:7f8acec0e8733e43f06753db5de975394292dee2897c5df92b77849b7fb4c3ca`**.
- Latest nginx SHA256 preserved exactly: `f5a77bddf6a89dff2f31cc224d55385ae10a668b032982e20989dd6bf4e58dc4`.

Do not deploy the superseded 8 October mobile candidate `3f25e011…`: its inherited nginx predates that separate SEO query release. No old release helper should be reused against stale production guards.

The candidate is built from the verified latest live image, overlays only `tmp/games-release-20261008/stage-frontend/dist/`, and preserves **220 existing live files** other than the replaced `index.html`. All 51 dist files match the inspected image. The frozen printed baseline's 50 files also match live SPA assets, confirming the staged unrelated source baseline is valid. The entire staged game source/registry matches the current workspace; nine live Games API/transport/rules Python files match the fixture source byte-for-byte (fixture stores/users/environment remain intentionally isolated). **No added/replaced bitmap or SVG artwork is required; public asset changes are zero.** Existing game icons/artwork are inherited. The current public game bitmap `games/multiplayer/property-city-v2.png` matches live exactly: SHA256 `e9114211dea5685b421fe1c8e3e3df9b1fb731ccfd1d013fcde2abab842ebbac`.

Exact files/hashes are in [release-manifest.json](../tmp/games-release-20261008/evidence/release-manifest.json). Source comparison to the verified printed baseline is 18 scoped game files: **12 runtime and six test files**, no backend payload. Do not build the entire dirty working tree or package unrelated changes.

Runtime source delta (all under `frontend/src/games/`):

1. `arcadeEngines.js`
2. `ArcadeGame.jsx`
3. `FittedBoard.jsx`
4. `FiveLines.jsx`
5. `GameLayout.jsx`
6. `mobile-games.css`
7. `mobileInput.js`
8. `PropertyEmpire.jsx`
9. `puzzleEngines.js`
10. `RoomGame.jsx`
11. `TableMotion.jsx`
12. `useHandMotion.js`

Regression source, not runtime payload: `ArcadeGame.test.jsx`, `FittedBoard.test.jsx`, `mobileInput.test.js`, `multiplayer.test.jsx`, `TableMotion.test.jsx`, `useHandMotion.test.jsx`.

Deployment packaging files: `tmp/games-release-20261008/frontend.Dockerfile`, its `.dockerignore`, and the exact 51 paths/SHA256 values under `stage-frontend/dist/` listed in the manifest. Prefer the verified immutable image over rebuilding from uncommitted/unrelated source. Preserve existing frontend network, loopback binding, healthcheck, nginx/SEO configuration and original Compose stack; do not recreate API/DB/Redis/worker/beat/tunnel. Actual deployment requires separate user authorization and fresh live-identity guards.

QA-only files changed in this verification: `scripts/games_mobile_touch.cjs`, `scripts/games_local_preview.py`, `scripts/games_release_fixture_check.cjs`, `scripts/games_release_inventory.cjs`, `scripts/games_release_probe.cjs`, `scripts/games_release_report_check.cjs`, `frontend/vite.games-production-qa.config.js` (retained proxy investigation config, not used by the final direct run). Documentation: this report, `games-mobile-physical-checks-20261008.md`, `games-mobile-20261008.md`, `games-mobile-audit-20261008.html`. None is production runtime payload; fixture database/logs, screenshots and JSON/XML evidence are also excluded by the candidate Docker context.

## Repeatable verification commands (isolated fixture only)

Start the local fixture using [the physical checklist's loopback command](games-mobile-physical-checks-20261008.md). Then, from the repository root, use the existing bundled Node runtime:

```powershell
$env:GAMES_QA_PRODUCTION='1'
$env:GAMES_QA_SOURCE_ROOT='C:/Users/anadh/Development/indian-ott-tracker/tmp/games-release-20261008/stage-frontend'
$env:GAMES_TOUCH_REPORT='production-results.json'
& 'C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe' scripts/games_mobile_touch.cjs
# Run separately, not in parallel with the full suite:
$env:GAMES_TOUCH_REPORT='production-desktop-results.json'
& 'C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe' scripts/games_mobile_touch.cjs --desktop
```

The full run checks all game modes; `--desktop` is additional mouse/keyboard/layout coverage. Do not overwrite the successful final evidence without retaining it first. Relevant test commands used existing candidate dependencies: `node node_modules/vitest/vitest.mjs run --reporter=json --outputFile=../evidence/candidate-vitest.json` and `node node_modules/vite/bin/vite.js build` from the staged frontend, and `.venv/Scripts/python.exe -m pytest tests/test_games.py tests/test_multiplayer_upgrade.py -q --junitxml=tmp/games-release-20261008/evidence/backend-results.xml` from the repository root. No package installation or production startup hooks.

## Remaining release gates

Physical Android/iPhone browser checks remain **outstanding**, with step-by-step isolated setup and sign-off fields in [the physical checklist](games-mobile-physical-checks-20261008.md). iPhone requires an approved device-accessible private staging environment; none was exposed here. Browser bars, OS keyboards, hardware rotation/safe areas, native multi-touch/pinch, GPU/frame performance, sustained progression/full matches and six real human connections are not claimed verified. The Windows-native high-churn socket condition is not claimed repaired system-wide; final bounded-fixture QA passed without exempting errors. Unrestricted native HTTP stress/load remains a validation limitation, not a proven application defect.

At the time of this verification snapshot the candidate was not deployed; subsequent authorized deployment is recorded above. Do not call this universally mobile-compatible. Automated representative coverage, physical coverage and deployment are distinct gates.
