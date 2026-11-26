# Older-image enforcement evidence

24 October 2026. **OLDER-IMAGE ENFORCEMENT: BLOCKED. Conditional gated-image compatibility passes; known ungated bypass remains a security failure.**

## Images used

- Proposed launch-review candidate: `sha256:a4be0df5b279cde11d848de31184624e6ec0122982d16ce8c7d50e5ed26022a7`.
- Previous held full gated backend: `sha256:572c373366abe954ba1f4b69a6ac6e09f1639714ac7f52561c7d5f5138ca85de`.

Both are retained local immutable image IDs, not independently approved production releases. No build/rebuild occurred in this task. The current production older API168e… was inspected only through container metadata, never used to authenticate production users.

## New conditional evidence

The focused fresh fixture explicitly migrated PostgreSQL through held c14/c15/s01 locally, retained its schema and security history, and replaced candidate→previous gated image→candidate. Revoked-cookie401/reconnect rejection, expired-cookie401/reconnect rejection and a surviving user's valid connection persisted. The final real login/identity/admin-denial checks passed. The existing checkpoint and separate witness/fence survived image replacement. No table downgrade, history reset or generation change made the old image work.

The previous gated image does not have the candidate's new default read-only startup guard; retained s01schema compatibility does not prove it enforces future schema-admission rules. The last task's8unit/11PG/4service and10signed-launch-contract results remain intact and were not unnecessarily rerun. The prototype still permits direct Docker/command/alternate-ingress bypass outside its controlled launch path.

Prior actual negative control remains binding: an ungated historical parent accepted an old cookie with HTTP200 while the reference was QUARANTINED. No runtime/platform enforcement changed here, so the unsafe image remains unsuitable for rollback. An additive auth table, retained audit file or normal startup check cannot force older code to consult the current security authority.

## Required external controls

Before production qualification, establish an independently protected signed policy/current floor allowing only exact secure forward/rollback identities; enforce it at actual deployment/traffic admission, including workers, alternate API ports, direct Docker access, CMD overrides and stale Compose paths. Policy/reference history must survive application/database/fence rollback, with audited recovery/release capabilities separate from runtime application access. Missing/stale authority means closed admission, not a legacy fallback.

This task provisions only local isolated QA, not production permissions, ingress policy or an independent policy authority. Same-host witness/volatile controller references do not qualify that service. No claim of production older-image enforcement, complete schema guard equivalence or secure production rollback is made.
