# Phase 62 — Dependency remediation and calendar TIME correction

## Decision and scope

**PHASE62: PARTIAL.** The confirmed TV calendar omission is fixed and tested. Compatible local dependency fixes remove6 npm advisory matches and5 deduplicated Python issues. Final inventories still contain2 npm matches and43 Python issues. Major upgrades require separate approval; independent security approval is PENDING. All9 P1 release blockers remain. Production database/services UNCHANGED; deployment NO-GO. Phase58 is POSTPONED and was not investigated or updated.

This is a local candidate and dependency-manifest remediation, not a production vulnerability fix or release authorization. Source review and manifest affected-range matches do not establish deployed packages or successful exploitation. No production connection, SQL, migration execution, Docker, backup/restore, VM or Windows feature operation occurred.

## Inventory and prioritization

`ops/tv-series-phase62/dependency-risk-inventory.json` contains all56 original findings individually: package/version, advisory identifiers, severity, direct/transitive classification, affected component, reachability qualification, runtime/tooling use, fixed candidate, compatibility risk and disposition. It retains the original48 alias-deduplicated Python issues and8 npm advisory matches; it does not treat71 original Python advisory records as71 independent vulnerabilities.

- **Certifi2026.7.22 ->2026.10.19:** direct requirement and HTTP-client trust dependency. Prioritized because application HTTP clients use CA trust; an affected peer/chain was not probed. Updated bundle loading and requests CA binding pass offline checks. Removes1 deduplicated issue.
- **urllib3 2.7.0 ->2.8.0:** direct pin and requests transport dependency. Same-major update; request encoding, response JSON, TLS defaults and consumer constraints checked without network calls. Redirect/proxy/cookie exploit preconditions remain untested. Removes3 deduplicated issues.
- **Mako1.3.12 ->1.4.2:** direct pin and Alembic template dependency. No TV user-facing Mako rendering found. Same-major patch candidate checked for Unicode/escaping and declared consumer constraints; no migrations generated/executed. Removes1 deduplicated issue.
- **Vite6.4.3 ->6.4.5:** directly declared dependency used by local build/development tooling; production installation/reachability unverified. Fixes5 manifest matches.6.4.4 was deliberately avoided because it has another affected range. Same-major patch builds the synthetic application successfully.
- **source-map-js1.2.1 ->1.2.2:** transitive dependency through PostCSS, whose existing ^1.2.1 range permits the patch. Fixes1 high advisory match. No untrusted indexed-map exploit was run.
- **@vitest/mocker5.0.0:** transitive via Vitest5.0.0;2 moderate matches remain. The approved tests use run mode, not an exposed manual-mock server. A trial Vitest5.0.3 patch required why-is-node-running2.3.0 ->3.2.1. Although its local compatibility checks passed, the transitive major crosses Task3 and was restored pending separate approval. Final Vitest/mocker are5.0.0 and helper2.3.0; no forced override breaks their declared constraints.
- **Pillow12.3.0:**41 deduplicated issues remain; fixed boundary13.0.0 is a major upgrade and was not applied. Image.open paths exist in report uploads, reader cover handling, artwork/fallback and protected Pinterest consumers. Some format checks occur after opening bytes; format-specific advisory exploitability is unverified. This is the highest-priority remaining local security assessment/approval item, not proof that every Pillow advisory is exploitable.
- **setuptools83.0.0:**1 issue remains, fixed84.1.0 is a major packaging upgrade. No relevant production build-input exploit path was established. Separate scope/approval needed.
- **Black26.5.1:**1 issue remains; fixed26.10.1 is available. The advisory concerns GitHub Action required-version handling, and no matching Black Action usage was found in repository workflow YAML. No runtime formatter exposure established. Deferred rather than upgrading solely to reduce a count; reassess if workflow usage changes.

Remaining Python severities, taking the highest published severity among each issue's aliases: **5critical,24high,13moderate,1low**. Remaining npm matches: **2moderate**. These are advisory severities, not environment-specific exploitability ratings.29 high/critical manifest findings remain; actual production exposure remains UNVERIFIED. No critical/high production exploit was demonstrated or tested here.

Host interpreter package versions remain unchanged (host-python-package-versions.json). Patched Python wheels are in the Phase62-only python-patches directory and injected into the isolated test wrappers. requirements.txt records the three proposed compatible pins for future independently approved environments. No shared/global Python installation or deployed image was updated.

## Integrity, dependencies and installation controls

Publisher metadata was fetched from the existing npm registry and PyPI only. candidate-metadata.json retains versions, metadata, distribution identities and requirements. Python pure-wheel artifacts were SHA-256 checked against PyPI metadata before extraction; path escape, .pth and .data entries were rejected. python-patch-receipts.json records exact filenames, URLs and hashes. No installation scripts ran.

npm used credential-free environment/config files, an explicit existing registry and --ignore-scripts/--no-audit/--no-fund. There is no project .npmrc. A final npm ci synchronized the minimized lockfile with scripts disabled. An unrelated magic-string minor update was restored from the original committed lock entry only after confirming that the committed lock's SHA-256 exactly matched the Phase61 baseline. Final lock version changes are **only Vite6.4.5 and source-map-js1.2.2**; npm-lock-delta.json records this. Vitest is explicitly pinned5.0.0 while its required transitive major awaits approval.

No package registry, application authentication/recovery implementation, shared Celery configuration, protected migration or production configuration was changed. No production credentials were read or sent. Advisory requests contain public package names/versions or advisory IDs only. Inventory coverage is declared manifests, not a complete OS/container/SBOM audit or production installed inventory.

Primary verification sources: [Vite security advisories](https://github.com/vitejs/vite/security/advisories), [Vite release policy](https://vite.dev/releases), [urllib3 2.8.0 publisher metadata](https://pypi.org/pypi/urllib3/2.8.0/json), [Certifi2026.10.19 publisher metadata](https://pypi.org/pypi/certifi/2026.10.19/json), [Mako1.4.2 publisher metadata](https://pypi.org/pypi/Mako/1.4.2/json). Individual advisory URLs, fetched responses and query times are retained under the dedicated Phase62 directory.

## Calendar root cause and correction

Backend `app/api/v1/series_public.py:event_item` emits both DAY and TIME precision. For TIME it derives date from scheduled_at in the requested IANA timezone. Phase60 `frontend/src/features/tv/api.js:publicListData` required precision===DAY, silently omitting valid TIME records before rendering. This affected the TV-series calendar and all4 supported event kinds: EPISODE_AIR, SEASON_PREMIERE, SERIES_PREMIERE and STREAMING_RELEASE. It did not modify or normalize the movie calendar endpoint.

The minimal change accepts DAY or TIME; TIME additionally requires an existing syntactically valid explicit-zone timestamp using the existing validTimestamp validator. Missing/malformed TIME evidence is omitted, never fabricated or downgraded into an inferred date. DAY's existing malformed optional-time clearing remains intact. Safe IDs, valid dates, CONFIRMED state, supported kind, exact streaming country rules, source order, duplicate-ID rejection and exact cursor bytes remain unchanged. Global ZZ broadcast events remain distinct from country-specific streaming releases. No backend semantics, schema or public response contract changed.

No rendering redesign was needed. The existing calendar renders the preserved instant in the selected timezone. Duplicate TIME rows appear once, and a malformed first duplicate cannot suppress a subsequent valid record.

## Regression coverage and newly executed results

The existing approved local infrastructure was copied to Phase62 without overwriting earlier evidence. Empty-cwd/synthetic environment wrappers deny application socket connections; SQLite fixtures are local and private. The browser candidate is built without env files or public-directory content; source/build/dependency hashes are bound in playwright-candidate-manifest.json. Headless browsers use a loopback-only fixture server, no live backend, no production credentials, blocked external requests/WebSockets, CSP and disabled service workers. Browser profiles are ephemeral and unrelated to the blocked guarded Edge/ComputerUse workflow.

Final results (test-summary.json):

- **Frontend:299passed,0failed**, relevant TV suites plus existing Public/Search/MovieCollections regressions. Phase60 historical baseline284passed;15 new Phase62 tests pass. No old test was removed or weakened.
- **Calendar frontend contract probe:9passed,0failed**: original Phase61 reproducer now passes, plus8 tests consuming actual backend-generated fixtures. Separate from the299 count.
- **Backend existing suites:296passed,1failed,9skipped** (228passed contract suite plus68passed/1failed/9skipped audit). Exactly preserves Phase60 baseline outcome, now tested with the three isolated Python patches.
- **New backend calendar contract:8passed,0failed**. Actual event_item serializer covers4 kinds in UTC and Asia/Kolkata, including23:00UTC crossing into the next local day. Combined backend total: **304passed,1failed,9skipped**.
- **Dependency compatibility:8passed,0failed**, separate from backend totals. Confirms patched versions/path, CA loading, requests CA binding/encoding, urllib3 parsing/TLS defaults, Mako Unicode/escaping and consumer version constraints. These are compatibility checks, not exploit proofs or live TLS tests.
- **Security:7passed,0failed,29deselected**, explicit existing security subset; overlaps the backend audit and is not added to its aggregate count.
- **Browser:110passed,0failed**,55 per engine in Chromium/WebKit. Phase60 historical108passed retained, plus2 new TIME contract checks. Screenshots, ARIA snapshots, focus observations and traces retained.
- **Accessibility subset:42passed,0failed**, overlaps browser totals. Same documented semantic/keyboard/focus/live-region subset as Phase60. Native Narrator spoken output remains BLOCKED/OUTSTANDING; automated assertions do not substitute for human/native acceptance.
- **Synthetic build:PASS**, Vite6.4.5. Existing React Router module-directive warnings retained; no unrelated build-warning suppression.

Known failure remains OPEN: tests/test_series_phase7.py::test_lineage_planner_never_treats_old_parent_as_tv_only fails when Alembic imports protected alembic/versions/20241027_add_pinterest_columns.py line1 (SQL-style -- in Python). Its original fingerprint remains unchanged. No xfail/skip was added for this failure. The9 existing PostgreSQL-dependent skips remain skipped, not passed; no isolated PostgreSQL infrastructure was provisioned.

### Investigated attempts, not hidden passes

Initial sandbox browser requests failed with ERR_NETWORK_ACCESS_DENIED, and sandbox backend wrappers hit their120-second outer timeout. The supported permission mechanism was used for the same fixture-only commands; external/application network guards were retained. These infrastructure attempts are not counted as successful application checks. Browser sandbox artifacts remain in playwright-sandbox-attempt.

The first completed browser run had109passes/1failure: the page2 fixture changed to complete data before its request settled, removing Reload results before activation. Waiting for page2 plus its partial-result summary fixed the fixture race without removing assertions. A later newly added TIME check raced with the previous week DOM after navigation; it now returns date/instant-consistent fixtures for the requested range and waits for the new date's time element. The final full110-check run passes on the minimized lock. First-pass, pre-minimized and temporary pre-major-rollback candidates remain separately named; their results are not double-counted or substituted for final evidence.

A candidate integrity check correctly refused a run after the new test harness file changed; the source manifest was regenerated and the approved synthetic build rebound before further testing. No integrity guard was disabled. One report-writer attempt failed on Windows default text encoding; explicitly UTF-8 output resolved it without changing test results.

## Advisory reassessment

Fresh official npm bulk and OSV queries are retained with timestamps in advisory-query-receipts.json. Original npm8 -> final2:6removed. Original Python48 -> final43:5removed (61 final advisory records before alias deduplication). No original finding disappeared merely because its severity/reachability was disputed. Final records use package/version range checks, withdrawal checks and alias deduplication; unconfirmed response records0. No new unmatched advisory issue was introduced relative to the original set. An available database returning matches is not reported as zero/unavailable.

**11 advisory matches/issues removed from the declared candidate manifests;0 production exploit remediations claimed.** Pillow/setuptools major upgrades and Vitest's transitive major are explicitly pending separate authorization. Black's unmatched Action path remains documented. Do not use the earlier temporary npm0 result as the final status: the restriction-compliant final result is2.

## Files, preservation and release blockers

Existing files modified:

- frontend/src/features/tv/api.js — minimal DAY/TIME normalization correction.
- frontend/package.json — exact Vite6.4.5 and retained Vitest5.0.0 pins.
- frontend/package-lock.json — Vite/source-map-js patch resolutions; no retained major upgrade.
- requirements.txt — Certifi, urllib3 and Mako compatible pins only.

New frontend regression file: frontend/src/features/tv/Phase62.test.jsx. New dedicated scripts, tests, fixtures, provenance/inventory receipts, isolated dependency directory, build/browser artifacts, summaries and blocker ledger are contained in ops/tv-series-phase62/. This report is the new Phase62 documentation; no Phase58/59/60/61 report or evidence was rewritten.

**Preservation PASS:849baseline entries checked;845unchanged;4authorized non-protected modifications;0unexpected differences.** Exact before/after hashes are in final-verification.json. Protected migration, Pinterest, shared Celery, authentication/recovery and production files remain unchanged. Historical Phase58 findings are preserved as POSTPONED, never resolved by this work.

ops/tv-series-phase62/release-blockers.json supersedes Phase61 by fingerprint. P2-05 TIME-event omission is RESOLVED with local contract/browser evidence. P1-03 gains dependency-remediation evidence but remains BLOCKED pending remaining findings, runtime/image assessment and independent acceptance. **P1resolved0;P1remaining9.** Native accessibility, PostgreSQL/migration/rollback, isolated QA, backup/recovery, shared-workstream, data-source and operations gates retain their prior restrictions; none is bypassed. Movie Expired remains disabled.

## Next action and approval boundaries

Highest priority: separately approve the scoped **Pillow13.0.0 local-only compatibility candidate** described in ops/tv-series-phase62/approval-requests.md. This is a major shared image dependency change; it cannot be applied under Task3 without new approval. Investigate exact format reachability and test current image consumers with synthetic data; do not modify protected Pinterest code or invoke publishing. Separately review approval for Vitest5.0.3 with why-is-node-running3.2.1. Setuptools84 is another distinct major/build scope; do not bundle approvals implicitly.

No production deployment, installation into running services, infrastructure investigation or migration repair is requested. Independent security approval remains PENDING. Phase58 remains POSTPONED. Production database/services UNCHANGED; deployment NO-GO.
