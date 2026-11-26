# Missing media — read-only investigation, 16 October 2026

## Findings

**Confirmed substantial local-media loss; partial recovery sources identified. No restoration performed.**

The canonical `indian-ott-tracker_ott_media_data` and `indian-ott-tracker_ott_private_uploads` volumes were recreated at **07:36:04 SGT**. Retained Docker daemon logs record Compose requesting their deletion at **07:35:27 SGT**. PostgreSQL retains its July-created original volume. This is not a current Compose project-selection mismatch: API and worker both use the canonical production volumes.

The October 4 historical audit (`tmp/current-production-reconciliation-20261004/canonical-storage.json`) records **146,985 media files / 70,983,989,085 bytes** and **3 private-upload files / 42,885 bytes**, with all three referenced screenshots then present. Those historical counts are not claimed to be the exact inventory immediately before deletion. Today's initial canonical media count was 107 files and later 189; live background ingestion continues regenerating some files. Canonical private uploads are empty.

A read-only database transaction checked every non-NULL `movie_images.local_path` against the current API filesystem:

- 118,878 artwork references checked; 173 present and **118,705 absent**.
- Absent references: 54,934 posters, 44,185 backdrops, 19,586 logos.
- **99,325** absent references retain `original_url`; **19,380** do not.
- Three contact-request screenshots are referenced; all three are absent using the application's own `stored_screenshot_path` resolver.

These are reference counts, not a deduplicated count of unique missing file paths. They are point-in-time results and do not imply that every absent asset had previously been downloaded. The historical inventory, volume recreation and present failures together establish substantial loss.

## Located recovery sources

1. **Retained alternate volume:** `project_ott_media_data`, created October 3, contains 504 files / 196,680,791 bytes. A previous read-only SHA-256 comparison found zero shared relative paths against 189 current files. These 504 files are surviving historical media, but not a complete copy of the deleted canonical volume. `project_ott_private_uploads` is empty. Do not switch mounts or treat this as a complete backup.
2. **Host checkout:** `media/` contained 118 files / 64,503,411 bytes in the initial inventory. These files require a manifest/reference comparison before selecting recovery candidates; the checkout is not established as a complete production backup.
3. **Preserved conflict files:** `backups/final-production-repair-20261004-conflicts/` contains two retained versions of `profiles/tmdb/person-22447.jpg`. The canonical version is 34,393 bytes with SHA-256 `cd49d83743b7c78c46e9154a398e3603bec9eb3a9fdc7436a1c3c07d4b0fbd31`; the alternate is 41,899 bytes with SHA-256 `421bd052d6a2578e660a002f9413d4ba32b00d9392b5e7b45bc45ee6dda8a601`. Fresh hashes match their historical identities. Both remain untouched.
4. **Original remote artwork:** database-held original URLs provide potential reconstruction sources for 99,325 absent references. Only the specific logo source below was freshly checked; the availability of every URL is not verified. Downloaded replacements might differ from historical bytes and must not be described as exact original-file restoration.
5. **Backups examined:** repository backup inventory contains database dumps, one PostgreSQL physical archive, metadata/manifests and the two conflict binaries. No complete media/private-upload archive was identified in this scoped inventory. PostgreSQL backups containing image metadata or screenshot filenames are not evidence of backed-up image bytes. Other drives, off-host backup services and deleted-block forensics were not exhaustively searched or modified.

## Specific missing logo and representative failures

Movie 29556 / artwork row 763974 points to `/media/logos/movie-29556-763974.png`; the file is absent and its public URL returns **404**. Its database-held source is:

`https://image.tmdb.org/t/p/original/jOKz5DgckttT6PZ0zEBXqIuQiCU.png`

A read-only HTTP probe returns **200, image/png**. No file was downloaded into production or restored. A filename search across all surviving Docker volumes and scoped host media/release/backup locations found no existing local copy of that logo.

Additional public probes return **404** for `/media/posters/tmdb/movie-9168.jpg` and `/media/backdrops/tmdb/movie-9169.jpg`. The frontend can still display some remote TMDB artwork; that does not establish local-media integrity.

Each of the three private-upload basenames was searched across surviving Docker volumes without printing filenames or contents. All searches returned zero copies. No private-upload recovery source has been verified. Tokens only are retained in `private-survivor-check.json`.

## Recovery proposal — requires separate approval

1. Preserve current and alternate volumes. Before an approved restoration, create private backup/manifests of both current states, including path, size and SHA-256; never remount the alternate volume over current media.
2. Produce a deduplicated, reference-aware recovery manifest from the 504 retained files, host checkout and two conflict binaries. Classify absent, identical and conflicting paths. Select only files that match intended references; preserve conflicts for review. No overwrite or database-path rewriting should be implicit.
3. Start with a separately approved **one-file pilot** for the observed logo: fetch the known TMDB source into a staging location, verify PNG/content/dimensions, record hash, verify the destination remains absent, and copy only to its existing database-referenced path. Verify public 200/rendering. This would restore bytes without changing API or database records; it has **not** been executed.
4. After pilot approval/results, propose bounded batches from verified local sources and trusted original artwork URLs. Use staging, per-file manifests, no-overwrite checks, rate limits and retained rollback copies. Investigate the 19,380 source-less references separately using existing catalogue metadata; do not guess replacements or alter metadata.
5. Seek existing off-host/host backup copies for private uploads before any forensic recovery. If deleted-block recovery is desired, first obtain specialist guidance and an approved preservation plan for Docker's backing disk; do not shut down production, modify the disk or run recovery tools under this authorization.

No media copy, overwrite, deletion, recreation, download-to-production or database/API modification occurred in this investigation. Evidence and audit script are in `ops/outage-20261016/followup/media-audit.py`, `media-audit.json`, `private-survivor-check.json`, plus the initial incident's volume ages, deletion events and media comparison. WSL access was used only for read-only filesystem searches. Initial inaccessible test-output directories and a nonexistent alternate checkout media directory limit the broad filename search; focused accessible sources and Docker volume searches completed.
