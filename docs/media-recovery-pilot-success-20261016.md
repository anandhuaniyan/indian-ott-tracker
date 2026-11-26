# One-file logo recovery — SUCCESS

**Exactly one logo restored**, 16 October 2026 at **20:50:34 SGT**. This is success for the approved one-file pilot, not completion of the broader media incident. Broader artwork/private-upload recovery remains unauthorized.

## Restored asset and integrity

- Database artwork **763974**, movie **29556**; DB reference unchanged: `/media/logos/movie-29556-763974.png`.
- Production project **indian-ott-tracker**; existing volume **indian-ott-tracker_ott_media_data**; final path **`/app/media/logos/movie-29556-763974.png`**.
- Original source URL: `https://image.tmdb.org/t/p/original/jOKz5DgckttT6PZ0zEBXqIuQiCU.png`.
- **SHA-256:** `ce3ee5c1804ec199e60244f2033d82cab79c5e5387b83b4dfcc1effe33820fe7`.
- **2,462,224 bytes**, **3250 × 954**, **RGBA PNG**. HTTPS HEAD and GET succeeded without source redirect. PNG signature, Pillow integrity verification, full image decode, dimensions, pixel/byte limits and nonempty content passed. Visual inspection confirmed the supplied localized Spider-Man logo; no language/source substitution was made.
- This is the hash of the unmodified recovered source bytes. The deleted historical file's original hash is unavailable; historical byte identity is not claimed.

## Fresh preflight

All seven container IDs/images/start times matched the established baseline; restart counts were zero, all containers running, and all six defined Docker health checks healthy. Runtime fingerprints cover Config, HostConfig, mounts and network attachments without exposing secrets. Correct project labels, original PostgreSQL mount and shared network passed. API and worker both use the canonical media/private volumes.

A read-only transaction verified DB `ott_tracker`, revision `c13a2026dream` and the exact approved artwork row/source/path. UID 10001, exact nonsymlink parent paths, write/search access, same device and parent inode were validated. The final basename was absent, including immediately before publication. Media filesystem free space was **936,964,669,440 bytes** at preflight. No application image, DB setting, mount or permission was changed to make checks pass.

The previous public-404 precondition was not reused. The source was staged separately at `ops/media-recovery-pilot-20261016/resumed/source-original.png`; the stopped attempt and STOPPED receipt remain unchanged.

## Atomic, non-overwriting publication

The approved writer opened an anchored `/app/media/logos` directory descriptor with `O_DIRECTORY|O_NOFOLLOW`, checked device/inode, and exclusively created one uniquely named hidden temporary file. It wrote only the validated bytes, applied mode 0644, flushed/fsynced and reread its SHA-256 before exposing the final name.

`os.link` published the complete inode to the fixed approved basename, with source/destination directory descriptors and no replacement behavior. A destination collision would fail rather than overwrite. No rename/replace/truncating-copy fallback was used. Final inode/device/size/hash were verified; only the operation's own verified temporary link was removed and the directory fsynced. No final file was deleted.

Receipt: inode **506539**, device **2096**, UID **10001**, mode **0644**, temporary link removed. Exactly one final artwork path was added.

## Origin, public and browser verification

- Direct FastAPI (`127.0.0.1:8000`): **200 image/png**, SHA-256 equals staged bytes.
- Nginx (`127.0.0.1:5173`): **200 image/png**, identical hash.
- Normal public URL `https://otttracker.in/media/logos/movie-29556-763974.png`: **200 image/png** through ordinary curl, identical hash and size. No cache-busting URL, cache purge or security adjustment was needed.
- Legitimate Codex browser session loaded `https://otttracker.in/movies/29556`; the page's actual logo image uses the exact normal public URL, `complete=true`, natural dimensions **3250 × 954**, rendered box **280 × 120**. Screenshot visually confirms the logo appears in the movie hero. Browser proof was preserved at **20:52:08 SGT**.
- Automated Python urllib still receives **403 / `error code: 1010`**, as diagnosed. This was recorded, not treated as proof of failed browser delivery. Cloudflare protections and configuration were untouched; no spoofing, rule skip or alternate credential was used for verification.

## Scope preservation

Read-only SHA-256/inode/size inventories of `/app/media` and `/app/private_uploads` contained **1,065 files before** and **1,066 after**. Both initial and final scope comparisons show exactly the approved logo added, **zero modified or missing existing files**, and no private-upload changes. Other missing artwork was neither downloaded nor restored.

All seven service runtime fingerprints, IDs, images, start times and restart counts remained unchanged and healthy/running in both post-publication checks. No restart, deployment, image build/pull, migration, production configuration change or Cloudflare change occurred.

All SQL used by the pilot was explicitly read-only. Final approved artwork-row values and Alembic revision match preflight. **No DB writes were executed.** This does not certify whole-database byte immutability while normal Celery/application processes remain active; they were intentionally not stopped. No full-DB checksum was taken or claimed.

## Execution and evidence

Commands used the bundled Python executable with `ops/media-recovery-pilot-20261016/resumed/pilot.py stage`, then `publish`, `verify`, and a final `final` verification; `public-check.py` performed the public byte/hash check and recorded urllib 1010. The old direct-write helper was not used. All production writes were limited to the approved complete-file temporary inode/link workflow and final logo.

Evidence directory: `ops/media-recovery-pilot-20261016/resumed/`:

- `preflight.json`, `source-validation.json`, `source-original.png`.
- `publication-receipt.json`, `media-before.json` (existing-path/size/inode/SHA-256 inventory).
- `origin-and-scope-verification.json`, `final-scope-verification.json`, `database-after.json`.
- `public-verification.json`, `public-headers.txt`.
- `browser-verification.json`, `browser-logo.png`.
- `pilot.py`, `public-check.py` preserve the exact guarded implementation.

## Remaining limitations and authorization

Only this logo is recovered. The prior missing-artwork counts require a fresh manifest before bulk work. Source availability/content can change, and concurrent writers must continue to be handled with exclusive publication. The logo is the exact database-selected localized artwork; choosing a different language/version would require a separate content decision. Python urllib's Cloudflare 1010 persists without affecting the demonstrated browser/curl delivery.

The previously documented phased recovery plan remains a proposal. **Waiting for separate authorization; no bulk recovery, source-less artwork reconstruction, DB modification or private-upload restoration will begin.**
