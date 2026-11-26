# API environment fingerprint investigation — read-only

## Outcome

The historical failure remains **UNKNOWN**, not proven ORDER_ONLY. The current rolled-back API and the reconstructed intended candidate environment have exactly the same 76 keys and byte-for-byte values. Neither has duplicate or malformed entries. However, neither the original pre-release nor attempted-candidate raw `Config.Env` array was retained, so their hashes cannot establish semantic equality or recover their entry counts/order.

No production deployment, recreation, restart, migration, environment change, or safety-gate edit occurred during this investigation.

## Evidence availability

`live-evidence/before.json` retains only the ordered SHA256 of the original API environment. `release-gate.cjs` calculated the attempted-candidate fingerprint in memory, asserted equality, and threw **before** writing the phase snapshot. `live-evidence/rollback.json` also retains only the fingerprint. `evidence/production-before-private.out` has seven identity/mount/network records, not environment arrays. Searching existing release evidence did not locate the missing historical arrays.

The current rollback container was inspected read-only. Its raw array was used only in memory; the persisted investigation contains names, presence, SHA256, lengths and order, never raw values.

Evidence and reproducible analysis:

- `ops/reconciled-release-20261012/live-evidence/environment-investigation.json`
- `ops/reconciled-release-20261012/investigate-env.cjs`

## Image defaults, Compose configuration, and runtime

Docker Compose version: 5.5.1. Docker Engine version: 29.8.2.

Old and approved candidate image-default environment arrays are identical in values and order: `PATH, LANG, GPG_KEY, PYTHON_VERSION, PYTHON_SHA256, PYTHONDONTWRITEBYTECODE, PYTHONUNBUFFERED`.

Base Compose and release override API environment mappings compare equal. The override does not introduce any environment differences. Compose config emits its 69 injected variables alphabetically, while the current runtime has those 69 in non-alphabetical order followed by the seven image defaults. Exact variable-name orders are recorded in the sanitized JSON. The offline reconstructed array deliberately starts from the seven image defaults and merges Compose settings; its order is **not claimed** to be Docker's candidate creation order.

The current runtime ordered hash is `b3d29f7442b0f5312cbcc7d97e96bd81eb7cee1e3f03bb55feb9ee05f96337c7`. This differs from both earlier recorded ordered hashes. That demonstrates that ordered fingerprints alone are insufficient evidence of which configuration changed, not that the earlier mismatch was necessarily harmless.

### Compose serialization escaping — confirmed, not real value drift

An initial direct comparison against serialized Compose JSON found one apparent change:

- Name: `ADMIN_PASSWORD_HASH`
- Current/interpolation-input length: 118
- Current/interpolation-input SHA256: `c5d10a29742c2b6a1e0026e0ad815ba0ed51b03f36d7081bf8252155d1402712`
- Serialized config length: 121
- Serialized config SHA256: `41f78eeaa4e0646d898224dd706d43d4d1428c408119df7740619ab1627ce5ce`

`docker compose config --environment` supplies the original interpolation input, which exactly matches runtime. The serialized config value equals that input with each literal dollar doubled. Only this key contains doubled dollars in serialized output. The offline analysis corrects this representation only after proving the exact escaped-to-input relationship. It does **not** trim, unescape, or normalize arbitrary runtime values. All 76 current runtime and intended candidate values then compare equal.

### Limits of the root-cause finding

There is no evidence that the clean image changed image-default ENV order. Current runtime order differs from the config renderer and offline merge representation. But the attempted creation order and original creation order are unavailable; it is not possible to distinguish a creation/ordering difference from historical value drift using their hashes. The root cause of the **failed historical comparison** therefore remains unproven.

## Application configuration coverage

All present environment keys were compared exactly, including database/Redis, secret/admin auth, TMDB/OMDb/IMDb/provider, SMTP/email, Discord, CORS (`FRONTEND_ORIGINS`), public/Vite URLs, mode/logging, reconciliation/AI, and other injected settings. No present key differs in the **current-versus-intended** comparison.

Explicit TURN/STUN/voice, rate-limit, Reader, upload/storage and Celery-specific keys are absent from both those environment maps. Absence is not evidence that application defaults are identical: candidate application code contains reviewed feature changes, and defaults/file configuration are not recovered by an environment fingerprint. The historical raw environments are also missing. Consequently `EFFECTIVE_CONFIG_IDENTICAL` is UNKNOWN for the historical release comparison. No production API import/write or candidate execution was used to conceal this limitation.

## Proposed algorithm — not applied to any gate

The existing gate is JavaScript, not PowerShell. Eleven synthetic Node tests passed: reordered equal environments, changed/missing/extra values, duplicates, malformed/no-equals entry, empty key, NUL, non-string, embedded equals preservation, and secret-safe diagnostic output.

Proposed future helper/diff, **review only**:

```javascript
function semanticEnvironmentHash(entries) {
  if (!Array.isArray(entries)) throw new Error('Invalid environment array');
  const values = new Map();
  for (const entry of entries) {
    if (typeof entry !== 'string') throw new Error('Invalid environment entry');
    const equals = entry.indexOf('=');
    if (equals <= 0 || entry.includes('\0')) throw new Error('Malformed environment entry');
    const key = entry.slice(0, equals), value = entry.slice(equals + 1);
    if (values.has(key)) throw new Error('Duplicate environment key');
    values.set(key, value);
  }
  const canonical = [...values].sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0)
    .map(([key, value]) => key + '=' + value);
  return crypto.createHash('sha256').update(JSON.stringify(canonical), 'utf8').digest('hex');
}
// Proposed only, not authorized/applied:
// envHash: hash(JSON.stringify(c.Config.Env))
// becomes:
// envOrderHash: hash(JSON.stringify(c.Config.Env)),
// envSemanticHash: semanticEnvironmentHash(c.Config.Env)
// Safety assertion would compare envSemanticHash only after validated captures.
```

JSON array serialization provides unambiguous entry boundaries, deterministic ordinal sorting, and exact values including embedded equals/whitespace. No raw values are logged. Historical ordered hashes cannot be converted into semantic hashes. The proposal cannot be substituted into the existing baseline or used to justify deployment without fresh, approved baseline evidence and explicit authorization.

## Final requested report

```text
PRE_RELEASE_ENV_FINGERPRINT: bc53292e233dce6bc4949e55a9a6109d3f9df42f0e2507b1789646c91bcf4823
CANDIDATE_RUNTIME_ENV_FINGERPRINT: f98948efe4de3481d0376d5c44db54fe26e567ecddb94a739bb3f37beb378d1e
ENV_ENTRY_COUNT_PRE_RELEASE: UNKNOWN — raw array not retained
ENV_ENTRY_COUNT_CANDIDATE: UNKNOWN — attempted raw array not retained
ENV_KEY_SET_IDENTICAL: UNKNOWN historically; YES current vs reconstructed intended candidate (76)
ENV_VALUES_IDENTICAL: UNKNOWN historically; YES current vs reconstructed intended candidate
ENV_ORDER_IDENTICAL: NO historically (different fingerprints); exact historical orders unavailable
DUPLICATE_ENV_KEYS_PRESENT: NO current/reconstructed; UNKNOWN historically
MALFORMED_ENV_ENTRIES_PRESENT: NO current/reconstructed; UNKNOWN historically
MISSING_KEYS: NONE current/reconstructed; UNKNOWN historically
ADDED_KEYS: NONE current/reconstructed; UNKNOWN historically
CHANGED_KEYS: NONE current/reconstructed; UNKNOWN historically
ORDER_DIFFERENCE_SUMMARY: current runtime 69 injected variables then 7 defaults; renderer alphabetic; historical orders unavailable
IMAGE_DEFAULT_ENV_DIFFERENCE: NONE — identical values and order
COMPOSE_ENV_DIFFERENCE: NONE between base/release definitions; one verified serialized dollar-escaping representation difference vs runtime
RUNTIME_ENV_DIFFERENCE: historical fingerprint mismatch confirmed; historical semantic difference UNKNOWN
EFFECTIVE_CONFIG_IDENTICAL: UNKNOWN for historical comparison
ENV_DRIFT_CLASSIFICATION: UNKNOWN
ROOT_CAUSE: historical raw environment arrays were not retained; ordered fingerprint failure cannot be uniquely attributed
CURRENT_API_IMAGE: sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5
CURRENT_API_HEALTH: healthy; restart count 0
CURRENT_REVISION: c12a2026merge
CURRENT_MOVIES: 47171
CURRENT_USERS: 10
CURRENT_GAME_SCORES: 9
CURRENT_MULTIPLAYER_MATCHES: 21
CURRENT_SUPPORT_CONTRIBUTIONS: 5
CURRENT_MOVIE_REQUESTS: 34
PRODUCTION_MODIFIED_BY_THIS_INVESTIGATION: NO
SAFE_TO_CHANGE_ENV_FINGERPRINT_GUARD: NO — historical ORDER_ONLY prerequisites not proven
RECOMMENDED_NEXT_ACTION: review missing-evidence limitation; authorize explicit new baseline/capture policy before any guard repair or release retry
```

The current rollback API container remains `0834b0fb6f8ceb652902c9ce5e61d04b891e0c22cabe373bf118bae6ab4607d9`. Frontend, PostgreSQL, Redis, worker, beat and cloudflared identities match rollback evidence; all restart counts 0, six healthy, cloudflared running without a configured healthcheck. Worker image remains `sha256:ff7b605966ce4f1797eab38b0306ab6d1026ec9bdc6794bfe8819ea4424432fd`. No secret contents appear in this report.

Revalidation for the repeated identical request: 2026-10-12 13:26:43 UTC (21:26:43 Singapore). All eleven offline fixtures passed again; current/reconstructed maps remain identical. Movie count increased by 103 since the prior investigation, consistent with ongoing ingestion; the other five recorded counts are unchanged. All seven production identities, images, health states and zero restart counts were independently reconfirmed. Historical evidence remains unavailable, so the classification and stop decision are unchanged.
