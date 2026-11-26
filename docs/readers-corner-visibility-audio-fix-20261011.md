# Reader's Corner — visible reveals and independent audio controls

Local fix verified on 11 October 2026. No production deployment, production database writes, container restarts or manuscript changes.

## Reproduction and confirmed causes

Investigated the running preview at **http://127.0.0.1:8768** before replacing its frontend build. Chapter 1 was revision 2, with the enabled cinematic jump-scare assigned to passage 18. The image and recorded WAV endpoints both returned HTTP 200. The event reached React and mounted the overlay.

The actual failure was cancellation on every passage change: ordinary forward scrolling into the next paragraph removed the overlay during its one-second suspense buildup, before the queen became visible. `output/readers-visibility-fix/before.json` records an overlay count of 1 at the event and 0 after advancing; `after.json` records 1 at both positions. Previous tests stopped scrolling at the event and therefore missed this behavior.

The prior velocity calculation also divided an ordinary first wheel step after idle time by at most 16 ms. That could classify normal manual scrolling as rapid and suppress the event. Detection now measures distance in a short scrolling burst; large rapid traversals still skip obsolete events, while normal wheel steps after a pause are allowed. The existing passage machine still protects reverse scrolling, restoration and replay.

Two additional usability causes were confirmed: both horror opt-ins were hidden in Reading settings, and **the earlier previews on ports 8766 and 8767 still serve the original Chapter 1 without the creature jump-scare**. Their chapter APIs were inspected read-only. They were not modified. Use port 8768 for this demonstration. The correct preview's opacity, layering and loaded alpha image were verified; CSS hiding and missing assets were not the cause of the reproduced cancellation failure.

## Reader behavior

Open [the current Chapter 1 preview](http://127.0.0.1:8768/readers-corner/the-hollow-crown/read/1?passage=96132cce-1dc1-5dcc-9d0e-3fdf13de2ef4) and click **Enable Cinematic Horror** after reading its warning. This explicit action enables both horror mode and jump scares and performs the initial browser audio activation. The preview restores the passage immediately before the mirror revelation. Scroll normally into the next paragraph. No public test-trigger button is provided.

The warning explains that already passed events do not replay. The action does not silently override an opt-out; settings change only when the reader explicitly clicks it. Plain mode must be changed before enabling horror. Reduced motion and master mute remain effective. A clear enabled/inactive status explains the current mode.

The queen now completes its authored buildup, full-opacity appearance, approach, 2.6-second hold and disappearance during ordinary forward reading. Rapid traversals, reverse movement, another authored event, navigation, visibility suspension, master mute, plain mode, horror opt-out or a reduced-motion change still cancel appropriately. The recorded stinger and background ducking use the existing timeline.

Visible toolbar controls now separate:

- **Background Music: ON / OFF** — chapter scores and music-channel cues, with a short fade when stopped and smooth resume of the current chapter score.
- **Ambient Sounds: ON / OFF** — looping environmental and persistent atmosphere sounds, independently of the score.
- **Mute sound / Enable sound** — the master control, with accessible labels “Mute all sound” and “Enable all sound”.

Neither background toggle disables the cinematic engine, creature animation or recorded horror effects. Changing those toggles no longer resets the scene or cancels an active horror timeline. Pending looping media rechecks the current channel preference after loading, so an obsolete asynchronous track cannot restart a disabled background. The existing account preferences and anonymous storage persist both new booleans across chapters and sessions; old preferences default to the previous background behavior. No schema migration is needed.

## Administrator preview

In the existing editor, select the saved Chapter 1 passage-18 jump-scare, open **Preview cinematic chapter**, then click **Preview Jump Scare**. The button runs the same image renderer, recording and timeline used by the public reader, using authenticated draft-asset URLs. Its local preview controls reflect enabled horror/sound. Missing media produces the cinematic-asset notice; blocked audio produces the explicit preview-audio warning. The public reader has no Preview Jump Scare button. Existing admin authentication and draft/publication guards remain in place.

## Actual browser evidence

`scripts/reader_audio_visibility_check.cjs` tested the exact port-8768 build using desktop Edge and real Web Audio. It used actual mouse-wheel steps up to 100 px, separated by 180 ms, rather than only programmatic tiny-step scrolling. Tests continued into the next paragraph during the buildup.

At 1440, 768, 390 and 320 px:

- The original 1024 × 1536 queen image loaded and rendered at computed opacity **1**, overlay z-index **2**, with visible width 271–524 px and height 580–679 px. Toolbar controls remain above it. No horizontal overflow occurred.
- The real six-second recorded buffer started while both background toggles were OFF. Continuous background gains were independently faded out; horror remained active.
- The queen persisted through the next ordinary paragraph, disappeared automatically, and background OFF preferences survived both chapter navigation and reload.
- Reenabling BGM resumed the appropriate new chapter score while ambience remained off.
- The real admin preview rendered the same queen and played the recorded buffer.
- No browser page errors were captured.

Evidence: `output/readers-visibility-fix/acceptance.json`, `ghost-maximum-{1440,768,390,320}.png`, `admin-preview.png` and `sequence-{1440,768,390,320}.webm`. The browser videos demonstrate the complete visual sequence and controls; Playwright videos do **not** record sound. Recorded playback was verified separately through real decoded Web Audio sources and scheduling instrumentation.

## Regression results

- Full frontend suite: **924 tests / 65 files passed**. After final preview/comfort changes, **24 affected reader tests / five files passed** again.
- Reader backend: **21 tests passed**, including account persistence and validation of `bgmEnabled` and `ambienceEnabled`.
- Final production frontend build passed. Existing React Router directive and separate-output-directory warnings remain nonblocking.
- Existing chapter/library/admin browser suites passed: all 10 chapters, all 450 passages, all 50 event assignments, prose, themes, typography, progress, bookmarks, chapter transitions, fullscreen, visibility suspension/resume, landscape containment, login/admin guards, draft editing and publication/unpublication.
- Horror browser regressions passed: default opt-out, plain mode, genuine rapid traversal, silent reading, reduced motion, reverse replay protection, navigation, master mute, missing image and missing recorded audio. Scheduled reveal/audio differences remained below 30 ms.

The original manuscript SHA-256 remains `a74c474d83148b29eafedf5e266e4cfa96618ded3452a393d15db31a80019df3`. No new event or chapter content was installed in this fix. Existing novels, progress and bookmarks were preserved; disposable browser-test accounts/novels only were used for administrative regression checks. Full frontend regressions cover unrelated OTTTracker features; movie APIs and backend movie data were not changed.

Physical Android Chrome/iPhone Safari and physical speaker/headphone listening remain unavailable. Desktop responsive testing and scheduling measurements are not claims of physical-device certification.

## Changed files and release boundary

Changed reader implementation: `frontend/src/readers/ReaderView.jsx`, `useCinematicReader.js`, `audioEngine.js`, `sceneEngine.js`, `readers.css`, and `frontend/src/pages/ReaderAdmin.jsx`. Preference validation changed in `app/api/v1/readers_corner.py`. Focused tests changed in `frontend/src/readers/audioEngine.test.js` and `tests/test_readers_corner.py`. Added visibility/independent-audio browser checks and updated existing reader browser scripts for master-control accessible labels and genuine rapid scrolling.

The existing queen PNG, recorded stinger, image renderer and horror timeline assets were reused. Unrelated working-tree changes were preserved. Only the verified loopback preview process was refreshed; no production service or container was restarted. This fix remains local and awaits separate deployment approval.
