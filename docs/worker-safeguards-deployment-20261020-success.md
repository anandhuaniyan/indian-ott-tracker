# Worker-only discovery safeguards deployment — October 20, 2026

**SUCCESS. One authorized worker-only replacement completed and qualified. No rollback or retry. Both production holds remain active.**

Operation: `63f1231f-e17e-4849-bd9e-733ff2ec479a`.
Approved and unchanged policy SHA-256: `33da952d51a926a95a9c54a9e279260ca1f5bde703be7180ed726786914a8b48`.
Independent approval ID: `97907541-78ce-4eed-8b74-649e41472df4`.

## Exact Singapore timestamps

- Operation began: `2026-10-20T08:45:09.028462+08:00`.
- Admission/preflight claim: `2026-10-20T08:46:11.100763+08:00`.
- Initial preflight passed: `2026-10-20T08:47:09.096266+08:00`.
- Final gate passed / replacement intent: `2026-10-20T09:02:02.923774+08:00`.
- Compose worker-only command finished: `2026-10-20T09:02:07.394039+08:00` (exit 0, 4.391 seconds).
- Installed image/configuration verified: `2026-10-20T09:02:09.204186+08:00`.
- Healthy interval began: `2026-10-20T09:03:57.927260+08:00`.
- SUCCESS closure: `2026-10-20T09:14:47.346839+08:00`.
- Adapter returned: `2026-10-20T09:14:47.346839+08:00`.

All admission, preflight, replacement, startup and monitoring deadlines passed inside the exact approved window. The operation is permanently closed SUCCESS in both its local record and the global one-use ledger. It cannot be reused. The four historical closures and protected historical source hashes remain unchanged.

## Images and worker preservation

Previous/rollback: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
Deployed/final: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.
Old worker ID: `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`.
New worker ID: `b845fd8a9f41a0614f1d70497293f7dc694b3db998c0a877ef69200745d11be5`.

Exactly one changing Compose command targeted only worker with --no-deps --no-build --pull never. API, frontend/Nginx, beat, PostgreSQL, Redis, Cloudflare Tunnel and the separately tracked Discord container retain exact original IDs, images and configuration/mount/network fingerprints. Worker environment, command, user/security settings, canonical volumes and networks were preserved. No migration, build, pull, unrelated restart or recovery-task modification occurred.

## Tests and preflight

The production adapter reran its exact full local qualification: **868 passed** (305 historical checker +35 admission/deadline +84 policy +49 adapter +387 exact worker-image regressions +8 isolated PostgreSQL). Zero failures/setup errors/skipped critical safeguards. Candidate digest matched before and after. The same unchanged sources had also passed both normal and reversed complete runs before authorization. The short workspace-local qualification-output path avoided the previously documented Windows long-path limitation.

Initial and final production gates all passed: exact operation/policy/source/image bindings; both owner holds; no competing deployment or startup event; eight fingerprints; corrected order-independent mount/configuration guards; rollback image/configuration; read-only database/schema/identity guard; unchanged Celery registrations/schedules; disabled new discovery paths; absent manual consumer; all five complete-response public/internal probes.

Immediately before replacement: active=0, reserved=0, ETA-scheduled=0, normal queued=0, manual queued=0, unacked=0, unacked index=0. Forecast next-job margin was 226.903 seconds after the replacement deadline, exceeding the required 210 seconds. No existing scheduled task was interrupted.

## Live monitoring

Measured continuously healthy interval: **649.422 seconds** (10 minutes 49 seconds), across 14 monitor samples including startup. The first startup sample was correctly not counted as healthy; the interval began only after Docker health became healthy and Celery readiness was verified. No healthy interval reset or bounded availability retry was needed.
All 16 paired rounds / **80 complete HTTP 200 responses** passed across the public homepage, public API and three independent internal probes. Zero incomplete/failed responses; maximum measured probe subprocess duration 4.297 seconds, within the preserved 20-second process budget. Sanitized redirects, headers, Cloudflare Ray IDs, timing and completion evidence are retained in availability-preflight.jsonl and availability-post.jsonl.

The worker remains healthy with restart count 0, unchanged task registrations/routing/schedule, no error/critical/traceback/unregistered-task signals, and successful normal tmdb.metadata_enrichment plus data-health/request/research/notification tasks. Normal scheduled work continued without manual dispatch. Temporary normal unacknowledged messages during a scheduled cycle were allowed during monitoring; all task/backlog counts were zero in the final sample.

Both NEW discovery paths remain disabled. The manual discovery task remains unregistered under the disabled flag; no manual queue consumer exists. New identity/manual discovery invocation count is zero. Legacy movies.discovery configuration is distinct and remains unchanged. No discovery activation, new import/repair job, queue activation or schedule modification was performed.

## Database preservation and honest attribution limits

All deployment database inspections explicitly used REPEATABLE READ READ ONLY transactions and rolled back; no deployment SQL writes or migrations were issued. Database ott_tracker and schema c13a2026dream remain healthy. Texla identity/IMDb/Tamil-search invariants and absence of new discovery operation-state records passed throughout.

Normal scheduled production jobs were intentionally preserved and continued writing their existing catalogue updates. Therefore the database as a whole was **not byte-for-byte unchanged**. Observed fingerprint comparison:

- `movies`: rows 50000 → 50000; content fingerprint changed.
- `external_ids`: rows 78411 → 78411; content fingerprint unchanged.
- `movie_credits`: rows 1703551 → 1703551; content fingerprint unchanged.
- `movie_images`: rows 992479 → 992498; content fingerprint changed.
- `movie_release_dates`: rows 391624 → 391628; content fingerprint changed.
- `movie_ratings`: rows 88814 → 88814; content fingerprint changed.
- `ott_availability`: rows 37325 → 37325; content fingerprint changed.
- `users`: rows 10 → 10; content fingerprint unchanged.
- `admin_audit_logs`: rows 102 → 102; content fingerprint unchanged.

Movie, external-ID, credit, rating, OTT-availability, user and admin-audit row counts remained stable. User/admin/external-ID/credit content fingerprints are unchanged; OTT availability count remains **37,325**. Catalogue image references increased by 19 and release-date rows by 4; movie/rating/OTT content fingerprints also changed during the interval. These changes are consistent with the normal enrichment/research work observed in logs, but row-level attribution to individual scheduled tasks was not independently established. No claim of global database immutability or a forensic write audit is made. No unexpected discovery/import/repair execution was observed.

## Final container health

- `/indian_ott_api`: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; running; health `healthy`; restarts 0; ID `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`.
- `/indian-ott-tracker-frontend-1`: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; running; health `healthy`; restarts 0; ID `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`.
- `/indian-ott-tracker-worker-1`: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`; running; health `healthy`; restarts 0; ID `b845fd8a9f41a0614f1d70497293f7dc694b3db998c0a877ef69200745d11be5`.
- `/indian-ott-tracker-beat-1`: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; running; health `healthy`; restarts 0; ID `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`.
- `/indian_ott_postgres`: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; running; health `healthy`; restarts 0; ID `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`.
- `/indian_ott_redis`: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; running; health `healthy`; restarts 0; ID `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`.
- `/indian_ott_cloudflared`: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; running; health `no healthcheck`; restarts 0; ID `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`.
- `/discord-bot`: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; running; health `no healthcheck`; restarts 0; ID `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`.

Six services with Docker health checks are healthy; tunnel and Discord have no Docker health check. Public availability independently verifies tunnel/origin connectivity. Completed Farmstead/Chess/Games and all other frontend functionality were preserved by leaving the exact frontend image and unrelated service configurations unchanged; no new interactive feature/browser audit was performed.

## Holds, rollback and remaining boundaries

Fresh Games/frontend and September OTT acknowledgments cover 08:45–10:15 and remain in effect until explicit human release. Their reply references are retained in ops/wa20/coordination.json. Other deployer coverage follows the standing explicit human agreement; the observed startup/mutator checks passed. Neither hold was released or weakened.

Rollback image/configuration were verified, but **rollback was not executed**. No automatic retry occurred. The one authorized attempt is consumed and permanently closed. No further production operation is authorized by this report. Discovery activation, manual pilot execution, imports and catalogue repairs require separate explicit approval.

Evidence: exact operation directory under ops/worker-release-operations/63f1231f-e17e-4849-bd9e-733ff2ec479a; complete qualification and final observations under ops/wa20. Source/configuration hashes still match the exact approved manifest. The preparation-era draft-status.json is a historical draft snapshot; terminal execution authority/status is the independent approval and permanent operation-closed.json receipt.
