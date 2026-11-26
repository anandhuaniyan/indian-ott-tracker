# Chapter 1 corner watcher — local review

Implemented October 11–12, 2026. Local creative review is pending. No deployment or production changes were made.

## Try the current preview

http://127.0.0.1:8768/readers-corner/the-hollow-crown/read/1

Refresh the page and click **TEST GHOST NOW**. This explicit diagnostic click activates browser audio for the test without writing preferences. The small watcher appears, watches for three seconds, cuts instantly to a separate close portrait with the recorded hit, and disappears after approximately 0.55 seconds. Reduced motion uses a stationary corner presence instead of the close-up by default.

For automatic playback, start before passage 16, enable cinematic horror, and read forward. A convenient starting URL is http://127.0.0.1:8768/readers-corner/the-hollow-crown/read/1?passage=9c706047-5538-5287-979c-e9ee40aa475a . Saved-position restoration itself does not play a scare.

## Behavior and reason for the redesign

The previous mirror scene began a timed sprite performance at passage 18. It did not support a quiet presence across earlier paragraphs, and its open-mouth/reaching poses did not fit the requested creative direction. The new `corner_watcher` event uses the existing SceneMachine, HorrorTimeline, ReaderAudio, reader preferences, and admin revision workflow.

- Passage 16: the reader approaches the well; a small, closed-mouth watcher appears after a 0.2 second delay.
- Passage 17: the black-water paragraph becomes active; the watcher stays. Waiting longer than the preview's three-second stare does **not** trigger an automatic scare.
- Passage 18: “In its reflection stood a pale woman wearing a crown of black thorns.” The watcher cuts to a distinct close face with a recorded horror hit. There is no slow entrance, screaming-mouth animation, comic hand, screen flash, or continuing score introduced by this sequence.
- The close-up lasts 0.55 seconds and cuts away. Its short foreground reveal covers part of the reading screen; the preceding corner-watching phase leaves prose and controls unobstructed.

The passage 18 event is stable ID `76c392ea-4ac9-5ad2-83a4-c09d3796a4fb`. Its appearance anchor is passage 16, stable ID `4d8ef103-536c-5d6f-af55-33ef508c6df7`. Chapter 1 is now local revision 4. All 10 chapters, 450 passages, their stable IDs and prose, and 50 published logical event assignments remain intact. Chapters 2–10 retain their previous payloads and assignments.

## Placement, lifecycle, audio and accessibility

Desktop uses the authored corner in the outer prose gutter. The first desktop browser check exposed overlap with toolbar controls; that was fixed by placing the watcher below the toolbar. Narrow layouts reserve a small top-right title slot from the outset, so the watcher does not reflow prose when it appears. If the configured corner lacks a safe gutter, the engine uses this slot. The diagnostic element records the actual corner used. The original responsive reader toolbar is tall on mobile; the reserved title space adds height but prevents text and control overlap.

Normal next-paragraph progression and tiny scroll movements preserve the watcher. Rapid passage jumps skip the scare. Reverse progression, stop, navigation, hiding the reader and relevant opt-outs cancel it. Cancellation guards prevent a later orphaned scare after returning or re-enabling sound. Session replay explicitly resets the guards. Automatic events require horror and jump-scare opt-in and are disabled in Plain mode. Reduced motion removes idle movement and defaults to a brief stationary corner emphasis instead of a foreground lunge; admins may choose a stationary close-up fallback.

The licensed WAV uses the independent **horror** channel. BGM OFF and ambience OFF do not disable it. Master mute and horror volume still apply. The explicit local test can temporarily play the hit after its warning; it restores the existing audio configuration afterward and does not save changed preferences. Normal production builds hide the local diagnostic button; its build flag, loopback host/port and local preview capability checks remain in place.

Admin controls configure appearance and trigger passages, watcher image, separate close image, corner, size, appearance delay, preview stare duration, idle behavior, scare style, hold, exit, reduced-motion fallback, and replay policy. Policies are once per chapter session with explicit replay, or manual-only previews. Existing audio-asset selection chooses the recorded hit. Preview uses the same timeline's watching and trigger phases. Structured JSON remains available for the older sprite scenes. Server validation enforces bounds, an earlier appearance anchor in the same chapter, matching trigger assignment, image/audio types and novel ownership. Close images remain private until referenced by a published chapter.

## Assets

Original built-in imagegen artwork: `content/readers/horror/corner-watcher-source.png`, with two distinct closed-mouth cutouts. Extracted, alpha-preserving WebP assets are `corner-watcher.webp` (190,270 bytes) and `corner-watcher-close.webp` (211,878 bytes), each 720 square. Local media IDs are 5 and 6. Previous images and the pose atlas are retained.

The exact generation prompt is saved in `content/readers/horror/corner-watcher-prompt.json`; provenance and hashes are in `corner-watcher-manifest.json`. The prompt calls for a quiet watcher and a distinct close portrait, direct gaze, a thin black-thorn crown, realistic anatomy, closed lips, dark costume, genuine transparency, and no hands, grin, screaming mouth or cartoon effects. This is two still portraits with a very small head/shoulder tilt, not a facial rig or video character.

The existing attributed F.M.Audio Horror Stinger 4 recording, CC BY 4.0, remains the sound source (local media ID 2). See `content/readers/horror/ASSET-CREDITS.md` for the original source and rights record. No fabricated replacement sound is used for missing media.

## Verification and evidence

- Full frontend suite: **956 tests passed in 73 files** during implementation. Final affected reader suite after the last changes: **38 tests passed in 8 files**.
- Final isolated backend reader/schema/privacy suite: **25 passed**. It checks anchor ordering, trigger matching, bounded configuration, media type/ownership validation and close-image publication privacy.
- Normal production build and local diagnostic build passed. Existing React Router directive/outDir warnings and backend deprecation warnings remain nonblocking.
- Actual headless Microsoft Edge rendering at 320, 390, 768 and 1440 px: corner presence, sudden close-up, recorded hit, independent BGM/ambience switches, unchanged manual-test preferences, no horizontal overflow, and no prose or toolbar overlap while watching.
- Automatic forward reading at desktop, 390 and 768 px: appearance at passage 16, presence through 17, no timer-only scare, correct passage 18 trigger. Tiny scrolling, reverse cancellation, explicit replay, stop, navigation, simulated tab hiding, master mute/unmute, reduced motion, light theme, blocked audio and missing image/recording paths checked. Runtime error lists were empty.
- Existing library/reader browser regression at all four widths: all chapters and prose, bookmarks/restoration, navigation and Plain mode passed.
- Authenticated admin configuration controls and complete shared-engine preview passed without saving editor changes.
- Normal-bundle browser gate confirms **TEST GHOST NOW is absent**. Loopback serving returns the latest index; final build fingerprint is in `output/readers-watcher-20261011/final-manifest.json`.
- Read-only SQLite comparison against `before-watcher.sqlite`: three progress rows, three bookmark rows and one preference row unchanged. No SQL schema migration was added. Only the isolated preview received new media and a new immutable Chapter 1 revision.

Evidence in `output/readers-watcher-20261011`:

- `corner-automatic.png`, `corner-automatic-390.png`, `corner-automatic-768.png`: watcher with visible prose.
- `scare-automatic.png`: sharp close-up at passage 18.
- `automatic.webm`, `manual-1440.webm`, `manual-390.webm`: browser video recordings. **These videos are silent.**
- `automatic-graph-audio.wav`: separate recording of the actual browser audio output graph, not a substituted source file. Nonzero recorded output verifies the hit was emitted; speaker/headphone audibility has not been personally verified.
- `browser-evidence.json`, `extra-browser-evidence.json`, `cleanup-browser-evidence.json`, `admin-scene-evidence.json`, `build-gate-evidence.json`, `final-manifest.json`: measured checks and build/media identities. Extra mobile/light/reverse captures precede the final replay-policy option; the default scene and rendering were unchanged by that option.

## Changed files and limits

Runtime changes are confined to `frontend/src/readers/CornerWatcher.jsx`, `CinematicOverlay.jsx`, `horrorTimeline.js`, `sceneEngine.js`, `useCinematicReader.js`, `ReaderView.jsx`, `readers.css`, `frontend/src/pages/ReaderAdmin.jsx`, `app/api/v1/readers_corner.py` and `app/services/reader.py`. New watcher test coverage is in `CornerWatcher.test.js`, `tests/test_reader_cinematic_schema.py` and `tests/test_readers_corner.py`. Watcher-only fixture, browser, cleanup, admin, gate and manifest scripts live under `scripts/reader_watcher_*`; assets/credits/config and this report are also included. Unrelated working-tree changes were preserved.

No physical Android or iPhone was connected, so Android Chrome and iPhone Safari device testing is unavailable. Mobile screenshots are Edge viewport tests, not physical-device certification. Tab hiding was simulated. The artwork's psychological effectiveness requires human creative judgment; test results do not prove that it is frightening. The sequence intentionally remains restrained and uses two still portraits. No changes have been applied to later chapters, production data, production services, scheduling, or deployments. Review Chapter 1 before any wider rollout.
