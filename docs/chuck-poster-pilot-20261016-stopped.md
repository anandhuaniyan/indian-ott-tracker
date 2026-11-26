# Chuck primary-poster pilot — STOPPED before staging/publication

Observed **16 October 2026, 20:58:41 Singapore**.

## Outcome

**STOPPED. Zero files staged or published.** The pre-publication verification-safety prerequisite conflicts with the explicit no-database-writes restriction. No restoration runner or production writer was executed. No source download, SQL query/write, migration, restart, deployment, configuration change, Cloudflare change, private-upload operation, deletion or rollback was performed in this attempt. Only local investigation/report files were written.

The user's stop-on-failure instruction was followed. Required physical/source/concurrency checks and HTTP/browser verification were not continued after confirming this safety failure.

## Exact failed prerequisite

The requested ordinary browser verification at `https://otttracker.in/movies/21450` cannot currently be guaranteed read-only:

1. Current production-baked `frontend/src/pages/Public.jsx` mounts `DreamCast` on the detail page.
2. `frontend/src/components/DreamCast.jsx` automatically calls `/api/v1/dream-cast/movies/${movie.id}?sort=popular` on mount, without a cursor.
3. Running production `app/api/v1/dream_cast.py`, function `listing`, handles that request by deleting expired snapshots, adding a new `Snapshot`, and calling `db.commit()`. This occurs even if the suggestion result is empty.
4. The available browser automation capabilities provide no request interception/blocking facility. Merely inspecting the browser's existing tab inventory did not navigate to a detail page or trigger this request.

Opening that page knowingly would conflict with “No ... database writes.” An ordinary GET is not sufficient evidence that the operation is read-only. No Cloudflare setting or application behavior was changed to bypass this restriction.

The prior successful logo-pilot report was reviewed, but its browser-success/no-direct-SQL-write assertions do not remove this discovered automatic application-write behavior. This attempt does not audit or quantify historical snapshot writes from that prior browser visit.

Evidence: `ops/chuck-poster-pilot-20261016/verification-safety-stop.json` contains source hashes, extracted production handler, relevant frontend lines, timestamps and sanitized runtime fingerprints. `verification_safety.py` is the exact read-only prerequisite checker.

## Approved asset — historical identity, not newly certified

- Movie **21450**, **Chuck**, TMDB 373546; artwork reference 391131.
- Intended destination: `/app/media/posters/tmdb/movie-21450.jpg` in canonical `indian-ott-tracker_ott_media_data`.
- Surviving source: `/mnt/docker-desktop-disk/data/docker/volumes/project_ott_media_data/_data/posters/tmdb/movie-21450.jpg` in `project_ott_media_data`.
- Previously validated source: JPEG, 1800×2700, 882,123 bytes.
- Previously validated SHA-256: `dfce1b65f47b3a2873e67b3f6b5548ac410e5b25e219b1ae614220bff834f661`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/xRowWuf8Q5bazuPRIqYLaKRxxs.jpg`.

These values come from the reviewed manifest and recovery plan. They were **not freshly reverified** in this stopped attempt. Fresh database identity, destination absence, source integrity, permissions, free space and absence of a competing recovery process remain required before any future publication.

## Requested verification status

- Origin FastAPI/Nginx HTTP and byte hash: **not executed**, no file published.
- Public curl/browser poster delivery: **not executed**.
- Chuck detail-page rendering: **not attempted**, to avoid automatic database writes.
- Source/published SHA-256 comparison: **not executed**; no staged or published bytes.
- Unrelated media changes: this attempt made none; no new full media inventory/checksum claim is made.
- Database preservation: this attempt executed no SQL and made no detail/listing HTTP requests. No whole-database immutability claim is made while normal services continue operating.
- Services: all eight observed containers remained running with unchanged IDs, image IDs, start times, restart counts, configuration/host/mount/network fingerprints. API/frontend/worker/beat/PostgreSQL/Redis were healthy; tunnel/Discord have no Docker health check.
- Updated missing-primary count: **not recollected after the stop**. Last complete manifest is 9,490 at 17:18:38 Singapore; this pilot restored zero, and background activity makes subtracting from that historical count invalid.
- Python urllib/Cloudflare 403: not retested and not the cause of this stop. No security changes made.

## Path to resume — requires a scope decision

Before resuming, explicitly approve a verification method compatible with no database writes. A limited alternative is normal public image/browser verification plus a locally rendered detail preview sourced from read-only production data, clearly labeled as **not live detail-page certification**. A full live-detail check instead needs an approved way to block the snapshot-producing browser request, or explicit acceptance of its narrow incidental snapshot writes. No such exception is assumed here.

Any resumed attempt must repeat all safety checks, source/hash/decode validation, destination/concurrency checks and no-overwrite publication gates from the beginning. The earlier one-logo restoration must remain intact. No additional poster, bulk work or private-upload recovery is authorized.

**Awaiting the user's scope decision; no file to roll back.**
