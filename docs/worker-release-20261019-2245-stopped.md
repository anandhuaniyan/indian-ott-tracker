# Worker release October 19, 22:45 — STOPPED

This attempt was stopped during local operation preparation at approximately 22:38 SGT, before the approved 22:45 start. No guarded production preflight was admitted, invocation claimed, deployment initiated, or rollback executed. The fresh directory is permanently closed; no automatic retry is authorized.

## Failed local qualification

The fresh operation was copied from the corrected historical wrapper into `ops/worker-release-20261019-2245/`, with the approved new timing policy, initial guarded preflight ordered before longer qualification stages, and an explicit post-Compose replacement-completion deadline. No application code or candidate image was rebuilt or changed.

The host checker command passed all 305 tests with loopback access permitted: 31 Docker/process guards, 8 window, 158 other safety, 32 maintenance, 2 import-isolation, 54 complete-response and 20 diagnostics. An earlier sandboxed invocation failed loopback connection fixtures; the permitted execution passed without test changes.

The additional new-operation admission/deadline suite returned **1 failed, 8 passed, 26 setup errors**. A confirmed local preparation mistake retargeted `test_real_closed_operation_remains_closed` to the fresh open directory. That test requires the historical closed directory and reads its existing closure marker. The fresh directory intentionally had no closure marker during testing. This copied fixture was therefore invalid for the new directory. The setup errors were not diagnosed; they must not be asserted to have the same cause. The tool's large output was truncated and no complete traceback artifact was retained. This evidence limitation remains open.

No safety assertion was removed, and no further test/deployment retry was attempted after this failure. Additional fixture correction and full qualification require separate work/authorization. The copied new wrapper is not qualified for deployment.

## Read-only production checkpoint

At approximately 22:38 SGT, Docker inspection confirmed:

- Worker: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`, running, healthy, zero restarts.
- API: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`, running, healthy, zero restarts.
- Farmstead/Chess frontend: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`, running, healthy, zero restarts.
- Beat: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`, running, healthy, zero restarts.

Candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` was not deployed. Candidate integrity was freshly verified in preceding readiness evidence, not rerun after this stop. The remaining four services, live queues/registrations, disabled flags and all five availability probes were not freshly inspected by this stopped operation. Their prior readiness evidence is not represented as a completed new preflight.

No production database commands, migrations, discovery activations/dispatches, consumer changes, container restarts/replacements, recovery-task changes or Cloudflare changes were issued. No production monitoring period began. Both release holds remain unreleased. Scheduled production activity was not interrupted.

## Next step

Separately authorize local correction and qualification of the fresh-operation fixtures and unresolved setup errors, preserving complete stdout/stderr and using workspace-local temporary directories. Require all tests and lifecycle/deadline protections to pass before requesting another explicitly approved deployment attempt/window. Do not reopen this directory or reuse this attempt.
