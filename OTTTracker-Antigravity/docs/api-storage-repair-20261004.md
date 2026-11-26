# API storage repair — 4 October 2026

REPAIR RESULT: STOPPED before copying or API recreation.

## Mandatory preflight stop

The production state changed externally since the audit. Current API container/image differ, and a second worker/beat pair now runs under Compose project `project`, alongside the retained canonical `indian-ott-tracker` pair. The new worker shares the API's wrong volumes. Consequently an API-only remount would leave a live worker on different private storage; the authorized plan's single canonical-worker assumption no longer describes production. No duplicate service was stopped or modified.

The changed API image default command is `alembic upgrade head && uvicorn ...`. Using that default for recreation would invoke Alembic, contrary to this task's explicit no-upgrade gate. No Compose deployment or migration was invoked. A reviewed startup-command override and fresh source/revision validation would be needed before any future recreation.

## Fresh snapshot

PRE_API_CONTAINER: `e21b8393ef914b474ba6325375dfe192e1ee735c4d3efc8d2aa09d675485e4f6`.

PRE_API_IMAGE: `sha256:4145180ba4925f68de9e8cf048d0b2f5b55654e97a047c77bafef7be3ab2c47d`.

POST_API_CONTAINER / POST_API_IMAGE: no replacement performed; same as fresh preflight.

API HEALTH: PASS at preflight; running/healthy, restart count 0.

API current mounts: `project_ott_media_data` → `/app/media` and `project_ott_private_uploads` → `/app/private_uploads`; both named volumes, read/write.

Canonical worker: container `5361191405c886ae9215532fbe3aa4241fda411efec00bfd86c670c87b6074dc`, image `sha256:7b6e55850cbc0579aa7a701633780ad9621b8f4cdd985736bf54f112e7e2aba6`; healthy, canonical media/private mounts.

Additional worker: container `fc1542a1b6482533c027c19f0e3c055e9373003f46d5486c24e8b351114a4d6e`, image `sha256:4c5cd75ced7fff3696f946e4539a1260a8c605da3e96172de046353a86577c72`; healthy, project media/private mounts.

Canonical beat: container `6ba688bd9423269efc0c1a6a1bc70ce1577d3704ad40d13e71a2440f1d5f58f7`, image `sha256:fdd7a302e335d09a19ac484dff7d3fd568715e1b155004e66067f58b9256ee03`; healthy.

Additional beat: container `db6bbb95e293c1be3c2e30a3b77b172894af7681b145b2e4d7d0f35099fdaeb0`, image `sha256:cff119dea01bd6af5ab9e55403b5855a7f2ffc5156adf8573364b3fb39e32a1d`; healthy.

Frontend: container `295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc`, image `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`; healthy.

PostgreSQL: container `b354b8449e76bf33729127b416aa84d19b846d1d585b4871d3104883dc0be440`, image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; healthy; original `indian-ott-tracker_ott_postgres_data` retained.

Redis: container `be1376c7080966851786f1552980c442251e2190ed0e44a7b489ef0bd2272750`, image `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; healthy.

Cloudflared: container `4f7cea3fb0cb32d41a728cae018521df8594380a7c6cbf1ffb80a2664ad6b1ea`, image `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; running. All inspected services had restart count 0.

Sanitized exact mount and Compose provenance snapshot: `tmp/api-storage-repair-20261004/preflight.json`.

## Storage and preservation gates

CANONICAL MEDIA VOLUME: `indian-ott-tracker_ott_media_data`.

CANONICAL PRIVATE VOLUME: `indian-ott-tracker_ott_private_uploads`.

All four volumes were freshly verified present, Docker local driver, at their distinct original mountpoints. Both canonical and both project volumes remain untouched.

22 CURRENT FILES ACCOUNTED FOR: NO in this repair attempt; fresh per-file inventory/copy gates were not reached after the mandatory preflight stop. Earlier audit inventory remains available but cannot substitute for a new repair inventory amid independent deployments.

IDENTICAL / UNIQUE / CONFLICTING / UNREFERENCED: not freshly classified.

PRIVATE PROJECT VOLUME STILL EMPTY: UNKNOWN in this attempt; not freshly enumerated after stop.

FILES COPIED: 0. FILES OVERWRITTEN: 0.

API MEDIA MOUNT CORRECTED: NO.

API PRIVATE MOUNT CORRECTED: NO.

API/WORKER PRIVATE STORAGE SHARED: NO with canonical worker; YES with additional project worker. Both worker stacks are live.

CANONICAL MEDIA ACCESS / REPRESENTATIVE POSTER / EXISTING PRIVATE REFERENCES: restoration not performed or reverified; audit failures remain unresolved.

WRONG VOLUMES RETAINED: YES.

DURABLE CORRECT VOLUME CONFIG: NO change made. Current API Compose labels identify `C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml` and project `project`, whereas canonical services identify this Development checkout and project `indian-ott-tracker`. Project-scoped volume naming explains the observed `project_*` mounts; the external release mechanism and its intended ownership need review before configuration correction.

## Protected state

DATABASE REVISION BEFORE / AFTER: not freshly queried after mandatory stop; latest audit observation was `e95e039d8930`. No database or schema modification was performed by this task.

DATABASE/SCHEMA MODIFIED: NO.

FRONTEND MODIFIED: NO. Donation Reminder candidate not deployed.

WORKER MODIFIED: NO. BEAT MODIFIED: NO.

POSTGRES SERVICE MODIFIED: NO. REDIS MODIFIED: NO. CLOUDFLARED MODIFIED: NO.

EVENT 84: latest completed audit confirmed SENT / attempts 7; not freshly queried in this stopped attempt.

NEW REMINDER / NEW DELIVERY EVENT / SMTP INVOCATION / NEW EMAIL: none initiated by this task; absence of independent activity is not asserted without fresh database/log verification.

No production writes, image tagging, volume copies, Compose/config/.env changes, Git reconciliation, service recreation, schema repair, or rollback were performed. Only local evidence/report files were written. Unrelated working-tree work remains untouched.

## Next action

Confirm and coordinate the external deployment source so production stops changing during repair. Read-only reassess the changed API source/startup and both worker/beat stacks, including whether their broker/database configuration overlaps and which stack is intended. Any change to duplicate worker/beat services needs separate explicit authorization because this task prohibits changing them. Prepare a revised storage repair plan covering the actual intended worker consumers and a no-migration API startup override. Then repeat all file/private-storage/revision/preservation gates before any copy or recreation.

SAFE TO PROCEED TO DATABASE CORRECTIVE REVIEW: YES for separate read-only review; no schema execution authorized here.

SAFE TO RESUME FRONTEND RELEASE: NO.

FINAL STATUS: NEEDS ATTENTION; storage repair stopped at the required preflight gate. Existing API remains healthy but the storage issue is unresolved. Immediate rollback is unnecessary because no production mutation occurred; both storage sets and the current running API remain intact.
