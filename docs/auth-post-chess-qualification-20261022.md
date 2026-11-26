# PostgreSQL-authoritative authentication: post-Chess qualification

22 October 2026, Singapore time. **Final decision: NO-GO for production execution and for unblocking the Journey deployment.** This is a separate authentication qualification. No production deployment, migration, reset, database write, container restart, Redis configuration change, media operation, advertising activation or game/source modification occurred.

Evidence is under `ops/auth-post-chess-qualification-20261022/`. `readiness-gate.json` remains NO_GO with production authorization false; `COMMANDS.md` contains guarded, review-only execution/rollback steps. The requested reports plus the later final-migration, private-admission and Chess reconciliation evidence were reviewed. Earlier Chess authorization/maintenance holds are not authentication execution approval.

## Production reconciliation and compatibility

The live frontend remains the successful Chess image **`sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`**, container `2b1916a56a257438b958bef7f30529110efb1a0a8d79392a9997beadb2370ac1`, healthy with zero restarts. The API remains original image **`sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`**. Production revision is still `c13a2026dream`; `auth_sessions` is absent. The new authentication system has not been silently deployed.

`closing-reconciliation.json` matches **all 52 original post-Chess container identities, images, statuses, start/restart counts and configuration/mount/network fingerprints**. Production API source **220/220 files** matches its retained baseline; all **26 frozen Journey artifact hashes** are unchanged. All eight reviewed local auth/migration source hashes match the new immutable candidates. No production media files were mounted in QA or copied. Normal site activity was not frozen and a complete live database-row/media-file comparison is not claimed.

`chess-compatibility.json` passed a mobile 390×844 browser check using the actual public deployed frontend entry bytes and a separate real candidate API/PostgreSQL/Redis stack: normal sign-in, e2–e4 move, security-fixed API rollback, preserved cookie/board/room state, reconnect and logout/replay 401. All game/API/WebSocket mutations went to synthetic QA; production access was static GETs only. This is genuine served-frontend/protocol compatibility, not a production-account or real-player match test.

## Source/image reconciliation

The earlier durable-image pins contained WebSocket wrapper hash `4bbf55582d93ad07777e86d79afef7ed5290fd4270386c32ebe3aa9fa2a6df52`; the separately reviewed and tested lifecycle repair is hash `a5a6d1334951c61bfc3b341f8feef19d3499859d80ed38660a140de068ec70f0`. That difference was explicit, not overwritten or attributed to another session.

Two new **local-only auth image candidates** add exactly that wrapper file to the prior immutable forward/recovery images, with no dirty-checkout application rebuild, dependency installation, frontend or game-code edit. `images.json` proves all eight security/migration modules agree with current reviewed source in both images, inherited configuration is unchanged, and existing base layers are preserved with one COPY layer:

- Forward: **`sha256:9e857e78d060eb7142a0c4dd75d631de903270e6d3f3d7f2e605d21440f37aae`**.
- Security-fixed recovery: **`sha256:a0d46c42db8b3beeddfb492ff0ae726fc09498e9fa9c458694fe254b49f481ba`**.

These pass the security/source checks below but **fail the requested load qualification**. They are not production-approved or registry-published artifacts. Original, privacy-only Journey and Redis-authoritative images are forbidden authentication rollback targets.

## Migration, fresh backup and rollback

The additive migration is unchanged: `c14a2026auth`, parent `c13a2026dream`. It creates one WAL-logged seven-column session table, primary-key hash lookup and a valid/ready expiry index. Required fields are NOT NULL; revocation timestamp is nullable. No foreign key is intentional so account deletion cannot erase security evidence. Format/kind/generation invariants are enforced by internal application issuance/validation, **not additional database CHECK constraints**. No business-table backfill, Redis import, autocommit/concurrent index build or unrelated migration chain is present.

The latest fresh, private, Git-ignored archive is:

`backups/auth-post-chess-qualification-20261022/ott-tracker-20261022T065720Z.dump`

- Snapshot: **22 October 2026, 14:57:20 SGT**.
- Size: **162,095,174 bytes**.
- SHA-256: **`7e19795147b6d026ad26ab9892a804e165fbfe90c34b0ec3f24f6a861dc653f1`**.
- Fresh isolated restore: **70.98 seconds**, exit 0; targeted upgrade: **1.16 seconds** including command startup.
- Backup directory ACL: inheritance disabled, current user and SYSTEM only; no production credentials or real media mounted in QA.

Dump and production table hashes used the same exported REPEATABLE READ READ ONLY snapshot. All **88 restored public tables** matched the snapshot. After migration, **87 existing business tables remained content-identical**; only `alembic_version` changed and the new empty table was added (89 total). The tested migration bytes are identical in the prior migration image and the new candidates.

Injected failure after CREATE TABLE rolled the DDL back and retained the parent revision. Repeat upgrade was a no-op. Real `downgrade c13a2026dream` was refused, preserving the ledger/schema/content. There is no approved schema/data rollback: application recovery retains the installed ledger and current generation. No production migration ran.

At final evidence sealing, snapshot age was **12 minutes 20 seconds**: **PASS against the 15-minute maximum; preferred five-minute age was not met at sealing**. `readiness-gate.json` records the observation time/age; this is not a continuously refreshed backup or a future-window guarantee. Any eventual approved execution must refresh/restore-verify its backup and recheck age immediately before use.

These logical archives exclude cluster role/global ownership restoration, offsite durability, media and Redis backup coverage. A consistent logical dump is supported by [PostgreSQL's pg_dump documentation](https://www.postgresql.org/docs/16/app-pgdump.html); archive age alone does not establish zero-loss revocation recovery.

## Critical recovery-policy gate: FAIL

Read-only production inspection found primary mode, `fsync=on`, `synchronous_commit=on`, `full_page_writes=on`, and `wal_level=replica`. However **`archive_mode=off`, archive command unconfigured, archived WAL count zero, archive timeout zero and replication peer count zero**. No production PITR/offsite synchronous durability or equivalent independently retained revocation mechanism was established. No infrastructure setting was changed.

The application commits logout to the current primary before acknowledging it and uses no positive Redis auth cache. This protects current-primary crash recovery and stale Redis restoration. It does **not** recover logout information absent from an older PostgreSQL backup. The deliberate same-generation stale-PostgreSQL negative control still revives previously revoked fixture cookies. This is a security boundary and forbidden recovery path, not a passing disaster-recovery option.

Fresh external epoch plus private UDS admission rejects those old cookies in isolation. The six planner tests reject missing/unreviewed/reused history and preserve one epoch across private/TCP/rollback. But a local review flag/plan is not an independently retained production epoch authority or enforced recovery executor. No production epoch journal/fence was installed. Rotating an epoch can preserve old-cookie denial but does not reconstruct lost revocation audit rows. **The user's requirement that no acknowledged revocation be lost is not certified.**

Required remediation: qualify zero-loss durable recovery (for example an appropriate synchronously durable WAL/authority design), accepted storage/failure assumptions and a controlled admission fence with independent epoch history. Keep all workers/sockets closed during uncertain/stale recovery; never reopen under a reused generation. [PostgreSQL WAL/durability settings](https://www.postgresql.org/docs/16/runtime-config-wal.html) document settings; the production observations above, not documentation alone, determine this failed gate.

## Security, lifecycle and reset policy

- **216 regression tests passed on each new image** (432 total executions), covering user/admin login/logout, password/signature/role protection, durable authority, games/Chess regressions and current socket lifecycle repairs. Each run has 24 existing framework deprecation warnings. Tests used network-none containers, SQLite/synthetic stores and read-only test inputs; no full-repository test claim is made.
- **249 lifecycle expectations passed**, including the deliberate vulnerable controls. Of these **28 checks** verify private UDS acceptance with TCP refused on forward and recovery. Actual stale Redis RDB recovery cannot override the PostgreSQL ledger; revoked cookies stay denied across API replacement, two workers, Redis recovery, current PostgreSQL restore/crash recovery and pinned image-only rollback.
- PostgreSQL authority loss denies HTTP/WS authentication; failed persistence returns 503 without false logout success; the synthetic held socket closes with 1008. Valid sessions recover when current primary authority recovers. Availability is not guaranteed while dependencies are unavailable.
- **Redis outage semantics are explicit:** authentication remains valid when the PostgreSQL authority is verifiably healthy; Redis is not the authority. Room transport remains Redis-dependent. This is not an auth bypass, but it is **not “deny all authentication whenever Redis is down.”** If that literal behavior is a requirement, it is not met by this reviewed architecture. It must not be reported as such.

Proposed initial cutover generation remains `otttracker-auth-reset-20261021-v1` on every new worker and the recovery target. The empty allowlist plus generation denies all historical Redis-only user, role-admin and legacy-admin sessions; unreliable historical logout evidence is not imported. Do not delete Redis keys, mass-update users, rotate passwords/signing secrets or invalidate unrelated verification/reset links. Historical logout exposure cannot be safely narrowed to a proven account subset; safe reset is bounded by the pre-cutover boundary.

All pre-cutover users/admins sign in again; independently valid new ledger sessions survive routine replacement/qualified image rollback. Old API workers and sockets must be retired before reopening. Timed games may continue counting during the interruption, so no zero-interruption claim is appropriate. Reset was **not executed**.

## Requested mixed-load qualification: FAIL

One API process capped at **2 CPUs/1 GiB**, PostgreSQL **1 CPU/512 MiB**, Redis **0.25 CPU/128 MiB**, client **0.5 CPU/384 MiB**. All use synthetic accounts/rooms. No password, signature, cookie, revocation or rate-limit protections were disabled. Failed-password attempts produced 401 and subsequent 429. Sign-ins used actual password verification; successful-session traffic, sign-in bursts, logout, authoritative expiry, replay denial and reconnect were mixed. A separate synthetic source IP represented the failed-password actor so its IP quota did not silently disable valid-client measurements.

Predeclared steady-traffic acceptance remained p95 below 500 ms, adequate delivered samples and no unexpected errors. Sign-in burst success, stable connections and security outcomes were separately measured. **Opening the requested socket count is not sustaining it.**

- **64 sockets / 32 simultaneous sign-ins: FAIL.** Opened 64; sign-ins 17×200 / 15×503. WebSocket p50/p95/p99 **254.87/855.28/855.68 ms**; HTTP **6.72/42.06/251.36 ms**; sign-in **3189.39/3817.65/3818.03 ms**. All 64 original sockets closed unexpectedly; one protected HTTP request returned 401 during load. 709 PING samples, 474 HTTP samples; maximum measured QA DB connections 21.
- **Required minimum 128 sockets / 32 sign-ins: FAIL.** Opened 128; sign-ins 28×200 / 4×503. WebSocket **883.09/1951.18/1968.49 ms**; HTTP **6.40/36.62/89.39 ms**; sign-in **2946.18/3741.14/3745.23 ms**. All 128 original sockets closed unexpectedly; one protected HTTP 401. 768 PING / 1,083 HTTP samples; maximum QA DB connections 21.
- **Stress 256 sockets / 64 sign-ins: FAIL.** Opened 256; sign-ins 35×200 / 29×503. WebSocket **1636.74/1739.53/1755.07 ms**; HTTP **6.25/35.27/47.94 ms**; sign-in **5600.36/7950.48/7955.51 ms**. All 256 original sockets closed unexpectedly. 1,022 PING / 1,007 HTTP samples; maximum QA DB connections 21.
- **Smaller mixed control, 16 sockets / eight sign-ins: PASS for 30.46 seconds.** Eight successful sign-ins, zero unexpected errors, four intended logout/expiry closures, replay/reconnect denial and fresh reconnect pass. WebSocket **13.59/209.68/1101.49 ms**; HTTP **6.06/19.88/98.61 ms**; sign-in **645.87/679.08/679.08 ms**. 764 PING / 547 HTTP samples. The p99 spike is retained; the criterion was p95, not a claim of a low p99.

Failed sign-in proportions were **46.9%, 12.5%, 45.3%** at the three requested tiers. The probe's aggregate error ratios (6.58%, 7.06%, 13.62%) mix failed sign-ins, unexpected closes and protected-request failures; they are **not pure HTTP error rates**. Full counters, p50/p95/p99 authority/query latency and before/after resource samples are in the capacity receipts. Delivered WebSocket samples came largely before closure and are not a sustained-throughput certification. After-tier API memory samples were approximately 83–155 MiB; those are not peak memory/CPU measurements.

The passing control is the **highest passing mixed point measured here**, not a mathematically determined sustainable maximum or production ceiling. No requested minimum or endurance/max-capacity certification is achieved. Targets are not relabelled as achieved based on opening connections or prior 64-socket PING-only tests.

A likely investigation area is request-session database connection occupancy during concurrent password verification/issuance: the request account transaction retains a connection while durable issuance needs its own transaction and the bounded authority can time out. The observed 21 QA connections does not indicate global PostgreSQL max-connections exhaustion. This is a source-informed hypothesis, not a conclusively profiled root cause. Profile pool wait, executor saturation, hashing CPU and guard deadlines in isolation before selecting remediation. Do not widen timeouts, bypass validation or weaken password/rate limits merely to make load tests pass.

## Current resources, conflicts and maintenance window

Production opening/closing dependency probes passed: API 200, Redis PING, read-only primary PostgreSQL. Closing connections were **19/100**, Docker **8 CPUs / 9.71 GiB RAM**, approximately **5.42 GiB available VM RAM**. The configured API pool defaults permit 15 connections per process; topology is one serving API. Actual production peak/authenticated load and a sign-in storm were not measured by injecting traffic into production.

Read-only observations repeatedly found **one stored `PLAYING` room**. Stored state alone does not prove a currently connected player, but it is not safe to interrupt it or assume abandonment. No uncompleted future/current entry was found in the application's `maintenance_windows` table; this is not a global game-event/calendar certificate.

Codex inventory lists this chat as the only active visible OTTTracker Codex chat. Other relevant chats, including **“Add OTTTracker Games section”**, **“Reconcile September 2026 OTT Movies”**, **“Investigate Instagram OAuth failure”**, **“Deploy OTTTracker SEO fixes”** and others, were `notLoaded`, not independently confirmed as held. `codex-activity.json` retains the full relevant returned inventory. Local process inspection found no matching deployment/migration command; production query inspection found no active migration query or lock waiter. These snapshots do not establish exclusive ownership, an external scheduler hold or future inactivity. No other chat was messaged or interrupted.

**No evidence-backed safe fixed maintenance time can be recommended yet.** There is a stored playing match, no authenticated hourly peak history, no certified cross-project/event hold, and technical gates fail. The earlier Chess hold applied to Chess only. Recommend the first staffed Singapore-time window booked **after remediation**, after operators confirm ownership across Chess/Games/OTT corrections/Journey/Instagram and observe no active games over the agreed drain interval; reserve recovery time and repeat fresh backup/health/load-bound checks. A proposed clock time without those facts would be fabricated assurance.

## Isolation failures and evidence integrity

The initial QA restore raced PostgreSQL's temporary initialization server: Unix-socket readiness was true just before that server shut down. Only the QA readiness check was changed to TCP readiness, and fresh full backup/restore/migration checks then passed. The first load harness duplicated the Origin header and failed handshakes; that receipt is retained and excluded from the requested corrected-load measurements. The first mobile compatibility attempt lacked a touch-enabled browser context; it was corrected locally and the full check passed. No application/security gate was suppressed to correct these harness errors.

Corrected stress tiers still fail. Their `allPass=false` is authoritative even though the inherited capacity harness can exit zero after recording failed tiers. Executed stress-source snapshots are retained; later source changes centralize the QA hostname and parameterize the smaller control, not the recorded target results. A missing or failed sample is not counted as passing.

## Exact changes and next approval boundary

No existing application, migration-source, test-source, Chess, Journey, Compose or infrastructure file was edited. Changes are **this new report**, new local scripts/copies/staged tests/probes/logs/overrides/manifests under `ops/auth-post-chess-qualification-20261022/`, private ignored backups under its corresponding `backups/` directory, and the two auth-only local image overlays plus local base aliases. `manifest.json` binds the new review artifacts. No source patch beyond the already-qualified wrapper was introduced.

Remaining mandatory actions: remediate and requalify mixed 128/32 capacity (and report 256/64 stress honestly); qualify zero-loss acknowledged-revocation recovery/PITR or equivalent with independent admission/epoch control; confirm operator-account/private-to-TCP procedure, accepted backup freshness/retention and exclusive window/game holds; then refresh scope/configuration/drift and request **separate explicit approval for additive migration, bounded reauthentication, API replacement and pinned image-only rollback**. Journey GA4 receipt/property, privacy/legal and publisher/ad-activation gates remain separate and open. Its old frontend image must not be deployed over Chess without rebase/requalification.

**Stop: no production execution is authorized or performed.** Unresolved gates cannot be bypassed by a general deployment approval. Next actionable work is local capacity/recovery remediation, not production cutover.
