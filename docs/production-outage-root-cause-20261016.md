# OTTTracker production outage — 16 October 2026

## A. Incident summary

**PARTIALLY RECOVERED.** The public tunnel was restored with one targeted start of the existing container. The application database is populated and the site renders, but a local movie logo returns 404 and original media completeness cannot be certified. The full ten-minute stability observation passed.

All local times below are Singapore time (UTC+08:00). Investigation began approximately 09:31 SGT. The user reported Cloudflare 1033 following a Windows restart and an earlier API exit 255. No production rebuild, migration, DNS update, credential change, volume deletion, media copy, Windows startup change or application deployment was performed by this investigation.

## B. Exact root cause and evidence limits

### Confirmed immediate cause of public unavailability

`indian_ott_cloudflared`, ID `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`, was **Created**, never started, with zero StartedAt/FinishedAt timestamps, no log output, and no active network endpoint. Before recovery the public apex returned HTTP 530, consistent with the user's reported 1033 response. All six application services were already healthy; starting only this connector restored public HTTPS.

Retained Docker VM log `init.log.20261016-073320.763` records Compose creating the replacement tunnel at `2026-10-15T23:26:20.449997321Z` and renaming it to its final name at `23:26:20.745697262Z`. The container was not subsequently started before this investigation. This is evidence of a replacement/startup interruption, not a credential or DNS failure.

At `2026-10-16T01:32:59Z`, the targeted start registered the configured tunnel `0dd4ef6e-9f08-4d8c-b4d4-35dd820f8c37`. Logs confirm four QUIC registrations, in sin09, sin12, sin02 and sin20, completed by `01:33:02.248Z`. Authenticated `cloudflared tunnel info` confirms connector `d240f91c-cd27-4788-8e3f-e1c9e79b9547` and all four edges. `/ready` returns 200; `cloudflared_tunnel_ha_connections` is 4.

### Confirmed earlier API failure; underlying exception UNCONFIRMED

Docker daemon records identify failed API container `dcce6a14484f189077dd5f6c7149f8ad748da7dd025e29c4be3d9ce4671811d5`. It exited 255 fifteen times between `23:26:23.470Z` and `23:32:18.346Z`, with restart count increasing from 1 to 15. Compose deleted it at `23:33:00.088Z`. Its application traceback, exact runtime environment and inspectable container are no longer available. Exit 255 alone does not identify an Alembic, permissions, interpreter or dependency defect. The October 4 migration incident is historical and is **not** evidence of the cause of this October 16 failure.

The failed API prevented the `api healthy -> frontend healthy -> cloudflared` startup chain from completing. This chain is supported by the dependency configuration, reported Compose failure and never-started tunnel state. The exact aborted Compose invocation and operator identity are not established. Later replacement of the six default-profile application services left the tunnel untouched. `cloudflared` has `profiles: [tunnel]`, so plain `docker compose up -d` excludes it. Shell history contains repeated plain Compose invocations and a later rebuild; history is untimestamped and cannot independently establish execution time or attribution.

### Separate confirmed storage incident

Daemon log `init.log`, around lines 1285–1291 at capture, records Compose DELETE requests for canonical private-upload, media and PostgreSQL volumes at `2026-10-15T23:35:27.756–757Z`. It also records a volume-removal event. The canonical media and private volumes now have creation timestamps `23:36:04Z`; their prior instances were therefore replaced. This is not explained by a different current Compose project name.

The PostgreSQL volume still has its original July creation date. Two retained stopped recovery containers also reference it, which is a plausible reason deletion could not complete. The DELETE response status/body was not retained in this log, so that protection mechanism remains an inference. The present original-volume identity and populated database are directly verified.

Shell history contains `docker compose down -v` and `docker volume prune` before `docker compose up -d --build`. These were **not executed by this investigation**. Combined with the timestamped daemon DELETE requests and newly created media volumes, this strongly supports destructive recovery activity before this task as the media-volume loss mechanism. It does not establish who ran it or the full scope of files lost.

## C. Supported timeline

- **07:03:42 SGT:** Windows LastBootUpTime.
- **07:26:00–10:** Docker Desktop/backend processes start. Existing production IDs appear in host port-exposer logs. Process start time does not prove unattended recovery.
- **07:26:10.447:** daemon records the prior API `7f06fc95b97a…` restarting after exit **1**, before the replacement sequence. Its underlying exception is unavailable. Earlier `layer not mounted` cleanup messages occur at daemon startup; they do not establish the application exception.
- **07:26:20:** Compose replaces frontend and tunnel. The new tunnel remains Created.
- **07:26:23–07:32:18:** replacement API repeatedly exits 255; daemon restart count reaches 15.
- **07:33:00:** failed API is removed by Compose. Another generation of default application containers is created at 07:33:09.
- **07:35:27:** Compose requests deletion of all three canonical volumes.
- **07:36:04–46:** current application containers and new media/private volumes are created; PostgreSQL/Redis start, then API/worker/beat and frontend. Original PostgreSQL volume survives.
- **About 09:31–09:32:** investigation observes six healthy services and Created tunnel, populated DB, correct project and mounts; public apex returns 530.
- **09:32:59:** investigation starts only existing cloudflared.
- **09:33:02:** fourth Cloudflare connection registers; subsequent apex/www HTTPS checks return 200.

The earliest directly observed application failure relevant to this incident is the prior API's exit 1 at 07:26:10, followed by the replacement/startup sequence and replacement API exit 255. The exact first moment of public failure during the reboot and reason for either removed API's exception remain unconfirmed.

## D. Why automatic recovery failed

Docker Desktop's `AutoStart` setting is true. All seven production containers have `restart: unless-stopped`. Docker itself is operational. These settings do not complete an interrupted Compose dependency graph for a newly created container that never started. Later default-profile startup excludes the tunnel. Consequently application health recovered while the only public connector remained inactive.

The tunnel credential file exists; its TunnelID matches configuration and a secret is present (values never printed). Both apex and www ingress rules validate and target `http://frontend:80`. API-container HTTP access to frontend succeeds on the shared `indian_ott_network`. Both names resolve to Cloudflare A/AAAA addresses. Authenticated tunnel inventory confirms the intended tunnel is not deleted. The exact DNS zone records/CNAME target were not read through an authenticated zone-management API; proxied public DNS alone does not expose that target. Successful HTTPS on both domains after this one connector start verifies effective routing without any DNS edits.

The current network contains one production API, frontend, PostgreSQL, Redis, worker, beat and tunnel, plus the existing Discord integration. `docker compose ls` shows one active OTTTracker project, `indian-ott-tracker`, using the canonical Development Compose file. Retained `project_*` volumes and unrelated stopped QA containers are not a second active production stack. No conflicting service aliases or duplicate scheduler were found.

## E. Actions and command audit

The sole production mutation was:

```powershell
docker start indian_ott_cloudflared
```

Outcome: existing ID/image/config/credentials/mount preserved; four active connections; public access restored. No other production container was restarted or replaced.

Read-only command families executed (selectors, outputs and scripts are retained in `ops/outage-20261016`; secret-bearing full inspect/config output was never saved):

- `Get-Content` of the supplied request, base Compose, incident/deployment/recovery reports, startup scripts, cloudflared config, Docker AutoStart setting and selected PowerShell history; `rg` searches of repository guidance, API source and Docker host/VM logs; `git status --short`; directory metadata/inventory reads.
- `docker ps -a --format ...`, `docker compose ls`, selected `docker inspect` projections of the seven production services, restart policies, commands, images, labels, mounts, state and health; `docker network inspect indian_ott_network`; `docker info --format ...`; `docker volume ls` and selected `docker volume inspect`.
- Bounded `docker logs` for tunnel/API/PostgreSQL/beat. Daemon JSON extraction captured the removed API's exit events and historical volume DELETE requests. Full environment arrays were compared only in memory; selected DATABASE_URL, POSTGRES_DB/USER, REDIS_URL, ENVIRONMENT, SITE_URL and SECRET_KEY values match API/worker/beat. This establishes runtime consistency, not equivalence to a removed historical container or previously approved release.
- `docker exec indian_ott_postgres sh -c 'psql ...'` ran `BEGIN READ ONLY; SELECT current_database(), (SELECT count(*) FROM movies) movies, (SELECT count(*) FROM users) users; SELECT * FROM alembic_version; COMMIT;` with existing container DB user/name environment variables.
- `docker exec indian_ott_redis redis-cli ping`; API-container Python read-only file counts, frontend HTTP access, tunnel readiness/metrics and OpenAPI route inventory.
- Two `docker run --rm --network none --read-only --entrypoint python --mount ... readonly` diagnostics used the already local current API image to enumerate retained alternate media/private volumes and test the missing logo's presence. No production credentials/network were attached. Diagnostics did not copy or alter volume files and removed only their own temporary containers.
- `docker exec indian_ott_cloudflared cloudflared tunnel info ...`, `tunnel list --output json`, `tunnel ingress validate`, and `tunnel ingress rule` for each domain. No DNS route creation/update command was run.
- `Get-CimInstance Win32_OperatingSystem`, `Get-Process '*docker*'`, `Resolve-DnsName` for both domains; `curl.exe`/`Invoke-WebRequest` GET probes; browser homepage/detail observations and image-load inspection. No login POST, account creation or write API was called.
- `ops/outage-20261016/monitor.ps1` performs 30-second inspection and GET samples over at least ten minutes. `test-startup-proposal.ps1` runs configuration-only `docker compose ... config --services` against current and proposed profile configurations, never `up`.

Initial unprivileged Docker/CIM/DNS operations were denied by the sandbox and succeeded with approved read-only escalation. A broad file search encountered existing inaccessible output-test directories; focused reads continued. One HTTP batch had a PowerShell pipeline parser error before executing and was corrected. An initial search requested a nonexistent `app/api/v1/search.py`; the actual route was inspected in `public.py`. These failed checks were not interpreted as production faults.

Only this report and investigation evidence/proposal/test/monitor files were created locally. The dirty checkout and unrelated pending deployments were preserved.

## F. Data integrity

**Database VERIFIED within read-only identity/record checks:** `indian-ott-tracker_ott_postgres_data`, created `2026-07-26T12:45:55Z`, mounted at `/var/lib/postgresql/data`; database `ott_tracker`; 48,487 movies; 10 users; revision `c13a2026dream`; PostgreSQL healthy. No full logical integrity audit or restore rehearsal was performed. Current ingestion can independently change counts. This investigation ran no DDL/DML/migration.

**Media NOT VERIFIED as intact:** canonical media/private volumes were created `2026-10-15T23:36:04Z`. API and worker consistently mount these names, but matching names do not prove original contents. At inspection media had 107 files / 79,801,540 bytes; private uploads had zero files. Retained `project_ott_media_data` (created October 3) has 504 files / 196,680,791 bytes; `project_ott_private_uploads` has zero files. These are distinct histories, not interchangeable complete backups. Host repository media had 118 files / 64,503,411 bytes. No copies or deletions were performed.

Observed missing resource: `https://otttracker.in/media/logos/movie-29556-763974.png` returns **404**, while the associated movie detail API returns 200. That exact file is also absent from retained alternate media. Remote TMDB posters/backdrop load successfully. The absent logo means media recovery remains incomplete; no assertion is made that all historical private uploads were empty. Backup directory filenames were inspected, but no complete current media backup or deleted-volume recovery was verified.

Current API/frontend images differ from the prior approved deployment report: API `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`, frontend `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`. Current API command runs `alembic upgrade head && uvicorn ...`. This is evidence of a subsequent rebuild/replacement, not proof of application equivalence. No rollback or new rebuild was attempted.

A later read-only SHA-256 comparison found 189 current media files versus 504 alternate files, with **zero shared relative paths**. Current media increased during ordinary background activity; this task did not create those files. The alternate files are potential recovery candidates, but neither reference validity nor completeness has been established. Blindly remounting the alternate volume would hide newly generated current files; any approved recovery must preserve both and use a reviewed manifest. The missing observed logo is not among the alternate files.

## G. Prevention proposal — approval required before applying

1. The smallest profile correction is prepared in `ops/outage-20261016/PROPOSED-startup.override.yml`: reset the tunnel's opt-in profiles so it is included in default service selection. Configuration-only regression passes: baseline omits tunnel; proposal includes tunnel and all six application services. This file was **not applied**. Keep actual healthy runtime images pinned and startup non-migrating in any approved production recovery configuration; do not invoke broad base Compose up against this dirty checkout.
2. After approval, establish one explicit canonical project/configuration entry point, pin reviewed images, declare original data volumes external with explicit names, and fail preflight if any expected volume is absent. External-volume declarations protect against Compose-managed removal and fail closed on absence; they do not protect against direct Docker volume deletion.
3. Add a reviewed post-login recovery check that waits for Docker and verifies existing database identity/mounts, dependency health and tunnel readiness before starting only a stopped existing connector. Missing volumes, unexpected images/IDs, schema drift or duplicate schedulers must require intervention. Windows tasks/services require separate approval; none were installed. Docker Desktop login startup does not provide pre-login server availability; consider a dedicated continuously running Linux host for production.
4. Require off-host database and media/private-upload backups with manifests and restore drills. Investigate recovery sources for the missing logo and other historical media before proposing any copy. Preserve all retained volumes and backups.
5. Prohibit destructive generic recovery commands in the runbook. Alert on public 1033/5xx, Created/stopped tunnel, connection count zero, health/restart changes and broken local media. Preserve failed-container logs before replacement. Review the unapproved/unknown rebuild source against the last qualified release before any additional deployment.

No configuration, scheduled task, persistent service, DNS record or tunnel credential was changed to implement these proposals.

## H. Production verification and status

- Apex and www: HTTPS 200 after recovery, continuously sampled by monitor.
- Homepage: rendered catalogue, language tabs, populated movie rails and working movie anchors.
- Search: `/api/v1/search?q=Drishyam` returned 200 with six movie results; no movie-list pagination snapshot endpoint was used for the search probe.
- Detail: public `/movies/29556` rendered Spider-Man title, release dates, ratings, cast, crew and gallery; `/api/v1/movies/29556/detail` returned 200.
- Posters/images: remote poster/backdrop samples and branding load; local movie logo 404 remains unresolved. Initially unloaded offscreen lazy images were not classified as broken solely from empty currentSrc.
- Login: `/login` 200; user/admin login routes registered in current OpenAPI; GET returns expected 405 for POST-only endpoints. Actual credential submission was intentionally not tested.
- API: direct `/health` and public `/health` 200; healthy.
- PostgreSQL: healthy, original volume, populated DB and expected c13 revision.
- Redis: healthy, explicit PONG.
- Worker: healthy; inspect-ping healthcheck passes. Beat: healthy; retained logs show active scheduling. No tasks were manually submitted.
- Tunnel: running, four registered connections, ready 200; no configured Docker healthcheck. Startup automation across another reboot remains **UNVERIFIED**; no disruptive reboot test was performed.

Sanitized evidence: `services.json`, `api-exits.json`, `daemon-mutations.json`, `volume-delete-events.json`, `tunnel-lifecycle.json`, `tunnel.log`, `http-detail.json`, `search.json`, `startup-proposal-test.txt`, `monitor.jsonl` and `monitor-complete.json` in `ops/outage-20261016`.

### Completed stability observation

Observed **09:33:29.996–09:43:39.584 SGT**, 609.59 seconds, with **21 samples**. Every sample returned HTTP 200 for apex, www and direct API health. Exactly seven distinct service IDs persisted; all six defined Docker healthchecks remained healthy with zero failing streaks, and all seven containers remained running with zero restarts and exit code zero. Tunnel final readiness was 200 with four connections. Bounded API error-log scan found no ERROR/Traceback/500/502/503 lines; tunnel log scan found no disconnect/error/warning during the observation. This does not resolve the separately documented media 404 or certify every application feature.

Machine-readable result: `ops/outage-20261016/monitor-summary.json`. Additional evidence includes `database-check.txt`, `volume-ages.txt`, `windows-startup.json`, `environment-comparison.json`, `media-comparison.json`, `tunnel-info.txt`, `tunnel-monitor.log` and `api-monitor-errors.txt`.

The initial request for approval of the tunnel-profile correction was subsequently approved and completed as documented below. Media restoration and API changes still require separate approval. No new Windows startup task is authorized or installed.

## I. Approved tunnel-profile correction and follow-up investigations

### Exact applied change — 16 October, 09:56:53 SGT

The user approved only the prepared Cloudflare profile correction after a final safety check. The exact diff was shown in chat before applying:

```diff
   cloudflared:
     image: cloudflare/cloudflared:2026.8.3
     container_name: indian_ott_cloudflared
     restart: unless-stopped
-    profiles: ["tunnel"]
     command: tunnel --no-autoupdate --config /etc/cloudflared/config.yml run
```

Only that line was removed from `docker-compose.yml`. No other production service, image reference, restart policy, dependency, volume, credential, network or application setting changed. No image pinning or other earlier prevention proposal was included in this authorization.

Before editing, a separate candidate file was validated with `docker compose --project-directory <canonical-repo> -p indian-ott-tracker ... config --format json` and `config --quiet`. Effective PostgreSQL, Redis, API, frontend, worker and beat service objects were compared in memory and were identical. After removing only the cloudflared profile field from the baseline representation, the **entire** effective candidate configuration matched, including volumes/networks and all environment values. Full secret-bearing resolved configuration was not printed or saved.

After editing, normal **`docker compose config --services`**, without `--profile tunnel`, includes `cloudflared` and all six default application services. `docker compose config --quiet` passes. A second semantic comparison of the actual applied configuration against the preserved baseline confirms **no difference except the approved profile removal**. The configuration-only regression script was updated to compare the preserved pre-change baseline with the actual applied file; it passes.

Fresh before/after SHA-256 fingerprints of all seven running containers' Config, HostConfig, mounts and network attachments matched. Container IDs, images, StartedAt timestamps, restart counts and health also matched. Thus even the tunnel was **not restarted or recreated**. The only action to apply the correction was the Compose source edit; no `up`, `start`, `restart`, `build`, `pull`, `down`, volume operation, migration or Windows reboot was run during this follow-up. Credentials were included only in in-memory comparison/hash input and never exposed.

Post-change HTTPS probes: apex **200**; www **308 → https://otttracker.in/ → 200**. Redirect-following checks confirmed final 200 for both domains. Tunnel readiness remains 200. Service selection for ordinary `up -d` is verified by Compose's normal configuration resolver; an actual project-wide up was deliberately unnecessary and not executed. This corrects future default service selection, not a claim that a fresh reboot or arbitrary broad deployment is now safe. The current unpinned base builds/Alembic startup remain separate risks.

Evidence is in `ops/outage-20261016/followup/`: `compose.before.yml`, `compose.candidate.yml`, `config-preflight.json`, `applied-config-comparison.json`, `runtime-before.json`, `runtime-after.json`, `runtime-comparison.json`, `normal-compose-services.txt`, `startup-test.txt` and `applied.patch`. The before/candidate files are evidence, not replacement deployment entry points. An initial hash helper did not handle empty mount arrays; it was corrected and a complete null-safe baseline was captured **before** the production edit. The successful comparison uses that corrected baseline.

### A. Missing media — separate read-only result

Detailed report: `docs/production-media-investigation-20261016.md`.

Historical audit evidence confirms 146,985 original media files (70.98 GB) and three private uploads, making this a substantial storage incident. A fresh read-only filesystem/database audit finds **118,705 absent artwork references** (54,934 posters, 44,185 backdrops, 19,586 logos), of which **99,325 retain source URLs**. These are reference counts, not unique-file counts or proof every reference was previously downloaded. All three referenced private files are missing using the application's actual path resolver, and no copies were found by basename across surviving Docker volumes.

The 504-file alternate volume, host media directory and two hash-verified historical profile-image conflict binaries provide partial local sources. No complete media/private backup was found in the scoped repository backup inventory. The observed missing logo has a database-held TMDB original URL that returns **200 image/png**, while its local URL remains **404**. Representative missing local poster and backdrop URLs also return 404. No file restoration/download-to-production/overwrite/remount was performed.

Proposed next approval: manifest-based preservation and a **one-file logo pilot**, staged and verified, copied only to its existing absent path, with no database/API change. Broader recovery needs a deduplicated source/reference manifest, no-overwrite checks and separate approval. Private uploads require a verified backup or separately approved specialist preservation/forensics; no recovery source is currently established.

### B. API exit 255 — separate read-only result

Detailed report: `docs/api-exit255-investigation-20261016.md`.

The exact exception remains **UNCONFIRMED**. Daemon records prove the original API's exit 1 followed by fifteen exit-255 failures of the replacement, but the two removed API log/config directories are gone and Docker's retained event buffer returns no historical replacement events. No matching OOM/kill evidence was found in the searched incident-window VM log lines; that absence cannot exclude a historical resource failure.

Retained pre-outage image metadata uses `python release_start.py`; preserved qualified c13 source performs a read-only revision check, while the checkout's separate launcher expects c12. There is no proof the exit-255 replacement used the checkout launcher. Current rebuilt image defaults to Alembic/Uvicorn, and its file-only migration head is c13, matching the database. Current retained startup succeeds and shows no failed migration. Neither a migration nor an application exception can be selected as the historical cause without missing evidence. No old image was launched, no API restart/reproduction was attempted, and no database/API modification occurred.

### Final follow-up status

The approved profile-only correction is complete. Public availability remains restored; database and all running containers are preserved. A final runtime fingerprint check after both investigations again confirms all seven containers unchanged and running (`followup/runtime-final-comparison.json`); final redirect-following probes return 200 for both domains. Overall incident status remains **PARTIALLY RECOVERED** because of missing media. Automatic inclusion of cloudflared is now verified; automatic Windows/reboot recovery remains untested. No media restoration or API modification is authorized or performed.
