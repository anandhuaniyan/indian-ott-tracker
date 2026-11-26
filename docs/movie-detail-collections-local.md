# Movie detail collection previews — 4 October 2026

Implemented locally. **Not deployed.**

## Findings and layout fix

Movie previously mapped the complete cast, crew and each poster/backdrop/logo gallery into the DOM. Lazy loading delayed requests but did not limit image elements. Galleries used image `height: 100%` inside auto-sized grid rows without a reserved image slot; intrinsic dimensions arriving during lazy load changed row and page heights. Long people labels also needed explicit shrinkable card/text sizing.

Captured pre-change source was served separately without overwriting the working tree. With 48 cast, 48 crew and 60 pictures, Comments moved from document y=13725.36 to y=15556.78 at 320px as the logo images loaded (1831.42px). At desktop it moved 507.89px. This reproduces unstable flow and excessive page length. **Literal image overlap behind Comments was not reproduced in this fixture**; no absolute positioning, floats or z-index defect was found in these original sections. A specific affected movie/image or browser may be needed to reproduce that exact reported symptom. The fix removes the sizing ambiguity and verifies actual containment rather than masking it with z-index or clipping the collection.

Scoped movie collection grids now reserve aspect-ratio slots (poster 2:3, backdrop 16:9, logo 7:3), with a 360px maximum slot height. Images fit those slots without distortion. Each collection remains in normal flow with its full content height. People cards cannot grow past the available width; profile images retain fixed dimensions and long names wrap. Other pages' gallery/people selectors are unchanged.

## Behavior and exact scope

All three collections initially mount **8 items above 640px**, **4 at or below 640px**. Pictures has one combined limit across poster/backdrop/logo groups, not a separate limit per group. All stored pictures remain available. Existing gallery group headings remain within Pictures. Each section independently offers View More Cast/Crew/Pictures and Show Less, with accessible expanded state and controlled region. Empty collections are omitted; lists at or below the limit do not show a redundant button. Crossing the breakpoint updates the collapsed preview. Changing the movie resets expansion through movie-specific component keys.

Only preview items are mounted before expansion. Existing lazy image loading/async decoding remains. Source data and full Movie JSON-LD actor lists are unchanged. Existing metadata, OTT, rating, trailers, Comments API/form, links, admin and SEO logic are preserved. Existing release/company/keyword/external-ID information stays in its original order before Comments.

Application files changed:

- `frontend/src/components/MovieCollection.jsx` — shared responsive disclosure.
- `frontend/src/pages/Public.jsx` — collection integration only.
- `frontend/src/styles.css` — scoped movie collection sizing/layout/button rules; earlier Donation styles retained.
- `frontend/src/components/MovieCollection.test.jsx` — empty/fewer/exact/large lists, limits, toggles, breakpoint listener and accessibility.
- `frontend/src/pages/MovieCollections.test.jsx` — actual Movie integration, independent expansion, complete mixed galleries, links, Comments order, data/structured-data preservation.

Local QA fixtures, captured before files, screenshots and geometry evidence are under ignored `tmp/movie-sections-20261004/`. They are not application code or production assets.

## Verification

Full frontend suite: **29 files / 365 tests passed**. Production frontend build: **PASS**, with the existing React Router `use client` bundling warnings. No tests/build failures. No release or production restart.

Browser checks used the real Movie component and site CSS with synthetic long names, unusually tall/wide images, 48 cast, 48 crew and 60 pictures. At **320, 375, 390, 430 and 1440px** the initial previews had the expected limits, expansion rendered all items, and Show Less restored the limit. Expanded image/card bounds stayed within their own collection; Comments top was below all collection bottoms. No horizontal overflow or clipped collection controls. Desktop and mobile screenshots were visually inspected. Final local page had no console error logs. At 375px, Comments document position remained exactly y=3341.21875 before/after lazy loads: **0px movement**.

Geometry evidence: `tmp/movie-sections-20261004/browser-checks.json`, `baseline-geometry.json`, `baseline-mobile-geometry.json`. Screenshots: `desktop.png`, `mobile.png`. Testing was local; no production movie/comment data was edited or submitted.

## Existing unrelated work

Existing dirty/untracked Donation/PayNow, admin login, Games/multiplayer, backend, migration, recovery/deployment, media, analysis and other work remains untouched. Before/after Git status added only Public.jsx and the three new component/test files; styles.css was already dirty. The added CSS block was checked against the captured pre-task styles so its pre-existing changes remain intact. No commit, push, Git history reconciliation or deployment was performed.
