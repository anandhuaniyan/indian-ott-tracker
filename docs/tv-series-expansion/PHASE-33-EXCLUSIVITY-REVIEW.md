# Phase 33 — Independent review and resource exclusivity

27 October 2026, Asia/Singapore.

**PARTIAL: authorised local review, safeguards and synthetic tests completed; independent approval PENDING and global resource exclusivity FAIL/unestablished. Live create-only provisioning remains BLOCKED.** No real Docker command or resource operation was performed. Production deployment remains NO-GO.

## Actual implementation and reviewer provenance

Read the Phase 30, 31 and 32 reports and inspected the actual guarded launcher and all 39 baseline test methods. Verified the baseline policy/package/source hashes before editing. Captured 841 non-secret application/frontend/migration/test, historical evidence/report and selected configuration/tooling file hashes in `ops/tv-series-phase33/baseline-hashes.json`. No environment/credential file or production credential store was inspected.

A separate read-only technical review was performed by delegated Codex agent `/root/phase33_security_review`. It reviewed the baseline, then the corrected launcher and new tests. Its exact provenance, findings and limitations are in `ops/tv-series-phase33/reviewer-provenance.md`. It used the same model and inherited context and is not an external or human security authority. Neither a new conversation nor delegation establishes genuine reviewer independence. **INDEPENDENT REVIEW remains PENDING.** No owner approval evidence was created or inferred.

The review found three scoped defects in the Phase 32 implementation: unknown/partial outcomes released the local hold; ownership tampering was checked after rather than before create; and final manifest validation preceded callbacks with attestation reloading mutable policy. The shipped external deny gate was present and prevented these latent paths from being exercised by the CLI. The local findings have been corrected and retested; global exclusivity was not solved by those corrections.

## Controls reviewed

- Execution remains opt-in through the exact `--execute` flag and separate time-limited operator record; default/API dry-run remains offline and performs no Docker call. Malformed, duplicate, conflicting or abbreviated execution flags do not execute. Approval is a trusted operator record, not an independently authenticated human signature.
- Credentials are generated independently as synthetic values, with an explicit child environment and no parent credential/proxy/context inheritance. Resolved config is compared in memory; unexpected image/service environment names or values abort. Raw diagnostics are suppressed. Docker would store synthetic values in future QA metadata; no secure-erasure claim is made.
- Every adapter call uses the fixed endpoint/configuration and known argv shapes. Docker engine identity is compared again at the mutation boundary. This is endpoint/engine-drift detection, not an external writer fence.
- Immutable image references, IDs/platforms and reviewed package/source hashes remain bound. No pull/build fallback exists. Image signature/layer provenance and actual runtime behavior remain separate trust/qualification requirements.
- Container, volume and network exact names, cross-kind target names and matching project labels are rejected. Proposed resource names and the manifest must agree. Existing resources cannot be reused as success or recreated; the only create suffix retains no-build, pull-never, no-recreate and four explicit services.
- Unknown/partial outcomes halt and quarantine rather than retry. No Docker cleanup/start/stop/remove command is implemented. Future cleanup requires exact recorded ownership and separate approval; foreign/unknown/running resources must not be touched.

## Local safeguards implemented

`ProjectHold` uses exclusive file creation at the fixed QA project path. Its record contains version, project, attempt location, PID, random token, creation time and a 30-minute deadline. It is flushed and fsynced; token, record and file identity are checked before mutation, after create and before release. Missing, replaced, expired or unreadable records abort. PID is descriptive only; a dead process is not automatic permission to acquire ownership.

Expiration means **stop and review**, never automatic lease takeover. Stale, malformed, partially written and historical plain-token holds remain blocked. No clock expiry, process scan, launcher termination or new attempt removes another hold. An unknown/partial attempted create or simulated interruption retains the hold and sanitised attempt evidence for separately approved reconciliation. A hard-killed process cannot run finally; its already-created file remains as a blocking record. Actual power-loss/forced-termination durability was not qualified. Directory/filesystem persistence guarantees are not inferred from fsync of the record.

Release is allowed only after a fully attested successful mock transaction or an ordinary pre-mutation failure with verified ownership. A foreign/replaced hold is never intentionally removed. Non-atomic check/unlink remains a trusted-filesystem assumption; a hostile same-user filesystem writer can race local checks and is not fenced by this file.

Immediately after the external-verifier callback, the launcher repeats inventory and engine checks, verifies all package/source hashes, compares the manifest with a captured reviewed copy and checks hold ownership before the single create attempt. It verifies hashes/ownership again after create and attests against the captured manifest, then rechecks before success. Changes detected before create stop without mutation; changes detected inside/after a mock create retain quarantine. No sequence of host-side checks is presented as atomic with Docker Compose.

## Threat model and enforceable exclusivity design

Covered by implemented local safeguards: accidental concurrent cooperating launcher requests, stale/expired holds, launcher exceptions/interruption, visible pre-create resource/engine/policy changes, tampered hold records and unknown Docker results. Names/project labels are identity checks, not cryptographic ownership.

Relevant actors outside the lock include direct Docker CLI/API clients, Antigravity sessions, other Codex sessions, schedulers, Desktop extensions and tools using the same named pipe. Their ability to bypass a local lock is the reason exclusivity remains unestablished. Idle chats, a process list, quiet Docker events, vacancy snapshots or a self-declared approval boolean cannot revoke those capabilities. No session or process was stopped or interrogated for credentials.

The candidate enforceable design is a **separate QA daemon/VM with an authenticated, exclusive provisioning broker**:

1. The daemon is not the production Docker Desktop daemon. Only a dedicated broker identity holds write access; no general developer/session identity receives direct daemon credentials, socket/pipe access or an alternate transport. Read-only access must also avoid exposing broker credentials.
2. Codex, Antigravity, other tools and human requests go through the same broker. The broker accepts only reviewed project/image/resource manifests and owner-approved operations, rather than arbitrary Docker argv. It serializes transactions for the full resource-name set and binds request, manifest, daemon identity and generation.
3. A durable broker journal records ownership and intent before mutation. Unknown/crashed transactions enter quarantine. A lease expiring or a worker dying blocks new mutation until authoritative read-only reconciliation and separately approved cleanup/recovery; it never releases an unresolved namespace automatically.
4. The broker's serialization, journal and daemon access controls cover the whole check/create/attest/reconciliation interval. Other clients' attempts must be rejected at the daemon/access-control boundary, not merely noticed after creation. Restart/reconnect, bypass transports, broker crash and credential revocation require qualification.
5. Host/VM administrators remain trusted and capable of changing controls. Same-account arbitrary Python modifications can bypass the current test-injection interface; local callbacks are not an adversarial security boundary. Any administrator override invalidates the capture interval and requires renewed review.

This design is a specification, **not an installed or verified mechanism**. Its ACL/service/daemon/VM changes require separate owner approval and may require privileged host or infrastructure work. None was attempted. The existing CLI retains `deny_external_exclusivity`; no flag/approval boolean enables it. RESOURCE EXCLUSIVITY remains FAIL, and the live path remains blocked before Docker.

## Synthetic verification

Executed `python ops/tv-series-phase33/verify_local.py`. It compiles tooling ASTs in memory, invokes the unchanged Phase 28 static validator function without its writer/runtime entrypoints, runs the complete suite under an outer subprocess prohibition, then checks protection hashes. It writes only new Phase 33 evidence.

**54 test methods PASS: 39 retained + 15 new concurrency/failure methods; 0 failures, 0 errors.** Five tooling Python files pass syntax checks; **184 frozen declaration checks PASS**. The retained 39 include the previous dry-run, authorization, credential, CLI syntax and malformed-response cases.

The 15 new methods cover every requested scenario:

- Two actual simultaneous Python-thread requests using mocked Docker: one progresses; the other reaches zero Docker calls while the hold exists.
- Acquisition failure; stale hold; malformed/legacy hold; clock advancing past expiry without record modification; no automatic reaping.
- Simulated BaseException crash before/during create; unknown/partial Docker result; subsequent attempt blocked by quarantine.
- External resource collision; engine/context change after the fence check; external resource appearing after the check.
- Unauthorized hold removal and replacement; no create and no foreign hold removal.
- Manifest modification in the final callback and during create, with pre-create stop or post-create quarantine as appropriate.
- A deliberately injected resource race inside mocked create demonstrates that post-check races are **detected after mutation**, not prevented. This test proves the remaining limitation rather than claiming global fencing.

Tests use synthetic fixtures and temporary local directories. Fixture cleanup between independent cases is test-only simulated owner reconciliation; it does not remove a real QA hold. No real Docker subprocess, daemon call, resource creation, existing-resource modification, restart, image pull, migration or deployment occurred. No runtime isolation proof is claimed.

## Files and protection

Modified only existing dedicated QA tooling:

- `ops/tv-series-phase30/guarded_provision.py`: local hold/quarantine and boundary checks described above.
- `ops/tv-series-phase30/test_guarded_provision.py`: retained methods; added fixture-only explicit reconciliation between independent post-create failure subcases because failures now retain their hold.
- `ops/tv-series-phase30/policy-hashes.json`: renewed authorised tooling digests; added the new concurrency suite binding. Frozen package/source binding values remain unchanged.

Added `ops/tv-series-phase30/test_phase33_concurrency.py`, this report, and Phase 33 baseline hashes, reviewer provenance, verifier, mock test output and verification JSON. Historical reports and Phase 28/29/31/32 evidence were preserved. The existing Phase 32 regression file remains unchanged.

Protection verification: 841 baseline paths checked; only the three authorised tooling files above differ, with no unexpected protected differences. Frozen package, protected-source and TV candidate hashes pass. Application, frontend, Pinterest, Celery, authentication, recovery, migrations and production configuration were not modified. No production credential values were accessed. Production UNCHANGED means no task mutation; no live Docker/production lifecycle audit was run in this mock-only phase, and no claim is made about independent actors' activity.

## Exact separate approvals and remaining gates

Approval is requested **only for a separate exclusivity infrastructure/design implementation scope**: establish a dedicated non-production QA daemon/VM and broker identity, configure and test denial of all bypassing direct writer paths, and qualify durable journal/quarantine behavior. The target platform, bounded capacity/storage, access policy and exact setup patch must be reviewed before privileged setup. No approval to alter the existing production Desktop daemon, firewall or application is requested here. No privileged change, VM setup or broker infrastructure is implemented by this report.

An owner may instead provide an independently validated existing isolated backend meeting those properties. Either option requires new explicit endpoint/image-cache/capacity review; the launcher must not silently switch targets. Genuine independent security review by an accountable reviewer remains required, with provenance and decisions bound to the exact final code/configuration hashes. The same-model technical review here cannot supply that approval.

Only after those gates pass should the owner consider separate exact create-only approval for the four named stopped QA containers and two bounded RAM-backed volumes. No approval record is created now. Starts, runtime proof, lifecycle actions and exact-ID cleanup remain separate. Phase 24, Pinterest/shared-worker/authentication drift, transfer/migration and production release holds remain unchanged. Production deployment remains NO-GO.

Final assessment: local fail-closed launcher safeguards PASS under static/mock verification; genuine independent approval PENDING; resource exclusivity FAIL; overall Phase 33 objective PARTIAL and create-only provisioning BLOCKED.
