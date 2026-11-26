# SEO query rendering deployment - October 8, 2026

DEPLOYMENT COMPLETE. Final live functional verification: PASS. The user explicitly approved the previously reviewed patch. Deployment began 14:47:33 UTC (22:47:33 Singapore); both released services were healthy by 14:48:39 UTC. The release was not interruption-free: transient tunnel origin failures are disclosed below.

## Exactly what was released

Only two runtime files changed relative to the immediately previous production images:

- API: /app/app/api/v1/render.py, corresponding to app/api/v1/render.py.
- Frontend: /etc/nginx/conf.d/default.conf, corresponding to frontend/nginx.conf.

Nginx forwards the original query arguments in X-OTT-Original-Query while keeping path=$uri. The API applies the SPA's existing noindex,follow rule to query variations, replacing only the exact robots meta tag. Clean-path directives, canonicals, visible content, person eligibility, sitemap rules and existing crawler improvements are preserved. tests/test_crawler_rendering.py contains regression additions but is not a deployed runtime payload. All SPA assets and all other API files are inherited from the immediately previous images. No unrelated working-tree changes were built into the release.

Git base HEAD: aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1 on codex/otttracker-production-domain. There is no new deployed commit SHA for this patch: it is a reviewed uncommitted source patch over existing live images, deployed by exact image pins. Do not represent the base commit as containing the patch. Exact patch and SHA256 evidence: ops/seo-complete-20261008/pending-release.patch and deployment-result.json.

Released API: otttracker-seo-query-api:20261008

sha256:338d1f62472f1568d0554b0a53b6a2a453b8923f0019ba683d90313bf67c53fb

Released frontend: otttracker-seo-query-frontend:20261008

sha256:9fb8b80426f8892ee8ddf69f808f14106a217d42769db698de8f13abefa49e73

Running runtime file SHA256 values match the reviewed manifest: renderer 0f44fcd8e0f546fc822fe6fb7081201f5ae65cee8708899444cad0cd4139a8cf; Nginx f5a77bddf6a89dff2f31cc224d55385ae10a668b032982e20989dd6bf4e58dc4.

## Safety and deployment

Executed the prepared ops/seo-complete-20261008/release.ps1 -Phase Deploy after rechecking source/build/backup hashes, candidate IDs, rollback image availability and its read-only Validate phase. Existing Compose project indian-ott-tracker, network indian_ott_network, original database volume indian-ott-tracker_ott_postgres_data were confirmed. Live environment, API user/read-only configuration, mounts, loopback ports and migration-free uvicorn command were preserved.

Only API/frontend containers were recreated, using the established override chain and up --no-deps --no-build --pull never --wait. PostgreSQL, Redis, worker, beat and tunnel container IDs remained unchanged. No second stack, database migration, production write, provider enrichment, credentials/media/private-upload change, Git merge/reset/commit/push or forced indexing operation occurred.

Read-only database comparisons confirm unchanged checked source fields and eligibility for movies 43304/43004 and person 610600. Person 506277 remains intentionally noindex and absent from sitemaps. This is not a claim of a full database snapshot comparison; no write operation was issued by this task.

## Post-deployment verification

- 82 backend tests passed against the exact deployed API image using SQLite, network none and no production volumes. Coverage includes SEO/crawler, query policy, public visibility/dedup, Search/Deep Search and security boundaries. Existing deprecation warnings remain.
- 56 frontend tests passed across Public, DeepSearch and App.
- Running Nginx nginx -t passed.
- 48 public HTTP checks passed across 12 routes and ordinary browser, Googlebot, official-shape InspectionTool desktop/smartphone agents.
- All 61 linked sitemap chunks returned 200 and parsed as valid XML. Representative eligible pages and all three soft-404 examples remain present; intentionally excluded person 506277 and all query URLs remain absent.

Public query variations for Discover, Search, movie and eligible person routes now receive noindex,follow for all three crawler agents. The exported Discover variation canonicalizes to https://otttracker.in/discover. Movie and person query variants retain their clean-path canonicals. Clean homepage, movie 31503, eligible person 553412, Discover and Search receive index,follow. Excluded person 506277 retains noindex,follow on clean and query routes. No X-Robots-Tag, challenge, maintenance page or unexpected redirect appeared.

Before/after comparisons of all 48 checks prove identical status, canonical, title and visible text; 15 crawler directive cases changed from index,follow to noindex,follow as intended. Query forwarding is confirmed by the deployed Nginx header and effective public query/base behavior. Raw browser responses remain the existing SPA shell; real JavaScript DOM checks confirm query noindex and clean-path eligibility rather than treating shell metadata as final.

Actual browser checks verified populated homepage with 72 movie links, the filtered Discover listing with 24 movie links and correct canonical/noindex, normal movie overview and metadata, eligible person filmography/index metadata, Search navigation and the existing Sororidad local result with query noindex. No import, rating, comment, request or enrichment submission was made.

API, frontend, worker, beat, PostgreSQL and Redis are healthy. Cloudflare Tunnel is running, has no Docker healthcheck, and was verified by successful public-route requests and clean stable-period logs. Final API/Nginx/tunnel error searches since the healthy timestamp returned zero matches. These are bounded observations, not a guarantee of future availability or a Google indexing outcome.

## Restart interruption

Tunnel logs recorded origin DNS failures for 11 unique URLs while frontend was being recreated, between 14:47:41 and 14:48:10 UTC. The exact edge HTTP status is not available in these tunnel log lines; do not claim there were no errors or uninterrupted availability. Each affected URL was explicitly rechecked with Googlebot and returned 200 with its expected directive. No failures persisted after startup. No critical current production regression was found, so rollback was not triggered.

Evidence: deployment-tunnel-errors.txt, deployment-restart-url-rechecks.json, before-deployment-http.json, after-deployment-http.json, deployed-sitemaps.json and deployment-result.json under ops/seo-complete-20261008.

## Exact rollback

Previous API: sha256:6bb2cdd902de8a7238f8658fc337af463c8ea5555db6b64789d08b9f6d438e56.

Previous frontend: sha256:7e0bfa57f3634b2b844059ff9e81bd2dc33a5bd7810a69e93398549ef4a6bef8.

Both images are retained. From C:\Users\anadh\Development\indian-ott-tracker:

```powershell
& .\ops\seo-complete-20261008\release.ps1 -Phase Rollback
& .\ops\seo-complete-20261008\restore-files.ps1
docker exec indian-ott-tracker-frontend-1 nginx -t
```

The first command restores the prior pinned API/frontend images using the guarded existing Compose procedure. The second restores only the three scoped source/test files from SHA256-checked backups and refuses to overwrite later source edits. Database/data/background service configuration remain untouched. Reverify service health, public clean/query/person directives and logs after rollback.

## Remaining limitations

The three soft-404 classifications and Google's indexing choices remain outside this patch's resolution. Their records were not changed. Intentional person noindex remains. This deployment does not establish Google has indexed any URL; Google Live URL Inspection is still the way to verify Google's own current rendered response.
