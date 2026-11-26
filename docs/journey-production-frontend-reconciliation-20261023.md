# Journey production frontend reconciliation — 23 October 2026 (SGT)

**Confirmed: the public site is serving the older origin image and older active Chess graph, rather than the recorded Chess Ultimate release. This is a genuine frontend version regression at the origin, not an image-ID-versus-bundle-hash mistake or a cache-only discrepancy.** The current configuration explains how the old image is selected; the exact initiating command/operator/restore event remains unknown.

No recovery was executed. No container was replaced/restarted, no cache purge, database write/migration, authentication change, media operation, live advertising activation or Web Series development occurred. All existing holds remain untouched. Journey deployment and production recovery execution remain **NO-GO** pending the separate decisions below.

## 1. Actual current version and fingerprint meaning

Current frontend container `indian-ott-tracker-frontend-1`:

- Container ID: `e70a9466133e92160218c1acac807a3a8b9bf0567ede5fd8260a06b62131d262`.
- Docker `.Image` / image `.Id`: **`sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`**.
- Configured image reference: **`indian-ott-tracker-frontend`**, implicitly latest. That local latest tag points to 78b0; the historical `selection-baseline-20261018` tag points to the same image.
- Created **23 October 2026, 10:45:56 SGT**; started **10:46:14 SGT**. Running/healthy, zero container restarts at inspection.
- The image itself was created on 15 October UTC (16 October SGT), before the later qualified Chess releases. The newer container start time does not make its image/features newer.

Thus **78b0 is a Docker image identifier from inspect metadata**. Its value also appears in recorded RepoDigests, which were inspected separately. It is not a Git commit, container ID, Vite filename hash or the SHA-256 of a JS file. Both compared images lack a Git-revision label; no complete production Git revision is invented.

Correct equivalent comparisons:

- Docker image ID **78b0…** versus qualified Docker image ID **d53c…**.
- Current index SHA-256 **`dea32f6a0301f75b314cc7473571d6227361602dff488aaa25b5516ee3109014`** versus qualified index **`285a17372107aec4610a46b0bf1252f9810bfb690c2bebf0138085c4828eb1dc`**.
- Current active entry `/assets/index-aC5Pnc_0.js`, SHA-256 **`afb1f8393fa00476ee99ebdc1a2292f962faaed719131ecd76190dfbc77ab7a9`**, versus qualified `/assets/index-iDPexY3M.js`, SHA-256 **`d4e315075ac5067caa72f9b9c699629a06200a70e11b9732e086cb93d83294f2`**.

`origin-inspection.json` records these values, sanitized Compose/image/container metadata, network/mount information and the Docker endpoint identity (desktop-linux). No environment values, tunnel token or credential-file contents were retained.

## 2. Qualified Chess baseline and chronology

`ops/chess-production-execution-20261022/FINAL-DEPLOYMENT-REPORT.md` records the successful **22 October** Chess Ultimate deployment:

- Image **`sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`**.
- Container `2b1916a56a257438b958bef7f30529110efb1a0a8d79392a9997beadb2370ac1`, started 22 October at 13:04:09 SGT.
- Public entry, Chess/supporting assets and animation/mobile/functionality acceptance were bound to that image. These are historical qualified results, not tests repeated here.

`ops/chess-selection-release-20261018/FINAL-REPORT.md` identifies 78b0 as its **pre-selection baseline**, followed by the 4d0f selection release. The 22 October d53 Ultimate image is later in that recorded release history. Earlier follow-up wording calling 78b0 a “newer release” was unsupported and is corrected by this chronology.

The current container differs in both identity and immutable image from the qualified deployment. This cannot be explained by merely restarting the same d53 container. It is consistent with replacement/restoration to an older image; **a formal approved rollback command or a particular operator is not established**.

The extracted d53 image evidence has **314 static files**; every file reverified against its frozen manifest with zero mismatches. Both d53 and 78b0 images are locally available. The original October authorization/journal receipt is evidence of that completed operation, not authorization for a new recovery.

## 3. Serving path: Compose → tunnel → Nginx → public site

### Docker Compose image selection

Current container labels list only:

`C:\Users\anadh\Development\indian-ott-tracker\docker-compose.yml`

The resolved base service specifies a frontend **build context but no immutable image pin**. Its implicit project image is `indian-ott-tracker-frontend`, and the current container's Config.Image explicitly uses that reference. The tag resolves to **78b0**.

The qualified release instead uses `ops/chess-ultimate-release-20261021/release.override.yml`, which pins **d53** with pull policy never. That override is **not present in the current container's config_files labels**. The existing rollback override pins **919f…**, which is another historical baseline and is not automatically approved for this recovery.

**Confirmed proximate cause:** the currently selected origin reference is the old mutable/default project image under base-Compose configuration, rather than the qualified release's digest override. A future unqualified base-Compose recreation can select that old tag again. Ordinary process restart does not change a container's immutable image; this is a replacement/configuration-selection issue.

**Not established:** the initiating shell command, whether it was a deliberate rollback, a restore, automation or another action, and who initiated it. The bounded Docker event query retained 36 recent health/inspection exec events, not the relevant create/remove/deploy event. Event retention limits prevent attributing the replacement. Current labels and timestamps do not identify a person or prove the historical command line.

### Nginx/static filesystem

Nginx serves `root /usr/share/nginx/html` and ordinary public routes use the SPA index. Static assets use file existence checks; API/media and crawler rendering remain separate proxy routes. There is **no frontend bind/volume mount** overriding static content. `docker diff` reports **no static-directory writable-layer changes**.

Current container: **75 static files**. Against the qualified 314-file manifest, the only differing file among those 75 is **index.html**; 239 qualified files are absent. The older 74 assets intentionally remain within the qualified image to support cached clients.

This is not evidence of a stale file overlay in a d53 container: the running image is 78b0, and its old index/graph is what it contains. Nginx configuration matches the established configuration SHA-256 **`2b0f3c484c1cf14acd249962c5f7901c9cfc3a83f4933886892da40e86a7b8c4`**; no routing/CSP change was made.

### Cloudflare tunnel

The read-only mounted local cloudflared configuration routes **both otttracker.in and www.otttracker.in to `http://frontend:80`**, followed by a 404 catchall. Frontend/cloudflared share `indian_ott_network`; frontend has alias `frontend`, with **no other container sharing that alias on this network**. The configuration references a credential file; its contents were not read or exposed.

Cloudflared is configured with a local config argument, not a token-based remote ingress argument. The retained log sample did not provide an updated-remote-config receipt; the local mounted config, network aliases and matching public bytes provide the routing evidence. No authenticated Cloudflare account/other-host connector inventory was available, so global exclusivity of every possible connector is not claimed.

### Apex/www public and direct-origin checks

For `/`, `/games/chess` and `/privacy`:

- Apex returned **200**; www returned **308 to the matching apex path**, then 200.
- All six final public HTML bodies exactly match direct loopback Nginx response bytes.
- HTML responses reported **CF-Cache-Status: DYNAMIC**.
- Both domains' active entry and Chess chunk returned 200 and match direct-origin SHA-256 values.
- Both domains' qualified d53 entry and Chess chunk returned **404**, as did direct origin. Edge headers included expired/miss cache states in these samples; no old cached qualified asset was mistaken for the active graph.

No cache-busting query, cache purge, service-worker interaction, script execution, consent grant or browser analytics session was used. These were read-only raw HTML/asset GETs with ordinary user-agent responses.

**Cache-only explanation is ruled out for the sampled discrepancy:** origin itself selects the old image/index and lacks the qualified active assets. Purging Cloudflare would not change `.Image`, repin Compose or restore missing origin files. Caching may still exist generally; no blanket claim about all Cloudflare rules is made.

## 4. Actual active Chess implementation

Current active entry selects:

`/assets/Chess-Bgj5RVeg.js` — SHA-256 **`8c465cdd9d89e1d8845f21c6339121e417387691210b36896f6f408cc0e7983d`**.

Qualified Ultimate entry selects:

`/assets/Chess-CloAJdD9.js` — SHA-256 **`4294727432947becc1c33e028addd196b613d5bd8bbf0c5f787d0682c38c4a5c`**.

The current active Chess code lacks the qualified notation/move-list/“View move”/board-tools signatures and still contains the older `chess-destinations` selection UI. The qualified active module contains those Ultimate presentation/review signatures and omits that older selection-row signature. Public byte checks bind the older module to the served page; the qualified module is missing at both origin and edge.

**The qualified Chess Ultimate graph is not active on the sampled public site.** This is artifact/implementation evidence, not a claim that every Chess action is broken. No live match was joined, created, terminated or modified; no full multiplayer/physical-device acceptance was run in production.

Important comparison trap: the old `Chess-Bgj5RVeg.js` hash also matches an entry in the d53 manifest because that image retained old assets. **Membership in a qualified image's retained-file list does not mean that old file is its active Ultimate implementation.** The active index/dependency graph and binding public hashes are decisive.

## 5. Journey candidate compatibility

The original candidates were not changed. Fresh preservation checks found zero mismatches across inventories of **769 original, 394 privacy, 796 final and 16 owner-correction files**, and the frozen **76-file build**. Eight authentication backend source hashes are unchanged.

- **Chess/Games preservation at the recorded d53 baseline — PASS evidence carried forward:** 174 protected Games/Auth/Instagram source files matched d53 source; 103 relevant Chess tests and other qualified layout/timing evidence are retained. No new tests were run just to repeat that result.
- **Direct Journey-only scope against actual 78b0 — UNQUALIFIED:** the reviewed 24-file frontend diff is relative to d53, not the currently active older image. Deploying that candidate now would also restore/change intervening frontend/Chess features, so it cannot be represented as a Journey-only change to 78b0.
- **Authentication/backend contract preservation:** candidate has no backend/authentication implementation or migration. Current API image remains **`sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`**, consistent with the qualified release evidence. There are no API Python/JSON writable-layer changes and no mounted application source (only media/private uploads). This supports unchanged image-defined contracts; it is not a new authenticated session/security test or database-state verification.
- **No data change:** recovery/Journey preparation requires no database or media payload here. No schema query/migration or data write was performed. Games, Instagram and OTT correction records were untouched; their currently running end-to-end features were not comprehensively retested.
- **Consent/GA4 — intact:** 10 intended/10 observed pageviews, 20/20 steps and 41/41 payload checks remain preserved, with collector traffic intercepted. Source, account assumptions and frozen test inputs were not changed by this investigation; the tests were not repeated. Actual receipt, authenticated saved settings and qualifying traffic remain separate unresolved evidence gates.
- **Advertising — candidate remains hard-disabled:** no Journey/Grow/AdSense loader was added or enabled. Recovery targets/current production retain conditional legacy advertising code; do not confuse candidate guarantees with recovery-image behavior.

The fresh 76-file candidate build is **not a packaged replacement for a 314-file deployed image**. Future packaging must qualify retention of required earlier assets for open/cached clients, or an explicitly approved client-transition strategy. Exact d53 recovery already contains the current image's 74 old non-index assets; rollback to bare 78b0 would discard 239 newer files and could break open Ultimate clients. Artifact presence alone is not full session compatibility.

## 6. Recovery proposal — separate approval required

`recovery-proposal.json` is a **non-executable proposal**, not a bound/authorized deployment operation.

### Proposed direction

If the owner confirms that the successfully deployed Ultimate release remains the desired approved state, use **exact existing d53 image** as the recovery candidate, **separately from Journey**. Do not rebuild frontend source from the dirty checkout and do not bundle authentication, database, media or Journey changes. Both current and target images are available, but historical qualification must be reconciled with current operational conditions.

### Required preconditions/approvals

1. Accountable owner confirms desired release state and coordinates the unexplained replacement with existing release owners/holds. Do not interrupt matches or other workstreams or infer a maintenance window.
2. Review 78b0→d53 feature/asset graph differences and current API compatibility. Validate exact target and prospective rollback in isolation, including client asset retention, Chess acceptance and legacy analytics/ad behavior. Do not repeat unrelated authentication recovery tests.
3. Approve a fallback image/strategy. Restoring current 78b0 could restore the observed pre-recovery state, but also retains missing Ultimate behavior, old tracking/notices/conditional ads and lacks newer assets. Historical 919 fallback is **not automatically appropriate**. A separately qualified fallback artifact may be needed; none was built here.
4. Resolve privacy/ad containment before replacement. Neither an old image pin nor successful Chess tests guarantee no historical advertising grant activates legacy AdSense. If exact-image recovery cannot satisfy the required no-new-ad-activation policy, stop for a separately reviewed containment decision; do not silently change CSP/scripts or claim safety.
5. Bind a **fresh operation and explicit production authorization** to exact forward/fallback images, frontend-only scope, baseline fingerprints and maintenance/rollback responsibility. Use the existing qualified durable recovery-journal implementation and production entrypoint, persisting intent before Compose. Never overwrite the completed journal or reuse old approval, and never bypass failed preflight with manual Compose.
6. Approve digest pinning in every intended Compose/start/recovery path so a subsequent unqualified base-Compose recreation cannot return to the stale default tag. No production config pin was changed in this task.

No recovery command is authorized by this report. The prior executor uses a frontend-only override/no-dependencies/no-build/no-pull operation after journal/authorization gates; a new operation must be qualified before using it. No competing journal implementation was created.

### Monitoring and rollback procedure for a future approved operation

- Recheck exact current frontend, API, worker/database/Redis/tunnel identities/configuration and approved fallback availability immediately before intent/replacement. Stop on task-relevant drift.
- After replacement, verify image ID and all 314 reviewed target files, **active public entry/Chess graph**, apex/www redirects, HTTP health and protected-service preservation. Check ordinary home/Games/Chess/privacy responses; any anonymous-auth check must remain read-only and deny access as expected.
- Perform agreed public-static UI acceptance with API/WebSocket writes redirected to disposable fixtures: notation/history/promotion/motion/mobile/reconnect. Do not create or mutate a production room to prove frontend recovery.
- Monitor at least three minutes of bounded health/HTTP/5xx/restart samples plus a closing identity check, then extend only if symptoms warrant. Verify no unexpected analytics/ad behavior under the approved containment policy.
- On unknown/failed journal outcome, inspect actual image/health and reconcile durable state; do not declare success from process exit alone. On wrong hashes/graph, unhealthy frontend, sustained 5xx, broken approved Chess acceptance, unexpected restart or protected-service drift, execute **only the separately approved fallback** through the same journal. If fallback is unqualified/unavailable, stop and escalate rather than improvise broader service changes.
- No cache purge is proposed: correcting origin image selection is the necessary issue. Any measured remaining stale edge content after a future correction needs a separate narrow cache action approval.

## 7. Remaining Journey gates and next action

Investigation result is **confirmed origin version regression with a known image-selection configuration and an unknown replacement initiator**. This is not proof of an intentional authorized rollback and does not grant permission to repair it.

**Recovery execution/Journey frontend release remain NO-GO.** First obtain owner confirmation of the intended Chess state and approve the isolated exact-image/fallback qualification and prevention of mutable-tag recurrence. Production authorization must be separate and fresh after those gates pass. Do not turn the Journey release into an implicit recovery or revert unrelated work.

GA4 saved-account/ownership/competing-tag review and actual DebugView/Realtime receipt remain **UNQUALIFIED**. Qualifying traffic/geography, content originality/commercial image/metadata rights, privacy/controller/renewal/storage policy decisions and Journey approval/onboarding/CMP/CSP/private-route lifecycle remain open independently. Successful 10/10 local tracking is preserved and does not substitute for these decisions.

## 8. Evidence and safety closure

Evidence directory: `ops/journey-production-frontend-reconciliation-20261023/`.

- `origin-inspection.json` — sanitized Docker/Compose/image/active graph and bounded event evidence.
- `current-nginx.conf`, current index/entry/Chess copies — public frontend configuration/code, no tunnel credentials.
- `tunnel-routing.json` — sanitized local ingress and network aliases; no credential-file contents.
- `public-origin-comparison.json` — apex/www, direct origin, redirects, cache headers and hashes.
- `filesystem-comparison.json` — current 75-file and qualified 314-file comparison, writable-layer checks.
- `candidate-preservation.json` — original candidates/auth source/GA4 result preservation.
- `closing-readonly.json` — frontend, API and tunnel retained identity/image/start/restart/config fingerprints throughout this investigation; **zero changed protected containers** in this three-container comparison. This is not a global no-other-work claim.
- `recovery-proposal.json`, `decisions.json`, read-only helper scripts and the changed-file inventory.

Only this report and the new evidence directory were written. No disposable containers/services were started; no cleanup of other work was needed. Read-only Compose resolution kept environment/credential values out of evidence. All production holds remain in force. Stop after reporting; no deployment, recovery, cache purge or ad activation is authorized.
