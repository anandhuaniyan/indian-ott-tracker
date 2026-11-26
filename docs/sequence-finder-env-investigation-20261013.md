# Sequence Finder release-plan environment investigation

Investigation complete. Primary classification: **GATE_COMPARATOR_DEFECT**. No repair or deployment was applied.

## Proven cause

The release-plan verifier reads `docker compose config --format json`, merges its environment strings directly with image defaults, and compares those strings to the running container. That printed JSON is a serialization-safe representation, not literal Engine environment values.

Installed Docker Compose is **5.5.1**. Its version-matched [`config.go`, lines 180–182](https://github.com/docker/compose/blob/v5.5.1/cmd/compose/config.go#L180) doubles every dollar sign in the printed content **after** resolving service environment files and serializing the model. This happens for JSON as well as YAML. In contrast, the [`create.go` Engine configuration path](https://github.com/docker/compose/blob/v5.5.1/pkg/compose/create.go#L275) uses the resolved service environment directly, passing it to `ToMobyEnv`; it does not consume `config`'s escaped printed JSON.

The first divergence is therefore **post-resolution output serialization**, followed by the verifier incorrectly treating that output as proposed runtime values. It is not a credential change, source-precedence mismatch, PowerShell transformation, whitespace problem, release-override environment change, or Sequence Finder application defect.

## Source and precedence evidence

The canonical API service uses `env_file` pointing to `C:\Users\anadh\Development\indian-ott-tracker\.env`. That file has exactly one definition of the variable. The API has no explicit environment entry/reference for this key, no applicable Docker image default, and no service secret/config mechanism supplying it.

The canonical Compose file exists and uses an environment block for other variables, but does not define or interpolate this key. The prior production release override, new Sequence Finder release override and rollback override all exist and contain **no environment block or definition of this variable**. Adding the Sequence Finder override leaves the serialized value identical to the canonical plan.

Node process environment and PowerShell Process/User/Machine scopes have no value for this key. Rendering with the key explicitly absent from the child process leaves the input identity unchanged. Thus the current configured source is the project `.env` through the API's `env_file`. The already-running container has that exact logical identity. This proves current reproducibility; it does not claim historical shell process auditing at the time the container was originally created.

Source definitions are recorded by names/paths and presence only. Values never appear in evidence. The source quote delimiters, if present, are parsed as syntax solely for inspection; no trimming, whitespace normalization or production-dollar rewriting occurred.

## Exact stage identities

Project `.env` logical value, Compose input and running container value all have this complete-value SHA256:

`c5d10a29742c2b6a1e0026e0ad815ba0ed51b03f36d7081bf8252155d1402712`

Canonical and proposed release **serialized JSON** and the failed comparator's literal proposed value have this complete-value SHA256:

`41f78eeaa4e0646d898224dd706d43d4d1428c408119df7740619ab1627ce5ce`

The inferred Engine value from the proven canonical env-file resolution remains the first SHA256; no new container was created to obtain it. Distinguish that from the failed gate's serialized-value projection, which uses the second SHA256.

The resulting full-environment fingerprints reproduce the original failure exactly:

- Running semantic fingerprint: `e03ad8ae8aac760a7b93df8dfa97b135b73dbd45413511c9eb32ab36657d93ad`.
- Incorrect serialized-plan projection: `2067758464af062cae21c710d7f79430da987110f8578013d24c1ee7d5682775`.

Source, input, running and serialized value classifications: CR, LF, trailing CR/LF, BOM, leading/trailing spaces and logical surrounding quote characters are all **false**. Parsing remains first-equals, exact-value, ordinal-key hashing; malformed/duplicate environment input fails closed. `.env` has one definition. `--no-interpolate` leaves this env-file value unresolved rather than furnishing runtime evidence, so it is **not** used as a substitute comparator or suggested bypass.

Answer to current canonical Compose reproducibility: **YES for the resolved environment used by container creation; NO if the escaped printed JSON is misread literally.** No current canonical credential drift was found.

## Synthetic reproduction

New evidence: `ops/sequence-finder-release-20261013/env-investigation-20261013-attempt2/`.

Ten checks passed using only fake values and `docker compose config`: bcrypt-like and Argon2-like dollar patterns, already doubled dollars, literal braced-variable syntax, special characters, env-file values, environment mapping/list, single-quoted YAML, escaped YAML, and shell precedence. Output serialization consistently adds escaping after resolution. Shell overrides win for interpolated mapping/list values but do not replace a literal service env-file value.

No containers or networks were created. No production secret was used as synthetic fixture data. An initial fake-value assertion was corrected because JavaScript replacement-string `$$` itself means a literal dollar; a replacement callback correctly expresses two dollars in the fake fixture. This did not alter any production value or comparator.

The initial investigation probe assumed `--no-interpolate` had resolved an environment field and failed on an absent field. Its production snapshot remains in `env-investigation-20261013/`; a new directory retained the successful safe probe. No secret appeared in that exception.

## Minimal repair recommendation — NOT APPLIED

Repair only the release-plan verifier's **representation boundary**. Its comparison must use proven logical resolved environment values, not serialization-escaped printed strings. Any inverse-serialization projection must be generic, version-aware, source/provenance-checked and round-trip-verified; it must preserve genuine dollar characters and doubled dollars exactly. Never blindly replace dollar pairs or substitute an input merely because its variable name matches.

Keep the actual exact-value semantic comparator, duplicate/malformed checks and every production safety gate intact. Require negative regression tests for a changed credential/value, changed source precedence, genuine doubled dollars, missing/extra keys, malformed/duplicate entries, embedded equals, whitespace, CR/LF and unsupported/unproven serialization. Compare every environment variable, not just this key; preserve image-default and Compose precedence. Existing established sanitized hashing helpers can remain unchanged.

Files requiring authorized repair:

- `C:\Users\anadh\Development\indian-ott-tracker\ops\sequence-finder-release-20261013\verify-release-plan.cjs`.
- A new focused orchestration regression test, proposed path `C:\Users\anadh\Development\indian-ott-tracker\ops\sequence-finder-release-20261013\test-release-plan-environment.cjs`.

No `.env`, Compose release override, application runtime, Sequence Finder source, nginx, worker, database or candidate-image modification is required. The release override should continue to have **no environment block**. No rebuild, password rotation, migration or production restart is needed for this repair.

The historical `prepare-env-baseline.cjs` independently documents a similar source-proven serialization distinction, but it was **read only**, not executed, copied into the verifier, or used to revise a baseline during this investigation.

## Production preservation

Initial and final unchanged production gates passed. Evidence: `production-env-investigation-before.json`, successful probe's `production-before.json`, and `production-env-investigation-after.json`. Approved API/frontend/worker image IDs, all seven production identities, restart counts, health, schema, mounts/volumes, network membership/aliases, c12 revision and semantic environment remain unchanged. Catalogue remains 24 with no Sequence Finder. Both exact candidate image IDs were independently rechecked and remain present. Original failed-plan and preparation/retry evidence were not overwritten.

## Required final report

```text
INVESTIGATION_RESULT: PASS
ROOT_CAUSE_CLASSIFICATION: GATE_COMPARATOR_DEFECT
ROOT_CAUSE: Serialized Compose JSON dollar escaping was incorrectly treated as literal Engine environment values by verify-release-plan.cjs.
FIRST_DIVERGENCE_STAGE: Compose config output serialization after service env-file resolution; propagated by the literal JSON-to-runtime projection.
RUNNING_ADMIN_PASSWORD_HASH_SHA256: c5d10a29742c2b6a1e0026e0ad815ba0ed51b03f36d7081bf8252155d1402712
CANONICAL_SOURCE_ADMIN_PASSWORD_HASH_SHA256: c5d10a29742c2b6a1e0026e0ad815ba0ed51b03f36d7081bf8252155d1402712
COMPOSE_RENDERED_ADMIN_PASSWORD_HASH_SHA256: 41f78eeaa4e0646d898224dd706d43d4d1428c408119df7740619ab1627ce5ce
PROPOSED_CONTAINER_ADMIN_PASSWORD_HASH_SHA256: c5d10a29742c2b6a1e0026e0ad815ba0ed51b03f36d7081bf8252155d1402712 (logical Engine projection; no container created)
FAILED_GATE_LITERAL_PROPOSED_VALUE_SHA256: 41f78eeaa4e0646d898224dd706d43d4d1428c408119df7740619ab1627ce5ce
PLAINTEXT_SECRET_EXPOSED: NO
CURRENT_CANONICAL_COMPOSE_REPRODUCES_RUNNING_VALUE: YES
SEQUENCE_FINDER_CAUSED_MISMATCH: NO
CANDIDATE_APPLICATION_DEFECT: NO
CANDIDATE_IMAGES_NEED_REBUILD: NO
MIGRATION_REQUIRED: NO
MINIMAL_REPAIR: Correct the orchestration verifier's serialized-model/runtime representation boundary with provenance and round-trip proof; retain exact semantic comparison and all guards. NOT APPLIED.
FILES_REQUIRING_REPAIR: ops/sequence-finder-release-20261013/verify-release-plan.cjs plus new focused orchestration tests
GATE_WEAKENING_REQUIRED: NO
PRODUCTION_MODIFIED_BY_INVESTIGATION: NO
PRODUCTION_DEPLOYED: NO
PRODUCTION_API_UNCHANGED: YES
PRODUCTION_FRONTEND_UNCHANGED: YES
PRODUCTION_WORKER_UNCHANGED: YES
PRODUCTION_REVISION: c12a2026merge
PRODUCTION_SCHEMA_UNCHANGED: YES
PRODUCTION_ENVIRONMENT_UNCHANGED: YES
PRODUCTION_CATALOGUE: 24
SAFE_TO_APPLY_NARROW_ENV_PLAN_REPAIR: YES (requires separate authorization; implementation/regression validation still required)
SAFE_TO_REQUEST_CONTROLLED_PRODUCTION_RELEASE: NO
```

STOP. This investigation does not authorize repair or deployment.
