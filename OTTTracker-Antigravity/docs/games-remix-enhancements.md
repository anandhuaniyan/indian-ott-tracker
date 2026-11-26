# Games graphics and Remix enhancement pass

Implemented locally after the 18-game production beta. This pass has **not been deployed**. No API, database, production container, or leaderboard data was changed.

## Experience

- Original procedural 2D scenery across all 18 playfields: theatre curtains and seating, orchards, an underwater reef, layered skylines, planetary environments, laboratory shelves, a studio, vault masonry and circuit details.
- Faceted gems, dimensional puzzle tiles/floors, fruit faces and evolution strip, Movie Rush lives/streak indicators, a Color Rush countdown dial and Memory sequence progress.
- Optional synthesized score sounds, off by default. No external assets or dependencies added.
- Separate Classic and Remix selectors. Classic retains ranked scoring; Remix never creates a score session or submits a score.
- Each Remix has a game-specific ability and three in-run medal targets. Abilities work through a visible button or E while the playfield is focused.
- Pause can explicitly end a run so players can switch editions. Restart resets all ability charges and mission progress.
- Reduced-motion users retain essential gameplay but do not receive ambient scenery motion, rain or particle effects.

## Game-specific additions

- Farm & Build: Market Day opens nine plots and gives three 12-second irrigation boosts; harvest targets.
- Bubble Shooter: Deep Reef starts at level 3; five loaded-color swaps; bubble-clear targets and ceiling-pressure HUD.
- Fruit Merge: a one-fruit reserve, swappable once between drops; largest-fruit targets.
- Color Sort: five-color start and three legal-pour hints; completed-level targets. Out-of-range tube number keys are safely ignored.
- Pixel Art: three original 16×16 studio pictures, connected-region flood paint, painted-cell targets and existing contained zoom.
- Block & Key: larger chambers, largest-accessible-group surveys and cumulative key targets.
- Snake: three focus-time charges slow movement without removing wall or self collisions; apples-eaten targets.
- Neon Lane: faster starting circuit, barrier-clearing pulses and energy targets.
- Tower Drop: narrower foundation, temporary stabilizer and floor targets.
- Orbit Escape: later-stage hazard patterns, repulsor and crystal targets.
- Movie Rush: six-second reward-only magnet and best-streak targets; bombs are not attracted.
- Meteor Defender: armored meteors eligible from the start, shockwaves and shot-down targets. Shockwaves award no points.
- Bridge Runner: narrower platforms, landing projection and crossing targets.
- Gravity Flip: later-stage hazards, phase-clearing bursts and passed-hazard targets. Cleared hazards award no points.
- Color Rush: word/ink rule-switching start, timer-restoration capsules and answer targets.
- Memory Blitz: nine-pad start, sequence replay with partial-input reset and pattern targets.
- Number Merge Rush: reserve tile with one swap per drop; timer continues running; largest-tile targets.
- Laser Maze: 9×9 facility, three-second EMP disabling every beam while preserving the laser clock, and core targets.

## Verification

- Full frontend suite: **243 passing tests across 20 files**.
- Production frontend build: **passed**. Existing React Router `use client` bundling warnings remain non-fatal.
- Browser: all 18 Remix editions started; each ability button exercised; no browser errors in that smoke pass.
- Responsive checks: all 18 Remix pages at 375px and 768px; no horizontal page overflow and no main buttons below the checked 43px height threshold.
- Visual inspection: Movie Rush, Farm & Build, Color Rush and Fruit Merge on desktop; Pixel Art on a 375px phone viewport.
- Pixel Art: flood paint worked through E; mobile zoom stayed within its scrollable viewport (720px artwork, 289px viewport), without widening the page.
- Farm: end-challenge flow displayed the local-only result; Classic leaderboard unchanged.
- Tests cover ability limits, reserves, hints, EMP, score isolation, restart/edition switching, rendering of both editions for every engine, and deterministic separation of visual randomness from gameplay randomness.

## Scope and remaining evaluation

Remix medals are in-run progress, not a persistent account achievement system. Remix has no online leaderboard. This is a 2D graphics/gameplay enhancement, not a 3D-engine rebuild. Longer playtesting and user feedback are still needed to judge difficulty balance and the subjective quality of each game.

Local preview: http://127.0.0.1:5188/games (isolated preview API on port 8018). The public production beta is unchanged.
