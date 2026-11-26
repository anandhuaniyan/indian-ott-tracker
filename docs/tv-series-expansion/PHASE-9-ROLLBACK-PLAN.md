# Phase 9 — staged deployment and rollback plan

24 October 2026, Asia/Singapore. **Production NO-GO. Read-only production inspection and isolated QA only; no production execution authorization. All existing holds preserved.**

Evidence directory: `ops/tv-series-phase9-20261024/`. PASS is scoped evidence, not permission. BLOCKED requires a missing dependency/approval; NOT TESTED is not a pass.

**Planning only. No stage below was executed. Production remains NO-GO.** The local review image IDs are not authorized forward/rollback production targets. No speculative migration command or unsafe old-API rollback is provided.

## Required inputs and backup boundary

An accountable release operator and rollback operator/contact, explicit SGT start/end, workstream hold acknowledgements, current fingerprints/registry pins, exact reviewed migration chain, production-configured frontend, trusted security rollback pair, accepted monitoring thresholds and separate explicit execution approval are required. Historical approvals do not apply. No owner/window is designated or booked here.

Read-only inspection binds database/media/private volume identities. It does not verify media backup integrity, deletion/retention policy, off-host copies or image-registry retention. backups/ contains older local logical/physical artifacts; its latest listed artifact is from 5 October in that directory. This is not an exhaustive off-host backup inventory. Phase 9 restored a current schema/version-only dump with synthetic rows; retained Phase 8.5 full-fixture dumps also restore, but neither is a current full production-data/security restore.

PostgreSQL archive_mode is OFF and no synchronous standby/replication sender was observed. Maximum backup RPO 15 minutes, preferred 5, and no loss of acknowledged revocations remain unqualified. Logical dumps are not a physical WAL replay base; PITR requires a usable base plus continuous WAL. [PostgreSQL 16 recovery documentation](https://www.postgresql.org/docs/16/continuous-archiving.html). A recent file alone cannot prove zero-loss security recovery or a surviving independent trusted reference.

## Stage A — backup and preflight

After separate authority, record current production image/container/config/schema/volume fingerprints; verify no conflicts and protect active games. Create/verify protected encrypted full backup and independent recovery/WAL/checkpoint continuity without overwriting existing backups. Restore into isolated infrastructure with egress, mail, payments, jobs and callbacks disabled; compare actual protected data/constraints/sequences and run the exact approved pending chain. Preserve original and e95-amended source checksums. Bind durable operation journal and monitoring/rollback criteria before any cutover.

Read-only commands available now (not migration/deployment commands):

```powershell
.venv/Scripts/python.exe ops/tv-series-phase9-20261024/production_readonly.py closing
docker ps --format '{{.Names}}|{{.Image}}|{{.Status}}'
```

The first writes only its local evidence file; its database transaction is read-only. Do not use this as automatic release approval.

## Stage B — explicit migration

Current pending c14auth/c15auth/series prerequisites must be individually approved with the security workstream. Do not run unreviewed upgrade head or start the current root Dockerfile's automatic migration CMD. Use a separately qualified one-shot migration command bound to the approved image/source and installed revision, with lock/statement limits derived from full-data rehearsal. No production command is execution-ready while that security gate remains held.

On transactional failure, stop and verify prior version/schema/data. On partial nontransactional history, inspect committed/invalid indexes before any separately approved corrective action. Never stamp or silently retry failed DDL. Current c13 forward path does not rerun e95/f1; fresh historical recovery paths still require their special handling below.

## Stage C — backend/worker

Only the separately qualified pinned backend/worker pair, current trusted recovery authority and reviewed launch control may replace production. Keep all series/account/source/schedule/availability flags OFF initially. No generic worker/beat start, queue purge or unrelated container replacement. Verify existing auth/admin/WS behavior, protected routes and current-security compatibility before frontend work. The held Phase 9 integration image must not be substituted as a shortcut.

## Stage D — frontend

Use a separately qualified immutable frontend built with intended production consent/analytics/configuration, initially TV OFF. Current frontend rollback image identity is recorded, but retain old/new hashed assets and prove deep-link, old-tab, Nginx/Cloudflare behavior. No cache purge is presumed authorized. Build-time flags require a rebuilt/qualified image; environment changes alone do not activate Vite features. Do not resume Chess recovery or Journey work.

## Stage E — smoke

Check origin and public-edge health, exact images/uptimes, error/restart/resource baselines; movie home/catalogue/search/detail/popular/calendar/OTT, ratings/request screens and SEO; game launch/Chess/join/scores/animation; Dream Cast/Reader's Corner/donation/account/admin/Instagram routing. Production writes, transactions or gameplay require their own approved smoke plan; do not simulate them by modifying existing data. Verify TV OFF and private OFF denials. Any unexplained mismatch stops progression.

## Stage F — public TV activation

Separate approval only after rights/publication and accessibility gates pass. Enable intended read-only API and frontend against permitted reviewed data, then verify Discover/Calendar/All Series, hierarchy, search/anime/web, country scope and pagination. Keep noindex until crawler/sitemap qualification. Account, availability ingestion, artwork collection and schedules each need independent permission; public activation does not imply them. Never publish synthetic QA data.

## Stage G — monitoring and triggers

Observe API/database errors, 429s, pools/locks/CPU/RAM, restarts, search/calendar latency/completeness, console/chunk/deep-link errors, privacy/config drift and existing movie/auth/game behavior throughout the approved window. Owner must set measured numeric thresholds and duration before execution; nine serial synthetic samples are not production limits.

Immediate stop/rollback review: wrong image/revision/config, any failed security admission/invariant, lost acknowledged revocation, backup/checkpoint failure, unexpected data/schema/protected-service change, missing client asset, abnormal restart, broken existing route or resource saturation. Current public HEAD probe failures need resolution/classification before a real release. Unknown deployment outcome is not success; reconcile durable journal and actual identity/health first.

## Stage H — rollback and exceptional recovery

Normal feature rollback retains additive schema, source history, watchlists/progress and current security transitions. Stop only series admission/schedules, drain bounded series work, restore *qualified security-compatible* pinned application images/flags and retained assets, then verify health and security. No populated series drop, old whole-DB restore, session reset, media change or quarantine weakening. A current older ungated API cannot serve as rollback after the new security model.

Conditional command shape for a later approved application-only rollback (not execution-ready here):

```powershell
# STOP: requires separately reviewed absolute paths and pinned secure images.
# docker compose -f <approved-compose> -f <approved-secure-rollback-override> up -d --no-deps --no-build --pull never <only-approved-services>
```

No override/service/image selection is invented. Do not fill placeholders from mutable local tags or run a broader Compose operation.

- **e95 archive present:** verify separate restorable archive export before any path reaching its DROP. Downgrade creates an empty table; it cannot restore archived records. Archive recovery requires explicit reconciliation/retention approval.
- **f1 partial commit:** concurrent indexes can persist after a later failure while Alembic remains at 430. Capture catalog/validity and stop; do not retry/drop valid indexes or restore old DB blindly.
- **Backend succeeds/frontend fails:** preserve current secure backend/schema; restore only compatible frontend and assets if approved. If backend must roll back, use the qualified security-fixed pair, not current ungated API.
- **Migration succeeds/activation fails:** keep schema/data, keep exposure/account/jobs OFF, correct separately reviewed code/config or use compatible pinned rollback. Do not downgrade for feature visibility.
- **Earlier database snapshot required:** separate disaster-recovery approval, authentication quarantine, verified WAL/independent checkpoint reconciliation of every later security transition and unrelated write, and protected release admission. If no-loss security history cannot be proven, remain quarantined/NO-GO. Never call a stale restore a successful rollback.

Fresh production full-backup/retention/security qualification and accepted rollback limits remain BLOCKED. No stage is automatically scheduled or authorized by this plan.

## Final local frontend image check

PASS_LOCAL_IMAGE: the held Nginx image started in a disposable read-only/network-isolated container, retained all **60 production-baseline hashed assets**, verified all **62 current build assets**, and served one old and one current asset with matching bytes. No equal-name/different-byte conflict. See frontend-image-results.json. This is local asset-serving evidence, not Cloudflare cache, old live-tab, API-proxy or public-edge acceptance. The QA container was removed.
