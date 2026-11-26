# Reconciled production composition

Explicit project: `indian-ott-tracker`. Existing network: `indian_ott_network`.

Reviewed composition, in order:

1. Repository `docker-compose.yml`
2. `ops/final-production-repair-20261004/api.override.yml`
3. `ops/final-production-repair-20261004/background-pins.override.yml`
4. `ops/reminder-ui-20261004/frontend.override.yml`

Use the repository as `--project-directory` and explicitly pass `-p indian-ott-tracker`. Pins use immutable local image IDs and `pull_policy: never`. API runs direct Uvicorn, without automatic Alembic. API and worker use external canonical `indian-ott-tracker_ott_media_data` and `indian-ott-tracker_ott_private_uploads`. One canonical worker and one canonical beat are the intended topology. Background pins were documented only; these services were not recreated by this repair.

Never run unrestricted Compose up/down as part of this repair. Target the approved service with `up -d --no-deps --no-build --pull never --wait`. The recorded API and frontend release operations used these options. Do not restart former `project` background services, delete either project's volumes, or prune rollback images.

Database migrations are separate intentional operations. Production is now at `f1a4c8d20501`, applied by a one-shot container using the exact API image and a read-only mount of the new migration. Existing API/worker/beat images still contain the former migration graph ending at `4301165dabd9`; their application code is compatible with the additive correction. Consequently, do not run Alembic from those images without supplying the reviewed current migration graph. A future application image release must include the new migration source. Never re-enable automatic startup migration to work around this difference.

Frontend rollback is the immediate preceding image `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`, retained in `ops/reminder-ui-20261004/rollback.override.yml`. Use the same composition but replace its final frontend override with that rollback override and target only frontend. The API image did not change; `api.rollback.override.yml` retains direct startup/canonical storage rather than reintroducing unsafe automatic migration. No database downgrade or media rollback is automatic or required for a frontend rollback.

The external mechanism that previously replaced production containers remains unidentified and uncontrolled. These files define the reviewed release procedure but cannot prevent another deployment mechanism from ignoring it. Future service identity drift requires investigation rather than competing deployments.

Full evidence and backup information: `docs/final-production-repair-20261004.md`.
