# Phase 34 — Dedicated second-PC QA preparation

27 October 2026, Asia/Singapore. **Planning/preparation COMPLETE; implementation package PARTIAL and inactive.** Second-PC hardware qualification PENDING. No installation, setup, transfer, Docker operation, migration or deployment occurred. Production deployment remains NO-GO.

## Known hardware and practical recommendation

The owner reports **16 GB RAM and a 1 TB disk**. That establishes reported capacity, not free space, disk health/type, CPU capability, supported OS or virtualization. No second-PC connection or inspection was performed. CPU model/architecture/core count, OS/edition/build, firmware virtualization/SLAT if needed, available memory, available storage, disk condition and existing use remain unknown. **SECOND-PC HARDWARE: PENDING.** Do not infer a spare empty 1 TB drive or SSD performance.

Prefer the existing second computer if it qualifies; no hardware purchase is currently justified. A supported native Linux Docker Engine setup avoids Desktop's extra VM overhead and is preferable on constrained hardware. Ubuntu 24.04 LTS with Docker Engine/Compose is a candidate, subject to OS ownership and installation approval. Keeping an eligible supported Windows 11 installation with Docker Desktop's WSL2 Linux backend is an alternative on 16 GB. Do not change or reinstall the OS merely to match this proposal. Docker's current Windows prerequisites include 8 GB system RAM, supported Windows/WSL and hardware virtualization; verify the exact supported build when installing. [Docker Windows requirements](https://docs.docker.com/desktop/setup/install/windows-install/), [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/).

Our workload estimates, rather than vendor guarantees, are:

- **4 GB:** lightweight native Linux/Engine only; not Windows Docker Desktop. Use a reduced, separately reviewed footprint for serial API/database smoke tests or isolated frontend tests with prebuilt assets. Avoid full fixture/build/browser concurrency. Plan at least two CPU cores and 30 GiB free disk. **Unsuitable for the intended complete QA workload; restricted tests only after measurement.** The prepared full configuration is not a 4 GB profile.
- **8 GB:** conditional functional QA with one API worker, bounded PostgreSQL/cache, static frontend and one serial browser session. Prefer native Linux; Windows may meet vendor minimum but offers less headroom. Plan two cores/four threads or better and at least 50 GiB free. No simultaneous image/React builds or parallel browser workers. Stop on swapping/OOM; this is not a performance-test configuration.
- **16 GB:** recommended functional QA tier, including serial automated/manual browser tests and occasional builds outside measurement runs. Prefer at least four CPU cores or equivalent practical capacity, x86-64 architecture for the proposed linux/amd64 images, **60 GiB free minimum and 100 GiB preferred**. The reported 1 TB disk can satisfy capacity if enough space is actually free. A mechanical disk can work but slows image extraction, dependency installation and DB-heavy tests; SSD is an optional later improvement, not an assumed requirement.

Memory alone does not qualify any tier. No x86 image emulation, load-test throughput or hardware upgrade is approved. ARM hardware would require a separately reviewed multiarchitecture package and fresh image hashes.

## Proposed architecture

Use **only the local daemon on the second PC**, never a context, pipe, socket, credential or certificate pointing to the production computer. Proposed project is `otttracker-tvqa-secondpc-p34`, distinct from the historical current-host proof.

Local clean browser -> `http://127.0.0.1:18080` -> QA static React/frontend -> same-origin `/api/` proxy -> QA FastAPI -> QA PostgreSQL and QA Redis. All containers attach only to `otttracker-tvqa-secondpc-p34_private`, an internal bridge. No API/DB/cache host ports are published. Frontend loopback publishing is proposed only after approval; the first synthetic boundary qualification can use no published ports.

Exact proposed names:

- `otttracker-tvqa-secondpc-p34-api`
- `otttracker-tvqa-secondpc-p34-frontend`
- `otttracker-tvqa-secondpc-p34-postgres`
- `otttracker-tvqa-secondpc-p34-redis`
- Network `otttracker-tvqa-secondpc-p34_private`
- Volumes `otttracker-tvqa-secondpc-p34_pgdata` and `otttracker-tvqa-secondpc-p34_redisdata`

Volumes are new QA-only local disk volumes, not production mounts/backups. They deliberately differ from the earlier proof's RAM-backed volumes. The local volume driver supplies no per-volume hard disk quota; disk monitoring and a stop threshold are required. No global disk/quota isolation is claimed. No host bind/source/home/Docker socket, worker, Beat, Cloudflare, external provider, mail, analytics, scheduler or automatic deployment is included. Restart policy is no; CPUs/memory/PIDs/logs are explicit; roots are read-only and all capabilities dropped.

Application compatibility remains a blocker. The current frontend TV API module imports a shared API-base helper, and the backend models/services depend on shared settings, base models and users/provider tables. The 42 candidates are not independently runnable. A separately reviewed QA bootstrap/connector and minimal dependency closure are required; never import held app/main/settings/authentication/Celery code simply to boot. Account/authentication behavior stays unqualified; disabled-account/static fixtures must not be presented as real authentication tests. The proposed QA_* variables are a **future image contract**, not proof that the current application honors them.

## Software and resource budget

Use one FastAPI/Uvicorn worker and bounded SQLAlchemy pools (proposed pool 5, max overflow 0), PostgreSQL with a proposed 128 MiB shared buffer/20-connection ceiling, authenticated Redis with 32 MiB maxmemory and no shared broker, and a prebuilt React frontend. Use a maintained PostgreSQL major/minor, Redis license/version and Python/Node/browser toolchain compatible with reviewed application artifacts; exact versions/digests on the new target remain PENDING. Existing source declares Python packages FastAPI 0.140.0, Uvicorn 0.51.0, psycopg 3.2.12 and redis client 8.0.1, plus React 19.0.0. These are inspected declarations, not evidence they are installed, compatible or cleanly reproducible on the second PC. Do not transfer the entire mixed requirements file or upgrade packages implicitly.

The proposed service caps are API **512 MiB/1 CPU**, frontend **128 MiB/0.5 CPU**, PostgreSQL **1,024 MiB/1 CPU** and Redis **128 MiB/0.25 CPU**: **1,792 MiB (1.75 GiB), 2.75 CPUs and 256 PIDs total**. Memory+swap caps are equal. Service tmpfs totals 128 MiB and may count against cgroup memory. Logs rotate at 2 MiB x two files per container, about 16 MiB aggregate declared log capacity. These are proposed ceilings, not measured consumption or reservations.

Allow roughly 0.7–1.5 GiB for one browser and an additional 1–2.5 GiB peak for builds; the active OS/daemon/browser/services budget is estimated at 6–10 GiB depending on platform. Do builds separately from latency/accessibility tests. Reserve about 15 GiB image cache, 15 GiB clean packages/builds, 2 GiB synthetic data, 3 GiB evidence/logs and 25 GiB headroom: 60 GiB free initial budget. Prefer 100 GiB free for update/build margin. Abort before new work below an approved 20 GiB remaining reserve; do not prune unrelated objects or enlarge caps automatically.

Expected performance is adequate for small synthetic functional tests on a qualifying 16 GB machine; HDD startup/build/DB I/O may be noticeably slower. No throughput, latency, benchmark or sustained-capacity guarantee is inferred. PostgreSQL supports major versions for five years, so select a still-supported version and current compatible minor during setup review. [PostgreSQL version policy](https://www.postgresql.org/support/versioning/).

Planned incremental hardware spend is **0 if existing hardware qualifies**. Do not buy RAM, SSD or a new PC until CPU/OS/free-space/health and upgrade compatibility are known. Optional upgrade prices remain quotation-dependent, not fabricated market estimates. Linux/Engine and a local self-managed stack can avoid a required commercial hosted service; Docker Desktop eligibility must be checked—free use is limited by its published terms. Redis version/license selection also needs explicit review; no paid Redis service is required by this plan. [Docker Desktop licensing](https://docs.docker.com/subscription-billing/desktop-license), [Redis licenses](https://redis.io/legal/licenses/).

No cloud VM, domain, tunnel, public certificate or infrastructure subscription is planned. As a budgeting example only, a 20–60 W PC used two hours/day for 30 days consumes about 1.2–3.6 kWh/month, excluding display; multiply by the owner's actual tariff. This is an assumed duty cycle, not a power measurement.

## Network and exclusivity design

**A second PC on the same home LAN is not isolated.** The baseline is an offline QA PC with Ethernet unplugged, Wi-Fi/Bluetooth/tether/VPN and other uplinks disabled, local screen/keyboard, no shared folders/remote desktop and a fresh non-synced browser profile. No production credentials, cookies, OAuth tokens, browser stores, database backups, media shares or Docker contexts enter that machine. Software acquisition is a separate maintenance activity with QA stopped; reconnecting invalidates qualification.

After separate approval, host and backend policies must deny non-loopback inbound/outbound and forwarded paths outside the QA bridge, including IPv4/IPv6, LAN/private/link-local destinations, external DNS/DoH, proxies, QUIC/UDP, host gateways and literal internet addresses. Do not use domain blocklists alone. This blocks accidental production API calls, protected PostgreSQL/Redis ports and the production Docker API independent of name resolution. No firewall rule has been applied. OS/backend/interface identities are unknown, so no potentially harmful generic firewall script is supplied.

An internal bridge and loopback frontend binding are additional controls, not a complete host/browser barrier. Containers may still access host bridge services depending on configuration. Docker warns that published ports can bypass ufw handling and documents a pre-28 localhost L2 exposure issue; use a maintained Engine >=28 and qualify the actual platform's effective INPUT/OUTPUT/FORWARD/VM filtering instead of assuming a GUI firewall proves isolation. [Docker/Ubuntu firewall caveat](https://docs.docker.com/engine/install/ubuntu/), [port publishing limitations](https://docs.docker.com/engine/network/port-publishing/), [Compose internal networks](https://docs.docker.com/reference/compose-file/networks/).

The QA browser connects only to its own loopback frontend. The proposed frontend config uses same-origin API proxying, CSP connect-src self and noindex headers. These do not replace host controls, and app images must separately exclude analytics/external images/provider SDKs/service workers. Do not browse QA from the production computer's credential-bearing browser.

Daemon write access must be held by a controller identity only. Ordinary QA users, Codex, Antigravity, editors and background clients must lack direct socket/pipe credentials; no remote TCP daemon listener is proposed. If the selected Desktop/account model cannot enforce this, use a separately approved Linux service-account controller or isolated VM/backend. A local file lock remains cooperative serialization, not global exclusivity. No broker, daemon ACL or endpoint change was implemented here; existing `deny_external_exclusivity` is unchanged. Docker daemon access is privileged. [Docker security model](https://docs.docker.com/engine/security/).

**NETWORK ISOLATION DESIGN: PENDING qualification and independent review.** The policy and candidate mechanism are specified in `network-policy.PROPOSED.md`; no network isolation PASS or external exclusivity is claimed.

## Controlled transfer strategy

`transfer-candidates.NOT-APPROVED.json` records all 42 historical candidates, historical/current hashes and byte lengths. Every entry is NOT_APPROVED with transfer_eligible false. These are captured metadata, not transferred files. TV-owned worker files in that candidate inventory do not release shared-worker/Celery holds.

Before transfer, obtain a stable owner-acknowledged capture interval, resolve dependency ownership, and approve exact paths, bytes, destination-relative names and SHA-256 hashes. The baseline repository/dirty working tree must be preserved; HEAD alone omits completed TV development. No blanket repo/worktree, dependency or directory copy is permitted. Reject links/junctions/path traversal, duplicate destinations, unknown owners and source drift. Record package and destination hashes, provenance and a manifest-bound receipt before any import/build. Any mismatch stops rather than overwrites.

Exclude .env/secrets, production Docker config and cached application images, databases/dumps/backups, media, browser profiles, .git, home/cloud stores, Pinterest, held Celery/authentication/recovery and unreviewed migration chains. Separately sourced clean packages/images also need explicit artifact approval and provenance; a cache is not automatically credential-free. Prefer a controlled encrypted removable-medium transfer after approval, scan/verify without autorun, then remove it before offline execution. No network share or production drive mount is proposed.

Resolve minimal foreign-key/base-model, API bootstrap and frontend shared-helper dependencies in a separate owner-reviewed patch/allowlist. Unresolved ownership remains blocked; do not silently expand the 42-file list or turn this metadata package into transfer approval. **TRANSFER PLAN PASS as a controlled design; actual transfers NONE.**

## Synthetic database design

Database name `tvqa_synthetic`; distinct QA-only bootstrap and nonsuperuser qa_app credentials generated on the second PC after approval, never copied from production. API receives only the app credential and restricted qa_cache credential; no DB superuser. No public/host database/cache ports, production schemas, customers, accounts or dumps. Ordinary Compose secret files need restricted host ACLs and are not an encrypted vault.

`synthetic-fixtures.DESIGN.json` contains fully invented metadata: **103 series, 104 seasons (including season zero), 311 episodes, three fake platforms**, and synthetic platform relationships. It is a design representation, not executable SQL or a schema-compatible importer. Future mapping must preserve the real model's subject/source-assertion/provider foreign keys and date precision constraints, with a fixture digest and reproducible import version. Synthetic external numeric IDs are never looked up at real providers. No user rows are supplied; account-state fixtures require separately reviewed synthetic principals.

The fixed clock is 2026-10-27T12:00:00Z with Asia/Singapore display. Calendar cases include date-only, unknown and month precision, UTC-to-Singapore date rollover, 2028 leap day, postponed and cancelled releases. One hidden series is excluded from public pages: **102 visible rows at page size 50 produce 50/50/2**; test stable tie-break ordering, invalid/tampered/filter-change cursors and continuation changes. Spoiler cases use invented sentinel overviews for future/unwatched episodes, explicit reveal, hide/reset and hidden-series exclusion. Tests must verify sentinel absence in default payloads, not just visually hide text.

No schema/migration ran. Startup must never run repository Alembic automatically. Official PostgreSQL first start normally bootstraps system catalogs; therefore first DB start must include separate G6 bootstrap approval, or a separately reviewed waiting wrapper must prevent initialization until then. Existing TV migration/dependency closure and held unrelated migrations are not qualified by this fixture design. **SYNTHETIC DATABASE DESIGN PASS; implementation/import PENDING.**

## Prepared inactive implementation package

All new artifacts are under `ops/tv-series-phase34/`:

- `compose.PROPOSED.json.inactive`: four proposed services, exact names, internal bridge, new volumes, synthetic environment/secret contracts, limits and healthchecks. No production Compose inheritance or host environment interpolation.
- `frontend-nginx.PROPOSED.conf.inactive`: QA-only loopback-access architecture, internal API proxy and CSP; intended to be baked into a clean reviewed frontend image, not mounted from production.
- `hardware-and-resources.PROPOSED.json`: reported hardware and 4/8/16 GB estimates.
- `synthetic-fixtures.DESIGN.json`: invented fixture design and behavioral cases.
- `transfer-candidates.NOT-APPROVED.json`: 42 unapproved candidates and hashes.
- `network-policy.PROPOSED.md`, `README.md` and `approval-gates.json`: platform-dependent controls, ordered instructions/stop points and seven approvals.
- `protection-baseline.json`, `validate_static.py`, `static-validation.json` and `ARTIFACT-MANIFEST.json`: local preservation/static evidence and package integrity inventory.

**IMPLEMENTATION PACKAGE PARTIAL.** It is deliberately non-runnable: image digests are unresolved REVIEW_REQUIRED markers; referenced QA startup/health wrappers and API/frontend images do not exist; target secret files are absent; no setup script is supplied or executed. The package defines what must be reviewed/implemented later and cannot be handed to Compose as an execution request. Do not port/repoint the current-host launcher implicitly. A dedicated endpoint and new bridge/full-app design invalidate the old loopback proof's automatic applicability.

Ran only the local data validator, `python ops/tv-series-phase34/validate_static.py`: **59 static checks PASS; 847 previous development/evidence paths unchanged**. It parses data and hashes files without Docker/subprocess, application imports, network tests or SQL. It checks names, inactive markers, caps, mounts, no interpolation, unapproved transfers, fixture counts/pagination and unopened gates. It does not prove the future wrappers work, schema compatibility, hardware capacity or runtime isolation. No old phase/test results were counted as new runtime qualification.

## Separate approval gates and recommended next step

All gates are NOT_APPROVED and independent security review is PENDING:

1. **G1 install:** approve the physically identified second PC, supported OS/backend/software versions, provenance and license eligibility. OS replacement/firmware/virtualization changes need explicit scope; no install now.
2. **G2 network/daemon:** approve exact firewall/interface and daemon-writer controls after OS/backend identification. No production-machine change. Establish offline posture and controlled client access, then independent control review.
3. **G3 transfer:** approve a new exact hash-bound file/dependency/artifact allowlist after ownership and capture review. The 42 candidates remain unapproved.
4. **G4 create:** approve exact new containers/network/volumes, pinned clean image digests, bounded resources, target daemon identity, ownership/exclusivity and create-only stopped state. No creation now.
5. **G5 start:** approve explicit workloads, ordering, duration and supervision. No implicit dependency starts or restart policy.
6. **G6 schema/data:** approve QA-only catalog bootstrap, reviewed schema/migrations, least-privilege roles and synthetic initialization separately. DB first start and G6 may need coordinated approval; neither implies production migration permission.
7. **G7 tests:** approve exact isolation/runtime/browser/lifecycle cases and synthetic controls after the earlier gates. A minimal synthetic-only boundary package may be qualified before TV transfer; no live production protocol/authentication probes are implied.

Cleanup, later reconnect/update and any production deployment require separate scopes; no approval is fabricated. Phase 24 screen-reader qualification and all Pinterest, shared Celery, authentication/recovery, migration and release holds remain unchanged.

**Next step:** obtain the second PC's CPU model/architecture, OS/edition/build, virtualization status and free/healthy storage. With the reported 16 GB RAM and 1 TB capacity, qualify the existing hardware before purchases. Then present exact G1 installation and G2 isolation/controller proposals for separate owner approval and genuine independent review. No setup, transfer or resource creation is authorised by accepting this planning report.

Final status: PHASE 34 COMPLETE for planning/preparation; DEDICATED QA ARCHITECTURE READY as a proposed design; SECOND-PC HARDWARE PENDING; NETWORK ISOLATION DESIGN PENDING; SYNTHETIC DATABASE DESIGN PASS; TRANSFER PLAN PASS; IMPLEMENTATION PACKAGE PARTIAL; INDEPENDENT SECURITY REVIEW PENDING; QA RESOURCES CREATED NONE; PRODUCTION UNCHANGED by task actions and sampled source/evidence hashes; DEPLOYMENT NO-GO.
