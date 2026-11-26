# Approved future worker-only release — October 20, 2026

**APPROVED FUTURE WINDOW — NOT STARTED.** Human approval recorded for October 20, 14:10–15:40 SGT. Clock at receipt: October 19, 12:59:31 SGT. The window has not begun; no deployment or fresh in-window preflight can be performed early. No attempt is consumed by recording approval.

Latest full-operation start 14:15; preflight deadline 14:25; replacement admission 14:27:00–14:27:45. Minimum ten continuous healthy minutes, up to thirty-minute monitoring allowance and twenty minutes rollback contingency. No automatic retry after rollback. Exact approved image IDs are recorded in ops/worker-release-20261020-approved/authorization.json.

Both named session holds cover the period and remain until explicit human release; notices of the now-approved period were sent without asking either session to modify production. Other-owner/no-startup coverage remains recorded direct human attestation. No hold is lifted.

Fresh in-window gates must verify all eight reconciled Farmstead fingerprints, exact candidate/rollback images, supported Docker process and order-independent volume/configuration checks, disabled discovery paths, no manual consumer, existing tasks/routing/schedules, zero active/reserved/ETA/queued/unacknowledged inventory immediately before replacement, independent public/origin health and sufficient schedule/time margin. An unexpected startup event or production drift stops admission and requires reconciliation. Do not disable the recovery task or interrupt tasks. A new local runner must be qualified for this approved period; never rearm a closed attempt or use an expired script window.

If all gates pass, only worker replacement is authorized. No API/frontend/beat/PostgreSQL/Redis/Nginx/tunnel or Windows-task change; no migration, catalogue write, discovery invocation/activation or manual consumer. Critical worker failure triggers worker-only rollback; persistent origin/public failures follow the conservative paired-health policy, isolated external faults get bounded retries with retained sanitized diagnostics.

The operation is not running and no background deployment, timer or wakeup has been scheduled. Resume execution during the approved operation-start range, rechecking the clock first. Existing approval remains sufficient for that exact period unless revoked or a safety condition invalidates it; a missed/expired period requires new approval. No production mutation occurred while recording this authorization.
