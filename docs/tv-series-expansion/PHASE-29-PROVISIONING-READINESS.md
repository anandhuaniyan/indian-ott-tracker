# Phase 29 — QA provisioning readiness review

Reviewed 2026-10-27T18:09:44.472366+08:00 (Asia/Singapore).

**Review COMPLETE. Provisioning BLOCKED.** Resource manifest PASS; production-name collisions NONE; cached image digests VERIFIED; resource limits PASS for stopped-resource creation; credential controls FAIL as an implemented provisioning gate; network design PASS for static create-only scope (runtime UNQUALIFIED); creation commands BLOCKED. QA resources NONE. Production unchanged by this task; deployment NO-GO.

## Scope and preservation

Read the Phase 28 report, README, frozen manifest, configuration, resource inventory, credential placeholders, proposed probes/audit and cleanup plan. This phase performed only read-only host/Docker inspection, static review and preparation of proposed corrections. No command that creates, starts, modifies or removes a Docker resource was executed. No container exec, image pull, worktree, transfer, schema migration, application repair, authentication change or network test occurred.

Current source branch codex/otttracker-production-domain; commit aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1. The 29 frozen Phase 28 artifact/report hashes match. Its declaration-policy validator was invoked against the refreshed protected inventory without invoking its main writer or proposed runtime modules: 184 declarations passed. Three proposed Python modules were AST-parsed, not imported. Historical Phase 28 totals (197 checks, seven static mutation rejections, Compose rendering and shell parsing) were preserved, not added to this review's count.

Closing checks: protected source differences []; TV candidate differences []; nine protected container identity/lifecycle differences []. No claim of a universal filesystem freeze, production-data integrity audit or session completion is made. Authentication drift, Pinterest ownership/migration, shared Celery and all release holds remain unresolved and excluded.

## Exact six resources — specification review PASS

The complete entrypoint/command arrays, healthchecks, environment allowlists, mount identities, resource caps and policy fields are bound by the unchanged Phase 28 resource-manifest.PROPOSED.json and compose.PROPOSED.yaml. No missing resource name or duplicate destination was found. These are declared specifications, not runtime-verification results.

### otttracker-tvqa-p28-proof-netns-1

- Image: python@sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17; exact image ID sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17.

- Limits: 0.1 CPUs, 64 MiB RAM, equal memory+swap cap, 16 PIDs. Root read-only; capabilities dropped; no-new-privileges; user 10000:10000.

- Network: none; published ports NONE; restart no. No worker, Beat, Cloudflare or application service.

- Environment names (including cached image defaults): GPG_KEY, HOME, LANG, P28_MODE, PATH, PYTHON_SHA256, PYTHON_VERSION. No values reported.

- Named mounts: {}. tmpfs destinations/options: {"/tmp": "rw,nosuid,nodev,noexec,size=8m,mode=1777"}.

- Entrypoint: null. Startup command is the complete reviewed array in resource-manifest.PROPOSED.json under services.netns.command; probe source hash is bound by the frozen package. It is not run by create-only provisioning. Healthcheck: {"test": ["CMD", "python", "-I", "-c", "import socket; assert [n for _,n in socket.if_nameindex()] == ['lo']"], "interval": "5s", "timeout": "2s", "retries": 3, "start_period": "2s"}.

### otttracker-tvqa-p28-proof-postgres-1

- Image: postgres@sha256:cf78e76683b9ca8c5733cbbdce6c9262b45b6767934dd0a95e671f9a0fc20685; exact image ID sha256:cf78e76683b9ca8c5733cbbdce6c9262b45b6767934dd0a95e671f9a0fc20685.

- Limits: 0.5 CPUs, 256 MiB RAM, equal memory+swap cap, 64 PIDs. Root read-only; capabilities dropped; no-new-privileges; user postgres.

- Network: service:netns; published ports NONE; restart no. No worker, Beat, Cloudflare or application service.

- Environment names (including cached image defaults): DOCKER_PG_LLVM_DEPS, GOSU_VERSION, HOME, LANG, PATH, PGDATA, PG_MAJOR, PG_SHA256, PG_VERSION, POSTGRES_DB, POSTGRES_INITDB_ARGS, POSTGRES_PASSWORD, POSTGRES_USER. No values reported.

- Named mounts: {"/var/lib/postgresql/data": "otttracker-tvqa-p28-proof_pgdata"}. tmpfs destinations/options: {"/tmp": "rw,nosuid,nodev,noexec,size=16m,mode=1777", "/var/run/postgresql": "rw,nosuid,nodev,noexec,size=1m,mode=1777"}.

- Entrypoint: ["docker-entrypoint.sh"]. Startup command is the complete reviewed array in resource-manifest.PROPOSED.json under services.postgres.command; probe source hash is bound by the frozen package. It is not run by create-only provisioning. Healthcheck: {"test": ["CMD", "pg_isready", "-h", "127.0.0.1", "-p", "5432", "-U", "p28_bootstrap", "-d", "p28_synthetic"], "interval": "5s", "timeout": "2s", "retries": 6, "start_period": "5s"}.

### otttracker-tvqa-p28-proof-redis-1

- Image: redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf; exact image ID sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf.

- Limits: 0.25 CPUs, 96 MiB RAM, equal memory+swap cap, 32 PIDs. Root read-only; capabilities dropped; no-new-privileges; user redis.

- Network: service:netns; published ports NONE; restart no. No worker, Beat, Cloudflare or application service.

- Environment names (including cached image defaults): HOME, P28_QA_REDIS_PASSWORD, PATH, REDIS_VERSION. No values reported.

- Named mounts: {"/data": "otttracker-tvqa-p28-proof_redisdata"}. tmpfs destinations/options: {"/tmp": "rw,nosuid,nodev,noexec,size=8m,mode=1777", "/run/qa": "rw,nosuid,nodev,noexec,size=64k,mode=1777"}.

- Entrypoint: ["/bin/sh", "-ec"]. Startup command is the complete reviewed array in resource-manifest.PROPOSED.json under services.redis.command; probe source hash is bound by the frozen package. It is not run by create-only provisioning. Healthcheck: {"test": ["CMD-SHELL", "REDISCLI_AUTH=\"$${P28_QA_REDIS_PASSWORD}\" redis-cli -h 127.0.0.1 -p 6379 ping | grep -qx PONG"], "interval": "5s", "timeout": "2s", "retries": 6, "start_period": "2s"}.

### otttracker-tvqa-p28-proof-probe-1

- Image: python@sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17; exact image ID sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17.

- Limits: 0.25 CPUs, 96 MiB RAM, equal memory+swap cap, 32 PIDs. Root read-only; capabilities dropped; no-new-privileges; user 10000:10000.

- Network: service:netns; published ports NONE; restart no. No worker, Beat, Cloudflare or application service.

- Environment names (including cached image defaults): GPG_KEY, HOME, LANG, P28_MODE, PATH, PYTHONUNBUFFERED, PYTHON_SHA256, PYTHON_VERSION. No values reported.

- Named mounts: {}. tmpfs destinations/options: {"/tmp": "rw,nosuid,nodev,noexec,size=8m,mode=1777"}.

- Entrypoint: null. Startup command is the complete reviewed array in resource-manifest.PROPOSED.json under services.probe.command; probe source hash is bound by the frozen package. It is not run by create-only provisioning. Healthcheck: {"disable": true}.

### otttracker-tvqa-p28-proof_pgdata

Driver local; type/device tmpfs; options size=268435456,mode=1777; no external volume or host bind; destination is the corresponding exclusive service mount above. No image data copy-up. Cleanup is restricted to this fresh owned volume after container detachment/ownership verification. No persistent production data is copied.

### otttracker-tvqa-p28-proof_redisdata

Driver local; type/device tmpfs; options size=67108864,mode=1777; no external volume or host bind; destination is the corresponding exclusive service mount above. No image data copy-up. Cleanup is restricted to this fresh owned volume after container detachment/ownership verification. No persistent production data is copied.

Aggregate eventual runtime caps: 1.10 CPUs, 512 MiB memory, 144 PIDs; named tmpfs 320 MiB, per-service tmpfs 41.0625 MiB, log rotation at 1 MiB per container. Exact caps are specified; global Docker metadata/image-store usage has no per-project hard quota. Stopped-container creation does not reserve/consume the declared workload CPU or initialize the synthetic databases. Permission/user/startup/actual quota enforcement remain runtime checks and are not approved here.

## Production separation and image verification

Read-only current inventory contains nine networks and 81 volumes, plus all container and Compose project names. None of the four proposed names, two volume names or proposed project name is occupied. No new named bridge is proposed; the built-in none driver is not removed/replaced, and the namespace anchor is dedicated to this project. The proposed modes do not attach to indian_ott_network or other protected networks. Existing production ports/volumes cannot be reused through the reviewed mount/port declarations.

- python@sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17: cache ID matched sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17; linux/amd64; reference still present.

- postgres@sha256:cf78e76683b9ca8c5733cbbdce6c9262b45b6767934dd0a95e671f9a0fc20685: cache ID matched sha256:cf78e76683b9ca8c5733cbbdce6c9262b45b6767934dd0a95e671f9a0fc20685; linux/amd64; reference still present.

- redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf: cache ID matched sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf; linux/amd64; reference still present.

This verifies immutable local cache references, not registry signatures, supply-chain provenance or arbitrary hidden image content. No images were pulled or executed. Protected identities are retained in docker-baseline.json and compared at closing; other existing/stopped workloads are not available for reuse or cleanup.

## Host capacity and limits — PASS for create-only scope

Windows reports 7.48 GiB free physical RAM. Docker VM MemAvailable is 4.65 GiB of approximately 9.71 GiB total; VM load average was 0.39 0.22 0.22 1/1065 3372125. Windows CPU snapshot was 19% across 24 logical processors; Docker exposes eight vCPUs. Running-container metrics were collected read-only. These snapshots are unreserved headroom, not sustained benchmark guarantees.

The observed default Docker data VHD is under C:/Users/anadh/AppData/Local/Docker/wsl/disk. C: has 251.68 GiB free. The Docker VM data mount reports 901,933,236 KiB available (about 860.15 GiB virtual filesystem space). Host backing-space and VM filesystem space are distinct constraints. Read-only df emitted warnings for stale missing D: aliases; usable Docker-data and C: results were obtained and no filesystem repair was attempted.

The small stopped-resource metadata/volume allocations and cached-layer reuse fit this snapshot. Future running limits also have apparent headroom, but starts remain unauthorized and must recheck memory/storage/CPU immediately beforehand. RAM-backed mounts may be charged to cgroups and host swap; do not claim secure erasure or absence of host swap. No new pull/build budget or global disk quota is implied. On low capacity, abort rather than enlarge limits or prune shared resources.

## Credential controls — FAIL for provisioning assurance

The declarations have no service env_file, credential mount, host bind, Docker secret/config reference or inherited bare variable. Only two required P28 synthetic input names appear. Redis permits PING only; probe receives no database/cache password. PostgreSQL retains a bootstrap superuser only in the fresh synthetic server, not a qualified application account.

However, Phase 28 explicitly supplies no provisioning launcher. render_static.py clears environment for static config rendering only; its behavior does not govern the standalone create argv. A human or ordinary shell can still supply pre-existing values for the two interpolation inputs, bypass freshness checks or use an unintended environment/config. No resolved-config/secret-value comparison is performed by the data-only creation request. Shell/env-file/image precedence matters: [official Compose environment precedence](https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/).

The gate requires an implemented, independently reviewed launcher that constructs an allowlisted child environment, selects only the local endpoint/isolated Docker config, generates independent fresh synthetic values in memory, resolves configuration in memory, rejects every unexpected field/value/mount and never logs credentials. No production credential value was read or printed by this review. The failure is missing enforcement, not evidence of an actual credential leak.

## Network design — static PASS, runtime UNQUALIFIED

The anchor is none-networked, DNS loopback only, and peers share only that namespace. No host network/gateway aliases, published ports, proxy variables, Docker socket, devices or privileged/network capabilities are declared. Literal IPs, Desktop host gateways, public internet, protected published ports and shared broker networks have no intended non-loopback route. No Cloudflare or Celery process is defined.

For stopped creation the control is absence of any executing workload; it is not a demonstrated no-egress proof. After separate start approval, inspect interfaces/routes and all seven synthetic test groups. Host administrator power and cached image assumptions remain outside the nonprivileged QA boundary. No network tests ran. The namespace is unavailable until started; if this engine rejects creating peers against a stopped anchor, abort with partial-state evidence. Do not start the anchor or change network mode to make creation succeed without new approval. [Compose network modes](https://docs.docker.com/reference/compose-file/services/#network_mode).

## Creation-command findings — BLOCKED

The original argv is retained in creation-command-amendment.PROPOSED.json. It selects the intended local endpoint/project/file/profile and contains create, --no-build and --pull never. Correct create-only semantics do not start entrypoints or healthchecks; starts are a separate operation. [Docker create documentation](https://docs.docker.com/reference/cli/docker/container/create/).

It lacks --no-recreate. Compose documents that flag as the protection against recreating existing containers. Current vacancy is only a point-in-time observation; bare create is not a reject-on-collision guarantee, and volume names can also be reused. [Compose create options](https://docs.docker.com/reference/cli/docker/compose/create/), [volume reuse behavior](https://docs.docker.com/reference/cli/docker/volume/create/).

A separate inactive amendment adds --no-recreate and the explicit four service names. No Phase 28 file was amended. That flag alone is insufficient because silently reusing an existing resource is also prohibited: the launcher must reject all pre-existing target names/IDs, enforce a QA-project ownership hold, verify fresh volume labels/options before acceptance, compare the exact new resource set against its preflight inventory and fail on partial/unknown outcome. Never add force-recreate, remove-orphans, up, run, start, exec, pull or build. Never auto-clean unknown objects.

Exact proposed argv (DATA ONLY; not approved/executed):

[
  "docker",
  "--config",
  "C:\\Users\\anadh\\Development\\indian-ott-tracker\\ops\\tv-series-phase28\\empty-docker-config",
  "--host",
  "npipe:////./pipe/dockerDesktopLinuxEngine",
  "compose",
  "--project-name",
  "otttracker-tvqa-p28-proof",
  "--project-directory",
  "C:\\Users\\anadh\\Development\\indian-ott-tracker\\ops\\tv-series-phase28",
  "--env-file",
  "C:\\Users\\anadh\\Development\\indian-ott-tracker\\ops\\tv-series-phase28\\empty.env",
  "-f",
  "C:\\Users\\anadh\\Development\\indian-ott-tracker\\ops\\tv-series-phase28\\compose.PROPOSED.yaml",
  "--profile",
  "proof",
  "create",
  "--no-build",
  "--pull",
  "never",
  "--no-recreate",
  "netns",
  "postgres",
  "redis",
  "probe"
]

The expected future effect after all gates pass would be four new containers in created/stopped state and two fresh named RAM volumes; no new bridge, entrypoint/healthcheck execution, database initialization, migration, port listener, worker/tunnel, production call, worktree or transfer. Until the guarded launcher is reviewed, those effects are a proposal rather than an execution guarantee.

## Cleanup commands — templates only

cleanup-command-templates.PROPOSED.json defines the exact endpoint/argv templates below. New container IDs do not exist yet. Never substitute existing production or loosely discovered IDs. Validate the future run manifest, exact names/image IDs, project/phase labels, creation window, stopped state, mounts and volume ownership; then obtain separate cleanup approval. Running/unknown state means STOP; no force removal, broad stop, down or prune.

- ["docker", "--host", "npipe:////./pipe/dockerDesktopLinuxEngine", "container", "rm", "<EXACT_RECORDED_NEW_PROBE_ID>"]

- ["docker", "--host", "npipe:////./pipe/dockerDesktopLinuxEngine", "container", "rm", "<EXACT_RECORDED_NEW_REDIS_ID>"]

- ["docker", "--host", "npipe:////./pipe/dockerDesktopLinuxEngine", "container", "rm", "<EXACT_RECORDED_NEW_POSTGRES_ID>"]

- ["docker", "--host", "npipe:////./pipe/dockerDesktopLinuxEngine", "container", "rm", "<EXACT_RECORDED_NEW_NETNS_ID>"]

- ["docker", "--host", "npipe:////./pipe/dockerDesktopLinuxEngine", "volume", "rm", "otttracker-tvqa-p28-proof_pgdata"]

- ["docker", "--host", "npipe:////./pipe/dockerDesktopLinuxEngine", "volume", "rm", "otttracker-tvqa-p28-proof_redisdata"]

Volumes must have no remaining attachments, match the recorded fresh tmpfs options/labels and be absent from the protected baseline. Container cleanup uses future opaque IDs, not a name-only deletion rule. RAM-backed synthetic removal is deliberately irreversible; source, images, protected networks/volumes and historical work are preserved. No cleanup command was executed.

## Remaining blockers and approval decision

1. Implement/review the guarded creation launcher and prove its credential/collision/unknown-outcome behavior using static inspection and mock-only tests. This report prepares the required contract; it does not pretend such enforcement exists.
2. Review/adopt the proposed no-recreate/explicit-services amendment without modifying the frozen Phase 28 package implicitly.
3. Refresh package/image/source hashes, names and headroom at the future execution boundary; confirm a supervising QA operator and exclusive QA project capture interval. No production maintenance ownership or release hold is altered.
4. Keep all starts, runtime network/credential tests, migrations, repairs, worktrees, 42 transfers and production operations outside creation-only authorization.

**Provisioning approval is not requested while these mandatory static assurance gates fail.** Once the launcher/amendment review passes, request explicit creation-only approval naming the exact four containers, two volumes, pinned digests, caps, commands and cleanup policy above. Approval of this review itself does not authorize creating anything.

Review conclusion: the frozen specifications, names, images and capacity are suitable for a constrained create-only proposal, but current credential/creation enforcement is incomplete. Do not execute the bare Phase 28 command. Production and all holds remain unchanged; deployment NO-GO.
