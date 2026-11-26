# Phase 45 — Authoritative provider source qualification

28 October 2026. **PARTIAL. No authoritative expiry source is qualified.**
Movie Expired remains disabled; production deployment remains **NO-GO**.
The offline verification prototype and regression checks pass, but synthetic
receipts do not meet the genuine-source completion criterion. PostgreSQL
migration and rollback validation remain **PENDING**.

## Preflight and findings

Read the Phase 43/44 reports and inspected the actual expiry contract, standalone
schema tooling, discovery API rejection, disabled frontend option and dedicated
tests. Phase 44 supplied a pure Evidence classifier and prepared local migration;
it did not supply a source verifier, trusted writer or qualified source registry.
No existing file, protected migration or earlier evidence package was changed.

Public source research took place on 28 October 2026; the qualification ledger
is `ops/tv-series-phase45/source-qualification.json`. It stores references and
review outcomes, not full articles, credentials or real expiry records.

## Investigated providers and source evidence

- **Netflix — selected public candidate, UNQUALIFIED.** The current Tudum
  departure article is dated 22 October 2026 and explicitly scopes its list to
  the US. It names movies and departure days, but does not establish a qualified
  exclusive expiry instant/timezone or collection/retention permission. It must
  not be applied to India or Singapore. Its rendered recommendations vary by
  region, which further limits reproducible capture.
  [Official departure article](https://www.netflix.com/tudum/articles/whats-leaving-netflix).
  Provider help also documents title-detail departure notices; that is a
  collection lead, not a title-specific accepted receipt.
  [Official notice help](https://help.netflix.com/en/node/41298).
- **Prime Video — strongest structured partner candidate, UNQUALIFIED.** Its
  Offer Status API documents title IDs, territories, license types and windows.
  It requires partner onboarding; no entitlement, authorized sample or retention
  terms were available. Ready combines unreleased, removed and expired cases,
  so that status cannot establish expiry. No authenticated API was called.
  [Official partner API](https://videocentral.amazon.com/support/offer-status-api?language=en_US).
- **JioHotstar — UNQUALIFIED / access blocked.** The current India terms URL
  returned an access-restriction page. No alternate location, account, private
  API, VPN or bypass was attempted. Older Hotstar documents were not treated as
  current permission or current movie evidence. No accessible expiry feed was
  established by this bounded investigation.
  [Attempted official India terms](https://www.hotstar.com/in/terms-of-use).
- **ZEE5 — UNQUALIFIED.** Official help describes language-dependent content
  visibility, not a title/country/end-time evidence feed. No usable authoritative
  expiry interface or licensed sample was found. This is not proof that no
  private partner interface exists; missing search results are not expiry.
  [Official language visibility help](https://helpcenter.zee5.com/portal/en/kb/articles/i-m-unable-to-find-videos-in-my-language).
- **SonyLIV — UNQUALIFIED.** Official help explains that licensing or technical
  issues can remove content. It supplies no movie-specific country/end instant
  and cannot distinguish a temporary outage from a confirmed removal receipt.
  [Official content-availability help](https://help.sonyliv.com/categories/sonyliv-content-queries/articles/why-do-shows-vanish-from-your-platform).
- **Apple TV partner ecosystem — UNQUALIFIED.** Apple documents provider-hosted
  catalog/availability feeds and protected HTTPS endpoints. This is an integration
  specification, not permission to retrieve another provider's feed. Explicit
  window expiry is distinct from removing an item from a feed; disappearance
  does not guarantee expiry. No partner feed or credentials were accessed.
  [Official feed overview](https://tvpartners.apple.com/support/3678-catalog-and-availability-feeds-overview).

No third-party aggregator was accepted as authority. Search was bounded to
public documentation and did not enumerate private endpoints or perform playback
probes. Lack of a documented public API does not prove lack of a licensed API.

## Selected candidate: mandatory qualification outcome

Netflix Tudum was selected because it provides an inspectable genuine public
departure publication; Prime Video remains a promising structured route if the
owner already has the required partner rights. Neither is approved for ingestion.

1. **Provider ownership:** PASS for the public Netflix publication origin. This
   observation is not a provider-signed retained receipt.
2. **Exact movie:** PARTIAL. Named movie information and identity links exist;
   canonical local movie ID, edition/remake mapping and source-ID linkage were
   not verified. A title string alone cannot authorize that mapping.
3. **Provider:** PASS, Netflix is explicit.
4. **Territory:** PASS **for the article's explicit US editorial scope only**.
   India/Singapore and local catalogue availability are unverified.
5. **Expiry:** PARTIAL. Departure days are explicit; exclusive timestamp,
   timezone and last-watchable-day versus removal-day conversion remain unresolved.
6. **Recency:** PARTIAL. The publication was six days old at review. There is no
   approved source freshness budget, correction history or renewal recheck policy.
7. **Independent recheck:** PARTIAL. The public reference can be revisited and
   was re-opened during research. It is mutable; no independent human review or
   immutable authorized capture was obtained. Repeated retrieval by this same
   agent is not independent acceptance.
8. **Collection/retention permitted:** FAIL to establish. Public readability is
   not a grant for automated collection, retained snapshots or redistribution.
   The terms page was inspected but no applicable permission was established.
   No full text, media or authenticated response was archived.
   [Official terms reference](https://help.netflix.com/legal/termsofuse).

**Overall UNQUALIFIED. Real receipt verification FAIL / unavailable.** There is
no actual verified movie expiry, accepted real fingerprint or authority confidence
score. The ledger deliberately stores null for real receipt/fingerprint. This
report does not invent permission, onboarding, source authentication or approval.

## Receipt-verification design and implementation

New `app/services/movie_expiry_receipts.py` is an offline prototype with frozen
Receipt, SyntheticPolicy and Outcome contracts. It performs no file/database/
network I/O, registers no endpoint, and is not imported by discovery or collection.
The real qualified-source registry is empty.

Receipt contains canonical movie ID, provider ID, provider movie ID, country,
offer type, source reference, observation/evidence timestamp, verification time,
effective expiry timestamp, timezone/interpretation, content fingerprint,
verification method, receipt ID and supersedes link. Source confidence and
verification outcome are explicit outputs. No percentages substitute for trust.

Verification follows these boundaries:

1. Real inputs without a qualified source remain UNQUALIFIED_SOURCE. The only
   injected test policy type requires a reserved `.test` HTTPS host and a
   synthetic permission reference. Real Netflix/Prime URLs cannot pass it.
2. Match exact source URL/provider/source ID; reject credential-bearing URLs,
   query tokens, fragments, impostor domains and malformed references. There
   is no URL fetching or redirect following.
3. Require explicit policy-bound country and a unique external-to-canonical
   movie mapping. Do not normalize unknown scope into an assumed country.
4. Require aware timestamps, ordered nonfuture observation/verification and a
   bounded age, plus a known timezone and explicit exclusive-instant boundary.
   The 24-hour default is a **fixture policy**, not a qualified provider SLA.
5. Compare supplied bytes with the captured SHA-256 fingerprint. A matching
   content hash proves only integrity relative to that fingerprint; an attacker
   can hash false content. It does not authenticate the source or claim.
6. Check a fixture reviewer's HMAC attestation over all canonical receipt fields
   including the content fingerprint, identity, territory, end time and history
   link. Its invented key authenticates only the test attestation; it is neither
   a provider signature nor independent source provenance. Equivalent aware
   instants canonicalize to UTC for signing.
7. Reject duplicate IDs/captures, unlinked conflicting end times, invalid/cross-
   scope supersession, forks and replay of superseded receipts. Caller-supplied
   history must already be validated and complete; durable audit storage is
   not implemented. Original receipt objects remain unchanged.

Every positive fixture output is **TEST_ONLY_VALID**, confidence SYNTHETIC_ONLY,
and **accepted_for_ingestion=False**. All other outputs also deny ingestion.
No output is VERIFIED and no conversion to Phase 44 accepted Evidence occurs.
Unavailable sources return SOURCE_UNAVAILABLE, never an absence/expiry conclusion.

A real verification path still requires an approved authority/permission registry,
authenticated capture provenance, source-specific parsing tied to reviewed content,
trusted identity mappings, independent recheck, retention controls, source freshness
and correction policy, and an append-only review ledger. No trust is bootstrapped
from a caller-provided flag or a fixture signature.

## Expiration semantics and integration boundary

- **Provider-specific expired:** Accepted scoped end instant has passed for that
  movie/provider/country/offer, without later accepted superseding evidence.
  This says nothing about other providers or countries.
- **Country-wide expired:** Cannot follow from one ended provider. Requires
  qualified coverage and reconciliation across the selected offer scope and
  providers; any verified current provider prevents that claim. Phase 44's
  aggregate over supplied rows is not a proof of complete country coverage.
- **Unknown:** Missing scope/date/timezone, missing or stale source proof,
  incomplete coverage or unsupported inference. Old release dates, missing
  results, personal rental expiry and absent feed rows are not catalogue expiry.
- **Confirmed current:** Separately verified current presence in the exact scope;
  a future end date alone does not prove presence or guarantee future rights.
- **Conflicting:** Unresolved accepted contradictions are reviewable. Do not
  silently overwrite an end with unrelated presence or discard review flags
  merely because another provider is available.

There is **no provider integration adapter**: its prerequisite, a qualified and
permitted source, was not met. Building a scraper/client now would bypass that
boundary. The offline verification prototype is not described as an adapter.
No schedule, ingestion, schema registration, reconciliation write, API or frontend
change was made. Movie Expired still returns the existing explicit 422 and its
frontend option remains disabled with explanatory text. TV behavior is unchanged.

## PostgreSQL validation

**Migration PENDING; rollback PENDING.** No owner-identified, independently
isolated local PostgreSQL target was available in the qualification evidence.
A read-only PATH lookup resolved no psql/postgres/pg_ctl command; this does not
prove that PostgreSQL is uninstalled or that no server exists. No production
environment file, connection string, credential, Docker daemon or database
endpoint was inspected/probed to find a target. No software was installed and
no resources were created.

Retained Phase 44 tests apply its standalone migration only to memory SQLite,
verify synthetic constraints, preserve sentinel parent data, refuse nonempty
rollback and validate empty rollback/re-upgrade. PostgreSQL DDL compiles offline.
These passes are not PostgreSQL runtime validation. The package README lists
the exact isolated PostgreSQL acceptance steps; they remain unexecuted, not
skipped tests counted as passes. The held Alembic graph remains untouched.

## Test results and evidence

- **Frontend: 192 passed, 0 failed.** All retained selected suites unchanged.
- **Backend: 196 passed, 0 failed.** Retains Phase 44's 162 and adds 34 offline
  receipt cases: valid fixture review, invalid signature/key, altered content
  and signed metadata, absent/mismatched territory, ambiguous identity,
  unsupported provider/source, unsafe URLs, unknown offer/timezone, conflicting
  times, stale/future evidence, duplicate/replayed/superseded receipts, forks,
  unavailable source and before/at/after expiry. Valid receipt integrity is
  deliberately separate from the existing Phase 44 status boundary tests.
- **Browser: 136 passed, 0 failed.** Retained discovery 20, provider calendar 10,
  language calendar 10 and controlled lifecycle/reload 96. Chromium and WebKit,
  discovery/calendar widths 320/375/430/768/1024; lifecycle 320/1024 with two
  repetitions. Counts include repetitions. Existing history, cursor/combined
  filters and stale-response assertions remain intact. The Phase 44 render
  barrier is retained; no earlier test was changed or weakened.
- Python syntax and isolated synthetic Vite build pass. Existing Starlette
  deprecation and React Router bundling warnings remain; no dependency change.

The positive receipt cases are **synthetic reviewer-authentication checks**, not
authentic real-provider samples. No genuine-source acceptance test passed.
No PostgreSQL runtime case was executed. Browser fixtures exercise the UI rather
than a real provider, backend deployment or database.

Evidence lives in `ops/tv-series-phase45/`: source-qualification.json,
frontend-final.json/log, backend.xml/log, browser-final.json, browser-phase40.json,
browser-phase41.json, reliability-final.json and per-case lifecycle records,
opening hashes, protection.json and artifact manifest.

## Files, security and production safety

New implementation/test files: `app/services/movie_expiry_receipts.py` and
`tests/test_movie_expiry_receipts_phase45.py`. Also new: this report and the
Phase 45 dedicated package, copied runners/configs, ledger, README, isolated build
and generated evidence. **8,057 opening existing paths; zero differences.**
The Phase 44 contract/schema/evidence, frontend, discovery API, Pinterest,
shared Celery, authentication/recovery, existing protected migrations and
production Docker/environment artifacts remain byte-identical to task opening.
Other pre-existing dirty work was preserved. No staging/reset/checkout occurred.

Backend uses explicit synthetic settings, empty cwd, memory SQLite and network
denial except its owned Windows asyncio socketpair. Frontend envDir:false avoids
production configuration. Browser servers bind owned loopback ports and block
off-origin traffic. No normal application startup or production database access
occurred. Web research accessed public provider documentation only; the Hotstar
restriction was respected. No credentials, provider session, DRM playback,
geographic bypass, full-text archive or unnecessary personal data was collected.

No real data ingestion, PostgreSQL connection/migration, Docker action, second-PC
setup, production service modification, restart or deployment occurred.
Production unchanged describes this task's actions, not a remote drift audit.

Accessibility remains **PARTIAL**: existing automated responsive, native-control,
focus and keyboard checks pass. Native screen-reader acceptance is outstanding.
There was no new UI and no waiver of any release gate.

## Proposed Phase 46

First obtain **provider/data-owner qualification evidence**, rather than further
expiry functionality: an authorized sample and collection/retention terms for
one scoped source, documented exact end/timezone semantics and correction rights,
canonical identity mapping, and independent recheck. Netflix's public US article
does not authorize India/Singapore ingestion; a licensed Prime partner sample
could be evaluated only if the owner already has or separately obtains access.
No outreach, agreement or account setup is authorized by this recommendation.

Then qualify that real receipt against the eight criteria and arrange an
owner-identified isolated PostgreSQL target for the prepared acceptance steps.
Until those gates pass, keep real sources unqualified and Movie Expired disabled.
Source-specific adapter, trusted writer and read-model integration are subsequent
work, not release-ready components. Independent security, native AT, migration/
rollback, backup/restore and release authorization gates remain held.

**Phase 45 PARTIAL; authoritative source UNQUALIFIED; deployment NO-GO.**
