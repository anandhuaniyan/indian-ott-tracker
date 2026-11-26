# Phase 12 — security infrastructure

25 October 2026, Asia/Singapore. **Independent security history: PROTOTYPE. Authentication recovery: BLOCKED for production. All holds retained.**

## Baseline and scope

Git HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. The working tree was already extensively modified; it was not reset, staged, cleaned or used to rebuild candidates. Phase12 changes are confined to new QA code/evidence under `ops/tv-series-phase12-20261025/` and the six PHASE-12 documents. Initial source manifest covers681 existing files. Final verification compares those bytes and four frozen archives; see `final-verification.json`.

Approved `app/core/recovery_admission.py` SHA256 remains `5fe457a6657852ed549f6499333b099c4842d8c67f60aa0895bd69f70df8f780`. Approved proposal hash remains `52ec369b5b8bae8a0a9154fc3badd4901e7505996ee332a32f3d5c5cb80e0c3d`. `scripts/backend_entrypoint.py` remains `401f30df72d307908ead97cfa9bcc28664d286ce812b321a5047f14eedc5af43`; Dockerfile still invokes this read-only guard. No runtime, migration, frontend, authentication deadline or rate-limit change was made.

No Phase11 report was found. Phase11 is not presumed passed. Its permitted restart investigation and isolated preparation were performed before this prototype; `phase11-prerequisite.json` records the gap. Prior Phase10 reports and approved-patch validation were reviewed. A bounded Codex snapshot observed this chat active and nine other OTT chats not loaded; this is not evidence that external owners have stopped work. No chat was interrupted or messaged. Ownership remains new Phase12 QA/docs only.

## Restart investigation

**Cause CONFIRMED: Docker Desktop update followed by backend/WSL engine relaunch. Initiator UNVERIFIED.** Times below are UTC on24October; add8hours for25October SGT.

- `com.docker.backend.exe.log.20261025-073349.692`, line3239,18:20:22.253Z: GUI update-event payload names current4.94.0 and target4.96.3. An event is not proof of a particular human's identity.
- `Docker Desktop Updater-241994 (244472).exe.log`,18:20:29.859Z–18:21:28.163Z: updater/installer sequence; line9 includes `--auto-update --confirm --auto-close-and-start-app --quiet`.
- `Docker Desktop.exe.log`, lines152/154: backend exit18:21:25.539Z and launch18:21:28.131Z. Backend log lines3746/3748 show Linux/WSL engine starting at18:21:28.966Z.
- Seven production containers start18:21:57–18:22:01Z, matching02:21:57–02:22:01SGT. Tunnel starts18:22:00.328Z and registers connections18:22:00.826Z–18:22:03.102Z.
- Windows LastBootUpTime is15:51:34.500Z, earlier than the event. A host reboot at02:22 is not supported. Current restart counters0 and OOMKilled=false do not independently establish historical cause.

Evidence: `host-readonly.json`, selected/redacted `docker-restart-evidence.json`, `production-readonly-initial.json`. System-event inspection could not establish a usable matching event record. Daemon historical event query returned zero retained records; zero is not absence proof. Bounded PostgreSQL/API/Redis startup-log selection had no matching retained lines; it is not evidence they did not restart. The updater/engine/tunnel sequence supports the cause without attributing an operator. No update or restart was initiated by this task. Operator acknowledgement and refreshed release baseline are still required before execution.

## Implemented QA boundary

`history.sql` creates a separate disposable PG16 authority, outside the application database's backup/recovery operations in the test. Its NOLOGIN table/function owner is separate from writer, reader, policy-control and broker roles. Ordinary writers can only append REVOKE/SECURITY_COMMIT through a security-definer function with fixed search_path and serialized compare-and-swap head checks. They cannot update/delete/truncate/drop events, change the policy floor or issue admission grants. No production role was created.

Entries bind contiguous sequence, event UUID, kind, PostgreSQL canonical payload text and previous SHA256. The host adapter verifies the full chain against an explicitly provisioned anchor. Missing, corrupt, stale, conflicting or committed-but-unsealed state closes admission. There is no automatic trust reset. The wrapper acknowledges only after commit, reread and anchor replacement. Policy revisions are monotonic; grant consumption and expected policy revision/hash are checked under the same transaction lock. An unsealed or uncertain write must be reconciled, never relabelled success.

Synthetic records cover logout, password change/reset, disablement, deletion, session generation, admin revocation, signing-key rotation and WebSocket revocation. These are test history records, not new integration into the real handlers. Existing two-API handler evidence is retained separately. The local adapter is intentionally unavailable to production application code.

## Results and limits

`qualification-results.json`: **36/36 checks PASS**, including the broker aggregate. `broker-results.json`: **14/14 detailed broker checks PASS**; these are not14 additional independent lifecycle checks. `migration-preflight-results.json`: **20/20 offline planning checks PASS**. First run retained as `first-run-results.json`:28/29 with ConnectionTimeout at the QA restart check. Its tmpfs persistence and ephemeral published-port handling were replaced by an owned volume and port rediscovery. Corrected final run passes. It is not the historical unexplained HTTP reset and does not resolve that separate incident.

Verified: nine synthetic transition acknowledgements; six writer-permission denials; unsupported admission publication denial; no head change on denied publication; committed/unsealed write denied; missing/corrupt/stale anchor denial; history rollback detected while anchor survives; hash conflict denial; QA authority restart continuity; authority outage denial; policy downgrade and stale admission-floor denial; image execution failures cannot report success; grant replay denied. All QA containers and the task-owned volume were removed after label verification. No production mount or network was attached.

**Two negative controls remain security failures for the desired production guarantees:**

1. Restoring authority and anchor together accepts their mutually consistent older state. The test deliberately demonstrates this undetectability. It is not safe recovery.
2. A privileged Docker host operator can launch the old image outside the broker. See the companion enforcement report.

Same-host PG and a host-file anchor are not independent durability. Hash chains detect inconsistency against a surviving trusted head, not rewriting of every trusted reference. A DB administrator can rewrite authority data; the surviving anchor detects tested divergence. The host operator can rewrite both. The anchor is not protected against host compromise, directory-fsync/power-loss behavior or shared backup rollback. No independent WORM retention, remote commit receipt, external key custody or independent WAL/archive account was supplied. Client-level synchronous_commit configuration is not a hostile-client durability proof.

## Architecture recommendation and exact prerequisite request

Reuse the recovery admission protocol and approved validator. Place history and its protected high-water mark in a separately administered, separately backed-up failure domain; keep signing/control credentials out of API images and app DB/Redis snapshots. An ordinary application writer must have append/CAS capability only. Require verifiable committed security-history receipt before acknowledging a security mutation, including uncertain prepare/publish recovery. Retain evidence through API replacement and security-fixed rollback. Define repair from a surviving trusted reference, with authentication quarantined whenever history, freshness or continuity cannot be established.

Approve/provide a non-production external authority target, its storage/account/region and administrator separation evidence, retention/immutability policy, protected key/anchor custody, permitted scoped test credentials through a secure channel, audit access and allowed destructive failure tests. Prove crash/failover/restore continuity and acknowledged-revocation retention across loss of each recovery domain. Do not provision or change production under this approval. Integrating a real adapter into quarantined runtime requires a separately reviewed exact patch. Without these dependencies, **no zero-loss or independently durable qualification is claimed**.

Prior approved evidence is retained:9 offline patch contracts,31 component contracts per patched image,84 real-service phase receipts/148 boolean checks, eight HTTP fault cases all503 and zero false successes, and cross-instance socket closure1008 in2.004seconds. No source/image assumptions changed, so these were not repeated. They remain conditional same-host recovery evidence, not production durability certification.
