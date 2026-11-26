# Garividi Lakshmi pilot — STOPPED before production writes

Assessment: October 20, 2026, approximately 10:30–10:33 SGT.

## Approved scope

Movie 49219, Garividi Lakshmi, language te, IMDb tt37645628. Exactly one external_ids insertion and one corresponding operation_states audit insertion, atomic; zero updates or deletes. On any failed safety condition, no production writes.

## Confirmed blocker

The qualified deployed service does not satisfy the newly required zero-write failure behavior. In app/services/manual_discovery_pilot.py, its exception handler rolls back identity changes, then creates a HELD checkpoint and commits that audit separately when no run record exists. A late ownership conflict, target drift or other exception can therefore produce one committed audit insertion instead of zero writes. This is a contract mismatch, not a confirmed movie-identity conflict.

Read-only inspection of the running worker confirmed this exact behavior. Deployed service source SHA-256: 147ea7ec58bf0756d13881de0812b9211d1bb0c4c14b9c068616514727030a57. Evidence: ops/garividi-pilot-20261020/service-check.json. Existing isolated research also demonstrates STOPPED plus onlyAuditHeldRowAdded=true in ops/new-safe-pilot-20261020/offline-results.json; that is prior test evidence, not a new production attempt.

No service method, task, consumer or substitute write procedure was invoked. Fresh checks alone cannot eliminate a conflict occurring after those checks. No unqualified direct SQL alternative was substituted for the requested qualified procedure.

## Hold-owner permissions

Both owners explicitly replied PILOT PERMITTED for this exact two-insert exception and reported no conflicting operations. Games turn 01a15725-341a-7d40-9ca0-30f4575a10e1; September OTT turn 01a15725-3f9b-7d43-abab-fad69e4e6503. Their general indefinite production holds remain active. Permissions retained in ops/garividi-pilot-20261020/hold-permissions.json.

## Fresh production checks completed

All eight container identities/images/configuration fingerprints match the successfully deployed baseline. Worker remains healthy on sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96. Registry and schedule match baseline. Both new discovery paths remain disabled; no manual queue consumer exists. Active, reserved and ETA-scheduled tasks were empty at inspection. Full sanitized runtime/registry/queue evidence is retained in ops/garividi-pilot-20261020/. Existing scheduled production work was not interrupted.

## Production change accounting and verification limits

This attempt: 0 inserts, 0 updates, 0 deletes. No transaction applying the pilot was started, so rollback was not required. No discovery activation, task dispatch, container change, migration, media change or hold release occurred.

Because the qualified-procedure safety gate failed, subsequent identity/ownership refresh, backup creation/restore testing, public functionality checks and post-write replay checks were not completed for this attempt. Earlier research supports the identity but does not replace fresh gates. No claim is made that the full preflight or production pilot passed. No new regression qualification was run; worker image and production application code were unchanged.

## Required next step

Prepare and qualify a narrowly scoped execution procedure whose entire identity-and-success-audit transaction rolls back on every failure, with no separately persisted failure audit. Keep failure evidence in local logs. Prove exact two-insert success, zero-write failure, preservation, concurrency protection and idempotency in isolated PostgreSQL, and verify backup/restore readiness before any future production execution. This report does not authorize a new worker release, alternate write path, discovery activation or retry. Obtain separate authorization after the corrected procedure is reviewable.
