# TV Series Phase 8 — release safety

24 October 2026, Asia/Singapore. **Shared-header reflow fixed and qualified locally. Historical replay remains FAIL; production remains NO-GO.** No production access, deployment, database operation, container restart, environment change, session reset, media operation, live ingestion, advertising activation, authentication modification or release-hold removal occurred.

## 1. Historical migration findings

Reviewed the Phase 7 final/reconciliation reports, actual source/patch and immutable candidate. Parent SHA-256: `db4851331226b6e911955106057091bedac326312c19c280378672ea4d6586c4`; all 235 ZIP entries pass CRC and the archive remains unchanged. Git HEAD is `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. Expanded dirty status and 674 protected source/test/migration/configuration/document hashes are captured in `ops/tv-series-phase8-20261024/`. No reset, clean, stash, branch switch or unrelated overwrite occurred; inaccessible historical temporary directories remain outside Git's complete visibility as previously documented.

Revision `e95e039d8930` expects `movie_credit_dedup_archive` and unconditionally drops it at line 23. Review of all 49 revisions finds **no preceding upgrade or alternate branch that creates it**. Its creation in e95's downgrade is not an upgrade prerequisite. The structurally valid graph has unique IDs, one base and one head; a merge is not missing.

New historical investigation: `docs/api-storage-migration-audit-20261004.md:87` records four archive rows in earlier snapshots and table absence after the applied DROP; line 130 classifies that operation. `docs/final-production-repair-20261004.md:91` deliberately deferred restoration because runtime did not require the archive, retaining the historical backup instead. Its additive index/uniqueness repair did not recreate it. This explains retained historical absence; it does not establish the current production table state or justify inventing archived data. **Current production presence NOT TESTED** because production was not accessed.

The e95 upgrade contains **64 DDL operations**, including the archive drop and numerous index/constraint changes, not merely its advertised nullability/Pinterest changes. `archive-forensics.json` and `MIGRATION-DECISION.md` contain source references and the operation inventory. No actor/authorization attribution is inferred from incomplete old evidence.

## 2. Repair boundary and actual migration tests

**FAIL:** actual fresh Alembic replay to the series head in disposable PostgreSQL stops with UndefinedTable at the archive DROP. No series table is created through that failed path.

**FAIL:** a separate database installed through `b2c3d4e5f6a7`, populated with a synthetic movie, then advanced toward series stops at the same operation. The movie sentinel remains intact.

**PASS within fixture scope:** another synthetic current-model backup is dumped/restored into a different owned database; all **87 existing fixture tables' row snapshots** match. Direct series-only upgrade, empty downgrade and re-upgrade preserve them. The 369,624-byte custom dump is synthetic, not a production backup. The passing 78-test suite also retains transactional-abort, nonempty downgrade refusal, constraints/FKs and private TV-data retention checks.

The failure is in historical replay assumptions. A descendant additive revision cannot execute before its failing ancestor. Changing a historical parent/file, stamping or suppressing a required operation would cross the user's explicit approval boundary. **That repair is stopped and BLOCKED, not marked implemented.** No dummy archive, conditional rewrite, ignored exception, stamp, migration-record change or security downgrade was used. The migration runner exits nonzero for the failed scenarios.

Any future compatibility plan must obtain explicit approval where it changes history/semantics and demonstrate archive-present/absent postconditions, retention, all e95/later operations, provenance and unrelated/security preservation. No strategy is assumed safe merely because it gets a fresh database past the first error. See `MIGRATION-DECISION.md`.

## 3. Current migration provenance and compatibility matrix

Full graph/edges: `migration-graph.json` and `migration-dependencies.mmd`. Tail: `c12a2026merge → c13a2026dream → c14a2026auth → c15a2026auth → s01a2026series`. Series adds 25 tables; its auth ancestry remains held. **PASS for local structural graph; BLOCKED for production release lineage.**

The requested matrix is `migration-compatibility.json` (10 rows). It distinguishes:

- Empty disposable base and populated b2: actual replay **FAIL**.
- Unknown current installed state: **BLOCKED**, execution **NOT TESTED**.
- d06/e95/c13/c14 claims: offline pending-delta analysis only, not an established installed schema; held/unrelated dependencies block a TV-only release. No standalone d06-installed fixture is claimed tested.
- c15 or already-series claims: series-only/empty graph calculation can **PASS**, while actual schema/production execution remains **BLOCKED/NOT TESTED** pending evidence.
- Synthetic restored current-model fixture: direct series execution **PASS**, not a complete historical installation or production migration proof.

Authorized retained 15/20 October production observations record c13 (`ops/database-isolation-20261020/production-security.json` and referenced historical evidence). Later c14 values belong to isolated upgraded auth backup fixtures. None establishes today's production state. Current revision(s), archive/schema/index/constraint fingerprints, image/release provenance and prerequisite approvals remain required. The offline planner never connects, stamps or executes a migration. Do not assume local head equals production or use a global `upgrade head`.

## 4. Shared-header accessibility — fixed reflow, scoped limitations

**Only application file changed: `frontend/src/styles.css`.** The existing `.brand` now has `max-width:100%` and normal whitespace; its direct text span has `min-width:0`. This allows OTT / Tracker to wrap at a natural space at large text sizes. Logo, dimensions, colors, font size, minimum target height, focus rule, header markup, links/order and navigation behavior remain unchanged. No text shrinking, page clipping, replacement header or new menu was introduced.

The frozen Phase 7 WebKit header reproduced 328px document width at a 320px viewport/200% text. The candidate is 320px with all brand text visible. Final qualification uses actual built styles; CSS injection appears only in the separately retained exploratory probe.

`header-accessibility-results.json` records **288 header cases**: frozen/current × OFF/ON × Chromium/WebKit × guest/admin/user synthetic identities × 320/768/1440px × 100/125/150/200% text. **All 144 current candidate cases PASS**, with zero header overflow/clipped brand. Six frozen cases retain the old defect. **36 strict 100% geometry/navigation comparisons are identical** before/after. Role fixtures test existing Admin/Support visibility and email-fallback layout; they are not real authentication.

Across the current cases, **1,656 explicit-focus checks PASS** for visible header links/buttons/summary, verifying keyboard modality, nonzero visible outline and named controls. The brand's existing gold focus outline remains; native TV disclosure open/close via Enter, menu bounds, Discover/Calendar/All Series labels, close-on-navigation and keyboard activation pass at mobile/tablet/desktop widths. An exploratory offscreen-menu hypothesis was not reproduced; both frozen and current menus fit, so no menu-alignment patch was made.

Programmatic accessibility snapshots confirm the banner, named primary/TV navigation, home-link name, link names and decorative-icon exclusion. `screenshots/header-*-ax.yml` and mobile screenshots are retained. These are DOM-derived snapshots, **not an actual screen-reader session**. Native summary representation differs by browser; spoken disclosure-state announcements are not certified.

The broader text matrix has **216 cases**: 192 current TV cases plus 24 frozen comparisons. Current candidate TV content and whole pages have **zero failures** at all tested scales/widths/engines; one frozen WebKit brand failure remains as the control. Root text scaling is tested, not browser pinch zoom or physical Safari.

**BLOCKED:** default installed WebKit full-link sequential Tab policy, reproduced with native controls before/after. Explicit focus/Enter operation is not mislabelled complete Tab traversal. **NOT TESTED:** real VoiceOver/NVDA, physical devices and formal WCAG acceptance. No tabindex workaround or system/browser preference change was made to force a pass. Reflow is resolved; these independent manual acceptance limitations remain.

## 5. Authentication qualification

**PASS for isolated boundary/lifecycle tests** in the unchanged 78-test PostgreSQL suite: watchlist add/remove, watched→unwatched revision handling, independent progress retention, cross-user isolation, same-origin/no-store, revoked/expired/inactive-session denial and concurrency. Positive fixtures mock only external trusted recovery admission, with test-owned session stores; they do not qualify real login or authority durability.

The separate missing-authority case retains the actual admission implementation and observes login 503 quarantine/no cookie and denied private operations. That is fail-closed QA evidence, not a claim about current production login. **BLOCKED:** successful real trusted-authority TV workflows and auth prerequisite release. Quarantined auth/recovery source, deadlines/rate limits and session state were not modified. Private features remain OFF by default; no recovery hold was bypassed.

## 6. Licensing and source safety

**BLOCKED for live sources.** Existing `DATA-SOURCE-LICENSING-REVIEW.md`, Journey rights reports, `docs/OTT_RESEARCH.md`, `docs/ADMIN.md` and historical poster-recovery evidence still provide no independently verified applicable TMDB commercial TV metadata/artwork or TMDB/JustWatch grant in the reviewed scope. `licensing-evidence-paths.txt` records the repeated repository search. No inference is made about private agreements outside that evidence.

Required owner evidence: contracting entity/custodian and dated rights register; permitted commercial TV metadata, storage/cache/retention/redistribution/territory scope; poster/backdrop/still hotlink/download/hosting rights; provider feed/logo scope; applicable TMDB/JustWatch attribution/non-endorsement and supplied-link approval. Existing keys, logos, public URLs and a rights-reference string are not permission. Current TV offers show provider names rather than introducing provider logos.

No live metadata/provider request or artwork download occurred. All source/availability/schedule defaults remain OFF; no worker/beat was started. Only synthetic fixtures and locally generated test artwork were used. No commercial, legal or publisher approval is claimed.

## 7. Existing-feature protection and exact scope

`scope-check.json`: **673/674 captured existing files unchanged**. The application delta is solely the three brand-layout constraints in the shared stylesheet; `phase8.patch` shows it. New files are this report and Phase 8 tooling/evidence/review artifacts. No backend, model, historical migration, TV frontend, test-source, App markup, auth, game, movie/search/calendar, community, admin, Instagram, Journey, SEO/sitemap, worker or Docker/routing source changed.

OFF behavior remains unchanged apart from the intended large-text brand repair: old navigation/route behavior, no TV API/lazy chunk request, all backend TV/account/source/availability/schedule defaults false and empty rights references. ON navigation is still TV Series → Discover / Calendar / All Series. Existing protected route content and links match the baseline in the listed tests. No claim is made that mocked routes certify actual payments, admin actions, production multiplayer or current production drift. All release holds remain preserved; none is inferred lifted from earlier Chess authorization.

## 8. Test results

- **PASS:** 78 PostgreSQL integration/API/search/calendar/ingestion-isolation/account-boundary/migration tests, synthetic disposable infrastructure (`postgres-results.xml`).
- **PASS:** 56 protected movie/search/dedup/public regressions; 16 admin/request/contact/comment tests explicitly deselected (`movie-results.xml`). Those excluded real workflows are not claimed passed.
- **PASS:** 261 frontend tests; two optimized OFF/ON builds. Existing deprecation and ignored React Router `use client` warnings remain.
- **PASS:** 116 protected baseline/OFF/ON browser records in Chromium/Edge and WebKit, including movie calendar/OTT, games/Chess/join, account/admin guarded routes and site/community screens.
- **PASS:** 48 final real-loopback API/PostgreSQL TV responsive cases, eight routes × three widths × two engines; its current zoom records also pass.
- **PASS:** 144 current header cases, 1,656 focus-indicator checks and 36 unchanged normal-size geometry comparisons. Frozen failure controls are retained, not counted as fixed baseline passes.
- **PASS:** 192 current TV text-scaling cases; 24 frozen controls contain one expected old header failure.
- **FAIL:** two actual historical replay scenarios. **PASS within fixture scope:** synthetic backup restore/direct series migration. **NOT TESTED:** production backup freshness/restore and trusted zero-loss auth recovery.

No unexplained application failure was relabelled PASS. No unrelated auth capacity, live traffic, ingestion or production load test was run. Browser/API/static servers close in harness finally blocks; only UUID-owned tmpfs PostgreSQL containers were created/removed, with no named or production volumes. `final-cleanup.json` records removal. Fixture dumps/builds are retained review evidence, not running QA services.

## 9. Release preparation and remaining blockers

`RELEASE-SAFETY-PLAN.md` contains backup/restore prerequisites, dependency order, flag activation, compatible pinned-image/asset requirements, smoke/monitoring, holds and rollback conditions. `migration-dependencies.mmd` and `migration-compatibility.json` supply graph/matrix artifacts.

The held `review-candidate.zip` is identified by `archive-manifest.json`/`review-candidate.sha256`, preserving the immutable Phase 7 parent. Static OFF manifest: `a4cbd4f2d38abc93f560b9398dec6d31bf3d219498338a503cbb591b3a285bbf`; ON: `c59e153ec01945c57fc9151c28506251cd7678f7f7cb3f0e0068209c21280ba6`. These identify review bytes, **not production OCI images**. QA blanks analytics and disables advertising/private TV; actual production analytics/consent configuration must be preserved in any separately qualified release.

The old/new local asset manifest contains 198 names with zero equal-name/different-byte conflict. Actual Nginx/Cloudflare/cache/old-tab behavior and current forward/rollback production digests remain **NOT TESTED/BLOCKED**. No images were rebuilt for production and no cache purge occurred.

Open mandatory gates: historical repair/provenance decision, current approved installed schema/image evidence, auth prerequisites/real private acceptance, fresh authorized production-backup rehearsal/security continuity, source/artwork/provider rights and reviewed data, target-device/AT/native keyboard acceptance, immutable actual release/rollback packaging and operator/window/hold-owner coordination. No current ownership/window is invented from historical records.

## 10. Production readiness and rollback

**Local scoped header fix: PASS for review. TV production release: NO-GO.** Failed historical replay remains a mandatory failure despite passing direct-series fixtures and accessibility improvements. Current production lineage, real auth and external/operational gates are unresolved; explicit production authorization is absent. No executable production commands or fabricated image pins are supplied.

Normal feature rollback retains additive schema/provenance/watchlists/progress and current authentication security state, drains only bounded series work and restores qualified compatible pinned application artifacts with old/new assets. Do not drop populated tables, restore an old whole database, reset sessions or weaken quarantine as TV rollback. Reverting this header patch restores the known WebKit large-text overflow; that impact must be recorded if a rollback is later approved. Destructive disaster recovery needs separate authorization, trusted reconciliation/quarantine and no lost acknowledged revocations.

## 11. Recommended Phase 9 work

First obtain authoritative current read-only migration/schema/archive/release evidence and a separately approved historical compatibility decision; the present task explicitly stopped repair at the history/operation-bypass boundary. Any proposed amendment must preserve revision identity/provenance and prove archive retention/postconditions plus every relevant operation on fresh and populated states; no guard, stamp or fabricated table is assumed approved.

Rehearse only the approved explicit release chain on an authorized fresh restore. Complete trusted-auth acceptance through its held workstream, obtain applicable rights/attribution evidence and reviewed real data, and perform target Safari keyboard and screen-reader checks. Finally qualify actual immutable frontend/API/worker/rollback images, assets, production configuration, maintenance ownership and independent hold acknowledgements before asking for execution approval. No Phase 9 action or production execution is started here.
