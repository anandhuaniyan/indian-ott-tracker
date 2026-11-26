# Logo recovery: HTTP 403 diagnosis and replacement safety gate

Investigation: **16 October 2026, approximately 17:19–17:20 SGT**. Authorization: strictly read-only production investigation; local evidence/report files only. No artwork/source downloads, restoration, DB writes, migrations, production configuration changes, restarts, deployments, bulk recovery or private-upload changes occurred.

## Confirmed diagnosis

**Cloudflare rejects the Python urllib browser signature before the request reaches the media origin.** The diagnostic response is HTTP **403**, `Server: cloudflare`, `Content-Type: text/plain; charset=UTF-8`, body **`error code: 1010`**. Cloudflare documents 1010 as a browser-signature access block: [official error 1010 documentation](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1010/). Browser Integrity Check is the documented mechanism associated with browser/header filtering: [official BIC documentation](https://developers.cloudflare.com/waf/tools/browser-integrity-check/).

The edge origin of this response and signature-based classification are confirmed. An authenticated zone security-event/configuration view was not accessed, so the exact active setting/rule ID and its owner's intent are not claimed verified. The observed behavior is consistent with BIC. No security setting was disabled, skipped or changed.

## Response comparison

Exact target: `https://otttracker.in/media/logos/movie-29556-763974.png`.

- Host Python urllib GET: **403**, body `error code: 1010`, Cloudflare Ray `a4b5fb9f3ca181fe-SIN`.
- Host default curl HEAD: **404**, `application/json`, origin-style security headers, `cf-cache-status: MISS`, Ray `a4b5fba1ef9262e1-NRT`.
- Host default curl GET: **404**; headers saved separately.
- Host curl GET with diagnostic `User-Agent: Python-urllib/3.11`: **403**, `Content-Length: 17`, `Cache-Control: private, max-age=0, no-store, no-cache, must-revalidate, post-check=0, pre-check=0`; Ray `a4b5fc3fae598196-SIN`. Thus the urllib user-agent is sufficient to reproduce rejection in the curl client as well; this does not prove all other request attributes are irrelevant.
- Direct host FastAPI `http://127.0.0.1:8000/media/logos/movie-29556-763974.png`, using Python urllib: **404**, `Server: uvicorn`, body `{"detail":"Not Found"}`.
- Direct host frontend `http://127.0.0.1:5173/media/logos/movie-29556-763974.png`, using the same client: **404**, `Server: nginx/1.27.5`, identical JSON body.
- Inside the API container, the exact logo, `/media/posters/tmdb/movie-9168.jpg` and `/media/backdrops/tmdb/movie-9169.jpg` each return **404** through both `127.0.0.1:8000` and Docker DNS `frontend`.
- Another absent image, public `/media/posters/tmdb/movie-9168.jpg`, returns urllib **403 / 1010** but default curl **404**. This is not a restriction unique to the logo directory or file.

No configured host urllib proxy was found (`proxy_hosts: {}`). The different initial methods/edge locations alone would not establish causality; same-method curl GET comparisons with changed user-agent supply the additional evidence. No browser identity spoof was used to complete a restoration or evade protection; the diagnostic user-agent change only reproduced the block.

## Origin routing, authorization and logs

Active `nginx -T` confirms:

```nginx
location ^~ /media/ {
    proxy_pass $api_upstream;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Host $host;
    proxy_set_header X-Forwarded-For $trusted_client_ip;
    proxy_set_header X-Forwarded-Proto $proxy_forwarded_proto;
}
```

This prefix route proxies media to FastAPI; there is no media `deny` or 403 directive in it. It takes precedence over the general static-image extension location. Separate `/storage/` and backup-file restrictions remain intact and are not the route for this public PNG.

The deployed API mounts `/media` with `StaticFiles(directory=media_root)`; settings `MEDIA_ROOT` is `media`, and process CWD is `/app`, resolving to `/app/media`. The deployed Starlette handler returns 404 for an absent file; its filesystem PermissionError branch returns 401, not the observed Cloudflare text response. Direct requests require no application login. No media authorization or directory-listing defect is demonstrated.

Relevant Nginx and Uvicorn log lines show the diagnostic origin requests as **404**, not 403. Bounded matching log lines and active route output are saved as evidence. Absence of a matching origin 403 by itself is not a full distributed trace, but combined with 1010 and the direct origin results supports edge rejection. The logs do not prove the exact Cloudflare rule ID.

**Assessment:** the 403 is expected edge security behavior for this client signature, not evidence of a production media-permission/Nginx/FastAPI defect. The confirmed defect is in the pilot's validation design: it treats a public response through client-dependent security controls as authoritative proof of on-disk absence. Security policy need not be weakened to correct that gate.

## File, mount, permissions and reference

Fresh direct checks confirm `os.path.lexists('/app/media/logos/movie-29556-763974.png') == False`, including at investigation end. The representative poster/backdrop paths are also absent.

API and worker Compose labels are `indian-ott-tracker`; both mount existing named volume **`indian-ott-tracker_ott_media_data` → `/app/media`**, read/write. Existing private-upload mounts were inspected only as identity metadata and not changed. All seven production services were running; the six configured Docker health checks were healthy.

API UID is **10001**. `/app/media` and `/app/media/logos` are owned by UID 10001, mode **0755**, writable by the API user, on the same device **2096**, with exact expected real paths and no parent-path redirection. These are read-only permission checks, not a test write.

A read-only DB transaction reconfirmed row **763974**, movie **29556**, type **logo**, local path **`/media/logos/movie-29556-763974.png`**, original URL **`https://image.tmdb.org/t/p/original/jOKz5DgckttT6PZ0zEBXqIuQiCU.png`**.

Source **HEAD only** returns **200**, `image/png`, Content-Length **2,462,224**. This verifies current URL metadata/availability without downloading the image. Content bytes, SHA-256, actual dimensions and successful PNG decode remain unverified and must be checked during a newly approved staging attempt. Metadata alone is not image-integrity verification.

## Is public HTTP 404 necessary?

**No.** Neither public 404 nor internal 404 prevents a concurrent process from creating the destination after the request. A public response can also reflect edge filtering or cached negative responses. Filesystem identity and race-safe, non-replacing publication must enforce the no-overwrite requirement.

Pre-restoration HTTP status remains diagnostic evidence. A confirmed signature-block 403 must not authorize writing an arbitrary path, nor justify suppressing unrelated unexpected errors. After the exact production project/mount/reference/path/permission/source gates pass, the expected edge block can be recorded without being treated as evidence that a file already exists.

Post-restoration public success **is still mandatory**. Direct internal access alone cannot establish completed production recovery. A real supported browser and an ordinary permitted HTTP client must validate public image delivery; do not change WAF/BIC settings or rotate/spoof identities to force success.

## Updated one-file procedure — proposal only

This procedure supersedes the old public-404 gate and direct-write publication design in `ops/media-recovery-pilot-20261016/pilot.py`. **Do not run that helper's existing restore subcommand.** Its `O_EXCL` prevents replacement but writes bytes directly to the final filename, allowing readers to observe a partial file. New approved implementation must provide both exclusive publication and complete-file atomic visibility.

1. **Fresh authorization and run:** obtain approval to resume exactly artwork 763974 in a new evidence directory. Bind the exact movie/row/source/destination. Keep the earlier STOPPED record unchanged.
2. **Production identity:** snapshot seven container IDs, images, restart/start times, configuration/mount/network fingerprints and DB identity/revision. Verify the canonical project, original PostgreSQL mount, API/worker media volume identities and healthy services. No schema work or service operation.
3. **Exact destination and absence:** in a read-only DB transaction reconfirm the approved row. Resolve only its fixed relative path inside the verified mount. Inspect each parent, reject symlinks, ensure expected UID/access/device/free-space constraints. Use an anchored directory descriptor opened with `O_DIRECTORY|O_NOFOLLOW`; reject a file, directory or dangling symlink already at the final basename using `lstat`/equivalent. HTTP status does not replace these checks.
4. **Source staging:** only after restoration/staging is newly authorized, fetch the exact HTTPS source with verified TLS and controlled redirects. Enforce byte/pixel limits, PNG signature and full decode/dimensions; reject malformed/empty content. Preserve unmodified downloaded bytes, source metadata, SHA-256 and validation receipt outside served media. This becomes the recovered-source hash, not a fabricated hash of the deleted historical file.
5. **Prepare complete bytes:** under the newly approved one-file operation, create a uniquely named hidden temporary file in the verified destination directory using exclusive creation. Do not create a second artwork destination. Write the validated bytes, set reviewed ownership/mode (10001, 0644), flush and `fsync`, reread/hash and ensure match. No final public filename is visible yet. Record temporary inode/device/name/hash for precise cleanup.
6. **Publish atomically without replacement:** revalidate the directory/mount and reference/identity gates. Use same-filesystem **`linkat`/`os.link`** from the complete staged inode to the exact final basename with anchored source/destination directory descriptors. Hard-link creation is atomic and fails with `EEXIST` if *anything* occupies the destination. Never use overwrite-capable `rename`, `replace`, truncating open or a check-then-copy fallback. If hard links are unsupported or the call fails, stop; do not silently select a different primitive. This approach's support has not been tested with writes under the current read-only authorization.
7. **Durability and receipt:** fsync the directory; verify final inode/device/hash/size, permissions and complete image bytes match the stage. Remove only the operation's verified temporary link, preserving the staged evidence and final file; fsync directory again. This temporary-link cleanup must be explicit in the next approval, never delete an unrelated temporary file or final destination. If cleanup fails, stop and report the exact state rather than hiding it.
8. **End-to-end verification:** direct API and frontend GET must return 200 image/png with the staged SHA-256. Verify the public asset through normal permitted access and a browser with `complete && naturalWidth > 0`, and inspect it on movie 29556 or the direct image view. A diagnostic cache-busting URL may distinguish stale edge 404 from origin delivery; also verify the normal URL. Negative edge caching was observed (`max-age=14400`); do not purge or change cache/security settings without approval. Until ordinary public access/rendering succeeds, report partial verification rather than success.
9. **Final scope check:** compare all runtime fingerprints and read-only artwork-row values; record exactly one newly published destination and its source/staged/destination/public hashes, timestamps and receipt. No DB changes, deploy/restart, second image or private upload. Any unexpected failure stops the run; keep evidence and report whether the final file was already published. No automatic final-file deletion/rollback is implied.

Within the recovery operation, final-path replacement is prohibited even under a race: `linkat` fails rather than overwriting. This does not prevent the independently running application or an administrator from later modifying the file. Later rollback requires separate approval and exact receipt/inode/hash matching.

## Can restoration proceed?

**Technically eligible for a new, explicitly approved one-file attempt using the replacement gate. Not performed or currently authorized by this investigation.** Confirmed absent file, correct reference/mount/permissions and available source metadata support that conclusion. Full source-content validation, free-space recheck, hard-link publication support and real post-restoration public rendering still need the next approved attempt. The original urllib client is expected to remain blocked; fixing that client-dependent pre-write assumption requires no production security change.

Remaining risks: background media writers and race conditions; negative edge cache; upstream source bytes may differ from deleted historical bytes; unknown exact Cloudflare rule settings; source integrity not yet downloaded/verified; filesystem publication primitive not yet write-tested; extensive unrelated missing artwork and private uploads remain outside scope.

## Evidence and audit boundaries

`ops/media-recovery-pilot-20261016/403-investigation/` contains `host-probes.json`, `curl-default-headers.txt`, `curl-python-agent-headers.txt`, `live-nginx-media-route.txt`, `api-media-requests.txt`, `nginx-media-requests.txt`, `filesystem.json`. Additional internal response matrix, exact DB reference and HEAD source headers appear in the tool-call outputs. Requests only read missing-resource error bodies (bounded) or discarded them; no image body was downloaded. Database connection was explicitly read-only. No write-capability test, hard-link test, security setting change or restoration was performed.

**Awaiting further user approval.**
