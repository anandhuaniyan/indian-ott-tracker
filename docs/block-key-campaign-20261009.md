# Block & Key Puzzle — local campaign upgrade

Date: 9 October 2026. No deployment, image build, migration, database reset or Cloudflare change.

## OVERALL

- BLOCK_KEY_UPGRADE_COMPLETE: YES — subject to the validation evidence and physical-device limitations below.
- PRODUCTION_DEPLOYED: NO
- CURRENT_GAMEPLAY_PRESERVED: YES

The existing game is a connected-block-clearing, two-chamber puzzle, not a player-movement maze. Its Classic, Remix and Daily score game remains intact. The new **Explore campaign · unranked** entry adds a separate, progressively unlocked movement campaign without replacing that identity. Entering campaign leaves the current score run; the entry explains this.

Before editing, the current wrapper, BlockEngine, Remix/mastery, score/session integration, routes/lazy loading, mobile audit, relevant tests and working tree were inspected. No applicable AGENTS.md was found in the checked repository/frontend and ancestor locations. Unrelated dirty-tree work was preserved.

## CAMPAIGN

- TOTAL_AUTHORED_LEVELS: 30
- BEGINNER_LEVELS: 8
- INTERMEDIATE_LEVELS: 8
- ADVANCED_LEVELS: 8
- EXPERT_LEVELS: 6
- SOLVABLE_LEVELS: 30
- UNVERIFIED_LEVELS: 0
- LEVEL_SELECT: PASS
- PROGRESSION: PASS
- LOCAL_PROGRESS_SAVE: PASS

Every level is a fixed hand-authored layout, not a random/generated filler board. Each has a distinct layout, purpose and authored contextual hint. Checked-in intended solution traces define par. A bounded breadth-first validator independently confirms shortest exit paths; every trace is replayed through the actual move rules in regression tests. All four optional rune paths are also solved and replayed. The runtime never runs the validator in a render/animation loop.

Chambers in progression order:

- Beginner: First Light, Around the Corner, Brass Promise, The Key Alcove, A Little Extra, Sapphire Passage, Crimson Gallery, Two Seals.
- Intermediate: The First Circuit, Return Circuit, Lock and Circuit, Circuit Loop, Cargo Corridor, Room to Turn, Hold the Bridge, The Long Bridge.
- Advanced: Golden Cargo, Crossed Colours, Three Signatures, Eastbound, Bent Current, Circuit Treasure, Hidden Sapphire, Bridge Keepsake.
- Expert: Circuit and Bridge, Three Key Vault, Current Vault, Two Loads, The Keepsake Vault, The Last Chamber.

Only level 1 starts unlocked. Completing a chamber unlocks the next; completed chambers remain replayable. The level select shows tier, number/name, lock state, completion/stars, best moves and rune completion. Unlocking is derived from the validated completion record, rather than trusting a separate arbitrary unlocked-level number.

Versioned `otttracker.block-key.campaign.v1` saves completed levels, best moves, highest stars and rune status. Replay preserves better historical results. Missing/corrupt/unsupported-schema data safely falls back; invalid/unknown entries are discarded, and storage write failures produce a session-only warning. No account sync or unfinished-level autosave. Clearing browser data removes this device-local campaign record, not online scores.

## MECHANICS

- KEYS_GATES: PASS
- MULTIPLE_KEY_TYPES: PASS — blue circle, red triangle and gold hexagon; gates share their matching shapes, not color alone.
- SWITCHES: PASS — persistent toggle; reentering toggles the striped circuit back.
- PRESSURE_PLATES: PASS — every ring plate must remain occupied, normally by a crate while crossing. Moving off the final occupied plate cannot use stale occupancy to cross a gate.
- MOVABLE_BLOCKS: PASS — push only, never pull; walls/blocks/gates constrain pushes.
- ONE_WAY_TILES: PASS — arrows constrain departure direction, as explained in the legend.
- RUNES: PASS — optional, tracked separately from efficiency stars.
- PORTALS: NOT IMPLEMENTED
- ICE_TILES: NOT IMPLEMENTED

State is confirmed before rendering/animation. Invalid moves do not increase moves or add undo history. Maps and state are separate; undo snapshots restore player, crates, keys, opened gates, circuit, rune and moves. No unreliable solver-driven auto-fail/dead-state detection. Undo and Restart recover mistakes/softlocks. On completed levels, use Replay; Undo is disabled after completion.

## QUALITY OF LIFE

- UNDO: PASS
- RESTART: PASS
- HINTS: PASS — one limited authored clue per chamber, dismissible; never executes a solution.
- STARS_MEDALS: PASS — 3 at/under par; 2 within 25% above par (minimum 3 extra moves); 1 for any successful completion.
- NEXT_LEVEL_FLOW: PASS
- REPLAY: PASS

Rune completion is an independent replay objective. A rune detour can intentionally exceed the shortest exit par; players can pursue efficiency and optional keepsakes separately. Hints and undo are allowed in this noncompetitive campaign and never alter ranked score semantics.

Completion results are below/outside the board, show moves/par/stars/rune/personal best, and provide Next level, Replay and Level select. The result heading receives non-scrolling focus. Final chamber completion offers replay/level select rather than an invalid next level.

## ANIMATION / GRAPHICS

- PLAYER_MOVEMENT: PASS — short confirmed-state grid slide.
- BLOCK_PUSH: PASS — stable crate identity slides to its confirmed location.
- KEY_PICKUP: PASS — short pickup fade into collected inventory state.
- GATE_OPEN: PASS — restrained collapse/fade, including circuit and pressure state changes.
- RUNE_EFFECT: PASS — glow and pickup lift/fade.
- COMPLETION_ANIMATION: PASS — restrained highlight/fade with readable results.
- PROFESSIONAL_VISUAL_QUALITY: PASS as a local design-review judgment, not an objective industry rating or physical performance certification.

Original SVG explorer/key/crate artwork, stone/floor markings, depth, shadows and gate patterns introduce a coherent chamber presentation without replacing the current score game's graphics. No emoji main artwork or heavy engine dependency. New campaign is a separate lazy-loaded chunk (~24 kB minified JS, ~4 kB CSS); there are no campaign frame timers or continuous idle animations. CSS transform/opacity transitions respond to state changes, not vice versa.

## CONTROLS AND RESPONSIVE

- DESKTOP_KEYBOARD: PASS — arrows/WASD; Z undo, R restart, H hint, Escape pause. Ctrl/Cmd/Alt shortcuts and repeated keydown are not intercepted.
- MOBILE_TOUCH: PASS in Chromium touch emulation.
- MOBILE_SWIPE: PASS in native CDP touch emulation — one confirmed move per swipe, threshold, cancellation, no tiny-control dependency.
- REDUCED_MOTION: PASS — transitions/reveal disabled by scoped preference rules; verified at 320px.
- 320PX: PASS
- 375PX: PASS
- 390PX: PASS
- 430PX: PASS
- LANDSCAPE: PASS — 667×375, compact side panel.
- DESKTOP_1440: PASS
- HORIZONTAL_OVERFLOW: NO in checked layouts.

The responsive SVG fits its container/available height; player/tile/crate coordinates share one viewBox. No content is merely clipped to hide page overflow. Controls are outside the board. Primary campaign controls checked at ≥44×44 CSS pixels. Normal scrolling remains outside the swipe board; the Board swipe toggle also restores normal scrolling over the board. Pointer cancellation and viewport rotation preserve confirmed state. This is responsive resizing, not a new pan/zoom camera.

Real touch revealed a browser compatibility-click gap immediately after a captured SVG swipe. Campaign buttons therefore use a verified touch release (same button/pointer, small displacement, no cancellation) and suppress the subsequent native compatibility click. Keyboard and mouse click behavior stays native. Regression tests and browser checks verify no double movement, including the first Undo tap after a swipe. Cancelled/dragged button gestures do not act.

## SCORING

- EXISTING_RANKED_SCORING_CHANGED: NO
- EXISTING_SCORE_COMPATIBILITY_PRESERVED: YES

The original BlockEngine, public score/session APIs, score limits, Remix/mastery, Daily seed behavior, authentication and admin score management are unchanged. Original scoring remains: cleared group size ×25, first key/gate award 200, final completion award `max(100, 800 − clears ×20)`. The original connected-pair solvability regressions still pass.

Campaign uses the existing shell/leaderboard read path for consistency but never calls run.begin, run.finish, score submission or arcade-profile recording. It earns no competitive points. Existing anonymous/authenticated score-mode behavior remains in ArcadeGame. No existing scores were reset.

## TESTS

- FRONTEND: **675 passed / 0 failed across 50 files**, after the final touch action fix and regression test. `tmp/block-key-20261009/full-tests.json`.
- BACKEND_GAME_TESTS: **39 passed**, 24 existing deprecation warnings; `.venv/Scripts/python.exe -m pytest tests/test_games.py -q`.
- PRODUCTION_BUILD: **PASS**, 130 transformed modules, ~0.9 seconds for final runtime build. Existing React Router `use client` bundling warnings remain.
- BROWSER_CHECKS: production build without HMR, real keyboard/native CDP touch, isolated fake identity/SQLite. Final evidence: `tmp/block-key-20261009/evidence/results.json`.

Final run finished at **07:51:12 UTC**: all six layouts passed, zero unexpected errors/HTTP failures, zero production writes, six contexts closed, zero remaining contexts, browser closed. Only the confirmed task-owned fixture process was stopped afterward; port 5193 was verified closed. Production services were not stopped.

The candidate stage is `tmp/block-key-20261009/stage-frontend`, copied from the verified Pixel/mobile/SEO source stage with only Block & Key changes overlaid. It excludes unrelated current working-tree changes deliberately. Full tests are for this scoped candidate, not a claim that every unrelated dirty-tree change builds.

Browser coverage uses 320×844, 375×812, 390×844, 430×900, 667×375 and 1440×900. All sizes cover level select, move, undo, restart, hint, completion, replay, next, persistence/reload, catalogue and original score-mode smoke. Touch sizes additionally cover actual swipe/cancel, rotation, and real directional-pad completions of levels 15, 23, 28 and 30. Later mobile levels use an explicitly isolated local-progress fixture to unlock them; that is not claimed as real-input completion of the whole campaign on mobile. Desktop completes all 30 through actual keyboard input, then all four rune solution paths. No unexpected console errors, HTTP failures or score submissions are accepted.

Tests cover fixed layout integrity, optimal trace verification, all key/gate dependencies, blocked/wrong-key movement, switches, strict multi-plate behavior, block pushing, one-way rules, rune paths, undo/restart snapshots, completion, stars, unlocking, persistence and malformed/quota failures. A deliberately impossible board must validate unsolvable, preventing false-positive level acceptance.

Initial QA failures are retained, not acceptance evidence: the impossible introductory crate layout and bypassable gate routes were repaired before validation; the touch compatibility-click gap was fixed in campaign controls; ambiguous duplicate Level select selectors were scoped in QA; an immediate rune-storage assertion was changed to await the real persistence effect rather than sampling before it ran. The initial unit invocation lacked the required DOM environment; each new test file now explicitly declares jsdom without modifying unrelated Vite configuration.

## REGRESSION

- OTHER_GAMES_BROKEN: NO found in the relevant test/smoke evidence; this is not an exhaustive physical-device replay of every game.
- EXISTING_OTTTRACKER_FEATURES_INTENTIONALLY_CHANGED: NO
- UNRELATED_FILES_MODIFIED: NO

Scoped hash comparison against the current Pixel candidate confirms **158 baseline files unchanged**, five runtime changes and two new test files; no baseline file removed. The original Pixel upgrade and shared ArcadeGame/engines, GameLayout, catalogue, route configuration, multiplayer, mobile fixes and SEO/config are preserved byte-for-byte in this stage. Manifest: `tmp/block-key-20261009/scope-manifest.json`; build contains 54 files.

Browser smoke covers the Games catalogue and Pixel Art Puzzle, Farm & Build, Bubble Shooter, Fruit Merge, Color Sort and Classic Snake. Relevant game, multiplayer, shell and site tests are included in the 50-file full run. This task did not intentionally edit homepage, search/Deep Search, movie pages, Calendar, Donations, Request Movie, auth or admin.

## FILES

Runtime:

- `frontend/src/games/BlockKey.jsx` — preserved score-mode wrapper plus lazy campaign entry.
- `frontend/src/games/BlockCampaign.jsx` — campaign UI, responsive SVG, input, undo/restart/hints/results and shell integration.
- `frontend/src/games/blockCampaignLevels.js` — 30 authored layouts, purposes/hints and checked-in solution traces.
- `frontend/src/games/blockCampaignEngine.js` — confirmed-state mechanics, bounded validator, stars and versioned local progress.
- `frontend/src/games/block-campaign.css` — scoped chamber visuals, responsive controls and reduced motion.

Tests/tooling/report:

- `frontend/src/games/blockCampaign.test.js`
- `frontend/src/games/BlockCampaign.test.jsx`
- `scripts/block_campaign_qa.cjs`
- `scripts/block_campaign_scope_check.cjs`
- `docs/block-key-campaign-20261009.md`

Screenshots/recording in `tmp/block-key-20261009/evidence/`: `level-select-<viewport>.png`, `board-<viewport>.png`, `complete-<viewport>.png`, `mechanics-<level>-<viewport>.png`, `expert-board-desktop.png`, and `block-key-gameplay.webm`. These show actual browser input flows, not a graphics-only mockup.

## FINAL / LIMITATIONS

- BLOCK_KEY_GENUINELY_UPGRADED: YES
- ALL_AUTHORED_LEVELS_VERIFIED_SOLVABLE: YES
- PROFESSIONAL_QUALITY: YES for local review; playtesting can still refine difficulty and art.
- READY_FOR_PRODUCTION_REVIEW: YES only with the final passing evidence above; **not deployed or physically signed off**.

Physical Android/iPhone, Safari/WebKit, VoiceOver/TalkBack and hardware frame-rate/battery checks remain unverified. The 30-level difficulty labels are authored design judgments, not measured player difficulty. Portals/ice and automatic reliable dead-state detection are intentionally not included. Campaign progress is device-local and completion-only.

Physical checklist: verify arrows/swipes/D-pad at each tier, quick tap after swipe and cancellation, undo/restart/hint, key shape readability, multi-plate puzzle, optional rune replay, completion/next flow, browser-bar resize/rotation, page scrolling and swipe toggle, storage/reload, reduced motion, keyboard/focus and screen-reader labels. Record device/OS/browser before claiming sign-off. Use isolated QA, never production score submissions.

The inspected [UI/UX skill](C:/Users/anadh/.agents/skills/ui-ux-pro-max/SKILL.md) and [UI styling skill](C:/Users/anadh/.agents/skills/ui-styling/SKILL.md) informed non-color key shapes, readable focus/controls, gesture alternatives, scoped motion and responsive side-panel layout. Existing CSS/React/SVG architecture was reused instead of adding a new UI/game framework.
