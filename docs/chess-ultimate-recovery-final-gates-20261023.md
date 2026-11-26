# Chess Ultimate recovery final safety gates — 23 October 2026

**Final recommendation: NO-GO for production recovery.** A fresh intent-only journal and targeted safety evidence are prepared. The existing bare78 rollback fails uncached-client safety; production privacy/ad containment and maintenance coordination remain unqualified. No execution authorization is requested.

No production deployment/recovery/restart, application database write/migration, authentication change, cache purge, ad activation or release-hold removal occurred. Only local artifacts and loopback QA were used. The qualified Chess image/source and original Journey candidates were not changed.

## 1. Recovery journal

New local journal: `ops/chess-ultimate-recovery-final-gates-20261023/recovery-intent.sqlite`. It reuses the existing `release_journal.Journal` and shared `frontend_execution.Executor`, with FULL synchronous local SQLite commits. No competing journal or production mutation implementation was introduced; historical journals and authorizations were not reused or overwritten. No off-host or whole-host-loss journal durability is claimed.

Bindings in `plan.json` include:

- Exact observed frontend container `e70a9466133e92160218c1acac807a3a8b9bf0567ede5fd8260a06b62131d262` and immutable before image **`sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`**.
- Forward image **`sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`**, locally available and equal to the previously qualified target. Its 314-file result is preserved, not rerun.
- Candidate fallback exact78, explicitly blocked by the failed client-safety gate; not mislabeled approved.
- Root Compose/.env hashes, canonical resolved Compose/service hashes (no secret values retained), actual Nginx hash, protected tunnel-config hash and sanitized ingress, existing holds, nine-container preflight snapshot, original procedures/overrides and journal implementation hashes.
- Target active index/Chess graph, manifest verification, protected-container checks, minimum 180-second monitoring and unknown-outcome handling criteria.

**Journal intent completeness/binding: PASS. Execution admission: blocked as required.** Fresh read-only observation exactly matches before identity. Generic journal reconciliation reports `RESUME_ONLY_WITH_AUTHORIZATION`, with `automaticMutation:false`; that generic result does not waive application mandatory gates. The read-only adapter additionally refuses preparation while `executionEnabled:false` or any mandatory gate fails. State remains **NOT_STARTED**, not PREPARED/STARTED/COMPLETED. There is no deploy verb/mutation adapter for this intent.

Six targeted shared-journal tests pass: unchanged bindings, nonauthorized/nonprepared intent, blocked prepare, identity drift halt, control-plane outage halt, and refusal to mark success from command exit or wrong artifact. Initial local test invocation failed because the helper filename `inspect.py` shadowed Python's standard module; it was renamed `readonly_snapshot.py`, failed log retained, all six tests rerun successfully. No production mutation occurred during that failure.

**Production entrypoint integration: UNQUALIFIED.** The original entrypoint still binds the completed operation and historical919 fallback. Before any execution-ready release, adapt the existing integration to a fresh reviewed operation/paths/approved fallback without overwriting this sealed evidence, then rerun eight crash interruptions, 28 TCP-closed recovery checks and full operational gate. Those are not repeated here or represented as newly passing because no production-capable integration changed. Local intent preparation is not deployment authorization.

## 2. Rollback and client assets

Image availability and immutable identifiers: **PASS** for forwardd53, observed78 and historical919. Availability is not fallback approval. No mutable tag is used as the selected recovery or fallback identity.

Targeted loopback manifest-serving tests use frozen bytes; old index comes from the recorded current origin and all 74 old non-index assets are selected from identical retained target files. The model serves the selected frontend graph and returns 404 for absent assets. It is not a production Nginx, Cloudflare or full game-server emulation.

Observed results:

- **74/74 old non-index assets** return200 with identical bytes from targetd53. Forward retains old-client asset coverage.
- Restoring old index returns its exact recorded hash and old Chess chunk returns200: **old graph selection restored** in isolation. No full old-game behavior regression is claimed.
- Target Chess chunk returns200 on target; after selecting bare78, an uncached/reloaded request returns **404**.
- A browser warmed with target chunk returns **200 from cache after rollback**; forcing reload returns404. This demonstrates cache can mask a broken fallback. The test does not assume every browser has warmed every lazy chunk.
- Prior manifest comparison identifies **239 newer files absent from78**. Preserving the old index alone does not preserve open Ultimate clients or all cached graph paths.

**Bare78 rollback client safety: FAIL. Approved rollback readiness: UNQUALIFIED.** Historical919 is not a substitute without equivalent review. To close: qualify an immutable fallback retaining required assets with its intended active old index, or explicitly approve and qualify a coordinated drained-client/reload strategy. Neither a new fallback image nor a production asset mount/rewrite was created. Do not alter d53, rely on cache luck, purge production caches or terminate games to pass this gate.

### Browser/Cloudflare cache observations

Fresh public apex/www page responses match direct old origin; www308 to apex, final200, HTML CF DYNAMIC. Old entry/chunk200, target entry/chunk404 at origin and edge. Old entry sample is CF **HIT**, `Cache-Control:max-age=14400`, age5834 seconds on both domains. Those cached old bytes match origin. This is not evidence an absent target asset will always remain cached or that every edge/browser is warm. Static origin location has file-existence `try_files ... =404`; no explicit static expiry is configured there. Local cache model is qualified only for the observed warm-versus-reload failure, not all Cloudflare rules. Authenticated global Cloudflare configuration review remains unavailable; no cache purge was performed or proposed as a solution.

## 3. Privacy, consent and advertising

Nine new isolated loader comparisons (three consent states × three frozen frontends) observed:

- Current78: Google loader attempted with analytics denied; advertising loader attempted with saved advertising grant.
- Recoveryd53: same tested loader outcomes as78. Exact-image recovery is **not** the later Journey privacy/consent implementation.
- Journey: Google loader absent when analytics denied, present when granted; ad loader absent in all three tested cases.

All third-party routes were inert stubs or aborted; **zero vendor requests forwarded**, no downloaded ad code executed and no advertising activated. This is loader behavior, not proof of GA processing/receipt or a repeat of the successful GA4 matrix. Privacy text for each comparison is retained in `isolated-results.json`; legacy text includes broad aggregated/no-identifiers assurances and revocation wording, whereas the prepared Journey notices reflect later scoped disclosures. Legal accuracy/controller decisions are not certified here.

Both forwardd53 and bare78 fallback can restore legacy behavior relative to Journey. A saved ad grant plus compiled publisher ID can load AdSense despite an empty placement slot. No Journey/Grow loader was introduced. Neither legacy image satisfies a blanket claim of disabled advertising or no third-party requests before analytics consent.

`CONTAINMENT.md` provides an explicit proposal and limitations. An additional restrictive response CSP was tested only on loopback new documents: script/connect limited to self, frame limited to self and existing YouTube-nocookie, object none and base self. Both legacy images with saved analytics/ad grants produce browser CSP violations blocking Google/AdSense loaders; **zero vendor requests reach route interception**, and privacy UI renders. This is a local proof, not a production policy change or a complete containment sign-off.

**Local new-document containment proof: PASS. Production containment: UNQUALIFIED.** Requires owner-approved notices/analytics impact, exact response enforcement for forward AND fallback, game/WebSocket/embed/media compatibility, edge-header verification and treatment of already-open tabs. New headers cannot retroactively stop scripts already running or retract dispatched traffic. No safe claim covers all existing documents yet. Current production CSP was not weakened, modified or replaced; no unknown domain was whitelisted.

Do not bundle Journey, rebuildd53, edit visitor consent or silently alter production CSP to close this gap. A separately reviewed hardening/configuration candidate would change assumptions and require targeted requalification.

## 4. Maintenance coordination

**UNQUALIFIED**: recovery operator, rollback operator, exact SGT start/end, current game drain/notification handling, hold-owner acknowledgements and competing-release confirmation are not supplied. Historical October Chess approval/hold is not current recovery approval. The auth coordination document remains evidence of unknown owners/window and preserved holds, not a reason to prevent these isolated checks.

`APPROVAL-CHECKLIST.md` lists exact required human fields and acknowledgements for Chess/Games, Authentication, OTT corrections, Journey and Instagram, plus backup acceptance and rollback/containment decisions. No names, times, contacts, approvals or acknowledgements were invented, no other workstream was messaged/interrupted and no maintenance window was booked.

The preceding zero-room snapshot is historical point-in-time evidence only. This task did not join/create/delete a room or claim no connected clients. Before a future window, obtain current read-only room/connection evidence and operator confirmation of no active match impact over the agreed interval; never force interruption to satisfy the gate.

## 5. Gate decisions

- Qualified target identity/availability and preservation of prior **314/314 image files, 24 layouts, 38 animation samples**: **PASS**, carried forward; no source/image change detected and those tests not repeated.
- Nine production container identity/image/config/mount/start/health/restart comparison: **PASS**, zero drift during this task.
- Current Nginx and local Cloudflare routing unchanged from reconciliation: **PASS**. Nginx SHA `2b0f3c484c1cf14acd249962c5f7901c9cfc3a83f4933886892da40e86a7b8c4`; tunnel config hash matches prior receipt. This is not a global Cloudflare account audit.
- Fresh bound intent-only journal/read-only validation: **PASS**; NOT_STARTED and disabled.
- Recovery-capable entrypoint/crash qualification for new operation: **UNQUALIFIED**.
- Immutable fallback availability: **PASS**; bare78 uncached-client safety: **FAIL**; approved complete fallback: **UNQUALIFIED**.
- Tested legacy privacy/ad loader comparison: **PASS as investigation**; no-unapproved-ad production containment: **UNQUALIFIED**, legacy permissive behavior confirmed.
- Restrictive new-document local containment test: **PASS within scope**; existing-tab/full Games/edge policy qualification: **UNQUALIFIED**.
- Recovery/rollback ownership, maintenance timing, live-match handling and workstream acknowledgements: **UNQUALIFIED**.
- Existing backup bytes/historical restore: prior evidence preserved, not repeated; current operational acceptance/off-host recovery coverage: **UNQUALIFIED**. No database restore belongs in frontend rollback.
- Journey preservation: **PASS**, all 769/394/796/16-file inventories unchanged; GA4 **10/10 pageviews,20/20 steps,41/41 payload checks** preserved and not repeated.
- QA closure: **PASS**, loopback servers and browsers closed in finally blocks; no QA containers/networks/images were created in this task.

## 6. Exact next preflight requirements

Before changing the local intent into an execution-capable release:

1. Resolve the failed fallback strategy, approve containment/client-transition policy and qualify all changed assumptions in isolation.
2. Complete human coordination checklist without releasing unrelated holds; confirm a current exclusive SGT window and noninterruption of games.
3. Bind a new reviewed production integration using the same qualified journal/executor, exact image pair/current identity/config/routing/holds, approved fallback and verification/monitoring criteria. Requalify crash/unknown-outcome and full operational safety gates.
4. Immediately before any separately authorized execution, recheck nine protected identities/config/mounts; exact source/config/routing hashes and image availability; current public graph; accepted backup coverage; active games/conflicts; hold expiry and explicit scoped approval. Stop on any mismatch, unknown outcome or failed gate. Never manually bypass the journal with Compose.
5. Persist and verify durable operation intent before Compose. Use frontend only, no dependencies/build/pull; no API/database/Redis/media changes. Verify target active graph/manifest, origin/apex/www behavior and protected identities; monitor at least180 seconds. Treat control-plane loss as UNKNOWN and reconcile before retry. Rollback only to an approved qualified fallback via the same operation machinery, with containment preserved and no database restore.

Prior `COMMANDS.md` remains blocked review material and is not upgraded to execution-ready by this report. The new intent deliberately cannot deploy. **Final NO-GO remains.** Next work is local fallback/containment/integration qualification plus human coordination decisions, not a request for production execution authorization.

## 7. Changed files and evidence

Only this report and new `ops/chess-ultimate-recovery-final-gates-20261023/` files were created: sanitized snapshots/routing/config, holds/plan/SQLite journal, local preparation/read-only helpers, six-test evidence including initial failure, loopback browser asset/cache/privacy/containment evidence, coordination and containment procedures, public comparison and preservation evidence. `changed-file-inventory.json` records exact file paths/hashes, excluding itself.

No production frontend source/image, original journal, authentication/API, database/Redis/media, production Nginx/Cloudflare setting or Journey artifact was modified. All release holds remain in force.
