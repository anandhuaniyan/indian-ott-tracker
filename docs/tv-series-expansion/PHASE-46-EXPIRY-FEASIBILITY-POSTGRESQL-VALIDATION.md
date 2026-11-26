# Phase 46 — Final expiry feasibility and PostgreSQL validation

28 October 2026. **PARTIAL.** Source investigation **COMPLETE**, authoritative
source **UNQUALIFIED**, Movie Expired **FORMALLY DEFERRED**. PostgreSQL isolation,
migration and rollback **BLOCKED**. Movie Expired stays disabled; deployment
remains **NO-GO**. There is no proposed further expiry-source investigation phase.

## Executive decision and preflight

Reviewed the Phase 43, 44 and 45 reports, actual movie availability model,
Phase 44 evidence contract and reversible schema functions, Phase 45 offline
receipt checks, discovery rejection/UI capability and regression runners/tests.
Also reviewed Phase 33's unresolved resource-exclusivity gate, Phase 34's
dedicated-environment boundary and Phase 39's remaining acceptance categories.
Existing implementation and historical evidence remain unchanged.

This final investigation closes the optional expiry feature rather than making
the broader TV-series expansion depend on speculative source work. Source failure
is an acceptable research outcome. Phase 46 itself cannot be COMPLETE because
required real PostgreSQL validation could not safely be executed.

## Bounded source investigation

Five candidates were considered. Three Phase 45 rejections were carried forward
without repeating web investigations because no new access or evidence exists.
Two new metadata services received one primary pass each. Watchmode, the stronger
accessible new candidate, received the **only follow-up pass**, checking its
linked official terms and API documentation. No account, subscription, authenticated
API request, rate-limit workaround or geographic bypass was attempted.

1. **Netflix official availability notices — UNQUALIFIED, carried forward.**
   Phase 45 established an official US-scoped public departure article, but no
   accepted exclusive end/timezone interpretation, canonical local identity
   mapping, retained real receipt or applicable collection/retention permission.
   No new evidence justified repeating that review. US editorial scope must
   never become an India/Singapore availability assertion.
   [Official candidate reference](https://www.netflix.com/tudum/articles/whats-leaving-netflix).
   The actual Phase 45 observations, not today's mutable article, support this
   carry-forward decision.
2. **Prime Video partner offer information — UNQUALIFIED, carried forward.**
   Phase 45 found documented territory/offer windows but no authorized partner
   sample, applicable entitlement or independently verified receipt. Broad status
   codes cannot supply exact expiry semantics. No new partner authorization was
   provided, so no repeated investigation or API call occurred.
   [Official partner documentation](https://videocentral.amazon.com/support/offer-status-api?language=en_US).
3. **JioHotstar official information — UNQUALIFIED, carried forward.**
   The prior access restriction remains a reason not to bypass that boundary.
   No accessible authorized source, movie/provider/country/end receipt or usage
   permission was established; there was no repeated access attempt.
   [Prior attempted official reference](https://www.hotstar.com/in/terms-of-use).
4. **Watchmode leaving dates — UNQUALIFIED, new primary pass and sole follow-up.**
   Its official documentation describes identity, country, provider and offer
   fields, but explicitly cautions that a calendar departure date is not a
   confirmed hour and dates can change. No provider-origin evidence chain,
   approved date-only boundary policy or authorized account sample was verified.
   [Leaving-date documentation](https://api.watchmode.com/use-cases/titles-leaving).
   Linked terms document conditional non-image usage and caching: active paid
   subscription storage, free-plan refresh/deletion limits and deletion on
   cancellation. Those are not indefinite retention rights or proof of this
   project's entitlement. No key was requested and no service agreement or
   commercial-use approval was created.
   [Official terms](https://api.watchmode.com/tc),
   [API documentation](https://api.watchmode.com/docs).
5. **Movie of the Night Streaming Availability API — UNQUALIFIED, new primary pass.**
   Official indexed documentation describes expiry timestamps, territorial
   streaming options and subscription/rental/purchase distinctions. The guide
   fetch returned 502; no retry pass was spent on this candidate. Documentation
   examples are not authorized real movie evidence. Provider-origin authority,
   permitted project collection/retention and an independently rechecked real
   receipt were not established.
   [Official documentation](https://docs.movieofthenight.com/),
   [Indexed guide reference](https://docs.movieofthenight.com/guide/shows).

The shortlist is closed at five. No third-party data service was assumed to hold
authoritative provider rights merely because it sells metadata or exposes an
expiry field. An unavailable page or absent sample does not prove that no licensed
source exists; it means the mandatory evidence was not established in this pass.

## Qualification, permissions and real receipts

Every candidate must establish exact movie/edition identity, provider, explicit
territory, end date/instant, unambiguous boundary/timezone, authentic provenance,
independent recheck, applicable collection and retention permission, and distinct
offer type. Failure of any mandatory item prevents qualification.

**No candidate passed all items. Collection permission UNVERIFIED and retention
permission UNVERIFIED for this project's real expiry ingestion.** Watchmode's
conditional published terms are a concrete finding, not a blanket permission or
a reason to bypass source authenticity and timestamp qualification.

**Real receipt verification: NOT AVAILABLE.** No preliminary candidate met the
requirements for an authorized record. No real expiry record, accepted real
content fingerprint or provider signature was generated. No synthetic receipt
was relabeled as real. Phase 45's HMAC tests authenticate an invented reviewer
attestation only; a content hash establishes integrity relative to a supplied
fingerprint, not truth, source identity or rights. No genuine independent reviewer
acceptance was obtained.

`ops/tv-series-phase46/final-expiry-decision.json` is the formal disposition and
candidate/gap ledger. The source registry remains empty. No adapter, schedule,
ingest writer, schema registration or activation was added.

## PostgreSQL isolation inspection and stop decision

Before any infrastructure creation, performed the requested **read-only** Docker
inspection: context, existing containers, Compose projects, networks and volumes.
The sandbox initially denied the Docker pipe; the authorized read-only inventory
then succeeded using the execution permission mechanism. No mutation command was
issued. Complete sanitized inventory is retained, rather than relying on truncated
terminal output.

Captured inventory: **desktop-linux; 52 containers, 4 active Compose projects,
9 networks, 81 volumes**. The daemon includes running `indian_ott_postgres`,
`indian_ott_api`, Redis, worker, beat and frontend production resources on
`indian_ott_network`, and named production storage. Old stopped test containers
are not independently qualified disposable resources and were not repurposed.
Cached PostgreSQL images do not establish a safe database endpoint.

This is the shared production-host Desktop daemon. Phase 33 records that the
enforced daemon-writer/exclusivity boundary remains unavailable; a local lock
does not prevent other Docker clients. Phase 34 states:

> Use only the local daemon on the second PC

See [Phase 33 isolation gate](PHASE-33-EXCLUSIVITY-REVIEW.md) and
[Phase 34 environment boundary](PHASE-34-DEDICATED-QA-PREPARATION.md).
The current instruction authorizes routine **isolated** database validation and
also explicitly forbids bypassing release gates. It supplies no evidence that
this unresolved boundary has been established. A new name, internal network or
different database on the shared daemon would not satisfy that existing gate.
No separately qualified daemon/database was identified. Second-PC access/setup
was not assumed. No privileged daemon/ACL/firewall changes were attempted.

Therefore **PostgreSQL isolation BLOCKED** and that activity stopped before
resource creation, startup, credential generation, connections or migrations.
No production database was inspected, queried or accessed. No existing Docker
resource was started/stopped/removed or modified. The before/after inventory
records and comparison are the resource-change evidence; read-only metadata is
not a proof of database integrity or global actor exclusivity.

## Migration, rollback and schema comparison

**Real PostgreSQL migration BLOCKED; rollback BLOCKED; schema comparison NOT RUN.**
The following required PostgreSQL checks were not executed:

- Clean application, schema/check constraints, receipt primary-key uniqueness
  and indexes, and foreign-key integrity.
- Provider/country/offer scoping, synthetic receipt storage, duplicate handling,
  conflicts and explicit supersession.
- Exact aware timestamp boundaries and transactional failure/rollback behavior.
- Guarded reversal, baseline-table/sentinel preservation, index/constraint/object
  removal, reapplication and before/after schema comparison without data loss.

No PostgreSQL pass, generated schema snapshot or orphan-free claim is invented.
No live PostgreSQL integration tests were added or executed against an unqualified
target. These are blocked acceptance requirements, not skipped cases counted
as passing tests.

The Phase 44 functions remain unchanged: upgrade creates one evidence table and
scope index; downgrade refuses nonempty history. Its primary key uniquely
identifies receipt IDs; its composite scope index is **not** a uniqueness
constraint, since multiple audit receipts may occupy the same scope. Retained
memory-SQLite tests and PostgreSQL DDL compilation pass, but do not replace any
of the real PostgreSQL checks above. The protected Alembic graph was not run.

## Regression results

- **Frontend: 192 passed, 0 failed.** Retained suites unchanged.
- **Backend: 196 passed, 0 failed, 0 skipped.** Retained Phase 45 selection,
  including Phase 44 schema/evidence and Phase 45 offline receipt tests. No real
  PostgreSQL tests are included in this count.
- **Browser: 136 passed, 0 failed.** Retained discovery 20, provider calendar 10,
  language calendar 10 and controlled lifecycle/reload 96. Chromium and WebKit;
  discovery/calendar at 320/375/430/768/1024 px, lifecycle at 320/1024 px with
  two repetitions. No unexplained browser errors were reported.
- Isolated Vite build and Python syntax validation pass. Existing Starlette
  deprecation and React Router bundling warnings remain unchanged.

The existing selected tests cover movie/TV discovery, country/provider isolation,
language and availability filters, normalized cursor bindings, pagination,
Back/Forward, request cancellation and stale responses. No test or assertion
was removed, skipped, weakened or edited. Browser fixtures are not a deployed
backend or evidence of real catalogue/rights correctness.

Backend uses the established empty cwd, explicit synthetic settings, memory
SQLite and network guard, permitting only its owned Windows asyncio socketpair.
Frontend uses envDir:false. Browser servers are owned loopback-only fixtures,
with off-origin requests blocked. No normal application startup or migration
chain was selected. Browser lifecycle repetitions count as executions rather
than unique scenarios.

## Accessibility and production protection

Accessibility remains **PARTIAL**. Existing automated native-control labels,
keyboard/focus, responsive and stale-output checks are retained. Native
screen-reader acceptance remains outstanding; no automated result replaces it.
No new UI was introduced.

**8,371 existing opening paths captured; zero measured existing-file differences.**
Closing protection.json records the measured comparison. New files are this
report and `ops/tv-series-phase46/`: decision ledger, read-only inventory utility,
README, copied isolated runners/configs and generated evidence. No application,
frontend, historical report, protected migration, Pinterest, shared Celery,
authentication/recovery, production Docker or environment file was modified.
Pre-existing dirty development work was preserved without reset/stash/checkout,
staging or commit.

No production credentials, environment contents, database records or container
filesystems were accessed. Docker checks read resource metadata only. No image
pull/build, container/network/volume creation, service restart, installation,
second-PC action, database connection/migration, production change or deployment
occurred. Production UNCHANGED describes task actions and captured resource
identity/state comparison, not a production health or backup/restore audit.
The initial raw inventory comparison differed only in the comma-separated order
of discord-bot network names. Comparing those names as a set preserves every
membership; IDs, state, projects, networks and volumes are unchanged. Evidence
retains both raw captures and the explicit normalization rule in docker-comparison.json.

## Final feature disposition and Phase 47

**Movie Expired is formally DEFERRED.** Keep its frontend option disabled and
the existing explicit unsupported HTTP 422. Do not infer expiry from old release
dates, disappeared search results, absent feed rows, other countries/providers
or personal rental entitlements. Existing supported discovery statuses and TV
functionality continue independently of this optional feature.

**Do not create another expiry-source investigation phase.** The bounded research
is closed. The inactive Phase 44/45 prototypes and schema are retained as historical
work; they are not release requirements to activate a deferred feature.

**Phase 47 recommendation: native screen-reader acceptance of the existing TV-series
synthetic candidate**, covering navigation, loading/error announcements, season/
episode selection, calendar, pagination, focus restoration and spoilers with
actual reader/browser versions and accountable manual evidence. Use the existing
synthetic build where permitted; if native testing is unavailable, record that
specific blocker instead of repeating automated accessibility audits or inventing
another feature. This addresses the remaining Phase 24 manual acceptance gate.

Qualified isolated QA infrastructure, independent security review, broader schema/
rollback, backup/restore and owner release authorization remain separate blockers.
The blocked optional expiry-schema PostgreSQL check must not drive another source
research loop. Production deployment remains **NO-GO**.
