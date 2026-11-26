# TV Series Phase 6 — release checklist and held proposal

24 October 2026, Asia/Singapore. **Production NO-GO. This document authorizes no execution.** See `PHASE-6-BLOCKER-RESOLUTION.md` and `ops/tv-series-phase6-20261024/` for evidence. Keep authentication, Chess/Games, OTT corrections, Journey and Instagram holds. Do not resume Chess recovery or advertising.

## Completed local requirements

- [x] Ten existing series documents, Phase 5 archive and coordination evidence reviewed; dirty working tree and 659 source/configuration fingerprints captured without destructive Git operations.
- [x] Old dense-day 503 reproduced with captured old router on disposable synthetic PostgreSQL.
- [x] Database-side date/ID continuation; at most 51 event rows returned to Python; same cursor contract and page/range bounds.
- [x] Complete 100/500/1,000/5,000-month and 5,000-same-day traversal; no omitted/duplicate IDs; DST, fractional offset and ties checked.
- [x] Transaction abort, empty downgrade/re-upgrade and populated downgrade refusal verified; synthetic legacy movie/TV/user data and new watchlist/progress preserved.
- [x] 75 PostgreSQL, 14 SQLite, 56 protected movie and 260 frontend test passes recorded; one SQLite PostgreSQL-only skip and 16 movie deselections disclosed.
- [x] 116 protected browser comparison records, 48 ordinary responsive, 8 dense/error/sparse and 4 heavy-season scenarios passed in Chromium/Edge and WebKit; failed/UNQUALIFIED accessibility items remain separately labelled.
- [x] Discover/Calendar/All Series only; OFF navigation/routes/schema isolation; enabled local deep links, refresh, history and keyboard activation.
- [x] Two optimized review builds; each byte-identical to Phase 5; file-level immutable manifest identities recorded.
- [x] No shared frontend, movie, auth/recovery, game, migration, worker, infrastructure, media or Journey source modified.
- [x] Source/artwork/provider live ingestion and schedules remain disabled; synthetic fixtures only.
- [x] Owned disposable QA resources removed; no production resource accessed for mutation.

## Unresolved technical gates

- [ ] Reconcile `s01a2026series → c15a2026auth` with the approved installed release lineage. Review every prerequisite. Never stamp past missing security/schema state or run an unreviewed global `upgrade head`.
- [ ] Rehearse the approved explicit migration chain on a fresh authorized production-backup restore, with notifications, providers, callbacks, schedules and public network access contained. Current evidence invokes only the series revision on synthetic existing schema.
- [ ] Compare all unrelated table schemas/rows/sequences before/after that restore rehearsal, including existing TV/legacy offers and authentication security history. Review FK/index execution time, locks, space and interrupted migration handling.
- [ ] Independently qualify real trusted recovery admission before enabling any private TV watchlist/progress controls. Current fixture tests mock its external boundary; no real authenticated-production workflow PASS is established.
- [ ] Resolve or formally disposition preexisting shared-brand WebKit 320px/200% text overflow through its own safely qualified change. Qualify desired Safari full-link keyboard policy, assistive technology and target devices. Current whole-page accessibility is not PASS.
- [ ] Qualify source review/publication/identity/provider/genre mappings, current attribution and permitted real representative data. Do not publish fixture titles or infer dates/provider coverage.
- [ ] Qualify combined source budget with movie callers and actual worker/API/PostgreSQL resource headroom before automation. Current short serial benchmarks do not establish concurrent sustainable capacity.
- [ ] Retain noindex until crawler/browser parity, canonical and sitemap policy are separately qualified.
- [ ] Capture then-current approved production frontend/API/worker image IDs **and registry digests where applicable**, Compose/routing/config fingerprints, asset behavior and old-client compatibility. Git hashes, bundle names and review-manifest hashes are not image digests.
- [ ] Qualify immutable release/rollback packaging from an allowlisted clean release baseline. Do not package this entire dirty workspace or include held authentication/advertising changes accidentally.

## External permissions required

- [ ] Dated source-rights register: applicable TMDB commercial TV metadata/caching/redistribution and terms scope, territories/expiry/custodian.
- [ ] Posters, backdrops and episode still commercial permission, hotlink/download/hosting/transformation scope.
- [ ] Applicable TMDB/JustWatch availability scope, retention, attribution and supplied-link presentation; confirm actual terms rather than assuming attribution is a license.
- [ ] Any later specialist anime/IMDb source permission separately; API keys do not confer it.
- [ ] Privacy review of TV watchlists/progress retention, deletion and user disclosures before private activation.

Allowed now: generated fixtures, local source review, isolated tests/builds and held artifacts. Prohibited pending the relevant permissions: live ingestion/provider collection, artwork downloads, source schedules and unapproved public data use.

## Production authorization and coordination required

- [ ] Explicit recovery/release operator and rollback operator, with contacts.
- [ ] Actual SGT maintenance start/end; Chess/Games, OTT corrections, Journey, Instagram and authentication hold-owner acknowledgements, without lifting unrelated holds.
- [ ] Read-only current deployment/migration conflict and active-room/event review immediately before the proposed window. Do not terminate a match or infer that historical PLAYING state is inactive.
- [ ] Owner reviews exact allowlisted release scope, digests, migration chain, backup/recovery evidence, monitoring and rollback procedure.
- [ ] Separate explicit production execution authorization. Current instructions prohibit deployment, migrations, session resets, restarts and environment changes.
- [ ] Separately authorize public exposure, live source collection/schedules and later private features; none follows automatically from approval to install disabled code.

## Proposed database and backup procedure — not executed

1. Bind a journal to approved schema revision, current images/configuration, data fingerprints, feature flags and rollback identities. Fail preflight if anything drifts or a required hold is unclear.
2. Obtain the security-approved fresh backup and recovery point, encryption/access policy and restore evidence. The authentication recovery workstream's maximum 15-minute/preferred 5-minute recovery-point and **no lost acknowledged revocations** conditions remain binding; this task does not qualify them. Retain independent trusted checkpoints/WAL continuity and authentication quarantine requirements.
3. Restore only into disposable isolated infrastructure first. Verify integrity, movie/TV/user/security records and the exact allowlisted additive chain. Prevent existing jobs, mail, payments, provider calls and external callbacks from firing. Verify populated-table downgrade refusal.
4. Only after separate authorization, apply that explicitly reconciled transactional additive revision with feature/source/account/schedule flags OFF. No existing movie/TV/media rewrite or source backfill is part of this patch. Establish lock timeout/abort and pre/post fingerprints from rehearsal evidence.
5. If transactional migration fails, abort and verify prior schema/data; do not improvise repair or a global downgrade. Schema present with flags OFF is compatible with ordinary old application behavior within the locally tested scope.

No executable production Alembic command is supplied while its parent lineage is held/unqualified. This prevents an apparently series-only command from silently applying the pending authentication chain.

## Proposed application/frontend order — not executed

1. Approved backup/restore, lineage, baseline and maintenance preflight.
2. Authorized additive schema, followed by compatible pinned API and worker artifacts with all series flags OFF. Do not start generic beat or alter existing movie schedules. If later authorized, use only the bounded series queue/consumer after its dedicated qualification.
3. Compatible pinned frontend OFF; compare protected movie/site/game routes and primary navigation with the approved live baseline. Preserve existing production consent/GA4 configuration without activating ads. The QA builds blank analytics deliberately and are **not production-configured images**.
4. Verify health, exact running digests, old/new chunk serving/deep-link reload behavior, console/API errors and protected service/container fingerprints. Retain old/new hashed assets for old tabs and rollback; current local manifest checks do not establish Nginx/Cloudflare serving behavior.
5. Separately approve public read-only TV exposure after permitted reviewed data is ready. Keep account/ingestion/availability/schedules OFF until their independent gates close. No source requests arise from public page reads.

Static OFF manifest: `83f8a1569faa131a7e5839162b3292c57840d49f153a03ddc9fa86d64ad0c7ce`; ON: `ad5d617e2b867982137298cd001275261370d820db160bda3a5690934a8b7634`. The held review ZIP is identified by `archive-manifest.json`/`review-snapshot.sha256`. These identify review bytes, not production OCI images. Exact forward/rollback production digests and execution commands must be supplied and qualified against the approved actual baseline before authorization.

## Monitoring and stop conditions

Proposed checks: API/database readiness, 4xx/5xx and 429 rates, calendar latency/query counts/page completeness, database pools/CPU/RAM/locks, series queue lag/source errors, console/chunk/deep-link failures, provider scope/date truthfulness and protected route/room behavior. Smoke public catalogue/discover/detail/seasons/episodes/calendar/anime and explicit OFF/account denials; compare existing movie home/search/detail/calendar/OTT and game launch/join without making production writes.

Stop for unexplained drift, wrong image/config/schema, failed backup/security authority, unexpected data changes, session/security regression, missing asset, broken protected route, abnormal restarts or resource saturation. Set numerical production thresholds from an approved preflight and realistic load evidence; this report does not invent acceptable production error rates from nine local requests.

## Normal rollback and disaster recovery

Normal rollback: stop only new series schedule/admission, let bounded series work reach checkpoints, disable series exposure/account/source flags through the separately approved operation, restore the qualified pinned compatible API/worker/frontend artifacts, retain old/new client assets, then repeat protected health checks. Preserve independent authentication recovery enforcement. Do not roll back to an image that bypasses it.

**Keep additive tables, source history, user watchlists/progress and current authentication security state. Do not drop populated series tables, restore an older whole database, reset sessions or change media as feature rollback.** The migration's nonempty guard intentionally refuses that downgrade.

If genuinely destructive repair becomes necessary, stop and obtain separate disaster-recovery approval. Restore a validated backup into quarantine, reconcile later movie/user/TV writes and trusted security transitions using the independently qualified recovery procedure, and release authentication only after trusted continuity is proven. If acknowledged revocations cannot be preserved, remain quarantined/NO-GO. The existence of a backup alone does not make a destructive downgrade safe.

**Next action: review the scoped local patch and evidence. No production approval is requested while mandatory gates remain open.**
