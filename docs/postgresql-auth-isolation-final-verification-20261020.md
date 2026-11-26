# PostgreSQL authentication isolation — final authorization verification

**SUCCESS — the exact authentication-only change was already applied once by the coordinated release chat and has now been freshly reverified read-only. No second application or reload was performed.**

## Scope and timestamps

- Original executing chat: Fix OTTTracker homepage regression, thread 01a13f7c-1281-7872-b28d-69a69fc154a0. Successful application is documented in postgresql-auth-isolation-application-20261020-success.md and its immutable execution journal.
- Original controlled application began: **2026-10-20T16:45:06.443444+08:00**.
- Atomic file publication: **2026-10-20T16:45:07.020289+08:00**.
- Validation: **2026-10-20T16:45:07.365674+08:00**.
- Reload acknowledgement: **2026-10-20T16:45:07.368674+08:00**; PostgreSQL logs independently record SIGHUP and configuration reload.
- Original main verification completed: **2026-10-20T16:45:48.061806+08:00**.
- Current-request initial UTC clock observation: 2026-10-20 08:49:07 UTC = **16:49:07 SGT**.
- Fresh read-only verification: **2026-10-20T16:51:03.906696+08:00 through 2026-10-20T16:51:44.900888+08:00**.
- Existing success was detected before any write path was invoked. The one-operation authorization was not treated as permission to duplicate the prefix, reload again, provision an account or run a pilot.

## Independent hold-owner permissions

- Games/frontend owner: thread **01a0f161-0d07-7833-8f7d-f93c7315856b**, turn **01a15879-5477-7232-8294-27ff74b82f91**, title Add OTTTracker Games section. The direct thread record confirms AUTH CHANGE PERMITTED for this exact role, database, CIDR, SCRAM, rejections, reload and configuration-only rollback; no conflicting operation.
- September OTT owner: this chat, thread **01a13b7b-fcc8-72d3-be2c-effe64cf71c3**, turn **01a15879-5f74-7ff3-8013-ce23202d2afe**. Its separate AUTH CHANGE PERMITTED confirmation permits the identical narrow exception; no conflicting operation.
- These are distinct owner threads and original confirmations, not two copies of one approval. Source provenance is recorded in ops/postgresql-auth-application-20261020/hold-permissions.json and independently checked against the direct Games thread and this chat history.
- Both general production holds remain active. Enna Vilai and Medical Miracle stay parked with approvals/evidence preserved. No hold was released.

## Exact configuration difference and include ordering

The only production file changed by the completed operation was **/var/lib/postgresql/data/pg_hba.conf** in indian_ott_postgres. Ownership/mode **999:999:600** remain exact. The following qualified prefix was prepended before every broader rule:

```conf
# Prepend before every existing broader authentication rule.
local all ott_garividi_0ec27293 reject
local replication ott_garividi_0ec27293 reject
host replication ott_garividi_0ec27293 all reject
host ott_tracker ott_garividi_0ec27293 172.21.0.0/16 scram-sha-256
host all ott_garividi_0ec27293 all reject
```

- There are **no include files/directives** in the current tree. No include was introduced.
- Effective order: five dedicated-role rules, then the seven original records in their original relative order.
- Fresh byte comparison verifies the current file equals the qualified UTF-8 LF prefix plus the exact backed-up original bytes. The original suffix is unchanged; no other role rule was edited.
- All **12 parsed rules have zero errors** and exactly match the successful execution journal. The current approved Docker network remains **172.21.0.0/16**, gateway 172.21.0.1.

## Configuration/source hashes and qualification

- Original full-file SHA256: `af0fdb739b67d1a552cd82c19311b813e753d4f651a61e6b563f48b55dca5e74`.
- Current/applied full-file SHA256: `15f383819b6b6e57a5d1f2a875c529f6cf1707b49acf4d432e5f1a0fb0ff2073`.
- Qualified prefix artifact SHA256: `6070036bebb02e5a20e93f9b87920d10a4d074c2f2f1867d0703d350dfa7f1a0`.
- Qualified harness SHA256: `0ae1e3718d347a5fd80711ed4739376c261ecbb5416280d3cbe4ef11d60cac64`.
- Both qualified source hashes remain unchanged. The two retained isolated PostgreSQL 16 runs each passed **74/74**, zero failures. Those isolated checks are not presented as successful authentication with a nonexistent production account.

## Reload and connection results

- Current PostgreSQL: **16.14 (Debian 16.14-1.pgdg13+1)**, database ott_tracker, system identifier 7666817080197972007; active HBA path matches the reviewed path.
- Fresh backend configuration-load timestamp: **2026-10-20T08:45:07.369838+00:00**.
- The original journal records successful syntax/order checks before its single no-restart pg_reload_conf call, a true acknowledgement, advanced configuration-load time and matching server SIGHUP/reload log. Fresh log inspection found the reload evidence and no HBA-not-reloaded error. No new reload was issued.
- Existing API, worker and Beat each established a **fresh authenticated connection and successful READ ONLY query**.
- Existing administration/maintenance login to ott_tracker, postgres and template1: PASS. Monitoring catalog queries: PASS. Schema-only pg_dump with discarded output: PASS. pg_isready: PASS. No production restore, VACUUM, migration or maintenance write was used as a probe.
- Prior immediate no-role live probes verified approved-subnet target access requests a SCRAM password; postgres/template1, Unix sockets, IPv4/IPv6 loopback and physical replication were HBA-rejected. Their retained results are linked in verification.json. Fresh exact file, load-time and role-absence checks confirm the same configuration remains in place.
- No temporary account was created. **Successful credential-based login has not been tested**, because the dedicated role remains absent.

## Preservation and final eight service fingerprints

- Roles, memberships, ownership/schema, constraints, RLS policies, triggers, routines, PUBLIC relation/schema/routine ACLs and effective login table/column/sequence privileges match the original pre-application security snapshot.
- No role creation, GRANT/REVOKE, PUBLIC change or credential change was performed by the original configuration-only operation or this verification. Existing container configurations are exact; no passwords or password hashes were collected for the fresh comparison. This is scoped operation evidence, not a claim of global forensic coverage of all independent operators.
- Production application-data effects by the original authentication operation: **0 inserts, 0 updates, 0 deletions**. Additional effects by this verification: **0**. Normal independent scheduled background work is not stopped or attributed to this operation.
- All **eight containers are running**, the **six configured health checks are healthy**, and all full fingerprints, IDs, images, starts and zero-restart counts match the successful application baseline. Cloudflared and Discord have no configured Docker health checks. No container was replaced/restarted by this work.
- Full final fingerprints: [final-container-fingerprints.json](../ops/postgresql-auth-final-verification-20261020/final-container-fingerprints.json).

- indian_ott_api: ID `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`; image `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; configuration fingerprint `f192fd1967962ff265b4e3e7f052288e617cd8704e4979dcc94ae7c48e7d5da2`; status running, health healthy, restarts 0.
- indian-ott-tracker-frontend-1: ID `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`; image `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; configuration fingerprint `3a4e32674681e9b4c1010d6d8ace7ad7e0da06269242e0dafb6a26a8cc02d963`; status running, health healthy, restarts 0.
- indian-ott-tracker-worker-1: ID `b845fd8a9f41a0614f1d70497293f7dc694b3db998c0a877ef69200745d11be5`; image `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`; configuration fingerprint `68777c2a16ae91d633bc5d6f692b6fd656bbaed4171e728fe389b5c8e623587b`; status running, health healthy, restarts 0.
- indian-ott-tracker-beat-1: ID `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`; image `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; configuration fingerprint `8516f489d3956bc67589f20ac554125cf0f8b52c233e2f688f06cdf7cf4d4a8b`; status running, health healthy, restarts 0.
- indian_ott_postgres: ID `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; configuration fingerprint `74041ac1ec42c4d14505b8ff52d3a0f9fbb60b96b7ff14d36ed150e61ef2dc2e`; status running, health healthy, restarts 0.
- indian_ott_redis: ID `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; image `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; configuration fingerprint `b77bf4ff56f4d6331ba014055b9a9f4f85077689e0edf763463d9f83aad4487d`; status running, health healthy, restarts 0.
- indian_ott_cloudflared: ID `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; image `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; configuration fingerprint `63e148d71e20596f9558733147bc38847f5b5f69c90f652c0181448387fc2fac`; status running, health not configured, restarts 0.
- discord-bot: ID `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`; image `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; configuration fingerprint `ce1a462d45c9cc49a62e51fc65db4c06f81ee592e120b2d0ac7691868bf1387e`; status running, health not configured, restarts 0.

- Fresh worker registry/schedule and live queue/process verification passed: **both new discovery paths remain disabled; no manual consumer exists**. No Celery business task or discovery run was dispatched.

## Rollback readiness

- No critical verification failed. **Rollback was not required or performed.**
- Exact original backup remains at backups/postgresql-auth-isolation-20261020/pg_hba.original, verified against the original full-file SHA256. Original permissions and protected-backup evidence remain in the application journal/report.
- Qualified rollback restores only the saved HBA bytes and metadata after checking for concurrent drift, validates the restored rules, reloads without restart and rechecks clients. Never overwrite unexpected concurrent changes or restore application data. The completed operation is closed; this verification does not independently authorize a later rollback.

## Remaining limitations and stop

- The /16 permits any reachable client with an observed approved-subnet source and valid future credentials; it does **not** identify a specific container. NAT/routing and other attached clients remain residual considerations.
- HBA explicitly rejects physical replication. Logical replication uses a database connection and must additionally be denied by the future account NOSUPERUSER/NOREPLICATION flags; this requires separately approved provisioning/verification.
- This authentication change adds no TLS, row isolation, credential expiry or grants. Existing broader trust behavior and PUBLIC permissions intentionally remain unchanged.
- No successful pilot-role authentication or pilot transaction is claimed. Restricted-account provisioning, credentials/expiry, privilege review and Garividi execution still require separate explicit authorization.

**SUCCESS. Stop: no account provisioning, Garividi pilot, worker deployment, discovery activation, scheduling change or hold release.**

Fresh evidence: [verification.json](../ops/postgresql-auth-final-verification-20261020/verification.json), [security-preservation.json](../ops/postgresql-auth-final-verification-20261020/security-preservation.json), and [discovery-check.log](../ops/postgresql-auth-final-verification-20261020/discovery-check.log). Original success report: [postgresql-auth-isolation-application-20261020-success.md](postgresql-auth-isolation-application-20261020-success.md).
