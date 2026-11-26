# Undated discovery correction — release readiness, 17 October 2026

## Decision and exact scope

**GO for a controlled, worker-only code installation, with writes disabled and no new schedule. Not deployed.** This verdict applies only to the exact RC2 image below and the deployment plan in this report. It is **not** approval or a claim of readiness for unattended catalogue-wide activation. The worker package adds a missing-identity repair lane for existing movies, including undated movies. New undated-movie discovery is already implemented by the preserved bounded date-free reconciliation path; its currently disabled production schedule is not enabled by this release.

The candidate is qualified for review and explicit deployment approval. Automatic scheduling/activation requires separate scope and approval; do not silently turn on the broad existing reconciliation flag. No API, frontend or beat release is necessary for this dormant, manually invoked worker capability. A future new automatic schedule would require beat configuration/code qualification as well.

**Production remained unchanged throughout preparation.** No production deployments, builds, restarts, database writes, migrations, Redis writes, jobs, repairs or metadata imports were performed. Texla47999's repaired language/title and IMDb mapping were read-only verified and were not updated again.

## Exact images

**Only release candidate:** `otttracker-discovery-candidate:20261017-rc2`

`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`

Current worker and prepared rollback image:

`sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0`

Unchanged production images:

- API: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- Frontend: `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`
- Beat: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`

**Rejected/obsolete:** initial candidate `sha256:a0b8e133fe2684b8a6515eda8ca9562b33e42de58b1293fb2128be82a5a247c3`. It reused the broad reconciliation enable flag and did not have the final per-field/insert-ID rollback journal. Do not deploy it. Earlier homepage candidates are also not release inputs. No registry publication occurred; these are exact local Docker image IDs on the same daemon as production, not claims of uploaded registry artifacts.

## Production reconciliation and preserved functionality

At fresh inspection, all eight observed production containers matched the repaired-release baseline: container IDs, images, starts, restart counts and hashes of Config/HostConfig/mount/network identities. All were running; all configured health checks healthy. No replacement or restart occurred during qualification. Final read-only check at `2026-10-17T06:54:56Z` reconfirmed this.

Database is `ott_tracker`, Alembic revision `c13a2026dream`. The repaired Texla identity remains local47999/TMDB1642924/original language`ta`/original title`டெக்ஸ்லா`, with external_ids77820 mapping IMDb`tt40240465`. The existing reconciliation enable flag remains false. No production job was invoked, even in dry-run mode.

The running API, worker and beat have identical inspected app/Alembic/frontend_dist/root-file inventories and dependency versions despite different image IDs. All inspected local source/dependency/root files match production bytes except the embedded Compose template. The comparison covers349 files in each image. Installed dependency name/version lists also match across all three services. The source preserves current Reader's Corner, Dream Cast, Games/multiplayer/chess, Instagram OAuth/publishing/log protections, homepage/search, OTT evidence/reconciliation and all existing task registrations/schedules.

Local HEAD remains `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`; production's exact historical Git commit remains **unknown**. A byte-level ledger against that old HEAD records85 equal,49 newly present and141 changed inspected source/root files. Byte-level changes include line-ending differences and must not be interpreted as141 feature changes. The important release identity is the exact current worker base image plus its full file/dependency manifest and the two-file overlay; this is not a rebuild from the old Git HEAD or dirty workspace. No fabricated Git label was added.

The candidate inherits **all** base filesystem layers, dependencies and runtime image settings. It copies only two files from a minimal context; no dependency install, frontend rebuild, production build or image pull was required. The current frontend/Nginx image is reused unchanged in QA. All other image content and settings are inherited rather than reconstructed, preserving newer functionality whose historic commit provenance is incomplete.

The sole stored Compose-template difference is removal of the `cloudflared` `profiles: ["tunnel"]` line in the current workspace; this predates this preparation and is not part of the candidate. Only worker is in the proposed deployment, with `--no-deps`. Current effective worker command, environment, user, read-only setting, restart policy, health-check command, network and volumes match the running worker.

An apparent ADMIN_PASSWORD_HASH difference in raw `docker compose config` JSON was **formatting, not credential drift**: that renderer doubles dollar signs. In-memory dollar decoding matches the running environment exactly, and a separate network-disabled probe with a synthetic non-secret `$qa$literal` confirmed Compose's render/runtime transformation. No credential values were printed or saved. Evidence retains the raw-vs-effective distinction instead of hiding the discrepancy.

Evidence directory: `ops/discovery-release-20261017/`; see `reconciliation-summary.json`, per-service inventories/comparisons, `git-provenance-ledger.json`, `production-images.json`, `compose-reconciliation.json`, `compose-template.patch`, `compose-dollar-escaping-probe.json`, `runtime-before.json`, `runtime-after.json` and `final-checks.json`.

## All candidate differences from production

1. **New** `/app/app/services/identity_repair.py`, SHA-256 `4c043908179c423310ac786b455065e5ca8a575a36f173b62c5e11e45a016c2e`.
2. **Modified** `/app/app/workers/tasks.py`: only an appended `movies.identity_repair` task wrapper. Before SHA-256 `4f5084f3a91f7d1b5d56fddb7ccbc1f33c43dc7a235ddb04c392f73d5aadd9fc`; after `e0ea465bd68f257a2ce4aa4f24750007a2cede1c07ae53d5548653fdf957198f`.
3. New image layers for those COPY operations and release/base/provenance labels. Image ID/tag/history change accordingly. Existing image configuration, environment defaults, dependencies, user, entrypoint, default CMD, working directory, assets and migrations remain unchanged. No files were removed.

The new task defaults to `dry_run=True`, maximum5, Tamil scope, with soft/hard time limits330/360 seconds. Writes require the **dedicated** worker environment value `OTT_IDENTITY_REPAIR_ENABLED=true` exactly; absent/false/other values fail closed. It does not reuse `MOVIE_RECONCILIATION_ENABLED`, alter existing discovery, add a beat entry or activate any other workflow.

The prior refresh-trigger prototype remains historical reference; it is **not** deployed or included. The RC2 service is the missing-field-only implementation, not a generic full-enrichment call that could overwrite verified data or download images. `candidate-image.json`, `worker-task.patch`, the `candidate/` directory and `release-manifest.json` describe the complete overlay.

**Important launch constraint:** the base image's default CMD includes API migration/startup. Production worker correctly overrides it with the existing Celery worker command, which this plan preserves. Do not run this candidate's default CMD, replace API with it, or invoke Compose without the worker-only scope. Every QA invocation used an explicit non-migration entrypoint/command.

## Discovery, identity and metadata guarantees

- Existing date-window discovery code and language/year filters are byte-for-byte unchanged. Undated records are not assigned fake dates to enter a year filter. Existing bounded date-free reconciliation can discover absent undated movies, with its existing identifier-first duplicate protection and provider/credit validation; its tests remain passing. This release does not enable its currently disabled production schedule or remove its filters/budgets.
- The new lane selects at most5 existing incomplete identities, using an ID cursor and configured language scope, with no release-date requirement. Known other-language records are excluded. Already complete identities such as repaired Texla are not selected merely because they lack artwork, dates or ratings.
- At most10 provider requests per batch, bounded client retries, at least0.25-second configured delay on the default client, and finite task time limits. A provider IMDb mapping must reverse-find to the exact TMDB identity. Wrong IDs, non-movie/adult/video/short-film entries, inconsistent provider IMDb fields, title/language conflicts and insufficient corroborating identity are held.
- Only missing original language/title and an unowned missing IMDb mapping can be written. Existing populated metadata, movie IDs, dates, credits, artwork, scores, OTT and user records are preserved. No new movie is inserted by the repair lane; no media request or rating lifecycle row is created.
- Shared PostgreSQL reconciliation advisory lock stays held through transaction commit/rollback and checkpoint save. HTTP calls occur without a DB transaction/row/table lock. Before writing, the service reacquires fresh target rows and compares the entire proposed identity before-state. A short NOWAIT external_ids table lock protects case-insensitive ownership checks even against older non-participating writers, together with existing unique constraints. Contention fails closed rather than waiting indefinitely.
- All movie/identity edits in a batch commit atomically with its OperationState cursor/journal. Any later conflict rolls back earlier edits. A held/error run records only a credential-free hold/cooldown after rollback, with cursor preserved. Six-hour cooldown prevents a hot retry loop. The journal contains per-field before/after values and exact newly inserted external-ID row IDs for a future guarded data reversal. No migration is needed; the existing operation_states table is used.

No schedule was added. A held identity requires human review before any later activation/retry decision. The existing new-title discovery path and the new existing-title repair lane remain separately controlled; installing this dormant worker package alone does not promise automatic catalogue completeness.

## Regression and PostgreSQL results

**352 pytest cases passed:**

- 140 release cases, including **all original118** plus22 affected release checks;5 existing deprecation warnings;10.51s.
- 212 additional ingestion/retry/catalogue/language/homepage/Dream Cast/Games/Reader's Corner/Instagram preservation cases;24 warnings;8.84s.

Local runs used SQLite, fake providers and Redis isolation. See `pytest-results.txt`, `pytest-preservation.txt`, `tests/test_identity_repair_release.py` and the existing named suites in the output/run scripts. No tests ran against production writes.

**Eight real PostgreSQL checks passed on the exact RC2 image**, synthetic database`discovery_qa` only:

1. Undated repair commits with date still NULL.
2. Cooldown persists and suppresses early repeat runs.
3. A second-record case-insensitive ownership conflict rolls back first-record writes.
4. Shared advisory lock excludes another runner.
5. Concurrent verified metadata edits are preserved and held.
6. Locked target row fails NOWAIT without hanging.
7. Concurrent external-ID writer fails closed.
8. Abrupt process death rolls back its transaction and releases its advisory lock; a successor can proceed.

The last check demonstrates PostgreSQL process/transaction recovery, not end-to-end Celery broker redelivery. `postgres-qualification.json` and `pg_qualification.py` contain the evidence. An initial crash-harness typo was corrected; the final candidate reran all eight successfully. No production schema migrations or discovery/enrichment jobs were used.

## Exact-image browser qualification

The API process used RC2 image `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; its container image ID was compared directly before the browser pass. Frontend/Nginx used the unchanged production frontend image. A newly created **internal-only** Docker network connected only disposable QA services, with no production mounts, networks, credentials, copied database or running Celery worker/beat.

Only synthetic movies900001/900010 were used. The exact image ran repair logic in QA to produce the undated fixture's verified identity. A QA-only bootstrap disabled external Redis listeners/rate storage; it lives outside the image and was never copied into production. Real TMDB/broker requests were not used. The candidate task's exact-image registration, default disabled write result and absence from beat schedule were also checked.

Because an internal Docker network does not expose this preview reliably to the host browser, a GET-only loopback relay on`127.0.0.1:18778` fetched the actual QA Nginx/API responses through the isolated API container. No production URL was opened. This is browser/UI qualification of the exact candidate with test hooks and synthetic data, not a live-production test.

Verified:

- Tamil-filtered undated movie is visible, with honest unavailable date/rating state.
- Tamil original-title lookup returns the same local movie.
- Movie card/local links are actual links to `/movies/900001`, not the TMDB ID.
- Year2026 excludes the undated movie and retains the dated July15 fixture.
- Preserved Games catalogue and Reader's Corner navigation render.
- No captured console warnings/errors. Complete relay response records show200s and expected anonymous `/api/v1/auth/me`401s, with no captured500 response. The original concurrent relay log contains fragmented entries; it is supplemental evidence, not an assertion that every request was exhaustively captured.

DOM snapshots, screenshots and `browser-verification.json` are saved. No claim is made of real provider-rate/performance testing, full authenticated Instagram flows, real multiplayer traffic, every language or a new responsive-layout matrix; those components/assets were not changed and their relevant regression cases passed.

After qualification, the three identity-checked disposable QA containers, their isolated network and the QA PostgreSQL anonymous volume were removed. The browser tab and loopback relay were closed. Candidate images, source overlays, tests and screenshots remain available. Closure at `2026-10-17T06:57:47Z` reconfirmed unchanged production container/configuration/mount/network fingerprints; see `qa-cleanup.json`.

![Isolated RC2 Tamil search](C:/Users/anadh/Development/indian-ott-tracker/ops/discovery-release-20261017/browser-tamil-search.png)

## Deployment plan — commands NOT executed

1. Obtain explicit approval for this exact worker-only, disabled-by-default installation. Any new dry-run job/queue traffic or write activation requires explicitly approved scope; neither was performed during preparation.
2. Rerun fresh baseline checks: correct daemon/project/config-file path, exact current worker image, no competing rollout, healthy services, unchanged relevant mounts/network/configuration, schema and repaired Texla identity. Compare the effective environment with Compose dollar escaping handled as demonstrated. Stop on drift. Recheck RC2 source/image hashes and local rollback-image availability.
3. Preserve the current authoritative Compose files and environment. `deploy-worker.override.yml` changes **only worker image/pull policy** and does not set an activation flag. Do not copy the dirty workspace, rebuild dependencies, run migrations or replace the API/frontend/beat.
4. After approval, from the verified workspace/configuration:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/discovery-release-20261017/deploy-worker.override.yml up -d --no-deps --no-build --pull never worker
```

5. Verify only worker was replaced, with the exact RC2 image and existing Celery worker command/user/environment/volumes/network. API/frontend/beat/PostgreSQL/Redis/cloudflared and unrelated service identities must remain unchanged. Check registration through a process-local import, without dispatching a job, and verify write activation remains disabled. Monitor container health/restarts and existing error signals for at least10 minutes; do not create new production browser/search/Redis traffic under a read-only verification scope.
6. Report installation outcome and wait. A later explicitly approved bounded dry-run can use language`["ta"]`, maximum5. Review its exact proposed IDs, reverse IMDb checks, metadata changes and quota before approving any write activation. This requires queue/lock/provider traffic authorization even though dry-run does not write movie data.
7. Only under a separate activation decision may worker receive `OTT_IDENTITY_REPAIR_ENABLED=true`. Do not turn on the global reconciliation flag as a substitute. Automatic scheduling or activation of new-title date-free imports is a separate beat/configuration and operational scope; preserve current defaults until approved.

## Rollback readiness

The exact current worker image is available locally and its layer identity is recorded in `rollback-image.json`. `rollback-worker.override.yml` pins it; no production tag was overwritten. The previously restore-tested database backup from the Texla repair remains available, but this code preparation made no production data changes and requires **no database restore**.

If critical worker regression occurs after an authorized installation, preserve logs and revert only worker using the verified current Compose/environment:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/discovery-release-20261017/rollback-worker.override.yml up -d --no-deps --no-build --pull never worker
```

Do not roll back API/frontend/beat or newer unrelated releases. Verify original worker image/command/configuration and health, then monitor. Do not run the image default CMD or migrations.

If a later separately authorized repair workload has committed metadata, image rollback does not reverse that data. Disable its dedicated activation flag/approved trigger, preserve the per-ID OperationState journal, and seek approval for compare-and-swap reversal of only still-matching changed fields/new external-ID rows. Never restore the whole database, delete movies or overwrite subsequent verified enrichment/user activity.

## Remaining limitations and approval boundary

- Exact historical Git commit of the running release is unknown; preservation is established by immutable base image identity, full inspected manifests, matching local source and the minimal overlay. Provenance is not falsely represented as the old HEAD.
- No production jobs, Redis writes, database writes, metadata repair or browser verification occurred. Texla was not repaired again.
- This is **GO for dormant worker-only installation**, not automatic discovery activation. All production write/schedule activation and any beat release need separate approval.
- Exact RC2 image and all gates must be rechecked at deployment time. Earlier candidate images are not substitutes.

**Stopped after release preparation. Await explicit deployment approval.**
