# Chapter 1 demonstration assets

## Thorn-crowned queen

`thorn-queen.png` is original artwork generated for this project using the built-in imagegen tool, with `transparent_background: true`. No CLI/API fallback was used. The generated RGBA PNG is 1024 Ã— 1536, 2,922,301 bytes; its alpha ranges from 0 to 254. The original output remains in the Codex generated-images directory; the selected project copy preserves its alpha without editing.

Exact generation prompt:

> Use case: stylized-concept. Project asset: original transparent supernatural character cutout for The Hollow Crown dark-fantasy novel, not a UI mockup. A frightening pale adult spectral queen wearing a crown of intricate black thorns, long dark flowing hair, silver-white hollow luminous eyes, ancient weathered pale skin, tattered charcoal royal robes dissolving into translucent wisps. Facing the viewer in a menacing three-quarter pose, both slender hands reaching forward, an intense eerie expression, full upper body and trailing robes entirely within frame. Premium cinematic dark fantasy creature concept art, photorealistic painterly VFX realism, cool moonlit rim light, high detail face and crown, readable silhouette at phone size. The queen is a supernatural apparition, no blood or gore. Isolated on genuinely transparent background with preserved alpha, no scenery, no floor, no opaque vignette or background, no text or watermark. Leave a little transparent padding around crown, hands and robe so a frontend can animate the entire sprite approaching the viewer. Portrait composition.

This is a static transparent character image animated by the frontend timeline, not a frame-by-frame character animation. Animated WebP uploads are also supported subject to explicit budgets; transparent video and multi-file PNG sequences are not implemented in this demonstration.

## Recorded metallic horror stinger

[Horror Stinger 4.wav by F.M.Audio](https://freesound.org/people/F.M.Audio/sounds/614716/) is licensed under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). The creator describes a contact-microphone recording with low-frequency rumble and a metallic stab, designed for horror. Credit is retained in the local media record, this file and the reader's Cinematic asset credits section.

Source obtained from the creator's publicly accessible HQ MP3 preview, discovered in the sound page's public HTML: `https://cdn.freesound.org/previews/614/614716_7805242-hq.mp3`. The original full-resolution WAV download requires a Freesound login and was not obtained. No login, checkout or paid purchase was performed.

`horror-stinger-4-source.mp3` retains the public preview. `thorn-queen-stinger.wav` is a derivative: decoded to 48 kHz, mono 16-bit PCM; truncated to six seconds with a 250 ms release fade. The original recorded attack is preserved. It is not synthesized or a procedural sound exported as a recording. Conversion is reproducible with `scripts/reader_decode_recording.cjs`. Source duration: 8.0266875 seconds. Converted peak before playback normalization: 0.5785427. The existing audio engine normalizes decoded media to a maximum peak of 0.6 before applying the independent horror gain, master gain and dynamics compressor.

The demo currently uses a 2.6-second visible hold and a controlled audio fade, rather than playing the entire six-second file. A human listening check on intended headphones/speakers remains advisable. The compressed source should not be described as the creator's original 96 kHz/24-bit WAV master.

## Natural apparition revision — local preview only

`thorn-queen-natural-v2.png` is an original built-in imagegen edit of the existing project character, generated with transparent_background=true. The original asset is retained. The local port-8768 preview serves the revision for visual asset 1 without database edits; production is unchanged.

Prompt: Make the existing queen a believable photographic adult woman apparition: natural pale skin, normal dark irises, solemn expression, simple small black-thorn circlet, naturally falling dark hair, ordinary human hands and short fingernails, one gently reaching hand, simple aged charcoal linen dress with realistic folds and soft moonlight. Retain the centered portrait silhouette and transparent padding. Remove glowing eyes, claws, ornate armor, exaggerated tendrils and artificial glow. Genuine transparent RGBA background, no scenery, text or watermark.

## Screen-side hands — local presentation revision

`screen-edge-hands.png` is original transparent artwork generated with the built-in imagegen tool. Prompt: only two realistic pale human hands and partial wrists reaching inward from left and right image edges, central 60 percent transparent for reading; photographic horror texture, cool subdued moonlight, natural fingers and short nails, shadowy sleeves; no face, torso, crown, scenery, glow, text, blood or watermark.

The local preview now uses these edge hands plus a dim, blurred passing silhouette derived at render time from the retained natural ghost artwork. Existing recorded stinger is unchanged. A single subdued light pulse is rendered only when the user's flashing preference is enabled and reduced motion is off. No database records were changed.

## Chapter 1 next-generation performance

`queen-performance-source.png` retains original built-in imagegen artwork depicting eight distinct head, face and hand poses. `queen-performance-manifest.json` records prompt and provenance. `reader_prepare_character.py` validates distinct poses and alpha, produces bounded desktop/mobile atlases and an eight-frame animated WebP preview, and writes integrity hashes. Runtime atlas frames follow the same timeline as recorded cues; this is not a still image presented as a rigged character. No CLI generation or franchise character was used.

All three demo sound layers derive from the existing F.M.Audio CC BY 4.0 recording: filtered directional presence, central recorded impact, and a lower-gain offset/reverberant layer. These are not authentic breathing, whisper or creature voice recordings; those remain production gaps. The short deterministic impulse response is an algorithmic reverb filter, not an original field recording.


## Chapter 1 corner watcher redesign (local draft, 2026-10-11)

- `corner-watcher-source.png`: original generated two-cutout sheet, built-in imagegen, referenced the retained natural queen only for identity/hair/thorn crown. Generated original preserved outside the repository.
- `corner-watcher.webp`: quiet closed-mouth half-body watcher, 720 square, genuine alpha, 190,270 bytes.
- `corner-watcher-close.webp`: distinct closed-mouth close portrait, 720 square, genuine alpha, 211,878 bytes.
- Derivatives use equal half-sheet extraction and proportional downsampling, without changing character expressions. SHA256 values and source path are in `corner-watcher-manifest.json`.
- These are two still portraits. Idle animation is a bounded CSS/DOM head/shoulder tilt (<1 degree and <1 pixel), not facial rigging or generated video.
- Scare uses the retained licensed F.M.Audio recording (asset 2, existing attribution above), played briefly through the independent horror channel. No newly synthesized or unlicensed scream is substituted.
- Creative approval is pending. Only local Chapter 1 revision 4 uses these assets; later chapters retain their previous assignments.
