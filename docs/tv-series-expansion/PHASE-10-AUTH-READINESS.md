# Phase 10 authentication readiness

24 October 2026, Asia/Singapore. **Production NO-GO. Local review only. All existing holds remain.**

## Required decisions

- **AUTHENTICATION REMEDIATION: BLOCKED** overall; automatic startup migration fixed locally.
- **AUTHENTICATION SECURITY: BLOCKED.** Actual independent provider, acknowledgement durability and trusted positive lifecycle unresolved; known unsafe controls remain FAIL in underlying evidence.
- **MIGRATION COUPLING: BLOCKED.** New API startup is read-only, but held c14→c15→s01 ancestry and runtime gate remain.
- **OLDER-IMAGE ENFORCEMENT: BLOCKED.** Local signed-launch contract passes; direct-launch bypass and protected policy-floor independence remain unresolved.
- **AUTHENTICATION DURABILITY: BLOCKED.** No zero-loss acknowledged-security recovery demonstrated across actual independent failure domains.
- **SECURE ROLLBACK: BLOCKED.** Retained-schema gated replacement passes locally; production rollback pair/history/backup/controls unqualified.
- **CODE-ONLY DEPLOYMENT: NO-GO.**
- **FULL TV SERIES ACTIVATION: NO-GO.**
- **PRODUCTION: UNCHANGED** by this task; initial/closing container/schema/configuration metadata match.

## Exact implementation and review artifacts

Changed existing source: **Dockerfile**, one CMD replacement. New source: **scripts/backend_entrypoint.py** and **tests/test_backend_startup_guard.py**. Six reports created: AUTH-SECURITY-REMEDIATION.md, AUTH-DURABILITY-VALIDATION.md, OLDER-IMAGE-SECURITY-QUALIFICATION.md, C14-C15-S01-MIGRATION-QUALIFICATION.md, SECURE-ROLLBACK-QUALIFICATION.md and this file. New harnesses, copied test fixtures, receipts and minimal patch are confined to `ops/auth-security-remediation-20261024/`; exact hashed inventory accompanies its review archive.

Candidate **`sha256:a4be0df5b279cde11d848de31184624e6ec0122982d16ce8c7d50e5ed26022a7`**, based on frozen backend572c…. Adds launcher/CMD only. No frontend rebuild, new dependency or auth/migration source modification. Root full build/production Compose promotion was not performed; the image is a held scoped review candidate.

Git HEAD aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1.678/679existing protected files unchanged, sole changed file Dockerfile. All49revision hashes, original Phase9/9.5 packages and prior reviewed reports remain unchanged. Existing e95 approved amendment is preserved. No Git reset/stash/stage or unrelated source rewrite.

## Exact new test results

- Launch guard unit suite: **8PASS**, zero skips.
- Real PG migration/startup/replacement scenarios: **11PASS**.
- Real PG/Redis/two-API interruption/outage scenarios: **4PASS**.
- Security contracts: **31PASS candidate +31PASS previous gated rollback prototype**; provider substitutes/emulator scope explicit.
- Signed image-admission prototype: **10checks PASS**; productionControlEnforced=false.
- Current movie endpoint read: **HTTP200 on both real QA instances**; private TV routes404, login503, WebSocket handshake403 under real missing-authority gate. Positive authenticated lifecycle, cross-user private writes and established WS revocation are BLOCKED at real-provider qualification, not new PASS claims.
- Scope verification: sole existing source delta Dockerfile; reviewed/frozen artifacts and49revisions unchanged; seven production fingerprints and inspected schema/configuration equal. Task-owned QA containers removed; zero named volumes created. Synthetic evidence and images retained.

Do not add these heterogeneous scenario/contract counts into a fabricated single regression-suite count. Prior78PG/56movie/261frontend passes and prior conditional lifecycle/Chess evidence are reused; no unrelated frontend or256/64performance run was justified. Prior raw8PASS/5FAIL/2ERROR security selection remains unchanged. Initial copied-fixture/readiness/manifest-key/movie-route harness failures and their corrections remain recorded, not hidden; they do not resolve the historical unexplained HTTP reset.

## Remaining blockers and shortest safe next action

1. Establish an approved independent nonproduction checkpoint/current-reference and encrypted backup/WAL/history target with verifiable separate administrative/storage failure domains, retention/access/rollback controls and scoped capabilities. No credentials or provider endpoint were supplied or invented.
2. Resolve the existing runtime quarantine boundary explicitly before any held transition/checkpoint/client change. Qualify acknowledgement-time durable-history receipts, key/out-of-band writer/rate-history recovery, exact trusted reconciliation, and positive user/admin/TV/WS lifecycle across concurrent instances and both images. Approval cannot waive an unsafe negative control.
3. Qualify external image/ingress/deployment enforcement and protected policy floor so current/older images cannot bypass recovery admission. Current production API is not secure post-cutover rollback.
4. Supply current protected full backup/provenance/encryption/retention and authorized personal-data restoration boundary; rehearse exact-chain migration and no-loss security recovery. Retain full-backup BLOCKED until real evidence exists.
5. Reconcile production-configured immutable source/image/worker/frontend scope and safe rollback retention; approve explicit separate migration launch with no automatic DDL and no graph bypass.
6. Preserve remaining Phase9.5 rights/permitted data/publication, accessibility/Safari/VoiceOver/shared-context fault, public-edge, monitoring, owners/window/hold acknowledgements and separate execution gates. Private TV/admin/ingestion/indexing remain held; no source key is licensing permission.

The local startup fix is ready for independent review. The shortest path is qualifying the real security infrastructure and held protocol work in parallel with protected-backup access—not deploying the OFF candidate or replacing authentication with a mock. No production execution approval is requested while mandatory gates fail. No Journey, Chess recovery, media, live TV ingestion, database migration/reset or release-hold removal occurred.
