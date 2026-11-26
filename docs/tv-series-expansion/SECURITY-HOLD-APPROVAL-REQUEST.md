# Narrow security-hold approval request

24 October 2026. **Requested for local remediation only; NOT production execution or release-hold removal.** Owner/independent security approver remains NOT DESIGNATED.

The current owner's attached request explicitly says: “Do not apply changes to quarantined runtime files without their required separate authorization.” Existing R03/R04 records and the security readiness reports retain that boundary. This task prepared the concrete reviewable patch and completed independent safe work without assuming the boundary cleared.

## Exact local authorization requested

Approve **only** `recovery-transition-validation.PROPOSED.patch` under `ops/auth-independent-qa-20261024/`, SHA256 `52ec369b5b8bae8a0a9154fc3badd4901e7505996ee332a32f3d5c5cb80e0c3d`, against `app/core/recovery_admission.py` SHA256 `533537e411ce2cb3c228e0c0d37914a33de1c78a1eb0330c64ba417afa07cac7`.

Scope: local prepare/publish response validation, isolated regression/fault tests, new held review images and evidence. Expected benefit: no operation on malformed preparation and no success acknowledgement on inconsistent publication. Unknown outcomes remain closed/reconciled; no security-state reversal or permissive fallback. Review risks/tests/rollback in AUTH-RUNTIME-CHANGE-PROPOSAL.md before approving. Baseline drift invalidates the exact patch approval until re-reviewed.

**Not included:** production deployment/migrations/reset/configuration/signing changes; other runtime or middleware edits; historical reparent/stamp; external production provisioning; Journey/Chess work; public TV/ingestion; backup personal-data copying; hold removal. A local approval cannot make a provider independently durable or qualify an unsafe rollback image.

## External QA inputs still required

1. Name an independently administered/stored **nonproduction** security authority with protected current reference, protocol/integrity/freshness and retention/deletion/rollback evidence. Provide scoped access through an approved secret channel, not pasted credentials. Application identity must not release quarantine, delete history or rewind policy floors.
2. Identify encrypted independent physical-backup/WAL or equivalent security-event retention with verified continuity through every acknowledged security mutation and <=15minute RPO/preferred<=5minutes. A post-response fsynced local audit is not that guarantee.
3. Identify the actual external deployment/ingress authority, protected image-policy floor and access model that prevents direct old-image bypass. Existing launcher contract is not non-bypassable enforcement.

No provider/endpoint or commercial service choice is invented. The local audit/witness setup already proves API-lifetime separation; a second volume on the same Docker host is insufficient for whole-host disaster recovery.

## Protected full-backup and recovery authorization

Supply a current immutable protected artifact reference/checksum, source identity/PG version/consistent timestamp, complete table/object/count/integrity manifest, encryption/key/access/retention custodian and explicit permission for a designated secure restoration boundary. It must have no public exposure, production credentials/network, notifications or external jobs and must have an approved erasure policy. All movie/user/game/community/donation/TV records, constraints/sequences and migration records must be reconciled without publishing personal records.

The existing old dump is not approved for copying/restoration here. Synthetic logical restoration is not protected full-backup qualification. Full recovery additionally requires current trusted security history and no lost acknowledged revocations; keep auth quarantined on incomplete WAL/state. e95 downgrade cannot recreate lost archive rows; f1 partial index recovery remains catalog/data-owner controlled. Both are historical ancestors, not pending from current production c13.

After these technical prerequisites pass, separate security/schema/release acceptance, named deployment/rollback/recovery operators, workstream acknowledgements, an explicit SGT window and separate production execution approval are still required. No such approval is requested while mandatory gates remain open.
