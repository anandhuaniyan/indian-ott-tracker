# Fresh worker readiness after fixture requalification — October 19, 2026

**GO for a separately authorized fresh worker-only attempt, subject to all live gates being repeated. No deployment is authorized by this report.** The proposed window is not scheduled. Both production holds remain unreleased.

## Fresh timestamps and production state

Live clock checked at October 19 **22:49:40 SGT**, cross-checked again **22:53:52 SGT**. Initial production inspection began around **22:50:46**; live Celery inventory was captured **22:52:32.857**; all five HTTP probes passed **22:52:34–22:52:38**; final unchanged runtime snapshot and summary completed **22:52:38.592**. This is readiness evidence, not ten-minute post-deployment monitoring.

Compose project: `indian-ott-tracker`. All eight container identities and full configuration/HostConfig/mount/network fingerprints match the reconciled baseline before and after assessment. All are running with zero restarts; six health-checked services are healthy, while tunnel and Discord have no Docker healthcheck. Nginx is inside the preserved frontend image. No replacement occurred.

- **/indian_ott_api**: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`; fingerprint `f192fd1967962ff265b4e3e7f052288e617cd8704e4979dcc94ae7c48e7d5da2`.
- **/indian-ott-tracker-frontend-1**: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`; fingerprint `3a4e32674681e9b4c1010d6d8ace7ad7e0da06269242e0dafb6a26a8cc02d963`.
- **/indian-ott-tracker-worker-1**: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`; fingerprint `3564871f0e108edb6da4cfe027107b7bd1dad40ffb16bd2e29898085fd1d018b`.
- **/indian-ott-tracker-beat-1**: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; container `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`; fingerprint `8516f489d3956bc67589f20ac554125cf0f8b52c233e2f688f06cdf7cf4d4a8b`.
- **/indian_ott_postgres**: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; container `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; fingerprint `74041ac1ec42c4d14505b8ff52d3a0f9fbb60b96b7ff14d36ed150e61ef2dc2e`.
- **/indian_ott_redis**: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; container `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; fingerprint `b77bf4ff56f4d6331ba014055b9a9f4f85077689e0edf763463d9f83aad4487d`.
- **/indian_ott_cloudflared**: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; container `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; fingerprint `63e148d71e20596f9558733147bc38847f5b5f69c90f652c0181448387fc2fac`.
- **/discord-bot**: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`; fingerprint `ce1a462d45c9cc49a62e51fc65db4c06f81ee592e120b2d0ac7691868bf1387e`.

Candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Production worker and rollback: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`. Both exact images exist. Candidate base layers and image runtime configuration remain preserved; the full file delta equals the approved safeguards-only delta, with no removed files or migration changes. Image file comparison used disposable, read-only, network-disabled inspection containers; no production container was changed.

## Qualification and unchanged source

The exact wrapper host command remains `python -B ops/worker-release-20261019-2245/host_qualify.py`. Its stages include **all 305 original checker tests plus all 35 supplemental admission/deadline tests**. The recent final qualification ran twice: **340 host tests, 387 immutable-image worker regressions and 8 isolated PostgreSQL checks per run**, all passing with zero failures/setup errors; the second run reversed multi-file import order. The separate fresh-directory fixture copy test passed. Full results remain in `docs/admission-fixture-requalification-20261019.md` and its evidence directory; these just-completed results were verified rather than needlessly rerun.

All **23 recorded qualified source/policy/closure hashes** match at both the start and end of this assessment. No qualified wrapper, fixture, authorization or candidate was edited. Recorded hashes:

- `ops\worker-release-20261019-2245\availability_guard.py` — `0163a9fcec1769a206cbe7bf7f987528587b4e964316c9f982b088b0838bf617`.
- `ops\worker-release-20261019-2245\common.py` — `f7fd49332581aa1511ce3cc57bbb782f21a32570a51ec5109db2ba02b3bf3a1f`.
- `ops\worker-release-20261019-2245\configuration.py` — `f3d4d1364d86749f9bd84f417d5b970964bd70a4e642a7642be6a75c339a3ece`.
- `ops\worker-release-20261019-2245\deploy.py` — `10c6a2e0d9b0c2e8e556255c375d4658ef630c34bc0c732e3c988eb56fe817ce`.
- `ops\worker-release-20261019-2245\diagnostics.py` — `26e358d226d67377d3ac72515cc80b6031a95887a47f4271447b412305856758`.
- `ops\worker-release-20261019-2245\entry_guard.py` — `62c7b29045df136aa80ce8ac4a27a2d0593a0a62fe3dce4d667c4f02ca70cad5`.
- `ops\worker-release-20261019-2245\monitor.py` — `f40f8486c5a8e4bccb6c84f8c6757bc7d7e3fad78009562d522710510c9317c9`.
- `ops\worker-release-20261019-2245\pg_qualification.py` — `1e678e2b180054d1a079ed0cfcf6ffdafbea3b26dcf773890f9de84c3f73932b`.
- `ops\worker-release-20261019-2245\preflight.py` — `532595931c9022b7356b5f632b9604bd8122a306aae6531fffdae25b5836f83b`.
- `ops\worker-release-20261019-2245\prepare_operation.py` — `ac537f1d2ac6c6a8fa89573404f9904a6ac10598cfe5ad08abafd849bf5be7fb`.
- `ops\worker-release-20261019-2245\queue_gate.py` — `f7403969b94ef5b7d80fef42aa0f92e28391338a60a43e5aa0cba164c0ce5520`.
- `ops\worker-release-20261019-2245\readiness.py` — `abe157b8b92f549079cc464222a38ec6d992fdc458ff67b640920dc413cc6ab0`.
- `ops\worker-release-20261019-2245\rollback_monitor.py` — `f9d6dfba2df6702259da8807de84eb659080a62a1d784e0462d5f8a8f1b589a1`.
- `ops\worker-release-20261019-2245\run_deploy.py` — `403f9d58cc327df23377df7db538f0b99d246e22145b4e79c1476fceb38b51ef`.
- `ops\worker-release-20261019-2245\run_preflight.py` — `b584462624986f99e0cad2e6c7f5416f42b6b6065f3177b0976eef5e80bd26e9`.
- `ops\worker-release-20261019-2245\schedule_gate.py` — `a9290710e268aa8a9a9ab8acc524949af1b7465c81a87a910280dbfba78ada50`.
- `ops\worker-release-20261019-2245\window.py` — `5e1bc52af12e7781c085412b3b87c50c9e0dbcb4e7e331b4cd8b9391deee9c4d`.
- `ops\worker-release-20261019-2245\operation-closed.json` — `d74b4e31bfc1bbd076edc0fb513206968ee3883796c784098ad8f6eb5faad19b`.
- `ops\worker-release-20261019-2245\authorization.json` — `788de948ad2ed7d129e9a7bfb2f6d4fb97b2e1255615559a2930fcd9302d789b`.
- `ops\worker-release-20261019-2245\test_admission_security.py` — `0b0e9ef58042b0cb354b04268f4cf910478bed0bfa117164118433d4e57c6bc4`.
- `ops\worker-release-20261019-2245\test_approved_deadlines.py` — `cc646b91f3218b12c51a41a1c82db80fcad207d8fedb48483a31319e6c8f633d`.
- `ops\worker-release-20261019-2245\host_qualify.py` — `ab1128324d7ddbc286448e31ec95bd33b1b666016b8cfb03d8a8f88104130dfe`.
- `ops\worker-release-20261019-2245\qualify_images.py` — `22a64dc8f9a9622d7eb41a9081ca7023e3c57affe1177f40a2ec6a0af0a90cef`.

The previously stopped operation remains closed. Calling its read-only lifecycle check rejects it with `STOP closed, completed or consumed operation`; its closure SHA-256 is unchanged. No preparation, preflight or deployment invocation claim was created. This assessment imports only the read-only inspection module into a separate evidence directory; it does not execute any closed deployment entrypoint.

## Celery and isolation

At **22:52:32.857 SGT**, the sole expected worker replied with active **0**, reserved **0**, ETA-scheduled **0**, normal queued **0**, manual queued **0**, unacknowledged **0**, and unacknowledged-index **0**. Active queue: **celery only**. The dedicated `ott.manual-discovery-pilot` queue has no consumer and no pending messages; an empty queue key need not exist in Redis.

Registered task inventory is unchanged: **57 entries**, including 48 business tasks. Normal routing and Beat schedule hash `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf` match the approved reference. Both new paths remain disabled: manual-pilot and dedicated identity-write flags are false, the manual pilot task is not registered in the running old worker, and identity repair is not scheduled. The separate reconciliation feature flag is also false. Existing legacy discovery schedules are not described as disabled by this check.

Recent two-hour logs show normal enrichment, research, data health, notification recovery, image recovery and audit completions, with **zero error signals**. Maximum observed enrichment duration was **16.675 seconds**. No new discovery execution was observed in that interval and none was dispatched by this assessment. Celery inspect uses control/reply traffic, not application-task dispatch.

## Public and independent origin health

- `https://otttracker.in/`: **HTTP 200**, complete application response validated; **0.640000 s**, process exit **0**.
- `https://otttracker.in/api/v1/home?language=ta`: **HTTP 200**, complete application response validated; **3.672000 s**, process exit **0**.
- `http://frontend/`: **HTTP 200**, complete application response validated; **0.004740 s**, process exit **0**.
- `http://frontend/api/v1/home?language=ta`: **HTTP 200**, complete application response validated; **2.990269 s**, process exit **0**.
- `http://127.0.0.1:8000/api/v1/home?language=ta`: **HTTP 200**, complete application response validated; **2.954941 s**, process exit **0**.

All five passed on the first paired round with **zero retries or terminal failures** under `paired-origin-public-complete-v2`. The 20-second subprocess deadline, complete HTTP framing/body/application validation, independently checked origins, sanitized headers/Ray IDs/timing, and conservative failure policy remain unchanged. Evidence is in `availability-readiness.jsonl` and `health-summary.json`; no credentials or response bodies were retained.

Rollback configuration was rendered, not executed: exact rollback digest, current worker environment, command, user, read-only root filesystem, restart policy, named volumes and network identity match. Deploy/rollback overrides change only the worker image/pull policy; every other service renders identically. Full baseline fingerprints additionally cover security-relevant mount/configuration fields.

## Coordination and startup checks

- **Add OTTTracker Games section — HOLD CONFIRMED**, fresh reply turn `01a154a4-63c0-7ca3-bf78-29aa58d72de8`: indefinite hold covers October 19 **23:15** through October 20 **00:45 SGT**. No active, queued or planned production deployment/write/reboot/logon/startup event; pending work preserved; no conflict.
- **Reconcile September 2026 OTT Movies — HOLD CONFIRMED**, fresh reply turn `01a154a4-70b5-7352-a06f-261ef1ea1246`: same full period, indefinite hold active, no production operations/startup events or conflict; pending approvals/evidence preserved.

Other human, Antigravity and remote deployer coverage continues to rely on the recorded direct human coordination agreement. It is not an independent global technical release lock. Both relevant chats are inactive after confirming. The host checkpoint at **22:52:33.894 SGT** found **zero competing Docker mutators**; no contrary production change was observed.

Windows last boot remains October 16 **07:03:57 SGT**. `\Start Docker Websites` remains enabled/Ready, logon-only with 30-second delay, no calendar boundary or timed next run. Last execution remains October 16 **07:26:13**, historical result **2**. Recovery script SHA-256 remains `bf0bb8815da3a2a0398bc5adcd564281363a2f9fdbda4ec30d5f944e443410aa`. Task/actions/configuration were not changed. A future unexpected reboot/logon/startup execution cancels release clearance and requires reconciliation; automatic recovery must stay enabled.

## Proposed future period — explicit approval required

**October 19, 2026, 23:15 SGT to October 20, 2026, 00:45 SGT — 90 minutes.**

- Earliest operation start **23:15**; latest operation start and guarded preflight admission **23:20**. Live-clock admission must precede longer qualification; no recorded timestamp may authorize late admission.
- Main qualification target **23:30**. Allow up to approximately 15 minutes; recent isolated complete qualification stages took around one minute per run, but image/configuration/control/health checks also need time and may fail closed.
- Final complete-response/configuration/schedule checks from approximately **23:30**. Expected **23:31:31** notification work must finish naturally. Target final zero-count inventory from **23:31:40**.
- **All gates completed by 23:32:15**. No replacement before every gate passes.
- **Worker replacement completed by 23:32:30**, not merely started.
- Worker startup health target **23:35**; at least **600 continuous healthy seconds**, normally completing by **23:45**. Allow monitoring through **October 20 00:05**.
- Immediate worker-only rollback for a confirmed critical failure; keep **00:05–00:25** for twenty minutes of contingency.
- Hard end **00:45**, with another twenty minutes of reserve. Neither hold is automatically released at this time.

This is a coordinated release period, not ninety idle minutes. Existing scheduled work continues. Fresh projected dispatches:

- Notification recovery every five minutes near **22:56:31, 23:01:31, 23:06:31, 23:11:31, 23:16:31, 23:21:31, 23:26:31, 23:31:31, 23:36:31**, continuing through the window.
- Enrichment/data health near **23:06:16, 23:21:16, 23:36:16, 23:51:16, October 20 00:06:16, 00:21:16, 00:36:16**.
- Movie-request maintenance/OTT research near **23:06:16, 23:36:16, 00:06:16, 00:36:16**.
- Image recovery/catalogue audit near **23:36:16** and **00:36:16**.
- Catalogue reconciliation next around **October 20 01:36:16**, beyond the proposed window.

First predicted dispatch after the proposed replacement cutoff is **23:36:16.900 SGT**, leaving **226.900 seconds** from 23:32:30. The unchanged requirement is 150 seconds startup plus 60 seconds safety: **210 seconds**, with approximately **16.9 seconds additional margin**. Recompute actual phases at execution; any busy worker, changed schedule, insufficient margin or late deadline means STOP. Three already documented low-frequency phases remain unknown (`ott-intelligence-weekly`, `ott-gold-set-evaluation`, `cleanup`); do not invent execution times or waive the live idle gate.

## Limits and disposition

The initial tool invocation was interrupted after read-only process inspection; no assessment process remained active. A new evidence-only continuation helper initially had an indentation error before any remaining check ran. It was corrected without touching qualified release code, then completed the same assessment with fingerprints revalidated before continuation. Initial output/error evidence is retained. Neither incident is evidence of an unhealthy production service. No authorization was consumed or restarted.

No production SQL queries/writes, migrations, discovery activations/dispatches, consumer/schedule changes, deployments, replacements, restarts, Task Scheduler edits or Cloudflare changes were initiated. Existing scheduled operations may continue their normal database activity; this assessment does not claim whole-database immutability. Database Docker health is healthy; no new catalogue data audit was required or performed.

Point-in-time idle state and service health can change. External Cloudflare/network availability is not guaranteed by a successful current probe. Human coordination outside the two explicit chat replies remains an attestation rather than an enforceable technical lock. No new period is authorized, scheduled or executable from this evidence. Future preparation needs a new policy/operation directory and source manifest while preserving all qualified protections; never reopen the closed 22:45 operation or reuse its authorization.

**Request separate explicit approval of this exact proposed period and a single worker-only attempt before preparing an executable release operation or deploying.** Both holds remain active until explicit human release.

Evidence directory: `ops/worker-readiness-20261019-2250/`.
