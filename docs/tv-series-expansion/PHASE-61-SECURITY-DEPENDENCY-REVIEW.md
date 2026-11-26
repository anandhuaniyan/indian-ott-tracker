# Phase61 — Local security and dependency review

29 October2026. **COMPLETE as a local review**, not independent security acceptance. No Phase61 package was found at start; this phase used the bounded local candidate security/dependency scope described by the owner's priority correction. Phase58 remains **POSTPONED**: no backup/VM/virtualization/restore-destination/production database investigation was conducted, no Phase58 report was created/updated. Completed Phase59/60 source and historical evidence are preserved unchanged. Production unchanged; deployment NO-GO.

## Scope and reviewer provenance

Reviewer: the current Codex conversation, manually inspecting local source/contracts and running isolated tests plus manifest advisory queries. No external accountable independent reviewer or separate trust boundary is established; no independent security PASS is claimed. P1-03 remains BLOCKED pending remediation/qualification/independent acceptance. This is not a full penetration test, production audit, container/image/OS/SBOM scan, secret-value scan or proof no vulnerabilities exist. No source/credentials/configuration uploaded: only public dependency names/versions or advisory IDs were sent to npm/OSV; web checks used publisher advisories. No application/dependency updates or remediation performed in this review.

Reviewed public/private TV route boundaries, visibility/country/provider predicates, cursor decoding/filter binding, input limits, availability presentation, frontend URL/error/DOM handling, rate-limiter/CORS/CSP source and dependency manifests. Did not read production environment/credential values or import app.main/start services. Source presence is not proof of deployed policy.

## Verified controls and limitations

- Public TV queries restrict visibility PUBLIC and adult=false; season/episode lookup scopes to the parent. Search escapes LIKE wildcards and uses SQLAlchemy predicates/parameters. Cursor keys have shape/type and scope checks. Unkeyed cursor bindings are seek state, not authorization; runtime concurrency/cache/proxy guarantees remain open.
- Private TV routes retain require_user and same-origin dependencies for writes, user scoping and no-store/private cache handling. Fresh existing security tests cover these boundaries, including quarantine/revocation/expiry/recovery denial. No authentication/recovery source was changed or presumed qualified end-to-end.
- TV public requests omit credentials; private requests opt in. URL presentation helpers restrict supplied listing/image destinations; rendering uses React text and JSON-LD textContent rather than raw response HTML. Generic TV errors avoid response stack/payload disclosure. This inspection is not exhaustive proof against every XSS/SSRF path elsewhere in the application.
- Public request limits and rate limiting exist. Redis-unavailable fallback is process-local; cross-worker coordination under outage/load is not qualified here. CORS uses configured origins and credentials; CSP contains an explicit source policy. Actual origin settings, reverse proxy/cache/security headers and deployed exposure remain unverified without authorized runtime qualification. No live service probes were performed.

## Dependency findings — confirmed inventory matches, not exploit claims

**F61-01:8 npm advisory matches across3 packages** in frontend/package-lock.json, queried against npm's public bulk advisory endpoint for159 distinct package names and matched using the already-installed npm semver implementation. Affected locked entries: @vitest/mocker5.0.0 (2moderate), source-map-js1.2.1 (1high), vite6.4.3 (1low/3moderate/1high). Raw/normalized records and exact ranges are retained in npm-bulk.json and npm-verified-matches.json. Build/test/dev-server contexts and reachability differ; a match is not proof of production exploitation.

Primary publisher examples: [Vite middleware advisory](https://github.com/vitejs/vite/security/advisories/GHSA-9jrq-w75r-8gcw), [Vitest advisory](https://github.com/advisories/GHSA-qxg6-89mg-rqv8), [source-map-js advisory](https://github.com/advisories/GHSA-68fv-2mgg-jv7q). The Vite middleware issue has specific middleware/inline-script preconditions; it is not attributed to the static synthetic build without evidence. The later [6.4.4-specific deny-list advisory](https://github.com/vitejs/vite/security/advisories/GHSA-8g5g-mxqh-grgj) means an indiscriminate recommendation to stop at6.4.4 is inappropriate. Any patch candidate must be re-audited and tested with a coherent lock; no npm audit fix/install was run.

**F61-02:48 deduplicated Python issues across6 pinned packages**, from91 exact requirements queried through public OSV.71 returned advisory records were fetched, checked for withdrawal/affected PEP440 ranges and merged by advisory/CVE aliases; zero returned records remained unmatched/withdrawn. Deduplicated counts: black1, certifi1, Mako1, pillow41, setuptools1, urllib3 3. This is48 issues in pinned manifests, not48 demonstrated reachable attacks or additional release gates. No broad claim that unrelated packages are vulnerability-free is made.

Published records include Pillow issues with fixed boundaries at13.0.0, black26.10.1, Mako1.4.2, setuptools84.1.0 and urllib3 2.8.0. Certifi records list2026.10.18/2026.10.19 boundaries for the matched records. These are advisory metadata, not approved install targets or compatibility guarantees. Examples: [Pillow OSV record](https://api.osv.dev/v1/vulns/GHSA-22hg-r758-rrw9). Full version/range/reference/alias data is in python-osv-details.json and python-verified-matches.json; matching manifests alone cannot establish exploitability, supported package availability or actual deployment version.

No pip-audit is installed in the review runtime; none was installed. Existing stdlib advisory queries and installed packaging version comparison were used, not presented as pip-audit output. Selected local review-runtime versions match FastAPI0.140.0/Starlette1.3.1/Pydantic2.13.4/SQLAlchemy2.0.51; this is **not** production environment identification. Unlisted/transitive/native/OS/image packages and advisory database omissions are outside the declared coverage.

Both dependency findings refine the existing P1-03 security/dependency blocker; no duplicate P1 gate is created for each advisory. Need targeted local upgrade candidates, compatibility/reachability triage, lock/source fingerprints, isolated tests and independent review before clearing that gate. Shared Python dependency changes may affect other protected workstreams and require coordinated review; do not edit application/authentication/migration code to force compatibility.

## Separate functional finding — F61-03 / P2-05

Source review found backend event_item supports precision TIME and formats the scheduled instant into the requested local date. Phase60 api.js:123 instead requires row.precision==='DAY', omitting a valid confirmed timed event as malformed. Synthetic proof: calendar-time.review.test.js supplies a valid positive-ID, CONFIRMED, EPISODE_AIR, ZZ-territory event with valid date and2026-10-24T12:00:00Z timestamp, precision TIME. Expected one retained event; actual items=[] with an omission. **Acceptance probe0passed,1failed**, preserved in calendar-time-reproducer.json. It is not a security test pass or a claim about production data.

The original Phase60 tests covered valid timestamps only with DAY precision, so their284/108 passing evidence did not cover the real TIME response contract. No earlier report/result was rewritten. New local backlog is1 confirmed regression; the historical claim of zero known tasks was bounded by then-available evidence and is not repeated as current completeness. This defect remains OPEN because the current task authorizes review/preservation, not a silent modification to the completed candidate.

Recommended targeted follow-up: accept backend-supported DAY/TIME records conservatively; for TIME require a valid explicit-zone instant and retain country/filter/date safeguards; cover actual backend-emitted TIME payloads in both unit and browser tests. Never fabricate a timestamp/date or relax malformed-record handling generally. No production access is needed for that fix.

## Fresh tests and preserved evidence

- **Security regressions:7passed,0failed,29deselected**. run-security.py derives from the approved isolated wrapper: empty cwd, synthetic environment, application socket denial, no production config/startup, pytest plugin autoload disabled. security.xml and backend-audit.log retain results. Explicit security subset selection is not removal/xfail of the known migration failure; the Phase60 full-audit failure remains recorded OPEN and was not rerun/claimed passed here.
- **Functional review probe:0passed,1failed**, reproducing TIME event omission. Node Vitest review config disables env-file loading and mocks fetch; no API/database connection or browser session. This is newly executed evidence, not historical frontend totals.
- **Dependency review:159 npm names and91 pinned Python requirements queried**,8 npm matched records and71 Python records /48 alias-deduplicated issues. Records/errors/targets/timestamps captured in advisory-query-receipts.json. No package-manager mutation, install/update, resolution or production inspection occurred.
- Phase59/60 full frontend/backend/browser/accessibility counts are historical evidence and were not reclassified as newly executed. No native Narrator/ComputerUse workflow retried. No new independent security approval established.

One intermediate summary printer used an incorrect Vitest result field name and raised KeyError after printing the probe counts; the corrected read confirms the actual assertion failure, not a harness/import failure. It did not rerun tests or alter results. Advisory records distinguish severity/range matches from contextual exploitation; no exploits or production scans executed.

## Remaining gates and priority

Updated ops/tv-series-phase61/release-blockers.json supersedes Phase60 by fingerprint. **Nine P1 blockers remain;0resolved.** Native accessibility and independent security remain BLOCKED; full-stack QA and backup/recovery infrastructure remain POSTPONED; protected migration graph, PostgreSQL concurrency/rollback, shared-workstream integration, data-source qualification and operational runtime acceptance remain BLOCKED. Do not resume Phase58 to resolve them. The known protected migration failure remains OPEN; applied-state/current production revision remain UNKNOWN without any new investigation.

New P2-05 records the TIME-event regression. P1-03 now has concrete manifest advisory matches to triage/remediate. Current identified local follow-up: the confirmed calendar regression plus security dependency remediation/independent review; no overall release-readiness PASS.

**Next action:** prepare targeted local dependency remediation/compatibility tests for the verified advisory matches, prioritizing runtime-reachable image/HTTP/trust packages and then test/build tools; separately fix the reproduced TIME-event validation regression with backend-contract fixtures. Do not auto-upgrade shared dependencies, deploy, invoke protected operations or restart infrastructure under this review. An accountable independent reviewer must still assess the exact remediated hashes.

## Preservation and final status

Only this Phase61 report and ops/tv-series-phase61/ review/inventory/advisory/test artifacts were created. Baseline source/locks/Phase58 manifest and Phase59/60 reports/register were fingerprinted solely for preservation; no infrastructure findings were revisited. Application code, dependency files, protected artifacts and Phase58/59/60 evidence remain unchanged. No production connection/SQL/backup/restore/Docker/VM/Windows feature/service action occurred. Final preservation/manifest receipts record exact hashes.

PHASE58 POSTPONED; PHASE59 COMPLETED; PHASE60 COMPLETED (historical work preserved, new finding disclosed); PHASE61 COMPLETE (local review only); independent approval PENDING; P1remaining9; production UNCHANGED; deployment NO-GO.
