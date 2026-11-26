# Independent authentication QA

24 October 2026, Asia/Singapore. **Permitted local QA preparation/execution COMPLETE; independent production security qualification BLOCKED. Production unchanged.** No quarantined runtime change was applied.

## Infrastructure and independence boundary

Evidence: `ops/auth-independent-qa-20261024/`. Unique owner-labelled Docker environments used an **internal network with no published ports**, disposable PostgreSQL16, Redis7, two distinct API containers, a separate witness process, synthetic users/game/authentication records, and dedicated random QA capabilities/credentials. Nothing connected to production data, credentials, notifications or services. No worker or live ingestion was started.

PostgreSQL, fence and witness used separate task-owned volumes. API containers were read-only with temporary media/upload paths; test scripts were bind-mounted read-only. Candidate default startup used the already-qualified read-only schema guard after an explicit one-shot **QA-only** migration through c14→c15→s01. The previous gated image used its own existing default CMD. No application method was patched inside the serving API processes.

The pre-trust fixture controller provisioned synthetic accounts/sessions before enrolling a checkpoint; its direct seed ledger call is fixture setup, not successful login qualification. Subsequent login/logout/password/reset/admin and WebSocket checks used actual application handlers and current recovery middleware. Some disable/delete/version/role/expiry transitions were invoked by a synthetic controller because no new public management endpoint was introduced. Those cases are labelled controller simulations, not implemented public API coverage.

Disk audit records contain redacted event/reference/checkpoint hashes and timestamps and use write+fsync in a host file outside the API/database mounts. The API mount is read-only. The audit file and witness journal survived API replacement. **This proves separation from API-container lifetime only.** The Docker host, storage administrator and recovery domain are shared. The witness freshness anchor/controller reference is not a qualified independently durable authority. Audit records are appended **after** application responses; they do not close the acknowledgement-time loss window or establish tamper-proof storage. Windows/host access controls, remote retention and whole-host loss were not qualified.

## Exact new results

- **Extended run:**51 completed phase receipts,105 recorded boolean checks, zero false recorded checks. The run **did not complete**: its controller stopped at interrupted-write reconciliation. `results.json` preserves full-run=false; do not describe this as a passed full suite.
- **Focused remaining run:**26 phase receipts,44 recorded boolean checks, zero false checks, completed successfully. `focused-results.json` records the corrected explicit PENDING→QUARANTINED reconciliation, expiry and gated rollback/forward sequence. Some fixture setup repeats are necessary and are not counted as new independent coverage.
- **Proposal contracts:**9 offline tests PASS, including the current-function malformed-publish negative control. This is AST/provider-substitute evidence, not live independent-provider or production exploit qualification.

Do not aggregate these heterogeneous/repeated records into a fabricated single end-to-end pass count. Both environments cleaned up successfully. An earlier outage-stopped run remains under first-outage-stop/; the extended interruption stop is also retained separately. No unrelated passing TV development, frontend build, historical replay repair,31-contract suites or256/64capacity qualification was repeated.

## Positive and negative behavior demonstrated

**PASS, conditional real services:** API A logout acknowledged; API B's existing authenticated Chess-protocol socket closed1008 in2.001–2.002seconds across the two extended runs; replay and reconnect rejected. API replacement preserved the denial and a valid user's access. Actual user/admin login/logout, password-reset endpoint, old-cookie/password denial, new-password admission, single-use reset rejection, registration/verification/forgot-password handlers passed against the local witness. Email delivery was not qualified and no external mail service was connected. Two APIs returned their own authenticated identity, rejected admin escalation by an ordinary user and ignored an impersonating user_id query. Anonymous movie reads200 and disabled private-TV watchlist404 were retained. This is not full private-TV ownership/workflow acceptance.

**PASS, conditional controller/service recovery:** password/disable/delete/session-version/role/reset transitions updated the checkpoint; stale PostgreSQL restoration remained quarantined and stale release was refused. Restoring current synthetic state/fence required controlled reconciliation before admission. Expired-session401 and reconnect denial survived previous-gated rollback and forward replacement. Redis pause preserved revoked-cookie401 and valid PostgreSQL-backed cookie200. PostgreSQL pause denied both valid and revoked credential requests with503. Audit hashes survived API replacement. Witness restart denied both APIs until controlled reattachment to the retained reference.

**BLOCKED:** independently trusted provider durability/rollback detection, zero loss of acknowledged security changes, whole-host/all-reference recovery, non-bypassable older-image admission, real protected production-backup restoration and production-qualified rollback. No same-host or fsynced-file result is promoted to those guarantees.

## Stopped-run investigation

The first controller assumed every PostgreSQL read outage necessarily leaves the witness QUARANTINED. After recovery, the subsequent run observed **READY with exact matching current state**; forcing a release call then violates the existing control protocol. The harness now observes state/mode and permits only the existing valid state/reconciliation paths. The first run did not capture the actual post-outage mode, so its precise scheduling is not retrospectively claimed proven. Fail-closed requests during outage were recorded.

The extended run later injected a committed-but-unpublished controller mutation, correctly left PENDING, and correctly denied requests/stale release. The controller omitted the explicit quarantine step before restoring its current synthetic snapshot. The focused fixture included that step and demonstrated controlled recovery. Neither issue required an application edit, timeout extension or bypass. The historical unexplained HTTP reset remains unqualified and was not reclassified by these harness corrections.

## Scope and cleanup

All681 protected source hashes, the prior startup fix, all49historical migrations, Phase9/9.5 frozen packages and prior security review package are unchanged. Git HEAD remains aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1; pre-existing dirty status retained. Fresh read-only container metadata matches the seven prior production fingerprints; no fresh production-record/schema query was needed or claimed. Task-owned container/volume/network inventories are empty. Synthetic audit/evidence remains local; all production holds remain.
