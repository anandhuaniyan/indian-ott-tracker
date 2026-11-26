# TV Series, Web Series and Anime — Phase 3 frontend

24 October 2026, Asia/Singapore. **Implemented for isolated local review; all new feature flags default OFF. Production remains NO-GO.** No deployment, production database write, migration, container restart, production environment change, advertising work, authentication modification or Chess recovery occurred. All existing holds remain.

## Baseline and protected scope

All six requested design/Phase 2 documents and the actual frontend/API implementation were inspected before code changes. Baseline Git commit: `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. The working tree already had **6,910 porcelain status lines**; its exact status was saved in `ops/tv-series-phase3-20261024/git-status-before.txt`. No reset, clean, stash, branch switch or discard was performed.

`baseline.json` hashes 553 protected files covering existing frontend, backend, migrations and infrastructure configuration. `feature-inventory.json` records routes and the files for movie discovery/detail/search/providers/calendar/ratings, Games/Chess/rooms/voice, Dream Cast, Reader's Corner, auth/account controls, donations/support, administration, Instagram, SEO and flags. Explicit routes and dynamically enumerated arcade routes remain intact. The inventory distinguishes actual routes/files from features that do not have a standalone page; no new user-management/profile implementation is claimed.

Only **`frontend/src/app/App.jsx`** changed among those existing files. Its edits are additive: TV navigation/config imports, one lazy feature-module import, three gated route entries and one navigation disclosure. Removing those exact additions reconstructs the captured original App. All other protected files are byte-identical. Existing uncommitted work is preserved. The task-specific `phase3.patch` is the review scope; do not deploy or stage the entire dirty working tree as this feature.

## Files added and integration

Dedicated module: `frontend/src/features/tv/`:

- `config.js`: literal build-time feature switches.
- `api.js`, `hooks.js`, `presentation.js`, `types.js`: isolated request/error handling, cancellation, private lifecycle, safe URLs, date presentation and documentation types.
- `Navigation.jsx`, `navigation.css`: native disclosure menu, scoped styles and additive TV/Web/Anime/Upcoming/account links.
- `TvApp.jsx`: lazy module's nested routes.
- `Catalogue.jsx`, `Details.jsx`, `Calendar.jsx`, `Account.jsx`, `components.jsx`: public/private screens and components.
- `tv.css`: styles scoped to `.tv-feature`; no existing global CSS is edited.
- `Tv.test.jsx`, `test/fixtures.js`: synthetic tests and Phase 2-shaped data, excluded from production bundle imports.
- `README.md`: local-only usage and limitations.

Also added `frontend/.env.tv.example`, this report and QA artifacts under `ops/tv-series-phase3-20261024/`. Package manifests, lockfile, application initialization, movie components, search components, user authentication, backend APIs, Nginx, Docker/Cloudflare/Celery configuration and sitemaps are unchanged.

## Pages and supported data

New gated routes:

- `/series`: catalogue, isolated series search, original/alternative-title queries through the existing API, language/genre/year/country/provider filters, deterministic supported sort and cursor pagination.
- `/series/web`: the same catalogue constrained by **`distribution=web_original`**. TV presence on streaming alone does not imply web-original classification.
- `/anime`: `/api/v1/anime`, which exposes reviewed classifications; no animation/language/origin inference is added.
- `/series/:id`: cinematic poster/backdrop, actual title/original title, synopsis, genres/languages, first air date, source-labelled ratings, credits, season selector and scoped availability.
- `/series/:id/seasons`: paginated season navigation, including specials.
- `/series/:id/seasons/:seasonNumber`: season details, episode list, spoiler opt-in, runtime/air dates, pagination, viewing state and **season-only** availability.
- `/series/:id/seasons/:seasonNumber/episodes/:episodeNumber`: episode deep links, spoiler control, actual metadata, viewing state and episode-only availability.
- `/series/calendar`: date/country/timezone/event-type filters, week navigation, accepted dated events and cursor pagination. Calendar responses contain IDs rather than names; the UI resolves at most 24 unique names with three concurrent reads, showing a generic details link if unavailable. No series title is guessed from an ID.
- `/account/series`: private paginated watchlist, gated separately.

The Phase 2 API has **no featured, popular, trending or release-recency catalogue feeds**, no live facet-options endpoint and no episode-still field in its response models. These are deliberately not fabricated. Discovery shows genuine catalogue results and the separate accepted-event calendar. Genre/language/country/provider menus are a limited curated set of query choices, not live availability/facet counts or a promise of complete global coverage. Broader filters/ranked feeds need backend capability work.

Episode artwork is omitted because the current episode contract does not supply it; no poster is mislabelled as an episode still. Series posters/backdrops use returned fields, dimensions and safe local/TMDB URLs; failed/missing posters get an accessible fallback. Test artwork is generated inert SVG in the loopback harness and explicitly labelled synthetic. Fixture names/artwork references were checked absent from built JavaScript.

Ratings retain their actual source, scale and votes. Provider records show country, offer type, recorded presence/absence, supplied confidence and last **checked** date. A check date is not called a verified premiere date; zero/missing confidence displays “Independent verification not supplied”. Series availability is never copied onto episodes. Only supplied, validated TMDB links are shown; unknown offers have no invented streaming link.

## Search, flags and privacy

Movie search URLs, ranking, keyboard behavior and API response groups are untouched. The new catalogue links back to existing movie search; it provides the explicitly permitted isolated series-search fallback. A mixed results UI is not presented as implemented without a compatible backend contract.

`VITE_ENABLE_TV` defaults false unless exactly `true`. OFF hides the disclosure and removes the new App route entries, so direct series navigation receives the existing not-found behavior. `VITE_ENABLE_TV_ACCOUNT` additionally gates watchlist/progress UI and requests; it cannot bypass backend `SERIES_ENABLED`, `SERIES_ACCOUNT_ENABLED` or authentication. The example environment file is not loaded automatically and no production environment file was edited.

New requests use the existing API-origin convention, with a separate nonpersistent/no-store client. Public reads omit credentials. Private reads/writes include credentials, use observed revisions and never enter the existing shared GET cache or browser persistent storage. Partial watchlist/progress pages are traversed with finite caps before state is inferred; missing progress is not silently called unwatched. Country/navigation changes clear stale data and abort pending reads. Account/auth/focus/restored-page signals recheck private state. No automatic mutation retry occurs after uncertain failure or a revision conflict; refresh performs a read.

Watchlist membership and viewing progress are independent. Writes add/update/remove membership or explicitly mark a returned episode watched/unwatched. Progress describes only loaded episode records and never implies whole-series completion. No viewing is inferred from a provider-link click.

**Real authentication remains unqualified because of the existing recovery quarantine.** Browser private APIs deliberately return 503; the UI displays denial/retry and exposes no write controls. Unit tests with mocked responses qualify happy-path payloads/revisions/credential options, not actual sign-in, cookie receipt or trusted-recovery availability. 401 links use the unchanged existing login route. No auth guard, middleware, API or recovery code was modified or bypassed.

## SEO and design

The interface retains existing dark surfaces, typography, responsive container and movie navigation. It adds scoped poster grids, cinematic detail backdrops, native season selects, loading skeletons, empty/error/retry states, lazy non-hero artwork, explicit spoiler controls and reduced-motion rules. The disclosure closes after choosing a destination. No existing navigation item is removed.

Each new page prepares canonical/meta/Open Graph information through existing `Seo`, plus sourced `TVSeries`/`TVSeason`/`TVEpisode` JSON-LD where appropriate. **All new pages remain noindex and do not emit analytics-ready signals**, pending crawler parity and release qualification. Private/search/empty states cannot become indexed merely by enabling a frontend flag. Existing movie canonical logic and production sitemap behavior are untouched. Backend crawler rendering/series sitemaps and rich-result qualification are not claimed.

## Tests and builds

Evidence directory: `ops/tv-series-phase3-20261024/`.

- **Before changes: 120/120 existing frontend tests passed** — `regression-before.json`.
- **After final source changes: 140/140 passed**, comprising the same 120 existing cases plus 20 TV cases — `regression-after.json`. Covers catalogue query/filter/cursor behavior, web/anime contracts, details, specials, spoilers, country/stale-read cleanup, invalid identifiers, calendar, missing/error states, default-OFF integration, private quarantine/401, mocked watchlist/progress writes, pagination, revision payloads and URL safeguards.
- **117/117 existing protected-game tests passed** — `protected-games-tests.json`: Chess presentation/art/audio/history/motion/review/room UI, invitation/login-return/share and voice hooks. These were run after integration against unchanged protected source; they were not falsely labelled a pre-change baseline run. They are mocked frontend tests, not live multiplayer/voice service or Chess recovery qualification.
- **Three optimized Vite builds passed** — `build-results.json`: captured-before App, final TV-OFF and explicit TV-ON. The original Vite configuration is reused; the baseline loader reads a frozen App copy without rewriting the working tree. Outputs stay in the QA directory. API origin is loopback/same-origin and analytics/advertising IDs are blank for synthetic testing. These are optimized local review builds, not deployable production-environment/image qualification.
- **146 original browser records passed** in Chromium (installed Edge channel) and WebKit: 84 existing-page comparisons across baseline/OFF/ON, 2 default-OFF route checks, 54 TV page/viewport cases and 6 remote-containment checks — `browser-results.json`.
- Following TV-only calendar/form/poster refinements, the final TV suite repeats nine pages at **320, 390, 768, 1024 and 1440px** in both engines — `browser-final-tv.json`. It records 90 responsive/layout/label/canonical cases plus separate native-keyboard and network diagnostics. The WebKit sequential-link limitation below remains UNQUALIFIED, not a blanket accessibility PASS.

Existing-route browser comparison includes homepage, movie discovery/search/detail, games/Chess/invite, Reader's Corner, login/admin login/Dream Cast moderation, donations/support and Instagram guarded routing. Main content/title/links matched the frozen baseline with flags OFF and ON; the new disclosure is the intentional header difference when ON. Existing Dream Cast rendering and community/admin/account UI are additionally covered by relevant unit suites. Full signed-in admin moderation, donation transactions, publishing, real multiplayer and voice networking were not exercised; no claim is made that those backend workflows were requalified.

## Accessibility and browser findings

Final TV checks cover one H1, named form/link/button controls, no document horizontal overflow at the five tested widths, explicit labels and native selects, canonical/noindex state, loading/errors and keyboard operation. CSS focus outlines, readable light-on-dark colors and reduced-motion behavior are present. These checks are not an axe audit, formal WCAG certification, screen-reader session, physical-device test or browser-zoom qualification.

**WebKit full-link sequential Tab traversal is UNQUALIFIED under the installed browser's default keyboard policy.** An independent page containing only two native links and a button reproduces the skip: Chromium tabs to the second link; WebKit tabs to the button. The anchor-only season-list case exposed this stronger test assumption. Application focusability was not rewritten to force a pass. Explicit focus-and-Enter navigation works, and native form navigation works, but full-link traversal with the desired Safari/system full-keyboard setting still requires a human/device check. The diagnostic and affected cases retain this annotation in `browser-final-tv.json`.

Earlier harness failures are recorded, not application PASS results: initial loopback `/` path validation returned 403; a network-idle wait conflicted with existing remote-font loading; an inherited API origin needed explicit loopback pinning; and the preexisting Google Fonts request violated an initially overbroad “no attempted remote request” assertion. The corrected harness records and aborts that baseline font request, rejects any new unexpected remote host, and forwards no external traffic. Tests use content readiness rather than waiting for unrelated background network silence. Unit testing also found and corrected ambiguous progress-button naming and a private-storage image-path fallback. All final application test suites pass.

## Responsive screenshots

Eight final screenshots are retained, with synthetic metadata/artwork and quarantine visible where applicable:

- [Catalogue mobile](../../ops/tv-series-phase3-20261024/screenshots/series-390.png) and [desktop](../../ops/tv-series-phase3-20261024/screenshots/series-1440.png).
- [Detail mobile](../../ops/tv-series-phase3-20261024/screenshots/series-1-390.png) and [desktop](../../ops/tv-series-phase3-20261024/screenshots/series-1-1440.png).
- [Season mobile](../../ops/tv-series-phase3-20261024/screenshots/series-1-seasons-0-390.png) and [desktop](../../ops/tv-series-phase3-20261024/screenshots/series-1-seasons-0-1440.png).
- [Anime mobile](../../ops/tv-series-phase3-20261024/screenshots/anime-390.png) and [desktop](../../ops/tv-series-phase3-20261024/screenshots/anime-1440.png).

Mobile detail and desktop catalogue were visually inspected; no existing-feature stylesheet was changed to improve these layouts. Mock artwork is not a commercial rights claim.

## Remaining work and Phase 4 readiness

**GO for isolated Phase 4 capability/data integration and review; NO-GO for production.** The frontend works with explicitly enabled flags and Phase 2-shaped fixtures; live end-to-end backend/account publication is not claimed.

Remaining dependencies:

1. Resolve existing authentication recovery qualification through its separate workstream before real watchlist/progress acceptance. Keep the current denial behavior and all holds.
2. Provide licensed, reviewed series data, publication/metadata correction/admin workflows and safe migration lineage/rehearsal from Phase 2. No database or ingestion action is authorized by this report.
3. Extend backend capabilities if featured/popular/trending/recency feeds, complete dynamic facets, episode stills, mixed search, richer calendar names/summaries or complete progress denominators are required. Current UI does not invent them.
4. Resolve the default-WebKit full-link traversal qualification on target devices; add screen-reader, text zoom, comprehensive contrast/assistive-tech checks and real-data performance measurements before release.
5. Qualify crawler/browser parity, new sitemaps, desired canonical/indexing policy, source/attribution/rights and existing consent/analytics behavior as separate scope. No new pages should be indexed yet.
6. Reconcile the then-approved production frontend/API baseline and all unrelated pending work; prepare immutable release/rollback assets and obtain separate production authorization. This task does not select an image, resume Chess recovery or deploy Journey.

Browser contexts/loopback servers are closed by harness cleanup; no QA container or production resource was created or modified. Builds, screenshots and test evidence are intentionally retained for review. Exact added/modified paths and hashes are in `inventory.json`; task delta is `phase3.patch`. Stop here: no production execution is authorized.
