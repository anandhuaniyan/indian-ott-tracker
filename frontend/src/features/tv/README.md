# Local TV frontend

The normal build keeps `VITE_ENABLE_TV` and `VITE_ENABLE_TV_ACCOUNT` OFF. The example in `frontend/.env.tv.example` is not loaded automatically.

For an explicitly isolated local API with Phase 2 schema/data:

```powershell
$env:VITE_ENABLE_TV = 'true'
# Optional UI integration; this does not bypass API session/recovery quarantine.
$env:VITE_ENABLE_TV_ACCOUNT = 'true'
npm run dev
```

The isolated backend also needs `SERIES_ENABLED=true`; private APIs additionally need `SERIES_ACCOUNT_ENABLED=true` and valid existing authentication. Do not change production configuration or run migrations to try the UI. Quarantine/503 remains a denial, with no write retry or fallback authentication.

Public discovery uses `/api/v1/series` or `/api/v1/anime`. Movie search and its existing URLs are unchanged; series search uses a separate contract. Navigation is one **TV Series** disclosure with **Discover**, **Calendar** and **All Series**. Discover supports reviewed anime/web filters; legacy `/anime` and `/series/web` deep links remain valid. Unfinished watchlist/continue-watching/recommendation sections are not advertised in navigation. Private state is never placed in shared API caches or persistent browser storage.

The browser QA harness lives in `ops/tv-series-phase3-20261024/`. It uses isolated output directories and synthetic responses, blocks all remote traffic, and deliberately returns quarantine for private APIs. Test fixtures/artwork are not production catalogue content. Unit tests cover successful write payloads with mocked responses; they do not qualify real account sessions.

Phase 5 integration QA is in `ops/tv-series-phase5-20261024/`: current OFF/ON builds, protected-route comparisons, real loopback FastAPI/PostgreSQL with imported synthetic records, local synthetic image fulfillment and bounded catalogue/episode measurements. See its release plan and `docs/tv-series-expansion/PHASE-5-INTEGRATION-REPORT.md`. No live ingestion, source permissions, actual authentication recovery, production image or deployment approval is implied.

New pages remain noindex until crawler/SEO parity, source rights and release gates are qualified. No sitemap, advertising, authentication or game implementation is changed.
