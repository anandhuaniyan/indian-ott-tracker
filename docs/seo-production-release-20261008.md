# Targeted SEO release — 8 October 2026

Verified by 16:44 Singapore time. Release directory: `ops/seo-fix-20261008`.

## Changes applied

The supplied ZIP was extracted separately into `ops/seo-fix-20261008/staging`; its README was reviewed as supplied guidance, with the user's request governing scope and authorization. No applicable AGENTS.md was found in project ancestors or relevant subdirectories.

Merged only `app/api/v1/render.py`, `app/main.py`, `frontend/nginx.conf`, new `app/seo/public_pages.json`, and new `tests/test_crawler_rendering.py`. Visible crawler headings, descriptions, movie facts, biographies and filmography links; informational pages; public OTT Updates listing/article rendering; escaped text/title/canonical output; serialized/date trailer handling; article sitemap publication checks. Removed an unused person-indexability import: the renderer now uses the public person API's existing decision.

Existing intentional noindex and public/internal visibility rules remain. Public article access reuses the existing API's PUBLISHED + reviewed_at + published_at gate; article sitemap eligibility additionally requires is_indexable. Policy copy was inspected against the current frontend and is a snapshot that needs synchronization when those pages change.

Before merging, the three existing runtime files were byte-equivalent to their copies in running production images. Backups retain all pre-existing local edits. Unrelated working-tree files were not overwritten. Images were derived from current running production images instead of rebuilding the dirty project. Only the three API payload files changed; all 221 frontend asset files are byte-identical. The original frontend entry remains `index-DPu6EPtm.js`.

## Tests and Nginx checks

- Local `.venv/Scripts/python.exe -m pytest tests/test_seo.py tests/test_crawler_rendering.py -q`: 32 passed.
- Additional content safety/public dedup tests: 9 passed.
- Same 41 tests with the candidate API's actual production dependencies: 41 passed. Containers used network none, SQLite, no production volumes or .env. Existing FastAPI/Starlette deprecation warnings remain.
- Candidate frontend `nginx -t`: passed before deployment; running frontend `nginx -t`: passed after deployment.
- Candidate API contains `app/seo/public_pages.json`, parsed successfully with nine informational routes.
- Python compilation and scoped git diff whitespace checks passed.

## Deployment and identities

Existing Compose project `indian-ott-tracker`, network `indian_ott_network`, original Postgres volume `indian-ott-tracker_ott_postgres_data` confirmed. Six services with configured health checks were healthy before deployment; Cloudflare tunnel was running, has no Docker health check, and was verified through the public route.

Release uses the recent scoped pinned-image Compose mechanism. The malformed `scripts/safe-production-deploy.ps1` was not used. `release.ps1` compares configured environment with live API/frontend settings without saving credentials, preserves migration-free uvicorn command and existing user/read-only/volume/port configuration, then uses `up -d --no-deps --no-build --pull never --wait` for API and frontend only.

Deployed images (Docker image IDs):

- API `otttracker-seo-api:20261008`: `sha256:16a1ad1709ede181ef55bb7ed563af59f42ead8cf40955381b2091b959157ee8`
- Frontend `otttracker-seo-frontend:20261008`: `sha256:53df569b878afe83f081cf727e10e9c6cc8b4e07afe338baf78264b696e50feb`

Previous images retained and pinned in rollback override:

- API: `sha256:7ede5a18d56af55fb9b0614d9709199f523343e1a4eb7bffbf883e5a6ec1a275`
- Frontend: `sha256:b2f4fe9755840574964e956bebab8e426a9be7888af2e751c1b609349d137674`

API/frontend healthy after release. Postgres, Redis, worker, beat and Cloudflare container IDs remained unchanged. No migrations, second stack, volume removal, .env changes, media/private-upload changes, commit or push.

## Live verification

Read-only GET checks used `https://otttracker.in`, Googlebot UA, Cloudflare response headers and normal browser requests. Full response evidence in `ops/seo-fix-20261008/public-verification.json`.

- All nine informational routes plus `/updates`: 200, visible main heading/body paragraphs, expected HTTPS canonical, Cloudflare DYNAMIC response.
- `/movies/1`: 200, visible overview and release/cast/director facts, correct canonical.
- `/people/1` (Nivin Pauly): 200, visible biography matching public API, crawlable filmography links, indexable, correct canonical.
- `/people/19269`: 200 and intentional noindex retained; absent from sampled person sitemap.
- Missing `/movies/999999999` and `/updates/seo-verification-missing-20261008`: real crawler HTTP 404. `/admin` and `/storage/private`: crawler 404.
- Sitemap index and static/movie/person/update sitemap samples: 200, valid XML and HTTPS public locations. Static sitemap 141 URLs; first movie/person chunks 10,000 each. Update sitemap empty and omitted from sitemap index, matching no live editorial articles.
- Normal browser HTTP routes `/`, `/about`, `/discover`, `/movies/1`, `/people/1`, `/updates`, `/games`: 200 with preserved SPA shell.
- Actual browser navigation: home to About to Discover works, catalogue populated. At 390×844 phone viewport, Discover to OTT to About works; OTT page renders populated platform links without horizontal document overflow. Viewport override reset. Browser console captured no errors/warnings.
- API/frontend release-period logs: zero matching traceback, Nginx error/emergency, API ERROR or HTTP 5xx lines. Health and service identity guard passed again after release.

## Remaining issues and verification limits

Production contains zero editorial articles, so an actual published/unpublished/non-indexable article could not be exercised live. Those gates, rendering and escaping passed isolated candidate-image fixtures; no content was inserted into production for testing. No hidden production movie sample was available; existing visibility tests passed.

Sitemap checks sampled the first movie/person chunks, not every URL in every chunk. Desktop/mobile checks are navigation smoke checks, not a full browser/device matrix. Logs cover the release observation period, not historical errors or every Cloudflare edge log. Browser missing-route behavior remains the existing SPA behavior; real missing-detail HTTP 404 verification used crawler requests.

The reported 32 Search Console server errors and three soft 404s still need their actual example URLs and relevant historical origin/Cloudflare logs. This release does not establish their resolution or guarantee indexing. Intentional noindex rules were preserved. Catalogue crawler pages provide headings/descriptions/navigation, not complete interactive catalogue parity.

## Exact rollback

From PowerShell on this host, with Docker access:

```powershell
Set-Location 'C:\Users\anadh\Development\indian-ott-tracker'
& .\ops\seo-fix-20261008\release.ps1 -Phase Rollback
if ($LASTEXITCODE -ne 0) { throw 'Inspect rollback result before continuing' }
& .\ops\seo-fix-20261008\restore-files.ps1
docker exec indian-ott-tracker-frontend-1 nginx -t
docker ps --filter label=com.docker.compose.project=indian-ott-tracker --format '{{.Names}} {{.Image}} {{.Status}}'
```

`release.ps1` validates the known images, original protected container identities, settings/network/volumes/command and restores the exact prior API/frontend images with no dependency recreation. `restore-files.ps1` verifies installed file and backup SHA256 hashes before any mutation, restores the three pre-existing files and removes only the newly added JSON and regression-test files. It stops on later source edits, requiring reconciliation to avoid overwriting newer work. No database rollback is required. Then repeat public health/navigation checks appropriate to the old release (the old crawler informational-content deficiency will return).

Rollback scripts were parsed/reviewed, and Compose configuration validation passed; traffic was not switched back merely to test rollback. Keep the baseline images and backups. If protected services or settings legitimately change later, reconcile the guard rather than bypassing it.
