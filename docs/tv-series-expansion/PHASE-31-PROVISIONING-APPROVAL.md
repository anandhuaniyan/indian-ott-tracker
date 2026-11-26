# Phase 31 — Final QA provisioning approval review

27 October 2026, Asia/Singapore. Primary capacity/inventory capture: **20:03:33 +08:00**; additional read-only capacity and closing samples followed during this review.

**Review COMPLETE. Guarded launcher FAIL. Create-only provisioning BLOCKED. No resource-creation approval is requested while mandatory gates fail.** This conclusion supersedes Phase 30's conditional readiness implication without changing its historical report or implementation.

## Implementation verification

Inspected the actual `ops/tv-series-phase30/guarded_provision.py`, all 15 test methods and `policy-hashes.json`, rather than relying on the Phase 30 report. Reran:

```text
python -m unittest discover -s ops/tv-series-phase30 -p test_guarded_provision.py -v
```

**15 methods PASS, 0 failures/errors**, including the existing parameterized cases. All transaction Docker responses were mocked; the subprocess-boundary test mocked subprocess.run. Passing mocks do not establish runtime isolation or validate every real adapter command.

Two blocking findings remain in the unchanged implementation:

1. **Default dry-run: FAIL.** There is no dry-run/planning mode or explicit execute selector. `main()` at lines 318–339 accepts an approval file, validates it and directly calls the create transaction. Calls without approval fail without creating resources, but fail-closed refusal is not a default dry-run. Add a planning-only default and require an explicit execution option alongside approval.
2. **Real inventory command correctness: FAIL.** Line 96 sends `ls -aq` for containers, volumes and networks. Volume/network listing does not support `-a`. Read-only invocation of both exact commands against the installed CLI returned exit code 1: `unknown shorthand flag: 'a' in -aq`. No creation was attempted. The current real adapter cannot finish preflight. The mock at test lines 39–42 accepts these invalid arguments; the sole adapter-boundary test exercises `execute()`, not `DockerAdapter.__call__`. Fix the per-kind list options and add adapter translation tests before renewed review.

Other requested controls are present in source, with these limits:

- **Explicit authorization:** CLI requires exact approval scope, operator, time-limited approval, policy digest and capacity/exclusivity attestations. Unapproved `run()` calls stop. The JSON is a trusted operator record, not authenticated human consent; the imported Python API accepts caller booleans. Approval expiry is checked at CLI entry, not again immediately before create. No approval file was fabricated or used.
- **Credential inheritance:** the child environment is built from literal allowlisted values, with no parent environment inheritance. Only two independently generated synthetic values are added. Resolved configuration is compared for exact equality; image/service environment key and value checks reject mismatches. Existing container inspections project metadata without environment values. These code properties do not prove global absence of secrets or image-layer provenance.
- **Unexpected environment:** unexpected service/resolved fields and post-create container environment keys/values are rejected. Host variables are excluded rather than copied. The injected Python API/adapter remains trusted; it is not a hostile-code sandbox.
- **Collisions:** exact target names and matching project labels are rejected; a second inventory must match preflight. The real listing defect prevents exercising this gate successfully against Docker until fixed.
- **No recreation:** the sole create argv includes `--no-build --pull never --no-recreate` and the exact four services. There are no start/up/run/exec/remove/recreate recovery paths. No-recreate alone cannot prevent silent reuse in a race; an external exclusive capture interval remains mandatory.
- **Unknown outcome:** one create attempt only; timeout/nonzero/malformed/partial inspection causes STOP with sanitized evidence and best-effort read-only reconciliation. No automatic cleanup or retry. Failed resources would require separate exact-ID reconciliation.
- **Images:** package/source/policy hash checks passed in the rerun. Live cache checks below confirm all three immutable references and approved IDs/platforms. This establishes cache identity, not image supply-chain signatures or runtime behavior.

The launcher, tests and policy hashes were not repaired or modified in this review. No earlier phase was repeated or relabelled as runtime qualification.

## Refreshed resources and capacity

Read-only evidence is in `ops/tv-series-phase31/read-only-snapshot.json`, `vm-capacity.txt`, `docker-data-capacity.txt` and the closing text snapshots. The collector is `collect-readonly.ps1`. Initial sandbox Docker/CIM access was denied; the authorised read-only checks succeeded outside that restriction. The first collector attempt stopped on a missing optional health field; the corrected metadata template succeeded. An initial VM-system storage path was absent; the Docker Desktop distribution's actual data mount was then inspected. These failed observations were not treated as zero capacity or successful checks.

Docker context is `desktop-linux`; its endpoint equals the launcher's explicit `npipe:////./pipe/dockerDesktopLinuxEngine`. Engine 29.9.2 reports eight vCPUs and 10,428,743,680 bytes total memory, approximately 9.71 GiB. Current inventory contains **52 containers, 81 volumes and nine networks**. No proposed name or QA project label was present in the collected container/volume/network records. Closing container identities/names/states and volume names/labels matched the opening sample. Vacancy is a point-in-time result, not exclusivity.

All live cache references match the approved image IDs and linux/amd64 platform:

- Anchor and probe: `python@sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17`.
- Synthetic PostgreSQL: `postgres@sha256:cf78e76683b9ca8c5733cbbdce6c9262b45b6767934dd0a95e671f9a0fc20685`.
- Synthetic Redis: `redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf`.

Windows free physical memory was **4,694,472 KiB (4.48 GiB)**. Docker VM MemAvailable in the saved sample was **4,716,632 KiB (4.50 GiB)**. C: backing storage had **269,299,912,704 bytes (250.81 GiB)** free. The Docker data filesystem reported **901,856,528 KiB (860.08 GiB)** available. Backing space and virtual filesystem space are separate constraints. VM load average was 0.03/0.13/0.16. Running-container memory/CPU snapshots were collected read-only. These are unreserved snapshots, not sustained capacity guarantees.

**Resource capacity PASS for stopped/create-only scope.** Four stopped containers and two bounded RAM-backed volumes fit these observations with cached images and no pulls/builds. Declared eventual aggregate limits remain 1.10 CPUs, 512 MiB RAM, equal memory/swap caps and 144 PIDs; named tmpfs totals 320 MiB, service tmpfs 41.0625 MiB and logs are limited to 1 MiB per container. Creation does not reserve eventual CPU/RAM or execute initialization. No per-project global Docker metadata quota or secure-erasure guarantee is claimed. Starts must refresh capacity separately.

Existing OTTTracker worker, frontend, Beat, API, PostgreSQL and Redis were running and healthy. Cloudflared was running with no health status reported. Historical recovery schema-check and pgadmin containers were exited. API restart count was already one; other captured OTT restart counts were zero. Closing exact IDs, image IDs, state, started timestamps, restart counts and health fields matched opening observations. No API, SQL, Redis, worker payload or container exec was sent. Production UNCHANGED means no task mutation and matching sampled lifecycle metadata, not a production content-integrity audit.

## Separate review and exclusivity

A separate read-only agent `/root/phase31_review` reviewed the source/tests and proposed commands without participating in Phase 31 implementation or invoking Docker. Its findings are preserved in `ops/tv-series-phase31/independent-review.md`; the primary reviewer independently reproduced the list-flag failures. The agent shares the model and inherited context. External organizational/human independence cannot be established, and no owner approval evidence exists. **Independent review PENDING**, with concrete technical review completed and blocking findings unresolved.

Process inventory showed multiple Codex processes plus Docker Desktop/backend/agent processes. App chat inventory showed this active review and an idle repository chat, “Deploy OTTTracker SEO fixes”; the limited listing is not a global writer registry. The local Codex automations directory contained only `.run-jitter-salt`, with no automation.toml files found. That does not rule out other scheduler locations, other apps, hosts or direct Docker clients. No project ownership-hold file was present. No approving operator supplied a capture interval, all-writer acknowledgement or enforced Docker namespace reservation.

No observed resource collision or namespace change was found in the bounded snapshots. **Resource exclusivity FAIL because exclusive control cannot be established**, not because another particular process was proven to be modifying the namespace. No unrelated process, session, automation or service was stopped or altered. The launcher's local lock serializes cooperating invocations only; it does not establish the external prerequisite.

## Approval scope retained for a future review — not requested now

The exact candidate resource set remains:

- `otttracker-tvqa-p28-proof-netns-1`: 0.10 CPUs, 64 MiB memory/swap, 16 PIDs.
- `otttracker-tvqa-p28-proof-postgres-1`: 0.50 CPUs, 256 MiB memory/swap, 64 PIDs.
- `otttracker-tvqa-p28-proof-redis-1`: 0.25 CPUs, 96 MiB memory/swap, 32 PIDs.
- `otttracker-tvqa-p28-proof-probe-1`: 0.25 CPUs, 96 MiB memory/swap, 32 PIDs.
- `otttracker-tvqa-p28-proof_pgdata`: local tmpfs, 268,435,456-byte cap, mode 1777.
- `otttracker-tvqa-p28-proof_redisdata`: local tmpfs, 67,108,864-byte cap, mode 1777.

The full process/mount/healthcheck and service tmpfs declarations remain in the unchanged Phase 28 resource manifest. Expected future delta would be four newly created never-started containers and two new labelled QA volumes, zero network objects, ports, host binds, workload execution, migrations or production changes.

All checks did not pass, so no final executable creation request or approval file is issued. The exact historical proposed argv remains in Phase 29's creation-command amendment and the Phase 30 launcher. Do not bypass the launcher by executing that bare command. Before any exact creation-only request: fix default dry-run and list arguments, add adapter tests, renew hash bindings and review, establish external exclusivity, recheck approval immediately at the mutation boundary and refresh capacity/inventory/images.

Cleanup remains separate approval: inspect future recorded new IDs and verify exact names/images/labels, stopped state, creation window, mounts and baseline absence; remove only the four verified owned stopped IDs, then the two verified unattached fresh volumes. Unknown/running/unowned objects mean STOP. Never down, prune, force-remove or clean up by loose name matching. No cleanup was performed.

Phase 24 screen-reader qualification, seven runtime isolation groups, image-content assumptions, stopped-anchor compatibility, resource enforcement and lifecycle/cleanup qualification remain unresolved. Pinterest migration, shared Celery, authentication/recovery drift, worktrees/transfers and migrations remain held. Existing TV development through Phase 22 is preserved. No deployment is authorized.

## Final status

**PHASE 31:** COMPLETE (review completed; provisioning blocked)

**GUARDED LAUNCHER:** FAIL

**INDEPENDENT REVIEW:** PENDING

**RESOURCE CAPACITY:** PASS (create-only snapshot)

**RESOURCE EXCLUSIVITY:** FAIL

**CREATE-ONLY READINESS:** BLOCKED

**QA RESOURCES CREATED:** NONE

**PRODUCTION:** UNCHANGED

**DEPLOYMENT:** NO-GO

**APPROVAL REQUIRED:** Exact resource-creation scope, only after the blocking findings and exclusivity prerequisite are resolved. No approval requested or invented in this review.
