# Secure rollback qualification

24 October 2026, Asia/Singapore. **SECURE ROLLBACK: BLOCKED for production.** Synthetic schema/replacement and fail-closed checks pass within their boundaries; no zero-loss authentication rollback pair is newly approved.

## Pair evaluated

Forward launch-review API `sha256:a4be0df5b279cde11d848de31184624e6ec0122982d16ce8c7d50e5ed26022a7`, retained s01schema, existing recovery gate unchanged. Previous full gated integration image572c… was exercised on the same new fixture schema; no row/schema change and no-authority denial persisted. Forward→previous-gated→forward replacement passed. Previous gated security prototype6e1d… passed31localcontracts and closed startup under the signed-policy test, but full TV/migration/source scope and independently durable history remain unqualified.

These are conditional QA compatibility observations. They do not qualify a production rollback pair or justify substituting the old API168e…. Exact full IDs and limitations are in OLDER-IMAGE-SECURITY-QUALIFICATION.md and candidate-image.json. New candidate is retained locally, not pushed or attested for production retention.

## Required rollback invariants

Retain current auth_sessions, auth_recovery_checkpoint, fence/reference/security history and used series schema. Both images must enforce compatible current primary checks, expiry/revocation, recovery quarantine and HTTP/WS permissions. New guarded startup requires exact schema head; prior images must be admitted through external controls rather than assuming their CMD offers the same protection. No old ungated image, migration stamp, stale whole-DB restore, destructive security downgrade or automatic session-generation reset is a rollback shortcut.

One accepted revoked credential, unauthorized private write, superseded-password acceptance or older-image bypass is an immediate stop. Failed positive login/health/movie contract is also a release acceptance failure; it does not justify weakening quarantine. Unknown outcome must be reconciled from journal/catalog/authority before retry.

## Local procedure exercised

Fresh owned PG migration with synthetic fixtures; verify closed pre-head startup; explicit head upgrade and preserved user/movie/TV rows; run forward default CMD; probe health/movie/private/login and denied WebSocket handshake; abruptly interrupt/restart a QA API; replace with previous gated image while retaining schema; replace forward again. Concurrent APIs share owned PG/Redis. Redis loss does not open missing-authority admission; PG outage denies new startup and recovery leaves records/schema intact. Exact snapshot checks and owned cleanup receipts retained.

No real positive session or revoked-cookie replay was created through a fake provider in these new service drills. Prior conditional successful revoke/expiry/password/admin/WS tests remain valid only under a surviving trusted reference. All-reference rollback and ungated old-image bypass remain demonstrated security failures.

## Production rollback plan — held, not executable authorization

Before any cutover, designate release, rollback, security, DB-recovery and monitoring operators, an explicit SGT window and workstream acknowledgements. Bind exact secure forward/rollback image digests, current compatible schema/configuration, retained client assets, independent security reference/history, protected current full backup and tested journal. Prove actual platform admission cannot be bypassed by direct image launch or alternate API/worker/WS paths.

If code fails after additive schema succeeds, prefer image-only secure rollback with schema/history retained and TV OFF; verify health, movies/search/calendar/community/admin/games, current and revoked user/admin sessions and WebSocket closure/reconnect. Do not drop populated series tables or security ledgers. Frontend remains untouched by this task; any later frontend rollback needs its own privacy/asset baseline acceptance.

If a migration outcome is partial/unknown, stop application progression and use the catalog-specific recovery procedures in MIGRATION-FAILURE-RECOVERY.md. e95 cannot restore deleted archive rows by downgrade; f1 can leave committed indexes and duplicate-data retry remains owner-controlled. Neither is pending from current c13. Real full-DB recovery requires separate disaster-recovery authority and reconciliation of every later unrelated write and acknowledged security transition before authentication release.

Downtime, production RTO and data-loss bounds are **not measured**. No operator assignment or maintenance approval is invented. No protected current full production backup or safe personal-data restoration boundary was supplied; the old dump remains unqualified and was not restored. Maximum15minute RPO/preferred5minutes is not a substitute for zero lost acknowledged revocations.

## Remaining prerequisites

Independently durable provider/current reference and WAL/history receipts; non-bypassable old-image policy floor/ingress enforcement; actual positive lifecycle and stale-recovery tests against both admitted exact images; qualified full protected backup/restore; current production scope/registry retention; named operators/window/holds and approved monitoring. Until these pass, secure rollback and both deployment options remain BLOCKED/NO-GO.
