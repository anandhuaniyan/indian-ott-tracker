# Phase 27 — Safe local QA isolation plan

27 October 2026, Asia/Singapore.

**Phase COMPLETE for design/read-only inspection. QA destination NOT YET QUALIFIED; network isolation UNQUALIFIED; credential isolation UNQUALIFIED; transfers NOT EXECUTED; deployment NO-GO.**

No enforcement or negative connectivity test has been run. The current proposed worktree is unsafe for execution until those gates pass. Prior temporary filesystem stability is not a production safety boundary.

## Evidence and actual environment

Reviewed PHASE-26-STAGE-A-PREEXECUTION-REVIEW.md. Its 42 TV candidates, 26 Pinterest ownership holds, six migration holds, one shared Celery hold and zero executable transfers remain unchanged.

The sandbox Docker socket was inaccessible. Authorized read-only host Docker list/inspect queries succeeded: context desktop-linux, local named-pipe endpoint, Engine 29.9.2, nine networks and 81 named/anonymous volumes. No container command was executed. Evidence is in ops/tv-series-phase27/docker-inventory.json.

Nine OTT-labelled containers were inspected. API, frontend, PostgreSQL, Redis, worker, Beat and Cloudflare were running; pgAdmin and a prior recovery schema-check container were stopped. The shared bridge indian_ott_network is not internal. Published loopback ports include frontend 5173, API 8000, PostgreSQL 5433, Redis 6380 and stopped pgAdmin 5050. These ports must be treated as protected/shared, not assumed disposable because they use localhost.

Five container names identify old multiplayer QA resources, all stopped. Other unrelated workloads also share this daemon. The original broad QA-name matcher included image-tag false positives; the evidence explicitly records the corrected name-only matches. Neither stopped status nor a QA name establishes ownership, safe reuse, current credential contents or permission to remove a resource.

Existing protected volume names include indian-ott-tracker_ott_postgres_data, indian-ott-tracker_ott_media_data, indian-ott-tracker_ott_private_uploads, analogous project_ott_* volumes and a prior backup volume. No volume contents were read. None may be mounted, reused or cleaned up by QA.

Closing inspection of the same nine OTT-labelled containers found matching IDs, image IDs, states, start times and restart counts. The existing API restart count was one at both observations, not a restart caused by this task. This is lifecycle metadata, not a fresh API health, database or media audit.

## Configuration paths and accidental production access

The inspection did not load settings, import application modules, render the live Compose environment or read production .env values.

- docker-compose.yml loads repository .env into API/worker/Beat, defines fixed service names/shared networks and mounts persistent storage. Reusing its project, services, overrides or working directory can select existing resources.
- app/config/settings.py uses BaseSettings and relative .env loading. Its source defaults point at shared host PostgreSQL/Redis ports. Inherited environment variables can replace defaults; a new Git branch does not change this.
- app/database/connection.py constructs its engine from those settings at import. Tests and collection imports can therefore acquire dangerous configuration before an explicit application launch.
- The current Celery app takes its broker/backend from Redis settings and imports movie/series tasks plus the unresolved app.tasks addition. Starting the shared worker or Beat can publish jobs, consume existing queues or invoke notification/database handlers.
- frontend/vite.config.js proxies /api to the host API port. Frontend requests use /api/v1 routes; a host browser or reused development proxy can send private requests and cookies to the wrong API even if backend QA containers are isolated.
- frontend/nginx.conf routes API traffic to api:8000. Its public domains and crawler upstream configuration must not be copied into QA.
- Compose starts cloudflared with a read-only host configuration directory. The default config file exists and contains ingress for otttracker.in, www.otttracker.in and origin.otttracker.in to frontend:80, with a final 404 rule. It references credential material; credential files and tunnel identifiers were not collected. Shell overrides or remote-managed routing remain possible. This is configuration evidence, not a live ingress probe.

The protected public API surface is https://otttracker.in/api/v1/ and corresponding www/origin ingress. Private administration/authentication paths and WebSocket routes must not be exercised as QA targets. No production HTTP request, authentication attempt, SQL connection or Redis request was made in this phase.

Docker bridge names alone do not establish denial: bridge networking normally supplies external connectivity and published ports can cross network boundaries. See [Docker bridge networking](https://docs.docker.com/engine/network/drivers/bridge/) and [published ports](https://docs.docker.com/engine/network/port-publishing/). Docker Desktop exposes special host/gateway names and integrates proxy/VPN traffic, so LAN, host gateways, literal IPs and alternate address families must be covered. See [Docker Desktop networking](https://docs.docker.com/desktop/features/networking/networking-how-tos/).

## Proposed boundary and trust model

Protect against accidental/misdirected QA code, imported settings, external HTTP clients, worker publication and browser calls. QA processes must have no host administrative rights, Docker API, host namespace access, production filesystem mounts or credential delivery.

A host administrator can deliberately reconnect networks, mount volumes or inject secrets. This plan cannot prevent a malicious privileged host operator or promise immunity to kernel/daemon exploits. Qualification applies to the exact inspected runtime configuration and nonprivileged QA processes. Changes to network modes, mounts, images, environment or browser placement invalidate it.

### Full named-network environment

The proposed complete environment uses a dedicated offline VM or a second PC with no host/LAN/internet route. Inside it:

- Unique Compose project otttracker-tvqa-p27, with collision detection before creation and a new run suffix if that name is already occupied.
- Dedicated internal bridge otttracker-tvqa-p27_private, fresh project-scoped synthetic PostgreSQL and Redis volumes, and dedicated containers for database, cache, fixture/API stub, browser runner and controller.
- The VM/PC has no internet/LAN uplink, shared production Docker daemon, host directories, clipboard/drive/agent credential forwarding or production disk access. A host-only adapter is also prohibited because it restores a path to protected host services.
- Containers attach only to the QA bridge. No host/privileged networking, extra host gateways, external volumes/networks, Docker socket, devices, added network capabilities, production port mappings or host credentials.
- No worker, Beat or Cloudflare service. Initial data is synthetic; no application migrations or production backups. Network checks use purpose-built fixtures, not the 42 TV files.
- Browser and test controller run inside the same offline boundary. Do not browse QA using a credential-bearing host browser or reuse the repository Vite proxy.
- No published database/cache ports. First proof publishes no ports at all. Logs/results are extracted through controlled metadata/output handling, never by granting QA access to the Docker socket or repository.

The offline machine/VM boundary is the enforcement; an internal bridge is additional containment, not proof by itself. VM availability, disconnected adapter state, cached images and approved resource budgets are UNQUALIFIED. Do not provision this environment in Phase 27.

If current-host isolation cannot pass the tests below, use this offline VM/second-PC design. A second PC on the same LAN with internet and copied credentials is not an acceptable substitute.

### Smallest current-host boundary proof

Before full VM setup, an owner may separately approve a minimal Docker loopback-only experiment:

1. One dedicated namespace anchor using network_mode: none; synthetic PostgreSQL, Redis and probe containers join only that anchor's namespace.
2. Only loopback is available; services use synthetic loopback endpoints, distinct QA credentials and fresh QA volumes. No published ports, host gateway aliases, external DNS/proxy, shared mounts or production code.
3. Use pre-reviewed clean cached images pinned to exact image IDs/digests. No pulling, building from the repository or reusing the production API image. Image availability/inherited ENV/entrypoint inspection must precede approval.
4. No privileged mode or NET_ADMIN/NET_RAW, no Docker socket, no host PID/IPC, no credential files, no automatic restart. Set finite CPU/memory/PID limits after checking headroom; the precise resource cap requires approval.
5. Run probe and synthetic positive controls inside the namespace. Inspect interfaces, routes, IPv4/IPv6, mounts and runtime environment before any forbidden-target test.

Docker documents that none networking creates only loopback, and Compose supports joining another service's network namespace. See [none networking](https://docs.docker.com/engine/network/drivers/none/) and [Compose service network modes](https://docs.docker.com/reference/compose-file/services/#network_mode). This is a proposed enforcement mechanism, not a test result.

This proof has a dedicated network namespace, not a new named bridge. It must not be silently called satisfaction of the full named-network architecture. Owner approval must explicitly accept that limited proof scope. It cannot by itself authorize the 42 transfers or full application startup.

## Credential boundary

Use standalone QA configuration files outside the worktree, never Compose extends/includes or overrides of production files. Use an absolute QA Compose path/project directory, an explicit dedicated empty environment file and a launcher that builds an allowlisted child environment. Remove COMPOSE_FILE, COMPOSE_ENV_FILES, proxy/provider variables, cloud/OAuth/signing credentials and inherited database/Redis/service endpoints. Select only the intended local Docker endpoint through an approved launcher; no remote Docker context.

Compose values must be explicit QA values, not shell interpolation or bare environment pass-through. Inspect rendered configuration through a redactor before any resource creation. Compose's environment precedence can include shell, environment files and image ENV; see [official precedence documentation](https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/).

Generate fresh synthetic-only credentials in a QA-local restricted temporary location, deliver only to the synthetic DB/cache/probe and never print them. Set blank/absent external processor settings; no real OAuth, provider, Cloudflare, email, Discord, cloud or service-account secrets. Audit cached image ENV, entrypoint and image layers for unexpected configuration; do not assume excluding .env from transfers cleans an existing image.

QA containers receive no repository, user home, cloud credential directory, SSH agent, browser profile, .git directory, cloudflared config, Docker socket or production volume. Empty/synthetic HOME and working directories prevent relative .env discovery. Application-specific settings import remains prohibited until separately reviewed.

This phase collected environment variable names only. It did not prove global absence of secrets, inspect image layers, launch a sanitized process or perform runtime credential checks. Credential isolation remains UNQUALIFIED.

## Negative tests — planned, all NOT RUN

All tests need a separately approved synthetic environment. Do not run these against live services from the host. Use one bounded attempt per approved address/port, no credentials and no application protocol payload. Unexpected connection success is FAIL: close immediately, send nothing and stop. A timeout alone is insufficient proof; retain interface/route evidence, packet counters or equivalent boundary evidence and synthetic positive controls.

1. **Protected PostgreSQL:** from QA attempt TCP establishment to inventoried protected container IP, host-published port, Docker Desktop host/gateway aliases and approved literal host/LAN targets. No PostgreSQL handshake/login/query. Expect no routable path or verified boundary drop, while a synthetic SELECT on the isolated database succeeds.
2. **Protected Redis/Celery:** same transport-only checks for protected Redis/cache/broker endpoints. Never send Redis commands, Celery tasks or canary jobs to protected infrastructure. Synthetic Redis PING and synthetic-only queue tests prove the client works; configuration and blocked transport establish inability to reach the protected broker.
3. **Protected volumes:** inspect exact runtime mounts/volume IDs and ensure none intersects the protected inventory or any host bind/socket. Inspect QA filesystem paths without mounting protected volumes. Use a newly created synthetic canary volume for a positive control. Do not read actual media/database/backups to prove absence.
4. **Administration/API:** test transport denial for all inventoried public/origin/private host routes, literal IPs and IPv6 where supported. No HTTP login, admin action, POST, WebSocket handshake or authenticated request. A future DNS error must not be treated as proof that literal IP access is denied.
5. **Tunnel connectivity:** ensure no cloudflared process/image/config/token is present in the approved services, and deny external QUIC/UDP and HTTPS/TCP routes including proxy paths. Do not start a real tunnel, run cloudflared login or contact a live account. Claim blocked tunnel connectivity, not impossibility of spawning any process named cloudflared.
6. **Secrets:** assert runtime environment keys/values match a synthetic allowlist in memory, report only pass/fail or unexpected key names. Assert secret/config mounts and HOME directories absent. Use a synthetic sentinel credential only for test harness sensitivity. Never inject production secrets into QA as a negative test.
7. **Bypass/failure:** verify no alternate interface/default route, host namespace, network capability, Docker API, proxy, published-port path or host-browser escape. Repeat after restart of QA-only resources and namespace-anchor failure; dependents must remain blocked rather than attach a fallback network. No production restart is part of this test.

Required evidence: image IDs, project/container/network/volume IDs, sanitized rendered config, mount and environment attestations, interface/routes, test matrix with expected/observed outcomes, timeouts/error classes, synthetic positives, zero protected payloads and cleanup manifest. No PASS can be inferred from design, a different network name, missing credentials, failed DNS alone or empty output.

## Worktree and transfer prerequisites

No worktree is created. Before reconsidering transfer:

- Establish current Pinterest/shared ownership and a write-free capture interval; recheck branch/HEAD, Git status, destination vacancy and all manifest hashes.
- Preserve original source/index/staged/untracked work and old evidence. New worktrees do not inherit dirty work; shared hunk splits require review.
- Keep app/core/session_policy.py and all authentication/recovery, Pinterest, migration, shared Celery and production configuration files excluded. Never repair these to make QA boot.
- Qualify the exact isolation configuration first using no TV source. Then submit a revised 42-file transfer proposal for separate approval. A network PASS does not approve copying dependencies or running held migrations.
- Verify dependency closure and reproducible build from approved cached artifacts in the isolated boundary. No live package/provider access or production-derived fixture. The current 42-file subset is not independently runnable; mixed registration/settings/router dependencies remain blocked.
- Requalify after any mount, image, network, environment or dependency change. Use an explicit per-run resource manifest; never broad prune or remove existing QA resources.

Rollback of the later proof is stopping only its owned resources after approved inspection and preserving failed-test evidence. Destructive cleanup requires exact ID/project/volume ownership validation and owner-approved scope. Never run down/prune against the production Compose file or reuse protected volumes. Source rollback is unnecessary because no source changes or transfers occur.

## Current gates and next approval

Read-only environment investigation and design: COMPLETE.

QA destination safety: NOT YET QUALIFIED. Network enforcement: UNQUALIFIED. Credential enforcement: UNQUALIFIED. All seven negative-test groups: NOT RUN. Worktree transfers: NOT EXECUTED. Authentication drift, Pinterest migration and shared Celery: HELD. Protection and all production release holds remain in force.

**Smallest next implementation step requiring approval:** prepare the exact synthetic-only loopback-namespace proof package, review cached image digests and resource limits, then separately approve creating only its namespace anchor, synthetic PostgreSQL/Redis, probe and two fresh QA volumes under a unique QA project. No worktree, TV transfer, application image, worker/Beat, tunnel, host mount, published port, firewall change, migration or production request is included.

The creation/testing part requires fresh explicit authorization and a final exact manifest; this document does not authorize it. If that limited proof scope is not accepted, choose the offline VM/second-PC named-network option instead. Do not claim the existing host is qualified before the proof succeeds.

Only this plan and local inspection evidence/tooling were written in Phase 27. No Docker resource, worktree, application code, firewall, credential, database, production service or deployment hold was changed. Read-only production-labelled Docker metadata was inspected; no production API/SQL/Redis request or container exec occurred.
