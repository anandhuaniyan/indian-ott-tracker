# Phase 14 — exact next approvals

25 October 2026, Asia/Singapore. **Production NO-GO. No production execution approval is requested.** Preparation is local only; every existing hold remains.

## First approval: independently administered synthetic QA provisioning

Owner must designate the infrastructure/root custodian, separate security authority administrator and independent audit-retention custodian, with secure devices/MFA/account recovery and no inherited Windows-admin credentials. Supply non-secret account/role/VPC/resource identities and custody evidence. Multiple accounts controlled by one unrestricted administrator do not satisfy independence. **Custody currently BLOCKED.** Strategy2trusts the new Linux root; if that root is also untrusted, select a managed independent platform instead.

Approve an exact, bounded QA resource list/change-set/artifact manifest, region, test duration/teardown, retention expiry, billing owner/alerts and explicit spending authority. Proposed host: Ubuntu 24.04LTS/8 GiB/4 vCPU in sgp1, private VPC, separately encrypted20 GiB state volume, restricted single-custodian SSH, no public internal ports and no production credentials/data. Proposed AWS ap-southeast-1state: KMS/DynamoDB/PITR/logs; separate audit account versioned compliance-retained receipts, read-only verifier role and source-account trails delivering to protected central logs. Endpoint deployment/credential adapter and signed receipt/control implementation need reviewed scope before activation. Templates create no serving Lambda and seed no trust baseline.

The complete upper scenario is aboutSGD 250/month before tax, above the provisional235. Select a verified <=235all-in profile or explicitly revise that ceiling; the prior figure is not spending permission. Do not automatically cut backups/security to fit it. Compliance storage can survive teardown and keep accruing costs; agree maximum objects/requests, immutable retention period and custodian cleanup responsibility first. Exact unexecuted rendering/change-set/provisioning steps are in `ops/tv-series-phase14/runbooks/provisioning.md`.

This approval excludes protected data, production infrastructure/migrations/resets/credential/routing changes, TV/ingestion, and additional quarantined runtime edits. No credentials or secret values should be provided in chat; provisioning must occur on the independent custodian device using approved secure access.

## Required independent QA acceptance after provisioning

1. Verify actual host ownership, SSH/cloud firewall, root/device isolation, LUKS/key recovery, pinned images, no public PG/Redis/API, private networking and remote log/alert delivery. Test boot/restart/update/storage-loss under custodian control.
2. Validate CloudFormation/IAM/KMS/schema with the provider; resolve every ARN/parameter/central log-bucket delivery policy. Test caller-role denial, principal binding, cross-account receipt version/retention/delete-marker behavior and denied overwrite/delete/restore operations. SDK fake tests do not satisfy this.
3. Deploy/review the prepared IAM handler and implement app credential adaptation, protected genesis/epoch/control reconciliation, KMS receipt signature/verification and bounded verification. Any required quarantined runtime patch needs its own exact security-hold approval. Do not make IAM anonymous or extend authentication deadlines.
4. Test real independent sequencing/publication/replay/missing/conflicting history, local/authority/audit rollback and loss, interrupted acknowledgements, PG/Redis recovery, actual two-API HTTP/WS lifecycle and image replacement. Preserve all user/password/account/admin/key invalidations; missing trusted history must quarantine. Total trust-root loss is not declared detectable.
5. Implement/review independent policy/nonce/completion journal and fixed deployment executor; prove old-host Docker/Compose cannot obtain trusted ingress/data credentials. Test actual controller restart, outage, unauthorized old image/spec and explicitly authorized secure rollback. New Linux root remains a stated trusted role, not a solved bypass adversary.
6. Measure actual remote RTT/queue/DB/CPU/memory/event rate against unchanged0.3s/0.75s limits and reprice. No256/64run before recovery security qualification. Do not approve a design that fails its required bounds.

## Separate later approvals — not bundled

**Protected restore C:** exact current artifact/WAL/security/media identities and trusted consistent timestamps/checksums; encrypted target/transport/access/custody/retention/disposal; explicit personal-data read/restore scope. The executable runbook remains unrun. No safe approved target exists yet; gate BLOCKED. A recent base backup alone cannot preserve acknowledged security changes.

**Migration D:** only after security and full restore qualify, approve exact c13→c14→c15→s01graph/image/schema/config, exclusive lease, migration role, successful backup/zero-loss receipt, named operators and SGTwindow. No stamping/skipping/security downgrade or startup auto-migration. Gate BLOCKED.

**Production E:** only after all mandatory technical/recovery/rollback gates pass, name release/rollback/recovery/monitoring owners, explicit SGTstart/end/rollback buffer, signed scope/thresholds/alerts/communications, workstream acknowledgements and event/match/conflict clearance. Any infrastructure/service/routing/credential migration must be explicitly included; no inferred authorization. Gate BLOCKED.

**TV public activation:** verified metadata/artwork/provider/ingestion commercial rights and attribution, permitted source data, actual Safari/VoiceOver/keyboard/mobile/screen-reader acceptance, privacy/public-edge and operations approvals remain missing. API access is not licensing. Journey and Chess recovery stay paused; no auth hold or other workstream hold is removed.

The minimum next owner action is the named-custodian, bounded-spend, account/retention-specific **synthetic QA provisioning approval** above. Production authorization must not be requested yet.
