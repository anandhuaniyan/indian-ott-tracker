# Approved authentication recovery patch validation

25 October 2026, Asia/Singapore. **Exact approved local patch APPLIED; isolated validation PASS within the stated local trust boundary. Production deployment remains NO-GO. No security hold was removed.**

## Authorization and exact application

The owner's25October instruction explicitly authorizes the patch identified by SECURITY-HOLD-APPROVAL-REQUEST.md, local testing and review artifacts only. Verification occurred before application:

- Approved patch: `ops/auth-independent-qa-20261024/recovery-transition-validation.PROPOSED.patch`.
- SHA256: `52ec369b5b8bae8a0a9154fc3badd4901e7505996ee332a32f3d5c5cb80e0c3d`.
- Sole runtime target: `app/core/recovery_admission.py`.
- Baseline SHA256: `533537e411ce2cb3c228e0c0d37914a33de1c78a1eb0330c64ba417afa07cac7`.
- Applied SHA256: `5fe457a6657852ed549f6499333b099c4842d8c67f60aa0895bd69f70df8f780`.

File scope, baseline and patch hashes matched; `git apply --check` passed. Only that patch was applied. Applied bytes equal the reviewed proposed file, preserving CRLF and missing EOF newline. Reverse-apply **check only** also passed; no reversal occurred. application-receipt.json binds the exact change. This completes that narrow authorization; it does not clear other runtime/infrastructure/release holds.

The change validates prepare/publish response protocol, identity, serial, mode, checkpoint and ticket before progressing/acknowledging. Invalid preparation prevents the operation; invalid publication prevents returning success. It does not add independent durable receipts, replay protection outside the existing authority, automatic retries, recovery release or a new provider.

## Changed files and preserved work

Of681 existing protected files, **only app/core/recovery_admission.py changed;680remain byte-identical**. Existing startup guard/Dockerfile, all49historical migration files/parents, middleware, ledger/fence, account/admin/WS handlers, frontend and unrelated features are unchanged. Git HEAD remains aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1. No staging/reset/stash/destructive Git action occurred.

New artifacts: this report and `ops/auth-approved-patch-20261025/` containing the application receipt/baseline, scoped image contexts, fixtures/controllers, logs, test results and immutable evidence inventory. Two copied witness mocks were updated to provide valid prepare responses, so their unchanged undeclared-write/checkpoint-race assertions still reach the intended checks. Existing test sources were not edited and assertions were not removed. QA fault injection is in the separate witness fixture only; no additional serving API runtime file was modified.

Phase9/9.5 frozen packages and the prior independent-QA review archive are unchanged. The original proposal/approval record remains intact as historical evidence; this dated report records its application. No Journey, Chess recovery, TV UI/activation, live ingestion, media, production credential or production configuration change occurred.

## Isolated infrastructure

Unique labelled disposable PostgreSQL16, Redis7, a separate witness/fence store and two API instances ran on a dedicated **internal Docker network with no published ports**. Only dedicated synthetic users/game/auth records and random QA credentials were used. APIs had read-only roots/script mounts and temporary media paths; PostgreSQL/fence/witness/backups used task-owned volumes. No production mounts, database, credentials, network, notifications or services were connected. No worker/live ingestion was started.

The explicit QA-only migration job reached s01 through c14/c15 before default API startup. Both review images use the existing read-only startup guard, not automatic migration. Pre-trust fixture seeding and controlled simulated account/expiry/interruption mutations are separate controller actions, not authentication bypasses inside serving APIs.

Host audit hashes were appended/fsynced outside API/database mounts and survived API replacement. This remains **same-host storage with post-response audit writes**, not independently protected or acknowledgement-time durable security history. The witness/controller reference is an emulator with retained-reference assumptions. No off-host durability or whole-host recovery is claimed.

## Review images and actual byte verification

- Forward: **`sha256:80d9b79d987c0b1a67037a034b825ef71a54e043fdae4ffa8505b38659d685fd`**, based on prior launch-review image a4be….
- Security-fixed rollback review: **`sha256:449c47b4d153ad181a7d6c547d5ac1e2a695683d1721a3aa4710331fcb8bcb2c`**, based on previous full integration image572c… with the same approved validator and existing qualified launcher retained.

Both images were built from pinned local bases with pull=false/network=none, copying only the approved runtime and already-qualified startup guard; no frontend/dependency rebuild. Network-isolated byte checks inside **both** images match the applied runtime SHA and current unchanged startup-guard SHA. The pair has equivalent security/source behavior at this scope; this is not evidence of rollback to a different approved production feature set. No registry retention, signature attestation, external old-image enforcement or production rollback approval is inferred.

## Exact test results

- **9offline approved-patch contract tests PASS.** Uses the applied function with explicit state/provider substitutes and retained pre-patch source as negative control. Before-patch inconsistent publication can acknowledge; the approved validator rejects the tested malformed responses. This is not independent-provider qualification.
- **31security component contracts PASS per image:62total executions.** Same-host witness and explicit provider/middleware substitutes remain labelled. The output's legacy direction label previous_gated_rollback refers to the new patched449c… image, not the unpatched parent.
- **Real PostgreSQL/Redis/two-API integration:84phase receipts and148recorded boolean checks; zero false checks; full run completed.** Eight HTTP prepare/publish fault cases below are part of this run, not additional independent suite counts. Controller and API resource observations show no recorded OOM or unexpected API restarts in those receipts. No performance/capacity claim is made.

### Prepare/publish failures — actual HTTP and database outcomes

All **8/8 injected failure cases returned HTTP503; none returned2xx**:

- Prepare mode, serial, ticket and injected upstream503: **4cases**, no session revocation committed. Invalid preparations did not execute logout. Witness PENDING cases were explicitly quarantined/reconciled by the QA controller; the unacknowledged logout was not falsely called successful.
- Publish mode, serial, checkpoint and injected upstream503-after-commit: **4cases**, revocation had committed before the failure. The API still returned503. Cross-instance reconciliation rejected the revoked cookie with401 and did not reverse the security change.

This distinguishes “failed response” from “no write happened.” A503 after publication is an unknown-outcome client operation, not permission to undo a revocation. Faults were injected in the QA authority response only; actual API validators/handlers remained active. These eight real HTTP fault cases ran on the forward image; rollback-image component contracts and byte-equivalent validator verification provide their separate scopes.

### Sessions, recovery and compatibility

**PASS, conditional real handlers:** actual login/logout and admin lifecycle; password/reset/current-vs-superseded credential checks; single-use recovery token rejection; registration/verification/forgot-password HTTP behavior; ordinary-user admin denial and own-identity protection; movie reads200 and disabled private-TV route404. Email delivery and complete private-TV workflow acceptance were not claimed.

**PASS, cross-instance:** API A logout closed an existing authenticated socket on API B with1008 in2.004seconds; revoked replay/reconnect were denied. API replacement preserved denial and another valid session. Both instances used the same current PostgreSQL/fence/witness state; no Redis affirmative-session fallback was introduced.

**PASS, conditional recovery:** Redis pause retained revoked-cookie401 and valid PostgreSQL-backed-cookie200. PostgreSQL pause returned503 for both current/revoked sessions. Witness restart denied both APIs until explicit retained-reference reattachment. Stale synthetic database restore denied authentication and stale release; current database/fence restoration and verified reconciliation restored admission without reviving the revoked session. Interrupted committed/unpublished controller write stayed closed and required explicit quarantine/reconciliation. Patched rollback followed by patched forward retained revocation and valid-session behavior.

Prior isolated expiry evidence is retained; expiry reads were not changed by this patch. No256/64load, frontend/mobile rebuild, broad TV phase, personal production-backup restoration or unneeded historical repair rerun was performed. Fresh migration replay here was necessary fixture setup, not permission to replay historical e95/f1 on production c13.

## Extended controller precondition investigation

The previous extended sequence had two controller assumptions, not a demonstrated need for unrelated application edits:

1. A failed PostgreSQL read does not guarantee the witness latched QUARANTINED. The new run records **READY with exact matching current state** after recovery. The controller observes mode/state; it does not blindly issue a release operation that requires QUARANTINED. It never admits a mismatched state.
2. An interrupted committed/unpublished transition remains **PENDING**. Recovery release requires explicit control transition to QUARANTINED, then verified restoration/reconciliation. The new sequence includes that step, refuses stale release and completes successfully.

No middleware, timeout, rate limit or migration was altered to satisfy these conditions. Prior stopped-run evidence remains untouched. This investigation does not resolve the separately documented historical unexplained HTTP reset.

## Production observation and drift

**No production mutation/restart/deployment/database query was executed by this task.** Final read-only container inspection found the same seven container IDs, image IDs, mounts, Compose references and restart counters as the prior observation, but **all seven start timestamps differ**. Starts cluster around **02:21:57–02:22:01SGT on25October**, before this task's first saved baseline at **07:09:46SGT**. production-drift.json retains exact timestamps/comparison.

Cause/initiator is **UNQUALIFIED**. Do not call it a frontend rollback/deployment, host reboot or action by a person/process without evidence. Baseline equality is not claimed. Operator explanation/acknowledgement and a refreshed approved release baseline are an additional pre-production gate. No service was interrupted or repaired in response. Prior c13/88-table schema observation is retained; no new live schema/record state is asserted.

## Cleanup and remaining blockers

Task-owned container, volume and network inventories are empty. Only owned disposable resources were removed; evidence and images remain local. Final verification binds source/image/package hashes and records production start drift rather than suppressing it.

**Approved local patch validation: PASS. Production: NO-GO.** Separate requirements remain:

1. Independently protected current security authority/history and verifiable durability through every acknowledged revocation/account/key transition; no demonstrated no-loss whole-host/all-reference recovery.
2. Non-bypassable external image/ingress policy floor; older ungated images remain unsuitable for rollback. Local equivalent patched images do not fix privileged/direct launch bypass.
3. Current protected full production backup, approved personal-data handling, complete restore/WAL/security-history qualification. Synthetic restoration is not substituted.
4. Held c14/c15 prerequisites, actual production-configured scope/roles/secure rollback retention and current observed start-drift reconciliation.
5. Remaining release/operator/SGT-window/hold acknowledgements, monitoring, historical reset/capacity and applicable TV rights/permitted-data/accessibility/publication/public-edge gates.

No further approval is requested for the patch already applied. The next safe action is independent review of this validation plus provision/authorization of the real QA authority/history/deployment controls and protected-backup evidence. Any broader runtime edit requires its own scope approval. No production execution authorization is requested or inferred.
