# One-logo recovery pilot — 16 October 2026

**STOPPED at safety check. Zero files restored.** The user required immediate stop if any safety check failed. No retry, alternative client, download, production file write, DB write, migration, container restart, deployment, bulk recovery or private-upload restoration followed the failure.

## Approved scope

- Movie 29556, artwork row 763974, logo only.
- Production Compose project: `indian-ott-tracker`.
- Production volume: `indian-ott-tracker_ott_media_data`, mounted at `/app/media` in API and worker.
- Destination: `/app/media/logos/movie-29556-763974.png`.
- Existing DB local path: `/media/logos/movie-29556-763974.png`.
- Source: `https://image.tmdb.org/t/p/original/jOKz5DgckttT6PZ0zEBXqIuQiCU.png`.

## Checks completed before stop

The pilot helper inspected the seven production containers and matched each existing ID against the prior incident baseline. All project labels matched, containers were running, and all defined health checks were healthy. API/worker canonical media and private-upload mounts, original PostgreSQL volume identity and shared network were checked without changing any of them.

A `SET TRANSACTION READ ONLY` transaction confirmed database `ott_tracker`, revision `c13a2026dream`, and exact equality of the approved artwork row's ID, movie ID, type, source URL and local path. The API process runs as UID 10001. The destination did not exist, its existing parent resolved to `/app/media/logos` on the media filesystem, and available space exceeded 1 GiB. No destination directory was created.

The next pre-write gate requested the public destination with Python urllib, requiring the expected **404** for the absent file. It instead returned **403 Forbidden**. The helper raised an assertion and terminated before reaching its source download code. This is a failed verification gate; it does not establish why the HTTP client was forbidden or that the entire site is inaccessible. Prior curl/browser success does not override the user's stop requirement. No alternate-client retry or security-control change was attempted.

## Command and outcome

```powershell
& 'C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' ops/media-recovery-pilot-20261016/pilot.py stage
```

Outcome: exit 1, `urllib.error.HTTPError: HTTP Error 403: Forbidden`, then failed assertion `e.code == 404`. The attempted URL was the **public destination**, not the original TMDB source.

The staging helper was prepared with fail-closed project/mount/DB/path checks, PNG decode/verification, SHA-256 preservation, exclusive destination creation (`O_EXCL|O_NOFOLLOW`), runtime fingerprint comparisons and public-byte hash verification. Those later gates and the restore subcommand **were not reached or executed**. Creating the local helper/evidence files did not deploy application code.

## Integrity and verification status

- Production files restored: **0**; production file-write attempts: **0**.
- Original source download: **not attempted** in this pilot.
- Source image content/dimensions/SHA-256: **not obtained**; no hash is invented or claimed as historical original bytes.
- Restored logo website rendering: **not verified**, because no restoration occurred.
- Runtime restarts/deployments/DB writes/migrations: **none performed**.
- No post-failure production verification was attempted; this preserves the immediate-stop instruction rather than claiming fresh final service measurements.

Evidence: `ops/media-recovery-pilot-20261016/STOPPED.json` and `pilot.py`, plus the failed tool-call output in the chat. `preflight.json`, `source-original.png`, `restore-receipt.json` and `verification.json` were not produced by the failed run, because each is written only after the failed gate. Completed checks are recorded as observed outcomes, not a claim of a separately retained raw runtime snapshot from this attempt.

## Remaining artwork — provisional manifest and phased plan

A fresh complete per-file manifest is **deferred** because the pilot stopped. The plan below uses the preceding read-only audit and must not be mistaken for a new inventory or execution authorization. No further production queries or source probes were made after the failed safety check.

Historical input: 118,878 local artwork references, 118,705 absent, including 54,934 posters / 44,185 backdrops / 19,586 logos; 99,325 absent references had source URLs and 19,380 did not. These are row/reference counts, not unique file counts. Ongoing background activity makes revalidation necessary. Local candidate sources include the retained 504-file alternate volume, host media and two preserved profile-image conflict binaries. All remain untouched.

### Required detailed manifest

After further authorization, generate append-only `artwork-manifest.jsonl` with one canonical destination entry, grouping duplicate DB references. Record:

- Manifest version, run ID, generation timestamp, read-only DB snapshot timestamp/revision, approved scope and container/volume identity fingerprints.
- Artwork/movie IDs, image type, exact original DB local path, normalized relative destination, grouped reference IDs and path-validation outcome.
- Present/missing state, existing size/SHA-256, expected metadata, local candidate path and SHA-256, source URL and URL identity hash.
- Local-source provenance and classification: absent destination, identical existing content, content/path conflict, unreferenced source, unavailable source or source-less reference.
- Remote probe timestamp/status, final URL/redirect chain, content type/length, ETag/Last-Modified, content validation outcome, staged size/SHA-256 and dimensions. Unknown values remain explicit nulls.
- Phase/batch/approval ID, retry count, next eligible retry time, state, receipt ID, published hash/time and post-copy verification status.

Reject traversal, symlinks, destinations outside the approved media root, private-upload paths, conflicting sources and ambiguous grouped paths. Database remains read-only; job state belongs in separate local evidence files.

### Storage sizing

Remaining-byte requirements are **unknown** until a unique-path manifest, local byte inventory and representative source-size sample are available. The historical original media inventory was approximately **70.98 GB decimal (66.11 GiB)**; this is a planning reference, not the measured remaining download size or a guaranteed upper bound.

Provision separately for preserved current/alternate backups, staged batches, new artwork and rollback evidence. A conservative preliminary allowance of **two historical-library equivalents plus 20% margin is about 170.36 GB decimal (158.66 GiB)**, before additional current/alternate backup bytes, filesystem overhead, logs and free-space reserve. Recalculate from manifest sizes before approving batches. Docker's backing disk capacity and host-volume free space must both pass; the pilot's >1 GiB check alone is insufficient for bulk work. Stage bounded batches rather than the entire remote library. Abort on a defined disk free-space floor; do not expand disks or change storage automatically.

### Phases and approval boundaries

1. **Resolve the failed pilot gate, read-only:** with further authorization, investigate the public 403 observed by the pilot client and establish an approved, reliable verification method without weakening controls. Whether the failure is client-specific is unconfirmed. Repeat all safety checks. No restoration until they pass.
2. **One-logo pilot:** only under renewed confirmation to resume the stopped attempt, stage the known source, require HTTPS/source identity, PNG signature/full decode/dimensions and recorded SHA-256, confirm destination still absent, then publish exclusively to the one approved path. Verify direct public bytes/hash and browser rendering. Preserve staging bytes and receipt. Stop on any mismatch.
3. **Inventory/preservation:** separately authorize a fresh detailed manifest and private backups of current/alternate public media before bulk changes. Compare local candidates against actual references. Do not infer private-upload recovery authorization.
4. **Local-source pilot batch:** separately approve a small reviewed batch of unambiguous, missing public artwork paths. Copy only hash-verified candidates, never overwrite. Review conflicts and unreferenced survivors without restoring them automatically.
5. **Remote public-artwork batch:** after a successful pilot and explicit batch authorization, start with a small approved batch (for example 25–100 files) from verified original URLs. Preserve intended paths and leave DB metadata unchanged. Review availability, quality, disk growth and errors before expanding.
6. **Source-less and conflicted artwork:** research metadata/local survivors and produce a separate reviewed mapping. Never guess an image, silently substitute content, update DB paths or treat a different image as byte-identical restoration.
7. **Final reconciliation:** recheck exact reference coverage, public HTTP/rendering, hashes, file ownership/permissions, service stability and newly created content. Archive signed/hash-bound manifest and receipts; quantify unresolved references. Private uploads remain a separate recovery case.

### Source availability and rate limiting

Prior evidence established HTTP 200 for the specific TMDB logo source; this pilot did not recheck it. Do not treat all 99,325 source-bearing rows as downloadable. Deduplicate source URLs before probing; record stale/404/403/429/timeouts distinctly. Use bounded HEAD where supported, with an explicitly planned bounded GET fallback, and validate redirects and source host identity before downloading. Repeated failures require review, not automatic destination or metadata substitution.

For a future approved remote batch, begin at **one request/second globally, at most two concurrent transfers**, bounded timeouts, maximum asset size and pixel count, and a retry budget of at most three transient attempts. Honor Retry-After and use exponential backoff with jitter for 429/5xx/timeouts. Stop on 401/403, unexpected source identity, validation failure, low disk or runtime drift. These are proposed ceilings, not provider permission or proof of current provider limits; verify applicable provider requirements before executing. The current pilot's immediate-stop condition takes precedence over this proposed bulk retry design.

### Duplicate prevention, resumability and rollback

Normalize and group destinations; deduplicate both source URL and content hash. Use one destination lock and exclusive no-overwrite publication per file. Recheck destination immediately before publication: matching bytes become an idempotent skip; differing bytes become a blocked conflict. Maintain per-asset append-only states (`planned`, `staged`, `validated`, `published`, `verified`, `blocked`) and a receipt containing only that run's created paths/inodes/hashes. On resume, verify both staged and destination hashes against receipts; never trust a completed flag alone. Revalidate container/volume/DB reference identity before each batch.

Future rollback must be separately approved and restricted to newly created files whose path, inode and SHA-256 still match that run's receipt and remain inside its approved media root. Preserve them in a reviewed quarantine rather than blindly deleting them; if another process changed a file, stop. Do not roll back DB/schema, switch volumes, remove unrelated/background-created files or restart services. The current stopped attempt has **no production file to roll back**.

## Authorization state

**Subsequent approved revised pilot succeeded:** see `docs/media-recovery-pilot-success-20261016.md`. Exactly artwork 763974 was restored with atomic no-overwrite publication and matching origin/public hashes; browser rendering verified. This document and STOPPED receipt retain the history of the earlier failed attempt. Broader recovery remains unauthorized.

Follow-up read-only diagnosis completed: see `docs/media-recovery-http403-investigation-20261016.md`. The 403 is confirmed as Cloudflare error 1010/browser-signature filtering; origin responses are 404 and the file remains absent. The updated proposed procedure replaces public-404 gating with anchored filesystem absence checks and atomic, non-overwriting publication. No restoration or download occurred. The old helper's direct-write restore implementation must not be run; a newly approved implementation must provide complete-file atomic visibility as described in the follow-up report.

Awaiting further user authorization. No bulk recovery, private-upload restoration or API/database change is authorized. A complete fresh per-file manifest and successful logo recovery remain outstanding; this report explicitly records the safety block rather than presenting the pilot as completed.
