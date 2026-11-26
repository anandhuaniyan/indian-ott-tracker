# Phase 49 — Consolidated TV-series release-readiness audit

28 October 2026, Asia/Singapore. **Audit COMPLETE; release NOT READY; deployment NO-GO.** Completion describes the evidence review and disposition of blocked checks, not passing release gates. No release, resource creation, protected-workstream repair or production operation is authorized by this report.

## Executive summary

The supported public TV-series workflows are implemented and selected synthetic regressions pass. Phase 40–42 calendar/provider/language/reload work and Phase 43 country-aware discovery have not been removed. Phase 48's local TV-entry focus fix remains in the candidate. Fresh frontend **194/194** and independent synthetic browser **28/28** checks pass, covering all 14 automated accessibility scenarios in Chromium and WebKit. Native Narrator acceptance remains **BLOCKED**, with no observed speech evidence.

The audit found two reproducible availability-projection inconsistencies, grouped as one P1 remediation work item: expired and rejected evidence is treated conservatively in status discovery but still yields PRESENT detail data; provider-only discovery includes the expired offer. The full Alembic graph also fails to load because a protected Pinterest migration file contains invalid Python. These were characterized without changing application or migration sources. No P0 exploit or destructive integrity fault was demonstrated; this does not establish the absence of critical vulnerabilities.

**Findings: P0 0; P1 10; P2 4; P3 0.** P1 includes missing mandatory evidence and inherited holds, not ten newly discovered software defects. Functional readiness PARTIAL; backend PARTIAL; database FAIL; security PARTIAL; automated accessibility PASS; operations PARTIAL. All relevant release gates remain closed.

## Scope, provenance and isolation

Reviewed the Phase 39 consolidation and Phase 40–48 completion/readiness reports, earlier Phase 24–26 ownership/provenance holds, Phase 33 exclusivity review and Phase 34–36 dedicated-QA plans. Inspected actual TV public/private routers, repository and cursor logic, schema models, ingestion/metadata/availability/job services, task registration and flag defaults; frontend Catalogue/Calendar/Details/TvApp, focus/feedback/components/hooks/API/presentation and the Phase 48 regression. Shared main/CORS/CSP, rate limiting, dependency manifests and protected migration sources were read only.

This is Codex's local technical audit, **not a genuinely independent security approval**. Responsible parties below are required roles, not invented assignments or sign-offs. Production state was neither queried nor attested healthy. UNCHANGED means no production action was taken by this task.

Fresh tests use copies of established runners under `ops/tv-series-phase49/`; previous outputs were preserved. Backend children run with explicit synthetic settings, an empty working directory, plugin autoload disabled, in-memory SQLite and denied socket connections except the stdlib-owned Windows asyncio self-pipe. No SERIES_TEST_DATABASE_URL is inherited. App main/startup, live Redis and production DB connections are not used. The expanded audit wrapper maps only two exact legacy read-only relative source loads to repository paths; it does not change cwd, test expectations or network guards.

The browser suite uses the Phase 48 hash-bound local build and synthetic HTTP fixture transport on its own loopback port. It launches headless installed Chrome and the existing WebKit runtime with ephemeral contexts, CSP, off-origin request aborts, all WebSockets blocked, service workers blocked and downloads cancelled. Each engine's off-origin/WebSocket negative probe passed. No Computer Use call, attachment to the active guarded Edge session, new guarded Edge session, installation or external provider request occurred. Owned test processes/server close after completion. Synthetic isolation is verified within these harness boundaries; it is not full-stack production-equivalent isolation.

## Functional completeness and actual implementation

1. **Discovery — implemented, production PARTIAL.** Catalogue supports public, nonadult shows only through SeriesContentPolicy; reviewed anime/web classification remains explicit. Default page size 24/max 50 and SQL filtering precede limit+1 keyset retrieval. Real corpus/content acceptance is open. See Catalogue/TvApp, series_public and repository; fresh frontend and backend suites.
2. **Search and title details — implemented.** Title, original and normalized aliases, relevance/name sorting and bounded literal LIKE search; detail overview, artwork fallback, sourced ratings/credits and hierarchy links. Search and title-link focus pass in both browser engines. Broad malformed nested-object coverage remains P2-01; no new crash is asserted.
3. **Seasons/episodes and spoilers — implemented.** Explicit series/season/episode ownership, season zero, season/episode paging, reported versus stored counts and precise scope. Episode description omission is the API default; spoilers require explicit opt-in and cursor rebinding. Previous pending/empty-state corrections remain. Current frontend and Phase 21/22 backend regressions exercise these contracts.
4. **Country availability — implemented but inconsistent projections.** Country is carried through supported links/forms; discovery matches explicit territory and provider/scope, detail matches subject/country, and frontend request identity clears stale old-country data. Calendar ALL is an explicit supported cross-territory request, not accidental leakage. No new cross-country disclosure was demonstrated. Current-offer truthfulness is blocked by P1-01.
5. **Provider filtering — implemented.** Discovery uses its existing provider slug control; calendar uses canonical active providers and permits provider filtering only for STREAMING_RELEASE. Country/type edits clear incompatible state. Calendar provider presence never proves a territorial offer. Provider-only discovery's weaker current-offer predicate is part of P1-01.
6. **Language filtering — implemented.** Discovery original-language filters and calendar original-language catalogue/alias normalization remain. This is not audio/dubbing availability. Controls preserve query state and cursor reset. Calendar languages come from public catalogue data; discovery currently offers its configured finite language choices, not every possible source language.
7. **Availability status — implemented within explicit capability.** TV uses Available Now/Coming Soon/Expired/Unknown with accepted scoped observation/decision and effective window semantics. Missing records, partial dates and conflicts stay Unknown. Movie Available Now/Coming Soon/Unknown remain supported; **Movie Expired stays disabled and API-rejected**, with no age/missing-row inference. Phase 44/45 evidence prototypes remain inactive; Phase 46 deferral stands.
8. **Calendar — implemented.** 1–31 inclusive days, IANA timezone, exact DAY/TIME events, date navigation, country/provider/language filters, sorted SQL local-day seek, public hierarchy visibility and confirmed/current event restrictions. No fabricated OTT premiere from broadcast. Phase 42 title lookup uses at most 24 unique IDs and three workers, aborts on navigation/page lifecycle, and keeps fallback links on failure.
9. **Pagination/history — implemented.** Filter-bound cursors and entry-scoped previous trails; new filter state drops stale cursor; copied deep links do not invent a previous page. Current browser keyboard paging and committed Back/Forward state pass; backend rejects cursor/country/filter mismatches. PostgreSQL concurrent mutation acceptance remains P1-06.
10. **Loading/empty/error — implemented.** Abort/current-response guards, pending summaries, aria-busy, zero results, generic error mapping and keyboard Retry. Phase 48's stable results focus and 500ms loading/200ms completion summary behavior pass again. Delayed DOM updates are not claims about speech.
11. **Responsive layouts — locally qualified, manual scope open.** Historical Phase 43/46 evidence covers 320/375/430/768/1024 widths and both engines; current browser run covers 375x900 with no overflow assertion failure. Historical multi-width/136-browser counts are not new Phase 49 runs. Physical devices, zoom, contrast and human reading behavior still need acceptance.
12. **Navigation/accessibility — automated PASS, native BLOCKED.** Movie Discover retains meaningful link focus; global TV entry focuses h1 after the Phase 48 fix. Named native selectors, disclosure state, ordered Tab/Shift+Tab, visible focus, result headings, polite atomic status, alerts and Retry/paging focus pass. No Narrator speech was operated/captured or inferred from accessibility snapshots.
13. **Private features — implemented but OFF/unqualified for release.** Watchlist/progress endpoints and UI consumers exist; no public community-rating feature is inferred merely from a model. Account/recovery acceptance is separate. Keep account flags off (P2-03).
14. **SEO — deliberately held.** TV titles/canonical/social metadata and TVSeries/TVSeason/TVEpisode structured data exist. TV noindex and analyticsReady=false are intentional safeguards, not a missing SEO feature. Indexing is an owner release decision, not a proposed local redesign.

The old Phase 39 provider/language/status omissions were completed in Phases 40/41/43 and are not reopened as missing work. No speculative UI redesign or additional feature is proposed.

## Backend and database assessment

`app/models/series.py` defines **25 additive series tables** linked to existing TV shows, users, platforms and shared metadata. Identity/provider uniqueness, exactly-one subject hierarchy, partial unique subject indexes, season/episode numbers, enum/state/date-precision/confidence checks and RESTRICT foreign keys provide explicit integrity boundaries. Source assertions, observation history, decisions, current offers, release revisions, mappings and user revisions are distinct records. SQLite enforces foreign keys in the test fixtures; this does not prove PostgreSQL schema parity or runtime locking.

Public routers have feature-off 404 gates, typed bounded parameters and response models. Public hierarchy queries exclude hidden/restricted/adult content; private records are not serialized by public summaries. Some nested detail/availability payloads remain dictionaries rather than fully closed schemas. SQLAlchemy expressions bind input; q LIKE wildcard syntax is escaped. Catalogue/status/provider/language/country filtering happens before keyset pagination. Calendar filters exact UTC intervals then computes bounded local-day sort keys; only limit+1 event/subject rows enter Python. Credits/images/ratings/hierarchy responses are bounded.

Series cursors are versioned base64 JSON with unkeyed scope hashes and typed keys. Country/filter/parent/spoiler/user binding is checked, and availability cursors carry an evaluation instant/day. This supplies mismatch detection, **not cryptographic authenticity**; the binding is computable by clients. Seek state must never authorize access; visibility/user predicates are reapplied server-side. No cursor-based authorization bypass was demonstrated. Mutation snapshot consistency and DB-specific plans still require QA.

The series migration is `s01a2026series`, parent `c15a2026auth`, with earlier `c14a2026auth`/dream-cast/merge ancestry. It is not independent of held shared-workstream prerequisites. `migration-graph.json` records source-only parsing: parsed revisions have a single series head, no duplicate IDs or unresolved parsed parents; however one file cannot parse. **That is not a valid full graph result.** Actual Alembic ScriptDirectory loading in the lineage test fails on `alembic/versions/20241027_add_pinterest_columns.py:1` (SQL-style text in a .py file). The file is protected and was not repaired, renamed or excluded to obtain a pass.

Fresh SQLite checks pass the series-only create/empty-drop/reapply/nonempty-downgrade-refusal and existing movie sentinel/column preservation case. The standalone inactive movie-expiry evidence migration also passes SQLite round trip/history guard, and PostgreSQL DDL compiles offline. **No real PostgreSQL migration ran.** Full-chain installation, rollback, FK/index parity, row/advisory locking, quota/checkpoint concurrency and movie preservation on the target remain unqualified. Nine PostgreSQL-dependent cases are explicitly skipped, not counted as passes.

The migration's supported used-schema rollback is application rollback retaining schema; destructive downgrade refuses nonempty series tables. A complete database restore is not an automatic safe substitute. No production revision, backup, database contents or movie rows were inspected.

### Reproduced availability findings

Two characterization tests in `ops/tv-series-phase49/test_audit_observations.py` pass by confirming existing wrong/inconsistent behavior; they are **not acceptance of that behavior**:

- Expired scoped offer: `inExpiredDiscovery=true`, detail `state=PRESENT`/offer `PRESENT`, and inclusion in provider-only discovery. Detail/provider-only predicates omit the effective-end/accepted-evidence checks used by status discovery.
- Rejected scoped decision: Unknown discovery includes the show, but detail returns `state=PRESENT`. Detail's projection joins the decision without applying its acceptance/validity predicate.

The UI cautiously says Recorded present and displays a check date, but does not receive the expiry/decision context needed to explain these contradictions. This is a P1 correctness blocker. Evidence: `backend-evidence/availability-divergence.json` and `rejected-offer-divergence.json`. No audit-phase application fix was made.

## Security and sourcing assessment

Public/private separation is explicit: private router requires existing authentication, own user ID queries, same-origin write dependency, revision-based conflict handling, no-store/private headers including validation/errors, and independent feature gates. Public frontend reads omit cookies; private reads explicitly include credentials and avoid cached cross-account state. Seven selected fresh authorization/session/CSRF/private-cache/URL-scope/recovery-denial tests pass, overlapping the expanded backend suite. They do not prove real recovery infrastructure or independent security acceptance.

Public and account routes call the existing Redis rate limiter at 120/60 seconds. Its bounded in-process outage fallback is not a verified distributed outage policy across workers; fresh production-proxy/IP/rate-limit load behavior was not exercised. Shared main source declares configured-origin CORS with credentials and security headers/CSP; deployment-effective origins, proxy headers, assets, caching and CSP enforcement were not fetched from production. Synthetic test CSP is intentionally stricter and cannot qualify production CORS/CSP. `/health` reports healthy without checking all dependencies, so health alone is not runtime readiness.

Frontend React text rendering and explicit safe image/listing host checks limit supplied links; ingestion accepts scoped HTTPS TMDB availability links and validates identity/time/type/idempotency. Public errors are mapped to generic messages; jobs persist sanitized failure codes rather than raw payloads/exceptions. No new injection/secret exposure exploit was reproduced. No secret-value scan, authentication file change, dependency install, outbound vulnerability scanner or current advisory database audit was performed. Manifests pin Python versions and provide frontend dependencies/lock material, but **dependency vulnerability status is UNASSESSED**, not clean. Image layers/transitive dependencies require current independent review under P1-03.

TMDB TV endpoints are used for metadata/hierarchy/provider discovery. Source assertions retain provenance, rights reference and digest; external identity uniqueness and importer ownership/manual/public locks prevent casual duplicate overwrite. Missing/failed provider fetches are not removals; observations require explicit country/type/time/scope. Reconciliation stages decisions, superseded release events retain history, and incomplete/uncertain evidence remains distinct. Scheduled work is disabled by default, source/availability rights gates are explicit, quota admission is required for each physical request, and series jobs use PostgreSQL leases/checkpoints. Those mechanisms are implemented, not independently qualified in current PostgreSQL runtime. Shared movie+TV source quota and lawful collection/artwork/retention permission remain gates. No real provider source was contacted. The five-candidate expiry investigation remains closed; no real authoritative receipt or permission was invented.

## Operational readiness and release gates

Backend SERIES_ENABLED, SERIES_ACCOUNT_ENABLED, SERIES_INGESTION_ENABLED, SERIES_SCHEDULES_ENABLED and SERIES_AVAILABILITY_ENABLED default false; frontend TV/account flags are separate. No flag was enabled in production. The test build explicitly enables public TV only and suppresses account, ads and analytics. Feature-off tests pass without schema access. Local source presence is not evidence of current production flags.

Series task code targets `series_ingestion` with bounded work/timeouts and expects a dedicated single-concurrency worker. Shared Celery, existing movie queues and Pinterest/auth/recovery integration remain held; no task was dispatched. Phase 34's four-service dedicated-QA package remains inactive: image provenance/digests, wrappers, schema-compatible synthetic bootstrap, credentials/ACLs, disk/network controls and startup/health closure require review. There is no approved deployment change set. Second-PC setup stays postponed and reported 16GB/1TB does not establish hardware/free-space qualification.

Bounded SQL/client concurrency and fresh synthetic capacity tests are useful, but SQLite numbers do not establish PostgreSQL p95/p99, EXPLAIN plans, lock/connection pressure, refresh impact, Redis outage behavior or production CPU/memory/disk budgets. Monitoring, stale-ingestion alerts, queue health, dependency-aware readiness, cache correctness, backup/restore evidence and target capacity acceptance remain open. No current Docker inventory or production health probe was taken in this audit.

All P1 gates below require evidence and accountable disposition. Explicit production release authorization remains an additional final gate after these pass; this report grants none. Deferred private features and movie expiry must stay off, and noindex/indexing policy must be deliberate.

## Fresh test ledger

- **Frontend:** 194 passed, 0 failed; 16 suites. `ops/tv-series-phase49/frontend-final.json` and log. Includes existing movie Public/Search/MovieCollections regression cases and the Phase 48 focus tests; not the entire repository frontend suite.
- **Backend retained contracts/evidence:** 196 passed, 0 failed, 0 skipped. `backend.xml`/log; tests Phase 21/22/40/41/43/44/45.
- **Expanded backend/schema/ingestion/security audit:** 70 passed, **1 failed**, 9 skipped (80 collected). `backend-audit.xml`/log; existing Phase 2/4/5/6/7 plus two audit characterization checks. The failure is the actual migration graph SyntaxError, not a hidden harness skip. Initial empty-cwd run was 69 passed/2 path-load failures/9 skipped; initial files are preserved. The exact-path resolver corrected the wrapper incompatibility without changing tests, exposing the real graph failure.
- **Backend total for these disjoint collected suites:** 266 passed, 1 failed, 9 skipped. The two characterization passes confirm defects; do not call all 266 acceptance checks.
- **Browser integration/automated accessibility:** 28 passed, 0 failed; 14/14 logical scenarios pass in each of Chromium/Chrome and WebKit. `playwright-accessibility/results.json`, 28 screenshots, 28 semantic snapshots, movie focus checkpoints and two trace archives. This is fresh Phase 49 execution of the Phase 48 harness at 375x900.
- **Security subset:** 7 passed, 0 failed, overlapping the expanded suite (not seven additional passes). Exact names in `security-test-subset.json`. Independent review, current vulnerability scan, live CORS/CSP/Redis testing and penetration testing: NOT PERFORMED.
- **Migration subset:** two SQLite round-trip/history/movie-preservation checks and one offline PostgreSQL DDL compilation pass; one offline full-graph test fails; real PostgreSQL transactional DDL test blocked/skipped. Remaining PostgreSQL concurrency/lease/checkpoint cases are among the nine skips. `migration-test-results.json` distinguishes them.
- **Native assistive technology:** 0 verified speech scenarios; BLOCKED. No automated result substitutes for this.

Backend runs emit one existing Starlette/httpx TestClient deprecation warning each. Historical Phase 46/48 counts are contextual evidence only; the historical 136 full browser matrix was not newly executed. No tests were removed or weakened to mask the real failure.

## Severity register and verification requirements

P0 denotes a demonstrated critical security/data-integrity blocker; none was established in this bounded audit. Unknown attack surface and missing evidence remain open, not implicitly P0-free certification. P1 is a mandatory release condition; P2 is potentially deferrable with explicit scope/flags; P3 would be optional enhancement and none is invented here. Each numbered record is one finding; related observations are grouped deliberately.

### P1-01 — Availability projections disagree

**Severity: P1.** Synthetic expired show appears in Expired discovery but detail state is PRESENT and provider-only discovery includes it; rejected observation also yields PRESENT detail.

Evidence: backend-evidence/availability-divergence.json; backend-evidence/rejected-offer-divergence.json; app/repositories/series_repository.py availability/catalogue; app/services/discovery_availability.py series_status.

Remediation: Define one evidence-aware current-offer contract for discovery/provider/detail; preserve historical observations separately. Add negative tests before a targeted fix.

Responsible role: TV backend owner. Dependencies/approval: Scoped local remediation; current schema semantics.

Required verification: Expired/future/rejected/incomplete/inactive/override-conflict fixtures; same-country/provider comparisons; frontend truthfulness and regression suites.

### P1-02 — Native and human accessibility acceptance missing

**Severity: P1.** Phase 48 has automated assertions but zero verified native spoken-output scenarios; physical device/zoom/manual checks remain unqualified.

Evidence: Phase 47/48 reports; playwright-accessibility/results.json.

Remediation: Perform genuine human-observed Narrator/Edge acceptance on a fixed hash-bound candidate; record actual announcements and retest defects.

Responsible role: Accessibility tester and accountable owner. Dependencies/approval: Qualified candidate and authorized native test environment.

Required verification: All mandatory human scenarios accepted; no DOM-to-speech inference.

### P1-03 — Independent security and dependency qualification pending

**Severity: P1.** This audit and earlier same-model reviews are not accountable independent approval; no current vulnerability advisory scan or final image/SBOM assessment is available.

Evidence: Phase 33/39 reports; package manifests; security-test-subset.json.

Remediation: Independent review of exact source/config/images; current advisory/SBOM scan and disposition; validate auth/rate-limit/CORS/CSP integration.

Responsible role: Independent security reviewer. Dependencies/approval: Final candidate, approved isolated stack and image identities.

Required verification: Hash-bound findings/disposition and explicit independent acceptance; no unsupported clean-dependency claim.

### P1-04 — Full-stack QA isolation remains unqualified

**Severity: P1.** Synthetic headless tests are isolated, but no qualified separate PostgreSQL/Redis/API daemon boundary or global writer exclusivity is established.

Evidence: Phase 33/34/35/36/46 reports.

Remediation: Qualify separately controlled QA infrastructure with enforced access boundaries. Keep second-PC work postponed unless separately approved.

Responsible role: QA infrastructure owner. Dependencies/approval: Separate exact infrastructure approvals; hardware and image qualification.

Required verification: No production routes/credentials/mounts; enforceable exclusive lifecycle ownership, capacity and crash handling.

### P1-05 — Full migration graph cannot load

**Severity: P1.** Protected alembic/versions/20241027_add_pinterest_columns.py raises SyntaxError at line 1; actual offline Alembic planner fails. Parsed-only single head is not a valid full graph.

Evidence: migration-graph.json; backend-audit.xml; test_lineage_planner_never_treats_old_parent_as_tv_only.

Remediation: Refer to the owning Pinterest/migration workstream for a reviewed canonical graph repair; do not edit it in TV scope.

Responsible role: Pinterest and migration owners. Dependencies/approval: Explicit protected-workstream scope and provenance approval.

Required verification: All revision files parse and Alembic graph loads; approved single-head/merge ancestry and installed-revision evidence.

### P1-06 — PostgreSQL migration, concurrency and rollback not qualified

**Severity: P1.** Nine PostgreSQL-dependent cases are skipped; SQLite round trips and offline DDL are not PostgreSQL transactional or lock evidence.

Evidence: backend-audit.xml; migration-test-results.json; Phase 46 report.

Remediation: Run representative full-chain upgrade, retain-schema app rollback, empty-only guarded downgrade/reapply and concurrency on an approved isolated PostgreSQL target.

Responsible role: Database owner. Dependencies/approval: P1-04 and P1-05; approved synthetic baseline and migration scope.

Required verification: Schema/FK/index comparisons, movie/account sentinels, transactional failure and row/advisory-lock evidence.

### P1-07 — Backup/restore and recovery acceptance absent

**Severity: P1.** No current owner-verified protected backup or independently restored recovery target was inspected or qualified.

Evidence: Phase 39 release-gate matrix; prior recovery holds.

Remediation: Have the recovery authority approve and test protected backup/restore against a safe independent target; do not infer safety from a runbook.

Responsible role: Production database and recovery authority. Dependencies/approval: Separate protected recovery scope and safe target.

Required verification: Timestamped backup identity, restore integrity, zero-loss checks, recovery objectives and authorized sign-off.

### P1-08 — Shared-workstream integration/provenance holds remain

**Severity: P1.** Auth migration ancestors and shared Celery/Pinterest/authentication drift holds are not cleared by unchanged files or local tests.

Evidence: Phase 24/25/26/39 reports; s01a2026series -> c15a2026auth -> c14a2026auth lineage.

Remediation: Obtain owner reconciliation of exact dependency closure and shared-worker changes; no TV-side modification of protected files.

Responsible role: Affected workstream owners. Dependencies/approval: Stable candidate identities, explicit cross-owner approvals.

Required verification: Approved migration ancestry, feature-off compatibility and dedicated queue wiring without movie-worker impact.

### P1-09 — Real TV data rights, mappings and freshness unqualified

**Severity: P1.** TMDB metadata/provider paths, provenance and reconciliation exist, but no current project permissions or real-catalogue/source coverage acceptance is supplied.

Evidence: series_ingestion.py; series_metadata.py; series_availability.py; Phase 39/46 reports.

Remediation: Approve licensed metadata/artwork/provider use, scoped mapping and refresh policy; qualify staged real data only in the authorized environment.

Responsible role: Content/source owner. Dependencies/approval: Provider permission and quota policy; P1-04.

Required verification: Country/provider/offer-type accuracy, identity duplicates, source conflict/outage behavior and permitted retention.

### P1-10 — Operational release package not qualified

**Severity: P1.** Dedicated QA image/bootstrap package is inactive; target PostgreSQL load, shared quota, cache/proxy behavior, readiness/alerts and production resource impact lack current evidence.

Evidence: Phase 34 package; series_jobs.py; series_tasks.py; /health source; Phase 39/46 reports.

Remediation: Prepare pinned images, startup/bootstrap/dependency closure, dedicated queue and capacity budget, functional health/alerts, safe app rollback and exact release manifest.

Responsible role: Operations and performance owners. Dependencies/approval: P1-03/04/06/08/09; separately approved runtime/load scope.

Required verification: Target measurements, DB/Redis/provider failure recovery, telemetry and queue isolation; owner release decision remains separate.

### P2-01 — Nested response robustness coverage is incomplete

**Severity: P2.** Page envelope validation exists, but detail availability/credits/images remain loosely typed dicts; no new nested-payload crash is demonstrated.

Evidence: app/schemas/series.py; frontend/src/features/tv/api.js; Phase 39 backlog.

Remediation: Add bounded malformed nested-response fixtures and fix only demonstrated failures.

Responsible role: TV frontend/API owner. Dependencies/approval: Local synthetic development.

Required verification: Recoverable error/no stale-data behavior for malformed nested payloads.

### P2-02 — Cursor and cache guarantees need explicit documentation

**Severity: P2.** Series cursors are base64 JSON with unkeyed SHA-256 scope binding, not authenticated tokens; public max-age=60 and client no-store do not establish proxy correctness.

Evidence: series_repository.py cursor_encode/cursor_decode/binding_for; series_public.py require_series; tv api.js.

Remediation: Document that cursors are seek state, never authorization; evaluate keyed tokens only if required. Qualify cache-key/country variation in runtime security/operations checks.

Responsible role: API/security owner. Dependencies/approval: Contract decision; runtime cache work under P1-10.

Required verification: Tamper/filter/user isolation and cache tests; no claim that unsigned cursors alone bypass server authorization.

### P2-03 — Private TV UI is deliberately unqualified/off

**Severity: P2.** Watchlist/progress endpoints and synthetic user isolation pass, but account UI/native/recovery integration is not release-qualified.

Evidence: series_account.py; feature flags; security-test-subset.json; Phase 48 account flag off.

Remediation: Keep SERIES_ACCOUNT_ENABLED and VITE_ENABLE_TV_ACCOUNT off for the public candidate; qualify privately only under separate scope.

Responsible role: Account/authentication owners. Dependencies/approval: P1-03/07/08 and explicit private-feature scope.

Required verification: End-to-end real-policy admission, account switching and concurrency; never bypass recovery.

### P2-04 — Movie Expired formally deferred

**Severity: P2.** No authoritative permitted source/receipt passed Phase 46; absence and past release dates cannot prove expiration.

Evidence: Phase 44/45/46 reports; discovery_availability.py; movie expiry regression suites.

Remediation: Keep movie Expired disabled and explicit API rejection. Do not reopen source research without new qualified evidence and scope.

Responsible role: Product and data-source owner. Dependencies/approval: Only future independently qualified authoritative evidence.

Required verification: Any future activation needs licensed scoped end/timezone receipts, negative tests and separate approval.

## Protection, modified files and next phase

The task-opening baseline compares **8,698 existing paths**: **0 changed, 0 missing**, recorded in `ops/tv-series-phase49/protection.json`. This is the bounded retained/source baseline, not a claim to have monitored all concurrent actors. Application/frontend/backend, Pinterest, shared Celery, authentication/recovery, migrations, production Docker/environment and historical evidence files were unchanged by this task. No production credentials or data were accessed, no production services were restarted and no Docker/migration/deployment command was issued against production. Only synthetic in-memory SQLite schema operations ran.

New files only: this report and `ops/tv-series-phase49/` baseline/protection, copied isolated test runners/configuration, audit characterization tests, findings/graph/security/migration ledgers and generated local test evidence/scratch. The audit did not repair the protected migration or alter the availability implementation. `findings.json` is the machine-readable severity register; test commands and limits are in the new README.

**Recommended Phase 50: evidence-consistent TV availability projections.** This is the highest-value safe local development task: reproduce P1-01 with failing correctness assertions, define current versus historical offer semantics consistently across provider-only discovery and series/season/episode detail, apply a scoped fix, and retain strict country/provider/effective-window/decision checks. Preserve observation history, public/private boundaries, existing movie behavior and disabled movie expiry. Add expired, rejected, incomplete, future, override, inactive-provider and conflicting-offer negatives plus frontend truthful-detail regressions using synthetic fixtures. No protected migration, provisioning or live source access is needed for this local phase.

In parallel only when explicitly scoped by the owner, refer P1-05 to the protected migration owner and obtain independent review/human acceptance planning. Do not expand features or reopen the closed expiry-source search to avoid the release gates. Infrastructure, protected-workstream repairs, backup/restore operations and deployment each require their own exact approvals. Native Narrator BLOCKED; production UNCHANGED; deployment NO-GO.
