# Reader's Corner — Chapter 1 cinematic horror demonstration

11 October 2026. **Local demonstration ready for creative review; no deployment approval assumed.** Only the Chapter 1 mirror revelation was upgraded in a disposable SQLite preview. Chapters 2–10, the original import map and the manuscript were not changed. No production service, configuration, database record, scheduler or container was modified.

## Demonstration

Preview: http://127.0.0.1:8768/readers-corner/the-hollow-crown/read/1?passage=96132cce-1dc1-5dcc-9d0e-3fdf13de2ef4

Open Reading settings, enable **Cinematic Horror Mode** and **Enable jump scares** after reading the warning, then choose **Start Reading with Sound**. The preview restores the preceding passage. Scroll normally into passage 18: “In its reflection stood a pale woman wearing a crown of black thorns.” No separate ghost-trigger button is required. Reloading starts a fresh chapter session; reversing or making minor scroll movements does not replay the reveal.

The timeline ducks background ambience/music to 15%, builds suspense for one second, reveals an actual transparent thorn-crowned queen, schedules the recorded metallic stinger from the same clock, animates a controlled approach, dissolves the figure and restores the background automatically. Visible hold is 2.6 seconds, entrance 0.12 seconds and exit 0.6 seconds. It uses no flashing. Reader controls stay above the noninteractive overlay. The PNG is animated by transforms; it is not a frame-by-frame character movie.

Browser evidence is in `output/readers-horror-20261011/preview`: `horror-{1440,768,390,320}-{buildup,reveal,approach,normal}.png`, `horror-browser-results.json`, `browser-results.json`, `cinematic-browser-results.json` and `admin-browser-results.json`. These are screenshots of the actual reader, not mockups.

## Actual cause of the earlier creative gap

The existing scene engine recognized the jump-scare label, but the hook handled it like any generic one-shot: a delayed texture and a duration timer. There was no creature timeline, background ducking or synchronized reveal renderer. The default novel events had no actual creature files or recorded horror stinger assigned.

The old visual layer also sat behind the prose. An assigned image used a text-avoiding mask and opacity 0.18 inside an atmosphere layer whose default opacity was 0.24; the combined default image opacity was roughly 4.3%. That is appropriate for quiet scenery but cannot produce the requested visible apparition. The new creature layer has its own full-opacity image and timed shade, above the text and below the controls. Existing ambience effects remain in their original layer.

A browser check also found that the first quick scroll after a pause could be misclassified as slow because the velocity denominator included idle time. Capping the sampling interval at one nominal frame fixes this; actual small-step normal and slow scrolling still activate authored events. The older regression script was corrected to use small-step normal scrolling, rather than describing an instantaneous jump as normal reading.

## Focused changes

- `frontend/src/readers/horrorTimeline.js`: bounded creature/audio preloads, one-clock reveal scheduling, background ducking, recorded-only horror playback, failure notice and cancellation.
- `frontend/src/readers/CinematicOverlay.jsx`: transparent character renderer, approach/materialization/cross-screen entrances, direction, dissolution/retreat exits, reduced-motion static appearance and animation-API fallback.
- `frontend/src/readers/useCinematicReader.js`: reuse the existing passage machine, attach timeline lifecycle, cancel on navigation/visibility/settings changes, skip rapid scrolling after idle time.
- `frontend/src/readers/audioEngine.js`: scheduled Web Audio start, separate bounded horror gain, duck/restore background tracks, prohibit procedural fallback for recorded-only scares. Existing procedural ambience stays available.
- `frontend/src/readers/sceneEngine.js` and `ReaderView.jsx`: opt-in horror settings/warning, independent horror volume, disabled-event filtering, existing replay guards, plain-mode suppression, on-page media credits.
- `frontend/src/readers/readers.css`: contained overlay, mobile image sizing, controls above the effect and wrapping credits.
- `frontend/src/pages/ReaderAdmin.jsx`: enable/disable, creature/recording assignment, entrance/direction/exit and timing fields; saved-event chapter preview begins before the selected passage. Existing uploads support replacing an image by assigning another media asset.
- `app/api/v1/readers_corner.py`: validate JSON event/preference fields, require owned image/audio assets for cinematic events, bound duration/channel/replay; limit animated uploads to 48 frames, eight seconds and 32 million cumulative pixels.
- `app/services/reader.py`: expose credits only for media referenced by the requested chapter revision and owned by that novel.
- `tests/test_readers_corner.py`, reader audio/timeline tests and browser scripts: focused ownership, comfort, synchronization, missing-media and regression coverage.
- `content/readers/horror/`: original queen PNG, recorded source/derived stinger and `ASSET-CREDITS.md` with the exact imagegen prompt, sound attribution, source and transformation history.
- `scripts/reader_horror_demo_fixture.py`: installs only one event in an explicitly selected local SQLite fixture; does not use the production connection. `reader_decode_recording.cjs` reproduces PCM conversion. `reader_sound_source_probe.py` reads public preview metadata.

No new database table or migration is required: timing and preferences use existing JSON columns. This upgrade does not rewrite the reader/library or modify movie APIs, metadata, search, availability, release calendars or unrelated website sections. Unrelated working-tree changes were preserved. The earlier PostgreSQL migration/backup/rollback rehearsal applies to the unchanged baseline schema; this demonstration did not repeat or extend that rehearsal, and its older release manifest does not attest to this new code.

## Verification results

- **923 frontend tests / 65 files passed** in the full sequential suite. After final renderer fallback and preload-budget changes, all **23 reader tests / five files passed** again.
- **171 backend tests passed** across readers, games, account/email support, crawler rendering, v1 features and donations. The final focused reader run, including the subsequently added animated-upload-budget test, passed **21 tests**. Existing deprecation warnings remain.
- **Production frontend build passed** after final changes. Existing React Router module-directive warnings and the warning about the intentionally separate output directory remain nonblocking.
- Real desktop Edge/Web Audio checks passed at **1440, 768, 390 and 320 px**: the 1024-pixel-wide image decoded and visibly rendered; the recorded six-second, 48 kHz buffer started; its normalized peak was 0.6; no horizontal overflow; approach, exit and automatic cleanup were captured.
- Measured recorded-start scheduling versus visual-reveal clock was below **30 ms** at every width. The final values are in `horror-browser-results.json`. This measures browser scheduling, not speaker/headphone output latency or a physical-device listening judgment.
- Normal and slow passage reading activate the authored reveal; reverse re-entry does not replay it; fast jumps after a pause skip it. Default opt-out, plain mode, silent reading, OS reduced motion, navigation cleanup, mute, missing image and missing recording all passed.
- All **10 chapters, 450 passages and 50 event assignments** verified through the browser against the local fixture. Opening environments, visibility suspension/resume, fullscreen scrolling, landscape containment and audio-context cleanup passed.
- Library search, themes, typography, anonymous progress, bookmark restoration, chapter navigation and four responsive widths passed. Existing login, admin guard, draft/chapter/event editing, publication/unpublication, signed-in progress and bookmarks passed against disposable local records.
- The fixture verifies byte-preserved source SHA-256 `a74c474d83148b29eafedf5e266e4cfa96618ded3452a393d15db31a80019df3`; chapter counts remain 42/46/45/43/35/48/48/43/55/45. Chapters 2–10 retain their pre-demo prose, versions, environments and event assignments. The API additionally exposes an empty media-credits list where no media is assigned.

## Asset quality and remaining limits

The queen was generated with the built-in imagegen tool and inspected on desktop and mobile screenshots. It has genuine alpha, transparent corners, a recognizable thorn crown, pale face and reaching hands, without gore or an opaque rectangular background. The chosen image is copied into the project; the original generated output remains available.

The stinger is [Horror Stinger 4.wav by F.M.Audio](https://freesound.org/people/F.M.Audio/sounds/614716/), a contact-microphone-based horror recording licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It was obtained from the publicly accessible HQ MP3 preview and converted to a six-second PCM WAV with a release fade. It is a real recorded-media derivative, not synthesized noise exported as a file. The original 96 kHz/24-bit WAV master requires login and was not obtained. Attribution and modification details are preserved in the asset library and reader credits.

Physical Android Chrome/iPhone Safari testing is **unavailable**, as the user confirmed no connected device. Responsive desktop testing is not a substitute for those devices. Physical speaker/headphone listening, mobile output latency and subjective scare effectiveness still require human review. Transparent video and multi-file PNG sequences are not supported in this first demonstration; bounded animated WebP uploads and timeline animation of transparent PNG/WebP images are supported.

The [chapter storyboard](readers-corner-horror-storyboard-20261011.md) proposes 30 major moments with four optional jump scares. Most later creature/voice/footstep/breathing assets still need creation or licensing. None are presented as completed or assigned to the remaining chapters.

## Approval boundary

Review this Chapter 1 demonstration and its visual/audio character before expanding the other nine chapters. Deployment remains a separate explicit approval. The demo installer must never be pointed at production; eventual content changes should use protected, reviewable chapter drafts and publication with existing revision history preserved.
