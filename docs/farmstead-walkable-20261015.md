# Farmstead walkable farm — local implementation

## Player-facing change

Farmstead now defaults to an original illustrated, walkable farm with a straw-hatted farmer, barn, pond, well, trees, soil rows, paths and fence. Tap a bed to walk there before planting/harvesting; tap paths to move without farming. Arrow/WASD keys and four touch buttons move the farmer. E / Work bed performs the nearby action. Destination selection provides a large-control alternative on small screens. Enlarge/Fit farm supports closer inspection with intentional internal scrolling.

Walking is interruptible. A replacement destination, manual movement, Stop, Escape, hidden page, completion, contract replay or unmount cancels queued work. The selected seed is captured when a destination is chosen. Walking does not advance days or change currency. The original Bed overview remains available.

The eight contracts, irrigation, crop rotation, versioned local completion storage and original Classic/Remix/Daily engines were preserved. There is no new ranked submission path. UI Styling and UI/UX guidance informed semantic controls, large touch alternatives, scoped keyboard handling and reduced-motion support.

## Scope

Runtime edits for this continuation: `frontend/src/games/Farmstead.jsx`; new `FarmWorld.jsx`, `farmWorld.js`, `farm-world.css` in the same directory. Tests: adjusted `Farmstead.test.jsx`, new `FarmWorld.test.jsx`, new `scripts/farmstead_world_qa.cjs`. No backend, catalogue, production or other-game source edits in this continuation. Existing unrelated working-tree changes are preserved.

## Actual validation

- Final full frontend regression: 1,058 tests / 84 files passed, including hidden-page and completed-contract movement cancellation.
- Local fixture bundle and full production build both passed. Existing React Router use-client warnings are nonfatal.
- Isolated production-mode browser interactions passed in Chromium (Edge), Firefox and WebKit; no unexpected console errors, HTTP errors, external requests or non-GET API requests.
- 18 viewport checks: each engine at 320×740, 390×844, 430×932, 740×360, 768×1024 and 1440×1000. No horizontal page overflow; all nine bed hit targets at least 44×44.
- Walk-before-plant, harvest, cancellation, destination picker, enlarge/fit, orientation resizing, reduced-motion transition removal, replay, first-contract completion, local persistence and next-contract flow exercised. Pure tests prove all nine beds reachable and preserve all eight solvable contract models and edition scoring.
- Screenshots: `tmp/farmstead-world-20261015/farm-{320,390,430,740,768,1440}.png`. Chromium gameplay WebM and sanitized raw results are in the same directory.

## Limitations / review

This is a more interactive casual 2D farm, not a simulation comparable with a mature commercial farming game. Day growth remains turn-based by design. Small-phone fitted artwork is compact; enlarge and destination controls are the alternatives. Full contract completion through the new walking interface for all eight contracts was not performed; model solvability and retained overview remain covered. No new long-duration memory/frame-rate soak has been run for the walking scene; previous overview soak results must not be treated as walking-scene evidence. Physical Android/iPhone, spoken VoiceOver/TalkBack and lower-powered real-device performance remain pending. Browser WebKit is not physical Safari sign-off.

## Release status

LOCAL ONLY. No Docker image built or deployed; no production service, data or configuration touched. Previous frozen Farmstead payload/release plan is stale for these new runtime files. A fresh isolated frontend payload, safety review and explicit deployment approval are required before release.
