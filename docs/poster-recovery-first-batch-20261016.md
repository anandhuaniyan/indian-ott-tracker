# Controlled primary-poster batch 01 — STOPPED before publication

**Status: STOPPED. Ten sources staged; zero production posters restored.**

The batch stopped at the semantic artwork-identity gate. Movie **47242, Hello Kadhal**, original title **ஹலோ காதல்**, references an exact retained source whose downloaded poster visibly says **Arya Forty**. Source URL, artwork row, stored dimensions, JPEG format and bytes all passed technical checks. Those facts do not establish that this is the correct poster. It may be working-title/promotional material; that possibility is unconfirmed. No replacement image or alternate URL was selected, and the other nine posters were not published.

## Authorization and scope

The user authorized at most ten missing primary movie posters, with stop-on-unsafe/identity/integrity conditions. No DB writes/migrations, deployment/build/restart, Cloudflare modification or private-upload restoration was authorized or performed. Only local staging, manifests, code and evidence files were created. The prior restored logo was not modified. The prepared atomic publisher was never executed. A STOPPED marker now blocks its publication entry point.

## Fresh manifest and count reconciliation

Snapshot: **2026-10-16T12:55:53.208495+00:00**, or **21:55:53 SGT on 16 October 2026**. The query used a repeatable-read READ ONLY transaction, 30-second statement timeout, actual PostgreSQL records and API filesystem checks. Primary means the exact **movies.poster_path** currently selected by the movie, not every gallery poster or merely movie_images.is_primary.

- Missing primary references: **9,190**; unique destination paths: **9,190**; existing readable local primary posters: **337**.
- Exact retained source URL candidates: **9,174**, all unique and syntactically valid HTTPS TMDB original URLs; **16** have no exact-path retained source URL. No ambiguous multiple-source URL or invalid exact URL occurred in this fresh missing set.
- Historical 9,647 is **not** the current count. The intervening manifest contained 9,490. Comparing its complete ID/path set to this snapshot shows 300 old missing references no longer in the current local-primary population, zero now-present identical references and zero new missing references. These 300 reflect changed/nonlocal primary mappings or removed local-primary membership, not evidence this task restored 300 files. The earlier 9,647 run did not preserve a full comparable ID/path set, so its exact transition cannot be reconstructed.
- The manifest covers all currently local `/media/` primary poster references and rejects unsafe paths, symlinks, nonregular destinations and unreadable existing local files. Remote-primary posters are outside missing-local-poster scope.

JSONL SHA-256: `fef1688a0f1984c3dd14e8687539f8c7c7ba073b3a7c594b9c6a0a64f84f6e6f`.

Manifest artifacts: `ops/poster-recovery-batch01-20261016/missing-primary-posters.jsonl`, `missing-primary-posters.csv`, `fresh-inventory.json`, `manifest-summary.json`. JSONL groups references by exact destination and includes exact artwork-row/source provenance.

## Selection and preflight

Selected one missing candidate from each of en/ml/ta/te/hi/kn/ko/ja/zh/fr, ranked by stored popularity within language, preferring a pre-2025 release where one existed. This is a diversity pilot, not a statistically representative size sample. A local selection attempt found an empty older-release subgroup; the planning fallback was resolved before binding/preflight. No source/artwork substitution followed source validation.

All seven production container IDs/images/start times, restart counts and runtime configuration/mount/network fingerprints matched the successful logo-pilot baseline. All were running, with six defined health checks healthy and zero restarts. No unexpected operation-affecting release drift was found. Correct Compose project **indian-ott-tracker** and canonical volume **indian-ott-tracker_ott_media_data** mounted read/write at `/app/media` in API/worker were verified. No configuration changed.

Read-only checks bound the exact movie ID/title/TMDB ID/language/primary path and exact movie_images source records. DB `ott_tracker`, schema `c13a2026dream`, UID 10001, canonical nonsymlink parent directories, write/search permissions, same media device and absent destinations passed. These checks were repeated after staging. The selected references/source records remained consistent; no DB write statement was run.

Free space at preflight: media filesystem **936,962,162,688 bytes**; host staging/backing drive **313,338,478,592 bytes**. Both exceeded the 20 GiB reserve requirement. Virtual media free space is not interchangeable with physical host capacity.

## Per-file source validation and exact paths

All ten exact retained sources returned HEAD/GET 200 image/jpeg without redirects. Actual byte length agreed with source Content-Length; JPEG verification/full decode, dimensions (including stored width/height where present), 20 MiB/20-million-pixel bounds and extension/type checks passed. Transfers were sequential, with at least 1.1 seconds between source requests. Total downloaded/staged bytes: **7,138,184**. Zero recoverable HTTP 404/410 failures occurred; no network source was silently substituted.

Each file below is **STAGED ONLY / NOT PUBLISHED**. Final production paths remain unmodified by this task. Hashes identify downloaded bytes, not unavailable deleted-file hashes.

### Movie 23909 — Avengers: Endgame (en)

- TMDB ID: `299534`; exact artwork row IDs: `490864`.
- Intended destination: `/app/media/posters/tmdb/movie-23909.jpg`.
- Source: `https://image.tmdb.org/t/p/original/3YBoaKqcCl5FEVPFgycG5jWw3ky.jpg`.
- Validation: HTTP 200, JPEG 1600 × 2400, 861,398 bytes; full decode passed.
- SHA-256: `ebb22fd6a558b7d1feace773a39da354cb054f35a1d99bf29420954c15ef5784`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-23909.jpg`.

### Movie 45960 — Wreath (ml)

- TMDB ID: `1706748`; exact artwork row IDs: `967199`.
- Intended destination: `/app/media/posters/tmdb/movie-45960.jpg`.
- Source: `https://image.tmdb.org/t/p/original/9dBDlo0ZKjHCCkFRMRoSQlUo6mU.jpg`.
- Validation: HTTP 200, JPEG 934 × 1400, 537,946 bytes; full decode passed.
- SHA-256: `f972ed313987d8f0f45aa96204cb3177e59468e0b2ddbe63d892507fe2daeefe`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-45960.jpg`.

### Movie 47242 — Hello Kadhal (ta)

- TMDB ID: `1596658`; exact artwork row IDs: `975014`.
- Intended destination: `/app/media/posters/tmdb/movie-47242.jpg`.
- Source: `https://image.tmdb.org/t/p/original/erACe9GEJV96PbPXy69BOnrA2DR.jpg`.
- Validation: HTTP 200, JPEG 2000 × 3000, 237,140 bytes; full decode passed.
- SHA-256: `f428ab0a411df85a2b08b7489e36470c296cb8134b9324699bc33cbee66e73cd`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-47242.jpg`.
- **BLOCKED:** visible image title is Arya Forty, while DB title/original title are Hello Kadhal / ஹலோ காதல். Identity unresolved; batch stopped here.

### Movie 45961 — Crazy Kalyanam (te)

- TMDB ID: `1610188`; exact artwork row IDs: `967207`.
- Intended destination: `/app/media/posters/tmdb/movie-45961.jpg`.
- Source: `https://image.tmdb.org/t/p/original/dt6VT9GSCH6PSnTvngbF0IEnAho.jpg`.
- Validation: HTTP 200, JPEG 1000 × 1500, 418,263 bytes; full decode passed.
- SHA-256: `608a9a66d2a597b570e973908211ce16a824f30386d5b9526323961dd5ac9e1b`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-45961.jpg`.

### Movie 46561 — Almari (hi)

- TMDB ID: `1715215`; exact artwork row IDs: `970149`.
- Intended destination: `/app/media/posters/tmdb/movie-46561.jpg`.
- Source: `https://image.tmdb.org/t/p/original/8XH2zkj4KcNFmVTi33s6wpyDyBP.jpg`.
- Validation: HTTP 200, JPEG 2000 × 3000, 1,160,195 bytes; full decode passed.
- SHA-256: `d43c570eb1d6b0220565055c7de855c22ae0cf3366460677b00ccf5a0879c216`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-46561.jpg`.

### Movie 18641 — Spark (kn)

- TMDB ID: `1758319`; exact artwork row IDs: `299048`.
- Intended destination: `/app/media/posters/tmdb/movie-18641.jpg`.
- Source: `https://image.tmdb.org/t/p/original/vo2qUwMP0u85ChctGi5f3N8bMB0.jpg`.
- Validation: HTTP 200, JPEG 2000 × 3000, 961,620 bytes; full decode passed.
- SHA-256: `340d11771179537287c5844eb6a176035c373b9e6b301116b423327509f4cc3f`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-18641.jpg`.

### Movie 48185 — Aroma (ko)

- TMDB ID: `1786551`; exact artwork row IDs: `981648`.
- Intended destination: `/app/media/posters/tmdb/movie-48185.jpg`.
- Source: `https://image.tmdb.org/t/p/original/kKb1s1g0kZMcYodOQ3OaQ98rkeP.jpg`.
- Validation: HTTP 200, JPEG 2000 × 3000, 1,544,913 bytes; full decode passed.
- SHA-256: `4da887e91360ae521b6ba768f757a931ddaf05fc5e1e6132f1179ca2b817db7a`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-48185.jpg`.

### Movie 46681 — Ha-Chan, Shake Your Booty! (ja)

- TMDB ID: `1596249`; exact artwork row IDs: `971648`.
- Intended destination: `/app/media/posters/tmdb/movie-46681.jpg`.
- Source: `https://image.tmdb.org/t/p/original/w98RWv9o05OhXYfTvauDrotRZ13.jpg`.
- Validation: HTTP 200, JPEG 2000 × 3000, 485,792 bytes; full decode passed.
- SHA-256: `cf93a17f66eaab1eb99375bb70fc165650dc5b0617af1c707a60ce1575d379fd`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-46681.jpg`.

### Movie 16766 — 太阳之子 (zh)

- TMDB ID: `1665471`; exact artwork row IDs: `232195`.
- Intended destination: `/app/media/posters/tmdb/movie-16766.jpg`.
- Source: `https://image.tmdb.org/t/p/original/4ywUAIzarVzdvTOOEdJsUPDbIvI.jpg`.
- Validation: HTTP 200, JPEG 2000 × 3000, 878,996 bytes; full decode passed.
- SHA-256: `c728a35861e91d1eed09ae24af7cb425165220b4e005838cd1af5838384385db`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-16766.jpg`.

### Movie 46582 — All About Corinne (fr)

- TMDB ID: `1429592`; exact artwork row IDs: `971153`.
- Intended destination: `/app/media/posters/tmdb/movie-46582.jpg`.
- Source: `https://image.tmdb.org/t/p/original/zIA7PHpiIfLaZpgdvxLzUINUQgk.jpg`.
- Validation: HTTP 200, JPEG 500 × 750, 51,921 bytes; full decode passed.
- SHA-256: `c9ddb5ba9b9f7fcbd12a01952d2a73d34b88209fe3568ab1ffe2b0b6cee78759`.
- Staging file: `ops/poster-recovery-batch01-20261016/source-46582.jpg`.

## Verification results and preservation limits

- **Published files: 0.** No destination file creation, temporary media inode, hard link, overwrite or production-media deletion was attempted.
- **FastAPI/Nginx/public image delivery:** not tested for restored posters because none were published.
- **Browser movie-page rendering:** not attempted after the identity stop; there is no restored-poster browser success to claim. A local staged contact sheet and enlarged image inspection supplied the identity finding.
- **Cloudflare 1010:** prior client-specific behavior remains documented in the logo/403 reports. It was not probed again in this stopped batch, bypassed or changed.
- **Services:** preflight and post-staging fingerprints/health matched; no lifecycle commands ran. No fresh post-stop production queries were made.
- **DB:** all transactions explicitly READ ONLY; selected primary mappings and exact artwork records matched preflight through staging. No claim of global byte-for-byte DB immutability is made while application/Celery activity continues.
- **Other media/private uploads:** zero writes by this task. A whole-media SHA inventory would have run only immediately before publication; that step was never reached, so no claim is made of whole-filesystem immutability across independent background ingestion.
- **Remaining missing:** **9,190 at the fresh manifest snapshot**, zero reduced by this task. No final live recount followed the stop; background reference/content changes can alter that number independently.

## Broader recovery calculations — plan only

Source availability must be distinguished from retained URL presence: **10 HTTP/decode successes**, including **one unresolved identity gate**; **9,164 additional valid-format retained URLs unprobed**, and **16 without exact-path source URLs**. Remote-unavailable totals are therefore unknown, not zero. Other staged posters have not received final publication approval; the stopped batch does not certify their semantic identity by implication.

The ten-image size sample totals 7,138,184 bytes; mean 713,818.4, median 699,672, range 51,921–1,544,913. This selected-language/popularity sample is biased; the following are estimates, not capacity guarantees:
- Retained-source candidate destinations: approximately **6,548,570,002 bytes (6.55 GB decimal)**.
- All currently missing primary destinations, including unresolved-source assumptions: approximately **6,559,991,096 bytes (6.56 GB)**.
- Two working copies plus 20% margin: approximately **15,743,978,630 bytes (15.74 GB)**, plus preservation backups, logs, filesystem overhead and free-space reserve.
- Worst case at 20 MiB per destination: **192,728,268,800 bytes (192.73 GB)** just for final files. Bounded staging and byte budgets are mandatory.

### Proposed phased execution after separate approval

1. **Read-only identity reconciliation first.** Investigate the exact TMDB/movie/source relationship for 47242 using trusted metadata and title history; establish whether Arya Forty is approved working-title artwork or a mismatch. Review the remaining selected images as well (localized/alternate titles require evidence). Do not change DB references, replace source URLs or substitute artwork to make a check pass.
2. Bind a new approval to a fresh manifest hash, exact eligible IDs/paths/sources, maximum bytes/files and observed release/mount identity. Preserve this STOPPED evidence. Do not automatically resume its selected list.
3. Start another at-most-10-file approved pilot after semantic identity passes. Keep one active transfer and at most one request/second, 20 MiB and 20 million pixels per image, maximum 256 MiB total staging. Maintain at least 20 GiB free on both host and media filesystem after batch/staging/backup reservations. Expand to at most 25 files only with separate approval and stable measured results; no larger batch is authorized now.
4. Deduplicate canonical destinations and exact source URLs before transfer; validate bytes/hash after transfer. Reject path traversal/symlinks, ambiguous provenance and multiple conflicting sources. Recheck DB primary mapping and absence immediately before writing. Publish a fully fsynced staged inode using anchored-directory hard-link creation that fails on EEXIST; never use an overwrite fallback.
5. Per-file journal: approval/run/manifest hash, source attempts/status/headers, staged hash/bytes/dimensions, identity evidence, path/volume/device, publication inode/hash/time, temporary-link cleanup, origin/public hash checks, browser title and natural dimensions, failures and terminal state. Stop on unexpected integrity/identity/configuration failure; record 404/410 as unavailable and do not replace artwork.
6. Resume only after explicit review: replay append-only receipts, rehash stage and destination, validate reference/runtime identities. An existing identical file may be an idempotent skip; different bytes or changed reference is a blocked conflict, never overwritten. Keep failures separate from completed files.
7. Proposed transient retry budget for future approved batches: up to three attempts for timeout/429/5xx, exponential backoff with jitter, honor Retry-After. HTTP 401/403, changed source identity, invalid bytes or incorrect artwork require a stop/review rather than client spoofing or security changes. No retries were needed/performed in this batch.
8. Verify each published asset before proceeding: origin FastAPI and Nginx 200 with staged hash, ordinary public 200 with exact bytes and real-browser natural dimensions/rendering on the correct movie page. Record Cloudflare 1010 separately; never disable security. Reconcile final manifest and all nonbatch file hashes; report background drift explicitly.
9. Rollback requires separate authorization and exact per-run path/inode/hash matching. Preserve run-created files in reviewed quarantine; never delete/overwrite an unrelated file, switch volumes, revert DB/schema or remove background-created assets. This stopped run has no production file to roll back. Private uploads remain completely outside recovery scope.

## Evidence and next authorization

Evidence directory: `ops/poster-recovery-batch01-20261016/`. Key files: fresh inventory, JSONL/CSV manifests and hash summary; selected.json; preflight.json; staged.json; source-*.jpg; journal.jsonl; STOPPED.json; staged-contact-sheet.jpg; broader-recovery-estimate.json; manifest-query.py; batch.py. Source files and hashes are preserved, and no visual-approval.json or publication receipt was created.

A local contact-sheet rendering first encountered a Windows default-encoding error; it was corrected using explicit UTF-8 before visual inspection. This affected only a local QA artifact and was not a production/source validation failure. All production safety and byte checks passed; the subsequent semantic identity gate is the reason for the stop.

**Waiting for further authorization. Recommended next step: read-only investigation of the poster identity discrepancy; no additional restorations or broader batch will begin.**
