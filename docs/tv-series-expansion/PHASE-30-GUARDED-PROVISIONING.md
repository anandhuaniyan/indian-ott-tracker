# Phase 30 — Guarded QA provisioning

27 October 2026, Asia/Singapore.

**Implementation and mock verification COMPLETE. Ready for separate owner review and conditional create-only approval. No provisioning approval was granted or exercised. Production deployment remains NO-GO.**

## Scope and exact changes

Read the Phase 26 isolation plan, Phase 27 QA plan, Phase 28 boundary proof package, Phase 29 provisioning readiness report and Phase 28 README. Continued the missing Phase 29 enforcement work; did not repeat earlier qualification or development phases. Existing Phase 28/29 proposals and evidence remain unchanged.

Added only:

- `ops/tv-series-phase30/guarded_provision.py`: guarded transaction, approval-file CLI and Docker adapter.
- `ops/tv-series-phase30/test_guarded_provision.py`: standard-library tests with in-memory Docker responses and a mocked subprocess boundary.
- `ops/tv-series-phase30/policy-hashes.json`: SHA-256 binding of the reviewed Phase 28 manifest, secret-free rendered reference, source baseline, launcher and tests. This is a local review binding, not a signature or an independent authorization system.
- This report.

No production, Pinterest, shared Celery, authentication, recovery, application, frontend, migration, existing operations or historical report file was modified. Extensive pre-existing development changes were preserved. No branch switch, stash, reset, clean, worktree, transfer, deployment or migration occurred.

## Enforced transaction

The launcher accepts only the frozen Phase 28 package. It validates all package manifest hashes, protected source hashes and TV candidate hashes before preflight and again before mutation. Any drift aborts; it never repairs held files. The known cached image IDs and linux/amd64 platform must still match; no image fallback, pull or build exists.

Child processes inherit no environment values. The host environment is an explicit mapping of Windows system paths, fixed Docker executable path, fresh attempt-local HOME/USERPROFILE/Docker configuration and disabled default env discovery. No inherited PATH, proxy, COMPOSE override, cloud credential or synthetic password is accepted. The empty Docker config has only the fixed Docker Compose plugin directory; the explicit empty Phase 28 env file is hash-bound. The endpoint is always `npipe:////./pipe/dockerDesktopLinuxEngine`.

Two independent 32-byte cryptographically random hex passwords are generated in memory. Only `P28_QA_PG_PASSWORD` and `P28_QA_REDIS_PASSWORD` are added to the child environment. They are never supplied as CLI arguments, printed, saved in rendered evidence or recovered from an existing env file. Resolved Compose JSON is compared in memory for full structural equality against the frozen rendered reference with only the two authorized secret locations replaced. Unexpected fields, mounts, environment names or values abort. Image environment keys are checked against the reviewed cache; post-create values must exactly match the currently inspected pinned image defaults plus the explicit service overrides.

Docker necessarily stores synthetic credentials in the created container metadata. They are not durable application credentials, and process memory is not claimed to provide secure erasure. The Docker administrator remains trusted. The adapter suppresses raw stdout/stderr on failures; launcher exceptions and result evidence contain fixed messages or resource identities only. Existing container inspection projects non-secret identity/state/label fields inside Docker; full configuration inspection is restricted to exact QA names with matching project labels after create has been attempted.

All containers, volumes and networks are inventoried, including stopped containers. Every proposed container/volume name, the project name and any matching Compose project label cause rejection before create. A second inventory must equal preflight immediately before create. An exclusive local project hold prevents concurrent launches through this tool; an operator must separately hold all other Docker writers. Docker Compose has no cross-client atomic project reservation. An uncooperative client can race a preflight; the hold is an operational prerequisite, not an engine-wide security lock. The post-create delta detects unexpected additions and changes to captured existing metadata.

The only mutation is the reviewed Phase 29 amendment, now enforced by the launcher:

```text
compose [fixed project/directory/env-file/file/profile options]
create --no-build --pull never --no-recreate netns postgres redis probe
```

The exact prefix is constructed in `Launcher.__init__`: absolute Docker executable, fresh isolated Docker config, fixed local endpoint, project `otttracker-tvqa-p28-proof`, Phase 28 project directory, empty.env, compose.PROPOSED.yaml and profile proof. No caller supplies extra Docker options or service names.

Expected additions are exactly:

- `otttracker-tvqa-p28-proof-netns-1`
- `otttracker-tvqa-p28-proof-postgres-1`
- `otttracker-tvqa-p28-proof-redis-1`
- `otttracker-tvqa-p28-proof-probe-1`
- `otttracker-tvqa-p28-proof_pgdata`
- `otttracker-tvqa-p28-proof_redisdata`

No new network object is accepted. Containers must be newly created, never started, use the pinned image IDs and reviewed users/processes, and match project/service/phase labels, exact environment values, namespace, CPU/memory/swap/PID limits, read-only roots, capabilities, security options, tmpfs, logging and healthchecks. Named mounts must have NoCopy enabled and exact volume sources/destinations; binds and extra mount types are rejected. The two new volumes require the exact local tmpfs options and project/volume/phase ownership labels. Limits remain 1.10 CPUs, 512 MiB memory and 144 PIDs in aggregate, 320 MiB named tmpfs and the frozen per-service tmpfs/log caps.

Pre-existing resources cannot be recreated, silently accepted as success or cleaned up. A fresh attempt directory is mandatory. Create is attempted at most once. Any timeout, nonzero exit, malformed response, partial delta, reuse, metadata mismatch or inspection failure leaves STOP evidence and attempts read-only reconciliation where possible. No automatic retry, start, rollback, removal, down, prune or cleanup exists. The local ownership hold is released after the attempt; a crashed launcher can leave a stale hold that requires manual investigation. Failed or unknown Docker resources remain for separately approved exact-ID reconciliation/cleanup. Never change network mode or start the anchor to make stopped-peer creation succeed.

## Separate approval interface

No approval file was created. A future supervising owner must independently review the launcher and frozen package, accept the limited namespace proof design and image provenance assumptions, obtain an exclusive Docker capture interval, and refresh host/VM CPU, memory and backing-storage headroom. Capacity and external writer exclusivity are owner attestations; the launcher does not invent them from historical snapshots.

The CLI requires `--approval-file` and a fresh direct child directory under `ops/tv-series-phase30` supplied with `--attempt`. The approval JSON must contain exactly these fields:

```json
{
  "project": "otttracker-tvqa-p28-proof",
  "scope": "create-only-no-start",
  "operator": "<accountable approving operator>",
  "expires_at": "<timezone-aware ISO timestamp within the next 30 minutes>",
  "exclusive_hold": true,
  "capacity_checked": true,
  "policy_sha256": "<SHA-256 of the reviewed policy-hashes.json>"
}
```

This is an explicit operator record, not cryptographic proof of human consent. It must not be manufactured by an unattended run. Review the exact six names, image digests, caps and no-cleanup policy above as part of approval. Changes to policy inputs require renewed review and a matching policy digest. Invocation was not performed in this phase. Subsequent start/proof, lifecycle tests and cleanup need their own scope and approval.

## Verification and results

Executed:

```text
python -m unittest discover -s ops/tv-series-phase30 -p test_guarded_provision.py -v
```

**15 test methods PASS**, including parameterized subcases for nine name/project collisions, three unsafe resolved configurations and ten unsafe post-create mutations. The success test checks the exact create suffix, one mutation, explicit host environment, no forbidden lifecycle verbs and absence of synthetic values from argv/evidence. Other tests cover approval absence, exclusive hold, attempt reuse, hostile parent environment, cached image mismatch, changing preflight inventory, changed existing resource metadata, create timeout, failed timeout reconciliation and suppression of subprocess diagnostics. All Docker calls were fake. The subprocess adapter test mocked `subprocess.run`; it did not invoke Docker.

Initial verification failed because the sandbox's default Windows temporary-directory location denied access/cleanup; tests now use disposable directories inside the new Phase 30 directory. That unsuccessful run is not counted as a passing verification. Final verification also passes the unchanged Phase 28 package/protected-source/TV hash comparisons. No claim of a universal filesystem freeze or database/content integrity audit is made.

Real Docker CLI calls: **0**. Real created/started resources: **0**. Image pulls/builds: **0**. Runtime proof groups: **NOT RUN**. No real credential values were read by this phase's mock tests. No runtime module or proposed probe was imported/executed.

## Remaining blockers and decision

The missing launcher, credential allowlists, collision rejection and no-recreation enforcement are implemented and mock-tested. **The create-only proposal is ready for separate owner review/approval, conditional on independent launcher review and refreshed execution-boundary prerequisites. It is not currently authorized to execute.**

Live Docker/Compose behavior remains untested, including strict normalized JSON compatibility, stopped-anchor namespace acceptance and image/user/filesystem behavior. Unexpected normalization fails closed and requires review, not relaxed allowlists. Image supply-chain/layer provenance remains an explicit trust assumption. Capacity and external ownership holds must be refreshed by the operator; local launcher serialization cannot constrain other Docker clients. The create-only approval window is not an automatic resource cleanup lease.

Phase 24 manual screen-reader qualification remains BLOCKED. All seven runtime isolation procedures, credential/runtime/mount/quota/lifecycle qualification and supervising cleanup remain unperformed and separately gated. The 42-file transfer, worktrees, application startup and migrations are not authorized. Pinterest ownership/migration, shared Celery changes, authentication/recovery and session-policy drift remain HELD. TV implementation through Phase 22 is preserved. Production deployment remains **NO-GO**.
