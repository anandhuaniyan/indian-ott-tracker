# Phase 9 — final preflight

24 October 2026, Asia/Singapore. **Production NO-GO. Read-only production inspection and isolated QA only; no production execution authorization. All existing holds preserved.**

Evidence directory: `ops/tv-series-phase9-20261024/`. PASS is scoped evidence, not permission. BLOCKED requires a missing dependency/approval; NOT TESTED is not a pass.

## Starting state and scope

Reviewed all 14 existing reports/designs under this directory, the approved compatibility proposal and `ops/tv-series-migration-compatibility-20261024/VALIDATION-REPORT.md`, actual runtime/Compose/Docker/Nginx source, local migration graph, default feature switches, recovery admission and historical coordination. `baseline.json` records their hashes/headings and **679 existing protected files**, Git HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`, and **174188 expanded dirty status lines**. Git warned about inaccessible historical temporary directories; status is not claimed exhaustive there. No destructive Git or broad staging operation occurred.

**No existing application, test, migration, frontend, Compose or infrastructure file changed during Phase 9.** The previously approved e95 amendment and Phase 8 header fix remain intact. New files are the eight Phase 9 reports and owned QA/review artifacts. `scope-check.json` verifies all 679 captured existing files unchanged. No Journey work, Chess recovery, live metadata collection, media operation or source schedule was resumed.

## Current production observations

Bounded observations: `2026-10-24T09:40:34.173645+00:00` to `2026-10-24T09:53:07.164792+00:00`. Seven OTTTracker container identities/image IDs/start times/mounts/restart counts and schema metadata match between these samples (`production-initial.json`, `production-closing.json`). This is not a guarantee against future/outside changes or a row-by-row live-data comparison. Production queries used explicit BEGIN READ ONLY, timeouts and metadata/aggregates; no account/session/content rows were copied.

- Installed revision **c13a2026dream**, 88 public tables; no series tables or archive table observed. Local single head is **s01a2026series**.
- Pending chain: **c14a2026auth → c15a2026auth → s01a2026series**. Both authentication predecessors remain held. e95/f1 are already ancestors, not pending production operations.
- Current API image `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; current frontend `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`. References are mutable Compose build names; image IDs are recorded separately. No frontend recovery/change was attempted.
- PostgreSQL 16.14 (Debian 16.14-1.pgdg13+1), approximately 2,029,763,607 database bytes; max_connections 100. Sample: 12 idle/one active connection (the observer), zero waiting locks and zero sampled active migration queries. These are not peak-traffic capacity limits.
- WAL archive_mode OFF, no synchronous standby configured and zero replication senders. A nonempty archive-command setting does not establish functioning archiving while archive_mode is OFF.
- All inspected AUTH_RECOVERY configuration-presence booleans false. Production source is older than held local auth code; this does not mean existing production login was exercised or found quarantined.
- Origin API health and frontend HEAD return 200. Public apex/www HEAD probes returned HTTPError and are NOT QUALIFIED; no bot/protection bypass, cache purge or inference of site downtime.

## Operational holds and data identity

Mounted database volume: `indian-ott-tracker_ott_postgres_data`. Media/private mounts: `indian-ott-tracker_ott_media_data`, `indian-ott-tracker_ott_private_uploads`. Identities and RW destinations recorded; volumes were not traversed, modified or deleted. Active Nginx configuration hash matches the local file. Sanitized Cloudflare ingress and configuration hash are in `operational-readonly.json`; no tunnel credentials retained.

Read-only room sample: zero Redis room_state records (complete bounded scan), zero sampled room subscriptions and 27 completed SQL match records. The earlier stored PLAYING observation is not present in this sample; no room was terminated. This does not certify future inactivity or clear scheduled games. No maintenance window or operator is designated here.

App-visible thread snapshot found this chat active and ten other visible OTTTracker Codex chats notLoaded; this is a limited sidebar snapshot, not an exhaustive external deployment lock. No other chat was messaged/interrupted. Existing coordination has no confirmed owner/window/hold acknowledgements. All holds remain binding.

## Local checks and open gates

PASS within scope: 78 PostgreSQL tests, 56 movie regressions (16 deselected), 261 frontend tests, two optimized builds, 116 protected browser records, 48 real-loopback TV route cases, current header/text reflow and 12 reduced-motion/semantics cases. Docker review images built and startup/shutdown/OFF/quarantine checks passed. Exact results and exclusions are in the other reports and `test-summary.json`.

The security component selection recorded **8 passes, 5 failures and 2 setup errors**; the seven affected positive scenarios stop at unchanged recovery-quarantine 503 and are classified BLOCKED for qualification. They were not bypassed or counted as passed. Production-data restoration/security continuity, real auth/admin/WS success, target Safari/manual AT, rights, exact independently releasable production packaging and operational authorization remain blocked.

Safe preparation is complete; final readiness is **BLOCKED**. No further production action follows from this report.
