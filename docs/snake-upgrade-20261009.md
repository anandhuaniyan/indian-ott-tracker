# Classic Snake upgrade — final local verification

Supersedes the partial first-tranche report. Local only: no deployment, production container build/recreation, production restart, migration, Cloudflare change, database reset, notifications or production score submissions.

## Player-facing upgrade and ranked safety

The existing `snakePresentation` system remains: smooth interpolation, directional eyes, shaded segments, shape-distinct animated food, restrained 250-point feedback and reduced motion. **Serpent expedition** adds six original procedural arenas and fifteen authored unranked missions, with previews, difficulty/unlock/completion indicators, device progression, results, replay and next-mission flow. Different geometry and environmental treatments include circuit lanes, hedges, striped/riveted machinery, ice facets and stars/gates. The existing snake renderer remains; no heavy framework or copied artwork. Challenge footers replace the inherited ranked caption without overlap.

Unchanged ranked contract: 16×18 non-wrapping; initial body 137/136/135 facing right; two valid buffered turns; 50 points per food; `max(0.085, 0.22 - score * 0.00009)` seconds per cell; wall/self death; departing tail legal when not growing; original authoritative RNG. Classic has no new bonus foods, powers, portals, hazards, obstacles or combo scoring. Rendering consumes no gameplay RNG. Classic/Remix/Daily wrappers, sessions and leaderboard contracts remain. Full-board presentation finishes cleanly with the existing score.

Expedition-only mechanics: eight-second golden stars, three-second combo diamonds, six-second slow-time pickups and shields. Shield absorbs one **patrol collision only**, leaving the head in place so the player must turn away; walls, barriers and self-collisions remain lethal. HUD shows power/food durations, combo and gates. Patrols warn with a dashed `!` cell and defer movement into occupied cells or near the head. Gates preserve heading, refuse unsafe exits and cannot recursively teleport. Portal interpolation snaps jumps rather than sweeping across the board.

P/Escape toggles pause, R restarts, Enter/Space retries. Arrows/WASD, native touch swipes and D-pad preserve the two-turn queue; modifier shortcuts remain available. Cancellation/rotation clears gestures, not the run. Start/restart reveals the board without scrolling again on rotation. Normal page scrolling works outside the active board. Reduced motion removes decorative pulses and death/result movement.

`otttracker.snake.challenges.v1` stores sanitized completions, best time/score and stars; unlocks are derived. Missing, malformed, unsupported, denied and quota-limited storage is safe. Collection progress is explicitly device-local, never ranked. The challenge useGameRun integration is read-only: no begin/finish/score calls.

The ui-ux-pro-max and ui-styling skills informed readable silhouettes, visible focus, primary touch targets ≥44px, responsive panels and restrained animation. Visual-quality verdicts below are local acceptance judgments, not numerical industry ratings or hardware certification.

## All fifteen authored challenges verified

Each defines ID, objective, failure conditions, arena, difficulty, time/par, mechanics and a legal solution. All fifteen passed integrity/solvability tests and were completed with native deterministic keyboard input in the real compiled-build browser, without forcing game state.

1. `first-growth`: First Growth — length 10.
2. `hungry-run`: Hungry Run — five foods.
3. `quick-bite`: Quick Bite — four foods within nine seconds.
4. `clean-path`: Clean Path — 200 unranked points around barriers.
5. `golden-hunt`: Golden Hunt — three expiring stars.
6. `narrow-passage`: Narrow Passage — five foods through the hedge corridor.
7. `combo-keeper`: Combo Keeper — a four-pickup streak.
8. `shield-runner`: Shield Runner — four foods while retaining shield.
9. `portal-circuit`: Portal Circuit — four foods and two gates.
10. `hazard-watch`: Hazard Watch — twelve-second patrol survival.
11. `speed-trial`: Speed Trial — length nine at faster starting pace.
12. `arena-sweep`: Arena Sweep — six ordered foods through barriers.
13. `void-runner`: Void Runner — ten-second survival and a gate.
14. `perfect-route`: Perfect Route — four foods, ≤34 moves, ≤6 seconds.
15. `apex-serpent`: Apex Serpent — two stars, two gates and slow-time pickup with patrol pressure.

Phone touch play completes First Growth and representative missions 6, 8, 9 and 15 at each of the five phone layouts, using isolated completion fixtures to unlock later missions. **Not all fifteen were individually completed at every mobile width or on physical phones.**

## Actual validation

- Frontend: **737 passed / 0 failed, 54 files**, after final runtime changes. Includes all fifteen routes, ranked parity, storage, hazard/power/portal rules, cancellation/pause, focused-control shortcuts, cleanup/results and footer rendering.
- Backend: **39 passed / 0 failed**, `tests/test_games.py`; 24 existing FastAPI/Starlette deprecation warnings. No production connection.
- Production build: **PASS, 136 modules**. Existing React Router `use client` bundling warnings only.
- Browser: headless Edge/Chromium, compiled bundle without HMR; 320×844, 375×812, 390×844, 430×900, 667×375 and 1440×900. One context and FIFO fixture HTTP connection at a time; API responses/CDP/contexts disposed. Native keyboard/CDP touch, swipe threshold/cancel/reversal/queue, D-pad, pause/retry/replay/next, reload persistence, reduced motion, targets and page overflow checked. Eight mode/restart cycles per layout.
- Extra browser checks: live and paused rotation, outside-board scrolling, rapid native Classic swipes/D-pad, immediate P after D-pad focus, Apex food/combo/power/patrol pause clocks and reduced-motion death CSS.
- Other-game smokes: Pixel Art Puzzle, Block & Key Puzzle, Farm & Build, Bubble Shooter, Fruit Merge and Color Sort started. Color Clash, Reverse Chaos, Property Empire and Five Lines started connected computer matches with isolated identities. No edits to these games. This is not a new exhaustive audit of every registered game.
- Passing runs: **zero unexpected console/page/HTTP errors**. Challenge and production score writes **0**. Six preserved-ranked score requests in the main suite target fake local accounts only.
- Full-board regression: **285 legal growth steps**, body **288**, score **14,250**, no further food, successful BOARD COMPLETE. Tests also distinguish a full valid challenge floor from a temporarily sealed reachable region.
- Sustained browser: ten simulated minutes using native legal Hamiltonian turns, original food RNG and no score/state mutations; maximum ranked speed with score ≥1,500 and length ≥33; twenty challenge restart/pause/resume/select cycles. One simulation RAF, zero after select/unmount, no observed accumulating DOM particles/listeners or duplicate clocks. This uses browser virtual time, **not actual hardware FPS/battery certification**.

Exact final timestamps, score/length/steps, heap/DOM/listener/RAF samples, errors and cleanup are in `tmp/snake-20261009/evidence/results.json`, `edges.json`, `sustained.json`. Post-GC retention has bounded harness assertions; no claim of mathematically zero allocation or universal leak freedom. Google Fonts CSS is explicitly fixture-stubbed to fallback fonts; external font delivery is unverified. Isolated SQLite/in-memory rooms do not use normal app startup integrations or production data.

Earlier diagnostics are preserved: the first ten-minute harness reached 950 points, so its bounded stopping condition was extended to also exercise maximum speed; raw RAF assertions counted focus/environment callbacks, so simulation callbacks are classified separately while raw peaks remain recorded. Fixture startup rejected dist outside tmp and was corrected to its supported directory. Native D-pad/focused keyboard checks exposed and fixed a real Snake-only P focus gap. Screenshot review exposed and fixed the challenge footer overlap. Historical failure screenshots are diagnostics, not final acceptance images.

After the corrected build's six-layout PASS, the next suite encountered Windows `connect ENOBUFS` on its first fixture identity POST, before gameplay or any HTTP response. Read-only diagnostics found 56 TIME_WAIT, 147 established and 552 bound sockets, a 16,384-port dynamic range, about 9GB free physical memory and no abandoned task Playwright browser. These observations do not establish persistent port exhaustion or an application HTTP failure. A later retry connected successfully without restarting services or changing Windows networking. It exposed a harness `clock.pauseAt` past-time race; remaining harnesses now pause at a future timestamp before starting gameplay. Failures were not suppressed. Production and unrelated user processes were untouched.

A sustained recheck then reached ten simulated minutes/1,650 points but crashed during response disposal at context teardown. That run is **not** a clean pass. The final QA shutdown waits for network idle and drains its explicit FIFO HTTP callback queue to a stable tail, then removes interception with `unrouteAll({behavior:'default'})` and disposes request contexts/browsers. It does not use `ignoreErrors`; route errors are recorded during teardown too. The earlier `wait` variant completed the clean sustained rerun below, but subsequently stalled the first phone context; its confirmed task-only Node process and seven disposable Edge descendants were stopped, without touching the user's browser or production. During the cleanup correction a replacement QA browser briefly overlapped that stalled browser; final passing sweeps run one context at a time. Final acceptance uses completed passing runs, not the stalled attempt.

An intermediate detach-before-drain attempt failed strictly: ten `route.fulfill: Route is already handled!` errors and three browser HTTP 409 conflicts, retained in `teardown-detach-failure.json`. Removing interception while fake ranked POST callbacks were queued allowed their intercepted `route.fetch` request and browser continuation to both reach the fixture; the already-submitted session correctly returned Conflict. This was QA request duplication, not a scoring-rule change or production mutation. The final ordering drains callbacks **before** detaching; the failed intermediate sweep is not counted as acceptance.

**Clean sustained rerun, 13:03:53–13:08:21 UTC:** PASS, 600.016 simulated seconds, 4,054 legal steps, 1,700 points, length 37, no score writes/errors. Game RAF peak 1, pending 0 after select/unmount; raw RAF peak 3 includes transient focus/environment callbacks. Challenge selection after twenty cycles retained 5,506,640 bytes versus 5,073,456 baseline (433,184-byte post-GC increase), with DOM nodes 539→539 and listeners 221→221. Browser/context closed normally with zero remaining contexts. Ranked steady-state DOM/listeners remained 277/229. These bounded observations support no detected accumulation, not hardware memory certification.

**Final strict main sweep, 13:23:33–13:29:04 UTC:** PASS, all six layouts, all fifteen desktop missions, five representative touch completions per phone layout, eight mode cycles per layout, zero unexpected console/page/HTTP errors, zero challenge/production score writes, six fake local ranked score requests. Six contexts closed, remaining 0, peak context/fixture HTTP concurrency 1. The subsequent final extra-controls sweep also exited 0: six layouts, all four connected tabletop computer matches, zero errors, browser closed and remaining contexts 0. These passing sweeps use settled-network teardown and replace the failed intermediate attempts.

Final cleanup: the loopback fixture at 127.0.0.1:5194 was confirmed `production:false` and owned by PID 23872 (`-m scripts.games_local_preview`), then stopped. Its listener and Python wrapper exited; no active Snake QA Node/browser run remains. Local evidence/SQLite files are retained for review. No production process, stack, data or volume was stopped or removed.

## Requested final status

PASS means implemented and verified within the stated scope; leak NO means not observed in tested paths. Physical/Safari checks remain outstanding.

### OVERALL

CLASSIC_SNAKE_UPGRADE_COMPLETE: YES  
FIRST_TRANCHE_PRESERVED: YES  
PRODUCTION_DEPLOYED: NO

### CLASSIC RANKED

CLASSIC_SIMULATION_CHANGED: NO  
EXISTING_RANKED_SCORING_CHANGED: NO  
EXISTING_SCORE_COMPATIBILITY_PRESERVED: YES  
LEADERBOARD_COMPATIBILITY: PASS

### MOVEMENT

INTERPOLATION: PASS  
DIRECTIONAL_EYES: PASS  
TWO_TURN_INPUT_QUEUE: PASS  
ILLEGAL_REVERSAL_BLOCKED: PASS

### ARENAS

TOTAL_ARENAS: 6  
CLASSIC_GRID: PASS  
NEON_CIRCUIT: PASS  
GARDEN_MAZE: PASS  
INDUSTRIAL_ZONE: PASS  
FROST_GRID: PASS  
VOID_ARENA: PASS  
ARENA_VISUAL_QUALITY: PASS

### CHALLENGES

TOTAL_AUTHORED_CHALLENGES: 15  
VERIFIED_CHALLENGES: 15  
UNVERIFIED_CHALLENGES: 0  
CHALLENGE_PROGRESSION: PASS  
LOCAL_PROGRESS_SAVE: PASS

### GAMEPLAY FEATURES

STATIC_OBSTACLES: PASS  
MOVING_HAZARDS: PASS  
GOLDEN_FOOD: PASS  
COMBO_FOOD: PASS  
SHIELD: PASS  
SLOW_TIME: PASS  
COMBO_SYSTEM: PASS  
PORTALS: PASS

### UX

PAUSE: PASS  
RESTART: PASS  
GAME_OVER_FLOW: PASS  
CHALLENGE_COMPLETE_FLOW: PASS  
FULL_BOARD_VICTORY: PASS

### GRAPHICS

SNAKE_VISUALS: PASS  
FOOD_ANIMATION: PASS  
MILESTONE_FEEDBACK: PASS  
PORTAL_EFFECTS: PASS  
HAZARD_EFFECTS: PASS  
DEATH_ANIMATION: PASS  
PROFESSIONAL_VISUAL_QUALITY: PASS (local acceptance)

### RESPONSIVE

320PX: PASS  
375PX: PASS  
390PX: PASS  
430PX: PASS  
LANDSCAPE: PASS (667×375)  
DESKTOP_1440: PASS  
HORIZONTAL_OVERFLOW: NO

### CONTROLS

ARROW_KEYS: PASS  
WASD: PASS  
MOBILE_SWIPE: PASS (browser touch emulation)  
MOBILE_DPAD: PASS (browser touch emulation)  
FAST_INPUT_BUFFER: PASS

### PERFORMANCE

SUSTAINED_PLAY_TEST: PASS  
DUPLICATE_GAME_LOOP: NO  
TIMER_LEAKS: NO  
LISTENER_LEAKS: NO  
UNBOUNDED_PARTICLE_GROWTH: NO  
REDUCED_MOTION: PASS

### TESTS

FRONTEND: 737/0  
BACKEND_GAME_TESTS: 39/0  
PRODUCTION_BUILD: PASS  
BROWSER_CHECKS: PASS

### REGRESSION

OTHER_GAMES_BROKEN: NO (none detected in stated scope)  
EXISTING_OTTTRACKER_FEATURES_INTENTIONALLY_CHANGED: NO  
UNRELATED_FILES_MODIFIED: NO (by this task; existing work preserved)

### FINAL

CLASSIC_SNAKE_GENUINELY_UPGRADED: YES  
ALL_15_CHALLENGES_VERIFIED: YES  
PROFESSIONAL_QUALITY: YES (local acceptance, no unsupported numerical rating)  
READY_FOR_PRODUCTION_REVIEW: YES — review only, not deployment/device sign-off

## Files and future release scope

Runtime (frontend only):

- `frontend/src/games/Snake.jsx`
- `frontend/src/games/ArcadeGame.jsx` — Snake-only branches
- `frontend/src/games/snakePresentation.js`
- `frontend/src/games/SnakeChallenges.jsx`
- `frontend/src/games/snakeChallengeData.js`
- `frontend/src/games/snakeChallengeEngine.js`
- `frontend/src/games/snake-challenges.css`

Tests:

- `frontend/src/games/snakePresentation.test.js`
- `frontend/src/games/snakeChallenges.test.js`
- `frontend/src/games/SnakeChallenges.test.jsx`

QA/report:

- `scripts/snake_upgrade_qa.cjs`
- `scripts/snake_mobile_edges_qa.cjs`
- `scripts/snake_sustained_qa.cjs`
- `scripts/snake_scope_check.cjs`
- `docs/snake-upgrade-20261009.md`

Generated preview/evidence live under `tmp/snake-20261009/`, not production payload. Source/test/compiled SHA-256 inventory: `scope-manifest.json`. **96 other game files byte-identical** to the staged pre-Snake baseline. No backend, auth, SEO, production config or other-game source changes by this task. The dirty tree contains unrelated preserved work. A future release must reconcile these seven runtime files onto the latest approved production frontend baseline, then rebuild/preflight; do not blindly deploy the entire dirty-tree local dist. No API/worker/data/migration/public-artwork changes or Docker candidate image generated by this task.

## Media

Evidence images include `arena-select-390x844.png`, `mission-15-320x844.png`, `mission-clean-path-desktop.png`, `mission-hazard-watch-desktop.png`, `complete-390x844.png`, all fifteen desktop mission images and six-layout screenshots. `snake-gameplay.webm` records native-touch fixture play, not physical-device capture. No comparable historical before screenshot was captured; later ranked-mode images must not be mislabeled as historical before images.

## Limitations and physical-phone checklist — OUTSTANDING

Android Chrome, iPhone Safari and Safari/WebKit **not signed off**. Real FPS, battery/thermal behavior, browser bars/safe areas and assistive technology remain unverified. Optional magnet/random arena events intentionally omitted; no new challenge audio or free-play arena mode. Existing ranked sound/editions retained.

Use the local candidate or isolated staging fixture without production ranked score submissions:

1. Check Android Chrome/iPhone Safari portrait/landscape, browser bars expanded/collapsed, safe areas and enlarged text. No sideways movement; outside-board scrolling works.
2. Complete First Growth and, with isolated unlock fixtures, Narrow Passage, Shield Runner, Portal Circuit and Apex Serpent. Check food expiry, powers, gates, warnings, results/replay/next and reload persistence.
3. Rapid right→up→left swipes/D-pad; direct reversal rejected. Tiny/cancelled/interrupted swipes and repeated taps must not double-act or scroll the active board.
4. Pause/resume/restart; keyboard where available, including after D-pad focus. Background/return freezes clocks until resumed.
5. Rotate while moving and paused; preserve the run, accurate coordinates and reachable controls.
6. Reduced motion, private/denied storage and clearing data: no crash, with clear device-only persistence messaging.
7. Play 5–10 actual minutes at speed with repeated restarts. Record device/OS/browser versions, responsiveness, heat/battery and any failures before marking physical checks complete.
