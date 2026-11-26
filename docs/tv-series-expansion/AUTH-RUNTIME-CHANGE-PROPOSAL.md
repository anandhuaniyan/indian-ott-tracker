# Quarantined authentication runtime change proposal

24 October 2026. **PROPOSED ONLY — NOT APPLIED. Quarantined runtime approval REQUIRED.**

## Exact proposed change R1

- **File:** `app/core/recovery_admission.py` only.
- **Baseline SHA256:** `533537e411ce2cb3c228e0c0d37914a33de1c78a1eb0330c64ba417afa07cac7`.
- **Exact patch:** `ops/auth-independent-qa-20261024/recovery-transition-validation.PROPOSED.patch`.
- **Patch SHA256:** `52ec369b5b8bae8a0a9154fc3badd4901e7505996ee332a32f3d5c5cb80e0c3d`.
- **Approval owner:** NOT DESIGNATED. Requires the project's separately authorized authentication/security approver; no reviewer or release clearance is invented.

Existing transition flow checks initial admission, prepares a witness transition, executes the mutation, validates its footprint, commits a local checkpoint, publishes and returns the operation result. The current function does not validate the prepared transition's mode/checkpoint/ticket or the published response's exact checkpoint/serial/mode before returning success. The generic witness client verifies protocol/identity, but that alone does not establish transition consistency.

The offline negative control extracts the **actual unchanged transition function** and supplies a structurally incorrect published checkpoint through a provider substitute. The function returns the acknowledgement. This confirms a response-validation gap at contract level; it is not evidence of a malicious real provider or a live network exploit.

The exact patch adds `_require_transition_response` and two calls. Prepared response must preserve protocol/identity/checkpoint, increment serial exactly once, enter PENDING and provide a32-character lowercase-hex ticket matching the current UUID ticket format. Published response must preserve protocol/identity, increment serial again, enter READY, contain the exact new checkpoint and omit its consumed ticket. Any mismatch raises503; the operation does not begin on invalid preparation and no successful result returns on invalid publication.

Expected behavior: valid current-protocol responses retain the existing path; malformed/inconsistent responses fail closed. No new service endpoint, credential, automatic trust bootstrap, durable receipt format, signing algorithm or provider claim is invented. The patch does **not** make local publication independently durable or solve all-reference rollback/older-image bypass.

## Regression risk and rollback implications

Stricter validation may expose provider schema drift or different ticket formats; rollout requires contract acceptance from the real authority. Publication may already have committed before a response mismatch/timeout. The caller must treat503 as unknown outcome, retain security history and reconcile; never automatically undo a revocation or repeat a destructive write. This patch does not add a retry, clear quarantine, change rate limits or extend deadlines. Performance impact of comparisons is small in design but not benchmarked.

Reverting to a client accepting malformed responses reintroduces this gap; both eventual secure forward/rollback images should include the approved validator. No current image was rebuilt with this proposal. Retain ledger/checkpoint/authority state on rollback; an old ungated API is not a safe fallback.

## Tests and approval scope

`prepare_proposal.py` writes only the unapplied copy/patch, never runtime source. `test_proposal.py`:9PASS using isolated AST contracts. Includes valid proposal, pre-operation denial for wrong preparation mode/ticket, publication checkpoint/serial/mode/identity/ticket rejection, and the current-source unsafe negative control. These tests explicitly substitute state/provider behavior; they do not authorize runtime application or qualify durability.

`git apply --check` passed for the exact patch against the current working source. This was a dry check only; no patch or index change was applied.

Requested next authorization is narrowly: apply this exact patch locally after checking the baseline hash, add the relevant regression tests to the controlled security suite, build new isolated forward/rollback review images and run real-service/provider fault tests. No production changes, credentials, historical migrations, hold removal or blanket edits to other security files are included.

## Other held components — no speculative patch

`recovery_state.py`, `durable_sessions.py`, `revocation_fence.py`, `session_policy.py`, `user_auth.py`, `session_auth.py`, `recovery_middleware.py`, auth/admin/multiplayer handlers and existing journals remain unchanged. No demonstrated need justifies editing all these files to apply R1. Broader acknowledgement durability may later require a client integration in recovery_admission, but an exact safe implementation requires the independently approved provider's receipt/history contract first. That is **BLOCKED**, not a fabricated second complete patch.

External deployment/ingress policy-floor enforcement cannot be repaired inside an API file. Signing authority, retained history, authenticated transport, least-privilege identities and platform access controls require separate infrastructure evidence/authorization. No local source patch can detect rollback of every trusted input without a surviving external reference.
