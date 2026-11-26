# Chess Ultimate production recovery readiness — 23 October 2026 (SGT)

**Final decision: NO-GO for production recovery execution.** Exact-image integrity and isolated Chess compatibility pass. Recovery-specific journal binding, safe fallback/client handling, privacy/ad containment and current operational ownership/hold remain unresolved. No deployment or production restart/replacement was performed. Fresh explicit authorization is required after those gates pass; this report does not request bypassing them.

## 1. Confirmed regression and current production

The public origin still serves Docker image **`sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`**, configured as mutable `indian-ott-tracker-frontend` (implicit latest). This is a Docker image ID, not a JS hash or Git revision.

Container `e70a9466133e92160218c1acac807a3a8b9bf0567ede5fd8260a06b62131d262` was created **23 October 10:45:56 SGT** and started **10:46:14 SGT**. It is healthy with zero restarts at qualification. The older image was created 15 October UTC. Image age and container age are different facts.

Recorded successful Ultimate deployment: **22 October 13:04:09 SGT**, image **`sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`**, former container `2b1916a56a257438b958bef7f30529110efb1a0a8d79392a9997beadb2370ac1`. The new container and older immutable image establish a genuine origin version regression relative to that release; an approved rollback or its initiator is not established.

Fresh raw GET checks: six apex/www page comparisons for `/`, `/games/chess`, `/privacy` match direct origin exactly. Apex returns 200; www redirects 308 to matching apex then 200; HTML is CF DYNAMIC. Old entry `/assets/index-aC5Pnc_0.js` and Chess `/assets/Chess-Bgj5RVeg.js` return 200 and match origin. Ultimate entry `/assets/index-iDPexY3M.js` and Chess `/assets/Chess-CloAJdD9.js` return 404 at origin and both domains. The active old graph lacks qualified notation/history/board-tools signatures. No cache purge would correct the origin image selection.

Current API remains **`sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`**. Opening/closing inspection covers nine production Compose containers with no identity, image, configuration/hash, mount, start/restart or health changes. No production database/media contents were read or modified to make this comparison.

## 2. Replacement timeline and initiator evidence

Current frontend config_files labels list only root `docker-compose.yml`; the qualified digest override is absent. Base Compose has a frontend build context without an immutable image pin. Its implicit mutable project tag currently selects 78b0. There is no static bind mount or known writable static overlay. Prior reconciliation verifies Nginx configuration unchanged and both tunnel hostnames routed to `http://frontend:80`.

**Confirmed proximate selection cause:** current base-Compose/mutable-image configuration selects the old image instead of the qualified digest override. Ordinary restart does not change an existing container's immutable image. This does not prove which historical command selected it.

Bounded Docker events from 22 October 12:00 SGT through this qualification retain 24 recent events but no relevant create/start/remove replacement event. Available receipts do not identify a command, automation or operator. The broader production inventory includes other containers created around the same time, which is context rather than proof of a particular Compose invocation. **Initiator and exact operation remain UNKNOWN.** Do not attribute responsibility without independent audit evidence; preserve operational logs privately if available. No shell-history/token/credential dump was attempted.

## 3. Qualified image and compatibility — PASS within stated scope

Exact target d53 is locally available; no pull, rebuild, retag or frontend source edit occurred. A new disposable read-only, network-none container hashed the actual image static filesystem: **314/314 files exactly match the frozen image manifest**, including the target active graph. The cached extraction also matches all 314 hashes. The probe was automatically removed. This establishes local content integrity against recorded evidence, not remote registry signing/provenance certification.

The current 74 non-index static files are retained in d53. Simply finding an old Chess file inside d53 is not proof it is the active implementation; use the index dependency graph. Current old index SHA is `dea32f6a0301f75b314cc7473571d6227361602dff488aaa25b5516ee3109014`; target index SHA is `285a17372107aec4610a46b0bf1252f9810bfb690c2bebf0138085c4828eb1dc`.

Isolated fixture uses the exact current API image, verifies **220/220 API Python source hashes** against its frozen baseline and serves the unchanged qualified frontend assets. Synthetic in-memory identities, rooms, storage and rating adapters replace stateful dependencies; no production network/volume/database is attached. This qualifies frontend/real game-transport/rules compatibility, not production auth durability, real multiworker Redis/database behavior or an end-to-end live match.

Fresh browser acceptance:

- **Chromium: 12 layout/functionality scenarios**, eight viewports (360×800, 390×844, 412×915, 667×375, 740×360, 915×412, 768×1024, 1440×1000), zero final console/page errors.
- **WebKit: same 12 scenarios/eight viewports**, zero final errors. Browser emulation is not a physical iPhone certification.
- Both cover history/review, return-to-current, flipping, legal taps, piece alignment, no horizontal overflow, primary touch targets, sound setting, promotion, post-game review, disconnect/read-only history, reconnect preservation and fullscreen or supported fallback.
- **Chromium animation: 19/19 samples**, observed **219.907–220.120 ms**.
- **WebKit animation: 19/19 samples**, observed **213–261 ms**.
- Existing declared 170–290 ms timing tolerance preserved; configured duration remains 220 ms. Tap, drag, keyboard, capture, castling king/rook, promotion, AI/remote response and reduced-motion/normal restoration pass. No assertions or deadlines were relaxed.

Initial layout run failed its zero-console-error assertion on 14 blocked Google-tag loader requests. Diagnostic rerun identified the exact loader URL; this is expected QA network blocking, not an unexplained error. The corrected local harness reuses the release's existing inert tag/font dependency stub, retains all assertions, blocks other external traffic and passes in both engines. Failed receipt is preserved separately. This correction does not fix, hide or qualify the image's live GA/consent behavior. No analytics or ad request was forwarded.

No backend change or migration is needed for this frontend image under the tested contracts. Authentication release remains held; its unrelated security regressions were not run.

## 4. Recovery procedure and immutable selection

Review `ops/chess-ultimate-recovery-qualification-20261023/COMMANDS.md`: exact read-only preflight commands, proposed frontend-only Compose specifications, verification, monitoring, failure handling and conditional rollback. Forward override pins exact d53 and pull policy never. These files are **review material, not an execution-ready/authorized release**.

Required sequence: reconcile current fingerprints and approved desired state; qualify a safe fallback; resolve privacy/ad policy and operational hold; adapt the existing qualified executor to a fresh bound operation/journal; rerun crash/recovery/safety gates; obtain explicit production approval; persist durable intent before Compose; execute frontend only with no dependencies/build/pull; verify actual state and monitor. No base-Compose-only recreation, rebuild, cache purge, database/media restore or API replacement belongs in recovery.

Mutable-tag recurrence remains an operational hazard: intended future recreation paths must preserve the digest override. Do not silently retag the old mutable image or alter production release controls in this task.

## 5. Journal and rollback — mandatory blockers

The qualified journal implementation and completed receipts are present. Both original and copied SQLite journals were opened read-only to verify availability; hashes/schema names are recorded. **The production entrypoint is not ready for this new recovery**: `prepare` requires before image 919f; fallback is hard-coded 919f; journal path is already occupied by the completed release; old bindings/approval concern that operation. Even status can reconcile/write through the entrypoint, so it was not invoked.

Do not overwrite the old journal, reuse old authorization, bypass preflight or run manual Compose. Reuse the existing journal/executor implementation with a separately qualified fresh integration. Eight crash-interruption cases, 28 TCP-closed recovery checks, unknown outcomes/zero false-success and complete operational gate must be repeated **after that integration changes**; historical passes are not fresh new-operation qualification. This task did not implement a competing executor or modify completed evidence.

Observed old78 image and historical919 image are locally available; neither is automatically approved as fallback. Bare78 would lose **239 newer target files**, risking open/cached Ultimate clients, and restore the known older functionality/privacy/analytics behavior. `fallback-review-only.override.yml` deliberately names its unapproved status. Choose and qualify asset retention/client-transition and fallback behavior first. No rollback execution test against production took place. No database rollback is necessary or permitted for frontend recovery.

## 6. Production safety, backups, matches and privacy

Backup availability: local `backups/auth-post-chess-qualification-20261022/ott-tracker-20261022T065720Z.dump`, **162,095,174 bytes**, SHA-256 **`7e19795147b6d026ad26ab9892a804e165fbfe90c34b0ec3f24f6a861dc653f1`**, freshly rehashed and matches prior evidence. Historical isolated restore completed in 70.98 seconds with all 88 snapshot table hashes matching. **No fresh restore was run here.** It is approximately a day old, not a current 15-minute auth recovery point; off-host durability/media/Redis coverage is not certified. Frontend-only rollback must not restore this database. Obtain owner-approved backup/recovery expectations before execution; this is not authentication zero-loss qualification.

Read-only Redis SCAN of known `room_state:*` keys found **zero stored rooms** at 23 October **14:30:57 SGT**. No user identifiers/session keys/raw room codes were retained; no room was joined/created/terminated. Absence at one instant is not proof of no connected players, scheduled events or future matches. Frontend replacement can interrupt static asset requests/open clients even if API WebSockets remain up. Confirm a current owner-led drain/maintenance hold immediately before any future execution; do not interrupt games or appoint owners/book a window implicitly.

Current explicit restrictions preserve Authentication, Games, Journey, Instagram and OTT-correction holds. No fresh recovery owner/window/workstream acknowledgements or execution approval exist in this task. The previous October Chess authorization is historical and does not satisfy them.

**Privacy/ad containment is unresolved.** Target Tracking code loads the Google tag loader even with analytics denied (consent mode commands are not a loader-network block), and includes consent-controlled AdSense loading with a compiled publisher ID. Empty placement slot does not prove the loader cannot request ads. Historical consent grants may persist on visitor devices. No Journey/Grow code is being introduced, but exact-image recovery is not the later hard-disabled Journey candidate and cannot be certified as no possible live advertising. Current old production bundle also retains a legacy loader; full equivalent current/target consent/privacy behavior is not newly qualified. Notices include broad aggregation/identifier claims that the later Journey candidate corrects. Resolve an explicit, technically validated containment policy without silently altering this exact image or CSP. Existing privacy and advertising behavior must be reviewed for forward and fallback; no ad activation was tested in production.

Monitoring plan: record baseline, then verify exact image/active graph/all manifest assets, origin/apex/www responses, protected fingerprints and restart counts over at least three minutes. Rollback triggers include wrong graph/image, unhealthy state, repeated 5xx, unexpected restart, failed approved acceptance, protected-service drift or unapproved ad behavior. An unobservable control plane is UNKNOWN, never success; reconcile before any retry. No monitoring baseline proves safety indefinitely.

## 7. Journey compatibility — preserved, not rebuilt

Fresh inventory verification: **769 original, 394 privacy, 796 final and 16 owner-correction files**, zero mismatches. No original candidate/source/build was overwritten. Its reviewed 24-file diff is already against d53, so eventual Journey work can proceed from the recovered approved Ultimate baseline rather than mixing restoration into a Journey-only release. Package retained cached assets properly; a fresh 76-file dist is not the complete 314-file deployment image. No Journey image was built here.

Successful GA4 evidence remains **10/10 pageviews, 20/20 steps, 41/41 payload checks**. Not repeated; no account/test/source assumptions were deliberately changed. This remains frozen-candidate evidence, not the d53 recovery image's behavior or actual GA4 processing receipt. Saved account/actual receipt, traffic eligibility, commercial content rights, privacy decisions and publisher/onboarding approval remain separate unresolved Journey gates. Live advertising remains NO-GO.

## 8. Remaining gates and decision

- Exact qualified image availability/content integrity: **PASS**.
- Isolated current-API/Ultimate desktop/mobile/functionality and motion compatibility: **PASS within synthetic-fixture scope**.
- Current public regression/fingerprint identification: **PASS**; historical initiating operator/command **UNKNOWN**.
- Safe approved rollback/client asset transition: **UNQUALIFIED — mandatory**.
- Fresh journal integration/operation authorization/crash-recovery safety gates: **NOT READY — mandatory**.
- No-unapproved-ad behavior and accurate forward/fallback privacy policy: **UNQUALIFIED — mandatory**.
- Current owner/window/hold and live-match impact confirmation: **UNQUALIFIED — mandatory**.
- Local backup bytes and historical restoration evidence: **PASS for availability/history only**; current operational recovery acceptance/off-host coverage **UNQUALIFIED**.
- Production preservation and QA cleanup: **PASS**, nine containers unchanged; zero owned QA containers/networks remain.

**Recovery execution: NO-GO.** Next approve the desired recovery/fallback and privacy containment decisions, then authorize narrowly scoped local journal integration/requalification if desired. After all mandatory gates pass, request **separate explicit authorization for the exact frontend-only production recovery and its qualified rollback**. No production action is authorized or recommended for immediate execution.

## 9. Exact changed-file scope and evidence

Only this new report and new `ops/chess-ultimate-recovery-qualification-20261023/` artifacts were created: read-only inspection/public/room/image helpers and receipts, immutable review-only overrides, procedures, copied QA fixture/browser harnesses, browser screenshots/video/results, preservation evidence, cleanup/drift results and inventory. `changed-file-inventory.json` lists exact paths and SHA-256 values (excluding itself).

No Chess frontend source/image, authentication, backend API, production Compose/CSP/tunnel configuration, database/Redis data/configuration, media, Journey candidates or unrelated workstream was changed. All disposable test resources were removed. No production deployment, restart/replacement, session reset, cache purge, ad activation or release-hold removal occurred.
