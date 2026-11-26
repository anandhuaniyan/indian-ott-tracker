# Reader’s Corner: local implementation and release report

The [11 October pre-release assessment](readers-corner-readiness-20261011.md) supersedes the earlier verification status below, including completed PostgreSQL restore and rollback checks.

Implementation date: 10 October 2026. **Not deployed.** All seeded publications, test accounts, uploads and saved reading state used a disposable SQLite fixture. No production database, worker, beat, container or service was changed. Unrelated working-tree changes were preserved. “OTTTracker Originals” is the approved provisional byline.

## Architecture

The feature extends the existing React/Vite frontend and FastAPI application. Lazy-loaded library, novel, reader and admin pages reuse routing, navigation, SEO and authentication. SQLAlchemy stores normalized novels, immutable chapter revisions, stable passages, revision-specific cinematic events, media, account progress, bookmarks and preferences. Published metadata and revision pointers isolate public editions from subsequent draft edits and reordering. Edited paragraphs retain IDs where revision matching identifies corresponding paragraphs; deleted passages cannot be restored and the reader explains this when resuming an obsolete location.

The reading engine observes paragraphs near the reading line, debounces normal scrolling and synchronizes persistent scenes and restrained one-shot effects. Fast jumps skip obsolete one-shots, reverse scrolling restores scenes, one-shot replay guards prevent repetition, and chapter changes/navigation dispose resources. Reader preferences remain independent of story content. Anonymous state stays in local storage; authenticated state uses private account APIs. Administrator analytics expose aggregate authenticated-reader statistics, without individual histories or anonymous tracking.

## Changed files

New backend: `app/models/reader.py`; `app/services/reader.py`, `reader_flagship.py`, `reader_seo.py`; `app/api/v1/readers_corner.py`; `alembic/versions/c10a2026read_readers_corner.py`.

New frontend: `frontend/src/pages/ReadersCorner.jsx`, `ReaderAdmin.jsx`, `ReadersCorner.test.jsx`; `frontend/src/readers/ReaderView.jsx`, `readers.css`, `sceneEngine.js`, `audioEngine.js`, `useCinematicReader.js`, `useReaderAccount.js` and their scene/audio/account tests; `frontend/public/readers/book.svg`, `hollow-crown.svg`.

Integration edits: `app/models/__init__.py`, `app/main.py`, `app/seo/__init__.py`, `app/api/v1/render.py`, `frontend/nginx.conf`, `frontend/src/app/App.jsx`, `App.test.jsx`, `frontend/src/pages/Admin.jsx`.

Content and validation: `content/readers/hollow-crown.md`; `tests/test_readers_corner.py`, `test_reader_edge_cases.py`; `scripts/reader_generate_migration.py`, `reader_local_fixture.py`, `reader_preview_accounts.py`, `reader_preview_server.py`, `reader_browser_check.cjs`, `reader_admin_browser_check.cjs`, `reader_cinematic_browser_check.cjs`; this report, `readers-corner-architecture.md`, `readers-corner-cinematic-map.md`. Verification artifacts are under `output/readers-corner-20261010/verified-final/`. This list describes this feature’s changes, not every pre-existing change in the dirty workspace.

## Database migration

Revision `c10a2026read`, parent `f1a4c8d20501`, adds nine reader tables with foreign keys, indexes and uniqueness constraints. It does not seed novels or modify existing movie/release/poster records. The migration is frozen SQLAlchemy DDL, independent of mutable application models. SQLite upgrade/downgrade and PostgreSQL DDL compilation were tested. Applying it to a PostgreSQL staging clone remains required before production approval.

## Frontend routes and APIs

Public pages: `/readers-corner`, `/readers-corner/:slug`, `/readers-corner/:slug/read/:chapterId`. Administration: `/admin/readers-corner`. Public library/novel crawler rendering, escaped Book structured data and a dedicated reader sitemap are integrated; chapter pages are rendered as text for crawlers with noindex.

Public API prefix `/api/v1/readers-corner`: GET catalogue with bounded search/genre/page; GET `/novels/{slug}`; GET `/novels/{slug}/chapters/{chapter_id}`; GET `/assets/{asset_id}` for media referenced by a published edition.

Private prefix `/api/v1/readers-corner/me`: GET state; POST `/progress`, `/bookmarks`, `/preferences`; DELETE `/bookmarks/{bookmark_id}`. Existing session and same-origin guards enforce account ownership. State responses use private/no-store caching. PostgreSQL account updates lock the user row to serialize concurrent initial upserts.

Admin prefix `/api/v1/admin/readers-corner`: catalogue and aggregate `/analytics`; create/get/edit/archive novels; `/flagship` manuscript import; per-novel `/import`; chapter create/get/edit; `/order`; chapter `/events`; `/publication/{publish|unpublish|coming-soon}`; per-novel media listing/upload and authenticated asset delivery. All mutations use existing administrator and same-origin checks. Archive is reversible and preserves prose.

## Admin functionality

Metadata, genres, author/byline and cover editing; novel/chapter creation; supplied flagship import; Markdown manuscript import; revision conflict detection; chapter ordering; draft preview through the same reader engine; publication and unpublication; exact-passage event selection with timing, intensity, priority, replay and asset controls; chapter atmosphere/music controls; licensed media upload; aggregate analytics. Public editions remain stable until republished.

Uploads accept validated PNG/JPEG/WebP images up to 5 MB and 16 megapixels, and WAV audio up to 12 MB and 180 seconds. Random storage names prevent path injection. Draft assets live outside the shared public media mount and require admin access; public delivery requires a reference from published content. Ownership checks prevent cross-novel assignments. Missing files return a safe failure and procedural audio remains available.

## Cinematic and audio systems

Implemented visual families: fog, mist, rain, lightning, shadows, candlelight, dust, eyes, symbols, particles, glow, silhouette and blackout. Effects appear behind readable prose. Plain mode disables cinema; visual/audio toggles, intensity, reduced motion and opt-in flashing/jump scares protect reading comfort. Mobile rendering limits simultaneous layers. No default manuscript jump scares are assigned.

Five Web Audio channels: ambience, music, suspense, effects and voices. A single initial sound choice unlocks audio; subsequent story events trigger automatically. Original procedural textures and chapter-specific melodic loops provide defaults. Owned/licensed WAV files can replace these. Master limiting, bounded channel counts, normalized uploaded clips, fades, priority and crossfades restrain volume. Preload is limited to three nearby assets, six cached clips, 16 MB per decoded clip and 32 MB total decoded cache. Hidden-tab suspension, visible-tab resume and navigation cleanup were verified. The whisper/voices defaults are procedural textures, not recorded spoken dialogue.

Reader controls include four themes, text size, line height, column width, sound settings, TOC, bookmarks, progress, chapter navigation and fullscreen. Controls work with keyboard and have mobile touch targets. Preferences honor system reduced motion. Saved progress is throttled and flushed when leaving/hiding the reader; anonymous and authenticated state remain separate.

## Manuscript and chapter coverage

The actual supplied manuscript was copied byte-for-byte and imported into the isolated fixture: **10 chapters, 450 narrative passages and 50 events**. Source SHA-256: `a74c474d83148b29eafedf5e266e4cfa96618ded3452a393d15db31a80019df3`. Every rendered chapter was compared with the imported original passages. No prose was replaced with sample content. The Chapter Ten ending/epilogue remains in its original order.

Each chapter has one persistent opening scene and four passage-specific events. The complete chapter-by-chapter inventory, paragraph counts, exact quoted anchors, stable IDs, environments, sounds, timing, fades, intensity, priority and replay rules is in [readers-corner-cinematic-map.md](readers-corner-cinematic-map.md). The machine-readable fidelity and event records are in `manuscript-verification.json`. Production import has not occurred; the admin flagship action creates a draft for editorial review.

## Verification and mobile results

Backend regression selection: 168 passed, covering reader APIs/security/publication/migrations and existing games/auth/crawler/v1/support behavior. The final stable-passage edge-case suite additionally passed all four tests after the last revision-matching adjustment. Existing framework deprecation warnings remain.

Frontend production build passed. The final sequential full suite passed **913 tests across 63 files** in 52.66 seconds (`frontend-tests-serial.log`). All reader, library, account and navigation tests pass. One existing Pixel Studio test intermittently reaches its five-second timeout during parallel full-suite runs (912 passed, one timed out); sequential execution resolved the scheduling-sensitive timeout. No unrelated game implementation was changed to hide it.

Browser automation uses actual React and FastAPI endpoints with disposable SQLite, normal session login and external requests blocked. Widths 320, 390, 768 and 1440 passed: catalogue/search, TOC, original prose, themes, plain/reduced-motion behavior, bookmarks/resume, chapter navigation, automatic effects/replay guards and no horizontal overflow. Additional checks verify all ten chapters/450 passages/50 assignments, real Web Audio suspension/resume and teardown, fullscreen scrolling, fast-jump suppression, landscape 844×390 and admin create/edit/event/publish/unpublish plus private signed-in reading state. Visibility transitions are simulated through the browser document; this is not a physical background-tab/device test.

## Known limitations and release readiness

Implemented locally and ready for review, **not yet verified for production deployment**. Physical Android Chrome/iPhone Safari, device audio interruption/autoplay behavior, battery/performance measurements and assistive-technology testing remain. Desktop Edge mobile viewports are responsive emulation, not physical mobile browser certification. A PostgreSQL staging upgrade and concurrent-writer exercise, followed by a verified backup restoration, remain mandatory release checks. No production benchmark is claimed.

Initial soundtracks/effects are procedural, with no recorded voice acting or licensed cinematic recordings bundled. WAV is the supported upload audio format; MP3/OGG transcoding is not implemented. Text supports safe Markdown paragraphs and emphasis, not arbitrary rich HTML. Anonymous analytics are intentionally absent. Public catalogue queries are bounded; admin catalogue currently returns at most 100 novels and asset listing at most 200, so larger editorial catalogues require admin pagination. These limits do not affect the ten-chapter flagship.

## Safe deployment procedure — approval required

1. Review the feature diff independently of the hundreds of unrelated workspace changes. Build scoped immutable release artifacts from an explicitly reviewed commit or checkout. Do not deploy this entire dirty tree.
2. Record current production image digests, frontend files, migration head and configuration. Confirm the expected migration ancestry. Take database and reader-asset-volume backups, restore them into staging and verify restoration before changing production.
3. Apply the additive migration to that isolated PostgreSQL staging clone. Exercise account ownership/concurrency, upload publication isolation and existing movie/release/gallery flows. Test Android and iPhone sound/fullscreen/background behavior with the final assets. Review manuscript/byline and event comfort settings.
4. Prepare and test the compatibility rollback image described below. The existing `safe-production-deploy.ps1` has damaged declarations and must not be used without a separate repair/review.
5. Obtain explicit approval for the exact release, backup, migration and service rollout. Nothing in this local report grants deployment approval.
6. After approval, use the established production deployment process with reviewed frontend/API images and additive migration. Verify the private upload volume and permissions, reader crawler/sitemap handling, existing account sessions and existing movie pages. Import the flagship as a draft through the protected admin workflow, verify the fidelity manifest, review and publish explicitly. Monitor errors and playback failures.

## Rollback

Keep the nine additive tables and reader data during an application rollback; do not run the destructive downgrade against live reading history. Restore the previously recorded frontend release. Restore the previous API behavior using a prebuilt compatibility image that contains the new frozen migration file, even though its older application code ignores reader tables. This matters because the API startup automatically runs Alembic and an unmodified old image cannot resolve the database’s new revision. Test this image against the upgraded staging clone before deployment.

If rollback is necessary, follow the approved release procedure using these prepared artifacts, then verify existing APIs, sessions, movie detail pages, release calendars and workers. Preserve private assets for later recovery. Database restoration is a last resort requiring separate approval and a reconciliation plan for writes made after the backup. Migration downgrade is appropriate only in a disposable clone or an explicitly approved data-removal operation.

## Local review

Preview: `http://127.0.0.1:8766/readers-corner`. The server binds only to loopback and points to `output/readers-corner-20261010/verified-final/reader-preview.sqlite`; it starts no worker or beat and uses no production database/Redis. Administrator: `admin@reader-preview.invalid`; reader: `reader@reader-preview.invalid`; both disposable accounts use `Local-reader-preview-2026!`. Never create these accounts or reuse this password in production.

To restart the preview after closing it, run `.venv\Scripts\python.exe -m scripts.reader_preview_server --folder output/readers-corner-20261010/verified-final` from the repository root. The fixture generator refuses to overwrite existing databases. Browser tests create and unpublish a separate test novel; they do not change the flagship’s original manuscript.
