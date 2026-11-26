# Phase 62 addendum — approved Pillow 13 local compatibility candidate

## Outcome and authorization

**Local Pillow compatibility: PASS for the covered Windows/Python3.12 paths. Broader media integration qualification: PARTIAL.** No new image or regression failure was observed against the same baseline. The sole existing-file change in this approved follow-up is `requirements.txt`: `pillow==12.3.0` -> `pillow==13.0.0`. This is a local source candidate, not a production installation or complete release acceptance.

The owner explicitly approved the Pillow13 local candidate in `ops/tv-series-phase62/approval-requests.md`, including non-protected dependency updates, compatibility/media/regression tests and rollback of only this upgrade if it fails. That authorization does not cover Vitest's transitive major upgrade or setuptools84; neither was applied. Phase58 remains POSTPONED. No production, Docker, migration execution, backup/restore, VM or protected-source change occurred.

This addendum and `ops/tv-series-phase62/pillow13/` preserve the preceding Phase62 report, manifests, scans and evidence unchanged. The new blocker ledger supersedes the preceding ledger by SHA-256 rather than rewriting its historical results.

## Candidate provenance and compatibility assessment

The candidate uses the published CPython3.12 Windows AMD64 wheel `pillow-13.0.0-cp312-cp312-win_amd64.whl` from PyPI/files.pythonhosted.org. SHA-256:

`ff3fe9eb621fbb9db4c4be33ab946f6bac5f98ab50ca8d3260503653656c961b`

The downloaded bytes matched PyPI metadata before extraction. The artifact was not yanked; its wheel tag matches this interpreter/platform. Extraction rejected path escapes, .pth files and .data installation hooks. No source build or package installation script ran. The wheel and receipt are retained; runtime receipts confirm the candidate imports from its dedicated `python-patches/PIL` directory. The prior Certifi/urllib3/Mako candidate patches remain in the parent isolated directory; they were not reinstalled or altered.

Pillow13 requires Python>=3.11. This test interpreter is Python3.12.10. The repository Dockerfile declares python:3.12-slim, a static prerequisite match only; no deployed image was inspected or changed. The publisher lists Python3.10 removal, changes to certain obsolete APIs and image-mode behavior. A targeted application source scan found no uses of the removed APIs checked. The tests exercise existing RGB/RGBA, EXIF, alpha, resize, drawing and upload paths rather than assuming a major release is compatible. [Publisher release notes](https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html), [PyPI metadata](https://pypi.org/pypi/pillow/13.0.0/json).

Native codec versions are recorded in `codec-features-13.0.0.json`, including WebP1.6.0, libjpeg-turbo3.2.0, FreeType2.14.3 and libtiff4.7.2. This inventory is not an independent vulnerability scan of every bundled native library. Windows wheel tests do not qualify the Linux wheel, live container, all font rendering, every supported image plugin or every advisory exploit. No byte-for-byte rendering equivalence is claimed across every codec/font.

The shared host Python installation remains Pillow12.3.0. No production package inventory or runtime remediation is claimed. Only the candidate requirement pin was promoted after direct compatibility and baseline-comparison evidence.

## Image-processing and media checks

`test_pillow_compat.py` runs the same25 cases against baseline12.3.0 and candidate13.0.0. Both runs: **25passed,0failed**. Cases cover:

- Actual PNG/JPEG/WebP screenshot validation and private storage/read/delete round trips, with unchanged MIME and extension contracts.
- Existing artwork cache and image-health consumers with synthetic files and mocked HTTP responses; no external fetches.
- Malformed, truncated, empty, forbidden-type and mismatched MIME inputs.
- Existing5MiB input-byte limit and decompression warning/error rejection using tiny images and a test-local pixel threshold, without a large allocation or production policy change.
- PNG Unicode metadata, JPEG/WebP EXIF orientation, lossless alpha compositing/resize and animated WebP frame order.
- Font measurement, drawing, cropping and blur.
- The unmodified pure pin renderer with synthetic artwork and branded-only input, writing1000x1500RGB PNGs solely under the candidate test directory. No Pinterest publisher, scheduler, API, database or credentials were invoked; protected Pinterest sources were unchanged.

Existing screenshot and selected reader/artwork integration nodes were also run unchanged. **Baseline:11passed,4failed. Candidate:11passed,4failed.** The same four tests fail at the same503 status expectations:

1. `test_screenshot_names_are_unique_and_admin_can_view_image` — protected admin login returns503 instead of200.
2. `test_uploads_stay_private_until_referenced_by_publication` — protected reader asset upload returns503 instead of201.
3. `test_animated_creature_upload_budget` — protected upload returns503 before the frame-budget assertions.
4. `test_horror_event_configuration_and_recorded_media_ownership` — protected upload returns503 before media-ownership assertions.

`failure-comparison.json` matches test names and failure messages after removing nondeterministic object-memory addresses only. No status/result mismatch is masked. These are not passing end-to-end acceptance scenarios and were not skipped, xfailed, patched or relabeled successful.

Two separate diagnostics confirm the real admission middleware returns `Authentication recovery quarantine` on the affected admin/reader paths **before image decoding**; the decoder is required not to be called. Both diagnostics pass without overriding recovery admission. They explain the failures' independence from the Pillow decoder; they do not replace the failed integration tests. Owning-workstream qualification remains necessary. No protected authentication/recovery fix or bypass was attempted.

## Fresh regression results

All following results were executed for this candidate; they are not historical Phase62 totals:

- **Direct image compatibility:25passed,0failed** under Pillow13; the same25 pass under baseline12.3.
- **Existing media integration:11passed,4failed** under each version, as documented above.
- **Recovery-boundary diagnostics:2passed,0failed**, confirming fail-closed behavior rather than bypassing it.
- **Existing TV/backend contracts:228passed,0failed**.
- **Existing backend audit:68passed,1failed,9skipped**.
- **Backend calendar contract:8passed,0failed**; generated fixtures remain in this candidate directory, not earlier evidence.
- **Combined backend:304passed,1failed,9skipped**, separate from the media/compatibility suites. Security subset overlaps this total and is not added again.
- **Dependency compatibility:8passed,0failed**, preserving the previously approved Certifi/urllib3/Mako checks.
- **Security subset:7passed,0failed,29deselected**.
- **Relevant frontend suite:299passed,0failed**, using the existing TV/Public/Search/MovieCollections scope and synthetic fetch fixtures.

The backend failure remains `test_lineage_planner_never_treats_old_parent_as_tv_only`, importing protected `alembic/versions/20241027_add_pinterest_columns.py` line1 with SQL-style -- syntax. It was not repaired or bypassed. The9 PostgreSQL-only skips are not passes. Existing media deprecation warnings remain visible. No migration upgrade/downgrade test was executed in this follow-up; the selected reader media nodes exclude the migration-round-trip node. SQLite test schemas are synthetic fixtures only.

No browser suite or native assistive-technology test was rerun: the synthetic browser app does not execute Pillow, and no frontend source or frontend dependency changed. The earlier110 Chromium/WebKit and42 automated accessibility checks remain historical evidence, not new Pillow qualification. Native Narrator acceptance remains BLOCKED/OUTSTANDING.

## Advisory reassessment

Fresh scans reused the official npm bulk and OSV endpoints, sending public package names/versions and advisory IDs only. Responses, range checks, withdrawal checks, alias groups and timestamps are retained under this candidate directory.

- Pillow: **41deduplicated matches before ->0after** for the13.0.0 candidate.
- Python requirements overall: **43before ->2after**.
- npm lockfile: **2before ->2after**, unchanged @vitest/mocker findings.
- New advisory issues relative to the preceding candidate: **0identified**.
- Remaining Python issues: Black26.5.1 `GHSA-cg8m-r9f2-5wm2` (HIGH; GitHub Action required-version path not identified in repository workflows), and setuptools83.0.0 `GHSA-xmj3-9gf7-h52w` (LOW; legacy Windows wheel-installation path, actual exposure unverified).

The remaining severity totals are1high/0critical in Python,1low in Python, and2moderate npm matches. Advisory removal is evidence about declared package/version affected ranges, not proof of production remediation or exhaustive vulnerability absence. OS/container/native dependency SBOM coverage and independent security approval remain outstanding. The host and production services were not upgraded.

## Preservation, rollback and remaining gates

`before.json` captured2243 existing source/evidence paths before this follow-up. `preservation.json` verifies **2242unchanged,1authorized requirements.txt change,0unexpected changes**. The replacement is byte-exact; no other requirement pin changed. Protected migration, Pinterest, shared Celery, authentication/recovery, production files and all prior Phase58/59/60/61/62 evidence remain unchanged.

Rollback was not needed: no new Pillow-specific compatibility failure appeared. If subsequent candidate checks reveal one, rollback is limited to the single Pillow requirement change: confirm requirements.txt SHA-256 equals `requirements-change.json` afterSHA256, restore the byte-exact `requirements-before.txt`, and verify beforeSHA256. Stop if another session has changed the file. Do not reset Git, alter other dependency fixes, uninstall shared packages, delete evidence, modify protected consumers or touch production. The isolated candidate wheel and results remain evidence.

The candidate `release-blockers.json` records the new evidence while retaining **9P1 blockers,0resolved**. Independent security approval remains PENDING. Full media end-to-end acceptance is partial because of the four matching admission denials; PostgreSQL/migration, isolated runtime, operational and manual accessibility requirements remain unresolved. Phase58 remains POSTPONED, not satisfied by this local work.

Next locally actionable security work is the separately approved Vitest/mock-server dependency candidate including its transitive helper major, or targeted reachability/packaging review of the remaining findings. That work is not authorized by this Pillow-only approval and was not performed. Do not change protected recovery behavior to make the blocked media tests pass. No production deployment is authorized.

## Evidence

- `ops/tv-series-phase62/pillow13/wheel-receipt.json` — artifact, interpreter and SHA-256.
- `test-summary.json`, XML/log files and per-run runtime receipts — exact fresh results/import paths.
- `failure-comparison.json` and `gate-diagnostics.xml` — baseline/candidate denials and actual boundary behavior.
- `dependency-delta.json`, npm/OSV response files and advisory-query-receipts.json — current scans.
- `requirements-change.json`, `requirements-before.txt`, `preservation.json` — scoped change and rollback fingerprints.
- `release-blockers.json`, `ARTIFACT-MANIFEST.json` — current gate status and evidence binding.

PRODUCTION DATABASE: UNCHANGED. PRODUCTION SERVICES: UNCHANGED. DEPLOYMENT: NO-GO.
