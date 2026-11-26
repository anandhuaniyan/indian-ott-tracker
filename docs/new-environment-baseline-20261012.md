# NEW environment baseline and release-gate evidence

Completed locally with read-only production inspection. **No deployment is authorized or executed by this task.** The historical failed attempt remains UNKNOWN and its evidence has not been rewritten.

## New baseline

`ops/reconciled-release-20261012/live-evidence/new-env-baseline.json` is explicitly marked `NEW_CURRENT_PRODUCTION`. It binds sanitized evidence to the current rollback API container, old production API image, capture timestamp, Compose project `indian-ott-tracker`, and revision `c12a2026merge`. Publication was exclusive and occurred only after two independent inspections matched and final identity/schema/connectivity checks passed.

The evidence contains ordered variable names, count, presence, per-value SHA256 and **UTF-8 byte length**, ordered whole-array hash, canonical semantic hash, and validation statuses. No raw environment values were persisted. Earlier `before.json`, rollback records, and historical hashes remain preserved.

## Environment gate changes

`env-evidence.cjs` implements validated canonical environment hashing. It splits on the first equals, preserves the entire remaining value including whitespace/embedded equals, rejects non-array/non-string/NUL/empty-key/malformed/duplicate inputs, sorts keys with deterministic ordinal comparison, serializes the ordered `KEY=VALUE` strings as a JSON array, and hashes that JSON with SHA256.

The existing ordered hash remains available as `envOrderHash` and compatibility alias `envHash`. `envSemanticHash` is used for API equality against the explicit NEW baseline only after successful input/evidence validation, exact key-set matching, and per-value hash/byte-length comparison. Missing baseline or mismatched baseline identity/project/revision fails closed. Other services retain their existing environment comparison; no unrelated guard was altered.

The real release gate now saves immutable sanitized evidence for all inspected containers immediately after inspection, **before all environment and subsequent assertions**. Invalid entries retain index/reason only, not raw input. Thus changed/malformed/duplicate environments leave diagnostic evidence even when the gate throws. Attempt files are uniquely named and exclusively created; write failures also stop the gate.

Exact source diff: `ops/reconciled-release-20261012/evidence/release-gate-env-change.diff`.
Classification of every gate change:

- Import environment evidence/hash helpers.
- Build and persist sanitized attempted environment records before assertions.
- Validate inputs and retain both hash forms in snapshots.
- Compare the API against a specifically identified new semantic baseline; leave all other environment guards unchanged.

All identity, image, command, health, restart, mount, network, database revision, schema, count, API probe, nginx, and frontend gates are otherwise unchanged. PowerShell precheck/normalization, release/rollback overrides, backup scripts and application code were not edited by this task.

## Offline candidate reconstruction

Used only Docker image inspection and Compose config/interpolation-input inspection, not container creation or startup. Old/candidate image defaults are identical. Base/release Compose environment mappings are equal.

Serialized Compose output doubles literal dollars in `ADMIN_PASSWORD_HASH`. The analysis uses the interpolation input only after verifying that re-escaping that input reproduces the serialized representation exactly. No arbitrary trimming, blanket unescaping, or runtime normalization is performed. Sanitized serialized representation, interpolation input, image defaults, and reconstructed candidate evidence are separate files in `live-evidence`.

The reconstructed intended candidate has 76 keys, identical exact values, no duplicates or malformed entries, and the same semantic hash as the NEW current baseline. Reconstructed order differs; this is not a claim about the ordering of a future actual Docker container. No disposable runtime container was required. Future actual candidate verification remains mandatory before deployment can be accepted.

## Tests actually run

- 19 environment helper fixtures passed, including all requested A–N cases, UTF-8 byte lengths, identical duplicates, non-array input, invalid attempt persistence, and missing-baseline fail-closed behavior.
- Four VM integration fixtures executed the **actual release-gate source** with Docker fully mocked: reordered semantic match accepted; changed configuration rejected with evidence saved; duplicate rejected with evidence saved; protected PostgreSQL identity change still rejected.
- Node syntax validation of the modified gate passed.
- Two independent production inspections matched entry count, semantic hash, ordered hash and all per-key hashes/lengths.
- Final read-only check confirmed all seven service IDs/images/restarts/health unchanged, revision c12 unchanged, schema hash unchanged, Redis PONG, and recorded six counts.

Synthetic fixture results: `evidence/env-fixtures-lIuqW2/results.json` and `evidence/release-gate-env-test-results.json`. No real secrets were written in test fixtures. Gate tests did not contact Docker or production.

## Remaining release prerequisite

**The environment preparation is PASS, but SAFE_TO_RETRY_CONTROLLED_RELEASE is NO at this stopping point.** The untouched `precheck-c12.ps1` still pins pre-rollback API container `69d9bdd279ea1358a1d6b936586f1ea007ed354ce7ca5d2baf15b1fed0f19a7f`, whereas the verified current rollback API container is `0834b0fb6f8ceb652902c9ce5e61d04b891e0c22cabe373bf118bae6ab4607d9`. This is a known identity-baseline mismatch from the authorized rollback, not an unexpected new replacement. No identity guard was weakened or updated here.

Separate authorization is needed to reconcile that API identity baseline, rerun the complete precheck and backup suitability/image/topology gates, and then retry the controlled release. This report does not authorize or perform any of those actions.

## Requested final report

```text
NEW_ENV_BASELINE_CREATED: YES
BASELINE_CONTAINER_ID: 0834b0fb6f8ceb652902c9ce5e61d04b891e0c22cabe373bf118bae6ab4607d9
BASELINE_API_IMAGE: sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5
BASELINE_REVISION: c12a2026merge
BASELINE_ENV_ENTRY_COUNT: 76
BASELINE_ORDER_HASH: b3d29f7442b0f5312cbcc7d97e96bd81eb7cee1e3f03bb55feb9ee05f96337c7
BASELINE_SEMANTIC_HASH: e03ad8ae8aac760a7b93df8dfa97b135b73dbd45413511c9eb32ab36657d93ad
BASELINE_DUPLICATES: NONE
BASELINE_MALFORMED: NONE
SEMANTIC_HASH_IMPLEMENTATION: PASS
ORDER_HASH_RETAINED: YES
RAW_SECRETS_PERSISTED: NO
EVIDENCE_WRITTEN_BEFORE_ASSERTION: YES
OFFLINE_ENV_TESTS: PASS (19 helper + 4 real-gate mocked integration)
CURRENT_BASELINE_REPEAT_CAPTURE: PASS
CANDIDATE_ENV_KEY_SET_MATCH: YES (offline intended environment)
CANDIDATE_ENV_VALUES_MATCH: YES (offline intended environment)
CANDIDATE_ENV_SEMANTIC_HASH_MATCH: YES (offline intended environment)
CANDIDATE_ENV_ORDER_MATCH: NO (offline reconstruction order; not actual attempted runtime)
DISPOSABLE_RUNTIME_ENV_CHECK: NOT REQUIRED
HISTORICAL_FAILURE_RECLASSIFIED: NO — remains UNKNOWN
OTHER_SAFETY_GUARDS_CHANGED: NO
CURRENT_API_IMAGE: sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5
CURRENT_FRONTEND_IMAGE: sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1
CURRENT_WORKER_IMAGE: sha256:ff7b605966ce4f1797eab38b0306ab6d1026ec9bdc6794bfe8819ea4424432fd
CURRENT_REVISION: c12a2026merge
CURRENT_MOVIES: 47171
CURRENT_USERS: 10
CURRENT_GAME_SCORES: 9
CURRENT_MULTIPLAYER_MATCHES: 21
CURRENT_SUPPORT_CONTRIBUTIONS: 5
CURRENT_MOVIE_REQUESTS: 34
PRODUCTION_DEPLOYED: NO
PRODUCTION_RESTARTED: NO
PRODUCTION_MIGRATED: NO
SAFE_TO_RETRY_CONTROLLED_RELEASE: NO — separate API identity-baseline reconciliation and authorization required
```

Six services are healthy. Cloudflared is running without a configured Docker healthcheck. All seven restart counts remain zero. No production scores, notifications, account writes or other data mutations were performed.

## Changed source files

- `ops/reconciled-release-20261012/release-gate.cjs`
- `ops/reconciled-release-20261012/env-evidence.cjs`
- `ops/reconciled-release-20261012/prepare-env-baseline.cjs`
- `ops/reconciled-release-20261012/test-env-evidence.cjs`
- `ops/reconciled-release-20261012/test-release-gate-env.cjs`
- This report.

Generated sanitized evidence is under `live-evidence` and `evidence`; the previous investigation's sanitized final-check JSON was refreshed. Production images/configuration and the working-tree application remain untouched.
