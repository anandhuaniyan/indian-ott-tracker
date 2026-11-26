# Reader's Corner — implementation plan

## Repository audit, 10 October 2026

React 19/Vite uses lazy React Router pages, shared Seo, fetch-based API helpers, existing user cookies and an admin navigation component. FastAPI registers feature routers in app/main.py. SQLAlchemy 2 models register through app/models/__init__.py; Alembic imports the same metadata. PostgreSQL is production storage; SQLite in-memory fixtures support isolated endpoint tests. Admin mutations require require_admin_session and require_same_origin; account state uses require_user and require_user_same_origin. Shared /media is public, so unpublished reader uploads need private storage and authorized delivery, not the public mount.

The supplied The Hollow Crown manuscript contains ten chapters and an epilogue ending within Chapter Ten. Preserve original UTF-8 source and every narrative paragraph, Markdown emphasis and dialogue. No replacement manuscript. The source has no author credit; local import uses provisional OTTTracker Originals until confirmed.

The workspace has hundreds of unrelated edits. Preserve them. Production Docker Compose is indian-ott-tracker, with API/worker/beat sharing application code; avoid running Compose during development. Previous targeted frontend fixes used production-derived assets, so never deploy this dirty tree wholesale. The existing safe-production-deploy.ps1 has damaged variable declarations and must not be used as a release procedure.

## Controlled phases

1. Dedicated normalized reader models and additive migration. Chapter revisions are immutable snapshots; published pointers stay stable while new drafts are edited. Stable passage IDs survive unchanged paragraphs and preserve saved locations.
2. Bounded public catalogue, novel landing pages and chapter APIs; authenticated private progress/preferences/bookmarks; server-protected admin CRUD/import/publish/event/media APIs.
3. Library navigation, search/filter/cards and a mobile reader with settings, bookmarks, TOC, full screen and throttled progress saves.
4. Explicit scene state machine driven by passage observations. Fast jumps skip obsolete one-shots; reverse scroll restores ambience; once-per-session replay guards; tab suspension and teardown. Five capped Web Audio channels, original procedural sound fallback and nearby uploaded-asset preloads.
5. Admin metadata/chapter/event editor, draft preview through the public engine, revision conflict checks, uploads and aggregate authenticated-reader analytics without exposing histories.
6. Import supplied source through the same pipeline; verify ten chapters/text hashes and prepare exact-passage cinematic maps for admin review.
7. Unit/endpoint/security/regression/build tests and fixture browser tests across desktop/tablet/mobile, sound controls and reduced motion. No production writes.
8. Document backup/migration/media/release/rollback procedure; stop before deployment approval.

## Budgets and limits

Public lists <=50 records/page, chapters <=1000 passages, manuscript <=2 MB and <=100 chapters, uploaded image <=5 MB/audio <=12 MB. Reader media preload <=3 nearby files, decoded buffer cache <=6 entries, active sources <=5 steady channels plus <=2 crossfade retiring channels, no render loop when hidden. Debounced progress <=1 request/2 seconds. Reader page JS target <100 KB gzip excluding shared React. No external fonts, assets or music downloads. Physical device/battery claims require real hardware and will be reported separately from browser emulation.

## Risks and mitigations

Draft leakage: all public queries use publication snapshots; media is private until referenced by published content. XSS: preserve source as Markdown/plain text; render escaped strings and only emphasis nodes, never arbitrary HTML. Uploads: strict signatures, decoded image checks, random storage names, bounded size, safe fixed paths and MIME delivery. CSRF/auth: existing server dependencies, not UI guards. Revision conflicts: lock the novel row and compare versions. Audio: one initial interaction, quiet fallback on autoplay denial, capped volume and no story information encoded solely in effects. Migration: additive tables only, offline SQL and isolated round-trip checks; no live migration until approval.
