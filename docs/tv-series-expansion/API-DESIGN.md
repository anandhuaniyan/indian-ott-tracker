# Series API design

Proposed contracts, 23 October 2026. No endpoints are implemented or enabled by this task. Extend the existing FastAPI application with `app/api/v1/series_public.py`, `series_account.py` and `series_admin.py`, backed by separate schemas/repositories/services. Names are proposed implementation locations, not claims that files exist.

## Compatibility rules

Keep `/api/v1/movies/*`, `/home`, `/discover`, `/search`, `/ott/*` and `/calendar/{period}` unchanged by default. Existing search returns movie/people groups; do not silently mix series into its `movies.items`. A TV TMDB ID is never accepted by a movie-ID route. New public identifiers are internal `tv_shows.id`; external lookup/import endpoints explicitly name the source and media namespace.

Use typed Pydantic request/response models with bounded filters, validated country/timezone/locale, ISO dates, explicit unknown values and stable deterministic pagination. A `kind` discriminator appears on mixed results. Error messages must not disclose database/provider credentials or raw upstream payloads. Public reads query local data/cache; they do not synchronously import an entire series or call several external APIs per visitor.

## Public catalogue

All paths below are proposed under `/api/v1`:

- `GET /series`: filters `q`, `country=IN`, `language`, `genre`, `provider`, `distribution`, `classification`, `status`, `sort`, `cursor`, `limit`. Limit defaults 24, maximum 50. Distribution and classification are independent. Sorts are allowlisted, with stable ID tie-breaker; opaque versioned keyset cursors bind the filter/sort. Empty query lists catalogue; bounded nonempty `q` searches series. No arbitrary SQL sort or client-selected source URL.
- `GET /series/{series_id}`: bounded summary/detail including localized/original titles, country/language facets, verified classifications, upstream status, air-date precision, artwork, credited cast/crew preview, season summaries, source-labelled ratings, safety/availability summary and updated/checked times. Do not include every episode, all images or full history. Season summaries paginate when large.
- `GET /series/{series_id}/seasons`: canonical ordering and season 0 specials, completeness state and episode counts (reported versus locally stored). Limit 50 with cursor.
- `GET /series/{series_id}/seasons/{season_number}`: season summary plus first episode page; nested ownership is checked. Season number is nonnegative; numbers are not database PKs.
- `GET /series/{series_id}/seasons/{season_number}/episodes`: bounded episode list ordered by number/ID, spoiler-safe summaries omitted unless requested. Episode `id` is durable internal PK; display numbering can be corrected under audit.
- `GET /series/{series_id}/seasons/{season_number}/episodes/{episode_number}`: one episode, guest credits, date provenance, optional episode-scoped offers. Hierarchy mismatch returns 404. Include an internal episode ID for later progress writes.
- `GET /series/{series_id}/availability?country=IN&season_number=1`: series scope by default; explicit season/episode scoping supported only when validated. Return offer type, provider, territory, observed/check time, state, confidence dimensions, source attribution/link and coverage. Unknown scope is displayed explicitly. No inferred exact streaming date or direct provider deep link.
- `GET /series/{series_id}/availability/history`: public accepted history only, bounded by time range/cursor. Raw fetched bodies, private admin notes and credentials never leave the service. May be deferred from MVP while admin history is available.
- `GET /anime`: a filtered series-catalogue projection of confirmed anime classifications, not a new title store. Reuses series card/detail URLs. Candidate classifications remain admin-only; animation is a separate filter. This first endpoint does not contain films.

Example contract (synthetic, not an assertion about a real title):

```json
{
  "id": 42,
  "kind": "series",
  "name": "Example Series",
  "canonical_path": "/series/42",
  "classification": {"anime": "UNKNOWN", "distribution": []},
  "air_date": {"value": null, "precision": "UNKNOWN"},
  "availability": {
    "country": "IN",
    "coverage": "SERIES_ONLY",
    "offers": [],
    "state": "UNKNOWN",
    "checked_at": null
  }
}
```

The JSON is a schema illustration, not seed data. Do not turn empty/unknown offers into “not available in India” without evidence.

## Search and release calendar

Phase B uses `/series?q=...` and `/anime?q=...` independently. Phase E adds opt-in `GET /catalogue/search?types=movie,series,person&q=...` returning separately paginated typed groups, with no old endpoint response changes. Global heterogeneous ranking is deferred; first show tabs/groups so different popularity metrics do not produce misleading cross-type order.

Apply current folding/trigram principles to canonical and alias titles; exact canonical matches outrank weak fuzzy results. Test Indian scripts, romanization, punctuation and remakes. Keep source namespace and type in dedup/cache keys. Search count/page semantics stay stable within each group. Provider-network deep search remains movie-only unless separately scoped and qualified; do not launch series imports from search keystrokes.

Add `GET /series/calendar?from=YYYY-MM-DD&to=YYYY-MM-DD&country=IN&timezone=Asia/Kolkata&event_type=episode_air` with maximum 31-day range and paginated results. Event types include series/season premiere, episode air and streaming release. Only accepted complete dates appear in day buckets; unknown/partial dates are a distinct optional list. TIME events are converted to the requested IANA timezone; date-only events retain source-local dates and are marked time-unknown. Country filters on streaming events do not suppress correctly labelled global/original broadcast dates or falsely localize them.

Future `GET /catalogue/calendar` can aggregate typed movie/series events after existing movie calendar equivalence tests. Do not duplicate the same episode event as both series and season releases. Event IDs and correction versions support cache invalidation; cancelled/postponed states remain explicit. No notification automation is implied.

## Watchlists, progress and community ratings

These are later phases requiring existing authentication safety holds to be resolved before release. Reuse current validated identity, authorization, rate limits and same-origin/CSRF protections; do not implement a new login/session system or change WebSocket authentication.

- `GET /me/series/watchlist`: private cursor-paginated state with catalogue summaries. Never accept a `user_id` query to select another person's list.
- `PUT /me/series/{id}/watchlist`: idempotent set of allowed status, requiring current revision/`If-Match` for updates. `DELETE` removes list membership only, preserving progress/ratings. A separate explicit clear action is needed to erase viewing history.
- `GET /me/series/{id}/progress`: watched counts by season plus bounded episode state; include known/published totals and completeness, not speculative completion percentage.
- `PUT /me/series/episodes/{episode_id}/progress`: explicit watched/unwatched, optional later position; verify visible catalogue ownership and revision. Marking watched is a user action, not inferred playback.
- `POST /me/series/{id}/progress/batch`: bounded maximum 100 episode IDs, idempotency key and expected revision, atomic validation/write. Require UI confirmation; no unbounded “all episodes” expression evaluated against a moving catalogue. A retry returns the same result.
- `GET /series/{id}/community-rating`: public aggregate only.
- `GET /me/series/{id}/rating`, `PUT /me/series/{id}/rating`, `DELETE /me/series/{id}/rating`: one rating per user/show, 1–10 at half steps, same validation as movie community ratings. External scores remain separate.

Return 401 for invalid/expired sessions, 403 for insufficient role/required account eligibility, 404 for absent/nonpublic hierarchy, 409 for idempotency conflict, 412 for stale revisions, 422 for invalid input, 429 for throttling. If the authoritative auth dependency cannot validate a session, preserve its current fail-closed 503/denial behavior; do not fall back to cached identity. Disabled feature routes return a documented 404, not partial data. Do not use the current public `get()` helper's shared memory cache for personal responses. Private/account/admin responses use `Cache-Control: no-store, private` and credentialed helpers.

## Administration and ingestion

Proposed `/admin/series` routes require the existing server-side administrator check; a hidden navigation item is not access control:

- `GET /admin/series`, `GET /admin/series/{id}` for unpublished data, completeness, provenance and issues.
- `POST /admin/series/import-preview` accepts a bounded TMDB TV ID and returns a dry-run diff/identity match; never arbitrary fetch URLs. Explicit `POST /admin/series/imports` creates a queued job with idempotency key. Preview is not approval to schedule broad ingestion.
- `PATCH /admin/series/{id}` updates allowlisted editorial fields with revision/reason; no mass assignment or accidental movie writes.
- Nested classification, event and availability decision endpoints accept evidence IDs, reason and expected revision. Manual locks survive later source refresh and have explicit unlock workflow.
- `POST /admin/series/{id}/refresh`, `GET /admin/series/jobs/{job_id}` support bounded work, sanitized status and cancellation at safe checkpoints. Long jobs return 202 and a job ID, not a blocking HTTP request.
- `PATCH /admin/series/{id}/visibility` publishes/hides after completeness, provenance and safety checks. Hard deletion is not a default admin operation.

Rate-limit reads/writes/imports independently under a shared provider/global budget, with finite request/job timeouts. External failures return sanitized status on job records, not a torrent of browser retries. Reuse audit conventions but keep series audit records distinct from movie-only FKs.

## Caching, queries and contract qualification

Public Redis/in-process keys include `series:v1`, entity ID, locale, country, scope, filter and policy/schema version. Include negative-cache TTLs, finite staleness and explicit invalidation on edits; never cache transient 503 as availability absence. Avoid N+1 credit/provider queries with bounded select-in loading. Pagination is required for episodes/history even if a source reports a small count.

Contract tests must cover default movie responses unchanged, namespace collisions, hierarchy mismatch, partial dates, country isolation, unknown provider scope, unavailable sources, denied safety state, malformed cursors, optimistic conflicts, ownership/CSRF, cache isolation, SQL statement bounds and feature flags OFF. Use an isolated PostgreSQL fixture for constraints/query plans; SQLite alone is insufficient. No existing API or backend tests were run in this documentation task.
