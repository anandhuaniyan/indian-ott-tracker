# Movie 43004 protected metadata update, October 8, 2026

PASS. Approved single-record update committed to production `ott_tracker` in the existing `indian-ott-tracker` Compose project, original `indian-ott-tracker_ott_postgres_data` volume and `indian_ott_network`. Guarded production validation passed before and after.

TMDB 1640155 was re-fetched with `es-ES`. ID, exact title/original title, release date 2026-02-19 and director Pablo Buzon Lunar (accented in source) matched; runtime was 6 and the verified Spanish synopsis was non-empty.

Exactly one row was updated using parameterized SQL, setting only `overview` (NULL to the verified synopsis) and `runtime_minutes` (0 to 6). The complete row and credits were compared before/after inside the transaction. Every other scalar field, including timestamps, title, release date, visibility, and all credits, remained identical. Exact before/after values are in `ops/seo-soft43004-20261008/update-result.json`; full original row, credits and fresh provider response are in `rollback-snapshot.json`. Snapshot SHA256: `67ECEAF85A0FA0A7E31399062F1B99F0298E011137930B65B86EBF241AE682A5`.

62 regression tests passed: SEO, crawler rendering, content safety, public deduplication, content quality, and six real-record offline previews. Five existing deprecation warnings were reported.

Live public-route checks passed for normal browser HTTP, Googlebot, InspectionTool desktop and smartphone: HTTP 200, no redirects/challenges/maintenance, existing canonical `https://otttracker.in/movies/43004`, robots `index,follow`, no X-Robots-Tag. All three crawler responses contain the exact synopsis in visible body, meta description and Movie structured data, plus runtime 6 and duration `PT6M`. Normal browser after JavaScript rendering showed the exact title, Spanish synopsis, 6 min, original release date, cast/crew, same canonical and index directive.

Public movie API differs in only the two approved fields. Its separate derived ad eligibility changes from false/INSUFFICIENT_CONTENT to true/SUBSTANTIAL_CONTENT under existing content rules; no ad configuration or other stored field was modified.

API, frontend, worker, beat, PostgreSQL and Redis remain healthy. Cloudflare Tunnel remains running and successfully serves all public checks (no Docker healthcheck configured). Container identities, runtime images and uptime are unchanged. Recent API logs show successful checks and no new errors in the inspected sample. No deployment, restart, migration, bulk enrichment or Google indexing request occurred.

Google's Soft 404 classification has not been retested by Google and its exact cause remains unconfirmed. This verifies factual content restoration, not indexing or classification resolution.

## Exact rollback

From PowerShell in `C:\Users\anadh\Development\indian-ott-tracker`:

```powershell
& .\ops\seo-soft43004-20261008\rollback-metadata.ps1
```

The helper locks this movie, checks production database/identity, compares the entire current row against the expected updated snapshot and checks credits. If any guard fails, it aborts without writing. Otherwise it restores only overview=NULL and runtime_minutes=0, verifies every other field stayed unchanged, and commits. It does not replace a database, change images, restart containers or restore unrelated values. Rollback was reviewed but not executed because the update passed verification.
