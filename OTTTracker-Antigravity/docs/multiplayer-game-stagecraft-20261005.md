# Multiplayer graphics and stagecraft — 5 October 2026

Status: implemented and verified locally; **not deployed**. This extends the local motion and tabletop-polish passes. Production Docker services, backend rules, storage and unrelated website changes were not modified.

## Delivered

- All four multiplayer games: original illustrated entrance scenes; collapsible turn-flow panel with sculpted seat markers and honest next-seat wording; finite public-action feedback; decorative championship trophy/laurel artwork; more polished dialog and button interactions.
- Property Empire: registered-owner/mortgaged-deed seals, actual five-step development meter, finite district-art acquisition/development/transfer/mortgage/redemption cues derived from public property changes. Artwork remounts to restart a cue; the interactive district button does not remount.
- Five Lines: dimensional team-progress medallions, actual completed-sequence marks and an illustrated selected-card preview with matching-space/special-jack instructions.
- Color Clash and Reverse Chaos: opponent card-back fans derived only from public hand sizes; actual selected wild-card preview in the colour/target dialog; lazily mounted illustrated action guides. Chaos includes all 12 action types, including Reverse Skip and Wild Power Reverse, with descriptions checked against the current backend rules.

The UI/UX and UI-styling skills informed readable contrast, consistent materials, responsive containment and cancellable motion. New artwork is code-native SVG extending the existing visual system; the existing city bitmap remains in use. No animation library or dependency was added. No infinite animation was introduced.

## Implementation

New files: `frontend/src/games/GameStage.jsx`, `game-stage.css`, `GameStage.test.jsx`.

Integrations: `RoomGame.jsx`, `GameVisuals.jsx`, `TableMotion.jsx`, `CardTable.jsx`, `PropertyEmpire.jsx`, `FiveLines.jsx`, `TableMotion.test.jsx`, `multiplayer.test.jsx`.

Asset cues expire independently after 1400 ms, retain their deadlines through unrelated updates, cancel when superseded and clear on disconnect/reconnect, motion-off, reduced-motion and unmount. Cues reflect observed authoritative snapshots, not invented intermediate game events. Card indices, legality, action payloads and immediate semantic state remain unchanged. Display options disable the dialog backdrop animation too.

Turn flow defaults closed to avoid pushing the board down on phones. It identifies the potential next seat, not a guaranteed next turn: action cards and auctions can change play order. Guides mount their SVG artwork only while expanded and explicitly identify their cards as examples, not the player's hand.

## Verification

- Final full frontend suite: **494 tests passed across 40 files**, 20:18:01 local time. Includes 26 additional tests over the preceding 468-test tabletop pass: illustration components, public asset diffs, expiry/cancellation, focus-preserving property updates, cancelled wild previews and disabled finished-match controls.
- Production build succeeds: 110 modules; shared multiplayer JS 53.61 kB (17.14 kB gzip), CSS 66.99 kB (15.92 kB gzip). Only the existing React Router `use client` directive warnings occurred.
- Browser review used the isolated frontend at `127.0.0.1:5189` and disposable local API at port 8019. Only the agent's identified review server was restarted when it retained stale transformed modules.
- Color Clash: expanded turn flow; actual Wild Draw Four preview; cancellation leaves the hand and turn unchanged; expanded five-action guide; desktop and 375×812 dialog checks.
- Property Empire: selected the actually owned Road C, mortgaged and redeemed it in the disposable room; observed both board/detail asset cues and correct `Deed mortgaged` / `Deed restored` labels. Cash and deed labels updated immediately. Confirmed cues expire and mobile development meter stays within the page.
- Five Lines: selected the actual 9 of Diamonds; observed its face preview and two matching legal board squares; desktop and 375×812 selection checks. No game move was sent merely by selection.
- Reverse Chaos: expanded and inspected all 12 guide illustrations; confirmed a real NO-U play with declared colour and public card-play impact; bot response left the table interactive. Motion-off removed transient effects; preference was restored on. Its 812×375 wild dialog remains inside the viewport with internal scrolling.
- Entrance scenes checked in a separate temporary tab without changing any ongoing room: Color Clash and Five Lines on desktop, Five Lines at 375×812; Property Empire image loaded. Temporary entrance tab was closed.
- Phone checks reported document width 360 at viewport 375 (scrollbar space), with no page-wide horizontal overflow. Wide boards remain separately scrollable. Viewport override was reset.
- Browser warning/error log read after the table checks returned no entries.

Championship finished-state behavior is covered by tests, not a newly completed browser match. Screenshots do not establish frame rate, low-end physical-device performance or cross-browser coverage. No industry-wide 10/10 rating is claimed.

## Proof and preview

Screenshots are saved under `tmp/game-stagecraft-20261005/proof/`:

- `wild-preview-desktop.png`, `wild-preview-mobile.png`, `card-guide-mobile.png`
- `property-deed-desktop.png`, `property-deed-mobile.png`, `property-entry-desktop.png`
- `five-selection-desktop.png`, `five-selection-mobile.png`, `five-entry-desktop.png`, `five-entry-mobile.png`
- `chaos-guide-desktop.png`, `chaos-guide-mobile.png`, `color-entry-desktop.png`

The local Reverse Chaos preview is retained as a browser deliverable. Deployment is a separate action: release staging must include this pass and the preceding local motion/tabletop passes while excluding unrelated Pinterest/donation changes. The earlier icon-only release candidate does not contain these changes.
