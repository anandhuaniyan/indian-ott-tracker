# Phase 14 — image admission implementation

25 October 2026, Asia/Singapore. **Decision core PREPARED; external enforcement BLOCKED.** No production or independent-host executor was installed.

`admission/controller.cjs` implements real Ed25519 release and grant signature verification over canonical JSON, exact registry digest/local image-ID syntax, QA-only scope, minimum security version, signed full-spec binding, expected prior deployment, current policy version/expiry, short-lived nonce and explicit rollback approval. Unknown image/tag, changed privileged/spec settings, stale grant/policy or missing signature denies executor invocation. The local image ID is not assumed to be its registry manifest digest; owner must provide the independently verified mapping.

The provider interface requires independent policy read, durable atomic grant consumption against policy/prior deployment, and independent completion publication. Consume precedes executor launch. Failed health/start/completion cannot return success or reuse the consumed grant. These external calls are injected in local tests; there is no real policy service/persistent nonce adapter or privileged fixed-command executor in this task. CLI exits 78and the staged agent has no Docker group/sudo/socket. This is an intentionally inert implementation boundary, not an executable release path disguised as readiness.

Example policy is QUARANTINED, has an empty registry allowlist and executionEnabled=false. Forward local review image80d9… and patched rollback449c… are retained candidates, not published/signed registry attestations. The current production API168e… is not an eligible secure rollback. Actual source/runtime/launcher bytes remain unchanged.

## Local test evidence

20 checks PASS: approved immutable release and replay denial; unknown digest/tag/security downgrade; missing/invalid release and grant signatures; explicit rollback and rollback-replay denial; missing rollback approval; policy outage; expiry; stale policy; wrong prior deployment; Compose/spec override; unknown launch and completion failure with nonce reuse denied. Restart cases retain injected provider state; they do not prove actual controller process crash durability or independent policy persistence.

No Docker launch occurs in this new controller. Its callback executor is a test adapter. Actual FastAPI rollback/forward tests and actual privileged Docker bypass remain retained Phase 12/approved-patch evidence at their original boundaries; not rerun or upgraded into a remote-enforcement claim.

## Privileged administrator boundary

An ordinary app identity should have no raw Docker/root, signing, policy, route or cloud-admin privilege. A privileged **Linux host custodian can bypass every local controller/agent/spec check**, mount secrets or start another image. An external authorization signature alone cannot prevent that. Strategy2 explicitly trusts that separate custodian while excluding the existing Windows administrator from new host, routes and production credentials. If new-host root is also untrusted, a separately administered managed platform/ingress boundary is required. No non-bypassable host-root claim is made.

Before real qualification, implement/review authenticated policy/journal/executor adapters, secure role/key custody and complete-spec signing; bind ingress/credentials outside the old host; test direct Docker/Compose bypass, missing/outdated metadata, restart/replacement, authority outage and rollback on the real independently owned target. No production credentials, routes, containers or controls were altered. All production/release holds remain.
