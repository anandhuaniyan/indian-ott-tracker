# Farmstead — physical Android Chrome / iPhone Safari checklist

Status: the user has both phones. **Neither device has supplied test results yet.**
Browser emulation, accessibility-tree inspection and CPU throttling do not replace
these checks. Actual VoiceOver/TalkBack spoken output remains unverified.

## Before testing

- Use the exact approved **isolated preview** of the five-file source manifest at
  `ops/farmstead-quality-20261015/source-manifest.json`, not the undeployed production
  website and not an unrelated development build.
- A phone-accessible isolated preview is not currently exposed. The automated fixture
  binds only to 127.0.0.1 and cannot be opened by a phone over Wi-Fi. Preparing private
  preview access is a separate setup step; do not open production ports, disable a
  firewall, or enter real credentials just to complete this checklist.
- Record model, OS/browser version, portrait/landscape viewport if known, build hash,
  date/time and whether battery/power-saving mode was enabled.
- Test without submitting production scores or sending notifications. Farmstead is
  local/unranked. Only completed-contract collection progress persists; unfinished
  contracts intentionally restart on navigation/reload.

## Touch and layout

1. Open Farm & Build, choose Explore Farmstead and inspect all eight contract cards.
   Start First harvest, then replay it. Choose Summer baskets and another mixed-crop
   contract. Check readable crop names and naturally wrapped controls.
2. Select seeds with the compact picker and the illustrated seed buttons. Plant in
   every part of the field; scroll starting on a plot without planting accidentally.
   Cancel a touch by scrolling or moving away. Check rapid taps and browser pinch zoom.
3. Advance day/Grow field to see watering and growth. Harvest ripe crops and check
   coins, crop growth, delivery progress, and reward animations agree with actions.
   Animations must not delay input or double-award rewards.
4. Build irrigation when affordable. Confirm immediate water increase and 12 water
   on subsequent mornings. Try a different crop in a harvested plot and verify the
   rotation bonus/label. Complete, replay, advance to the next contract and return
   to the gallery. Reload and verify completed-contract status remains saved.
5. Rotate during planting, growth and harvesting. Collapse/expand browser bars.
   Check notch/home-indicator clearance, keyboard focus, page scrolling, and that
   no primary action is clipped or needs sideways page movement.
6. Navigate to Classic/Remix/Daily and back in the isolated preview. Ensure original
   edition controls and artwork load correctly. Do not test ranked writes in production.

## Accessibility and sustained use

1. Enable TalkBack on Android / VoiceOver on iPhone. Navigate contract choices,
   seed picker, plots, progress, guide and results. Check names, selected state and
   contract descriptions make sense without seeing artwork.
2. Plant into two different plots. Check the status identifies each plot. Advance
   multiple days; check the day changes in announcements. Harvest and check the
   delivery count is understandable. Result focus must be onscreen, with title/summary.
   Record whether rapid announcements merge, disappear or become too verbose.
3. Increase text size/browser zoom, use landscape, and enable OS reduced motion.
   Confirm controls remain readable/usable and essential numeric feedback stays visible
   when moving effects are suppressed.
4. Play for at least ten minutes, repeating complete/replay/gallery flows. Include a
   lower-powered Android/power-saving run if available. Record stutter, input delay,
   heat, battery impact, tab reloads, lost completion state, or incorrect rewards.

## Results to send back

For **each** phone, return:

- Device / OS / browser version / preview build hash:
- Portrait and landscape touch/layout: PASS / FAIL / NOT TESTED
- Notch/browser-bar/safe-area behavior: PASS / FAIL / NOT TESTED
- Plant / grow-water / harvest / irrigation / rotation: PASS / FAIL / NOT TESTED
- Completion / replay / next / gallery / reload persistence: PASS / FAIL / NOT TESTED
- VoiceOver or TalkBack spoken labels/announcements: PASS / FAIL / NOT TESTED
- Large text / zoom / reduced motion: PASS / FAIL / NOT TESTED
- Sustained session duration and power-saving settings:
- Defect reproduction steps, screenshots or recording:

Do not mark any unchecked row PASS. These results are required before physical-device
sign-off; possession of both phones alone is not sign-off.
