# Authentication and migration coupling resolution

24 October 2026, Asia/Singapore. **BLOCKED. Production unchanged. All release holds remain.** This is the targeted post-9.5 investigation, not a new release candidate or an authorization to deploy.

## Baseline and evidence

Git HEAD: `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. The pre-existing working tree is extensively modified; its paths/status are retained in `ops/tv-series-technical-resolution-20261024/status-before.txt`. No Git state was reset, staged or rewritten. Baseline and final verification retain 679 protected source hashes, all unchanged. Quarantined authentication code, recovery journals, migrations, frontend and existing release packages were not changed.

Frozen Phase 9 candidate ZIP: `f9e15eead1ab69ad77b211e877d10667cedeec4ef25890f5ad72b6ec1b43a92b`. Phase 9.5 approval ZIP: `6c3ca5b972793873dca86b67b4b939c8bc2bd4feb12f79b049422935dfd3201f`. The latter is a documentation addendum, not a replacement application candidate. Both remain unchanged.

Held QA backend image: `sha256:572c373366abe954ba1f4b69a6ac6e09f1639714ac7f52561c7d5f5138ca85de`. Held OFF frontend: `sha256:eb1b870b69be1a27ba4e343a09c72deaf0c8ce37210728ba83e3e9bf81a6aa41`. No image was rebuilt. These images are retained QA artifacts, not a qualified production forward/rollback pair.

Production read-only initial/closing observations: 14:17:10–14:23:31 UTC (22:17:10–22:23:31 SGT), seven identical container identities/image IDs/start times/restart counts/mounts/Compose references. API `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; frontend `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`. Installed revision `c13a2026dream`, 88 tables, PostgreSQL 16.14. Inspected columns/indexes/constraints/WAL and recovery configuration match. Normal application traffic is not claimed frozen; no personal/content rows were read by the metadata probe.

## Confirmed dependency chain

The precise graph is `ops/tv-series-technical-resolution-20261024/dependency-graph.mmd`; categorized edges are in `dependency-edges.json`.

```mermaid
flowchart TD
  Image[Full backend candidate] --> Main[app.main imports public/private routers]
  Main --> Gate[Global recovery middleware]
  Gate --> Authority[Protected external recovery authority]
  Main --> Private[Private TV: user session and same-origin checks]
  Private --> Ledger[PostgreSQL durable sessions]
  Image --> CMD[Docker CMD: alembic upgrade head]
  CMD --> C13[Installed c13]
  C13 --> C14[HELD c14: auth_sessions]
  C14 --> C15[HELD c15: recovery checkpoint]
  C15 --> S01[HELD s01: 25 series tables]
  Main --> Public[Public TV: catalogue and feature flag]
  Public --> Shared[Existing TV and shared catalogue tables]
  S01 --> Shared
```

- **Startup:** `app/main.py:8–9,137–138` imports/includes both series routers unconditionally. `app/main.py:282–283` installs `RecoveryAdmissionMiddleware` unconditionally. `series_account` imports existing user guards, which import session policy/durable sessions. Module/metadata availability is required even when account flags are OFF. A trusted provider is not required just to start the health endpoint or serve an anonymous public catalogue; it is required to admit protected requests.
- **Migration:** `Dockerfile:29` executes `alembic upgrade head` before Uvicorn. `alembic/env.py:12` imports durable session metadata. TV flags do not change either behavior. The installed c13 chain reaches c14, c15 and s01; there is no independent TV branch.
- **Public TV:** repository/catalogue reads reuse existing TV, provider, genre/person and new series tables. No direct session-ledger FK is required for anonymous reads. This limited fact does not remove global middleware from the full image.
- **Authenticated TV:** `app/api/v1/series_account.py` independently checks its account flag, authenticated user, origin/CSRF, ownership and revision. Private state references `users.id`; it does not intrinsically require an FK to `auth_sessions`. It still depends on the current user/session validation stack.
- **Existing-site behavior unrelated to TV:** global middleware protects auth/admin endpoints, HTTP carrying existing user/admin cookies, and all WebSockets. With the authority unavailable, actual candidate tests return login/admin HTTP 503 and WebSocket 1008. Installing this image would affect existing authentication and Games even with TV flags OFF. Session-policy, durable ledger, fence, recovery admission/state, and multiplayer auth changes are held security work, not merely TV dependencies.

Production inspection reports all five recovery authority configuration-presence checks false. No environment values, cookies, tokens or credentials were printed. Presence alone would not prove a qualified authority.

## Complete migration matrix

`ops/tv-series-technical-resolution-20261024/migration-matrix.json` records all **49 revisions**, each purpose, declared parents, dependencies, affected upgrade tables, referenced FK tables, authentication/TV impact, production compatibility and hold status. Sources and SHA256s are included. Actual no-op upgrades 932a0a90eb34 and 4301165dabd9 are identified despite their descriptive titles; dynamic f1 index tables and f2 credential-scrub tables are included. One base `18ee4436bfb5`; one head `s01a2026series`.

Pending migration sequence:

1. `c14a2026auth`, parent c13: creates `auth_sessions` plus expiration index. No existing account/session import or data update. Destructive downgrade explicitly refuses.
2. `c15a2026auth`, parent c14: creates singleton `auth_recovery_checkpoint` with version/nonce/digest checks. Does not seed a trusted baseline. Destructive downgrade explicitly refuses.
3. `s01a2026series`, parent c15: 25 additive series-domain tables with existing shared-table relationships. Downgrade permits only empty series tables. Used schema must be retained on application rollback.

The pending chain creates 27 tables. Phase 9 actual-schema-only PG16 rehearsal passed with synthetic movie/TV sentinels, preserving existing schema/data. That is not full protected production-data, auth recovery, capacity or deployment approval. Historical e95/f1 are already ancestors of installed c13 and must not be replayed against it. Observing `alembic_version` and catalogs proves the current baseline, not the exact historical file checksum used when each old revision originally ran.

## Options and decision

**A — Preserve current candidate.** Keeps frozen reproducibility and all current protections. No code change now. It can advance only after the separate security workstream qualifies real independent durability, acknowledgement-time history, old-image enforcement and trusted positive lifecycle/rollback. Migration/launch and protected backup approvals remain required. Preserve exact image/source/config scope and rerun affected secure forward/rollback tests after any change. Current release impact: NO-GO; security approval without technical evidence is insufficient.

**B — Separate TV-only candidate.** Public TV has no intrinsic session-table FK, so separation is architecturally conceivable. However the current full candidate includes held global security changes and a held migration ancestry. A separate candidate would require an explicitly reviewed production-baseline source inventory, independent migration-lineage strategy and security-approved preservation of existing behavior. Simply omitting middleware or reparenting/stamping migrations is prohibited; retaining known older unsafe auth is not an acceptable security solution. It would require new immutable artifacts, movie/community/game/auth regressions and a secure rollback pair. Not implemented or silently substituted here. Separate architecture/security authorization is required before such work.

**C — Compatibility changes outside quarantine.** Conditional private-router imports or an explicit migration launch process might reduce unnecessary startup coupling, but neither removes both global security behavior and held ancestry. Turning off automatic migrations alone still leaves protected workflows denied. There is no evidenced one-line non-security fix that makes the full candidate releasable. No speculative source/config edit was applied. Any future launch-process change requires exact graph, no automatic DDL receipt and full compatibility rehearsal; it cannot waive auth validation.

**D — Retain hold until substantive authentication clearance. Recommended, together with preserving A.** Lowest risk to current features and candidate integrity. No current auth edits. Resolve the separate protocol/infrastructure/rollback defects under narrowly scoped security authorization, then qualify this exact release scope against a protected full restore. A security-fixed rollback must enforce the same durable recovery boundary; current older production API is not such a target.

## Authentication validation and its limits

No authentication source, configuration or assumptions changed, so the previously blocked matrix was not repeatedly run. Existing Phase 9 evidence is retained:

- 78 PG series passes include synthetic-user ownership/isolation, private no-store, CSRF/origin checks, revision conflicts, watchlist add/remove and progress retention, expired/revoked/inactive denial, and no-authority quarantine. Positive fixtures replace external recovery admission; these are not real trusted login success.
- Security selection: **8 passed, 5 failed, 2 errors, zero skips**. Seven nonpasses stop at unchanged 503 session issuance; they remain BLOCKED, not PASS. Actual image startup health200/private-OFF404/login/admin503/WS1008 remains valid negative evidence.
- Positive real user/admin login, logout, session creation/persistence/expiration, invalid-credential handling beyond quarantine, admin permissions and cross-worker/rollback authenticated WebSocket reconnect remain **BLOCKED** without trusted independent authority. TV watchlist/progress/ownership fixture coverage does not clear this gate.

The binding authentication report still records unsafe all-reference rollback and older ungated-image acceptance, missing independently durable acknowledgement receipts, unqualified off-host WAL and the historical unexplained reset. No new synthetic migration drill resolves those defects.

## Required separate authorization and evidence

Authorize a separate security workstream to implement/qualify independently protected recovery state, acknowledgement durability and old-image deployment enforcement, with synthetic testing and exact secure forward/rollback artifacts. This is not permission to weaken middleware, modify held files in this task, change credentials, provision production resources or execute production changes. Supply a protected current full-backup artifact and approved restoration boundary as specified in FULL-BACKUP-RECOVERY-QUALIFICATION.md. Continue all existing production holds until applicable gates and separate deployment authorization are satisfied.
