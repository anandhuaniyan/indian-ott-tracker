# Manual discovery safeguards worker-only attempt — ROLLED BACK, 18 October 2026

**ROLLED BACK. The approved image was installed inside the valid primary window, but the public availability guard failed during monitoring. The prepared worker-only rollback restored the previous image. No second attempt, fallback deployment, consumer activation or movie repair occurred.**

## Exact SGT release timeline and images

- Compose replacement issued **2026-10-18T02:12:49.866622+08:00**.
- Candidate container started **2026-10-18T02:12:53.413739+08:00**; installation/configuration/registration checks completed **2026-10-18T02:12:55.088932+08:00**.
- Public availability guard failed **2026-10-18T02:14:44.636151+08:00**.
- Worker-only rollback completed **2026-10-18T02:14:48.108651+08:00**.
- Previous and final running image: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
- Candidate briefly installed, **not currently deployed**: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.
- Final restored worker: `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`; Compose service/name preserved in project `indian-ott-tracker`.

The issued replacement and rollback both fell in the primary02:12–02:15:30SGT slot. The fallback slot was not used. No expired readiness window was reused. Local timezone-aware guards ran before final checks and immediately before Compose mutation. Historical production Git provenance remains unknown; immutable image identity/source/layer evidence was used instead.

## Fresh preflight, corrected guard and test results

All preflight gates passed before the one replacement: today's observed post-rollback baseline, current/approved/rollback image IDs, full approved two-file overlay/layer integrity, unchanged dependencies/migrations/assets, exact project/container/configuration, credential/environment equality, disabled flags, expected schedule/task registration and manual queue isolation. Both deploy/rollback overrides rendered as worker-only changes. Existing normal Celery command was preserved; the image default API/migration command was not used. No pull/rebuild occurred.

Immediately before replacement, live Celery active/reserved/ETA-scheduled replies and normal/manual priority-bucket queued and unacknowledged hash/index counts were all zero. Current process inventory used the supported PID-preserving `docker top -eo pid,args` form; expected normal worker was the only responding OTT consumer. There was no dedicated manual consumer. No schedule/task cancellation, consumer manipulation or database workaround was used to manufacture an idle window.

**387 exact-image regressions passed**,31 corrected checker/configuration tests passed,8 time-window tests passed, and8 real-PostgreSQL safety checks passed in disposable internal-only synthetic QA. Temporary QA resources were removed. No production write test or task was run. Three additional local HTTP-evidence tests were added after rollback and passed, covering curl timeouts, HTTP errors and process timeouts.

The corrected Binds/Mounts comparisons passed on the candidate: list ordering alone is ignored; source/destination/type/driver/mode/RW/propagation/duplicates and other security fields remain strict. This attempt did **not** repeat the earlier volume-order false positive. Candidate normal registry stayed57 entries and flags stayed disabled before the later availability failure.

## Availability failure evidence and limitations

First candidate-period public probes at02:13:16SGT returned HTTP200 for `/` and `/api/v1/home?language=ta`. Candidate worker logged ready and reached healthy state at **02:13:41.510107SGT**. No worker errors, unregistered tasks or new discovery task receipts were captured before the public guard failed at02:14:44SGT. The worker had not completed ten healthy minutes, so candidate production verification did not pass.

**Evidence gap:** the original monitor stored the failure reason/time but failed to persist the failed HTTP probe's actual status, curl exit or stderr. It is unknown which of the two probes failed and whether it returned a non-200 response or a transport timeout. That missing result cannot be reconstructed from later successful probes. No specific original HTTP status, candidate-code fault or definitive root cause is invented here.

Independent retained Cloudflare Tunnel logs show QUIC stream/datagram timeouts and reconnection/dial failures beginning **02:14:04SGT**, across multiple connection indexes, overlapping the public failure. This is evidence of a concurrent tunnel-connectivity problem and is consistent with the public availability failure. It does **not** prove causality or prove the worker release unrelated. The original HTTP result and origin response during the failure were not retained, so attribution remains limited. Cloudflared container/configuration was unchanged; its existing internal reconnect behavior was not manually modified.

After rollback, independent public curl checks at02:17:28–29SGT returned200 for both endpoints. Internal checks at02:19:39SGT returned FastAPI JSON200 and Nginx HTML200. These demonstrate recovery/current availability, not the missing original failure status. Narrow tunnel failure and recovery log intervals are preserved. No Cloudflare security, routing, protocol or Docker network configuration was changed.

The local HTTP probe recorder now retains **each** probe's command, timestamp, exit, status, stdout, stderr and timeout partial output before any guard decision. This tooling fix changed no image/service and was not used to retry deployment. During restored-worker observation HTTP results are recorded explicitly; they cannot trigger another service replacement.

## Restored-worker verification

Restored image13cf… monitored for **602.6 healthy seconds**,20 samples, starting **2026-10-18T02:18:29.550990+08:00**; completion **2026-10-18T02:29:03.257367+08:00**. This meets the10-minute requirement on the **restored image**, not on the attempted candidate. HTTP-failure samples during this restored observation: **0**. All recorded results are in rollback-monitor-samples.json and http-probes.jsonl.

Worker remained healthy/ready, Docker RestartCount0 since restoration, zero unexpected restarts, worker ERROR/CRITICAL lines, unregistered tasks or tracebacks during observation. The normal scheduled metadata-enrichment cycle succeeded: **True**. Recorded normal task events: `{"notifications.request_discord_recovery:received": 3, "notifications.request_discord_recovery:succeeded": 3, "notifications.request_email_recovery:received": 3, "notifications.request_email_recovery:succeeded": 3, "operations.data_health:received": 1, "operations.data_health:succeeded": 1, "tmdb.metadata_enrichment:received": 1, "tmdb.metadata_enrichment:succeeded": 1}`. These were preserved existing schedules, not jobs dispatched by this attempt.

Normal Celery registrations/schedule hash remained57 total entries (48 application,9 built-ins). Only `celery` was consumed. Dedicated manual queue had no consumer throughout/final live verification. New `movies.manual_discovery_pilot` was not registered on the normal worker. New correction/manual flags stayed absent/off, broader optional reconciliation false; no new correction/manual invocation or operation-state row appeared. Existing legacy scheduled catalogue/date-based automation remains as configured; no claim is made that every historical automatic import job is disabled.

All seven unrelated services retained exact IDs/images/start times/restart counts/configuration/mount/network fingerprints. API/frontend/Nginx/beat/PostgreSQL/Redis stayed healthy; Cloudflare Tunnel and Discord stayed running without configured health checks. Only worker was replaced to candidate and then restored; the RestartCount0 field does not mean no worker replacements happened. Reader's Corner, Dream Cast, Games, Instagram and OTT code/data paths were not replaced or reconfigured.

## Database and volume preservation

No attempt/rollback/monitor script issued production INSERT/UPDATE/DELETE, migration, import, movie repair, catalogue enrichment or task submission. Database reads ran READ ONLY. Database `ott_tracker`, revision `c13a2026dream`, full Texla movie/IMDb mapping and SELECT-only Tamil search47999 remained valid; prior repair was not repeated. New identity/pilot state count0. Persistent volume identities and all mount attributes were preserved; no media/private upload files were restored/copied/replaced.

The baseline was refreshed after the normal02:06 cycle and before replacement. Unchanged ordered table fingerprints: **external_ids, movie_credits, users, admin_audit_logs**. Fingerprints changed for **movies, movie_images, movie_release_dates, movie_ratings, ott_availability** alongside normal scheduled activity, including successful metadata enrichment on the restored worker. Exact before/after counts/hashes are retained. No global database freeze or per-field attribution of every background write is asserted; unchanged schedules were intentionally allowed to operate. No whole-database restore, sequence manipulation or automatic data undo occurred.

## Outcome, remaining limitations and stop point

The manual safeguards candidate is **not currently deployed**. Rollback image13cf… is healthy; candidate80a60… remains unchanged and available. Neither new path is active. No automatic retry or fallback was attempted after rollback, even while a listed window remained available. No discovery pilot/import or manual consumer was scheduled for later.

Remaining risks: original failed HTTP result missing; concurrent QUIC/tunnel fault not conclusively attributed; candidate did not complete production observation; historical Git provenance unknown; full authenticated/browser feature flows were not retested. No candidate-code regression was confirmed, and no proof of absence of one is claimed. Any future deployment requires separate authorization, fresh window/idle/drift evidence and review of availability-failure handling with retained diagnostics; do not reuse an expired slot or treat restored-worker success as candidate success.

Evidence directory `ops/manual-pilot-authorized-deployment-20261018/`: deployment-command.json, deployment-installed.json, monitor-failure.json, candidate-monitor files, rollback.json, tunnel failure/recovery intervals, independent origin/public probes, all test logs, rollback-monitor samples/result, queue snapshots, database baselines, runtime before/installed/final and final-report.json. **Stopped after restored-worker verification. Separate authorization is required before any further deployment, discovery execution or movie repair.**
