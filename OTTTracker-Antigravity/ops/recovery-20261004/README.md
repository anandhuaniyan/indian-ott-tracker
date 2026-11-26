# Original production stack recovery — 4 October 2026

Recovered from the existing original PostgreSQL volume, not by restoring an older dump over user data. Read-only database verification found **44,142 movies and 4 users**. Database revision `d2e3f4a5b6c7` matches the preserved API image. Application startup during recovery skips automatic migrations.

## Start the correct stack

Run `start-production.ps1` in this directory with PowerShell. It explicitly selects project `indian-ott-tracker`, the repository's Compose file, and `images.override.yml`. It never builds or pulls images. The override pins the pre-incident API/frontend/worker/beat images and explicitly selects these existing volumes:

- `indian-ott-tracker_ott_postgres_data`
- `indian-ott-tracker_ott_media_data`
- `indian-ott-tracker_ott_private_uploads`

Do not run Compose from `C:/Users/anadh/indian-ott-tracker/project` for production. That separate `project` stack points at different volumes. Do not use `down -v`, prune volumes, overwrite `.env`, or rebuild the dirty checkout as part of this recovery.

## Recovery backups

Created before reconnecting the application. Backups are private, Git-ignored, and not served by the website.

- `backups/original-postgres-pre-recovery-20261004-physical.tgz`: complete offline PostgreSQL 16 volume archive; 491,358,019 bytes; gzip integrity checked and `PG_VERSION`/`global/pg_control` archive entries verified. SHA-256: `D89C1A4B0ADAAE9CFA937E438E1D69F3A25C33E2F43C6179288C2CB2845F7952`.
- `backups/otttracker-original-pre-recovery-20261004.dump`: PostgreSQL custom-format logical backup; 145,306,852 bytes; `pg_restore --list` parsed successfully (844 output lines). SHA-256: `AC5FA6B6B5FB10C1547DBAB3E109DA834DF2C7F4503F844DC70AD45579E9E554`.

A full restore rehearsal of these new backups was not performed. The original database itself was opened successfully and queried before application startup.

## Preserved replacement stack

All six `project` containers and their volumes were retained. Automatic restart was set to `no`; the containers were stopped and disconnected from `indian_ott_network` to avoid duplicate service aliases and schedulers. The fixed-name containers were renamed to:

- `recovery-hold-project-api-20261004`
- `recovery-hold-project-postgres-20261004`
- `recovery-hold-project-redis-20261004`

The replacement database volume `project_ott_postgres_data` was not deleted or overwritten. The `project-frontend-1`, `project-worker-1`, and `project-beat-1` containers were also preserved, stopped and isolated.

## Acceptance checks

All seven original services started; all six defined container healthchecks passed. Cloudflared is running and public requests traversed the tunnel successfully. Local API `/health`, local frontend, public homepage, public Games page, public Games API and public Support configuration returned HTTP 200. The browser rendered the populated catalogue and a movie detail page with no console errors; the Games page displayed 19 cards including Movie Rush. `homepage.png` records the restored public page. A final stability check found zero restarts on all seven services and confirmed the original PostgreSQL volume remains mounted. All six replacement-stack containers remain stopped, with restart disabled and no attached networks.

This restores the pre-incident production images; it does not deploy newer local game changes or address unrelated historical application defects.
