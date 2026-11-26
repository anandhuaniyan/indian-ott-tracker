# Multiplayer tabletop polish — 5 October 2026

Status: implemented and verified locally; not deployed. This builds on the local move-animation pass documented in `multiplayer-game-motion-20261005.md`. Production services, APIs, game rules and storage were not changed.

## Scope and visual direction

- Property Empire: original isometric district illustrations with distinct station, utility, tax, event, park and detention scenes; visible development levels; six sculpted player tokens; larger property portraits; illustrated portfolio tiles; etched dice; corrected desktop board/action-desk proportions and compact, unclipped tile labels.
- Five Lines: an inlaid board, original suit silhouettes, paper playing-card faces with conventional pip layouts and mirrored corners, court crests and special-jack captions, dimensional numbered chips and protected-chip markers.
- Color Clash and Reverse Chaos: distinct green/violet felt surfaces, brass rails/inlays, engraved deck backs, illustrated action seals and multicolour wild faces, dimensional card edges, explicit playable tabs, and more polished challenge/counter panels.
- Movement: short, cancellable hand rearrangement/draw animations, stepped token hops following observed board positions, and finite landing rings. The previous draw/play/chip/dice/counter effects now use the new artwork.

The UI/UX and UI-styling skills informed consistent materials, readable labels, responsive containment and reduced-motion support. Artwork is decorative code-native SVG, not new downloaded assets; the existing city bitmap remains in use. No animation libraries or new dependencies were added.

## Implementation

New files: `frontend/src/games/TableArtwork.jsx`, `table-polish.css`, `useHandMotion.js`, `TableArtwork.test.jsx`, `useHandMotion.test.jsx`.

Integrations: `GameVisuals.jsx`, `RoomGame.jsx`, `CardTable.jsx`, `FiveLines.jsx`, `PropertyEmpire.jsx`, `TableMotion.jsx`.

Card identity uses face plus occurrence because the server supplies hand indices, not physical card IDs. Sorting still sends the current authoritative server index. Equal-face cards remain interchangeable. Geometry reads are batched, animations use transforms/opacity, and native animations cancel on newer orders, disconnect, unmount, motion-off or OS reduced-motion changes. Controls do not wait for animation.

## Verification

- Final full frontend suite: **468 tests passed across 39 files**, 19:17:50 local time.
- 19 new regression tests cover decorative SVG isolation, unique gradient IDs, action/suit/district rendering, pip counts, jack captions, team zero, stable hand keys/server indices, token-hop endpoints, hand-motion timing and cancellation.
- Production build succeeds: 108 modules; multiplayer shared JS about 43.91 kB (14.35 kB gzip), shared CSS about 55.52 kB (13.51 kB gzip), hand-motion chunk 1.08 kB (0.70 kB gzip).
- Full-suite validation exposed an existing randomized CineGuess assertion failure whenever Apple TV was chosen: its dataset label starts with a space, whereas accessible names trim whitespace. Only the two test assertions were corrected with `.trim()`; CineGuess runtime code was not changed.
- Browser verification used the isolated frontend at `127.0.0.1:5189`, with the existing disposable local multiplayer API at port 8019. Only this preview's identified Vite process was refreshed. Polling was enabled for that process because filesystem notifications were leaving old transformed modules cached.
- Actual UI moves: sorted Red 9 play in Reverse Chaos; Property Empire dice roll and end turn, observing the new moving token sculpture; Five Lines selected 9 of Spades and placed it at row 5/column 6, observing both human and computer chip effects; Color Clash sorted its hand and drew, observing the new deck-backed draw flight. Its phone wild-card dialog was opened and cancelled.
- Desktop plus 375×812 phone checks for all four games; Property Empire also checked at 812×375. No document-level horizontal overflow. Wide boards scroll inside their own containers. All city tile labels measured unclipped; the standard desktop city board fits its panel. Temporary viewport overrides were reset.
- Browser warning/error log read after the four-game review returned no entries.

## Proof

Screenshots are under `tmp/game-table-polish-20261005/proof/`:

- `property-empire-desktop.png`, `property-empire-mobile.png`
- `five-lines-desktop.png`, `five-lines-mobile.png`
- `color-clash-table.png`, `color-clash-desktop.png`, `color-clash-mobile.png`
- `reverse-chaos-desktop.png`, `reverse-chaos-mobile.png`

The card table is retained as a local browser deliverable. Screenshots show appearance, not measured animation smoothness. Physical low-end mobile performance and cross-browser/device coverage have not been established; no industry-wide “10/10” rating is claimed.

## Deployment boundary

No production deployment was performed for this request. A later deployment must include both local motion and tabletop-polish changes on the verified current production frontend baseline, exclude unrelated dirty workspace work, and use frontend-only drift checks and rollback preparation. Do not deploy the whole dirty checkout or reuse the earlier icon-only candidate unchanged.
