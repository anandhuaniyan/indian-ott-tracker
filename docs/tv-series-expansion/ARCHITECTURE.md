# TV Series, Web Series and Anime — architecture

Design date: 23 October 2026. Status: proposed architecture, ready for local implementation review. This task changes documentation only. No production connection, migration, ingestion job, deployment or container operation was performed. Journey remains on hold; Chess recovery remains paused. Authentication and all other release holds remain unchanged.

## Decision

Extend the existing `TVShow` aggregate and introduce seasons, episodes and sourced facts in a separate series domain. Reuse provider, person, language, genre and production-company identities where their identifiers are compatible. Preserve every movie table, ID, route, response and worker behavior. Do not introduce a universal replacement `titles` table or migrate movie records merely to add series.

TV series is the canonical serialized work. Web series is an evidenced distribution characteristic, not another copy of that work. A series can have broadcast and web distribution. Anime is a separately sourced classification with review state; animation, Japanese language or Japanese origin alone is not sufficient. An anime series uses the same season/episode hierarchy. The first anime catalogue covers series; existing animated/anime films stay in the movie domain and are never imported again as series. Anime films can later be linked through an explicitly designed cross-catalogue collection.

The first release is a read-only, India-first series catalogue backed by TMDB metadata, subject to licensed use. Country selection is explicit and never inferred solely from the visitor's language. Private watchlists/progress and automated wide ingestion follow only after the read-only model is stable.

## Existing-system audit

Audit scope is the local repository, not the live database. Existing migrations describe intended schema; actual installed revisions, row counts, data quality, execution plans and production headroom remain unverified. No environment files or credentials were read. No application modules were imported, because imports can initialize database/Redis clients or application startup behavior.

- **Schema and series foothold:** `app/models/tv_show.py` already defines `tv_shows`, unique non-null TMDB ID, names, dates, counts, artwork, language, status and provider-vote fields. `tv_show_genres`, `tv_show_languages` and `TVShowOtt` already exist, including in `alembic/versions/18ee4436bfb5_initial_schema.py`. Do not recreate them. No season, episode or viewing-progress model was found in the inspected model set.
- **Movies:** `app/models/movie.py`, `movie_metadata.py` and `app/repositories/movie_repository.py` form a richer movie-specific aggregate. Metadata includes people, images, credits, external IDs, release dates and ratings. Reuse value validation and shared identities, not movie foreign keys. Collection/franchise data is not a season hierarchy.
- **Public API:** `app/api/v1/public.py` implements home, discover, search, OTT, people, calendar and movie detail/community ratings. Search currently returns `movies` and `people`, with folding, alternative-title matching and trigram quality gates. Calendar uses movie release/OTT records. These contracts must remain stable.
- **Frontend:** `frontend/src/app/App.jsx` owns navigation and lazy routes. `pages/Public.jsx` contains movie/discovery/OTT/calendar/detail UI; `pages/Search.jsx` switches ordinary discovery and deep search. Reuse `components/ui.jsx`, `ReleaseInformation.jsx`, `LanguageTabs.jsx`, `Seo.jsx`, API helpers and existing CSS patterns through small adapters. Do not rename movie props in place or expand the large Public/Admin modules with the whole series domain.
- **Providers:** `OttPlatform` is a shared provider registry. Movies also use `OttAvailability.provider` strings and movie-specific evidence/decisions. `TVShowOtt` has a unique `(show, platform, region)` constraint that cannot express simultaneous rent/buy/subscription, season scope or history. Keep it as legacy data; do not make it a second competing authority.
- **Ratings:** `CommunityRating` is explicitly movie-owned, unique per user/movie, constrained to 1–10 in half steps. External movie ratings have source-specific records. Reuse rating validation/display but add series-owned storage; never label TMDB scores as IMDb scores or blend scales.
- **Watchlists:** no watchlist implementation was found by repository search in `app`, `frontend/src` and Alembic revisions. Plan a new private series watchlist/progress capability rather than claiming existing synchronization. Reuse existing user IDs and unchanged authentication dependencies later.
- **Administration:** `app/api/v1/admin.py` and `frontend/src/pages/Admin.jsx` provide movie requests, OTT evidence/verification, discovery, safety, audit and jobs. Reuse authorization, same-origin protections, audit conventions and components; add series modules. Do not route TV IDs into movie repair/research endpoints.
- **SEO:** `app/api/v1/render.py` provides crawler HTML, `app/main.py` and `app/seo/__init__.py` serve sitemaps, and the frontend `Seo` component emits canonical/metadata/JSON-LD and readiness signals. Nginx crawler eligibility currently needs explicit new-series routing. CSR alone is insufficient; browser/crawler facts must agree.
- **Ingestion:** `app/services/tmdb/client.py` already has credential-safe logging, retry/backoff and 429 handling. `app/workers/celery_app.py` is the operative Celery/beat configuration, with tasks in `app/workers/tasks.py`. Some similarly named legacy worker/service files are empty or thin runners; file names alone do not establish active ingestion. Current discovery, availability reconciliation, safety and image workflows are movie-specific.
- **Resource limits:** `app/database/connection.py` uses synchronous SQLAlchemy with `pool_pre_ping`; new synchronous calls must not be added to async request/event-loop paths. Reusing the TMDB client does not establish a global quota across processes. Add bounded series queues, combined quota accounting and separate cache keys before automation.

The initial migration already contains TV tables, but this audit does not establish whether they contain useful data. Preflight must inspect them on a disposable restore before choosing any reconciliation/backfill. Existing shared genre IDs need special care: upstream TV/movie genre namespaces must not be assumed interchangeable merely because the local genre table has one unique `tmdb_id`.

## Domain boundaries and flows

```mermaid
flowchart LR
  Sources[Licensed metadata and provider sources] --> Fetch[Bounded series ingestion]
  Fetch --> Facts[Provenance and observations]
  Facts --> Review[Reconciliation and admin review]
  Review --> Catalogue[Series, seasons and episodes]
  Catalogue --> Public[Public series APIs]
  Public --> Pages[Series and anime pages]
  Catalogue --> SEO[Crawler HTML and sitemaps]
  Users[Existing authenticated users] --> Private[Private watchlist, rating and progress APIs]
  Private --> State[Series-owned user state]
```

PostgreSQL owns catalogue, provenance and user state. Redis caches public projections and coordinates bounded work; it is not the durable source of watch progress or availability history. A source outage serves labelled, dated known metadata, not fabricated current availability. Personal responses are private/no-store and never enter public caches.

Providers produce observations; reconciliation chooses accepted assertions/current offers under explicit policies. Store observed time separately from claimed effective time. Unknown dates stay unknown. Distinguish broadcast air date, source publication time, first observed availability and confirmed streaming release. A series-level provider match does not establish all seasons or episodes are available.

## Source and rights decisions

Official material checked 23 October 2026. These are integration constraints, not legal approval:

1. **TMDB is the initial metadata candidate.** It exposes series, season and episode details, plus series and season provider endpoints. Use server-side access and bounded ingestion. [Series](https://developer.themoviedb.org/reference/tv-series-details), [season](https://developer.themoviedb.org/reference/tv-season-details), [episode](https://developer.themoviedb.org/reference/tv-episode-details).
2. **TMDB/JustWatch availability is a scoped observation.** Country/provider/offer data and supplied TMDB links are useful; full streaming deep links are not promised. JustWatch attribution is required. Season-specific results must retain season scope. Neither endpoint establishes a streaming release date by itself. [Series providers](https://developer.themoviedb.org/reference/tv-series-watch-providers), [season providers](https://developer.themoviedb.org/reference/tv-season-watch-providers).
3. **Commercial use needs confirmation.** TMDB's free developer use is non-commercial with attribution; its FAQ directs commercial projects to commercial licensing. Use its approved logo and required About/Credits notice, without implying endorsement. Confirm artwork display/caching/retention permissions and provider-logo terms; an API key is not proof of rights. [TMDB FAQ](https://developer.themoviedb.org/docs/faq).
4. **Official broadcaster/platform announcements** can support dated release claims with direct provenance and explicit country/season/episode scope. Do not scrape protected pages, invent deep links, circumvent access controls or republish copyrighted descriptions wholesale. A separately licensed direct provider feed can be added later. Legal review must approve any fetch/caching rights.
5. **Anime-specific source is optional.** AniList's indexed official terms describe restrictions on competing list/tracker services, bulk collection/storage and commercial use. Direct retrieval returned HTTP 403 during this audit; full current terms and written permission for this use remain unverified. No AniList importer or account synchronization is proposed for MVP. [Official terms](https://docs.anilist.co/guide/terms-of-use). Use reviewed classification plus TMDB until a permitted source and reliable crosswalk are approved.
6. **IMDb datasets are not a commercial default.** They include episode-parent information, but public datasets are offered for personal/non-commercial use under their terms. A commercial licence or separately authorized service is required for monetized use; existing movie access does not prove expanded series permissions. [IMDb dataset terms](https://data.imdb.com/non-commercial-datasets/).

No source was called with project credentials, and no provider data was imported. Do not infer that dubbed availability is known from original language, that missing availability means unavailable worldwide, or that an airing schedule proves local streaming.

## Compatibility and release boundaries

All proposed features have server flags defaulting OFF; frontend visibility flags are supplementary, not authorization controls. No new scheduler entries run until separately enabled. New `/series` and `/anime` routes avoid changing `/movies`, `/discover`, `/search`, `/ott` or `/calendar` defaults. Add combined discovery/calendar only through opt-in versioned contracts.

Share utility code only when movie snapshot/contract tests show no behavior change. Defer any change to shared Person, Genre, Language or OttPlatform rows to a reviewed idempotent mapping step; dry-run must report those writes. Do not expand existing movie automation to series by removing its media-type filters.

Production remains held. Read-only catalogue work can be qualified locally while authentication recovery remains unresolved; user-state features cannot be released by bypassing that hold. No ads are added to new pages. This design neither updates the advertising candidate nor selects a Chess image. A later release must reconcile the then-approved frontend baseline and qualify independent rollback.

## Related designs

- [Database design](DATABASE-DESIGN.md): normalized entities, integrity, history and migration boundaries.
- [API design](API-DESIGN.md): additive public/private/admin contracts and caching.
- [Frontend design](FRONTEND-DESIGN.md): routes, interaction, mobile and accessibility.
- [Implementation roadmap](IMPLEMENTATION-ROADMAP.md): dependencies, acceptance gates and rollback.
