# Movie Rush and Meteor Defender — featured campaign upgrade

Local implementation and verification completed on 2026-10-03. Production was not deployed or modified. This document supersedes the Movie Rush and Meteor Defender Remix descriptions in `games-mastery-quality-pass.md`; the other games retain their existing mechanics.

## Movie Rush: Premiere Night

Three 40-second acts move from a grand picture house to a rooftop screening and a festival finale. Each scene has original Canvas scenery and distinct cinema collectibles. Director goals reward popcorn, film reels, and golden-ticket collection. Precision catches earn bonuses; ten consecutive catches trigger double-point Spotlight. Audience energy makes missed treats consequential, while cyan guards absorb bomb hits. The ticket magnet attracts treats, not bombs.

Intermissions require an explicit choice between a wider tray, magnet recharges, or life/audience recovery. Choices last for the run. Completing the final act produces a separate victory recap; losing the last life cannot become a victory at the timer boundary.

## Meteor Defender: Orbital Siege

Nine waves span three sectors. Iron Crown, Prism Warden, and Event Horizon have different silhouettes and increasingly complex, telegraphed missile patterns. Normal threats include armored rocks and splitters that leave two shootable shards. A crosshair, articulated cannon, laser trails, hit flashes, base damage, and shockwave effects provide feedback.

Players switch between focused damage and triple spread, control automatic fire, and aim by pointer, keyboard, or touch buttons. Wave-clear choices improve projectile damage, firing cadence, or repair the base and replenish a shockwave. Swept projectile collision avoids tunneling; the muzzle origin now aligns with the aiming direction even for close targets. Shockwaves neither kill bosses nor award free kill points. Medals count actual destroyed threats rather than score bonuses.

## Shared integration and UX

Both games open in their featured Remix edition. Classic remains on the original engines and ranked score contract. Daily uses the featured engine with a stable UTC-day seed. Remix/Daily records remain browser-local and do not alter Classic leaderboards.

Campaign progress, contextual instructions, explicit upgrade selection, victory summaries, optional sound, pause/restart, and reduced-motion rendering are integrated into the existing arcade shell. Intermission panels participate in normal page flow, so mobile players do not need to scroll inside a small playfield to reach Continue. Existing UI/UX and styling guidance informed readable controls, clear selected states, and 44px minimum touch controls; no new component framework or external art dependency was added.

The workspace also contains four separate multiplayer games. Two minimal compatibility fixes were needed for the shared build: a dedicated default room-game layout was provided without changing the named solo layout, and landing cards no longer assume every entry supports Remix. Catalogue tests now distinguish the nineteen solo engines from those four room-based routes. Multiplayer gameplay itself was not upgraded or end-to-end verified in this pass.

## Verification

- `npm test -- --reporter=dot`: 338 tests passed across 27 files.
- `npm run build`: succeeded. Existing React Router directive warnings are nonfatal.
- Engine regressions cover precision/Spotlight/guards, upgrade idempotency, timer-boundary death, swept collision, splitter rewards, all three boss patterns, shootable warnings, ability accounting, capped upgrades, deterministic Daily, and rendering without RNG/state mutation.
- Six deterministic control-policy simulations complete both entire campaigns across seeds 1, 42, and 2026 using normal engine actions. These demonstrate beatability, not human enjoyment or an industry quality rating.
- Both game pages checked at 375×812, 768×1024, and 812×375: no horizontal document overflow and no game-control button below 44px height. Temporary viewport overrides were reset.
- Real browser play completed Meteor waves 1–3 and defeated Iron Crown (1,050 points, 1/3 bosses), with damage upgrades carrying forward. Field engineer then restored base shields to 5/5 and one shockwave before wave four was paused.
- Mobile intermission verified all choices and Continue in page flow; Continue was disabled until a choice was selected. The panel had equal client/scroll height (568px), with relative positioning and visible overflow.
- Movie Rush verified active movement/magnet graphics, audience/catch feedback, local completion without changing the online best, Daily selection, Escape pause, clean restart, and return to Classic. Full three-act completion was verified by automated simulations, not claimed as a browser playthrough.
- No browser console errors recorded on the two game pages. The shared landing page rendered its four room-based card labels successfully, and its Movie Rush card opened the featured Remix page. Its full card catalogue is also covered by the rendering regression test.

## Local preview and proof

Use `npm run dev -- --config vite.games-local.config.js` from `frontend`. Its API proxy targets only the disposable Games QA backend on loopback port 8018; it does not proxy production. If needed, start that backend from the repository root with `.venv/Scripts/python.exe -m scripts.games_local_preview`.

- Movie Rush: http://127.0.0.1:5188/games/movie-rush
- Meteor Defender: http://127.0.0.1:5188/games/meteor-defender
- Screenshots: `tmp/games-featured-movie.png`, `tmp/games-featured-meteor.png`, `tmp/games-featured-mobile-upgrades.png`, and `tmp/games-featured-first-boss-clear.png`.

This is a completed local campaign/polish pass, not a substantiated “10/10” industry rating. Human playtesting is still the evidence needed to judge challenge, clarity, replay value, and enjoyment.
