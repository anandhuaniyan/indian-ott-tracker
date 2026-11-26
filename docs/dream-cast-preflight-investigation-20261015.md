# Dream Cast preflight inventory investigation

**Follow-up completed:** scoped guard, regression tests and fresh verified backup are documented in `docs/dream-cast-final-readiness-20261015.md`. This investigation remains historical evidence; no production deployment has occurred.

Read-only investigation completed 15 October 2026, 01:28 UTC / 09:28 Singapore. No container was modified, started, stopped, restarted or deleted. Dream Cast was not deployed. Deployment/preflight scripts and saved baselines remain unchanged.

## Cause and correction

`audit-lib.cjs` captures every running container on the Docker host in `allRunningIds`. `sameContainers(a,b)` calls `assert.deepEqual(a.allRunningIds,b.allRunningIds)`, with **a = saved baseline** and **b = current capture**. This blocks release whenever unrelated applications replace, start or stop containers.

The previous release report reversed the direction of the inventory changes by treating the assertion's “actual” array as the live inventory. It was actually the saved baseline. Those labels have been corrected; the decision to stop was correct.

Saved baseline: `ops/dream-cast-readiness-20261014/production-baseline.json`, captured 14 October 15:54:13.905 UTC. The later `ops/dream-cast-release-20261015/baseline.json` has the same host inventory. Current evidence: `ops/dream-cast-release-20261015/inventory-investigation-1792027721757.json`. Historical identity evidence: `ops/dream-cast-release-20261015/inventory-historical-identities.json`, extracted from `ops/chess-upgrade-release-20261014/baseline.json`; older names/IDs also appear in `ops/release-information-release-20261009/before-containers.txt`.

## Exact changes

All changed containers belong to **Compose project `compose`**, the separate media application stack:

- **Prowlarr:** baseline `34d70c05b5f1ab0ad0cb57edc050b43e530141688ace15fab7b934037d72d923`; current `ad1fabbe2d95fb98cfc7ac1cabeb05bb7be5775eeda65111a8b590321fbdc27e`.
- **qBittorrent:** baseline `7248c5b0db0347f53c5045ad07141d31197230789370fab6778c7a1ac96bb72f`; current `73fa9bf2a586ada1dbbff978d74aac4c446b9da5a4b78b9784fe17aa5013ba77`.
- **Radarr:** baseline `8005976bcba55afe997e6232e4d3b3c1401fde59835bdf98a3ff42bde806c32f`; current `7e05a90c16e88927a0d669a098fd3782178a7177b24019bcf38c3810073ce177`.
- **Sonarr:** baseline `c3072573af9d4097a3a5301d00fb3faccf0a3db9d7f7f2564fd6de7fb3d3e676`; current `aa49174a5a8dae4cdec2ca918c77f3eda986374e675d4dd6426f4e42ff5cc5a6`.
- **Seerr:** current `6c680cd3016790c4a5bd3f891389f090a66fae2d522b80493c033a1594516174`; not present in the Dream Cast baseline inventory. An older unrelated release inventory records Seerr under a different ID, but that older ID was not in the Dream Cast baseline.

The four historical containers no longer exist in Docker's current `ps -a` inventory. Their identities and resources were recovered from saved evidence. Each replacement uses the same image ID as its historical counterpart. Current media containers started around 15 October 00:43:28–29 UTC. This identifies replacement/addition rather than merely a stopped/running state change; Docker evidence does not establish who initiated it.

## Resource separation — PASS

For all five current changed containers, direct inspection found:

- No shared named volume or overlapping bind-mount source with any of the seven production OTTTracker services. Media binds use `F:/Docker/config/...`, `F:/Data`, `F:/Media`, `E:/Movies`, Telegram downloads or Favorites/TV; OTTTracker uses separate Docker volumes.
- No attachment to `indian_ott_network`. All use `compose_default`; saved historical counterparts also used `compose_default`.
- No host-port collision. Media ports are 5055, 7878, 8989, 9696, 8080 and 6881 TCP/UDP. OTTTracker's published service ports are loopback 5173, 8000, 5433 and 6380.
- No Docker links, `volumes_from`, or container network/PID/IPC references to production OTTTracker containers. Declared media dependencies reference only other media services.
- No Docker socket mount and no privileged mode in these five current containers.

Historical counterpart mounts and ports are likewise disjoint from production resources. Historical evidence does not preserve every HostConfig field, so current direct-dependency checks cannot retrospectively certify every historical setting. No structural overlap was found in the retained historical resources. This investigation checks Docker resource/dependency declarations; it is not a network-traffic audit proving no application ever makes an HTTP request across host-published ports.

## OTTTracker state — PASS for scoped identity checks

All seven production service records match the saved baseline exactly: container/image IDs, runtime environment evidence, Config/HostConfig hashes, mounts, network assignments, ports, commands, startup times and restart counts. The API's 79-variable environment evidence remains exact, including `ADMIN_PASSWORD_HASH`, without printing values. Health-checked services are healthy; the tunnel has no Docker health check. Project/working-directory provenance, unique service aliases and PostgreSQL volume identity passed the capture checks.

Database remains `c12a2026merge`, with no Dream Cast tables, 10 users and one rating. Movie count is now **48,103**, compared with **48,008** at the saved snapshot: 95 additional movies. This count change is consistent with ongoing production activity but is not itself a row-content preservation proof. It reinforces the requirement for a fresh consistent backup; a live data count should not be forced to equal an older snapshot.

An unchanged **`discord-bot`**, container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`, is also attached to `indian_ott_network`. It is not one of the changed media containers. A scoped guard must explicitly preserve and validate this existing integration rather than assume the production network contains only seven containers. A stopped `indian_ott_pgadmin` also exists; it is not a running duplicate production stack and should be inventoried separately.

## Recommended scoped preflight

Retain host-wide inventory as diagnostic evidence, but remove global inventory equality as a deployment gate. Do not change the saved baseline to conceal drift. Replace that gate with explicit production ownership and resource-boundary checks:

1. Require exactly one running container for each of the seven expected services under `indian-ott-tracker`, correct canonical project directory, and no additional running project services or duplicate service aliases. Inventory stopped optional services separately.
2. Require the existing seven services' identities, images, configuration/environment fingerprints, mounts, ports, network ID, startup/restart state and health to match their protected baseline before deployment. Keep all 79 API environment checks. During postflight allow only the planned API/frontend replacements; protected infrastructure stays exact.
3. Inspect **all containers**, including stopped ones, for named-volume sharing, bind-source overlap, OTTTracker network attachment, service-alias collisions, host-port conflicts and container namespace/links/volume dependencies. Reject new resource consumers; explicitly validate existing integrations such as `discord-bot` and approved stopped optional services. Protocol and host bind address must be considered for port collisions; Windows/Docker Desktop path aliases must be normalized for bind comparisons.
4. Keep source Compose fingerprint, approved candidate/rollback digests, source/SQL hashes, database identity/revision, migration guards and fresh verified backup gates unchanged. Reject a duplicate renamed stack by resource ownership/aliases as well as Compose labels.
5. Report unrelated inventory changes without blocking. Check current host resource headroom and production health; sharing a Docker host still permits CPU/memory/disk contention even when resources are structurally separate.

This recommendation is **not implemented** in deployment scripts and has not been regression-tested as a replacement gate. Before adoption, use offline fixtures proving unrelated starts/stops pass while duplicate services, secret/environment drift, foreign volume/network consumers, aliases, conflicting host ports and changed protected infrastructure fail. Then run the complete revised read-only preflight and create/restore-verify a fresh backup.

## Recommendation

**GO for preparing and validating the scoped preflight correction.** The inventory discrepancy is attributable to unrelated media applications; it is not an OTTTracker resource mismatch. **NO-GO for deployment now:** the replacement gate still needs implementation/validation, full release preflight and the newly requested verified backup remain incomplete, and the user explicitly prohibited deployment during this investigation.
