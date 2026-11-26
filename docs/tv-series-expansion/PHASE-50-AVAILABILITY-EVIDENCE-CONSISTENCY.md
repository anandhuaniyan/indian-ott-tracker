# Phase 50 — TV availability evidence consistency

28 October 2026, Asia/Singapore. **COMPLETE for the authorized local consistency scope. Availability consistency PASS. Deployment NO-GO.** The unrelated protected migration-graph failure and PostgreSQL skips remain; completion is not database readiness or release approval. Native Narrator acceptance remains BLOCKED.

## Baseline and reproduced inconsistencies

Reviewed the Phase 49 report, its P1-01 register/evidence and characterization tests, Phase 43 status semantics, Phase 44–46 expiry deferral, and Phase 48 frontend/browser harness and focus correction. Inspected the actual TV public endpoints, repository, offer/observation/decision/event models, schemas, frontend components/requests and relevant synthetic fixtures. The Phase 49 evidence is historical baseline, not relabeled as a new Phase 50 pre-change execution.

The two audit observations were precise: (1) an accepted offer with explicit effective_end in the past qualified as Expired in status discovery, but title detail exposed PRESENT and provider-only discovery included it; (2) a rejected decision qualified as Unknown in discovery but title detail exposed PRESENT. Existing code had three different interpretations: strict status predicates, provider-only raw PRESENT lookup, and raw detail serialization. Detail did not expose the end/decision context needed for a truthful current label.

Phase 50 changes the read projections only. No observation/offer/event is rewritten or deleted; no source is fetched. The ingestion policy, model tables, history endpoints, migrations, movie expiry gate and protected workstreams remain unchanged.

## Availability consumer map

- **TV discovery and TV title search:** Catalogue calls `/api/v1/series` with q, language, country, provider and optional availability_status. Search is the same repository query, not a separate availability store. A q-only unfiltered search finds public titles regardless of whether streaming evidence exists; it must not imply current availability. The existing global movie search is untouched.
- **Provider filtering:** Previously used raw SeriesOffer.state=PRESENT. It now uses the shared canonical subject status and includes only Available Now when no explicit status filter is supplied. Explicit provider+Expired/Upcoming/Unknown queries select that requested status, rather than also imposing Available Now.
- **Country/status filtering:** All current-offer and upcoming-event predicates are restricted to the requested subject, country and optional provider. No offer is inherited from another country, season or episode. The shared helper powers both filtering and detail; the same predicate runs before pagination.
- **Series title detail, episode detail and season/episode availability endpoint:** Previously serialized raw offer state. They now use the shared SQL projection, keep coverage scope and legacy state vocabulary, and add explicit canonical status. A series-level offer never confirms a season/episode offer.
- **Provider-specific detail:** `/series/{id}/availability` adds an optional validated provider slug, including season/episode scope. Without it, detail deliberately summarizes all providers for that exact subject/country. A selected provider can be known while the all-provider scope is Unknown because another provider has conflicting evidence; those are different scopes, not country leakage.
- **Calendar:** `/series/calendar` uses current confirmed/occurred release events, public subject visibility, exact date/time precision, selected country/type/provider/language and SQL date pagination. A schedule entry does not assert observed availability. Future confirmed streaming events may support Upcoming, but broadcast dates never support current streaming. Historical streaming events remain calendar history after an offer ends. No calendar predicate needed changing: the defect was treating raw offers as current, not the schedule contract.
- **Frontend:** AvailabilityPanel presents canonical labels and gates supplied-listing links. It does not infer streaming from release age or a check date. The separate legacy `tv_show_ott_availability` model is not a source for these new TV projections and was not migrated or rewritten.

## Canonical evidence rules

The shared implementation is `app/services/series_projection.py`; movie projection logic is not part of it.

A trusted offer requires an active provider; a linked ACCEPT decision; complete observation; exact matching subject/provider/country/offer type/state; observation and checked timestamps no later than the evaluation instant; and an unexpired manual override when one exists. Outer joins plus CASE ensure missing/null linked evidence cannot become trusted through SQL three-valued logic. Raw history alone is never current proof.

1. **Available Now (`available_now`):** trusted PRESENT offer whose explicit start has begun (or is unknown) and whose explicit end has not passed (or is unknown). A missing start/end does not invent a date: the accepted complete observed offer provides presence evidence.
2. **Upcoming (`coming_soon`, existing API value):** a trusted PRESENT offer with an explicit future effective_start, or a current CONFIRMED STREAMING_RELEASE event for the exact subject/country/active provider with a future TIME instant or an exact future DAY. Future DAY comparison retains the existing UTC evaluation-day semantics and supplies no guessed hour/timezone. Unknown/month-only/cancelled/superseded schedules cannot establish Upcoming.
3. **Expired (`expired`, TV only):** trusted PRESENT offer with an explicit effective_end at or before the evaluation instant. The end is exclusive: equality is expired. An ABSENT observation, old release date, missing record, failed fetch or cancelled event is not an expiry timestamp.
4. **Unknown (`unknown`):** no applicable proof, invalid/incomplete/future evidence, rejected decision, mismatched observation scope, expired override, or explicit unknown/conflict. Valid ABSENT can retain the legacy per-offer Recorded absent presentation but aggregate status is Unknown, not Expired.
5. **Aggregation:** within the requested active-provider scope, any untrusted/unknown current offer makes the aggregate Unknown. Otherwise Available Now takes precedence, then Upcoming, then explicitly Expired; otherwise Unknown. Multiple valid offer types do not create duplicate titles. Only the observation selected by the current offer decision participates; duplicate/unselected history is not extra proof. Inactive providers never prove availability.
6. **Uncertainty and scope:** no title release/broadcast date is converted into a streaming date. Provider catalogue presence is not territorial evidence. No series/season/episode inheritance or country/provider fallback is performed. A broader aggregate may conservatively suppress an otherwise valid provider's link; the provider-specific endpoint supports the narrower scope explicitly.

These rules establish consistency of recorded evidence, not independent confirmation that a real provider is currently playable. Source rights, provenance acceptance and freshness operations remain separate release blockers.

## Corrections and API compatibility

- `app/services/series_projection.py` (new): shared per-offer and exact-subject SQL CASE/EXISTS predicates. Discovery delegates to these predicates; details evaluate the same logic, including aggregate conflict handling.
- `app/services/discovery_availability.py`: TV status delegates to the shared helper. The movie_status body was not edited; movie Expired remains unsupported.
- `app/repositories/series_repository.py`: provider-only discovery now requires canonical Available Now before keyset pagination. Details expose `availability_status` on aggregate/offers and preserve raw state separately as `recorded_state`; unsafe current state becomes legacy UNKNOWN and watch_url is suppressed. Accepted absent rows retain ABSENT. Detail aggregation examines the full scoped set before the existing 50-row offer display cap, so truncation cannot make an unseen conflict falsely Available Now.
- `app/schemas/series.py`: additive canonical status field on Availability; existing country, coverage, state, checked_at and offers keys remain. This is an API schema change, **not a database migration**.
- `app/api/v1/series_public.py`: additive, bounded slug-validated provider argument on the scoped availability endpoint; existing calls remain valid.
- `frontend/src/features/tv/components.jsx`: current canonical label and truthful per-offer labels; only an available_now offer in an available_now aggregate can expose a supplied listing link. The existing safe URL check remains. Old payloads without the new fields retain legacy rendering compatibility; such payloads do not receive a new canonical evidence guarantee. Canonical Unknown with raw legacy PRESENT cannot create a link or Recorded present label.

Provider/status cursor scopes now bind `tv-evidence-v2` plus UTC evaluation day and instant. Old filtered cursors fail closed with 422 rather than continuing under changed evidence semantics; start from the first page/clear filters. Time-sensitive provider-only pages now freeze their evaluation instant too. Unfiltered legacy cursor binding remains unchanged and its existing regression passes. Country/provider/language/status changes reject a prior cursor. This is an evaluation-time boundary, **not** a PostgreSQL MVCC snapshot or authenticated cursor; concurrent data-mutation qualification remains open.

No unrelated navigation, calendar layout, movie route, ingestion writer, model or shared configuration was redesigned.

## Synthetic fixtures and before/after comparisons

Fixtures use in-memory SQLite with foreign-key enforcement, existing Phase 43 public shows/providers and complete/rejected/expired/foreign cases. All titles, subjects, provider identities and timestamps are invented locally. No live catalogue was consulted.

- **Explicitly expired:** Phase 49 baseline: Expired discovery, detail PRESENT, provider-only inclusion. After: Expired discovery, detail availability_status=expired with legacy state UNKNOWN and no current listing link, excluded from provider-only Available Now. `backend-evidence/availability-divergence.json` records the corrected state; `availability-cases.json` records the canonical field.
- **Rejected:** baseline Unknown discovery but detail PRESENT. After: Unknown across discovery/search/detail, legacy detail UNKNOWN and no current link. `rejected-offer-divergence.json` records the correction.
- **Current complete accepted:** Available Now across matching discovery/search/scoped detail; country/provider-specific matching remains required.
- **Upcoming event/future offer window:** Upcoming detail/status discovery; not included by a current provider-only filter. A calendar entry remains the schedule and does not fabricate a current offer/provider link.
- **Unknown/missing/past date:** Unknown, including no observed offer or incomplete release precision; no invented provider/date/expiry.
- **Foreign offer:** a Singapore offer stays available only in SG; IN detail has no foreign offers, and IN provider-filtered search excludes it. Other-country/provider conflicts do not taint the narrower IN/provider scope.
- **Duplicates/conflicts:** physical duplicate offer scope is rejected by the existing DB uniqueness constraint; duplicate observation history does not change an expired result. Conflicting/incomplete different offer types result in Unknown, never arbitrary first-row selection.
- **Hierarchy:** expired episode/season offers stay within that subject; no inherited series/current or other-country state.

The **32 new backend cases** cover corrected audit findings, all four statuses, search/filter combinations, future observation/check timestamps, expired overrides, inactive providers, wrong subject/provider/country/type/state, absence, missing evidence, exact end boundary, future start, duplicate records, conflicting offer types, hierarchy isolation, calendar schedule semantics, stable traversal and filter/version/snapshot cursor rejection. Seven new frontend cases cover labels, link suppression, legacy compatibility and Upcoming without inventing a provider. Five added browser cases per engine replay actual emitted backend responses for Available Now/Upcoming/Expired/Unknown/foreign isolation, using separately frozen and hash-bound JSON.

Browser contract replay is not a live backend/database integration. Backend outputs are first asserted through real isolated API calls, then rendered by the real locally built frontend under Playwright interception. The existing 14 automated accessibility/navigation scenarios remain in the same run.

## Fresh verification and failure classification

Final results only; repeated/intermediate runs are not added to these counts:

- **Frontend:** 201 passed, 0 failed, 17 suites (`frontend-final.json`/log): all prior 194 plus seven Phase 50 cases. Existing movie and Phase 40–48 frontend coverage remains.
- **Backend contracts plus Phase 50:** 228 passed, 0 failed, 0 skipped (`backend.xml`/log): retained 196 plus 32 new cases.
- **Broader backend audit:** 68 passed, **1 failed**, 9 skipped (`backend-audit.xml`/log). The failure is the pre-existing protected `20241027_add_pinterest_columns.py:1` SyntaxError during full Alembic graph load, P1-05. It was not repaired, excluded or counted as a pass. All nine skips require a qualified PostgreSQL target; SQLite is not a substitute.
- **Browser:** 38 passed, 0 failed (19 per engine; Chromium via installed headless Chrome and existing WebKit), `playwright-accessibility/results.json`. Retained 14 scenarios × 2 = 28, plus five canonical detail cases × 2 = 10. Per-case screenshots/semantic snapshots, movie focus checkpoints and per-engine traces are retained. Final run timestamp: 2026-10-28T12:04:20.839Z. No new guarded Edge session or Computer Use was used.
- **Combined selected final ledger:** **535 passed, 1 failed, 9 skipped** = frontend 201 + backend 228 + broader backend 68 passing + browser 38. New availability-specific checks (32+7+10) are subsets of these totals, not extra passes. The known graph failure is unrelated to availability; all selected availability correctness checks pass.
- Python AST syntax validation of changed/new scoped Python sources and isolated frontend build passed. Existing React Router directive and Starlette/httpx deprecation warnings remain. No production migration or real PostgreSQL schema/lock/rollback test ran. Native speech: untested/BLOCKED; no DOM/ARIA observation is represented as Narrator output.

Two initial failure classes were investigated and retained: an early new wrong-provider fixture assigned a nonexistent FK before flushing a real synthetic provider (fixed fixture setup; FK enforcement was kept on); and the older history test used observation times now+1/+2/+3 seconds, expecting ABSENT before the evidence existed. Its starting synthetic timestamp now precedes execution by one minute; original assertions remain unchanged, with separate future-evidence rejection cases retained. Final history test passes. Initial logs/XML are preserved; no failure was hidden by loosening evidence predicates.

Backend wrappers sanitize environment, use an empty working directory and deny application network sockets except stdlib-owned Windows self-pipe creation. SQLite schema operations occur only in synthetic memory. Browser contexts use a private loopback fixture server, restrictive CSP, blocked external HTTP/WebSockets/service workers and no inherited production credentials. Off-origin and WebSocket probes pass in both engines. Owned headless browsers/server close at completion; the separate visible Edge session is not reused or modified.

## Files and protection

Modified existing files are exactly the six listed in `protection.json`: the TV public router, repository, series API schema, TV discovery delegate, AvailabilityPanel, and the single history-test fixture timeline in `tests/test_series_phase2.py`. Added application/test files: `app/services/series_projection.py`, `tests/test_series_phase50.py`, `frontend/src/features/tv/Phase50.test.jsx`.

Added local artifacts: this report and `ops/tv-series-phase50/` with copied isolated runners/build configuration, compiled synthetic candidate, fixtures, manifests, baseline/protection, logs/XML/JSON, screenshots/traces and the versioned release register. No historical report, old manifest or Phase 49 register was overwritten.

Baseline verification: **8698 existing paths checked; six authorized changes; zero unexpected changes; zero missing paths**. Movie API/models/UI, database models/migrations, Pinterest, shared Celery, authentication/recovery and production Docker/environment files remain unchanged. The movie projection implementation was not changed; retained movie regressions pass. No production credentials or databases were accessed, no Docker resources were created/modified and no installation, migration against production or deployment occurred.

## Remaining limitations and blocker disposition

**P1-01 RESOLVED_LOCAL**: the recorded availability projection inconsistency is corrected and regression-qualified within this scope. This does not grant production evidence/source approval or PostgreSQL/runtime acceptance. The current register is `ops/tv-series-phase50/release-blockers.json`, linked by hash to the immutable Phase 49 ledger.

**P1 resolved: 1. P1 remaining: 9.** P0 remains 0 identified; the four P2 findings remain open. Remaining P1 items are P1-02 native/human accessibility; P1-03 independent security/dependency qualification; P1-04 isolated full-stack QA; P1-05 protected migration graph; P1-06 PostgreSQL migration/concurrency/rollback; P1-07 backup/restore/recovery; P1-08 shared-workstream provenance/integration; P1-09 real data rights/mapping/freshness; P1-10 operational package/performance qualification. No other item was silently closed.

Known limits: no independently qualified live provider source, no age-based freshness cutoff invented, no full-stack target/performance or concurrent PostgreSQL snapshot proof, at most 50 displayed detail offers, conservative broad-scope Unknown precedence and deliberately separate calendar schedule semantics. Old backend payload compatibility is a presentation fallback, not repaired old-server evidence logic. A future release must include the corrected backend and frontend candidate and restart old filtered cursors deliberately. Movie Expired remains formally deferred/disabled. The second PC remains postponed. Native Narrator remains BLOCKED and production database readiness remains FAIL.

## Recommended Phase 51

**Owner-led migration provenance and full-graph qualification review (P1-05)** is the highest-priority remaining concrete blocker: the candidate cannot load its protected migration graph. Begin with read-only ownership/history/dependency review and a reviewable repair proposal. Any change to the protected Pinterest/authentication migration chain requires a separately explicit owning-workstream approval; Phase 50 supplies none. Do not edit protected files as a TV-side workaround, stamp a database, create Docker resources or execute migrations on the production-hosting daemon. PostgreSQL execution remains dependent on separately qualified isolation and approvals. Native human acceptance and independent security gates also remain open.

Production UNCHANGED. Deployment NO-GO. No release authorization is issued.
