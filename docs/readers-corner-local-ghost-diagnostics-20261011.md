# Local ghost diagnostic checkpoint — 2026-10-11

Awaiting the user's visible/audible test. Automatic triggering is NOT confirmed fixed. No deployment or production changes.

URL: http://127.0.0.1:8768/readers-corner/the-hollow-crown/read/1
Local index build fingerprint: 7c782d01ca5a

## Server verification
Port 8768 runs scripts/reader_preview_server.py with the explicit output/readers-horror-20261011/preview fixture. Chapter 1 API returns version 2, enabled cinematic jump-scare event 53 attached to passage 18 (76c392ea-4ac9-5ad2-83a4-c09d3796a4fb). PNG asset 1 and WAV asset 2 both return HTTP 200 with image/png and audio/wav. The browser receives the rebuilt preview index; its fingerprint matches the file served locally.

## Changes
- frontend/src/readers/ReaderView.jsx: prominent toolbar button, warning and live runtime diagnostics; capability and build-flag gating.
- frontend/src/readers/useCinematicReader.js: direct trusted-click test through existing audio engine and timeline; temporary settings restored after completion/cancellation, without account preference or replay-guard writes.
- frontend/src/readers/horrorTimeline.js: reports decoded image, recorded playback, failures and actual sequence completion/cancellation.
- frontend/src/readers/sceneEngine.js: diagnostic-only skip reason; triggering and replay decisions unchanged.
- frontend/src/readers/readers.css: responsive diagnostic panel; manual test overlay appears above toolbar so it does not conceal the ghost's face.
- scripts/reader_preview_server.py: loopback-preview-only capability endpoint and uncached SPA index.
- frontend/src/readers/horrorTimeline.test.js and scripts/reader_test_ghost_check.cjs: verification coverage.

## Verification
Reader tests: 25 passed across 5 files. Opt-in local and standard production builds passed. Fresh real Edge automated contexts at 1440 and 390 CSS pixels rendered the decoded ghost at opacity 1, started the actual 6-second / 48 kHz recording on a running AudioContext, completed and removed the overlay, with no horizontal overflow or page runtime errors. Tests use the toolbar button without starting reading, enabling horror preferences, visiting admin or scrolling. BGM and ambience were OFF; browser storage remained unchanged through the diagnostic sequence. Screenshot inspected: ghost face, crown and body visible above the diagnostic toolbar.

The button is hidden if the preview capability endpoint is unavailable. A standard build tested against the same server (even with its capability endpoint present) does not display the button. Exposure requires the explicit VITE_READER_DIAGNOSTICS=true build, exact loopback host/port, correct isolated capability response and flagship Chapter 1.

Evidence: output/reader-test-ghost-results.json and output/reader-test-ghost-1440.png / reader-test-ghost-390.png.

## Limits and stop point
Headless browser evidence verifies rendering and playback scheduling; it does not verify sound reaching the user's speakers or their normal/InPrivate session. Physical devices remain unavailable. No automatic-trigger root-cause fix was attempted in this checkpoint. User must test TEST GHOST NOW and report what they see/hear and the live diagnostic state before further automatic-trigger investigation.
