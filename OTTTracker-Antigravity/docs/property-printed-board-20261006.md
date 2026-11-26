# Property Empire: reference-inspired printed board

Status: deployed on 6 October 2026 at 01:04 Singapore time. See `docs/property-printed-production-release-20261006.md`. This document records the original local verification before the separate mobile task.

## Direction

The user's Monopoly-board reference drives the layout: flat mint paper, continuous dark grid, four larger square corners, rectangular edge spaces, inward colour bands, labels rotated toward each side, original corner illustrations, two decorative event-card areas, and a diagonal Property Empire banner. All artwork and branding are original code-native SVG/CSS; no competitor image, mascot, or logo is used.

Only Property Empire's board presentation changes. Other game tables, the existing city artwork used elsewhere, the action desk, rules, server indices, balances, purchasing, auctions, development, mortgages, trading, and multiplayer protocol remain intact. Development is visible on property colour bands; a fifth building has a landmark marker.

The UI/UX and styling skills informed semantic selection states, decorative SVG accessibility, focus visibility, bounded scrolling, consistent printed ink/paper tokens, and retention of the existing motion preferences. Board labels deliberately use compact print; the enlargement control and full-size selected-district detail remain available.

## Verification

- Full frontend regression suite and production build pass (43 test files; 547 tests).
- Desktop: all 40 cells, nine spaces per side, four enlarged corners; board fits its panel at the default 1280px browser width.
- Local real-engine purchase: Street bought for $180, cash moved from $1,950 to $1,770; ownership and portfolio updated.
- Local deterministic dice roll: Utility 2 → Way Z → Go To Jail → Jail. Measured SVG route endpoints match actual tile centers, including the larger corners. Detention reads three turns remaining.
- 375×812 responsive browser: document width 360px, board scroll area 268px; board and enlarged board do not create page-level horizontal overflow. Keyboard Tab from Start to Slums scrolls the board to reveal the focused tile.
- 812×375 landscape browser: document width 797px, contained board scroll area 656px. These are browser viewport checks, not physical-device/FPS claims.
- Board tile targets remain approximately 59px or larger; motion-off and enlargement controls tested. Viewport overrides restored.
- No browser console errors observed. No production service restarted or changed.

## Files and preview

- `frontend/src/games/PropertyEmpire.jsx`: wires printed faces into existing state/action flow.
- `frontend/src/games/PrintedBoard.jsx`: original flat SVG artwork and edge mapping.
- `frontend/src/games/printed-board.css`: scoped printed-board layout.
- `frontend/src/games/PrintedBoard.test.jsx`: printed face, route-edge, artwork, tax, reward, and development tests.
- Local preview: `http://127.0.0.1:5191/games/property-empire?room=XTXAVC`; disposable local test room, not production.
- Proof: `tmp/property-printed-board-20261006/proof/desktop.png` and `board.png` (full-page desktop captures); `mobile.png` (responsive capture).

Local Vite was restarted on loopback port 5191 after a stale newly imported stylesheet. No Docker service was involved. A future production release must use the established isolated frontend-only deployment workflow and preserve unrelated production changes; the general dirty-worktree build is compile verification, not a release artifact.
