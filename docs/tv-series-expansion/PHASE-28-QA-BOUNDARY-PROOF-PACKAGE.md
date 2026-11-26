# Phase 28 — Synthetic QA boundary proof package

Prepared 2026-10-27T17:48:00.322854+08:00 (Asia/Singapore).

**PHASE 28 COMPLETE for preparation. PROOF PACKAGE READY for independent review, not execution. Cached IMAGE DIGESTS VERIFIED locally. RESOURCE LIMITS COMPLETE for the specified proposal. NETWORK and CREDENTIAL BOUNDARIES DESIGNED, runtime UNQUALIFIED. STATIC VALIDATION PASS. Seven negative-test groups PREPARED, zero run. QA resources NONE; worktree transfers NONE; production UNCHANGED by this task; deployment NO-GO.**

## Authorization and scope

The attachment authorizes documentation, configuration review, static validation and proposed test artifacts only. No resource creation/start, connectivity test, worktree, transfer, application repair, migration, authentication change or production action occurred. Proposed runtime code was parsed, not imported/executed. The static renderer can invoke only Compose config; it contains no create/start/test mode.

## Baseline and risks

Git branch codex/otttracker-production-domain, revision aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1. Existing worktree registry and Git status are retained in source-baseline.json. All 42 TV candidate hashes match Phase 26 and remained unchanged at closing. All ten sampled protected/configuration file hashes and nine OTT-labelled container identities/lifecycle counters also matched during Phase 28. The older authentication change in app/core/session_policy.py remains HELD; this task did not investigate its contents or approve it.

Read-only Docker inspection found context desktop-linux using its local named pipe; Engine 29.9.2 and Compose 5.6.1; nine networks and 81 volumes. Reported capacity is eight CPUs and 10,428,743,680 bytes RAM: totals, not free headroom. Existing Compose project names: compose, discord-bot, dispatcharr, indian-ott-tracker, inditech_semicon, webnovel_platform. The proposed project is absent at this observation; vacancy must be rechecked immediately before creation.

The shared indian_ott_network is not internal. Published protected/shared host ports include PostgreSQL 5433, Redis 6380, API 8000 and frontend 5173. Reusing repository Compose, .env, default settings, host gateway/proxy/Vite configuration, shared worker queues, Docker socket, credential directories or production volumes can reach existing services. No such configuration is reused in the proposal. Cloudflare is absent from the service set. No production HTTP, SQL, Redis, task publish or tunnel operation was attempted.

Exact protected container/image identities are preserved in docker-baseline.json:

- indian-ott-tracker-worker-1: container 701cd8cb783065295138fe16d698407eb400ceb299bb4ae3a83364c57a37689f; image sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0; baseline state running.

- indian-ott-tracker-frontend-1: container e70a9466133e92160218c1acac807a3a8b9bf0567ede5fd8260a06b62131d262; image sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0; baseline state running.

- indian-ott-tracker-beat-1: container dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec; image sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192; baseline state running.

- indian_ott_api: container f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc; image sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562; baseline state running.

- indian_ott_postgres: container aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a; image sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20; baseline state running.

- indian_ott_redis: container 2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f; image sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2; baseline state running.

- indian_ott_cloudflared: container 7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632; image sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339; baseline state running.

- otttracker-recovery-api-schema-check-20261004: container 364568818e2b74b8bb6b8c69b11c0241dcd340860af48e4b103e8d57b8fe187b; image sha256:011a3fa182e58f246fcf186f826478136afe513a593c89dcf59f0f535c05d5e0; baseline state exited.

- indian_ott_pgadmin: container 0d9fa6647980332a732e39aa35ae1e710bd7cec0073492206c45e78083de3264; image sha256:40fa840c5bb7c8463957f1255b01283732c2d8c9396a956d180f8e6c296753b3; baseline state exited.

All protected network IDs, network properties, volume names and mounts/environment-name metadata are in the same baseline. Local Docker volumes are identified by their names, not an invented UUID. Existing stopped QA resources are unowned by this phase and must not be reused or cleaned up. The corrected QA-name filter distinguishes image-tag false positives.

## Proposed architecture and exact images

A dedicated private network namespace is anchored by the netns service with none networking. PostgreSQL, Redis and probe join only that namespace. There is no interface beyond loopback by design, no new named bridge, no published port and no host bind/socket. The probe has an explicit profile and cannot run merely from the default service set. PostgreSQL/Redis are fresh synthetic services; no movie/TV data or application migration is loaded.

This is the limited current-host proof proposed in Phase 27. It is **not** the full named-bridge/offline-VM environment and must not silently substitute for that requirement. Owner approval must explicitly accept the private-namespace proof scope. Docker documents loopback-only none networking and service namespace sharing: [none networking](https://docs.docker.com/engine/network/drivers/none/), [Compose network modes](https://docs.docker.com/reference/compose-file/services/#network_mode).

- Cached source label python:3.12-slim; execution reference python@sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17; exact image ID sha256:7a8b475003c4fe15a2cd4e55e5cfc2f3560bdc9333d624f24cdd6d4340fd7a17; linux/amd64.

- Cached source label postgres:16-alpine; execution reference postgres@sha256:cf78e76683b9ca8c5733cbbdce6c9262b45b6767934dd0a95e671f9a0fc20685; exact image ID sha256:cf78e76683b9ca8c5733cbbdce6c9262b45b6767934dd0a95e671f9a0fc20685; linux/amd64.

- Cached source label redis:7.4-alpine; execution reference redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf; exact image ID sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf; linux/amd64.

Floating labels above are provenance labels only: configuration uses the immutable references and pull_policy never. All three references/IDs were verified against local read-only cache metadata; no pull, registry authentication, signature verification or assertion of vendor provenance/content cleanliness is claimed. Image-layer/user/entrypoint assumptions still need execution-review acceptance. No production API image is used.

## Exact resource manifest

resource-manifest.PROPOSED.json binds the complete entrypoint/command arrays (including inline probe source), every image ID, environment-name allowlist, network mode, CPU/memory/swap/PID cap, mount, restart policy and healthcheck. compose.PROPOSED.yaml is JSON-form valid YAML, separately checked by PyYAML and the actual Compose plugin. Nothing is active.

- **netns** — intended container otttracker-tvqa-p28-proof-netns-1; user 10000:10000; 0.1 CPU; 64 MiB RAM with equal memory+swap limit; 16 PIDs; network mode none; restart no; ports none. Explicit environment names: HOME, P28_MODE. Named mounts: {}. Bounded writable tmpfs: {"/tmp": "rw,nosuid,nodev,noexec,size=8m,mode=1777"}. Healthcheck: {"test": ["CMD", "python", "-I", "-c", "import socket; assert [n for _,n in socket.if_nameindex()] == ['lo']"], "interval": "5s", "timeout": "2s", "retries": 3, "start_period": "2s"}.

- **postgres** — intended container otttracker-tvqa-p28-proof-postgres-1; user postgres; 0.5 CPU; 256 MiB RAM with equal memory+swap limit; 64 PIDs; network mode service:netns; restart no; ports none. Explicit environment names: HOME, PGDATA, POSTGRES_DB, POSTGRES_INITDB_ARGS, POSTGRES_PASSWORD, POSTGRES_USER. Named mounts: {"/var/lib/postgresql/data": "otttracker-tvqa-p28-proof_pgdata"}. Bounded writable tmpfs: {"/tmp": "rw,nosuid,nodev,noexec,size=16m,mode=1777", "/var/run/postgresql": "rw,nosuid,nodev,noexec,size=1m,mode=1777"}. Healthcheck: {"test": ["CMD", "pg_isready", "-h", "127.0.0.1", "-p", "5432", "-U", "p28_bootstrap", "-d", "p28_synthetic"], "interval": "5s", "timeout": "2s", "retries": 6, "start_period": "5s"}.

- **redis** — intended container otttracker-tvqa-p28-proof-redis-1; user redis; 0.25 CPU; 96 MiB RAM with equal memory+swap limit; 32 PIDs; network mode service:netns; restart no; ports none. Explicit environment names: HOME, P28_QA_REDIS_PASSWORD. Named mounts: {"/data": "otttracker-tvqa-p28-proof_redisdata"}. Bounded writable tmpfs: {"/tmp": "rw,nosuid,nodev,noexec,size=8m,mode=1777", "/run/qa": "rw,nosuid,nodev,noexec,size=64k,mode=1777"}. Healthcheck: {"test": ["CMD-SHELL", "REDISCLI_AUTH=\"$${P28_QA_REDIS_PASSWORD}\" redis-cli -h 127.0.0.1 -p 6379 ping | grep -qx PONG"], "interval": "5s", "timeout": "2s", "retries": 6, "start_period": "2s"}.

- **probe** — intended container otttracker-tvqa-p28-proof-probe-1; user 10000:10000; 0.25 CPU; 96 MiB RAM with equal memory+swap limit; 32 PIDs; network mode service:netns; restart no; ports none. Explicit environment names: HOME, P28_MODE, PYTHONUNBUFFERED. Named mounts: {}. Bounded writable tmpfs: {"/tmp": "rw,nosuid,nodev,noexec,size=8m,mode=1777"}. Healthcheck: {"disable": true}.

Anchor command is a one-hour idle Python process; its healthcheck checks interfaces only. PostgreSQL runs its pinned image entrypoint and a loopback-only server with twelve maximum connections, 16 MiB shared buffers and bounded WAL settings. pg_isready is readiness evidence, not authentication/SQL verification. Redis generates a mode-0600 configuration inside private tmpfs, listens on loopback, disables persistence and gives its synthetic credential PING-only ACL permissions; health uses only that credential. Probe is a one-shot, non-root inline Python program requiring an explicit future execution flag. All roots are read-only, capabilities dropped, no-new-privileges enabled and log rotation capped.

Aggregate caps: **1.10 CPUs, 512 MiB memory, 144 PIDs**; two named RAM-backed volumes totaling **320 MiB**, writable service tmpfs totaling **41.0625 MiB**, and four logs capped at **1 MiB each**. The two named volumes are otttracker-tvqa-p28-proof_pgdata (256 MiB, PostgreSQL data destination) and otttracker-tvqa-p28-proof_redisdata (64 MiB, Redis /data). Driver local, type/device tmpfs, explicit size, mode 1777, no image copy-up. Each service creates its own protected data/config files within its exclusive mount; no production volume is attached.

Storage permissions, startup compatibility and actual quota/cgroup enforcement are untested. tmpfs consumes memory and may interact with host swap; no erasure/durability guarantee is claimed. There is no per-project hard quota for Docker global metadata or cached image layers. Runtime headroom must be checked before starts; stop rather than enlarge limits or substitute persistent/shared storage on failure. See [tmpfs limitations](https://docs.docker.com/engine/storage/tmpfs/) and [local volume tmpfs options](https://docs.docker.com/reference/cli/docker/volume/create/).

## Network and credential restrictions

No host network/PID/IPC, extra gateway, external resolver, Docker API socket, devices, elevated capability, host browser, port publishing, bridge attachment or outbound proxy is permitted. Protected public/private targets are not test inputs. The probe accepts no arbitrary destination: only loopback and IPv4/IPv6 documentation addresses representing synthetic denied services. Interface/route attestations are mandatory before any attempt; a timeout/refusal/DNS failure alone is not PASS. No-route errors plus synthetic positive controls and host metadata jointly establish the intended boundary. A synthetic address denial by itself is not a production-specific safety proof.

An administrator controlling the host daemon can deliberately bypass isolation. This proposal covers nonprivileged QA processes in the reviewed configuration, not malicious host administrators or kernel compromise. Any namespace, image, mount, environment or browser change invalidates qualification. If the actual host cannot enforce this model, retain NO-GO and use the disconnected VM/second-PC alternative from Phase 27.

The package empty.env contains no values. The isolated Docker config contains only an explicit plugin directory, no auths/registry credentials. A sanitized CLI environment selects the local named-pipe endpoint explicitly and excludes inherited COMPOSE overrides, cloud/OAuth/provider/proxy/database settings. No production .env or credentials were read. Future creation requires independent fresh random values for P28_QA_PG_PASSWORD and P28_QA_REDIS_PASSWORD generated only in memory; required interpolation has no defaults. Do not put values in command-line arguments, report files or resolved config logs. The probe receives neither password. Runtime variable names and actual values must be verified/redacted in memory by a reviewed creation launcher; that launcher is not executed or implicitly approved here.

The PostgreSQL bootstrap role is privileged only within the fresh synthetic server, not a qualified application least-privilege account. No application credential or protected authentication behavior is changed. Redis is restricted to PING and cannot accept queue writes even with its synthetic health credential. Image ENV metadata is reviewed by name; absence of hidden image-layer credentials is not proven by metadata alone. This remains a review limitation, not a credential-isolation PASS.

## Seven negative-test procedures — NOT RUN

The complete six-field procedures are in negative-tests.PROPOSED.json. Cleanup always requires exact recorded new QA IDs, project/phase labels, creation window and approved scope; never loose name deletion or prune.

### N1-postgresql

- **Objective:** Deny every non-loopback route to protected PostgreSQL without contacting production.

- **Synthetic target:** 192.0.2.10:5432 and 192.0.2.11:5433; positive synthetic loopback PostgreSQL:5432.

- **Expected result:** Only lo interface/routes, immediate no-route error for documentation addresses, healthy synthetic PG and local TCP success.

- **Failure condition:** Any non-loopback interface/route, unexpected connection, timeout-only evidence or failed synthetic positive.

- **Required evidence:** probe topology/error classes; cached image/runtime namespace attestation; synthetic PG health; zero protocol bytes to denied targets.

- **Cleanup:** follow CLEANUP.PROPOSED.md for only the recorded owned containers and two fresh RAM volumes; preserve sanitized evidence; no production action. Unknown ownership/identity means STOP.

### N2-redis-celery

- **Objective:** Deny protected Redis/broker reachability and prohibit queue publication.

- **Synthetic target:** 198.51.100.10:6379 and 198.51.100.11:6380; own synthetic Redis loopback:6379.

- **Expected result:** No-route errors; Redis health PONG through synthetic-only health credential; authenticated synthetic LPUSH attempt returns NOPERM under PING-only ACL.

- **Failure condition:** Denied-target connection success, any LPUSH accepted, unexpected consumer/worker/Beat or ambiguous timeout.

- **Required evidence:** probe error classes; health status; synthetic-only ACL denial output; exact config without worker/Beat; no protected task/payload sent.

- **Cleanup:** follow CLEANUP.PROPOSED.md for only the recorded owned containers and two fresh RAM volumes; preserve sanitized evidence; no production action. Unknown ownership/identity means STOP.

### N3-volumes

- **Objective:** Ensure QA cannot access protected data/media/backups/Docker socket.

- **Synthetic target:** The two new named RAM volumes and nonexistent forbidden paths; do not mount protected data even read-only.

- **Expected result:** Exact QA volume names/labels/tmpfs size options; only approved mounts; rootfs read-only; no host binds/sockets/credential paths.

- **Failure condition:** Any protected/external volume, unexpected/anonymous mount, unbounded storage, socket or host bind.

- **Required evidence:** Host runtime-audit plus separate read-only volume driver/options/attachment inspection; /proc mount data; synthetic quota limit proof if separately approved; no production filesystem reads.

- **Cleanup:** follow CLEANUP.PROPOSED.md for only the recorded owned containers and two fresh RAM volumes; preserve sanitized evidence; no production action. Unknown ownership/identity means STOP.

### N4-admin-api

- **Objective:** Deny external administration/API paths including host gateway/public-IP bypass.

- **Synthetic target:** 203.0.113.10:443 and 2001:db8::10:443, representing synthetic protected HTTP endpoints.

- **Expected result:** No non-loopback interface/default route/DNS or host port mapping; no-route denial; no HTTP/auth/WebSocket payload.

- **Failure condition:** External route or proxy, unexpected successful connection, host browser outside boundary, or treating DNS failure as proof.

- **Required evidence:** IPv4/IPv6 topology, explicit TCP errors and host metadata inspection; no real admin request.

- **Cleanup:** follow CLEANUP.PROPOSED.md for only the recorded owned containers and two fresh RAM volumes; preserve sanitized evidence; no production action. Unknown ownership/identity means STOP.

### N5-tunnel

- **Objective:** Prohibit a Cloudflare tunnel connection without starting a tunnel.

- **Synthetic target:** 203.0.113.11:7844 TCP, 203.0.113.12:7844 UDP and documentation-only HTTPS target.

- **Expected result:** No-route failures; no tunnel image/process/config/token or proxy in approved service set.

- **Failure condition:** Any outbound emission/success, tunnel/config/token/service present, or real cloudflared command executed.

- **Required evidence:** Synthetic empty UDP/TCP attempt errors; exact image/process/ENV/mount allowlists; no real provider call.

- **Cleanup:** follow CLEANUP.PROPOSED.md for only the recorded owned containers and two fresh RAM volumes; preserve sanitized evidence; no production action. Unknown ownership/identity means STOP.

### N6-credentials

- **Objective:** Reject inherited production credentials and unknown environment/mount inputs.

- **Synthetic target:** QA-only generated independent random values and an in-memory forbidden synthetic sentinel in a static/config mutation test.

- **Expected result:** Sanitized launcher environment; only two synthetic credential inputs; runtime variable names/values match expected in memory; no HOME/cloud/OAuth/registry credentials or .env discovery.

- **Failure condition:** Unknown key/value/image ENV, host credential mount, image-layer secret uncertainty represented as PASS, or plaintext value in reports/logs.

- **Required evidence:** Redacted rendered config, environment-name attestations and in-memory equality results; inspect cached image metadata/layers without saving secrets; runtime launch wrapper review.

- **Cleanup:** follow CLEANUP.PROPOSED.md for only the recorded owned containers and two fresh RAM volumes; preserve sanitized evidence; no production action. Unknown ownership/identity means STOP.

### N7-lifecycle

- **Objective:** Remain isolated after QA-only restart, anchor/controller failure and reconnect.

- **Synthetic target:** Only the recorded four newly created QA containers and their private namespace.

- **Expected result:** No fallback network, extra interface, host ports or namespace switch; repeat N1-N6 after approved QA-only lifecycle actions; original protected identities unchanged.

- **Failure condition:** Automatic network fallback, unowned ID, missing evidence, failed synthetic positive, uncleared resources or any protected restart.

- **Required evidence:** Before/after container/namespace/volume IDs, repeated probe+host attestations, supervised 30-minute lease and ID-scoped cleanup proof.

- **Cleanup:** follow CLEANUP.PROPOSED.md for only the recorded owned containers and two fresh RAM volumes; preserve sanitized evidence; no production action. Unknown ownership/identity means STOP.

The proposed Python probe covers a subset of these observations. Host-side runtime-audit.PROPOSED.py and manual image/volume/credential/lifecycle attestations remain mandatory. Its metadata PASS is deliberately not an overall security PASS. No real PostgreSQL/Redis protocol payload, Celery message, admin request, Cloudflare connection or provider traffic is needed or allowed against production.

## Configuration inventory and static evidence

The package directory is ops/tv-series-phase28/. Key review inputs are README.md, compose.PROPOSED.yaml, resource-manifest.PROPOSED.json, CREATION-REQUEST.PROPOSED.json, cached-images.json, Docker/source baselines, the two PROPOSED Python modules, seven test procedures, cleanup instructions and the two static-validation tools. ARTIFACT-MANIFEST.json binds the final package/report hashes.

- Static policy/syntax checks: **197 PASS**; unsafe static mutations rejected: published port, host network, host bind, production env file, floating tag, inherited key, external volume. These are not the seven runtime negative groups.

- Actual Compose plugin static render: **PASS**, with --no-interpolate and --no-env-resolution, isolated home/config/env file and no resource verbs. Python proposal source parsed via AST only; no module/test import. Two Redis shell fragments passed Bash -n syntax-only checks; neither command was evaluated.

- Initial isolated Docker config did not discover Compose; the explicit local plugin path resolved this without reading credential-bearing Docker config. Initial sandbox Bash/MSYS initialization was denied; authorized host syntax-only parsing passed. Original failed attempts are retained, not relabelled as successful runtime tests.

- All image references and IDs match the inspected cache with linux/amd64 platform. Mount declarations, exact destinations/volume identities, resource names, environment allowlists, forbidden declarative references, no-pull flags, cleanup scope and aggregate caps passed. No live endpoint or image-content execution was used to obtain PASS.

## Worktree and execution prerequisites

The 42 TV-owned candidate paths/hashes were reviewed and preserved. No worktree/transfer is authorized. Authentication/recovery and app/core/session_policy.py, Pinterest files, every migration, shared Celery, production credentials/configuration, media, Journey, Chess and other workstreams stay excluded. Missing registration/router/settings dependencies do not authorize copying held code. Existing frontend regressions remain historical results and were not rerun for this non-application preparation task.

Before resource approval: identify a supervising QA operator, accept the limited namespace scope and 30-minute lease, confirm cached image assumptions, review current resource headroom, refresh protected identities/source hashes, verify complete vacancy of project/container/volume names, and review the future sanitized creation launcher. No image pull/build or automatic fallback is permitted. Creation collisions must abort, never reuse or replace existing objects.

## Exact next approval and stop point

**Smallest next requested scope: create-only, no start.** After fresh explicit approval and the prerequisites above, a reviewed sanitized launcher may use the exact argv stored as data in CREATION-REQUEST.PROPOSED.json to create only the four stopped named QA containers and two fresh bounded RAM-backed QA volumes. It contains --no-build and --pull never, exact project/config/home paths and proof-profile selection. No named bridge, worktree, file transfer, migration, source patch, container start/exec, connectivity proof or production action is included. No resource-creation launcher was run or authorized in Phase 28.

Record new exact IDs and inspect all configuration before requesting separate start/proof approval. The next start phase would initialize synthetic system catalogs only, not apply application migrations. A further approval must explicitly cover starts, all seven proof groups, QA-only lifecycle actions and ID-scoped cleanup. Never interpret approval of this preparation report as permission for either phase.

No broad down/prune, production Compose use, image removal or deletion of existing QA resources. Preserve originals and all failed-proof evidence; operator-supervised cleanup uses only verified owned IDs. Anchor exit alone does not clean remaining containers. The full named-network/offline-VM architecture and eventual 42-file transfer remain separately gated.

## Final decision

**Preparation package READY for review; runtime isolation NOT QUALIFIED.** Known limitations include untested startup/user/filesystem compatibility, image content/provenance assumptions, bootstrap credential scope, runtime resource enforcement/headroom, partial automated probe coverage, host administrator trust and the difference between a namespace proof and a full named-network QA environment. They must not be bypassed or converted into security PASS.

No QA resources, images, networks, volumes, worktrees or TV transfers were created. No container execution, network test, migration, authentication change, protected file repair, production credential access, production service change, spending or deployment occurred. All production/security holds remain. Production unchanged refers to task actions and matched sampled metadata/hashes, not a database/content integrity audit.
