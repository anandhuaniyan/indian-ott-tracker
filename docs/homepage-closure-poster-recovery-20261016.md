# Homepage incident closure and primary-poster recovery plan — 16 October 2026

## Status and authorization boundary

**Homepage ranking/presentation incident: CLOSED — resolved in the observed production release, within the verification limits below. Poster storage incident: OPEN — investigation and planning complete; no restoration authorized or performed.**

The user authorized this follow-up solely to close the homepage deployment incident and investigate public primary posters read-only. No image bodies were downloaded, no production files restored or overwritten, no database writes/migrations performed, and no containers built, deployed, restarted or replaced. No configuration, image, volume or network was changed. Private user uploads were neither inventoried nor recovered in this task. Local reports/manifests are the only writes.

## Homepage closure and observed release baseline

The preceding [reconciliation](homepage-reconciliation-20261016.md) established that current production already contains the ranking, metadata presentation, anchor-card and carousel corrections. Its evidence includes all 17 homepage API selections, ranking parity with the shared View More query inside a PostgreSQL READ ONLY transaction, NULL popularity last, zero default Popular metadata mismatches against PostgreSQL, real anchors, loaded sample posters, responsive measurements at 320/375/768/1024/1440, keyboard scroll response, and no returned homepage console warnings/errors.

Limits remain: not all language controls were individually clicked; no exhaustive touch-device qualification; no detail-page navigation or live discover pagination probe because those GET paths may write pagination snapshots; no new complete application test run or post-deployment monitoring. Existing local files can render; closure does **not** claim that missing poster bytes are restored. The historical 35 backend/49 frontend results belong to candidate qualification, not a new certification of the broader current release.

The current observed image baseline, freshly rechecked unchanged in this task:

- API: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- Frontend: `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`
- Worker: `sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0`
- Beat: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`

Project `indian-ott-tracker`, network `indian_ott_network`, database `ott_tracker`, schema `c13a2026dream`. Git provenance is **unknown**: no image revision labels/history establish a clean commit. Workspace HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1` is not a sufficient identity for the dirty source snapshot present in production. The baseline is observed, not exhaustive release certification.

**All previous homepage candidates are OBSOLETE**, including the original `homepage-20261015-225200ed6774` pair (`a0934b…`/`60be99…`), any intervening packaging candidates, and corrected `homepage-20261015-225200ed6774-links2` pair:

- `sha256:58c8bd4a127b597b8ad5b44dab5d9b2512d4fd72438af3d12696efe4f1e18ec8`
- `sha256:bc783fa89d7d7764ab25da1abe1b6cb5871e7b4cf0df2321b2e69c7e15b5ee07`

Do not deploy or roll back to those candidates, or resume their obsolete production overlays. Their image objects/evidence remain untouched. Historical investigation/deployment documents now carry closure/obsolete notices, preserving the original attempt records. Reader's Corner, Instagram, Games, Dream Cast, OTT reconciliation and current nginx routing/headers/credential-safe logging remain in the running release; no application changes were made.

Machine-readable baseline: `ops/poster-recovery-plan-20261016/observed-release-baseline.json`.

## Fresh primary-poster manifest

Snapshot: **2026-10-16 09:18:38 UTC / 17:18:38 Singapore**. Database work used a repeatable-read, explicitly READ ONLY transaction with a statement timeout, then rollback. Filesystem checks are observations during that snapshot collection; normal background services were not paused.

The earlier 9,647 count is historical. This snapshot found **9,490 missing primary poster references**, all with distinct destination paths and movie IDs, plus 228 existing local primary posters. The total local-primary population is now 9,718 versus the prior 9,825. It is unsafe to call the difference “157 recovered posters”: background activity can restore files **or change which paths are primary**, and the prior reconciliation did not retain a complete missing-primary ID manifest. This task made neither type of change.

Deliverables:

- [CSV manifest](../ops/poster-recovery-plan-20261016/missing-primary-posters.csv): IDs, titles, TMDB IDs, missing paths, classification, exact/alternative URLs and local-copy paths.
- [JSONL manifest](../ops/poster-recovery-plan-20261016/missing-primary-posters.jsonl): the same plus artwork-row provenance, source metadata, hashes, local validation, HEAD evidence, snapshot time and plan-only authorization status.
- [Summary and manual cases](../ops/poster-recovery-plan-20261016/summary.json).

JSONL SHA-256: `281c4540ef3570fcc840cac459bfb87e12c0d494284d7e749dd1f7d040a2a0f8`.

All 9,490 destinations were lexically/canonically within the public poster root, absent rather than unreadable files, and not symlink destinations. All 228 existing primary posters were readable by the inspecting API process. Path safety must still be repeated immediately before any future write, including checking every parent component without following symlinks.

### Recovery categories

The following categories are mutually exclusive and total 9,490:

- **76 local verified survivors:** matching exact relative paths in established public storage; hashes stable during inspection, valid images, complete Pillow decode passed. All also have exact-path TMDB source URLs.
- **24 exact-source HEAD 200:** no matching local survivor, but recorded exact-path TMDB source returned 200 with image/jpeg and Content-Length. No body downloaded or image decoded remotely.
- **9,374 exact-source recorded, unprobed:** exact-path TMDB URL is recorded, but current remote availability is unknown.
- **2 uncertain, alternatives only:** movies 6638 (“Moda Kavida Vaatavarana”) and 11140 (“Brij Mohan Amar Rahe”) have other recorded same-movie poster URLs, both sampled HEAD 200, but no original URL bound to the missing primary path. Those alternatives require a reviewed identity decision; do not silently substitute them.
- **14 without a recorded poster source URL:** no exact or alternative URL or scoped surviving file was found. These are manual-investigation cases, not proof that recovery is globally impossible.

Thus **9,474** missing primary posters have exact-path recovery-source URLs, all on `https://image.tmdb.org/t/p/original/`; **9,476** have some recorded poster URL. **16 require manual source/identity investigation now.** Further source failures may increase that number. No other provider appears among the exact-path URLs in this snapshot.

There are zero duplicate primary destination paths, zero duplicate exact source URLs, and zero duplicate hashes among the 76 validated survivors. Content duplicates among unprobed remote URLs cannot be ruled out without downloading. The 75 additional basename matches were **backdrops with the same movie filename**, not duplicate posters; they are rejected for restoration.

No remote source was demonstrated unavailable by HTTP in the sample: all 24 exact sources, two alternatives, and the separate pilot source returned 200. HEAD availability is not a guarantee of full download/decode success, historical byte identity, authorization for reuse, or the health of the other 9,450 exact URLs not probed remotely.

## Verified surviving storage and backups

Read-only inspection covered the two established public media volumes, host `media/`, and the preserved public-image conflict directory:

- Canonical `indian-ott-tracker_ott_media_data`: 724 files / 520,002,280 bytes at inspection. No exact missing-primary survivor appeared here in the collected inventory.
- Alternate `project_ott_media_data`: 504 files / 196,680,791 bytes; **75** exact-path missing-primary poster copies.
- Host checkout `media/`: 118 files / 64,503,411 bytes; **one** exact-path missing-primary poster copy, movie 48182.
- Preserved conflict files: two profile images, 76,292 bytes total; neither is a missing primary poster.

The 76 poster survivors total **39,868,107 bytes**. Each was hashed and decoded in place, with no copying. Exact filenames/relative paths, database association and dimensions support recovery candidacy; absent historical canonical hashes, do not claim their bytes are proven identical to the deleted canonical versions.

The scoped backup inventory contains 63 files, primarily PostgreSQL dumps, a PostgreSQL physical archive, release metadata and the two profile binaries. The existing physical archive was scanned read-only: 2,044 entries, zero image file entries, zero extractions. No complete public-media backup was identified in these locations. Database metadata backups are not poster-byte backups. No new database restore/backup container was created. Off-host services, other drives and deleted-disk forensics were not exhaustively searched.

Evidence: `storage-inventory.json`, `survivor-validation.json`, `backup-archive-check.json`. Private uploads and unrelated application storage were excluded.

## HTTP 403 investigation: access failure versus absence

Only HEAD requests were sent; no media response bodies were read or saved. The earlier pilot's forbidden URL was its **public missing destination**, not its TMDB source.

Fresh paired observations:

- Missing logo `/media/logos/movie-29556-763974.png`: host urllib 403; public curl 404; direct API 404; internal nginx 404.
- Missing poster `/media/posters/tmdb/movie-87.jpg`: host urllib 403; public curl 404; direct API 404; internal nginx 404.
- Existing poster `/media/posters/tmdb/movie-28117.jpg`: host urllib 403; public curl 200 image/jpeg; direct API 200; internal nginx 200.

Urllib responses carry `Server: cloudflare`, text/plain, Content-Length 17 and CF-Ray identifiers. Curl follows the origin's expected existence-dependent behavior. No proxy environment variable names were present in this diagnostic process. Different clients also traversed different Cloudflare points of presence, so **user-agent alone is not established as the cause**. A client/network/edge-policy dependent rejection is demonstrated; the exact Cloudflare rule cannot be determined without appropriate edge security-event evidence.

The absent files genuinely do not exist on disk. No permission failure was reproduced at API/nginx for the existing control. A public 403 therefore must not be used as an existence test or be interpreted as a failed TMDB source. Keep edge controls unchanged. For a future approved pilot, use independent filesystem checks and both origin/public verification; an unexpected 403 remains a separate access failure and must stop the pilot rather than trigger control bypass or repeated client changes.

Evidence: `http-headers.json` (including CF-Ray values, sanitized selected headers and method), plus `pilot-header-observations.json`.

## Storage estimate and bounded batches

A deterministic 24-source sample spanning the sorted exact-source population returned Content-Length values from 42,779 to 2,145,951 bytes; median 273,376.5 and mean **504,540.83 bytes**. Applying that mean to 9,490 destinations gives **4,788,092,508 bytes (~4.79 GB / 4.46 GiB)**. This is a small, non-random planning estimate, not a statistical bound or measured total. It assumes the 16 unresolved cases have broadly similar sizes if eventually recovered. The verified local-copy subtotal is measured separately above.

Allow roughly **12 GB** for estimated new poster bytes, a second working/staging copy and 20% margin, **plus preservation backups of current sources, logs, filesystem overhead and a free-space floor**. The current observed public sources total about 0.78 GB and continue changing. Bounded staging can reduce transient space; do not stage the whole library automatically.

Docker's media filesystem reported 934,792,667,136 bytes free, but that is virtual filesystem space, not guaranteed physical backing capacity. Host free space was approximately 317 GB during manifest generation and was changing. Both must be checked again before a pilot and every batch. No disk resize or allocation was performed.

Recommended future caps: one-file pilot; then 10 files, then at most 25 files per reviewed batch; maximum 20 MiB per image and 20 million pixels; maximum 512 MiB staging per batch, one transfer at a time initially. A 25-file worst-case batch fits 500 MiB under that per-file cap. A full 9,490-file run at the cap could require **199,019,724,800 bytes (~199 GB)** just for destinations, far above the estimate; this is why approvals must bind byte budgets, not only file counts. Maintain at least 20 GiB free on both backing host and media filesystem **after** accounting for the next batch and approved backup/staging reservations. Stop and recalculate if actual sizes outpace the estimate.

## Recommended one-file pilot — proposal only

Prefer the verified existing local survivor over a first remote download:

- Movie **21450**, “Chuck”; TMDB 373546; artwork row 391131.
- Source volume: `project_ott_media_data`, existing `posters/tmdb/movie-21450.jpg`.
- Destination: canonical volume `indian-ott-tracker_ott_media_data`, `/app/media/posters/tmdb/movie-21450.jpg`.
- JPEG, **1800×2700**, **882,123 bytes**; image verification and full decode passed.
- SHA-256: `dfce1b65f47b3a2873e67b3f6b5548ac410e5b25e219b1ae614220bff834f661`.
- Recorded original: `https://image.tmdb.org/t/p/original/xRowWuf8Q5bazuPRIqYLaKRxxs.jpg`; HEAD 200 image/jpeg, 882,123 bytes. Header length equality does not establish remote hash equality.
- Public destination HEAD 404; final filesystem and read-only database checks confirm the same path and an absent destination.

After separate approval, revalidate runtime/volume/row identity and source hash, preserve source/current-state manifests, stage and validate only this file, then publish atomically without overwriting. Require source/destination hashes, ownership/readability, direct origin/public 200 and browser image rendering to pass. Preserve a receipt and stop on any mismatch. This proposal does not resume the earlier logo pilot and is not permission to restore either file now.

## Resumable restoration design — not implemented or executed

1. Bind a new approval to manifest hash, exact movie IDs/paths, byte/count limits, source type, destination volume, service baseline and verification method. Refresh each planned row in a READ ONLY transaction; skip paths whose primary mapping changed. Never update movie/artwork rows, metadata, ratings, availability or user/admin data.
2. Preserve current canonical and alternate public-media state under a separately approved backup procedure. Keep sources intact; never remount the alternate volume over production or operate on private uploads. Ensure the working process cannot trigger imports, migrations or existing automatic repair tasks.
3. Recover the reviewed local survivors first; then separately approve exact recorded remote URLs. The two alternatives and 14 source-less records remain blocked. Deduplicate by canonical destination and source identity, then content hash after approved staging.
4. For future downloads, allow only approved HTTPS source hosts/paths, no credentials or arbitrary redirect following, bounded response/body/pixel limits, full image decode and a recorded SHA-256. Begin conservatively at one request per second and one transfer at a time; honor Retry-After. These are proposed ceilings, not a claim about provider limits. Stop on 401/403, source changes, bad content, unexpected redirects, disk pressure or runtime drift. Bounded transient retries require an approved retry policy.
5. Do **not** call the existing `ImageFallbackService.recover_movie`, `.scan`, poster downloader, import tasks or admin repair endpoints: current implementations can overwrite files and commit database changes. A dedicated reviewed no-overwrite runner is needed after implementation authorization.
6. Resolve the destination under an already verified public poster root using directory descriptors and no-follow checks on every component. Stage under a dedicated approved non-public directory on the same filesystem. Validate and fsync before publication. Publish with a tested atomic no-replace operation, such as an exclusive hard-link publication on the same filesystem; never `os.replace`, truncate, or overwrite. If a destination appears concurrently, hash it read-only: matching bytes become a skip, differing bytes become a blocked conflict. Do not delete or replace either.
7. Maintain an append-only external journal: planned → staged → validated → published → verified, or blocked. Record approval/manifest IDs, exact path, source, size/hash, inode/device, ownership, row fingerprint and timestamps. On resume, recheck both staged bytes and published receipt identities; no reliance on a boolean “complete” flag. No job state is stored in production database tables.
8. Verify filesystem hash/readability and origin/public response plus browser rendering. Existing negative CDN caching is possible (the pilot's 404 included a cache lifetime); stale edge 404 must be investigated separately, not “fixed” through configuration changes, overwrites or restarts. Any purge/cache action would require explicit authorization. Do not retry writes to solve HTTP access failures.
9. After each approved batch, reconcile receipts against fresh references, quantify skips/conflicts/unavailable sources, verify service identities/health, and review disk growth before expanding scope. Never use the original count as a permanently valid work queue.

### Rollback safeguards

No rollback is needed now: zero files were restored. A future approved rollback must affect only newly created files named in that run's receipts, and only while exact volume/root/path, inode/device and SHA-256 still match. Prefer reviewed quarantine over deletion; stop if any file changed or the database mapping moved. Preserve original survivor/staged bytes and receipts. Never roll back database/schema, application images, volumes or unrelated/background-generated media. Rollback itself remains subject to separate approval.

## Final preservation and next authorization

Final inspection confirmed all eight observed containers unchanged in IDs, images, start times, restart counts (all zero), configuration/host hashes, mounts, network attachments and health state. API/frontend/worker/beat/PostgreSQL/Redis were healthy; cloudflared and Discord running without health checks. Database remained readable at c13. This is a point-in-time preservation check, not a freeze on independent background work.

Evidence directory: `ops/poster-recovery-plan-20261016/`; final proof `final-preservation-check.json`. Manifest-generation assertions passed for counts, unique IDs, safe destinations and missing state; 76 existing survivor decodes passed. No app tests/builds or ten-minute deployment monitoring were needed or claimed because this task changes documentation only.

**Stop here. Await authorization before implementing a runner, taking new production backups, downloading images, restoring the pilot, changing access controls, or executing broader recovery.**
