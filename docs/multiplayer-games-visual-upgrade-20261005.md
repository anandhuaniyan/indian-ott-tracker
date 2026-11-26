# Four-game graphical and gameplay upgrade — 2026-10-05

Status of this original artwork pass: implemented and verified locally. This pass supersedes the graphics and manual-rejoin limitations in `multiplayer-games-upgrade-20261005.md`. The later production deployment, safeguards, route correction and live verification are recorded in `games-production-upgrade-20261005.md`; the local-only results below are retained as historical evidence.

## Delivered in this pass

- Property Empire: original illuminated city environment, architectural district illustrations, six distinct seat-token shapes, tactile pip dice, mortgage texture, selected-district portrait, computed current rent, complete-set progress and legal management controls. Developed colour groups cannot be broken by trading, including stale offers. Computer opponents retain cash reserves; Hard bidders value completing a district.
- Five Lines: framed rank/suit board, larger cards, numbered dimensional chips, protected-chip shields, animated completed-sequence trails and readable sequence coordinates. Optional tactical suggestions use only the public board and your legal spaces. Normal/Hard computers block threats, evaluate jack removals and exchange blocked cards.
- Color Clash: emerald felt and wood/gold rail, engraved illustrated card faces, layered deck/discard, direction medallion, brief arrival effects and deal/colour/playable-first hand sorting. Sorting preserves server card indices. Hard computers prioritize legal disruptive plays against small hands, while preserving wild-draw-four legality.
- Reverse Chaos: its own purple arena and rail, original Shield/Mirror/Swap/Reverse symbols, explicit counter windows and improved Hard hand-swap target selection.
- Shared: one-click Normal-computer matches, per-game room restoration after reload, native fullscreen/fallback, contextual action guidance, latest-action feedback, trophy and short one-shot victory confetti. No new frontend packages or external font/art requests.
- Accessibility-oriented UI/UX skill guidance influenced native controls, labelled symbols, 44px-or-larger Five Lines cells, keyboard navigation, internal board scrolling and optional nonblocking motion. OS reduced-motion preferences override the in-game motion option. Sound is off initially and requires a user gesture. These measures are not a complete assistive-technology audit.

Room restoration saves only the confirmed room code in sessionStorage; identity remains server-authenticated and other players' hands are not stored. Explicit leave removes that code. Restarting the disposable preview still erases its server rooms.

## Verification for this pass

- Full frontend suite: **418 passed across 34 files**. Includes quick-match sequencing, preference restoration, fullscreen fallback, sorted-card index preservation, stale-dialog cleanup, public-board hints, protected trails, room restoration and strategy tests.
- Targeted backend: **77 passed** (`tests/test_multiplayer_upgrade.py` and `tests/test_games.py`). Includes 32 seeded full Hard-computer simulations and new developed-group trade, blocked-card exchange, removal-threat and legal-attack tests.
- Frontend production build: passed, 102 modules. Existing React Router `use client` warnings remain. One sandboxed build attempt was blocked by parent-directory read access; the approved local build succeeded.
- Actual visible browser matches against a Normal computer completed: Property Empire **29 turns**, Five Lines **44**, Color Clash **43**, Reverse Chaos **17**. City and Five Lines were won by the computer; both card games by the disposable human. This is functional QA, not a balance claim.
- Five Lines showed **two completed trails and ten protected chips**. Its hint was displayed, arrow navigation changed focus and Enter played the hinted square.
- Property Empire: quick start, purchase, reload recovery with the same ownership/cash, native fullscreen enter/exit and a fresh rematch exercised. Real dice pips and city image loading checked. An empty-pip layout issue discovered visually was corrected.
- All four games had no document-wide horizontal overflow at portrait 375×812 and landscape 812×375 overrides. Effective content widths were 360 and 797 due to scrollbars. Five Lines cells measured at least 44.29px; wide city/grid boards scroll inside their panels. Physical-device and assistive-technology testing remains outstanding.
- Motion-off mode had no active chip/trail/action animations. Sound enabled after a gesture, a dice action was played and sound disabled again. No browser error logs at the final check. Temporary viewport overrides were reset.
- Real Redis/two-human synchronization checks from the preceding milestone remain documented there; they were not rerun in this artwork pass. The whole-backend suite was not rerun here. Its prior unrelated Pinterest failures remain outstanding, so this is not a whole-project green release certification.

Proof screenshots are in `tmp/multiplayer-proof/`:

- `property-premium-v2.png`, `property-victory-v2.png`, `property-mobile-v2.png`
- `five-premium-v2.png`, `five-victory-v2.png`, `five-mobile-v2.png`
- `color-premium-v2.png`, `color-victory-v2.png`, `color-mobile-v2.png`
- `chaos-premium-v2.png`, `chaos-victory-v2.png`, `chaos-mobile-v2.png`

## Original artwork provenance

Mode: **built-in image generation**, new image, opaque background; not an external CLI or downloaded stock asset. Other symbols, tokens, chips and UI illustrations are original code-native SVG/CSS.

Saved application asset: `frontend/public/games/multiplayer/property-city-v2.png` (1254×1254, 2,390,233 bytes). It is loaded only by the Property Empire game, not the initial website bundle. A modern compressed asset variant is a future performance opportunity; this pass retains the generated original.

Original output: `C:/Users/anadh/.codex/generated_images/01a0f161-0d07-7833-8f7d-f93c7315856b/exec-df445eb6-e9f2-4236-abc5-801079b166d4.png`.

Exact prompt:

> Use case: stylized-concept. Asset type: original browser board-game environment artwork for Property Empire. Create a premium detailed isometric miniature city diorama in a square composition. A coherent cluster of colourful townhouses, glass skyscrapers, landscaped gardens, small streets, a railway station and waterfront, tactile bevelled architecture and beautiful physically rendered materials. Warm golden evening windows against deep navy/teal shadows, jade trees and restrained copper accents. Camera high three-quarter isometric, entire miniature city island visible with generous dark navy background around the silhouette. Polished modern 3D game illustration with crisp forms, soft contact shadows, deliberate lighting, charming playable-city feel. Composition must work behind a foreground HUD, strongest detail toward lower two thirds and quiet upper portion for overlay title. No people, no readable text, no lettering, no numbers, no board-game grid, no user-interface panels, no logos, no trademarks, no watermark. This is game artwork, not a screenshot or UI mockup. Save an image file for incorporation into the website project.

## Preview and next release gate

Local frontend: http://127.0.0.1:5189/games/property-empire . Local disposable API: 8019. A fresh signed-in Property Empire rematch is left open. The separate `/__games_test__` preview page can create a disposable identity if needed; it is not part of the production app.

Production release requires authorization and isolating these changes from substantial unrelated dirty work. Follow the preceding milestone's schema, secure WebSocket/proxy, Redis isolation, abuse-limit, backup/rollback and durable-log checks before an approved deployment.

This is a substantial visual and playability milestone, not an objective industry-wide 10/10 certification. Real-player balance sessions, actual phones/low-end hardware, assistive technology, connection/load stress and production-path verification are still needed. Bots remain heuristics rather than expert-search engines; rooms do not yet enforce turn clocks.
