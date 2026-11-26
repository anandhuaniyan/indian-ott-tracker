# Farmstead — isolated frontend release and rollback plan

**PLAN ONLY. No production changes authorized or performed in this quality pass.**
No candidate image has been built or approved. This is not a claim of deployment readiness.

## Exact functional scope

The complete Farmstead upgrade needs these five runtime source files, not just the
three edited in the final accessibility pass:

- `frontend/src/games/FarmBuild.jsx` — existing Farmstead entry point.
- `frontend/src/games/Farmstead.jsx` — contracts UI, visuals, controls, announcements/focus.
- `frontend/src/games/FarmArt.jsx` — original SVG artwork/icons.
- `frontend/src/games/farmstead.js` — existing eight-contract local rules/persistence.
- `frontend/src/games/farmstead.css` — scoped visuals, responsive layout, accessibility.

Source copies and SHA-256 hashes are prepared under
`ops/farmstead-quality-20261015/source/` and `source-manifest.json`.
They are **review inputs, not deployable assets or an approved image**.
QA scripts, tests, reports, recordings, and browser fixtures are not runtime payload.

There are no backend, worker, beat, Redis, PostgreSQL, migration, catalogue, dependency,
SEO, authentication, or canonical Compose changes required by these five files.

## Gate A — approval and fresh production identity

Obtain explicit user approval before any production mutation. First perform a fresh,
read-only identity/topology check against the latest reviewed production baseline.
Do not assume that historical image IDs, container IDs, revisions, or saved release
overrides from earlier Chess/Dream Cast releases still identify current production.

Important local finding: `scripts/safe-production-deploy.ps1` still hard-codes
`f1a4c8d20501`, a historical revision. It was read, not run or modified. Do not use
that stale gate as proof of current safety, weaken it, or silently update its baseline.
Use a separately reviewed current-production precheck; if none is available, STOP
and request approval for baseline reconciliation before deployment.

Verify a single original Compose project, expected frontend/API/worker identities,
unchanged database volume/system identity/revision, protected services, network aliases,
restart counts, and absence of competing deploy/rebuild activity. Save sanitized
evidence and all current immutable image IDs. Never print environment secrets.

## Gate B — frozen reconciliation and isolated candidate

1. Freeze the **then-current deployed frontend** source/artifact baseline in a separate
   task-owned directory. Preserve its nginx/CSP, SEO, Dream Cast and any other newer
   production changes. Do not reset or package the current dirty working tree.
2. Reconcile only the five reviewed Farm files into that baseline. If baseline source,
   shared engine interfaces, styling order, or asset graph cannot be proven compatible,
   STOP. Do not guess a list of hashed assets or copy only a Farm chunk into production.
3. Build an isolated frontend candidate from the frozen context. Retain the original
   runtime configuration. Generate full output/asset-graph hashes; verify all imports,
   stylesheet ordering, cache behavior and all untouched files against the baseline.
   The local `tmp/*/production-dist` builds contain unrelated pre-existing working-tree
   code and are **not** production release candidates.
4. Re-run tests and local candidate browser checks, including production-equivalent
   nginx/CSP, cold navigation, reloads, original editions, and representative other
   routes. Complete Android Chrome/iPhone Safari checks or explicitly obtain approval
   acknowledging the pending physical sign-off.
5. Record the exact immutable candidate image ID and the currently running immutable
   frontend rollback image ID. Verify both images exist before any service replacement.

## Gate C — frontend-only execution, after separate approval

Use only the established canonical project `indian-ott-tracker` and its reviewed,
current Compose file chain. Create a scoped override containing only the frontend's
approved immutable image, `build: !reset null`, and `pull_policy: never`.
Prepare a matching rollback override with the freshly recorded prior image.
Validate that the merged plan changes only the frontend image; preserve environment,
ports, mounts, networks, nginx configuration and all other services exactly.

After those gates pass, the approved operator's command shape is:

```powershell
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker <EXACT_REVIEWED_FILE_CHAIN> -f <APPROVED_FRONTEND_OVERRIDE> up -d --no-deps --no-build --pull never frontend
```

This is deliberately a **non-executable template** until the exact reviewed files,
image IDs and approval are attached. No command above was executed in this task.
Do not run migrations, recreate dependencies, start another stack, prune, flush data,
restart workers, change Cloudflare, or use `compose down`.

## Verification and rollback

Immediately verify frontend image/container identity and nginx configuration/health,
public routes, Farmstead selection/graphics/controls/announcements, Classic/Remix/Daily,
catalogue preservation, desktop navigation, viewport containment and unchanged protected
service identities/restarts. Use intercepted/local fixtures for mutations; do not submit
production scores, use real users, send notifications, or write production test data.
Observe at least ten minutes for unexpected frontend errors/5xx and restarts.

If release-related failures occur, replace only frontend using the **same validated
file chain** and the pre-recorded rollback override:

```powershell
docker compose --project-directory C:\Users\anadh\Development\indian-ott-tracker -p indian-ott-tracker <EXACT_REVIEWED_FILE_CHAIN> -f <RECORDED_ROLLBACK_OVERRIDE> up -d --no-deps --no-build --pull never frontend
```

Re-verify prior immutable image, nginx, routes, logs and protected service identities.
No database restore/downgrade is necessary or appropriate for this frontend-only change.
Retain previous assets/image until the rollback window closes; do not prune them.

## Approval status

- Production deployment: **NOT AUTHORIZED by this quality-pass request**.
- Production changes performed: **NONE**.
- Source review payload: prepared; immutable hashes included.
- Deployable candidate/current rollback image IDs: **NOT RECORDED; fresh gates required**.
- Physical Android/iPhone: user has both devices; actual results still **PENDING**.
