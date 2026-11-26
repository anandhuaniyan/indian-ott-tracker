# Dream Cast — local implementation report

**Latest validation (15 October 2026): GO for explicit user approval.** The four earlier blockers were resolved and tested against exact production-derived candidates. See `docs/dream-cast-blockers-resolved-20261015.md`. Production remains unchanged; this report does not authorize deployment.

Implemented locally on 14 October 2026. No production deployment, production database write, production migration, existing-container recreation or volume change was performed. Existing unrelated working-tree changes were retained. The separate tmpfs PostgreSQL QA container was stopped and automatically removed after testing.

## Files

Added backend/API and schema files:
- `app/models/dream_cast.py`
- `app/api/v1/dream_cast.py`
- `alembic/versions/c13a2026dream_dream_cast.py`
- `tests/test_dream_cast.py`

Added frontend files:
- `frontend/src/components/DreamCast.jsx`
- `frontend/src/components/dream-cast.css`
- `frontend/src/components/DreamCast.test.jsx`
- `frontend/src/pages/DreamCastAdmin.jsx`
- `frontend/src/pages/DreamCastAdmin.test.jsx`

Added verification/documentation:
- `scripts/dream_cast_browser_qa.cjs`
- `scripts/dream_cast_postgres_qa.py`
- `docs/dream-cast-design.md` (duplicate behavior documented before coding)
- This report.

Small integration edits in `app/main.py` (routers and private cache headers), `app/models/__init__.py` (registration), `frontend/src/pages/Public.jsx` (movie section), `frontend/src/pages/Admin.jsx` (navigation), and `frontend/src/app/App.jsx` (lazy admin route). Their pre-existing unrelated edits remain present.

## Database

Revision `c13a2026dream` follows `c12a2026merge`. It adds only five tables: public profiles, suggestions, reactions, reports and 15-minute pagination snapshots. There is no canonical-person insertion, cast mutation, account-column migration, seed, reset or backfill.

Constraints enforce one active reaction per account/submission, ±1 values, one report per account/submission, and one identical proposal per account/movie. Foreign keys cascade for account/movie/suggestion deletion; canonical person deletion retains text fallback. Composite movie/visibility/date and reaction primary-key indexes support bounded reads. Actor search uses the existing `lower(people.name)` trigram index. No new PostgreSQL extension is required.

Reactions use actual PostgreSQL account/suggestion row locks and transactions. PUT sets the desired reaction state, making retries idempotent. The browser toggles an active reaction to zero. Counts derive from source reactions, so account-deletion cascades cannot leave stale counters.

## REST API

Under `/api/v1/dream-cast`:
- `GET /movies/{movie_id}` — anonymous read, sort, page size 1–20 (default 3), opaque snapshot cursor.
- `POST /movies/{movie_id}` — authenticated submission.
- `GET /people?q=...` — bounded autocomplete with profile/disambiguation fields.
- `GET /me`, `PUT /me` — private public-nickname settings.
- `PUT /suggestions/{id}`, `DELETE /suggestions/{id}` — author-only changes.
- `PUT /suggestions/{id}/reaction` — value 1, -1 or 0; author self-votes rejected.
- `POST /suggestions/{id}/reports` — authenticated report.

Under `/api/v1/admin/dream-cast`:
- `GET` — search movie/nickname/role/actors, optional account ID and unresolved-report filter, bounded ID pagination.
- `GET /users/{user_id}/activity` — submission/report/reaction totals and latest 50 active reactions.
- `PUT /{id}` — hide/restore, resolve reports, suspend/reinstate Dream Cast participation; suspension resets public nickname. Uses the existing administrator audit log.

## UI and security

Dream Cast sits beside Cast/Crew, loads after the existing movie request, and has independent errors/loading. Three submissions appear initially; View More requests bounded additional pages, Show Less refreshes the preview. Matching loaded proposals share one actor card while retaining each attribution, explanation and independent votes. Canonical and text-only actor identities remain distinct. Rankings and duplicate behavior are documented in the design contract.

The inline form supports cast prefill, manual missing/uncredited roles, actor autocomplete, validated text-only actors, 500-character explanation and configurable public nickname. Editing the casting identity resets reactions; explanation-only edits retain them. Confirmation precedes deletion. Voting updates optimistically and rolls back failed requests. Anonymous visitors can browse and follow a login link returning to the movie.

Existing session validation, active-account checks, ownership checks, same-origin protection and administrator permissions are reused. Per-account and IP limits cover writes/votes/reports/nicknames; public search/snapshot creation is limited. Unknown fields are rejected. Text is normalized and validated; React escapes displayed strings. Public serializers omit account IDs/emails/private names; pseudonyms use a secret-key HMAC. All Dream Cast responses have private/no-store caching. Hidden movies remain inaccessible under the existing safety policy. Reports and admin audit records support contextual abuse review; the baseline offensive-name filter is intentionally not claimed to detect every language or evasion.

No SEO metadata, canonical tags, robots/sitemap logic or indexing eligibility was changed. Movie JSON-LD still contains only actual cast members.

## Verification

- Final feature backend suite: **23 passed**. Earlier combined backend/auth/movie regression suite: **86 passed** (before three additional feature cases were added).
- Final frontend feature/admin/movie/application suite: **62 passed**.
- Production-bundle Edge QA: **11 checks passed**, including 320/390/768/1440 px overflow and touch targets, duplicate attribution, actor selection, missing role entry, anonymous reading, live vote switching, rollback, pagination and actual-cast JSON-LD. No page errors; all external browser requests blocked and API responses synthetic.
- Real disposable PostgreSQL 16: **9 checks passed**. Migration upgrade/downgrade/re-upgrade; eight simultaneous same-account votes; eight distinct voters; concurrent switch/removal; concurrent duplicate submissions (one 201, seven 409); account-deletion cascades; 3,002-submission pagination. First snapshot page approximately **31 ms** in this local fixture, not a production performance guarantee.
- `npm run build -- --outDir ../output/dream-cast-dist`: passed.
- Existing production Dockerfile build: passed, local image `otttracker-dream-cast-local:20261014`. The initial network-disabled attempt could not install uncached dependencies; the normal build succeeded. The image was not started or deployed and includes the existing working-tree state, so it is build evidence rather than a scoped release artifact.
- Existing FastAPI/Starlette deprecation warnings and React Router build directives remain; no dependency changes were needed.

Evidence: `output/dream-cast-postgres-results.json`, `output/dream-cast-browser/results.json`, and screenshots in `output/dream-cast-browser/`. Re-run PostgreSQL verification only against a new empty tmpfs QA service on port 55458: `python -m scripts.dream_cast_postgres_qa`; it refuses an existing schema. Browser QA expects the local production preview on port 5286.

## Deployment and rollback plan — requires explicit approval

1. Reconcile a scoped release from this dirty working tree. Confirm current production image/container identities, environment hashes, mount/network topology, actual Alembic revision and backups through the existing release gates. Historical deployment notes are evidence of hazards, not a claim about current state.
2. Verify a restorable backup and approved rollback image references. If production is not at `c12a2026merge`, stop and review the intervening migration path separately.
3. Apply only the approved additive target `c13a2026dream`; do not use an unchecked `upgrade head`. The existing Dockerfile startup command automatically runs `alembic upgrade head`, so a controlled release must account for that before starting a new API image.
4. Release the scoped backend before the scoped frontend, using the established controlled release mechanism with explicit authorization. Do not recreate PostgreSQL/Redis, alter volumes or replace the database. Check anonymous detail/SEO, account writes, admin moderation, snapshots, rate limits and production query plans after rollout.
5. Monitor snapshot row count/storage and endpoint latency. Ordering IDs are generated server-side once per snapshot; only bounded entries reach the client. Snapshots are pruned when fresh snapshots are requested. Ranking changes appear on refresh; cursors expire after 15 minutes.
6. Prefer rolling application images back while retaining the additive tables and Dream Cast data. Schema downgrade to `c12a2026merge` drops the five feature tables and loses community data; perform it only with separate explicit approval after exporting/retaining that data. No rollback operation has been performed against production.
