# Coordinated premium-baseline worker deployment — STOPPED

**2026-10-18T20:10:59.532796+08:00 — STOPPED before replacement.** The primary window had not yet opened when this report was recorded. This stop is for an unverified exclusive release hold, not expired timing or a failed worker candidate.

The current authorization requires deployment coordination. The reviewed reconciliation plan requires the release owner to establish a hold across Codex/Antigravity/human frontend, Games, API and infrastructure releases. The asynchronous confirmation request received no answer. Idle chat/process snapshots cannot establish that commitment. The explicit local deployment gate remains `confirmed: false`; it was not bypassed. No deployment script or Compose mutation was executed, and no automatic fallback/retry is armed.

## Completed checks

- **387 worker regression tests passed**, exact approved candidate, no network and synthetic test data.
- **8 PostgreSQL safety checks passed**, disposable isolated `discovery_qa`, not production. QA resources cleaned up.
- **152 host safety tests passed**: 31 corrected process/mount/queue guards, 8 primary-window boundary tests, 54 Cloudflare-aware actual monitor integration tests, 59 capture/availability tests.
- Fresh read-only static preflight passed: production Compose project, full runtime fingerprints, exact candidate/current images, two-file approved candidate delta, configuration/environment/mount/network preservation, normal registry/schedule, disabled correction/manual flags, no manual consumer, zero queued/unacked/manual backlog, read-only database/schema/identity checks and paired public/origin health. This pass is not the final just-before-replacement gate and cannot override missing coordination.
- The supported `-eo pid,args` diagnostic and live Celery queue/registration inspection passed. No matching Docker/Compose/buildx/Antigravity/Code deployment process was observed at 20:07:55 SGT; the Games chat was idle. These are point-in-time observations.
- Closing full runtime snapshot equals preflight baseline: all eight tracked IDs/images/starts/restarts/configuration fingerprints unchanged; health-checked services healthy and others running.

## Images and preservation

Previous/final worker: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.

Approved candidate, not deployed: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.

Frontend remains `sha256:e103f1427b2042a690baa92a0da0a558755f967d7a231e2f105412906eacdc78`. Existing premium/history functionality and its separately documented animation limitation were untouched. API, beat, PostgreSQL, Redis, Nginx, tunnel and other tracked services were not replaced/restarted.

No production SQL write/migration, import, metadata repair, discovery activation/application task dispatch, manual consumer, schedule/queue change or Cloudflare/configuration modification occurred. Database diagnostics used READ ONLY transactions. Normal background work continued; this is not an entire-database freeze claim. New discovery paths remained disabled at preflight. No candidate monitoring ran (0 minutes), no rollback was necessary or executed, and no live candidate success is claimed.

## Resume boundary

Confirm the exclusive release hold, then explicitly resume within a still-valid authorized window. The primary latest replacement start is 20:12:45 SGT; fallback latest start is 20:27:45 SGT, but neither is automatically selected after this stop. Repeat complete fresh final runtime/queue/task/backlog/health/configuration/image checks and respect the 150-second startup allowance and next-job margin. If both windows expire, prepare new timing evidence and obtain new approval. Do not clear stopped-attempt evidence or bypass drift/hold guards.

Evidence: `ops/manual-pilot-premium-deployment-20261018/`, including authorization, pending hold, preflight capture, exact-image/PG tests, checker logs, qualified source hashes and final runtime/report. Stop pending user coordination confirmation; no production attempt occurred.
