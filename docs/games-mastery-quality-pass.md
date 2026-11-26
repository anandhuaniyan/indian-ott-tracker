# Games mastery quality pass

Status: implemented and verified locally; not deployed. Handoff: 3 October 2026, Asia/Singapore.

This pass extends the existing Remix graphics/abilities work and preserves the newer CineGuess implementation. The catalogue now contains 19 games. “10/10” remains an aspiration, not a demonstrated rating or completion claim.

## Shared improvements

- Browser-local arcade passport: best medals, completed runs, play time, recent game, XP and levels. Invalid or unavailable storage does not stop gameplay. Completion is guarded against duplicate recording.
- Favorites with a dedicated catalogue filter and earned-medal indicators.
- Original, Glacier and Sunset cabinet accents; extra accents unlock at three and nine medals.
- A UTC-day seeded Daily edition for the 18 canvas games. Replays are allowed; local daily bests are retained for 14 dates. Seeds reproduce random sequences; inherently deterministic artwork/rules can repeat.
- Classic remains separate from local Remix/Daily scoring. No new ranked submission path or backend change was introduced.
- Playfield-first layout, collapsible mastery rules, focus view, compact live mechanic descriptions and end-of-run recap. UI/UX skill guidance informed progressive disclosure, visible controls and mobile sizing.
- Optional synthesized cues for scores, abilities, medals, completion and failure, with audio-node cleanup. Sound starts off.
- Landing-page metadata no longer imports the full game engines just to display Remix labels.

## Game-specific additions

- Farm & Build: different crops harvested successively on a plot earn a rotation bonus.
- Bubble Shooter: every sixth successful shot is a color-matching prism; scoring wall-bank shots earn bonuses.
- Fruit Merge: timed cascade bonuses and a visible cascade indicator.
- Color Sort: one-time per-color sealing rewards per level; undo does not duplicate them.
- Pixel Art Puzzle: precision streak rewards, a miniature artwork reference and existing contained zoom/flood painting.
- Block & Key Puzzle: highlighted rune-color targets with bonus clears.
- Classic Snake Remix: solid garden rocks and rock-safe food placement; Classic remains unchanged.
- Neon Lane: consecutive pickup bonuses, broken by missed pickups.
- Tower Drop: every third perfect drop restores a stabilizer charge.
- Orbit Escape: crystal-earned one-hit shields and an orbital trail.
- Movie Rush: a ten-catch streak activates six seconds of double-scoring Spotlight, with a visible lighting effect.
- Meteor Defender: eight-hit boss meteors every 25 seconds of actual play, armor bars and a 500-point total defeat reward.
- Bridge Runner: target platforms drift during bridge growth, then lock for the crossing.
- Gravity Flip: clean-pass milestones charge a one-hit recovery shield.
- Color Rush: sub-second correct-answer bonuses and average response-time feedback.
- Memory Blitz: alternating forward/reverse recall rounds.
- Number Merge Rush: per-column merge-point forecasts.
- Laser Maze: optional expiring relic detours; Daily maze generation uses the day seed.
- CineGuess OTT: corrected last-round double counting, retained actual clue usage in results, reset streak on skipping, cleaned toast timers and handled clipboard failure. Daily and 20-film marathon runs are now local-only rather than competing with five-film Showdown. Shared passport records their results. The auxiliary canvas engine also rejects eliminated answers.

## Verification

- `npm test -- --reporter=dot`: 286 passed across 23 test files.
- `npm run build`: successful. Existing React Router `use client` bundling warnings remain non-fatal.
- New tests cover all 19 engine constructions/rendering, same-day determinism, changing daily maze/sort boards, Classic isolation, rocks, reverse memory, prisms, precision bonuses, rotation, relic expiry, boss rewards, eliminated answers and storage behavior.
- CineGuess integration tests cover a complete 1,500-point local daily and a 9,500-point ranked five-film run without final-round double counting.
- Browser: all 18 canvas Daily editions launched, used an ability and paused successfully.
- Browser: all 19 pages checked at requested 375px and 768px viewport widths; no horizontal document overflow or visible buttons below 43px height. The mobile browser reported 360px usable document width after scrollbar allocation.
- Browser: CineGuess daily completed with 1,500 displayed/saved points, three medals, unchanged Classic best and Glacier unlock. Favorites and passport progress survived reload.
- Browser: mobile Pixel Art focus mode hid the sidebar; its 720px zoom canvas stayed inside a 306px scroll container without widening the page.
- No browser console errors were observed in the verification tab, including after enabling audio.
- Screenshot: `tmp/games-mastery-preview.png`. Local preview: `http://127.0.0.1:5188/games`.

## Remaining quality gates

These are improved lightweight browser games, not evidence of industry-leading or “10/10” quality. Longer real-player sessions are still needed to tune difficulty curves, reward pacing, replay value and touch comfort. Full screen-reader gameplay equivalence is not established for canvas games. Sound controls were exercised but audio quality was not independently auditioned. CineGuess's curated streaming-platform facts were not re-audited for current regional availability in this pass.

Progress is deliberately browser-local, not account-synced. Remix and Daily are practice/challenge formats, not competitive anti-cheat systems. Production is unchanged and requires a separately authorized deployment and production smoke test.

The workspace contains substantial pre-existing tracked and untracked changes. No broad cleanup, commit or deployment was performed.
