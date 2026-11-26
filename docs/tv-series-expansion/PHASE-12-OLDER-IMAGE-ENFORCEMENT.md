# Phase 12 — older-image enforcement

25 October 2026, Asia/Singapore. **PROTOTYPE; production enforcement BLOCKED.** Nothing changed in production deployment controls.

## Allowed identities

- Forward local image ID: `sha256:80d9b79d987c0b1a67037a034b825ef71a54e043fdae4ffa8505b38659d685fd`.
- Security-fixed rollback review image ID: `sha256:449c47b4d153ad181a7d6c547d5ac1e2a695683d1721a3aa4710331fcb8bcb2c`.
- Observed production API `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562` is **not allowed** as a security rollback.

These are exact local Docker image IDs, not assertions of registry manifest digests, signing attestations or off-host retention. Both admitted images were exercised without rebuild/pull and their auth-validator/startup-guard bytes match the approved hashes recorded in PHASE-12-SECURITY-INFRASTRUCTURE.md. Their existing application lifecycle evidence is retained; this task's proof containers are not new full API deployments.

## Implemented prototype

New `broker.cjs` runs in a host control process outside backend images and reuses the existing Ed25519 `image-admission.cjs` contract rather than modifying runtime startup. Signed policy binds immutable image allowlist, revision and expiry. A signed short-lived grant binds image, forward/rollback operation, one-use nonce, policy revision and security metadata. A separately held policy floor/hash and exact history/anchor match must verify before admission. Policy freshness is checked again atomically with nonce consumption in the PG authority.

Grant consumption precedes Docker launch. There is no arbitrary command, environment, mount or network supplied by the caller. The fixed proof invocation runs as65534, no capabilities, read-only filesystem, no network, no Docker socket, bounded CPU/memory, no image pull. It hashes the actual image files. Missing/failed execution cannot return success; the grant stays consumed and operator inspection is required before issuing another authorization. The CLI test harness is not a deployed admission daemon or production controller.

## Isolated results

**14/14 PASS**, `ops/tv-series-phase12-20261025/broker-results.json`:

- Exact forward proof execution and explicitly signed security-fixed rollback proof execution.
- Consumed-grant replay denied.
- Old production image and mutable tag denied.
- Missing security metadata and unauthorized downgrade operation denied.
- Expired grant, stale policy revision, tampered grant and tampered policy denied.
- Missing external anchor denied.
- Execution failure after consumption returns failure; its grant cannot be reused.

The authority suite additionally tests monotonic floor updates and stale expected-floor rejection atomically. The rollback proof confirms the same auth/guard hashes and no socket mount; prior real-service148 checks cover revoked sessions through patched rollback/forward with the existing same-host witness. Neither test proves an external independently durable deployment fence.

## Confirmed bypass and production requirements

**Privileged-host negative control: BYPASS POSSIBLE.** A separate direct Docker invocation successfully starts a no-network, synthetic proof command in the old production image without broker admission. No production service was started or altered. This is sufficient to disprove non-bypassable host enforcement; prior real-API evidence already showed ungated-image admission risk. A host module cannot prevent its own Docker administrator from bypassing it.

The test signs policies/grants using an ephemeral test key in the controller process. There is no independently operated signer, pinned remote authority, protected production policy floor or endpoint authorization. The API proof containers receive neither Docker socket nor history-control credentials. This does not prove that existing production operator accounts cannot launch images, change routes or bypass ingress.

Required separate infrastructure approval: broker-only workload launch permission; no raw Docker socket/daemon privileges for application or ordinary release identities; protected policy signer/custodian and durable monotonic floor outside app backups; external ingress/backend admission binding that an older image cannot remove; explicit nonce-bound rollback authorization; immutable retained registry artifacts with provenance; audited break-glass behavior that quarantines authentication. Test direct-start, route bypass, host recovery, stale policy/anchor, controller outage and application rollback in the actual proposed permission boundary. A host administrator capable of rewriting all controls remains a documented trust root, not a solved attack scenario.

No older unguarded API is a permitted rollback target. Missing control evidence means denial, not fallback to a currently running image. **No production authorization or enforcement qualification is inferred from14 passing QA checks.**
