# Farmstead Valley expansion — local review

## What changed

The previous 20 × 18 map is now 36 × 26 tiles (1152 × 832 world units), 2.6 times its previous area. The original nine productive beds and all eight contracts remain unchanged. New explorable areas are the village market, orchard/meadow and riverside. Paths connect the growing beds to these areas, with a farm gate opening, sheep enclosure, fruit trees, fountain, benches, striped market stalls, produce crates, vendors and visiting buyers. All graphics are original code-native SVG; no downloaded artwork or new runtime dependency.

Close-up exploration is now the default, instead of making the larger world tiny on a phone. The map has intentional internal scrolling; the page itself still scrolls normally. Fit farm gives a complete overview, Enlarge farm restores close-up, and Follow farmer keeps the character visible. Manual map interaction suspends tracking; destination shortcuts resume it. Large destination/bed selectors and directional buttons remain available. The desktop farm area is widened only while this scene is mounted.

Planting now includes visible hoe swings, soil particles and a seed emergence effect. Harvesting retains existing coin feedback. Buyers arrive on each game morning and show basket/purchase feedback on harvest. Pause visitors and reduced-motion support are provided. These are visual representations of the existing automatic harvest sale, **not a separate customer-demand economy**: visitors never call farmAction, create extra coins, or require the player to wait. No change to crop costs, growth days, sale values, rotation, irrigation, local progress format or Classic/Remix/Daily scoring.

## Files changed in this continuation

- `frontend/src/games/FarmWorld.jsx`: expanded scene, camera following, place controls, cultivation and market feedback.
- `frontend/src/games/FarmVillage.jsx`: new original village scenery, vendors and buyer animation.
- `frontend/src/games/farmWorld.js`: expanded navigation bounds, destinations and obstacle collision.
- `frontend/src/games/farm-world.css`: scene layout, enlarged viewport, motion and responsive controls; consolidated old overrides.
- `frontend/src/games/FarmWorld.test.jsx`: extended navigation, economy isolation and buyer tests.
- `scripts/farmstead_world_qa.cjs`: expanded browser interaction tests and media capture.
- This report. Earlier implementation and unrelated working-tree changes preserved.

## Verification evidence

- Final full frontend suite: 1,060 tests / 84 files PASS after obstacle refinements (32.25 seconds).
- Focused Farmstead suite: 27 tests / 4 files PASS, covering original eight-contract solvability, irrigation/rotation/storage, original scoring and new navigation/visitor behavior.
- Production frontend build PASS; only nonfatal existing React Router use-client warnings and the explicit out-of-root build-output notice.
- Isolated compiled-bundle browser checks PASS in Chromium/Edge, Firefox and WebKit: 18 viewport checks across 320×740, 390×844, 430×932, 740×360, 768×1024 and 1440×1000. No horizontal page overflow; close-up bed targets ≥44×44 CSS pixels. Fit overview is intentionally miniature; the full-size destination selector provides the touch alternative there.
- Actual interactions: walk/plant, hoe/soil effect presence, stop-before-arrival, day advancement, harvest, exact original coins, destination picker, fit/enlarge, travel to market/orchard/riverside without extra rewards, visitor pause/resume, resize, reduced motion, replay, retained overview completion, persistence and next contract. No unexpected console/HTTP errors or non-GET API requests. Synthetic API fixtures only; no backend or production connection.

## Media

Latest screenshots and gameplay WebM: `tmp/farmstead-valley-20261015/`.

- `valley-overview-desktop.png`: whole expanded map.
- `market-mobile.png`, `market-desktop.png`: buyers and village square.
- `cultivating-mobile.png`: farmer working and soil feedback.
- `farm-320.png`, `farm-390.png`, `farm-430.png`, `farm-740.png`, `farm-768.png`, `farm-1440.png`: responsive close-up views.
- `results.json`: sanitized browser evidence; `.webm` is the automated gameplay recording (the newest timestamp is the final run).

## Remaining limitations

Android Chrome and iPhone Safari physical-device checks remain pending, as do spoken VoiceOver/TalkBack checks. Browser WebKit is not physical Safari sign-off. No new long-duration soak or low-powered physical-device frame-rate certification was performed. All eight contracts are model-tested; browser completion covers the first contract and next flow, not every contract through the walking view. Scenery is 2D vector illustration, not photorealistic/3D. Orchard and sheep are scenery, not additional crop/livestock economy mechanics. This is a larger, more interactive casual farm, not a substantiated 10/10 commercial simulation.

UI/UX skill guidance informed scoped gestures, full-size alternatives to miniature map targets, meaningful interruptible animations and reduced-motion support.

## Release status

LOCAL ONLY. No image build, deployment, migration or production change. No other game implementation, authentication, backend, SEO or production configuration edited. Earlier frozen Farmstead release payload is stale: any eventual release needs a freshly scoped frontend candidate and explicit deployment approval.
