# Phase 44 — Authoritative movie expiry evidence

28 October 2026, Asia/Singapore. **PARTIAL. Movie Expired remains DISABLED.**
The normalized contract and inactive evaluator pass synthetic qualification;
an authoritative source-to-discovery evidence path is not qualified. Production
deployment remains **NO-GO**, and native screen-reader acceptance is outstanding.

## Preflight and schema assessment

Read the Phase 42 and 43 completion reports and inspected the actual movie
availability/status projection, provider identities, discovery rejection path,
frontend disabled capability, evidence/observation/reconciliation schemas and
retained test runners. No completed calendar lifecycle work was repeated as an
implementation change. Its regression matrix was retained.

`OttAvailability` is unique by movie/provider/country/watch type and records
release dates, presence observations and verification. It has no typed expiry
instant, timezone interpretation or accepted removal projection. `OttEvidence`
provides provenance and supersession, but its release date is not an availability
end. Free-form notes and confidence scores cannot supply the missing semantics.
`OttAvailabilityObservation.available=False` is not enough: the intelligence
collector's negative observation can have no provider identity and explicitly
does not conclude absence. Reconciliation does not produce authoritative ends.
The legacy MovieOtt structure is not the authoritative active projection.

Canonical `OttPlatform.id` can identify a provider; existing movie provider
strings still require a reviewed mapping. Nothing here changes those mappings,
rewrites evidence, or treats a past release date/disappeared result as expiry.

## Evidence-source investigation

Sources accessed 28 October 2026. Only public provider documentation was read;
no provider account, licensed feed, production endpoint or catalogue was queried.
No real title expiry date was collected or inferred.

- **Official title notice / last watchable day:** Netflix documents notices on
  title details and during playback for forthcoming departures. This is a useful
  primary assertion, but the help page supplies neither a particular title's
  evidence nor a universal timezone/country boundary. Capture the exact title,
  edition, provider, territory, offer, wording, reference, observation and review.
  An unresolved date-only notice must remain unknown; do not silently interpret
  it as UTC midnight. [Netflix notice documentation](https://help.netflix.com/en/node/41298).
- **Provider-supplied window:** Prime Video documents title identifiers,
  territories, license types and availability-window end fields in its partner
  Offer Status API. Access requires onboarding and applies to the partner's
  contributions, not necessarily an unrestricted consumer catalogue. Its Ready
  code combines unreleased, removed and expired cases, so Ready alone is not
  expiry. Transaction/territory/offer scope and exact end semantics need validation;
  overall window bounds cannot be blindly applied to every offer.
  [Prime Video technical documentation](https://videocentral.amazon.com/support/offer-status-api?language=en_US).
- **Official removal announcements:** Candidate primary evidence only when the
  actual notice identifies the movie, service, country and effective time. A
  licensing explanation or a regional announcement without exact scope/time
  is insufficient. Netflix's regional-rights documentation reinforces why a
  country cannot be inferred from a global brand name.
  [Netflix regional rights](https://help.netflix.com/en/node/125345).
- **Licensed feeds with end dates:** Potentially acceptable after licensing,
  provenance, upstream authority, territory/edition/offer mappings, timestamp
  semantics and correction history are independently verified. No feed or
  entitlement was available/qualified here. Third-party aggregator labels alone
  are not authoritative. No new feed client or data import was added.
- **Verified removal records:** Require provider-origin confirmation of removal
  and its effective instant, tied to the precise offer. A complete negative
  search, outage, account restriction, profile restriction or missing row does
  not establish that instant. No currently qualified removal producer exists.
- **Rental and purchase:** Personal rental entitlement expiry is different from
  catalogue expiry. Google documents rental periods tied to purchase/playback;
  these cannot establish subscription catalogue removal.
  [Google TV rental documentation](https://support.google.com/googletv/answer/12003738?hl=en-GB).

These sources establish potential evidence mechanisms, not accepted title facts
or universal timezone rules. Renewals/corrections and source freshness remain
data-owner qualification requirements.

## Normalized contract and prepared migration

`app/services/movie_expiry_evidence.py` defines frozen Evidence/Result contracts
and a pure snapshot evaluator. It has no database/network operations and is not
imported by discovery. Required fields cover:

- Receipt ID, movie ID, canonical provider ID, explicit country, and offer type
  SUBSCRIPTION/RENTAL/PURCHASE.
- END or PRESENT assertion; VERIFIED/PENDING/REJECTED/CONFLICT review state;
  separate identity/scope verification.
- Source type, source reference, SHA-256 receipt digest and reviewer reference.
- Observation and last verification timestamps; optional start; explicit end
  timestamp, IANA timezone name and EXCLUSIVE_INSTANT interpretation.
- Supersedes link; original receipts remain part of supplied audit history.

`ops/tv-series-phase44/schema.py` prepares one additive table with these fields,
movie/provider/self foreign keys using RESTRICT, enum checks and a composite
scope index. It deliberately sits outside the held Alembic graph, has no CLI,
no import-time execution, no configured engine and no production registration.
This is a **prepared local migration**, not a production-ready Alembic revision.
Synthetic tests invoke upgrade/downgrade on memory SQLite only. Existing
migrations and metadata registration remain byte-identical.

Empty-table downgrade/re-upgrade preserves existing sentinel parent data.
Nonempty downgrade fails to preserve audit history. Foreign-key and offer-enum
violations are rejected. PostgreSQL timezone-aware DDL compiles offline; actual
PostgreSQL migration/rollback, planner and timestamp round-trip qualification
remain blocked by isolated QA prerequisites. SQLite alone does not qualify them.

Audit design is append-only receipts plus explicit supersession. The draft table
does **not** enforce append-only writes against privileged clients. No accepted
writer, receipt storage/retention system, authority registry, verifier or source
authentication mechanism was built. A matching hash format and VERIFIED input
do not prove authenticity. These are explicit reasons not to enable discovery.

## Deterministic classification rules

The evaluator takes an explicit aware as-of instant and normalized country and
offer type. It never accesses host time, fills missing dates, mutates records,
or interprets a source label as verified provenance.

1. Scope by movie, country, offer type and optional canonical provider **before**
   evaluation. No India-to-Singapore or subscription-to-rental propagation.
2. Accept only structurally valid verified assertions with checked identity and
   scope, an approved candidate source category, receipt/reviewer references,
   nonfuture aware observation/verification times in order, and a valid start.
3. END additionally requires an aware exclusive end instant, known IANA timezone
   and explicit interpretation; unknown/day-only boundaries stay unknown.
   At exactly end, the offer is expired; immediately before end it is unknown
   unless independent PRESENT evidence establishes availability. A future END
   alone does not prove current presence or a forthcoming release.
4. Supersession must explicitly link a verified receipt in the identical
   movie/provider/country/offer scope with strictly later observation and
   verification times. Unlinked newer evidence does not silently erase history.
   Dangling, cross-provider or non-later links force review in their scope.
5. Passed END versus unlinked PRESENT, different unsuperseded end instants,
   explicit CONFLICT, malformed VERIFIED receipts, or duplicate receipt IDs
   yield unknown/review. Duplicate equivalent instants under distinct receipts
   are not contradictory. A PRESENT assertion cannot carry an ignored end.
6. An explicitly linked newer verified PRESENT can supersede an END. A linked
   later END extension supersedes the older END but does not prove current
   availability. Pending/rejected records cannot supersede accepted evidence.
7. Country aggregate over supplied subscription providers: a nonconflicting
   verified present provider prevents aggregate expiry. Other-provider conflicts
   remain flagged. Without presence, any conflicting/unknown supplied provider
   prevents expiry. Expired requires all supplied provider states to be expired;
   an empty snapshot is unknown. Provider-specific requests remain isolated.

This is **recorded evidence**, not proof that all real providers were covered.
A complete snapshot policy, freshness budget and reconciling legacy presence
are still needed before any country-wide discovery projection can consume it.
Result includes review_required, reasons and scoped receipt IDs; no new UI claims
or persistence of review queues were introduced.

## API and frontend decision

There is insufficient qualified ingestion, authority verification and read-model
integration to enable Movie Expired safely. Existing explicit HTTP 422 and the
disabled, explained frontend option remain intact. The inactive table/evaluator
does not turn that capability on. The existing SQL filters-before-pagination,
country-scoped metadata, normalized cursor binding, language/provider controls,
Back/Forward and stale-response guards remain unchanged.

No new expiry cursor, page or browser result is claimed. Existing integration
tests prove the unsupported capability remains explicit; new pure tests prove
only the draft evidence rules. TV Expired functionality remains unchanged.

## Tests and retained evidence

- **Frontend: 192 passed, 0 failed**, retaining all selected Phase 43 suites.
  No frontend tests were removed, skipped, weakened or changed.
- **Backend: 162 passed, 0 failed**, including all 109 retained cases and 53 new
  contract/schema cases. They cover exact boundary instants, equivalent offsets,
  absent ends/timezones, invalid identity/provenance/verification inputs, source
  uncertainty, multiple providers/countries/offers, conflict flags, explicit
  supersession, audit preservation, schema constraints and guarded rollback.
- **Browser final matrix: 136 passed, 0 failed.** Discovery 20/20,
  provider calendar 10/10, language calendar 10/10 and controlled in-flight
  lifecycle/reload 96/96 passed on the isolated build. The lifecycle matrix uses
  two engines, two widths, twelve scenarios and two repetitions; repetitions
  are included in the total, not represented as unique scenarios.
  These retain movie/TV cursor, combined filters, history, stale response and
  responsive control checks at 320/375/430/768/1024 px in Chromium and WebKit.
- Synthetic Vite build and Python AST syntax validation pass. Existing React
  Router build-directive and Starlette TestClient deprecation warnings remain.

An initial new evaluator test exposed malformed verified supersession being
ignored. The implementation now makes malformed verified rows reviewable;
the failed run is retained as backend-initial.log/xml. A later review also
added explicit rejection of presence records carrying ignored end timestamps.

The first retained language browser run completed two cases and failed at
Chromium 430 px by reading the old EPISODE_AIR form immediately after a provider
URL commit. Calendar source sets event_type in that same URL operation. The
Phase 44 copy of the driver now waits, with its existing bounded timeout, for
the provider and event controls to render the new generation before asserting.
The original assertion remains, no app code changed, and the original failure
JSON is preserved. This is not a retry-until-pass policy or a claim that URL
commit guarantees a React paint. Final counts exclude preliminary executions.

## Protection, files and limits

**7,740 opening paths captured; zero existing-file differences.** Protected
Pinterest, shared Celery, authentication/recovery, existing migrations,
production Docker/environment files and historical evidence remain unchanged.
New files are the inactive service module, dedicated test module, this report
and `ops/tv-series-phase44/` schema/README, copied isolated runners/configs,
synthetic build and evidence. No existing application file was edited.

Backend runs use an empty cwd, explicit synthetic settings, memory SQLite and
network denial (only the runner's owned Windows asyncio socketpair is permitted).
No full migration chain, normal app startup, live database or credentials were
used. Frontend envDir:false and mock fixtures remain. Browser servers are owned,
loopback-only with off-origin traffic blocked. Browser fixture responses do not
test an actual backend/database runtime. No Docker, production probe, second-PC
setup, service restart, data import, installation or deployment occurred.

Accessibility is **PARTIAL**: retained native-control labels, focus, keyboard,
responsive and stale-output checks pass; no new UI was introduced. Native
screen-reader acceptance remains outstanding; automation does not replace it.

## Remaining blockers and proposed Phase 45

The highest-value next task is **source receipt and verifier qualification**:
agree with the data owner on one authorized provider/territory/offer source,
obtain documented source/timezone/correction semantics and independently review
the identity/mapping/trust contract. Prepare a synthetic adapter and append-only
receipt/review writer; verify source integrity, freshness, retractions,
supersession and legacy-presence conflicts before proposing SQL integration.
No unverified import should be used to make the filter appear complete.

Then qualify the additive migration against isolated PostgreSQL, attach a
reviewed revision to an approved graph, and implement/test pre-pagination expiry
projection and bound cursors plus enabled-control browser checks. Those are
remaining work, not passed gates. Infrastructure, independent security review,
native AT, migration/rollback, backup/restore and owner release authorization
remain required. Second-PC work remains postponed. **Deployment: NO-GO.**
