# Worker-only discovery correction deployment — 17 October 2026

**SUCCESS — exact approved worker image installed, healthy monitoring completed, feature disabled.** No discovery/repair activation or job dispatch was performed. API, frontend/Nginx, beat, PostgreSQL, Redis, cloudflared and unrelated services were not replaced or restarted.

## Exact deployment

- Previous/rollback worker image: `sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0`.
- Deployed worker image: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
- Previous worker container: `f04df14d3a003120ff3ddd4ebbf37babe146f318a9037c3fbb5531670aeca47c`.
- New worker container: `31f35fcc3b2440a57ff64bce7000342dc0fc713c1cac4bae7ccca1583dcb49eb`.
- Installed verification: `2026-10-17T07:13:02.240004+00:00`.
- Database: `ott_tracker`, schema migration revision `c13a2026dream`; no migration required or run.
- Production historical Git provenance remains unknown; release identity is the verified immutable production-worker base plus the approved two-file overlay. Local historical HEAD is `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`, not falsely asserted as the production revision.

Deployment used the verified current Compose project/configuration and only the approved worker override:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/discovery-release-20261017/deploy-worker.override.yml up -d --no-deps --no-build --pull never worker
```

One worker replacement occurred. No images were rebuilt or pulled. The existing Celery worker command was preserved, avoiding the image's default API/migration CMD. Before replacement, Redis read-only checks showed zero queued and zero unacknowledged/reserved tasks. No active task was interrupted.

## Fresh gates and tests

All fresh preflight gates passed: correct project and baseline containers, no runtime/configuration drift, exact approved image, rollback image available, unchanged base layers/runtime image settings, exact two-file source delta, unchanged migration files, correct database and repaired Texla identity, disabled flag and no new schedule. Effective Compose environment, command, user, mounts/network, read-only mode and health-check configuration matched production.

All **352 regression tests passed**,24 warnings,18.56s. The eight required real-PostgreSQL concurrency/conflict/rollback/process-death checks were rerun on the exact candidate in a disposable internal-only synthetic database and all passed. Its temporary database/network were removed. No production write test or job was manually submitted or invoked by the deployment process.

During post-install verification, a list-order comparison initially flagged the reordered environment entries. A prompt semantic comparison established that every effective value matched; the guard was corrected to compare mappings, not ordering. This was a verification-harness false positive, not credential/configuration drift; it did not cause a second deployment or rollback. No secret values were exported. The normal Compose dollar-escaping distinction was handled as established in release preparation.

Evidence: `preflight-pass.json`, `pytest-352.txt`, `postgres-safety.json`, `broker-before.json`, `deployment-intent.json`, `deployment-command.json`, `compose-deployment.txt`, `post-env-verification.json`, `deployment-installed.json`.

## Worker/Celery configuration and disabled correction

- Worker reached healthy state and logged ready; **zero unexpected restarts** throughout monitoring.
- All56 original task registrations retained; only `movies.identity_repair` was added, giving57 total. Verification used a process-local import, not broker control/dispatch or invocation of the new task.
- The dedicated `OTT_IDENTITY_REPAIR_ENABLED` value remains absent/off. No environment enablement was applied.
- New task is not present in the beat schedule; schedule hash matches baseline. The broader existing reconciliation flag also remains false.
- No discovery, enrichment, import or repair job was manually submitted, even as a dry-run. No new identity-repair operation-state row was created and no new task receipt was logged.
- Worker command/environment/user/read-only mode/restart policy/mounts/network and existing queues were preserved. Existing beat and its normal workflows remained unchanged.

Evidence: `registry-before.json`, `registry-after.json`, `runtime-before.json`, `runtime-after-install.json`, monitoring samples.

## Production verification and monitoring

Healthy monitoring window: `2026-10-17T07:13:48.550866+00:00` through `2026-10-17T07:23:49.234262+00:00`; **602.0 healthy seconds**, 19 samples. The interval meets the requested minimum10 minutes.

Every sample confirmed healthy running worker, same approved image/container, restart count0, disabled feature, zero new identity-state rows, unchanged unrelated service identities/configuration/mount/network fingerprints and HTTP200 from both `https://otttracker.in/` and `/api/v1/home?language=ta`. No worker errors, unregistered-task message or exception traceback was detected by the monitor. No critical regression occurred.

Search was verified using the current production handler against PostgreSQL in a READ ONLY transaction, with the limiter replaced only in that disposable inspection process. Tamil-filtered Texla search still returns local47999; TMDB1642924 and IMDbtt40240465 remain correct. No browser or rate-limited search request was issued, avoiding unapproved Redis/Dream Cast writes. Existing OTT availability was checked through the read-only home API and SELECT-only preservation checks.

Normal pre-existing task events observed during the interval: `{"notifications.request_discord_recovery:received": 2, "notifications.request_discord_recovery:succeeded": 2, "notifications.request_email_recovery:received": 2, "notifications.request_email_recovery:succeeded": 2, "operations.data_health:received": 1, "operations.data_health:succeeded": 1, "tmdb.metadata_enrichment:received": 1, "tmdb.metadata_enrichment:succeeded": 1}`. These were not dispatched by the release process; the new task had zero invocations. Ordinary worker startup/broker/health-check protocol traffic is inherent in replacing a Celery worker and was not represented as zero Redis traffic.

Safe result summaries from those unchanged scheduled tasks: `{"operations.data_health": {"cycle_complete": false, "scanned": 250}, "tmdb.metadata_enrichment": {"cycle_complete": false, "failed": 0, "processed": 20}}`. In particular, existing metadata enrichment processed20 records with0 failures and data health scanned250. This was normal pre-existing automation, not activation or invocation of the new correction.

## Database and feature preservation

No deployment script issued INSERT/UPDATE/DELETE or a migration against production. The new service was not invoked. Texla's repaired ID, TMDB mapping, Tamil title/language and IMDb row remained unchanged; its metadata repair was not repeated.

Tracked tables changed during normal production activity: movies, movie_credits, movie_images, movie_ratings, ott_availability. No new identity-repair invocation/state exists. Existing scheduled work was preserved; a global no-write claim is not made. See before/after fingerprints and normal task events for the evidence boundary.

Detailed before/after preservation results (`preservation-summary.json`):

- Texla's **entire movie row** and IMDb mapping were unchanged, not only its identity fields.
- Movies remained48,951; no movie insert was observed.
- External IDs, release-date records, users and administrator audit rows retained identical complete ordered fingerprints.
- OTT availability remained37,252 rows, but its content fingerprint changed during the existing background workflow. This is **not** represented as untouched OTT data.
- Credits increased by1 and image metadata rows by8; movie/rating fingerprints also changed alongside the observed pre-existing enrichment of20 records. No new correction invocation or state exists. Field-level attribution of every background change was not audited; a global no-write claim is not made.

Reader's Corner, Dream Cast, Games, Instagram, existing OTT workflows and newer source/assets remain preserved by the immutable base and minimal approved overlay. Their services were not changed. Other production containers retained their exact baseline IDs/images/starts/restart counts and healthy status where health checks are configured.

No global prohibition on normal background application writes was imposed: queues and schedules were deliberately preserved. The evidence supports no **release-triggered new correction job/data write**, not an assertion that the entire live application was frozen.

## Rollback and remaining limits

Rollback was **not required or executed**. The previous worker image remains available, with the verified worker-only rollback override retained. No unrelated service or database restore is required for a code rollback.

The correction is installed **but inactive**. It does not automatically discover/enrich movies as a result of this deployment. Enabling the dedicated flag, dispatching even a dry-run job, new catalogue-wide work or adding an automatic schedule requires separate explicit authorization. Future automatic scheduling would require separately qualified beat/configuration changes.

Public HTML/API availability and read-only search/data checks passed; full live browser flows, external-provider quota/load behavior and authenticated feature end-to-end checks were not exercised during this deployment. These are unchanged components; isolated exact-image browser qualification is documented in the release-preparation report. Historical Git provenance remains unknown and is not inferred from local HEAD.

**Stopped after deployment verification and monitoring. Await separate authorization before activation or any discovery/enrichment job.**
