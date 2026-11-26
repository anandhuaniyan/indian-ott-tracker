# Series frontend design

Design only, 23 October 2026. Maintain the current React/Vite/React Router structure and OTTTracker visual language. No frontend, game, authentication or advertising code is changed by this task.

## Existing design to retain

`frontend/src/styles.css` defines the dark `#111217` surface, light typography, Inter/system fonts, `--site-content-max: 1440px` and responsive `--site-gutter`. Reuse existing card, button, form, loading/error and layout patterns from `components/ui.jsx`, `LanguageTabs.jsx`, `ReleaseInformation.jsx` and `pages/Public.jsx`. Do not introduce a second CSS framework, new icon family, decorative animation system or wholesale header redesign.

Current `app/App.jsx` has a crowded primary navigation; adding several ungrouped links is a mobile risk. Add a feature-flagged **Series** destination with catalogue subnavigation “All series / Web series / Anime / Upcoming”. Expose **Anime** as a directly reachable destination within the same discover/navigation menu and series tabs, not a new catalogue identity. Existing Movie, Search, OTT, Calendar, Games, account and other destinations remain available. A mobile menu must be button-controlled and keyboard operable, with no hover-only submenu. Navigation changes require regression review; do not remove current links to make room.

## Routes and page composition

- `/series`: catalogue with query, country, language, genre, provider, distribution and status filters. Cards link to stable internal series IDs. TV/web classification is a badge, not inferred from provider. Preserve filters/cursor in URL/back navigation, reset pagination on filter changes and cancel stale requests.
- `/series/web`: curated filter preset for confirmed web-original/distribution claims. Canonicalize individual works to `/series/{id}`; do not duplicate their detail pages.
- `/anime`: confirmed anime series discovery with language/origin, status and season filters only where supported. State that this catalogue is series; do not imply all animated content or existing anime films are included. Unconfirmed candidates never appear as authoritative anime classifications.
- `/series/:id`: title/original title, poster/backdrop, runtime/status summary, source-labelled ratings, region-specific provider summary, synopsis, cast/crew, season selection and upcoming verified event. Display first air date separately from streaming release. No video player is introduced.
- `/series/:id/seasons/:seasonNumber`: deep-linkable season view, accessible native selector or equivalent, poster/overview and paginated episode list. Specials is labelled “Specials”, season 0. Selecting a season changes URL; back/forward restore it. Reset stale content/readiness while loading.
- `/series/:id/seasons/:seasonNumber/episodes/:episodeNumber`: optional detail route when sufficient content exists, with breadcrumb/parent links. Sparse placeholder episodes remain a list entry, not thousands of indexable thin pages.
- `/series/calendar`: upcoming episode/season/streaming events with previous/next period controls and country/timezone labels. Mobile defaults to a date-grouped agenda; desktop may offer calendar view. Do not change the existing movie calendar route or silently add series events to it.
- `/account/series`: later private watchlist/progress, using existing login flow and private-route handling. Login return paths must be validated locally; no authentication change.
- `/admin/series`, nested record/import/job views: later administrative workbench, reusing existing shell/form patterns and existing server authorization. Public draft preview needs authenticated/no-store access, never a guessable public bypass.

Proposed modules: `pages/series/SeriesCatalogue.jsx`, `SeriesDetail.jsx`, `SeasonDetail.jsx`, `SeriesCalendar.jsx`, `AnimeCatalogue.jsx`, and scoped `components/series/*`. Keep them lazy-loaded. Introduce typed/view-model adapters such as `SeriesCardModel`; do not pass TV objects to components that assume `movie.title`, movie rating source or `/movies/{id}`. A shared visual `PosterCard` may be extracted only with unchanged movie tests/snapshots. Do not make the existing large Public/Admin modules larger with all series behavior.

## Detail and season interaction

Desktop hierarchy: breadcrumb; title/format/status; poster and essential summary; region/where-to-watch; synopsis; selected season/episodes; cast/crew and sources. Mobile follows the same logical reading order, with a compact poster/title group and stacked sections. The hero does not obscure the title; backdrop is decorative with a readable overlay. Reserve poster 2:3 and episode still 16:9 space, provide dimensions/srcset, lazy-load below-fold images and keep the visible hero bounded.

Each provider offer includes country, offer type, last checked time and scope: for example “Series listing; seasons not confirmed”. No links are fabricated; if only a supplied TMDB availability page is available, label that destination accurately. “No verified information” differs from “confirmed unavailable”. Country changes refetch only scoped information, with no stale country rows during loading. Provider logos have accessible names and required attribution.

Each episode row shows episode number, title, known air date or “Date unconfirmed”, runtime when known and a spoiler toggle for summary/still if needed. Do not reveal episode synopsis by default after the user's watched boundary. Large lists are paginated; semantic lists with Load more are preferred initially over virtualization that breaks focus or crawler access. Progress controls come later and are explicit checkboxes/buttons, never automatic “watched” when following a streaming link.

Show metadata completeness honestly: upstream “24 episodes” with only 12 locally loaded does not imply all 24 are known/published. Returning/ended/cancelled series status is separate from the user's watchlist status. A progress bar, if meaningful, has text for numerator, denominator and completeness; it must not count unaired episodes as missed.

## Loading, failures and private state

Catalogue/detail skeletons reserve real dimensions; readiness is emitted only after current content settles. Preserve the existing `Seo`/`pageReadiness` pattern so future tracking does not run against stale titles. Do not add new tracking events or change the qualified GA4/ad candidates in this task. New series pages have no advertising integration work.

Use page-level error + retry for failed primary data, and local section errors for providers/episodes so a temporary metadata outage does not blank the whole page. A stale response must have an explicit last-updated label, not “available now”. Missing images get the existing neutral fallback. Unknown series IDs return real not-found behavior. Keep aborted requests out of visible error toasts.

Later user-state operations show saving/saved/error, preserve unsaved intent on recoverable failure and revert optimistic changes on denial. Revision conflict prompts refresh rather than overwriting another tab. Failed authentication uses the existing login flow; do not treat network failure as a logged-out/authorized guess. No public cache contains account data. Bulk watched actions require a bounded preview/confirmation and an undo strategy based on recorded previous state.

## Accessibility and responsive acceptance

Plan using the UI/UX skill's accessibility, responsive and interaction guidance while retaining existing tokens:

- Keyboard navigation, visible focus, one H1, logical headings, labelled inputs/selects, semantic lists and meaningful link/button names. Season controls expose current selection and work without pointer gestures.
- Text contrast target 4.5:1 for ordinary text; never rely on color for verified/unknown/watched status. Use visible text and icons consistently. Decorative images have empty alt text; useful poster labels do not repeat adjacent titles unnecessarily.
- Aim for 44px comfortable touch controls, with no clipped targets or sticky panels covering keyboard focus. Support reduced motion, 200% text zoom and a 320px viewport without page-level horizontal scrolling.
- Test 320/390/768/1024/1440px widths, portrait/landscape, keyboard-only, Chromium/WebKit and at least a screen-reader smoke check. These are proposed acceptance cases, not completed test results.
- Loading/error/save updates use a restrained status region and do not repeatedly announce every episode on refetch. Spoiler controls are labelled with episode context. Native select is preferred on mobile.
- Suggested performance budgets for later measurement: no unbounded episode DOM, at most one selected season loaded initially, no blocking external metadata fetch in render, no duplicated fetch on navigation. Field Core Web Vitals and concrete bundle/API latency budgets must be measured against the future approved baseline; no new performance PASS is claimed here.

## SEO and crawler parity

Series detail emits accurate `TVSeries`, season `TVSeason` and sufficiently detailed episode `TVEpisode` JSON-LD with parent relationships, breadcrumbs and only sourced dates/ratings. These are semantic types, not a promise of Google rich-result eligibility. Private/admin/search/filter pages are noindex and omitted from sitemaps. Do not synthesize ratings or dates to satisfy a structured-data field.

Extend `app/api/v1/render.py`, sitemap handlers and Nginx public-route matching in a later scoped release. CSR and crawler HTML must use the same projection, visibility and canonical decisions. Existing frontend `Seo` marks query-string pages noindex; use clean canonical season paths for intended indexable views. Do not override this globally for series filters.

Add separately paginated series sitemaps only after publication/completeness checks. Do not create anime/web duplicate detail URLs; category landing pages can be indexed when they have useful curated content. Verify apex/www redirects, deep-link reloads, canonical URLs, unknown IDs, crawler user agents and content parity. Origin rendering changes must be coordinated with the API feature flag and compatible old frontends.

## Admin workflow

Import preview → identity/crosswalk review → source diff → bounded queued import → season/episode completeness check → classification/safety/rights review → publication. Availability and release claims have separate evidence acceptance, lock/unlock and correction workflows. Show disputed claims, missing dates, stale providers and source quota failures without offering a “confirm everything” shortcut. Admin changes include a reason and expected revision; job status is polled with backoff, not a new authenticated WebSocket implementation.

## Compatibility gate

Before implementation merge, snapshot existing movie discovery/search/details/calendar/rating flows, navigation, games launch/join links and auth screens. Reuse existing tests and add series-specific tests; run only relevant regressions for each change. Do not restart Chess recovery, modify game behavior, enable ads or remove release holds as a side effect of navigation changes.
