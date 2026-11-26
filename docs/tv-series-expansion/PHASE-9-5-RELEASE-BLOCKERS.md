# Phase 9.5 — single release blocker register

24 October 2026, Asia/Singapore. **Phase 9.5 preparation complete; production unchanged by this task. Code-only deployment NO-GO. Full TV activation NO-GO. All holds preserved.**

Evidence: `ops/tv-series-phase9-5-20261024/`; prior Phase 9 evidence is reused, not overwritten. No application, authentication, migration, configuration, candidate or image changes.

Statuses below do not confer approval. Responsible owners are unassigned unless explicitly supplied; required role is not an invented person. JSON register contains the same fields. RESOLVED observations must be refreshed at a later authorized window.

## R01 — Current production revision/schema and image provenance

- **Severity:** CRITICAL
- **Component:** PostgreSQL/release baseline
- **Required Evidence:** Fresh read-only revision, schema, images and source fingerprints
- **Current Evidence:** fresh-validation.json: c13a2026dream, 88 tables; schema/inventory match Phase 9; seven protected container identities unchanged
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Release operator
- **Proposed Resolution:** Preserve current evidence; repeat at cutover if later approved
- **Validation Requirements:** Require exact unchanged installed revision/source/config at authorized window
- **Status:** RESOLVED
- **Blocks:** Both: prerequisite satisfied at this observation only

## R02 — Historical e95 absent-archive replay failure

- **Severity:** HIGH
- **Component:** Historical Alembic replay
- **Required Evidence:** Approved exact amendment and archive-present/absent/full-history tests
- **Current Evidence:** Phase 8.5 report PASS; approved file hash aee70d7863aae8e2e3587bb152ffa18373fcd934b29a2be3ee7df8583d3b27d3 preserved
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Migration maintainer
- **Proposed Resolution:** No further historical edit; retain old/new checksums and loss warnings
- **Validation Requirements:** Retain Phase 8.5 evidence; no rerun without changed assumptions
- **Status:** RESOLVED
- **Blocks:** Both: local replay prerequisite satisfied; e95/f1 not pending from c13

## R03 — Global authentication recovery coupling persists with TV flags OFF

- **Severity:** CRITICAL
- **Component:** Auth/API/WebSocket
- **Required Evidence:** Qualified independent authority, durable acknowledgement/recovery and security-workstream approval
- **Current Evidence:** Phase 9 real gate: login/admin 503, WS1008 without authority; five test failures/two errors remain quarantined
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Authentication security owner
- **Proposed Resolution:** Resolve via separately authorized security workstream; do not modify held auth here
- **Validation Requirements:** Actual positive user/admin/expiry/revocation/WS replacement and rollback against exact secure images
- **Status:** BLOCKED — TECHNICAL
- **Blocks:** Both code deployment and activation, including OFF-code option

## R04 — Pending migrations include held c14/c15; current startup auto-upgrades head

- **Severity:** CRITICAL
- **Component:** Migration/entrypoint
- **Required Evidence:** Approved explicit reachable chain and reviewed launch process
- **Current Evidence:** c13 → c14a2026auth → c15a2026auth → s01a2026series; current-schema QA passes but prerequisite holds remain
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Security and migration release owners
- **Proposed Resolution:** Approve/reconcile dependencies and prevent unreviewed automatic migration; no reparent/stamp
- **Validation Requirements:** Fresh protected full-data rehearsal plus explicit approved launch/migration receipts
- **Status:** BLOCKED — TECHNICAL
- **Blocks:** Both

## R05 — Frozen integration snapshot is not independent production-configured release

- **Severity:** HIGH
- **Component:** API/frontend/worker packaging
- **Required Evidence:** Clean approved scope, production configuration, pinned available images and runtime qualification
- **Current Evidence:** Phase 9 full integration contains held auth; QA frontend blanks analytics; current Compose lacks TV build args
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Release packaging owner
- **Proposed Resolution:** Prepare reconciled production-configured artifacts only after scope/security decisions; frozen candidate stays unchanged
- **Validation Requirements:** Source diff, flags OFF, exact images, secure baseline compatibility, relevant changed tests
- **Status:** BLOCKED — TECHNICAL
- **Blocks:** Both

## R06 — Current full protected production backup and no-loss security recovery unqualified

- **Severity:** CRITICAL
- **Component:** Backup/PostgreSQL/checkpoint
- **Required Evidence:** Protected full-data backup integrity, retention, restore rehearsal; <=15min RPO preferred <=5min and no acknowledged revocation loss
- **Current Evidence:** Schema-only actual restore and synthetic full restores PASS; archive_mode OFF, no synchronous standby/replication senders; no independent durability proof
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Database recovery and security owners
- **Proposed Resolution:** Supply/qualify real protected backup/WAL/checkpoint failure domains; do not overwrite backups
- **Validation Requirements:** Actual isolated full-data restore, chain rehearsal, WAL continuity and security reconciliation receipts
- **Status:** BLOCKED — TECHNICAL
- **Blocks:** Both

## R07 — Application rollback pair/retention and partial migration recovery not qualified

- **Severity:** CRITICAL
- **Component:** Rollback/images/DB recovery
- **Required Evidence:** Compatible pinned secure forward/rollback pair, registry retention, accepted archive/index recovery procedures
- **Current Evidence:** Current production API is older ungated; e95 downgrade loses archive rows; f1 can commit indexes before failure
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Rollback and database recovery owners
- **Proposed Resolution:** Retain additive data/security; qualify secure images and recovery decision points
- **Validation Requirements:** No revoked session revival; old/new assets; failure/unknown-outcome journal; partial-index catalog review
- **Status:** BLOCKED — TECHNICAL
- **Blocks:** Both

## R08 — Commercial TV metadata/artwork/provider rights not established

- **Severity:** CRITICAL
- **Component:** TV data and publication
- **Required Evidence:** Dated applicable commercial rights register, scope/territory/retention and attribution approval
- **Current Evidence:** Repeated repository paths-only review finds unresolved reviews/capability, not an independently verified applicable grant
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Project owner and rights custodian
- **Proposed Resolution:** Supply non-secret agreement references; keep live ingestion and new artwork unpublished
- **Validation Requirements:** Human rights review plus actual approved attribution and permitted representative dataset
- **Status:** BLOCKED — EXTERNAL APPROVAL
- **Blocks:** Public activation, metadata ingestion, artwork/availability publication; not a pure OFF-code install rights gate

## R09 — Real reviewed publishable data and controlled publication workflow missing

- **Severity:** HIGH
- **Component:** Content/admin operations
- **Required Evidence:** Permitted real catalogue, source provenance, visibility/classification/provider review and approved publication procedure
- **Current Evidence:** Only synthetic pilot is qualified; imports DRAFT; TV admin management is not implemented
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Content publication owner
- **Proposed Resolution:** Approve actual data and controlled existing importer/review process; no synthetic production substitution
- **Validation Requirements:** Scoped data manifest, rights/provenance, anime/web review, truthful dates/country offers and publication audit
- **Status:** BLOCKED — TECHNICAL
- **Blocks:** Full public activation; not OFF-code deployment

## R10 — Manual Safari/VoiceOver/keyboard accessibility acceptance missing

- **Severity:** HIGH
- **Component:** Shared header and TV UI
- **Required Evidence:** Dated qualified target-device/AT checklist with reviewer and outcomes
- **Current Evidence:** Automated Chromium/WebKit current reflow/focus/motion PASS; native WebKit full-link Tab blocked, no real AT session
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Accessibility acceptance owner
- **Proposed Resolution:** Execute manual checklist below on approved isolated target; never count WebKit automation as Safari/VoiceOver
- **Validation Requirements:** macOS/iOS Safari, VoiceOver, full keyboard, focus order/visibility, text scaling and reduced motion
- **Status:** BLOCKED — EXTERNAL APPROVAL
- **Blocks:** Full activation; shared-header changed-baseline acceptance also applies to candidate code deployment

## R11 — Initial shared-context poster-fault timeout lacks root cause

- **Severity:** MEDIUM
- **Component:** TV browser qualification
- **Required Evidence:** Evidence explaining shared-context differential or independently accepted scoped test disposition
- **Current Evidence:** Fresh-context actual image abort/fallback PASS; initial shared-context WebKit timeout retained
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Frontend QA owner
- **Proposed Resolution:** Investigate only this differential when evidence/reviewer available; no assumed cache cause
- **Validation Requirements:** Record request completion/failure, image state, event timing and repeatability without network escape
- **Status:** BLOCKED — TECHNICAL
- **Blocks:** TV feature activation; not OFF code while TV cannot render

## R12 — Public-edge deployment acceptance not established

- **Severity:** HIGH
- **Component:** Cloudflare/HTTP operational checks
- **Required Evidence:** Authorized public browser/edge evidence and expected status behavior
- **Current Evidence:** Fresh apex and www HEAD return HTTP403 with cloudflare header; origin health200 from Phase9; no protection bypass
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Site/Cloudflare operations owner
- **Proposed Resolution:** Review authorized edge logs/browser evidence and intended HEAD policy; do not infer downtime or purge/bypass protections
- **Validation Requirements:** Expected public routes, deep links, caches and old/new clients on approved deployment path
- **Status:** BLOCKED — OPERATIONAL
- **Blocks:** Both

## R13 — Operators, rollback/recovery/monitoring owners and SGT window unconfirmed

- **Severity:** CRITICAL
- **Component:** Release coordination
- **Required Evidence:** Named accountable roles/contacts, explicit SGT start/end, acknowledgements and no conflict evidence
- **Current Evidence:** Historical coordination and latest owner reply provide no names/window/clearance; no holds removed
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Project owner
- **Proposed Resolution:** Complete approval form; no window selection or cross-chat messaging without instructions
- **Validation Requirements:** Release, rollback, DB recovery, monitoring owners; Chess/Games, OTT, Journey, Instagram and auth acknowledgements
- **Status:** BLOCKED — OPERATIONAL
- **Blocks:** Both

## R14 — Production monitoring thresholds and recovery authority not approved

- **Severity:** HIGH
- **Component:** Operations/acceptance
- **Required Evidence:** Approved numeric performance/error/resource baselines, duration, triggers and decision authority
- **Current Evidence:** Only bounded synthetic metrics/point-in-time headroom; no production SLO/peak acceptance
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Monitoring and rollback owners
- **Proposed Resolution:** Set thresholds from approved baseline before window; do not invent latency budgets
- **Validation Requirements:** Zero accepted security/data violations; owner-approved error/latency/lock/restart thresholds and journal reconciliation
- **Status:** BLOCKED — OPERATIONAL
- **Blocks:** Both

## R15 — Successful private TV/admin activation remains unqualified

- **Severity:** CRITICAL
- **Component:** Private and administrative TV
- **Required Evidence:** Trusted real session/authorization/privacy workflows and implemented approved admin scope
- **Current Evidence:** Watchlist/progress fixtures PASS but external admission substituted; positive real flows blocked; TV admin management absent
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Security and product owners
- **Proposed Resolution:** Keep private/admin TV OFF; exclude admin TV from read-only MVP unless separately implemented/qualified
- **Validation Requirements:** Real ownership/CSRF/expiry/reconnect/no-store and reviewed retention/erasure, server admin permission
- **Status:** BLOCKED — TECHNICAL
- **Blocks:** Private/admin activation only; not a separate OFF-code or anonymous-public permission if R03 resolved

## R16 — Automation and indexed SEO are excluded, not silently approved

- **Severity:** MEDIUM
- **Component:** Ingestion workers/crawler/SEO
- **Required Evidence:** Separate scope approval before schedules or indexing
- **Current Evidence:** Sources/schedules OFF; noindex retained; combined provider quota and crawler parity not qualified
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Product/source/SEO owners
- **Proposed Resolution:** Keep automation and indexing outside initial OFF-code/read-only proposal; review separately if requested
- **Validation Requirements:** No source worker/beat activation; noindex parity; later provider budget/crawler/sitemap tests if scope expands
- **Status:** NOT APPLICABLE, with justification
- **Blocks:** Not applicable to OFF-code and nonindexed read-only scope while explicitly excluded; blocks automation/indexing if included

## R17 — Separate production execution authorization absent

- **Severity:** CRITICAL
- **Component:** Deployment authorization
- **Required Evidence:** Explicit approval bound to final cleared scope, images, chain, window and rollback
- **Current Evidence:** Current instructions prohibit deployment/activation/hold removal
- **Responsible Owner:** NOT DESIGNATED
- **Required Owner Role:** Project owner
- **Proposed Resolution:** Request execution only after all applicable gates pass
- **Validation Requirements:** Exact artifact and preflight binding; approval does not bypass any failed gate
- **Status:** BLOCKED — EXTERNAL APPROVAL
- **Blocks:** Both

