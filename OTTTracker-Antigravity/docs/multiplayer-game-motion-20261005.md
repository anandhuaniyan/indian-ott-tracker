# Multiplayer move animation — 2026-10-05

Status: implemented and verified locally. **Not deployed.** Production still has the icon release documented in `multiplayer-game-icons-20261005.md`.

## Scope

Property Empire, Five Lines, Color Clash and Reverse Chaos. Frontend-only presentation changes; no backend rules, database, authentication, Docker, or production-service changes. Existing unrelated working-tree edits were preserved.

- Property Empire: finite 3D-style dice tumbles; seat-coloured travelling tokens and dashed paths measured from actual board tiles; landing emphasis; cash deltas. Short clockwise travel crosses Start correctly; detention and long transfers use a direct route, not fictional intermediate landings. Purchases do not roll the dice again.
- Five Lines: chip drop/bounce and landing ring; chip lift/fade on removal; reveal newly completed sequence paths. The accessible square immediately reflects the server's latest chip state; removal ghosts are decorative. Existing square nodes, roving keyboard focus and server card indices remain intact.
- Card games: discard slam, impact ring, decorative card-back draw flight, public hand-count deltas, direction flip/spin, and confirmed Shield/Mirror/Swap effects. Other players' card faces are never inferred from counts or exposed.

`TableMotion.jsx` derives effects from consecutive server snapshots. Effects have independent identities/deadlines so rapid computer follow-up actions and duplicate broadcasts do not restart or erase a travelling token. New movement replaces an old route. Expiry, disconnection, rematches, room changes, preference changes and unmount cancel decoration. Initial/reconnect snapshots are not replays. Game input and legality never depend on animation completion.

No animation library, new image asset, inline style attribute, or CSP relaxation was added. Native Web Animations handles token travel; CSS handles finite visual impacts. The existing Motion effects preference and OS reduced-motion settings take priority. Sound behaviour is unchanged.

UI/UX and UI-styling guidance influenced the use of cancellable, semantic, finite motion and preservation of accessible controls rather than continuous decoration.

## Verification

- Full frontend suite: 449 tests across 37 files passed, including 22 new tests for diff correctness, counter effects, stable legal controls, preserved square focus, deadlines, rapid updates, duplicate snapshots, reconnects, reduced motion, cleanup and native animation cancellation.
- Production build succeeded. Existing React Router `use client` bundler notices are non-fatal.
- Actual local browser moves against the disposable API at port 8019: city rolls/purchases/end-turn travel, card play/draw, Five Lines placement/removal, Chaos power reverse and hand swap. Browser warning/error log was empty in the reviewed tab.
- Portrait 375×812 and landscape 812×375: no document overflow in the reviewed Chaos table. Local motion-off cleared overlays; preferences restored afterwards; viewport override reset.
- Preview server at 5189 was found to retain stale transformed modules. Only its positively identified Vite process was restarted. Re-read served source and rechecked the latest token geometry, card draw and singular count labels. No production service was restarted.

Proof screenshots: `tmp/game-motion-20261005/proof/`, particularly `property-token-journey.png`, `five-lines-placement.png`, `five-lines-removal.png`, `color-clash-draw.png` and `chaos-mobile-draw.png`. Screenshots are static captured frames, not video recordings.

## Limits and next release gate

Snapshot updates can combine multiple computer actions; this is presentation of confirmed observable changes, not a complete event-by-event replay. Public history text is used only to recognise a few existing counter/roll/card events. A future structured public event stream would support richer choreography without string matching.

No real-device GPU/FPS benchmark, broad browser matrix, or new multiplayer load/balance study was performed. This is a motion polish pass, not an industry-wide 10/10 certification or a rules-engine upgrade.

An approved production release must stage these nine frontend code/test files onto the current icon-release baseline, preserve unrelated production source/configuration, run tests/build in that isolated stage, and deploy only the frontend with current-container drift checks and rollback. Do not deploy the whole dirty workspace or reuse the old icon release candidate unchanged.

Files: `TableMotion.jsx`, `TableMotion.test.jsx`, `table-motion.css`, `RoomGame.jsx`, `PropertyEmpire.jsx`, `FiveLines.jsx`, `CardTable.jsx`, `GameVisuals.jsx`, `multiplayer.test.jsx` under `frontend/src/games/`.
