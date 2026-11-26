# PostgreSQL authentication isolation — STOPPED before application

Checkpoint: October20,2026,16:27SGT (08:27UTC). This authorization was inspected but no authentication change was applied.

## Failed mandatory source-network gate

The qualified prefix ops/database-isolation-20261020/proposed-hba-prefix.conf contains:

    local ott_tracker ott_garividi_0ec27293 scram-sha-256
    host ott_tracker ott_garividi_0ec27293 all scram-sha-256

It permits target-database login from every TCP source address and from the local Unix socket. The latest authorization instead requires a specifically approved source network. It does not identify a CIDR or expressly approve all addresses/local socket access. No equivalent explicit CIDR approval was found in the reviewed report or provisioning request. The previously selected Docker network is not itself a grant of source-network authorization.

A read-only Docker network inspection confirms indian_ott_network currently has subnet172.21.0.0/16 and gateway172.21.0.1. The database was previously observed at172.21.0.3; this is the server address, not a proposed client source /32. The future one-shot container would obtain a client address on that network. A subnet rule permits all clients on that subnet that possess the future role credential, not exclusively one container.

Using the existing all-address rule would exceed the new restriction. Substituting a CIDR or deleting the local target allow without review would change the exact qualified prefix. Neither substitution was made. Per the mandatory stop condition, this operation stopped before production application.

## Checks completed and limits

All three isolation qualification source hashes still match source-hashes.json, including the proposed prefix SHA256 a540cd2e0553812968db906975caed8d050177a932f30f93b5c1cb5cac69f45b. Prior isolated qualification remains62/62; it qualified the all-address/local-allow variant, not a newly restricted CIDR variant. No new production role/credential was created to test authentication.

No production HBA read/write, include-file change, configuration reload, restart, GRANT/REVOKE, account provisioning, pilot record insert, database update/delete, Celery dispatch or discovery activation occurred in this attempt. No backup or post-change verification is claimed: the operation failed the earlier source-approval gate. The recorded prior HBA MD5 3f1a04ebe46ac5af105962d6be6360c2 is historical evidence, not a freshly captured before/after hash for this attempt. No after hash or successful reload exists.

Neither production hold was released. This attempt did not seek a security-change exception from the owners after the source-network gate failed; prior pilot-only confirmations are not asserted as permission for a new HBA change. Existing-account connectivity and service health were not freshly requalified after the early stop. Nothing in this report asserts successful production isolation.

## Proposed next scope for explicit review

Confirm the exact source CIDR. Candidate172.21.0.0/16 is the currently observed Docker subnet, not yet approved. Also specify whether local-socket login by this future pilot role should be rejected; the planned disposable one-shot runtime uses TCP and does not require a production database socket mount.

A narrower proposed design would reject local connections for this role and allow its ott_tracker TCP connection only from the approved CIDR, followed by all-database and replication rejects. This is not the unchanged qualified configuration and must be independently reviewed and isolated-tested, including in-subnet success, out-of-subnet denial, socket denial and unchanged existing-account behavior. No revised production configuration or authorization is created here.

After source-scope approval and qualification, obtain both owners' exact security-change permission, capture fresh production rule/file/include and baseline evidence, back up the original file securely, verify syntax/reload/rollback, then request or obtain explicitly applicable controlled-change approval. Do not transfer this stopped attempt automatically into a new attempt. Role provisioning and Garividi execution remain separate approvals.
