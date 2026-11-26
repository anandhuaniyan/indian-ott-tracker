# Classic tabletop GUI — local, not deployed

Historical implementation report. The subsequent user-authorized production deployment is now complete; see `games-classic-production-release-20261006.md` for live identities and verification. The original local-only notes below describe the implementation phase.

Continues the kinetic, stagecraft and artwork passes without changing game rules, room protocol, server card indices or hidden-hand privacy. Applies to Color Clash, Reverse Chaos, Five Lines and Property Empire; the other arcade engines retain their genre-specific appearance.

## Reference assessment

Inspected official UNO, Monopoly and Microsoft Solitaire screenshots, plus the existing ArcadeGame canvas pipeline, physics renderers, scenery layers and featured engines. The external inspection establishes visible layout/material choices, not proprietary animation implementation or a gameplay/performance benchmark.

- UNO: readable central cards, surrounding seats and a distinct local hand. Adopt spatial clarity, not branded art or its loud visual theme. https://www.ubisoft.com/en-gb/games/uno
- Monopoly: tangible boards, sculpted tokens, buildings and dice. Retain our original city artwork and native SVG sculptures. https://www.ubisoft.com/en-ca/games/new-monopoly
- Solitaire: ivory faces, green felt, legible ranks and quiet controls. https://news.xbox.com/en-us/2025/04/02/microsoft-50th-anniversary-dynamic-background-profile-theme/
- Existing arcade games: layered scenery, controlled highlights, finite effects and reduced-motion handling. Adopt those principles without forcing tabletop styling onto pixel/action games.

UI/UX and UI-styling guidance informed tactile materials, restrained motion, readable state and keyboard/mobile accessibility. No competitor assets, new dependencies, external fonts or image downloads.

## Implementation

- `classic-table.css`: final scoped material layer. Green and burgundy felt, walnut board frames, ivory/antique-brass controls, serif display headings, neutral action panels, explicit coloured wild choices, framed local hand, visible focus, motion-off and reduced-motion overrides.
- `TableArtwork.jsx`: ivory card stock, distinct colour fields, large serif ranks, mirrored corner indices, full action captions and numeric colour labels. Existing original seals and wild spectrum retained.
- `CardJourney.jsx`: smaller rotations and lower arcs for smoother physical-feeling travel. Existing authoritative event timing, bounded lifetime, geometry anchors and privacy intact.
- `RoomGame.jsx`: imports the classic layer after the kinetic layer.
- Removed the older forced first-corner ink override from `table-polish.css`, allowing both rank indices to use the face's colour.
- `TableArtwork.test.jsx`: regression coverage for ivory faces, mirrored indices and retained action captions.

## Verification

- Final `npm test`: 534 tests passed across 42 files, 00:11 Singapore, 2026-10-06.
- Final `npm run build`: passed. Existing React Router module-level directive warnings remain non-fatal. Build is a validation artifact, not a deployment.
- Browser: live Chaos Swap Hands, both players' public movement proxies observed; local hand exchanged and AI drew normally. Wild dialog visually verified with red/blue/green/yellow choices and keyboard focus.
- Browser: live Color Clash Yellow 0 play and AI Yellow 7 response, animated proxies visible on mobile.
- Browser: Five Lines selected 6 Hearts, two legal squares highlighted, placed at row 1/column 6, AI chip response confirmed.
- Browser: Property Empire original city preserved with ivory title/dice panels, walnut perimeter, district illustrations and readable action desk.
- All four pages checked at 320×812 and 430×812. Document scroll widths were 305 and 415 respectively (scrollbar space), with no page-level horizontal overflow. Five Lines/Property Empire boards remain within their swipe containers. Two 104px Chaos hand cards fit on one row at 320px.
- Default desktop viewport restored. Preview tab retained. Proofs in `tmp/game-classic-20261006/proof/`, including city, Five Lines, Chaos, dialog, mobile movement and responsive measurements.

No production deployment, Docker restart, production database mutation, commit, push or changes to unrelated dirty files. Gameplay checks use disposable local QA rooms. The earlier backend suite's unrelated Pinterest/Redis failures are not resolved by this frontend-only pass; see prior kinetic report for that baseline. No physical-phone FPS benchmark or claim of industry-wide 10/10 quality.
