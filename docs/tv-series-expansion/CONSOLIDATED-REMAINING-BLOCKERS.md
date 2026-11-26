# Consolidated remaining security findings and P1 blockers

## Decision

29 October2026. **Deployment remains NO-GO.** This review closes no P1 gate: **0resolved,9remaining**. No new development phase was created. Approved local application work is preserved; the only existing-file change here is the compatible Black requirement pin26.5.1 ->26.10.1. No application source was reformatted.

Fresh manifest findings: **Python2 ->1; npm2 ->2**. Four media tests are **explained but still open**, not resolved or suppressed. Independent security approval remains **PENDING**. Phase58 is **POSTPONED**, and no backup, restore, virtualization, production database or infrastructure investigation was resumed.

The evidence packet is `ops/consolidated-remaining-blockers/`. Its successor release-blocker ledger preserves earlier registers by fingerprint. The review is internal Codex evidence, not independent security acceptance.

## 1. Remaining dependencies and exposure

### Black — compatible local remediation completed

- Package/advisory: Black26.5.1, `GHSA-cg8m-r9f2-5wm2` / `CVE-2026-114134` (published HIGH). Fixed candidate26.10.1 stays within the26.x major and is authorized by the current minor-fix scope.
- The vulnerability concerns Black's GitHub Action accepting an attacker-controlled required-version value with use_pyproject enabled. `.github/workflows/ci.yml` does not use that Action, and the inspected application sources have no runtime Black call. No matching production attack path was established.
- Source discrepancy is explicit: the publisher repository page lists26.9.0/26.10.0, while the aggregated GitHub API/OSV range is broader (<26.10.1), including the earlier pin. Both records are retained. The earlier advisory match is not proof that26.5.1 is exploitable in this project's production context. Using the maintainer's compatible fixed release removes the manifest ambiguity without changing the workflow or pretending a Python pin alone repairs an independently pinned Action.
- SHA-256-verified universal wheel extracted only into the dedicated candidate directory; no installation scripts or shared/global installation. **15synthetic AST-preservation/idempotence/invalid-input/dependency/CLI-check cases pass on both26.5.1 and26.10.1**. CLI checks target temporary snippets and assert source is not rewritten. Only after those checks was requirements.txt updated. The host formatter remains26.5.1.
- Current advisory match: **removed from candidate requirements**. Production remediation/exploitability: **not verified or claimed**.

[Publisher advisory](https://github.com/psf/black/security/advisories/GHSA-cg8m-r9f2-5wm2). Aggregated range/provenance and the exact wheel hash are in black-github.json, black-osv.json and black-wheel-receipt.json.

### setuptools —1remaining Python finding

- setuptools83.0.0, `GHSA-xmj3-9gf7-h52w`, **LOW**. The affected range is>=38.2.2,<84.1.0; documented fix84.1.0 crosses a major version. No publisher-qualified83.x fix was identified. No forced replacement or extra upgrade was performed.
- The vulnerable path is legacy `Wheel.install_as_egg()` on Windows interpreting untrusted namespace_packages.txt metadata. No matching application/CI call was found in the inspected repository paths. The reviewed wheel-extraction procedures do not use this routine.
- Current Dockerfile/CI describe Linux/Python3.12 and pip installation, not this Windows legacy installer path. However, requirements.txt directly pins setuptools, so it is expected in a newly built backend environment. That is package-presence evidence, not reachability proof; the actual deployed image/version and external installer usage remain UNKNOWN.
- Disposition: affected-range match retained; production exposure UNVERIFIED; no local reproduction/exploit attempted. Separate approval is needed for a scoped84.1.0 packaging compatibility candidate if remediation is selected, or the independent reviewer must explicitly accept the bounded non-reachability disposition. Do not silently remove setuptools from shared requirements or modify production build settings.

[Publisher advisory](https://github.com/pypa/setuptools/security/advisories/GHSA-xmj3-9gf7-h52w).

### @vitest/mocker —2remaining npm findings

- @vitest/mocker5.0.0, transitively required by Vitest5.0.0:
  - `GHSA-qxg6-89mg-rqv8`, MODERATE: unauthenticated manual-mock registration can inject generated JavaScript on the development-server origin.
  - `GHSA-xp26-3454-mjgp`, MODERATE: Windows backslash traversal in redirect registration can escape the development-server file allowlist.
- Both documented5.x fixes are5.0.3. The publisher also has4.1.12 backports; downgrading this project's5.x tooling is not a compatible minor fix. Verified Vitest5.0.3 metadata requires why-is-node-running3.2.1 instead of the current2.3.0. That transitive major remains outside this request's no-major boundary. No override forces an incompatible mocker into Vitest5.0.0.
- Inspected TV tests use Vitest run mode with jsdom/node; no direct browser mocker/interceptor plugin registration was identified in the production frontend paths inspected. These facts do not prove another developer process cannot expose such a server. Host-wide dev-server exposure was not probed.
- The source Docker recipe omits dev dependencies in its frontend build, .dockerignore excludes frontend/node_modules, and the final stage runs the Python backend with built frontend assets. Thus this test-only package is not expected in that intended runtime dependency closure. No production image/SBOM or deployed bundle was inspected, so actual production absence is **UNVERIFIED**, not an absolute no-exposure finding.
- Disposition: retain2affected-range matches. Separately approve Vitest5.0.3 plus its exact transitive helper major, or obtain an independent explicit non-reachability/risk disposition with enforced development-server boundaries. Do not expose mocker servers to untrusted callers. No such server was launched for this review.

[Manual-mock advisory](https://github.com/vitest-dev/vitest/security/advisories/GHSA-qxg6-89mg-rqv8), [Windows traversal advisory](https://github.com/vitest-dev/vitest/security/advisories/GHSA-xp26-3454-mjgp).

### Current scan meaning and limits

Fresh official npm bulk/OSV queries cover159locked npm package names and91pinned Python requirements. Final results: **1LOW Python issue and2MODERATE npm matches**; no HIGH/CRITICAL match remains in these declared candidate inventories. This is not a statement about current production vulnerabilities, unlisted/native/OS dependencies or exploit absence. No new advisory identity was introduced relative to the preceding candidate. Query receipts/errors/ranges are retained; unavailable data was not counted as zero. No secret, environment file or private source was sent to advisory services.

## 2. Four media failures — explained, not resolved

Fresh unchanged media suite: **11passed,4failed**, matching both Pillow12.3 and Pillow13 runs already retained. The failure names/status expectations remain:

1. `test_screenshot_names_are_unique_and_admin_can_view_image`: protected admin login503 instead of200.
2. `test_uploads_stay_private_until_referenced_by_publication`: protected reader upload503 instead of201.
3. `test_animated_creature_upload_budget`: protected reader upload503 before frame-budget acceptance.
4. `test_horror_event_configuration_and_recorded_media_ownership`: protected reader upload503 before ownership/media acceptance.

`RecoveryAdmissionMiddleware` protects admin paths and fails closed when recovery_admission.allowed is false/unavailable. Two fresh diagnostics use that real boundary and assert **503, Authentication recovery quarantine, and no Image.open invocation**. They do not set allowed=True, mock approval, remove middleware or repair protected recovery files. The prior and current failure messages match after normalizing object addresses only; no new media failure was introduced by the Black pin.

Classification:

- **Expected recovery-quarantine restriction: CONFIRMED.** Blocking these requests is the observed safety behavior, not a decoder exception.
- **Test environment limitation: CONFIRMED.** The isolated environment does not supply a qualified positive recovery/admission authority for these protected flows.
- **Missing fixtures/qualification: PRESENT for positive end-to-end acceptance.** Existing synthetic database/session fixtures and admin dependency overrides do not satisfy the middleware's independent recovery admission. A legitimate owner-reviewed fixture must satisfy actual checkpoint/revocation/provider policy; forcing allowed=True is not equivalent.
- **Genuine image/application defect: NOT DEMONSTRATED by these failures.** Direct image cases and public screenshot validation pass, but that does not make admin/reader end-to-end success verified.

**Resolved0;explained4;still open4.** Keep the original success assertions and failure evidence. Do not replace expected200/201 with503, skip the cases, or weaken quarantine just to obtain green tests. Remediation belongs to the recovery/authentication and media owners under P1-08/P1-03 and approved isolated runtime qualification. An actual product defect may only be concluded after testing legitimate positive admission; none was invented here.

## 3. Nine P1 blockers — individual dispositions

P1-01 remains historically resolved by Phase50 and is not counted among these nine. Every gate below still prevents deployment. Full structured fields are also in p1-dispositions.json.

### P1-02 — native/human accessibility acceptance: BLOCKED

- **Evidence:** Phase48 closure has zero verified native speech scenarios. Existing automated keyboard/focus/ARIA/live-region checks do not prove spoken output. ComputerUse retry investigation remains closed; no new session or unsupported URL-verification retry occurred.
- **Required action/owner:** human accessibility tester performs mandatory Narrator+Edge scenarios against an authorized hash-bound synthetic candidate, records actual announcements/focus, and retests confirmed defects.
- **Local resolution:** possible with genuine human testing and a supported authorized setup; unavailable to automation alone. **Separate approval:** any new guarded session or testing mechanism still needs its own authorization; human acceptance is mandatory.
- **Phase58 dependency:** NONE. **Prevents deployment:** YES.

### P1-03 — independent security/dependency qualification: BLOCKED

- **Evidence:** fresh7internal security checks pass and candidate scans are1Python/2npm. Three remaining matches, production/image reachability, exact runtime policy and independent sign-off are unqualified. This review is internal.
- **Required action/owner:** accountable independent security reviewer assesses exact hashes, dependency dispositions, final image/native/OS SBOM, public/private boundaries, configuration and isolation, then issues explicit acceptance of the final scope.
- **Local resolution:** source triage and packet preparation can be local; whole gate requires independence and qualified runtime evidence. **Separate approval:** remaining major candidates, any runtime inspection and explicit independent acceptance.
- **Phase58 dependency:** CONDITIONAL/INDIRECT for runtime evidence; reviewer engagement/source review can start now. **Prevents deployment:** YES.

### P1-04 — independent full-stack QA environment: POSTPONED

- **Evidence:** isolated synthetic frontend/SQLite evidence exists; no qualified independent PostgreSQL/Redis/API lifecycle and production-access boundary is established. No resources or existing resource configuration were inspected/changed here.
- **Required action/owner:** infrastructure owner qualifies a separately controlled target, exclusive lifecycle ownership, capacity, images, credentials, mounts and network restrictions.
- **Local resolution:** design artifacts only under present scope; full qualification cannot be closed by mocked tests. **Separate approval:** exact provisioning/startup/network/file-transfer/cleanup scope as applicable.
- **Phase58 dependency:** CONDITIONAL on the selected postponed infrastructure route; a separately approved equivalent independent target could replace it. Such an alternative was not created or investigated here. **Prevents deployment:** YES.

### P1-05 — protected migration graph and provenance: BLOCKED

- **Evidence:** fresh audit still fails importing protected20241027_add_pinterest_columns.py line1. Phase52 records unresolved parent<previous_rev>, duplicate-column risks and unknown applied state; later inspection planning did not establish current production revision/schema.
- **Required action/owner:** custodian supplies authoritative applied-state/canonical-source evidence; migration/Pinterest owners approve the smallest provenance-aware protected repair and validate the full Alembic graph. Do not infer non-application from an old snapshot or repair a protected untracked draft merely because it is untracked.
- **Local resolution:** conditional after authoritative evidence and protected-workstream approval; not authorized now. **Separate approval:** protected-file repair and any new bounded database inspection are distinct approvals.
- **Phase58 dependency:** CONDITIONAL for the selected backup/restore evidence route; authoritative custodian evidence is another separately approved route. No new historical search or connection was attempted. **Prevents deployment:** YES.

### P1-06 — PostgreSQL migration/concurrency/rollback qualification: BLOCKED

- **Evidence:** nine PostgreSQL cases remain skipped. SQLite tests/static imports are not PostgreSQL transactional, lock or rollback proof.
- **Required action/owner:** database QA owner runs full-chain upgrade/failure/rollback/reapply and concurrency checks with schema/index/FK and existing movie/account sentinels on an approved isolated PostgreSQL target, after P1-04/P1-05.
- **Local resolution:** NO under current synthetic-only restrictions. **Separate approval:** isolated PostgreSQL and explicit migration-test execution. No migrations were executed in this review.
- **Phase58 dependency:** INDIRECT through current isolation/applied-state route and P1-04/05. **Prevents deployment:** YES.

### P1-07 — backup/restore/recovery acceptance: POSTPONED

- **Evidence:** the retained current-state/recovery gap is still open; this review did not search backups, refresh capacity, inspect VM/Docker destinations or attempt recovery.
- **Required action/owner:** backup/recovery authority supplies approved current backup identity and independent restore integrity, recovery objectives and acceptance evidence.
- **Local resolution:** NO under current restrictions. **Separate approval:** backup, independent restore/inspection and cleanup remain separate actions, not implied by a review.
- **Phase58 dependency:** DIRECT under the presently selected route; explicitly POSTPONED. **Prevents deployment:** YES.

### P1-08 — shared-workstream integration and provenance: BLOCKED

- **Evidence:** protected migration/authentication ancestry and Celery/Pinterest/recovery integration holds remain. Four media access tests are freshly denied by genuine quarantine, unchanged across versions. Unchanged fingerprints alone are not owner integration acceptance.
- **Required action/owner:** affected owners reconcile exact dependency/migration closure, shared worker/dedicated queue boundaries and legitimate positive admission/media fixtures. Keep protected sources unchanged until approved.
- **Local resolution:** portions of reconciliation can be local with owner input; no autonomous protected repair. **Separate approval:** cross-owner sign-offs and any specifically necessary protected changes/runtime work.
- **Phase58 dependency:** CONDITIONAL; owner reconciliation independent, final integration depends on P1-04/06/07. **Prevents deployment:** YES.

### P1-09 — real data permissions, mappings and freshness: BLOCKED

- **Evidence:** synthetic availability consistency is preserved. This packet supplies no current project/source permission and real-catalogue country/provider/identity/freshness acceptance. Permission status is unverified, not a legal finding that no rights exist. Movie Expired remains disabled/deferred.
- **Required action/owner:** content/provider owner supplies usage/attribution/quota/retention authority, then validates staged mappings, duplicates, conflict/outage handling and refresh behavior in an approved target.
- **Local resolution:** documentation review can be local; staged real-source/runtime qualification remains incomplete. **Separate approval:** source use and exact staged real-data test scope.
- **Phase58 dependency:** INDIRECT through P1-04 for runtime acceptance; permission evidence itself does not require Phase58. **Prevents deployment:** YES.

### P1-10 — operational release/runtime package: BLOCKED

- **Evidence:** no final qualified immutable image/build closure, target load/capacity, quota/queue isolation, proxy/cache, health/alert or rollback proof. The Dockerfile uses npm install, not a qualified exact-lock build receipt; it was inspected as source only and remains unchanged.
- **Required action/owner:** operations/performance owners qualify image/provenance closure, dedicated queues, shared quotas, resource budget, cross-country cache/proxy behavior, health/failure/alert/load and app rollback on the independent target.
- **Local resolution:** manifest/runbook preparation only; runtime/load/recovery acceptance is not locally proven by a synthetic browser build. **Separate approval:** target/runtime/load actions, shared integration changes and eventual release decision.
- **Phase58 dependency:** INDIRECT through P1-03/04/06/08/09 and recovery acceptance. **Prevents deployment:** YES.

## 4. Security readiness and independent approval

**Internal evidence available:** hashed local source/dependency candidates; current public advisory responses/range checks; synthetic authentication/private-cache/CSRF/user-isolation/quarantine/input/pagination/security tests; image validation checks; unchanged protected files; previous synthetic Chromium/WebKit/ARIA/focus evidence. Counts are bounded, overlap and are not a formal penetration test or native acceptance.

**Confirmed library advisory matches:** remaining setuptools83.0.0 and mocker5.0.0 fall in published affected ranges. Their prerequisite exploitation paths are understood; no project production exploit is confirmed. Black's candidate match was removed by compatible update with the upstream range-display discrepancy retained.

**Unverified risks:** deployed/image/native/OS versions; external dev-client reachability; final CORS/CSP settings; multiworker rate-limit fallback behavior; proxy/cache keys and country/private variation; source rights/freshness; actual migration/applied state; operational failure/recovery; and native spoken output. Do not equate absent evidence with absence of risk or fabricate exploit findings.

**Independent acceptance requires:**

1. A named accountable reviewer genuinely independent of the implementation, with scope/conflict/provenance recorded. Another Codex chat or an internal automated run is not itself that evidence.
2. Exact final source, lock/requirements, feature flags, build/image/native/OS inventory and hashes; no credentials in the packet. A scoped source-only review can start now, but cannot certify untested deployed runtime.
3. Explicit dispositions for every remaining dependency: approved remediation or a justified, bounded non-reachability/risk acceptance. Major updates remain separate approvals.
4. Review and runtime evidence for public/private access, user/country/provider isolation, unsigned seek-cursor limitations, input/URL/HTML handling, rate limits, headers, secrets/error/log disclosure, uploads, recovery admission and isolation. Never treat mock admission as equivalent to real policy.
5. Retest evidence and a signed/date-stamped decision against the exact candidate, with residual risks and exclusions stated. P1-03 remains open until required evidence and acceptance actually exist.

## 5. Actions and tests completed in this review

- Verified all four incoming advisory records against current primary/aggregated sources and local usage/configuration. Actual production exposure was not guessed.
- Applied only the compatible Black26.10.1 requirement pin after15/15 candidate and15/15 baseline checks. No project formatting, global tool upgrade, protected modification or major dependency update occurred.
- Fresh scans:1Python/2npm; no new issue identity relative to the previous candidate. Exact responses/timestamps are in the dedicated directory.
- Fresh backend:228contracts +68audit +8calendar contracts = **304passed,1known protected migration-import failure,9skipped**. No migration command/upgrade/downgrade ran; no failure was hidden.
- Fresh media: **11passed,4failed**, identical to the preceding isolated environment. Fresh real-quarantine diagnostics: **2passed**.
- Fresh security subset: **7passed,0failed,29deselected**, overlapping the backend audit. Fresh prior dependency compatibility: **8passed,0failed**. Do not add overlapping security counts to backend totals.
- Frontend299passed, browser110passed, automated accessibility42passed and direct Pillow25passed are preserved **historical** evidence from the preceding candidate, not rerun totals here. The only change is a Python formatter pin; those synthetic browser tests do not exercise Black. Native Narrator is still BLOCKED.
- Preservation: **2448baseline entries checked;2447unchanged;1authorized requirements.txt change;0unexpected changes**. Exact replacement/hashes are recorded. Existing source, movie behavior, protected migration/Pinterest/Celery/authentication/recovery, production configuration and all prior reports/evidence remain unchanged.

## 6. Approvals and shortest safe route

Use **three consolidated milestones, not new development phases**. Grouping does not reduce or waive the nine acceptance gates.

1. **Owner-controlled evidence and source/security closure.** Engage the independent reviewer; supply authoritative migration applied-state/canonical-source evidence; authorize the protected owning-workstream correction; reconcile media admission/shared integration; supply source permissions and dependency dispositions. The remaining Vitest/helper and setuptools major candidates need explicit separate approval if chosen. Human native acceptance can proceed in parallel only on an authorized supported synthetic setup. None of these approvals is fabricated here.
2. **One approved independent qualification campaign.** Qualify the target, then migration/concurrency/rollback, staged data, operations/load/images/cache/queues and backup/restore/recovery. This is currently blocked by postponed infrastructure/recovery work. The owner must later explicitly resume the relevant Phase58 scope or separately approve an equivalent independent route; this review does neither. Do not conduct another evidence-search/development loop as a substitute.
3. **Final independent/human acceptance and owner release decision.** Complete genuine native acceptance, independent security acceptance and all owner gate sign-offs against final hashes. Only after all gates are evidenced may a separate exact deployment approval be requested. This report grants no deployment authority.

The smallest immediate action is to designate the independent security reviewer and obtain owner decisions on the existing provenance/dependency/media-admission evidence packet. Additional local feature development is not the bottleneck. There is **no safe deployment path while required isolation/recovery evidence remains postponed and no equivalent approved evidence exists**.

## Final status

DEPENDENCY FINDINGS: Python1 / npm2.

MEDIA FAILURES:0resolved /4explained /4still open.

P1 BLOCKERS:0resolved this review /9remaining.

INDEPENDENT SECURITY APPROVAL:PENDING.

PHASE58:POSTPONED.

PRODUCTION:UNCHANGED.

DEPLOYMENT:NO-GO.
