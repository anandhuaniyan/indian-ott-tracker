# Read-only coordination and staged work resumption — October 20, 2026

**READY TO RESUME — local development/testing and staged production-release planning. No production hold has been released and no production change is authorized or performed by this assessment.**

Live inspection: **2026-10-20T18:17:13.548010+08:00 to 2026-10-20T18:17:50.387484+08:00**. Both relevant owner chats were read again afterward and remained idle.

## Current production state

- All eight full container fingerprints, IDs, images, start times and restart counts exactly match the completed worker deployment baseline (ops/wa20/runtime-final.json). No container replacement, restart or configuration drift was found.
- Eight containers running; six configured Docker health checks healthy. Cloudflared and Discord are running without configured Docker health checks.
- PostgreSQL16.14, database ott_tracker, system7666817080197972007, schema c13a2026dream; approved authentication file hash remains unchanged. No HBA edit/reload was performed.
- Both new discovery paths remain disabled; manual discovery consumer absent. Read-only registry, queue and process checks passed.
- No active database write/maintenance query, target write-capable relation lock, pilot/provisioning container, matching local provisioning controller or active startup process was observed. The two owner chats were idle. This is a point-in-time check, not a global lock against remote operators.

Full current fingerprints: [eight-container-fingerprints.json](../ops/resume-coordination-20261020T101547Z/eight-container-fingerprints.json).

- indian_ott_api: container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`, image `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`, fingerprint `f192fd1967962ff265b4e3e7f052288e617cd8704e4979dcc94ae7c48e7d5da2`; healthy, restarts 0.
- indian-ott-tracker-frontend-1: container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`, image `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`, fingerprint `3a4e32674681e9b4c1010d6d8ace7ad7e0da06269242e0dafb6a26a8cc02d963`; healthy, restarts 0.
- indian-ott-tracker-worker-1: container `b845fd8a9f41a0614f1d70497293f7dc694b3db998c0a877ef69200745d11be5`, image `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`, fingerprint `68777c2a16ae91d633bc5d6f692b6fd656bbaed4171e728fe389b5c8e623587b`; healthy, restarts 0.
- indian-ott-tracker-beat-1: container `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`, image `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`, fingerprint `8516f489d3956bc67589f20ac554125cf0f8b52c233e2f688f06cdf7cf4d4a8b`; healthy, restarts 0.
- indian_ott_postgres: container `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`, image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`, fingerprint `74041ac1ec42c4d14505b8ff52d3a0f9fbb60b96b7ff14d36ed150e61ef2dc2e`; healthy, restarts 0.
- indian_ott_redis: container `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`, image `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`, fingerprint `b77bf4ff56f4d6331ba014055b9a9f4f85077689e0edf763463d9f83aad4487d`; healthy, restarts 0.
- indian_ott_cloudflared: container `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`, image `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`, fingerprint `63e148d71e20596f9558733147bc38847f5b5f69c90f652c0181448387fc2fac`; running, no configured health check, restarts 0.
- discord-bot: container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`, image `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`, fingerprint `ce1a462d45c9cc49a62e51fc65db4c06f81ee592e120b2d0ac7691868bf1387e`; running, no configured health check, restarts 0.

## Garividi provisioning and pilot status

- **Provisioning is not complete and is not running.** Live catalog: ott_garividi_0ec27293 absent. No restricted secret file or provisioning-attempt marker exists. The two-hour lifetime has not started.
- The Games owner stopped at its first local private-directory ACL check: Windows PowerShell 5 could not load Microsoft.PowerShell.Security for Get-Acl. It did not weaken permissions or reach account creation/grants. See [STOPPED.md](../ops/garividi-expiry-approved-20261020/STOPPED.md).
- The qualified implementation, grants and approved two-hour credential lifetime remain preserved; no new provisioning attempt was started here. Local repair/testing of the ACL checker is distinct from permission to resume production provisioning.
- **Garividi pilot is not active or executed in the observed state:** no matching identity mapping for movie49219 / tt37645628, no matching success audit, no invocation-claim file and no pilot container/controller. No current pilot policy approval or future window is created by this check.
- No fresh backup or final pilot policy was prepared after the provisioning stop. Existing backups are preserved; later pilot work still requires successful provisioning, fresh backup/full restore, evidence, a hash-bound final policy and separate human approval.

## Are the holds still needed?

- Neither hold is currently protecting an observed in-flight provisioning transaction, pilot or deployment. The evidence supports a staged, human-approved return to work rather than treating stopped provisioning as a continuously active operation.
- **Both holds remain active** because the user requires explicit release; unfinished Garividi work and old exceptions do not automatically release them. Enna Vilai and Medical Miracle remain parked, not cancelled.
- Production exclusivity is still needed when any future provisioning, pilot, deployment or OTT correction actually runs. Do not overlap these lanes, transfer old maintenance windows or infer a hold release from an idle chat.
- Enabled Windows task Start Docker Websites is **Ready**, has **no timed next run**, and runs on logon. No matching startup process was found. It remains a potential future service-reconciliation path: avoid reboot/logon/manual invocation during an approved window and coordinate other deployers. The task was not disabled or modified.

## Pending work: local versus production

In this session:

- **Enna Vilai, local12472:** local/read-only evidence refresh, current-preview regeneration and regression tests may resume. Production work remains Netflix India subscription dated October15, subject to fresh preflight/backup/restore/deployed-image replay. The old local proposal was five inserts; these are not certified current production counts.
- **It’s a Medical Miracle, local12285:** local/read-only date-conflict investigation and preview/testing may resume. Production proposal retains ManoramaMAX India facts plus October15/16 conflicting evidence, NEEDS_REVIEW and date NULL; no date is guessed. The old local review proposal was six inserts, also subject to fresh exact replay.
- Three other October imports remain blocked: Devkaali/Jihne by video=true flags, and The Storm by Swedish import policy; Devkaali also has an Amazon rental versus Prime-subscription/date mismatch. No filter override or new import is included.
- September remains **CLOSED_VERIFIED**. Its completed imports, corrections, 93-candidate master, four held cases and three policy exclusions are preserved; do not reapply completed September operations.

Games/frontend and Garividi owners:

- Local Games/frontend development, tests and scoped release preparation may resume without production access. This chat has not been given a new Games code-change list or a new deployment candidate to approve.
- The previously deployed Farmstead/default frontend is already the current verified image; do not redeploy an old candidate or the unrelated dirty working tree. The owner must identify any remaining local diff and validate a fresh candidate before requesting production release.
- The local ACL-checker repair/testing belongs to the Games provisioning owner; it must not weaken ACL checks or directory permissions. Provisioning itself, final pilot preparation and pilot execution remain distinct later steps.

## Safe release sequence proposed for explicit approval

1. **Now: local work only.** Allow local development/testing, read-only evidence refresh and isolated candidate preparation. Keep all production holds intact and all existing approvals/backups/evidence.
2. **First production lane, proposed: September OTT owner only.** After the human explicitly releases that hold for the two named October updates, keep Games/frontend/Garividi production parked. Capture fresh healthy fingerprints and target values, verify manual/shared-record protections, create/fully restore a fresh backup, run regressions and exact deployed-image replays. Apply only the verified two-title scope if all gates pass; stop on drift, unexpected effects or health failure. Do not invent Medical Miracle’s date.
3. **Verify and close that lane.** Record exact row effects, public behavior, evidence preservation and final service health. Notify/coordinate the owners before another production lane opens. No automatic hold release is inferred from completion.
4. **Games/frontend lane next, if requested.** Identify a freshly scoped candidate, perform local/isolated QA and compatibility/rollback review, then obtain explicit Games hold-release and exact deployment approval. No new Games deployment scope is authorized by this report.
5. **Garividi lane separately, when scheduled by the human.** Keep catalogue/frontend production changes parked while the owner resumes approved provisioning after its local checker is fixed and all gates pass. Start the two-hour credential lifetime only under the provisioning procedure, then prepare fresh backup/evidence/final policy. Obtain separate exact-policy pilot approval before its two inserts. Do not execute any provisioning or pilot concurrently with the OTT/frontend lanes.

Alternative ordering is possible if the human chooses it; only one production lane should be admitted at a time. No new maintenance window, automation or job is scheduled here.

## Approval request and unchanged state

**Requested next approval:** release only the September OTT production hold for the two previously approved existing-title updates, subject to all fresh safety gates, while Games/frontend and Garividi remain parked. This request has not been granted by the present read-only instruction.

Current production changes from this assessment: **0**. No hold release, deployment, restart, migration, role/grant change, discovery dispatch/activation, scheduling or pending OTT correction occurred. Both owner chats were read only; no cross-chat command to resume was sent.

Evidence: [coordination-result.json](../ops/resume-coordination-20261020T101547Z/coordination-result.json), [resume-plan.json](../ops/resume-coordination-20261020T101547Z/resume-plan.json), [production-readonly-state.json](../ops/resume-coordination-20261020T101547Z/production-readonly-state.json), local-process-check.json, startup-task.json and discovery-readonly-check.log.
