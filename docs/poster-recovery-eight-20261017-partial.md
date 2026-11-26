# Eight-poster recovery — PARTIAL, stopped before eighth publication

Final preservation check: **2026-10-17T14:13:02.860663+08:00 (Singapore)**.

**Seven posters published; six fully browser-verified. Recovery stopped immediately when the direct-image browser session became unavailable during verification of the seventh poster, 46681. Poster 46582 was not published.** No automatic deletion or replacement followed the stop.

## Authorized scope and preflight

The user authorized exactly 23909, 45960, 47242, 45961, 46561, 48185, 46681 and 46582 from the identity-readiness report. Spark 18641, 太阳之子 16766 and Chuck 21450 were excluded. A new bound manifest/publisher was used; the earlier stopped batch and its publication block were preserved.

All eight staged originals matched their approved SHA-256, JPEG dimensions and full decode. Exact movie IDs/titles/TMDB IDs, artwork-row IDs/source URLs/dimensions and primary destinations matched PostgreSQL in repeatable-read READ ONLY transactions. All eight destinations were absent. Historical working-title artwork for Hello Kadhal and All About Corinne was bound without substitution. No replacement image was downloaded.

Compose project indian-ott-tracker, network indian_ott_network, original PostgreSQL mount, canonical indian-ott-tracker_ott_media_data volume and API/worker media mounts passed. Database ott_tracker, schema c13a2026dream, UID 10001, nonsymlink path chain, parent inode/device and write/search permissions passed. Host/media free space exceeded the 20 GiB reserve. No competing target recovery command/open file or stale target stage was observed in host/API/worker/beat checks. Existing-directory advisory locks and exclusive publication prevented overwrites if a later destination collision arose. These checks do not promise a global freeze of independent services.

## Publication and exact restored assets

Each file was rechecked immediately before publication, staged as one exclusively created temporary inode, flushed/fsynced and hashed, then published with anchored-directory os.link that fails if the final path exists. Every path component was opened with no-follow directory checks. No replacement/truncation fallback exists. Published SHA-256/size/inode were verified; only the successful operation’s own temporary staging link was removed. No final poster was deleted. Each publication has its own receipt and fsynced recovery journal entry.

Total published: **7 files / 5,245,647 bytes**, mode 0644, UID 10001, canonical media device 2096.

### 23909 — Avengers: Endgame — PUBLISHED

- Staged source: `C:\Users\anadh\Development\indian-ott-tracker\ops\poster-recovery-batch01-20261016\source-23909.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/3YBoaKqcCl5FEVPFgycG5jWw3ky.jpg`.
- Destination: `/app/media/posters/tmdb/movie-23909.jpg`.
- SHA-256: `ebb22fd6a558b7d1feace773a39da354cb054f35a1d99bf29420954c15ef5784`.
- JPEG: 1600 × 2400; 861,398 bytes.
- FastAPI, nginx and public curl: **HTTP 200 image/jpeg; exact size and SHA-256 match**.
- Public URL: https://otttracker.in/media/posters/tmdb/movie-23909.jpg
- Receipt inode: 563767; exclusive atomic publication confirmed.
- Browser: **PASS**. Direct image/jpeg document, complete image, approved natural dimensions, zero scripts; visual match to the identity-reviewed source. Screenshot captured inline in this task; observations retained in the per-file browser JSON.

### 45960 — Wreath — PUBLISHED

- Staged source: `C:\Users\anadh\Development\indian-ott-tracker\ops\poster-recovery-batch01-20261016\source-45960.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/9dBDlo0ZKjHCCkFRMRoSQlUo6mU.jpg`.
- Destination: `/app/media/posters/tmdb/movie-45960.jpg`.
- SHA-256: `f972ed313987d8f0f45aa96204cb3177e59468e0b2ddbe63d892507fe2daeefe`.
- JPEG: 934 × 1400; 537,946 bytes.
- FastAPI, nginx and public curl: **HTTP 200 image/jpeg; exact size and SHA-256 match**.
- Public URL: https://otttracker.in/media/posters/tmdb/movie-45960.jpg
- Receipt inode: 568528; exclusive atomic publication confirmed.
- Browser: **PASS**. Direct image/jpeg document, complete image, approved natural dimensions, zero scripts; visual match to the identity-reviewed source. Screenshot captured inline in this task; observations retained in the per-file browser JSON.

### 47242 — Hello Kadhal — PUBLISHED

- Staged source: `C:\Users\anadh\Development\indian-ott-tracker\ops\poster-recovery-batch01-20261016\source-47242.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/erACe9GEJV96PbPXy69BOnrA2DR.jpg`.
- Destination: `/app/media/posters/tmdb/movie-47242.jpg`.
- SHA-256: `f428ab0a411df85a2b08b7489e36470c296cb8134b9324699bc33cbee66e73cd`.
- JPEG: 2000 × 3000; 237,140 bytes.
- FastAPI, nginx and public curl: **HTTP 200 image/jpeg; exact size and SHA-256 match**.
- Public URL: https://otttracker.in/media/posters/tmdb/movie-47242.jpg
- Receipt inode: 568529; exclusive atomic publication confirmed.
- Browser: **PASS**. Direct image/jpeg document, complete image, approved natural dimensions, zero scripts; visual match to the identity-reviewed source. Screenshot captured inline in this task; observations retained in the per-file browser JSON.

### 45961 — Crazy Kalyanam — PUBLISHED

- Staged source: `C:\Users\anadh\Development\indian-ott-tracker\ops\poster-recovery-batch01-20261016\source-45961.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/dt6VT9GSCH6PSnTvngbF0IEnAho.jpg`.
- Destination: `/app/media/posters/tmdb/movie-45961.jpg`.
- SHA-256: `608a9a66d2a597b570e973908211ce16a824f30386d5b9526323961dd5ac9e1b`.
- JPEG: 1000 × 1500; 418,263 bytes.
- FastAPI, nginx and public curl: **HTTP 200 image/jpeg; exact size and SHA-256 match**.
- Public URL: https://otttracker.in/media/posters/tmdb/movie-45961.jpg
- Receipt inode: 568530; exclusive atomic publication confirmed.
- Browser: **PASS**. Direct image/jpeg document, complete image, approved natural dimensions, zero scripts; visual match to the identity-reviewed source. Screenshot captured inline in this task; observations retained in the per-file browser JSON.

### 46561 — Almari — PUBLISHED

- Staged source: `C:\Users\anadh\Development\indian-ott-tracker\ops\poster-recovery-batch01-20261016\source-46561.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/8XH2zkj4KcNFmVTi33s6wpyDyBP.jpg`.
- Destination: `/app/media/posters/tmdb/movie-46561.jpg`.
- SHA-256: `d43c570eb1d6b0220565055c7de855c22ae0cf3366460677b00ccf5a0879c216`.
- JPEG: 2000 × 3000; 1,160,195 bytes.
- FastAPI, nginx and public curl: **HTTP 200 image/jpeg; exact size and SHA-256 match**.
- Public URL: https://otttracker.in/media/posters/tmdb/movie-46561.jpg
- Receipt inode: 568527; exclusive atomic publication confirmed.
- Browser: **PASS**. Direct image/jpeg document, complete image, approved natural dimensions, zero scripts; visual match to the identity-reviewed source. Screenshot captured inline in this task; observations retained in the per-file browser JSON.

### 48185 — Aroma — PUBLISHED

- Staged source: `C:\Users\anadh\Development\indian-ott-tracker\ops\poster-recovery-batch01-20261016\source-48185.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/kKb1s1g0kZMcYodOQ3OaQ98rkeP.jpg`.
- Destination: `/app/media/posters/tmdb/movie-48185.jpg`.
- SHA-256: `4da887e91360ae521b6ba768f757a931ddaf05fc5e1e6132f1179ca2b817db7a`.
- JPEG: 2000 × 3000; 1,544,913 bytes.
- FastAPI, nginx and public curl: **HTTP 200 image/jpeg; exact size and SHA-256 match**.
- Public URL: https://otttracker.in/media/posters/tmdb/movie-48185.jpg
- Receipt inode: 568534; exclusive atomic publication confirmed.
- Browser: **PASS**. Direct image/jpeg document, complete image, approved natural dimensions, zero scripts; visual match to the identity-reviewed source. Screenshot captured inline in this task; observations retained in the per-file browser JSON.

### 46681 — Ha-Chan, Shake Your Booty! — PUBLISHED

- Staged source: `C:\Users\anadh\Development\indian-ott-tracker\ops\poster-recovery-batch01-20261016\source-46681.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/w98RWv9o05OhXYfTvauDrotRZ13.jpg`.
- Destination: `/app/media/posters/tmdb/movie-46681.jpg`.
- SHA-256: `cf93a17f66eaab1eb99375bb70fc165650dc5b0617af1c707a60ce1575d379fd`.
- JPEG: 2000 × 3000; 485,792 bytes.
- FastAPI, nginx and public curl: **HTTP 200 image/jpeg; exact size and SHA-256 match**.
- Public URL: https://otttracker.in/media/posters/tmdb/movie-46681.jpg
- Receipt inode: 568536; exclusive atomic publication confirmed.
- Browser: **INCOMPLETE**. The direct-image browser session became unavailable before navigation/rendering could be verified. This is a browser-tool failure; HTTP and byte checks passed, but full browser success is not claimed. Recovery stopped here.

### 46582 — All About Corinne — NOT PUBLISHED

- Staged source: `C:\Users\anadh\Development\indian-ott-tracker\ops\poster-recovery-batch01-20261016\source-46582.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/zIA7PHpiIfLaZpgdvxLzUINUQgk.jpg`.
- Destination: `/app/media/posters/tmdb/movie-46582.jpg`.
- SHA-256: `c9ddb5ba9b9f7fcbd12a01952d2a73d34b88209fe3568ab1ffe2b0b6cee78759`.
- JPEG: 500 × 750; 51,921 bytes.
- No production publication, HTTP verification or browser verification attempted for this file. Final read-only inspection confirms the destination remains absent. Staged original is preserved.

## Browser stop and remaining authorization

Direct image URLs only were used. No full movie-detail, discover or Dream Cast route was opened; no application script loaded in the six verified image documents. Visual checks confirmed the approved Endgame artwork, Malayalam Wreath title/branding, Arya Forty historical design, Crazy Kalyanam title/banner, Almari title/credits and Aroma design. The seventh browser navigation failed because its tab was no longer available in the browser session. No automatic tab recreation/retry or eighth publication followed this unexpected condition.

The journal and STOPPED.json block automatic resumption. Completing browser verification of 46681 and publishing 46582 require a separate user instruction/approval. Spark, 太阳之子 and Chuck remain untouched and outside this run. The browser failure does not authorize rollback or deletion of the seven intact restored files.

## Counts, database and unrelated media preservation

- Missing local primary posters: **7,810 before → 7,803 after**; reduction exactly seven in these snapshots.
- Local primary population at final SELECT-only check: 8,576.
- Public-media inventory: **2,433 → 2,440 files**; exactly the seven receipt paths added. **Zero existing files changed or disappeared**, comparing hashes, sizes, inode/device, mode and owner.
- All eight bound movie/artwork row values matched the preflight at the final read-only check. All staged originals and every file in the earlier stopped batch evidence directory retain their original hashes.
- Database remains ott_tracker / c13a2026dream. No SQL data writes, migrations or Dream Cast requests were executed. No whole-database byte-immutability claim is made while normal services continue.
- All eight observed service IDs/images/start times/restart counts/configuration/mount/network fingerprints remained unchanged. Defined health checks stayed healthy; tunnel and Discord remained running without Docker health checks.
- No Docker builds, deployments, restarts, image changes, volume changes or Cloudflare modifications occurred. No private-upload recovery or private-upload file operations were performed.

Current core image IDs (unchanged):

- /indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`.
- /indian-ott-tracker-frontend-1: `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`.
- /indian-ott-tracker-worker-1: `sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0`.
- /indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`.

## Evidence

Evidence directory: `ops/poster-recovery-eight-20261017/`. `approved-manifest.json` binds the eight IDs/paths/hashes; `preflight.json` and concurrency observations document the gates. `media-before.json`, seven `receipt-*.json`, seven `verified-*.json`, public headers/hashes, six `browser-*.json`, `journal.jsonl`, `STOPPED.json` and `final-preservation.json` document publication, delivery, the stop and preservation. `preflight.py`, `recover.py` and `final.py` retain the exact guarded implementation.

**PARTIAL / STOPPED. Seven files preserved; no further recovery will occur without separate approval.**
