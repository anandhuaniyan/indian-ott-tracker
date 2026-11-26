# Chapter 1 cinematic mirror demonstration — 2026-10-11

Status: implemented locally; awaiting creative approval. This is not a production release or a claim that the experience is subjectively terrifying.

Preview: http://127.0.0.1:8768/readers-corner/the-hollow-crown/read/1
Automatic-reading entry: http://127.0.0.1:8768/readers-corner/the-hollow-crown/read/1?passage=96132cce-1dc1-5dcc-9d0e-3fdf13de2ef4
Published local Chapter 1 revision: 3. Target: passage 18, stable anchor 76c392ea-4ac9-5ad2-83a4-c09d3796a4fb.

## Audit and reuse
ReaderView retains prose, settings, bookmarks, progress and navigation. SceneMachine retains stable passage anchors and once-only guards. useCinematicReader retains intersection observation, settled scroll detection, restoration and visibility handling. HorrorTimeline retains cancellation tokens, bounded preloading and the shared recorded-audio/reveal clock. ReaderAudio retains master compression, peak normalization, background loops and ducking. Existing admin authentication, publication snapshots and asset ownership checks remain in use.

The old implementation animated one static PNG with opacity and scale. The local hand prototype also used static art. Neither was a character performance. The old audio routing could stop an effects/voices horror track when a later scene changed. The old fixed reading-focus line could be behind a large sticky diagnostic toolbar. Session replay could consume a newly reset event while crossing it backward. All three are corrected: active horror tracks survive scene routing, reading/restoration follow an unobscured focus line, and reverse traversal does not consume fresh replay guards. Rapid jumps still consume/skips stale events; restoration deliberately does not replay historical scares.

Manual TEST GHOST NOW proves the rendering/audio path only. Separate browser evidence below proves automatic activation by ordinary wheel scrolling; it must not be inferred from manual playback.

The manuscript's location is a black-water well reflection, rather than a literal wall mirror. The demo uses a circular well/mirror-like reflection without changing any words.

## Technology decisions
- Canvas 2D selects original authored sprite poses. Web Animations remains available for existing layered effects and fallbacks. requestAnimationFrame follows elapsed timestamps, rather than frame-count timing.
- Web Audio schedules recorded cues and uses independent gains, HRTF PannerNode distance attenuation and moving X positions, selective low-pass filtering, a short convolution reverb and master limiting. Stereo panning is a fallback; centered audio is the fallback when positioning is unavailable. Blocked audio leaves the visual scene available with an explicit diagnostic.
- No Three.js/WebGL dependency: this scene needs a bounded 2D performance, not a 3D engine. Consider WebGL only if approved future scenes need actual authored 3D geometry.
- No Rive dependency: there is no authored skeletal rig. Do not imply the frame performance is rigged.
- Transparent WebP atlases provide compatible decoded-image playback; a true eight-frame animated WebP preview is also delivered. PNG source is retained. APNG and transparent video are not implemented; browser-specific video codecs would require separate Safari/Chromium media variants and testing.
- requestVideoFrameCallback is deferred because the scene is not video. Haptics are deferred because physical devices are unavailable and vibration is not a dependable cross-browser effect.
- Predictive visual and recorded-audio preloading reuse bounded caches; scene preparation completes before scheduling. Scene failures, cancellation and skips are explicit. No manuscript is sent to a third-party service during reading.

References: [Web Audio](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API), [ConvolverNode](https://developer.mozilla.org/en-US/docs/Web/API/ConvolverNode), [animation clocks](https://developer.mozilla.org/en-US/docs/Web/API/Animation/startTime), [requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame), [video frame callbacks](https://developer.mozilla.org/en-US/docs/Web/API/HTMLVideoElement/requestVideoFrameCallback), [vibration](https://developer.mozilla.org/en-US/docs/Web/API/Vibration_API).

## Implemented Chapter 1 sequence
1. Authored passage 18 activates through the ordinary reader state machine.
2. Darkened surroundings and a subdued black-water reflection suggest a presence.
3. A filtered recorded cue moves from left to right with distance attenuation and reverb.
4. The recognizable queen appears in the reflection, lifts her gaze, turns her head, smiles and raises her hand through distinct original poses.
5. At 3.2 seconds, three fast attack poses change her face, head, hair and reaching hand while the recorded central impact and secondary reverberant layer play.
6. A brief bounded screen jolt reinforces impact. The current scene never flashes.
7. The creature disappears abruptly after the short hold; original text position and reading controls remain intact.

TEST GHOST NOW, the automatic trigger and authenticated admin preview all call the same HorrorTimeline.start and MirrorSequence renderer. The diagnostic click is an explicitly warned one-time test that does not save preferences or consume automatic replay guards. Automatic playback respects opt-outs. Reduced motion uses two stationary poses, removes camera movement and does not flash. Stop Effects and Escape cancel active/scheduled effects. Session replay clears only in-memory event guards, preserving progress/bookmarks.

Lifecycle diagnostics include PENDING, PRELOADING, ARMED, TRIGGERED, PLAYING, COMPLETED, SKIPPED, FAILED and CANCELLED, with timestamps and reasons. BGM, ambience, spatial atmosphere, voices, horror and impacts have separate volume/routing controls plus master mute.

## Assets and authoring
Original imagegen performance: eight visibly different face/head/hand poses, not continuous motion capture. Desktop atlas 1776 x 888; mobile atlas 1024 x 512. Original PNG, transparent WebP variants, eight-frame animated WebP preview, generation prompt, provenance and SHA-256 manifests are retained in content/readers/horror. scripts/reader_prepare_character.py reproduces format processing and validates transparency, distinct poses and decoded-pixel budgets.

All demo audio layers derive from Horror Stinger 4.wav by F.M.Audio, CC BY 4.0, using the retained licensed preview derivative. Filtering, panning and reverb create separate layers; they do not become genuine voice/breath recordings. The reader's public asset credits include all referenced scene assets and licensing records.

The advanced admin editor accepts structured scene JSON: scene kind, sprite grid/count, mobile asset, tension/hold, and up to four independently scheduled recorded cues with position, movement, offset, filtering and reverb. Server-side validation bounds data, forbids unknown fields, rejects overlapping cue channels and validates ownership/media types. Existing protected media upload and exact-passage assignment remain. The exact selected saved scene previews through the real reader engine. No React editing is required to configure these fields.

Scene layout archetypes exist for creature, peripheral, environmental, doorway and hands presentations. Only the mirror/well performance has been creatively authored and browser-validated. These are not five fully authored novel-wide experiences.

## Verification and evidence
- Full frontend suite: 951 tests passed across 72 files. After the final narrow changes, affected reader/public-page suite: 33 passed across 7 files.
- Reader backend/schema suite: 23 passed.
- Normal production-format build and opt-in local preview build passed. No deployment occurred. Normal builds cannot enable the development diagnostic capability.
- Fresh real Edge contexts at 1440 and 390 pixels display all eight poses, a fully visible creature, three running-context recorded cue sources and three PannerNodes. Impact scheduling aligns within 40 ms of the visual reveal in the checked runs.
- Automatic passage 18 activation is separately checked from a restored passage 17 using normal wheel scrolling. The scene survives continued scrolling into the next paragraph with music/ambience OFF.
- Replay, reverse suppression, immediate stop, reduced motion, blocked audio fallback, missing sprite, missing recording, rapid-jump skipping, visibility cancellation and navigation cleanup are checked. The visibility check dispatches a simulated browser visibility change; it is not a physical device backgrounding test.
- Existing library, all chapters/prose, plain reading, bookmarks, saved positions and chapter transitions passed browser checks at 320, 390, 768 and 1440 pixels. Existing authenticated administration, disposable-content creation/publishing, signed-in progress/bookmarks and JSON/scene preview checks passed.
- Local fixture verification confirms 10 chapters, 450 original passages and 50 published event assignments. Only the Chapter 1 scene configuration/revision and new local media records were added. Chapters 2–10 assignments and prose are unchanged. Original source manuscript is unchanged. A before-mirror SQLite backup is retained.

Evidence files: output/readers-mirror-20261011/browser-evidence.json, impact-1440.png, impact-390.png, impact-automatic.png, automatic.webm, manual-1440.webm, manual-390.webm, automatic-graph-audio.webm/WAV, admin-preview.png, admin-scene-evidence.json. Legacy reader/admin browser results remain in the isolated preview folder. The silent WebM screen recordings are not proof of audible output. Separate MediaRecorder captures contain actual samples from the browser's post-compressor audio graph, converted to unchanged stereo PCM for playback. They do not prove sound reached physical speakers or headphones.

Performance measurement: the recorded/instrumented scenes rendered around 173 animation callbacks by the attack; observed maximum callback gap in the final evidence set was 34.9 ms. Detailed current timings are in browser-evidence.json. Do not describe this as proven 60 FPS or measured physical-device GPU performance. The mobile source decodes to roughly 2 MiB of pixel data, plus two small canvas surfaces; these are calculated budgets, not measured total browser memory.

## Remaining gaps and approval stop
- Physical Android Chrome and iPhone Safari are unavailable, as confirmed by the user. Safari native decoding, audio activation, backgrounding, device load and headphone spatial sound remain untested.
- The eight-pose character performance has visible authored pose changes; it is not continuous film animation or a full rig. Artistic quality and whether it feels frightening require human review. Higher-frame-count/rigged/video assets remain an optional next production step.
- Dedicated licensed/original whisper, breathing, footsteps, voices and creature recordings remain missing. Major impacts use authentic recorded media; legacy background/event textures outside this demo remain procedural.
- The current demo uses one recorded source in three processed layers. Loudness, subjective spatial realism and story fit need listening review before production approval.
- Additional environmental depth, authored face tracking, advanced rigged character movement and full novel-wide asset production are not complete. No effects for Chapters 2–10 were installed.
- docs/readers-corner-nextgen-storyboard.json contains every original passage anchor and a reviewed 30-beat proposal; the companion storyboard explains distinct character identities and protected quiet/emotional scenes. This is a proposal, not implementation approval.
- No production database, container, worker, scheduling or deployment configuration was changed. Unrelated working-tree changes remain untouched.

Next step: user tests the Chapter 1 local scene, judges the animation/timing/sound, and provides creative approval or revision direction. Stop here before expanding to Chapters 2–10.

## Changed files

Frontend: ReaderView.jsx, CinematicOverlay.jsx, new MirrorSequence.jsx, horrorTimeline.js, useCinematicReader.js, sceneEngine.js, audioEngine.js, readers.css, ReaderAdmin.jsx and relevant reader unit tests. Backend: app/api/v1/readers_corner.py and app/services/reader.py. Models and SQL schema remain unchanged.

Local preparation/evidence: scripts/reader_mirror_fixture.py, reader_prepare_character.py, reader_mirror_browser_check.cjs, reader_mirror_admin_check.cjs, reader_mirror_build_gate.cjs, reader_capture_to_wav.cjs and the legacy reader browser check’s focus-line alignment. Original/processed media, configuration and rights manifests are under content/readers/horror. Evidence and the local database/backup are under output; neither was deployed.

The captured automatic audio includes the initial activation setup before music/ambience are switched OFF; the three scare cues are recorded media. Screen video has no audio track. Its separate audio recording cannot prove physical speaker/headphone output.
