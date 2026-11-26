# TV Series Phase 7 — final local readiness

24 October 2026, Asia/Singapore. **Local TV-specific fixes qualified for review. Production remains NO-GO.** No production deployment, access/write/migration, container restart, configuration change, media operation, authentication edit, live-source ingestion, Journey change, Chess recovery or release-hold removal occurred.

## 1. Work completed

Continued from Phase 6 without restarting the expansion. Reviewed the twelve existing design/implementation/licensing/checklist documents and the actual Phase 6 patch/state; retained previous evidence. Recorded Git HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`, expanded dirty status and 672 existing source/test/migration/configuration/document fingerprints under `ops/tv-series-phase7-20261024/`. No destructive Git operation or broad overwrite occurred.

Inspected all 49 Alembic revisions, tested complete fresh/early-history replay, restored a synthetic PostgreSQL backup, expanded private-state/isolation tests, added an offline fail-closed lineage planner and corrected newly demonstrated TV-only text-zoom defects. Mandatory failed/blocked gates remain explicit; production execution is not requested.

## 2. Exact files changed

Existing files, all within `frontend/src/features/tv/`:

- `Details.jsx`: native season options use concise season numbers/Specials to avoid WebKit's long-option scroll extent at large text sizes. Full names remain in option title metadata, the season heading and the complete season-list page; the existing Browse every season link is always available. IDs, routes, selected values and change handling are unchanged.
- `tv.css`: mobile TV filters use `.65rem` padding and date inputs use full available width with `.35rem` inline padding, preserving native controls and text size.
- `Tv.test.jsx`: regression proving concise native option label, full name retention and the season-list link.

New: `tests/test_series_phase7.py`; this report; `ops/tv-series-phase7-20261024/` planner, runners, scoped patch, immutable review artifacts and evidence. `phase7.patch`/`inventory.json` bind the review scope. **669/672 captured existing files are unchanged.** No backend application, historical migration, model, worker, global CSS/App, authentication/recovery, movie, game, community, admin, Instagram, Journey, SEO/sitemap or infrastructure implementation changed.

## 3. Migration reconciliation — FAIL / BLOCKED

The graph has one base (`18ee4436bfb5`) and one head (`s01a2026series`), with existing branch merges valid. **Graph structure PASS.** There is no competing series head to fix by adding a merge. The series revision descends through held `c14a2026auth`/`c15a2026auth` after `c13a2026dream`; that dependency cannot be removed by an additive descendant. No historical revision was rewritten or reparented, and no stamp bypass occurred.

**Fresh complete history FAIL:** actual Alembic upgrade on an empty disposable database stops at `e95e039d8930_make_tmdb_id_nullable_and_add_pinterest_.py:23`, which executes `DROP TABLE movie_credit_dedup_archive`. No preceding upgrade creates that archive. PostgreSQL returns `UndefinedTable`. The archive's creation in that file's downgrade does not supply an upgrade prerequisite. No series table was created through this failed history.

**Representative early-history upgrade FAIL:** install through `b2c3d4e5f6a7`, seed a synthetic movie, then advance toward series: the same missing archive fails; the movie sentinel remains intact. This is a previously untested legacy replay precondition, not a series DDL defect. A new descendant cannot run before a failing ancestor. Fabricating an unrelated movie archive or silently ignoring/stamping that failure would bypass the requested safety gate, so neither was done.

**Direct series revision/synthetic restored-schema checks PASS:** the PostgreSQL suite validates its 25 additive tables, FK/subject/date/index constraints, transactional abort, empty downgrade/re-upgrade and nonempty downgrade refusal. A separate `pg_dump`/`pg_restore --exit-on-error` exercise restored a 369,624-byte synthetic current-model backup into another owned database, compared all 87 fixture tables' rows, then directly applied/reversed/reapplied the empty series revision without changing those rows. This model fixture is explicitly **not proof of a working historical installation**, production backup or authentication recovery continuity.

`MIGRATION-RECONCILIATION.md`, `migration-graph.json`, `migration-qualification.json` and the fresh/legacy logs contain exact evidence. **Current production lineage BLOCKED; production-backup restoration NOT TESTED.** Retained production evidence from 15/20 October records c13. Later c14 backup results concern isolated upgraded fixtures, not verified production migration. Historical observations cannot establish today's state. Required next evidence: authorized current revision(s), schema/index/constraint fingerprints, release/image identity and prerequisite approvals.

`migration_preflight.py` never connects or mutates. Missing/unknown revisions or deltas including held prerequisites return BLOCKED/exit 2. A supplied c15 claim can pass only the graph-delta calculation, while production execution remains prohibited. Planner behavior is tested; it cannot certify the supplied claim as a current observation.

## 4. Authentication — isolated PASS, real acceptance BLOCKED

The 78-test PostgreSQL suite retains signing/expiry/revocation, inactive users, ownership, same-origin, no-store and concurrent revision tests from earlier work. Added tests successfully add/remove a watchlist entry, mark watched then unwatched using the returned revision, retain progress independently of membership and prove another user cannot remove the first user's state. Deleting absent own-scope membership is the existing idempotent no-op contract, not cross-user access.

These accepted-session fixtures mock the **external trusted recovery-admission boundary only** and use test-owned session stores; they do not qualify real sign-in or independent authority durability. A new separate test leaves admission implementation intact, removes the authority URL in the isolated test process and observes actual login **503 recovery quarantine**, no issued cookie, and denied private reads/writes. That is PASS for fail-closed behavior under missing authority, **not an observation that current production login fails**.

Actual successful login → private TV workflow against a qualified trusted authority is **BLOCKED** by the existing recovery workstream. No quarantined authentication source or security deadline/rate limit was modified. Private UI/backend flags remain OFF by default; no acceptance was forced outside isolated fixtures. Existing movie auth source remains byte-identical. End-to-end production/admin authentication is not claimed tested.

## 5. WebKit text zoom — TV PASS; shared header FAIL

Initial expanded testing reproduced three **TV-specific** failures at 320px: season selector at 150%/200% and calendar controls at 200%. Diagnostic element/anonymous-text rectangles and native option extents are retained in `text-zoom-before-controls.json` and `initial-text-zoom-failure.json`.

Long native season-option text created excess WebKit scroll extent even though the select's visible rectangle fit. Width/grid/appearance experiments did not solve it. Concise season-number/Specials labels removed that extent while preserving full names in visible heading/list views. The calendar's native date segments and options had insufficient interior space at 200%; the scoped mobile spacing change fixed it without reducing text, disabling zoom, clipping page content or altering shared styles. Exploratory probes are retained separately from final qualification.

Final `text-zoom-results.json`: **216 cases**, comprising **192 current-candidate cases** (eight public TV routes × 320/768/1440px × 100/125/150/200% × Chromium/WebKit) plus 24 frozen-baseline cases. **Zero TV-content failures.** The final harness has no experimental application CSS/DOM injection; only root text scaling is applied. Native controls, headings and Discover / Calendar / All Series navigation remain intact. This tests root text scaling, not browser pinch zoom or physical Safari.

**Nine whole-page FAIL records remain:** WebKit's shared-brand header reaches 328px at 320px/200%, once in the frozen baseline and on eight current TV routes. This is unchanged and outside the TV-only fix. It is not counted as a page-level accessibility PASS. Native WebKit full-link sequential Tab policy remains **BLOCKED** pending target-system/device verification; explicit keyboard activation works. Screen-reader, physical-device and formal WCAG acceptance are **NOT TESTED** here.

## 6. Licensing — BLOCKED for live sources

`DATA-SOURCE-LICENSING-REVIEW.md` remains binding; repository documentation search was repeated (`licensing-evidence-paths.txt`). Exact non-secret evidence includes:

- `docs/journey-final-readiness/CONTENT-LICENSING-REVIEW.md` and Journey application/privacy reports: unresolved commercial data/artwork decisions, not grants.
- `docs/OTT_RESEARCH.md`, `docs/ADMIN.md`: technical source capability and operating prerequisites, not commercial permission.
- `docs/poster-recovery-first-batch-20261016.md`: historical operational approval/identity checks, not a new artwork license.
- Series architecture/roadmap/source review: source proposals subject to licensing, attribution and retention review.
- `app/config/settings.py` and series ingestion modules: OFF defaults and rights-reference admission; keys/reference strings do not establish rights.

No independently verified applicable TMDB commercial TV metadata, poster/backdrop/still or TMDB/JustWatch provider permission is present in that reviewed evidence. This does not establish that no private agreement exists elsewhere. Required: dated rights register, contracting operator/custodian, permitted TV/commercial/cache/redistribution/territory/retention scope, artwork hotlink/download/hosting terms and applicable attribution/logo/supplied-link requirements. Provider-logo rights require separate scope review; the current TV offer UI displays provider names, not new provider logos. Existing registry/logo capability is not permission.

No live metadata/provider calls, artwork downloads, new external-source imports or schedules ran. Synthetic local work is authorized; live sourcing/publication stays BLOCKED. No unsupported legal approval or publisher acceptance is inferred.

## 7. Existing-feature and flag protection — PASS locally

Source fingerprints protect all captured movie/search/calendar/OTT, Games/Chess, Dream Cast, Reader's Corner, donations/account/admin, Instagram, Journey, SEO/sitemap, auth/recovery and Docker/routing files. All backend TV/source/account/schedule/availability defaults remain false; rights references empty. Frontend TV/account flags still require explicit literal true. Existing Movie APIs/ranking/calendar are unchanged.

OFF integration keeps old navigation and not-found behavior, with no TV API/lazy-chunk request. ON keeps one TV Series disclosure with Discover / Calendar / All Series. Synthetic public checks cover discovery/search, detail/hierarchy, anime and web review-state filtering, separate country/scope availability and calendar pagination. No future watchlist/recommendation/main-navigation tab is exposed. Real production drift/operations and transaction workflows were **NOT TESTED**, rather than certified by local snapshots.

## 8. Final tests and evidence

- **PASS: 78 PostgreSQL tests**, Phase 2/4/5/6/7 suites (`postgres-results.xml`, log); covers public APIs/search/classification/offers/ingestion isolation, calendar, migration/constraints, account fixture security and quarantine denial. No worker/beat or real source traffic.
- **PASS: 56 protected movie/search/dedup/public tests**, 16 explicitly deselected admin/request/contact/comment tests (`movie-results.xml`). This selection does not qualify those excluded real workflows.
- **PASS: 261 frontend tests** including the new season-label preservation case (`frontend-regression-results.json`). An initial new test used an unimported `test` helper; it was corrected to the file's existing `it` helper and the whole selection rerun. Failed collection evidence remains in `frontend-initial-test-helper-failure.json`; it was not reported as passed.
- **PASS: OFF and ON optimized builds**, no new dependency. **PASS: 116 protected baseline/OFF/ON browser records** in both engines. Mocks qualify route/render/flag contracts, not actual signed-in services or production games.
- **PASS: 48 final real-loopback API/PostgreSQL TV responsive scenarios** against the rebuilt candidate, eight routes × three widths × both engines (`browser-results.json`). Its separate global WebKit zoom record remains FAIL.
- **PASS: final 216-case text matrix for TV content**, with nine separately retained whole-page failures as above.
- **FAIL: two historical migration replay scenarios. PASS: synthetic backup/restore/direct-series scenario.** `migration-qualification.json` deliberately keeps mixed results and the runner exits nonzero for the historical failures.

Prior Phase 6 dense-calendar performance/traversal evidence is preserved; its regression cases rerun in the backend suite without repeating unrelated authentication capacity or source investigations. No 256/64 authentication stress test occurred. Existing FastAPI/Starlette deprecations and ignored React Router `use client` build warnings remain. Python compilation checks pass for the new tools/tests.

## 9. Immutable candidate and rollback

`ops/tv-series-phase7-20261024/review-candidate.zip` is a content-addressed **held review candidate**, identified by `archive-manifest.json` and `review-candidate.sha256`. It includes the preserved Phase 6 parent, scoped delta/current allowlisted files, review builds and evidence. It is not a production-qualified OCI image or approval to install code.

Canonical static file-manifest SHA-256 identities: OFF `dc977b3dc7ef905e3a4e6742a874837eac2b50b5d86a0c8d62c3e4664c2a675f`; ON `83ef9d3193d74a91a09c3f37ae65b5e67e137b702cc1a70ef47296d931bd9d16`. Do not confuse them with image digests. QA builds deliberately blank analytics and disable advertising/private TV; actual production analytics/consent configuration must be preserved and separately qualified later.

`asset-retention-manifest.json` checks 198 local old/new asset names without equal-name/different-byte conflicts. It does not test Nginx/Cloudflare caches or actual production old tabs. `RELEASE-PROPOSAL.md` sets backup, migration/API/worker/frontend order, OFF gates, smoke/monitoring and rollback requirements. Exact current production image pins, installed lineage and execution commands remain BLOCKED; none is invented.

Normal rollback keeps additive schema/history/user progress and current authentication revocations, stops only series admission, uses approved compatible immutable images and retains old/new assets. Do not restore an older whole database, drop populated series tables, reset sessions or cross authentication security downgrades to roll back TV.

Owned UUID-labelled tmpfs containers used random loopback ports, synthetic data, no production mounts and no named volumes; ownership was checked before removal. `final-cleanup.json` records zero remaining owned containers. Browser/API/static servers completed finally cleanup. Retained fixture dumps/builds are evidence, not running resources.

## 10. Gate decisions

- **PASS** — structurally consistent local revision graph; no competing head.
- **FAIL** — complete fresh historical replay and populated early-history upgrade at e95's missing archive prerequisite.
- **PASS** — direct series DDL, data preservation, empty reverse/re-upgrade and populated reverse refusal on synthetic fixtures.
- **PASS** — synthetic backup/restore equality; **NOT TESTED** — production backup freshness/restore/security continuity.
- **BLOCKED** — current production migration provenance and held authentication prerequisite approval.
- **PASS** — isolated account lifecycle/ownership/expiry/revocation/quarantine-denial tests; **BLOCKED** — trusted-authority real successful private workflows.
- **PASS** — TV-specific 100–200% text scaling after fixes; **FAIL** — unchanged shared-brand WebKit whole-page overflow.
- **BLOCKED** — target Safari full-link keyboard policy; **NOT TESTED** — screen reader/physical-device acceptance.
- **BLOCKED** — live-source/commercial/artwork/provider rights, attribution approval and real reviewed data.
- **PASS** — local OFF defaults/navigation/API/frontend compatibility and listed regression suites within their scopes.
- **PASS** — immutable local review artifact; **BLOCKED** — executable production candidate/image/baseline/cache qualification.
- **BLOCKED** — owner/window/workstream clearances and explicit production authorization; holds remain in force.

## 11. Production readiness

**NO-GO.** The historical replay FAIL is a mandatory technical failure, not a minor note. A successful direct-series fixture test does not repair it or prove today's production ancestry. Auth, rights, whole-page accessibility, current backup/baseline/image and operational gates are also open. No production changes were attempted and no execution authorization is requested.

## 12. Recommended Phase 8 actions

First obtain current authorized read-only revision/schema/release evidence and commission a separately reviewed legacy replay/baseline reconciliation decision, including the archive precondition and held auth ancestry. A descendant merge alone cannot solve either issue. Preserve historical migrations and security history; do not fabricate/stamp past them.

Then qualify the approved explicit release lineage on a fresh authorized restored backup, complete trusted-auth private acceptance in its own held workstream, and separately address the shared-header/device accessibility restriction. Owners must supply applicable rights/attribution evidence before live sourcing or publication. Finally reconcile actual immutable production/rollback images, assets, privacy/analytics configuration and maintenance ownership/holds before requesting production approval. Safe independent local work is complete; stop here with all production holds preserved.
