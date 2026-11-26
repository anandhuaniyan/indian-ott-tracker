# Final homepage deployment authorization — STOPPED on production drift

> CLOSED / OBSOLETE — 2026-10-16: reconciliation established that the replacement production release already contains the homepage corrections and newer functionality. The homepage candidates are obsolete. See [incident closure and poster recovery plan](homepage-closure-poster-recovery-20261016.md); do not resume the old deployment plan.

Checked on 16 October 2026, approximately 10:05–10:07 Singapore. No production deployment was attempted.

## Why deployment stopped

The fresh production resource guard first rejected the protected Discord integration because its start time changed: old `2026-10-09T14:26:49.260253882Z`, current `2026-10-15T23:26:08.008042218Z` (16 October, 07:26 Singapore). Container ID, image and configuration hashes were otherwise identical for Discord.

Additional read-only inspection established substantial production drift: **all seven OTTTracker service containers have been replaced since the approved baseline**, and API, frontend, worker and beat images changed. API/frontend/PostgreSQL/Redis/worker/beat started around 07:36 Singapore on 16 October; cloudflared started at 09:32:58 Singapore. This is a different running production release, not just a stale Discord timestamp.

No guard was relaxed, no old baseline was overwritten, and no old candidate was substituted. Deploying the authorized images directly could overwrite newer production features or fixes. The newer release must be reconciled before a safe deployment or rollback plan can be bound to it.

## Current production identities

- API: container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`, image `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`.
- Frontend: container `b0ff19bbb84bb662633bc201bb4b5e6d92eb28ad973c0d7113b8467befd471a4`, image `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`.
- PostgreSQL: container `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; same PostgreSQL image as before.
- Redis: container `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; same Redis image as before.
- Worker: container `f04df14d3a003120ff3ddd4ebbf37babe146f318a9037c3fbb5531670aeca47c`, image `sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0`.
- Beat: container `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`, image `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`.
- Cloudflared: container `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; same tunnel image as before.

All seven belong to Compose project `indian-ott-tracker`. API/frontend/PostgreSQL/Redis/worker/beat report healthy; cloudflared is running without a configured health check. Current Docker restart counters are zero; changed container/start identities still establish replacements. This attempt did not perform them.

## Corrected candidate verification retained

Only the final corrected existing candidate images were selected and qualified:

- API `sha256:58c8bd4a127b597b8ad5b44dab5d9b2512d4fd72438af3d12696efe4f1e18ec8`.
- Frontend `sha256:bc783fa89d7d7764ab25da1abe1b6cb5871e7b4cf0df2321b2e69c7e15b5ee07`.

Earlier candidates are explicitly rejected by the release controller's exact-image allowlist. No candidate image was rebuilt. Offline qualification passed for the exact corrected image files and actual Compose environment equivalence: 340 preserved API files, 257 preserved original frontend assets, unchanged launcher/nginx, all 79 API and six frontend environment values equal to the recorded baseline. The changed serialized Compose configuration hash also reinforces the need for fresh reconciliation rather than blindly applying an old release plan.

All **35 backend** tests and **49 frontend** tests passed again. The actual emitted Card regression test passed, confirming a router anchor, full date and real IMDb value. The read-only candidate data check completed for **17 language selections**, verified Popular/View More consistency and all eight NULL-popularity records last. Schema remains `c13a2026dream`; snapshot counts were 48,487 movies, 86,516 source ratings and 37,188 OTT rows. Twelve protected data tables were fingerprinted.

These isolated/read-only checks had been dispatched alongside the initial preflight and completed without production mutation. They do not override the failed production-state gate. Fresh browser qualification and live post-deployment verification were not performed after the stop. The previously documented corrected local browser checks remain prior evidence, not a new live-production certification.

## Outcome

**STOPPED.** No deployed revision or deployed image IDs belong to this attempt. The workspace Git base remains `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`; it is not proof of the newer running image sources. The homepage candidate's source/content identity remains `homepage-20261015-225200ed6774-links2`.

No database writes, migrations, production service restarts or configuration changes were performed by this attempt. No rollback ran, because this attempt changed nothing. The older retained rollback images cannot be treated as rollback for the newer production release without reconciliation. No ten-minute post-deployment monitoring started and no homepage-resolution claim is made.

Evidence: `ops/homepage-release-20261015/final-20261016/` contains `stopped-state.json`, `preflight-failure.json`, `qualified.json`, `backend-tests.txt`, `frontend-tests.txt`, `read-check-before.json` and `packaged-card-test.txt`.
