# Phase 13 — deployment options

25 October 2026, Asia/Singapore. **Recommendation: strategy 2 for the bounded existing-Windows-admin threat; no migration authorized.** If the owner requires protection against root on the future serving host, select strategy 3 instead. Infrastructure administrator/control-plane compromise remains a trust-root risk in either case.

## Strategy 1 — current Windows/Docker host plus external audit/authorization

Security improves for application backups and post-event accountability, but current host root can launch old APIs, read/change DB state, recover secrets and reroute local/tunnel services. External authorization alone cannot prevent this. Reliability still depends on Windows/Docker Desktop; the confirmed update/engine relaunch illustrates the shared restart domain. No service migration means low immediate migration risk and configuration work, but it does not meet the privileged-host admission objective.

External history, restricted roles, off-host WAL/backup retention and monitoring still cost money and need separate administration. Provisional added budget SGD 30–140/month at the low-volume assumptions, excluding existing bills/labor. Secure rollback remains bypassable and cannot be qualified just by adding the Phase 12 broker. Expected work roughly 30–60 engineering hours for external infrastructure/protocol/QA, with host-admission blocker still unresolved. **Not acceptable as the final security architecture under this task's threat model.**

## Strategy 2 — separately administered Linux host plus independent authority/audit

Use one controlled Linux VM initially, regional placement such as Singapore after capacity/residency review, with the existing compatible Compose topology and pinned artifacts. Keep API/WS, PG16, Redis, Celery, Nginx/trusted frontend and writable media within this new trust boundary. Independent authority/audit remain outside its rollback domain. No Kubernetes or second general-purpose security DB is needed for the recommended DynamoDB-backed authority. Suggested8 GiB/4 vCPU is a **budget example, not measured sustainable capacity**. [Singapore region availability](https://docs.digitalocean.com/platform/regional-availability/).

Release identities have no root/Docker group/socket, arbitrary host commands, mutable deployment files, DNS/tunnel administration or policy-signing keys. A separately administered fixed deployment agent verifies signed full specs and one-use grants. Its host administrator is a trusted custodian, not the existing Windows administrator. Protected ingress/registrar/cloud credentials must not reside on the old host. If this separation cannot be staffed or credential custody cannot be established, this option fails and must not be labelled independent.

Compatibility is highest among the stronger options: existing long-lived WebSockets, workers and volume behavior can be retained without platform-specific redesign. New host firewall/storage/backup/update management and production-size load/recovery tests are required. Shared VM failure is an availability risk; durable off-host WAL/base backups plus protected history quarantine rather than fabricate recovery. One VM is not HA. Registry retention, immutable data/media backup and database role boundaries are additional controls, not assumed VM features.

Provisional incremental infrastructure SGD 125–235/month at the explicit low-volume model, with roughly 50–90setup engineering hours and4–8 hours/month operational effort. No savings from retiring existing hosting are assumed. Missing backup/media/WAL size or sustained auth traffic may raise cost. Rollback retains schema/history/data and uses independently authorized secure image replacements. **Preferred small-site option if the trusted-new-host-root boundary is explicitly accepted.**

## Strategy 3 — managed container platform with restricted control plane

Example: Cloud Run plus Binary Authorization, independent deployment identity/policy custody, managed PostgreSQL, compatible shared Redis service, external history/audit, durable media and separately managed workers/schedules. Ordinary application identities get no host Docker access. The current Windows administrator cannot deploy if they hold no platform/route credentials. The platform/IAM/registrar administrator is still trusted; breakglass and policy edits require independent access control and audit.

Operational host maintenance is reduced, but migration risk/complexity is highest. Validate PostgreSQL16 extension/schema compatibility, filesystem-to-object/media behavior, Celery execution/scheduling, connection pools, streaming limits, session affinity assumptions and WebSocket reconnect. Cloud Run WebSockets have request timeouts, up to60 minutes; connections are not a permanent socket guarantee. Do not change Chess or authentication here to fit a platform. [Cloud Run WebSocket guidance](https://docs.cloud.google.com/run/docs/triggering/websockets).

Managed rollback revisions alone do not enforce current security floor; old revisions/routes and direct URLs must be governed too. Continuous sockets can keep instances billable. A managed DB starting price is not HA/PITR/zero-loss admission qualification. Full backup/authority recovery and independent IAM permissions remain necessary. Estimated infrastructure **SGD 250–600/month provisional**, plus 60–120 engineering hours for compatibility/integration/migration rehearsals; minimum instances, worker compute, load, retained media and regional database sizing may exceed it. This is a planning envelope, not a vendor quote or comparison at identical capacity.

## What may stay on Windows

Development source, synthetic fixtures and non-authoritative retained artifacts can stay. During this phase everything continues as-is in production; this is a future allocation only. After an approved security cutover, Windows must not retain production DB writers, Celery/schedulers, auth-bearing origin HTML/JS, media writers, signing/cloud keys, production admin sessions or authoritative tunnel/DNS routes. Even a static frontend can steal entered credentials if served from a compromised origin. An independently protected CDN may cache verified immutable public assets; do not treat an attacker-controlled origin as trusted just because files are static.

Moving only FastAPI while leaving PostgreSQL/password state, Celery or control credentials on the compromised host does not meet the objective. Revoke/reissue inherited secrets/routes only in a separately authorized production cutover; **no credentials, services, volumes or holds were changed here**.

## Decision prerequisites

Choose strategy 2 versus strategy 3 and name an independent custodian with a secure control device. Approve bounded QA expenditure and resource/account ownership before provisioning anything. Validate external latency against unchanged 0.3s/0.75s deadlines before integrating; do not buy a low-cost design that cannot meet the fail-closed protocol. HA, tighter RTO or a stronger host-root adversary may justify strategy 3 or additional nodes, but no such spending or service migration is inferred from this design.
