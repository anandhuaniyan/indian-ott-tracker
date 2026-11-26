# Discovery worker production status — read-only check

## Outcome: NOT DEPLOYED

Previous worker remains running: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
Approved candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` is not running.

Clock verification: October 19, 2026, 13:33:39 SGT at opening; production inspection 2026-10-19T13:34:11.788412+08:00. The tool clock does not support the premise that the approved October 20 window has already passed. This disagreement does not alter the live image finding and no deployment authorization was exercised.

Worker container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655` started October 18 at 02:14:47.667 SGT (2026-10-17T18:14:47.667Z), remains healthy, restart count 0. All eight tracked opening/closing identities/images/configuration fingerprints match the reconciled Farmstead baseline. Six healthchecked services healthy; tunnel and Discord running without configured health checks. Five public/internal availability probes passed HTTP 200 with independent origin checks.

## Deployment evidence

The approved-run folder contains authorization, session holds and two clock-gate stop records. No deployment-command, installed marker, candidate monitoring pass or completed deployment report exists there. Previous attempts are historical and do not establish completion of this approved release.

Read-only Docker query retained 232 project container events over the requested two-day interval. Retained worker lifecycle replacements/start/stop/die/restart events: 0. Retained worker events are diagnostic/health-check exec operations; no replacement observed. Docker event storage is bounded, so event absence alone is not definitive history. Stable exact container identity/start time and prior image are the stronger current-state evidence.

## Discovery isolation and tasks

Both OTT_IDENTITY_REPAIR_ENABLED and OTT_MANUAL_DISCOVERY_PILOT_ENABLED are disabled; manual task is not registered, identity task is unscheduled. Live consumers show only normal celery routing, no dedicated manual consumer, and expected 57 registrations. Active, reserved and ETA-scheduled tasks all zero. Redis LLEN was independently verified with actual chr(6)+chr(22) priority separators at priorities 0/3/6/9: normal/manual lists all zero, unacknowledged hash/index zero.

Recent two-hour bounded worker logs show zero captured ERROR/CRITICAL/traceback/unregistered signals and zero new discovery/manual task log signals. This is not proof of lifetime zero invocations. Existing legacy scheduled discovery/enrichment remains enabled and was not changed. No unexpected task was running at the checkpoint.

## Holds

Read the most recent completed replies from both named chats without sending messages. Games/frontend and September OTT reconciliation each still record HOLD CONFIRMED, cover the approved October 20 14:10–15:40 period, and remain indefinite until explicit human release. Both chats idle; no later hold release is recorded. Enna Vilai/Medical Miracle parked and Farmstead/Chess/pending Games preserved. No hold was lifted by this check.

## Restrictions

Strictly read-only production inspection. No deployment, restart, build, migration, SQL write, task dispatch, discovery activation, consumer activation, queue/schedule/Cloudflare configuration change or hold release occurred. Celery inspection control/replies are not application task dispatch. No new tests or candidate monitoring were claimed. Local evidence only. Stop after reporting status.
