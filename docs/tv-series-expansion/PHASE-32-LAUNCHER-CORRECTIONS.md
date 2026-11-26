# Phase 32 — Guarded provisioning launcher corrections

27 October 2026, Asia/Singapore.

**Scoped corrections COMPLETE. Default dry-run PASS; inspection syntax PASS; collision protection PASS under static/mocked verification. External resource exclusivity FAIL/unestablished; live provisioning remains BLOCKED. Independent review PENDING. Production deployment NO-GO.**

## Baseline and root causes

Inspected the actual Phase 30 launcher, its 15 tests, Phase 30 report and Phase 31 findings. Before editing, the existing policy/package/protected-source/TV hash verification passed. Original tooling hashes are preserved in `ops/tv-series-phase32/baseline-hashes.json`. No historical report was rewritten.

The dry-run defect was in `main()` and `Launcher.run()`: approval validation led directly into the create transaction, with no planning branch. Missing approval caused refusal, not a dry-run. The listing defect was in `Launcher.inventory()`: it used `ls -aq` for all resource kinds. Docker volume/network listings have no `-a`. The original fake accepted arbitrary listing options, so passing tests did not detect the real CLI error.

## Exact changes

Modified:

- `ops/tv-series-phase30/guarded_provision.py`: offline dry-run, explicit execution selection, per-kind supported list commands, strict adapter command/environment checks, stricter inventory and proposal validation, fixed project lock, execution-boundary approval/exclusivity rechecks and engine identity comparison.
- `ops/tv-series-phase30/test_guarded_provision.py`: retained all 15 original test methods and their safety assertions. Updated only the synthetic fixture/harness for engine identity, explicit mock execution, injected mock approval/exclusivity callbacks, temporary lock isolation and the missing-approval execution case. No original method was removed.
- `ops/tv-series-phase30/policy-hashes.json`: renewed launcher/test digests and added the new regression-file digest. Existing frozen Phase 28 binding values were preserved. Renewing local hashes is not owner approval.

Added:

- `ops/tv-series-phase30/test_phase32_guards.py`: 24 new regression methods with parameterized negative cases.
- `ops/tv-series-phase32/verify_local.py`: repeatable syntax, frozen configuration, hash and mocked-suite verification. An outer subprocess mock prohibits real subprocess execution during tests; the existing adapter test installs its own nested mock.
- `ops/tv-series-phase32/baseline-hashes.json`, three `*-ls-help.txt` captures, `static-verification.json`, `mock-tests.txt` and `verification.json`: review/verification evidence.
- This report.

No application/frontend, production, Pinterest, Celery, authentication, recovery or migration file was modified. Frozen Phase 28 artifacts, Phase 29/31 evidence and prior reports remain unchanged. Existing dirty development work was preserved; no Git reset, stash, checkout, commit, worktree or file transfer occurred.

## Default dry-run and authorization

Both CLI and Python API default to an offline plan. It checks local package/source hashes and proposed identities, returns the six candidate names and zero network objects, and reports provisioning BLOCKED. It invokes no Docker command, generates no password, creates no attempt/config/lock directory and makes no Docker state change. A direct no-argument invocation was also verified.

CLI execution selection is exactly `--execute`. Abbreviations are disabled; misspellings, `--execute=true`, `--execute=false`, positional true/false, duplicate execute flags and conflicting dry-run/execute options fail before Docker. Supplying an approval path without `--execute` remains dry-run. The API accepts only actual boolean execution selection, rejecting strings, integers and None.

Execution requires the separately documented Phase 30 owner record, fresh attempt path, exact scope/policy digest, accountable operator, capacity acknowledgement and approval expiry within 30 minutes. Approval is reloaded/revalidated again immediately before the mutation boundary. The Python transaction also requires an authorization verifier and an external-exclusivity verifier; the synthetic successful transaction tests inject test-only callbacks. Unapproved or revoked execution stops before create. No real approval record was created or used.

The shipped external-exclusivity verifier always refuses execution because no approved global control exists. The CLI offers no flag, environment variable or owner-JSON boolean that bypasses it. Thus even a valid owner record plus `--execute` cannot provision using the current shipped CLI. Replacing this default requires a separately reviewed tooling change and renewed policy binding. Python callback injection is a trusted internal/test interface, not a security boundary against arbitrary code running as the same user.

## Supported read-only inspection syntax

Verified against installed Docker CLI help, captured locally without daemon access:

```text
docker container ls --all --quiet --no-trunc
docker volume ls --quiet
docker network ls --quiet --no-trunc
```

The launcher adds the fixed executable, isolated config and explicit local named-pipe endpoint. The quiet results are used directly; no conflicting format option is added. Adapter tests verify the exact translated argv and reject the old invalid volume/network forms. Inspection uses only list, inspect and an engine-ID info query; configuration rendering is read-only. There is no start/pull/build/removal fallback.

The adapter allows only the exact known inspection/config/create shapes, pinned image references and explicit child environment. Endpoint changes, inherited DOCKER_CONTEXT/other extra keys and arbitrary commands are rejected. The same nonempty Docker engine ID must be observed before preflight and immediately before the create boundary; the explicit endpoint is checked for each adapter call. This detects endpoint/engine drift in the mocked interval, not global daemon immutability.

Malformed JSON, duplicate JSON fields, malformed/duplicate listing lines, missing names/identities/ownership fields, incomplete inspection counts, list/inspect identity mismatches, duplicate inspected names/IDs and conflicting ownership metadata abort. Full production container environment values are not inspected; the adapter projects existing-container metadata inside Docker. Full QA inspections remain limited to the expected QA names/project after the create attempt.

## Collision and concurrency protection

`proposed_names()` independently validates the frozen proposal's project, exact service and volume sets, container identities, image references, namespace modes, absence of new network declarations, manifest agreement and unique six-resource names. Changed or ambiguous declarations stop before Docker. File hashes bind those declarations as well.

Vacancy rejects each candidate name in every resource kind, including a network using a container/volume name, and reserves the exact project name. Matching Compose project labels also reject unrelated-looking names. Cross-kind, per-kind and project-label negative cases are tested. Existing resources are never modified or removed. The exact create path still requires no-build, pull-never, no-recreate and the explicit four services. Preflight inventory is checked again before mutation; partial/unknown results cause STOP, one attempt only, with sanitized reconciliation evidence and no cleanup or retry.

The local lock now has one fixed project path beside the launcher, independent of caller attempt-directory parent. Exclusive file creation serializes cooperating invocations. A random ownership token is checked before releasing the owned lock; a changed token or stale/crashed hold requires investigation. A nested concurrent invocation test proves the second attempt reaches no Docker calls while the first holds the lock. No existing resource is deleted to obtain the lock.

## Why exclusivity remains blocked

Phase 31 found multiple development/Docker processes, no all-writer capture acknowledgement and no enforced reservation of the Desktop Docker namespace. Its idle-chat/process snapshots and vacant names were insufficient to prove that another client could not create resources between checks. This phase is scoped to local corrections and mocked testing; it did not repeat live resource/process investigations or stop any session/automation.

A local lock cannot constrain external Docker CLI clients, other development apps, schedulers or direct named-pipe API users. A timestamped JSON attestation cannot enforce that restriction. Capacity and exclusivity booleans therefore do not enable the shipped execution path. The external verifier is checked before any transaction Docker call and again immediately before the mutation in the mocked successful path; absence, failure or revocation blocks provisioning.

To resolve this gate, an owner must establish and independently review an enforceable access arrangement covering all clients for the capture interval, such as a separately approved dedicated QA daemon/VM with controlled client access. A changed daemon would require explicit endpoint, image, capacity and boundary review rather than silently substituting a target. No access-control, firewall, daemon or production change was made here. **RESOURCE EXCLUSIVITY remains FAIL/unestablished.**

## Verification

Executed:

```text
python ops/tv-series-phase32/verify_local.py
python ops/tv-series-phase30/guarded_provision.py
```

Results: **39 test methods PASS: 15 retained + 24 new; 0 failures and 0 errors.** Syntax validation compiles ASTs for four tooling files in memory. Frozen configuration validation passes **184 declaration checks** using the existing Phase 28 validator function without calling its evidence-writing main or importing/executing proposed runtime modules. Policy, frozen package, protected-source and TV candidate hashes pass before and after the suite.

The new suite covers default/explicit dry-run, explicit synthetic execution, approval scope/type/digest/expiry, malformed execution flags, valid approval with absent external exclusivity, correct real-adapter listing translation, existing-container metadata projection, container/volume/network/cross-kind collisions, ambiguous ownership, malformed/incomplete/duplicate responses, concurrent launches, external-fence or approval revocation, unknown/partial outcomes, changed proposal/policy and Docker endpoint/environment-context/engine changes. The tests do not prove runtime isolation, quotas, image contents or stopped-anchor compatibility.

Real Docker daemon operations: **0**. Actual Docker invocations were limited to the three installed CLI `--help` captures. All test resource/config/image/context responses were synthetic; all subprocess calls in the suite were mocked. QA resources created/started, networks/volumes created, pulls/builds, migrations, transfers and deployments: **NONE**. Production UNCHANGED refers to no task mutation, not a refreshed production integrity audit.

## Review requirements and next action

The two Phase 31 defects are corrected and regression-tested. Local tooling is ready for another create-only review, but resource creation remains **BLOCKED** by unestablished external exclusivity and absent owner approval. A fresh separate reviewer must assess these exact changed bytes, policy digests, adapter argv, malformed-response handling, dry-run/execute separation and external-verifier design. No new independent reviewer approval is claimed in Phase 32; independent review is **PENDING**.

Before any create-only approval: establish the external control, independently review its implementation and failure behavior, refresh live resource names/images/capacity, review the exact four-container/two-volume manifest and obtain separate owner approval. Starts, runtime proof groups, lifecycle tests and cleanup require their own scope. Phase 24 screen-reader qualification remains blocked; Pinterest migration, shared Celery, authentication/recovery drift, worktrees/transfers and production release holds remain unchanged. Deployment remains **NO-GO**.
