# Phase 13 — final readiness

25 October 2026, Asia/Singapore. **PHASE 13 PARTIAL: design, cost model and approval package complete; independent infrastructure and protected recovery unqualified. Production unchanged by this task.**

## Required decisions

- **RECOMMENDED SECURITY ARCHITECTURE:** hybrid D — existing transactional PG security state plus external regional DynamoDB/HTTPS security authority and synchronously retained, independently controlled integrity receipts; separately administered Linux serving/credential/ingress boundary (strategy 2). Trust the new host custodian explicitly; choose managed strategy 3 if that root must also be outside trust.
- **INDEPENDENT HISTORY: BLOCKED. OLDER-IMAGE ENFORCEMENT: BLOCKED.** Existing local prototypes are not newly qualified or promoted.
- **EXISTING HOST SUITABILITY: INSUFFICIENT** as the protected production boundary against its own administrator. It may remain development/fixture infrastructure after a separately approved future cutover.
- **ESTIMATED ADDITIONAL MONTHLY COST: SGD 125–235**, provisional low-volume infrastructure budget including 10% reserve, excluding labor/tax/existing bills. No current FX quote, selected-region vendor quote, capacity or actual traffic is implied.
- **PROTECTED BACKUP: BLOCKED. SECURE ROLLBACK: BLOCKED. MIGRATION LAUNCH: BLOCKED.** Approval requests/runbooks prepared, prerequisites absent.
- **CONTENT RIGHTS: BLOCKED. ACCESSIBILITY: BLOCKED. OPERATIONS: BLOCKED.**
- **CODE-ONLY DEPLOYMENT: NO-GO. FULL TV ACTIVATION: NO-GO. PRODUCTION: UNCHANGED.**

## Specific new findings

1. An external signing/approval service alone does not solve local root bypass. Exclusive production serving and credential authority must move outside the old administrator's control. Moving FastAPI alone while leaving DB/Celery/ingress/signing credentials on Windows fails this objective.
2. Retained object versions do not make a mutable latest pointer monotonic. The proposed authority requires a protected epoch, transactional sequencing, version-aware retained receipts and explicit handling of non-atomic DB/object publication. No acknowledgement before required independent receipt verification; intermediate state stays quarantined.
3. Separate administrators, secure devices, account recovery and credential custody are essential costs/requirements. Two services backed by the same unrestricted administrator do not establish independence. New Linux-root compromise is a stated residual risk; stronger threat scope requires platform-level enforcement and independently restricted ingress/IAM.
4. Source shows two uncached remote head requests per `allowed()`. At 50 checks/second continuously this is 259.2 million head requests/month before mutation/retry traffic. The low-volume cost range would not apply. Remote latency must fit unchanged 0.3s request/0.75s admission bounds; no timeout/security relaxation is proposed.
5. Current protected-backup access is explicitly unauthorized and no approved target exists. Design completeness does not make restore or migration ready. RPO 15 minutes for general data does not permit losing acknowledged revocations or accepting old password/account/admin state.

## Evidence and tests

New reconciliation confirms 681 source hashes, 34 Phase 12 artifact hashes and four frozen archives unchanged, with required reports present. Git HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. Approved validator/startup/patch identities and graph hash are in `ops/tv-series-phase13-20261025/reconciliation.json`; no app/runtime, migration, frontend, existing prototype or frozen candidate changed.

Read-only current production observation: seven running containers, same prior API 168e… and frontend 78b0…; c13a2026dream/88 tables/PG16.14; archive_mode off, no synchronous standby/WAL sender and recovery-authority presence flags false. Sampled active migration query count 0 is not an exclusive hold or external ownership clearance. Final container/schema comparison is in `final-verification.json`; no production write, restart, deployment or credential/config change occurred. Database size/activity may change normally; no all-row or media-content immutability claim is made.

Bounded chat inventory observed this chat active and nine OTT chats not loaded. It cannot prove external deployment/game clearance. Existing security/auth/migration/TV/Journey/Chess/Games/Instagram/OTT holds are retained. No messages or interruptions occurred; no owner/window was designated.

**New auth/security prototype runs:0. New cloud resources:0. QA containers/volumes/networks created:0.** No need to clean another workstream's QA resources. Existing148 conditional recovery checks and Phase 12 36/14/20 suites were preserved, not rerun or summed as new evidence. Phase 12 all-reference rollback and direct privileged image-start negative controls remain unsafe. `qualification-scope.json` records each scenario as VERIFIED, PROTOTYPE ONLY, BLOCKED or NOT TESTED; VERIFIED negative observations are not security passes.

New cost model executes **six arithmetic/assertion checks**, including subtotal/FX/reserve/request amplification/managed compute example and traffic sensitivity. These are cost checks, not authentication/security tests. No synthetic production analytics, performance qualification or unexplained-reset resolution was claimed. No protected backup content was read/copied/hashed/restored. Existing licensing/manual-accessibility evidence remains missing.

## Deliverables and changed files

Eight new documents only under this directory:

- PHASE-13-INDEPENDENT-SECURITY-ARCHITECTURE.md — A/B/C/D properties, trust/custody/protocol/failure/recovery requirements.
- PHASE-13-IMAGE-ADMISSION-THREAT-MODEL.md — ten attacks, preventive versus audit/detection boundaries and real QA acceptance.
- PHASE-13-DEPLOYMENT-OPTIONS.md — Windows, controlled Linux and managed alternatives, compatibility/effort/cost/residual root risks.
- PHASE-13-COST-COMPARISON.md — official pricing references, provisional line items/FX, labor and sensitivity.
- PHASE-13-PROTECTED-BACKUP-PLAN.md — exact 15-step gated restore and data-handling approval.
- PHASE-13-SECURE-ROLLBACK-PLAN.md — image eligibility, independent journal/rollback and c14/c15/s01 launch/failure constraints.
- PHASE-13-APPROVAL-PACKAGE.md — separate A/B/C/D/E requests and TV rights/accessibility/operations checklists.
- PHASE-13-FINAL-READINESS.md — this decision.

New evidence/tools under `ops/tv-series-phase13-20261025/`: reconciliation/source status; bounded coordination record; qualification classification; transparent cost calculator/results; copied reviewed read-only production metadata probe/receipts; final verifier and artifact inventory. Exact paths/bytes/SHA256 appear in ARTIFACT-MANIFEST.json, excluding itself and transient bytecode. These tools neither provision cloud resources nor run production migrations. No new competing auth implementation was built.

## Next required owner decision

**Select and budget the independent synthetic QA architecture, naming a separate security/audit/host custodian and accepting strategy 2's trusted-new-root boundary, or select strategy 3for the stronger threat.** The proposed low-volume infrastructure allowance is SGD 125–235/month with limited QA duration/teardown terms still to be set. This decision unlocks real independent testing; it does not grant purchases until scope/budget/custody are explicit and does not authorize protected data, quarantined runtime edits, migration or production execution.

Then qualify independent history/ingress/admission, obtain separate C restore/data-handling approval, complete actual backup/zero-loss secure rollback, and clear D migration/operational gates plus applicable TV rights/accessibility. Separate E production authorization may be requested only after mandatory gates pass. No production deployment authorization is requested now.
