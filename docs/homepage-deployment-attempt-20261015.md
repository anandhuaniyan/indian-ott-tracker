# Homepage deployment attempt — stopped at preflight

> CLOSED / OBSOLETE — 2026-10-16: historical attempt only. All homepage candidates and deployment/rollback instructions in this report are obsolete for current production. See [incident closure and poster recovery plan](homepage-closure-poster-recovery-20261016.md). Do not resume this attempt.

The user authorized deployment subject to stopping if any preflight check failed. No production deployment occurred.

## Checks completed

- Git base: `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. The working tree contains unrelated changes; it was not used wholesale.
- Correct production Compose project `indian-ott-tracker`, expected eight-file overlay chain, exact Dream Cast images, seven expected running services, schema `c13a2026dream`, and resource isolation passed. No competing deployment process was found.
- Candidate release: `homepage-20261015-225200ed6774`, derived from exact current production images. It changes only the approved homepage query functions, Card, Rail accessibility and carousel CSS. A revision label records the Git base; the content scope hash identifies the uncommitted scoped release.
- Candidate API preserves 340 existing files and the c13 read-only startup launcher; only `app/api/v1/public.py` changes. Frontend preserves 257 original non-index assets, nginx configuration, existing features and dependencies. Added module copies point to the scoped Card/Rail changes, with original assets retained for cache compatibility.
- Actual isolated Compose container inspection confirmed semantic equality for all 79 API and six frontend environment variables. Credential values were not exported or printed.
- Exact production-derived candidate API: **35 backend tests passed**. Approved frontend source tests: **49 passed**.

## Failed preflight and stop

The extra read-only database evidence checker failed at its final count query because its SQL incorrectly referenced `ott_availabilities`. This is a checker defect, not evidence that the production schema is wrong. PostgreSQL rejected that SELECT inside an explicitly READ ONLY transaction. The separate checker process exited; it never patched the live serving process, wrote a container file, or committed a database change.

The checker was corrected locally to use `s.query(p.OttAvailability).count()`, avoiding a guessed physical table name. It was not rerun and deployment was not attempted, honoring the instruction to stop if preflight fails. The existing `qualified.json` certifies only image/environment qualification, not a complete deployment GO.

## Images retained

Current production/rollback API: `sha256:2ed572318ced7da1d6677bdc9a2b1dc7511f7fb5cb7f02e3465b473c831e1f26`.

Current production/rollback frontend: `sha256:1442e3b52cd0bcaaa81a2cbebac521dcc6f0ab0dc785fede96b3b7fd395493fa`.

Locally built candidate API: `sha256:a0934ba4e29d578a915a9f8caa1ccc5a4fe5a3e12cf2e9506e1906d4c13be052`.

Locally built candidate frontend: `sha256:60be9928de7e591e2d300384764dc97d604647ac0f6d64209cd6405a6fa0c752`.

Only offline qualification containers were created and removed. API/frontend were not replaced; PostgreSQL, Redis, worker, beat, tunnel, Discord and unrelated services were not restarted. No production migrations, imports, data changes, network/volume recreation or rollback occurred.

## Remaining work

Resume only after authorization following this preflight stop: rerun the corrected read-only checker, complete browser checks against the exact candidate, bind final preflight and executable service-only deployment/rollback guards to fresh state, deploy API/frontend, perform public verification and monitor for at least ten minutes. No post-deployment monitoring or resolution claim is made because nothing was deployed. The homepage regression remains live.

Evidence is retained in `ops/homepage-release-20261015/`: `baseline.json`, `candidate.json`, `api-scoped.diff`, `backend-tests.txt`, `qualified.json`, immutable-image Compose overlays and `preflight-failure.json`.
