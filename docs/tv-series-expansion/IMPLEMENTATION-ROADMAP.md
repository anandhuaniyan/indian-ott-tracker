# Series implementation roadmap

23 October 2026. Architecture and planning are complete for review; application implementation has not started. Development should proceed in small isolated changes. This roadmap is not production authorization and does not remove existing holds.

## Sequencing and dependencies

Recommended vertical slices: A → B → C → D → E. G can follow B/C once classification rules are reviewed; H's minimum import/review controls are needed alongside A–D, before broad automation. F follows stable hierarchy and existing authentication/security qualification. I follows source licensing, D and H. J applies throughout and culminates in a separately approved release. No calendar dates or production window are invented.

### A — Database and API foundation

Implement explicit additive revisions and series-only repository/schema/public API modules from [DATABASE-DESIGN.md](DATABASE-DESIGN.md) and [API-DESIGN.md](API-DESIGN.md). Start with the existing TV tables, hierarchy, constrained subjects, source assertions, policy visibility and external identities. Server/frontend flags default OFF. Add a small synthetic fixture set in a disposable database; no project credentials or live production copies are needed for initial unit work.

Dependencies: inspect the actual Alembic graph and TV data on an authorized restored backup; identify the approved API branch without incorporating pending auth/game changes. Freeze movie OpenAPI/response fixtures. Confirm external-source permissions before real import.

Exit: fresh and populated-restored migration tests pass; no unrelated schema/rows change; flags OFF preserve old routes; type/FK/uniqueness constraints and hierarchy ownership pass PostgreSQL tests. No movie-to-series migration, global metadata rewrite or auth schema change.

### B — Series catalogue and discovery

Implement bounded series list/detail, aliases/localizations, source-labelled artwork/ratings and lazy frontend catalogue/detail routes. First source is TMDB TV through the existing transport with a separate namespaced adapter; fetch only approved small batches. Add provider genre namespace mappings rather than overwriting existing movie genre IDs.

Exit: exact/fuzzy multilingual search behaves correctly on fixture aliases/remakes; stable pagination and no N+1 queries; current movie catalogue/search contracts unchanged. Draft/restricted works never leak through public detail/search. Mobile and keyboard catalogue behavior pass. No external import is triggered by public reads.

### C — Seasons and episodes

Add canonical seasons (including specials), episode identity, paginated lists, deep links, credits, stills and date precision. Preserve counts/completeness and review numbering corrections. Add scope-aware metadata caching and cancellation on navigation.

Exit: repeated import is idempotent; partial seasons, season 0, duplicate/missing numbering, episode renumbering and source removal do not silently delete progress or create duplicate works. Date-only/unknown/partial dates remain truthful. Large-series fixtures demonstrate bounded response sizes and DOM.

### D — Country-specific OTT availability

Add series/season/episode observations, accepted offers and decision history using shared provider identities. Use scoped TMDB provider results where licensed; direct episode-specific/streaming-release claims require separately sourced evidence. Import any old TV offer rows only after an explicit dry-run as legacy unverified claims. Keep movie availability/research jobs unchanged.

Exit: country/offer/scope uniqueness; source outage/partial payload cannot remove offers; no series-to-episode availability inference; attribution and links are correct. Manual locks survive scheduled updates. Retractions/date changes preserve history and invalidate caches. Offer history is observed history, not invented licensing windows.

### E — Search and calendar

Add versioned opt-in mixed catalogue search and series calendar. Keep existing movie endpoints/defaults unchanged. Add accepted date/event projections, timezone-safe display, postponed/cancelled events and unknown-date lists. Add crawler parity and series sitemap support in the same release boundary as new public pages.

Exit: exact-day calendar excludes partial dates; region/timezone and midnight/DST boundaries pass; weekly and batch releases work without fabricated schedules. Typed results never route TV IDs to movie details. Existing calendar fixtures remain identical. Canonical/deep-link/browser/bot/not-found tests pass.

### F — Watchlists, ratings and viewing progress

Add series-owned user state, show-level community ratings and explicit episode-watched toggles. Reuse existing user identity/session validation and same-origin protections without modifying authentication. Position/resume tracking, external account sync and personalized recommendation engines are deferred.

Dependencies: stable episode identity, private-cache design, retention/erasure review and resolution of existing authentication release holds before production. Isolated tests can use the approved authentication fixture; do not weaken security to unblock them.

Exit: cross-user denial, expired/invalid sessions, auth outage fail-closed, CSRF/origin denial, idempotency and concurrent-tab revision conflicts pass. Private responses are no-store; no user data enters shared caches. Undo/bulk watched behavior and account erasure hooks are reviewed. Existing movie ratings/auth flows remain unchanged.

### G — Anime discovery

Add evidence-backed classifications and a curated anime-series projection over the same series entities. Review animation versus anime, country/language assumptions, web distribution, split cours, alternate season orders, remakes and source crosswalk ambiguity. TMDB/manual reviewed facts are sufficient for the first slice; AniList or another specialist source is a separate optional connector with explicit terms/permission review.

Exit: animated Japanese-language candidates are not automatically confirmed; non-anime animation remains distinct; anime series are not duplicated as film records. Unsupported classifications remain unpublished/unknown. Any specialist importer has approved commercial/storage/redistribution scope before it runs.

### H — Administrative management

Develop lightweight import-preview/publication controls early, then series catalogue editing, evidence acceptance, classification review, source conflicts, refresh jobs, audit and health views. Reuse existing admin dependencies/components without changing login/session implementation. Add role enforcement on every backend route, not just navigation.

Exit: dry-run produces an exact write manifest; accepted corrections require reason/version; unauthorized requests fail; imports are finite/idempotent, safe to cancel/resume, and cannot call movie repair operations. Draft preview stays private/no-store. No arbitrary URL fetch creates SSRF exposure.

### I — Automated ingestion

Add disabled-by-default namespaced tasks such as `series.discovery`, `series.metadata`, `series.episodes`, `series.providers` and `series.reconcile`. Use a separate series queue with bounded concurrency and worker DB connection budget. Retain existing movie beat schedule and provider retry/security behavior. Combine quota accounting for all consumers of a licensed source; per-process sleeps alone are not a global limit.

Pipeline: fetch approved source → validate/identify → immutable allowed evidence → diff/decision → transactional bounded upsert → cache invalidation → job checkpoint. Use source/operation/external-ID/locale/scope keys; retry only idempotent chunks with jitter/Retry-After. Never hold a DB transaction during provider network waits. One failed season does not restart a whole catalogue import. Pause on quota/security failures; no rotating identities or bypassing rate limits.

Prioritize known upcoming episodes and stale active offers; refresh completed shows less often. All cadence/TTL values are proposed and require measurement/contract review. Maintain source freshness and quality dashboards, ingestion lag, 429/5xx counts, decision conflicts, queue depth and DB usage. Do not reclassify all existing movies, move media or send release notifications as an ingestion side effect.

Exit: replay duplicates/out-of-order/missing payloads safely; provider outages do not publish guesses; manual locks remain; combined movie/series source quotas and DB pools have measured headroom. Scheduler removal/drain and task-version compatibility work on rollback. No automatic production jobs are enabled by merging code.

### J — Testing, release and rollback

Use isolated PostgreSQL/Redis fixtures with synthetic credentials and no production networks or volumes. Later restored-backup tests must follow approved data handling, isolate notifications/webhooks/OAuth callbacks and prevent Celery beat from running existing schedules. Do not use generic Compose commands that can attach production DB/media paths. Verify test resource ownership, unique project name/network/ports, no real email/payment/provider writes, and cleanup in finally paths.

Test layers:

1. Schema/contract unit tests for identity, dates, scopes, classification, ownership and response compatibility.
2. PostgreSQL constraints/concurrency/migration tests, including repeated imports, optimistic writes, fresh/restored schema and empty downgrade. Verify movie/user/game/donation/security row and schema fingerprints remain unchanged in the restored fixture, excluding explicitly approved shared catalogue inserts.
3. Fixture-based source adapters for 429, timeout, malformed/truncated data, absent versus unknown, URL validation, provenance and attribution; no live provider calls in routine CI.
4. Frontend tests for navigation, seasons, spoilers, progress, country filters, unknown dates, errors and back/forward; responsive/accessibility cases from [FRONTEND-DESIGN.md](FRONTEND-DESIGN.md).
5. Relevant existing movie search/detail/OTT/calendar/rating, admin, SEO and navigation tests. Smoke-test game launch/join and current Chess compatibility when shell/API packaging changes; do not modify or recover Chess.
6. Representative series load/query plans: long-running daily show, hundreds of episodes, many aliases, multiple countries/offers, simultaneous progress edits and bounded ingestion. Establish p50/p95/p99, error rates, DB pool use, queue delay and browser memory against agreed workload before claiming capacity. Prior authentication capacity results do not establish series capacity.

Release gates: licensing/attribution, data quality/safety, current approved frontend/API baseline, explicit migration diff, restored-backup evidence, safe additive schema, measured resources, no overlapping operations, protected service fingerprints, actual owner/window and separate production authorization. Existing auth, Journey, Games/Chess, Instagram and OTT correction holds remain independently binding. Do not select a mutable image or incorporate local unrelated patches into a series release.

Future deployment order, **proposal only**: verified fresh backup/recovery readiness → approved additive schema → compatible API with series OFF → compatible worker build with schedules OFF → frontend with navigation OFF → read-only smoke checks → separately authorized gradual catalogue exposure → separately authorized ingestion → later private state features. API and frontend feature flags must tolerate old clients/images and schema present with feature OFF. The exact commands/images cannot be prepared responsibly until the implementation and release baseline exist.

Rollback: stop new series schedule admission, let bounded jobs reach safe checkpoints, disable series features, pin the qualified preceding application/worker/frontend images and preserve required old/new static assets. Keep additive series schema and records; do not restore a whole database to roll back a feature. Preserve current movie ingestion, accounts, auth revocations and media. Drain only series work, never interrupt active games or unrelated jobs. Catalogue tombstones and progress remain available for later repair. Dropping populated new tables is a separately approved destructive operation, not standard rollback.

## Required decisions and risks

- Confirm commercial metadata/artwork/provider permissions and required attribution before live sourcing/publication. No provider account approval is assumed.
- Confirm that MVP is India-first, read-only series catalogue, with anime series only and web distribution as a facet. These are documented implementation defaults, not blockers for the completed design.
- Inspect installed revision heads and existing TV/provider/genre data on a safe restore. Models alone cannot prove production data readiness.
- Shared registry mutations, legacy TV offers, changing episode identity, partial dates, provider scope and large catalogues require specific migration/fixture review.
- Existing authentication recovery qualification gates any private-state release; no auth code is changed by this project plan.
- Decide progress data retention/erasure and account UI wording before F. No external OAuth/account synchronization is planned.
- Reconcile the current approved frontend baseline at release time. Neither Journey deployment nor Chess recovery is a dependency silently resumed by this roadmap.

## Deliverables and next development step

The five design documents cover architecture/source policy, logical schema, API contracts, frontend interactions and staged delivery. This documentation task performed local static inspection and official documentation review only. No application tests/builds or migrations were needed or run, and no implementation PASS/capacity/deployment claim is made.

Next local implementation slice: A's schema inventory/fixture/contract work plus the minimal read-only B catalogue, behind OFF flags, after design review. Production authorization is not requested at this stage. All existing movie data and production holds are preserved.
