# Private admission and recovery continuation

22 October 2026, Singapore time. **Production remains NO-GO; nothing deployed.**

The user confirmed another session was paused and then requested “execute now.”
That execution request was recorded, but did not remove the existing requirement
not to bypass unresolved security gates. No production migration, API restart,
database/session write, Redis change, media operation or Journey deployment was
performed. Production inspection remained read-only. The maintenance request is
for immediate execution; a window end and other event holds were not supplied.

## Local work completed

Prepared a concrete private-admission stage using the **existing pinned images**:
Uvicorn listens only on `/tmp/ott-auth-preopen.sock`, with no TCP listener. The
existing frontend/Nginx API upstream therefore cannot admit public API traffic.
An authorized operator can validate HTTP and WebSockets over the Unix socket
from inside the container, without weakening authentication or cookie settings.
After acceptance, recreate the same image with the same database/generation and
normal TCP command. This makes private acceptance possible without modifying
Cloudflare, Nginx, frontend or media infrastructure. Public API calls are
unavailable during this interval; timed games may continue counting.

The final isolated lifecycle run retires the other QA API before stale-database
recovery, then tests the main API's private stage on the pinned forward and
recovery images. Both localhost and network-address TCP requests were refused.
Private health, old-cookie denial, normal user/admin login, logout/replay,
preserved valid sessions, revoked reconnect denial and authenticated WebSocket
PING all worked. The subsequent two-worker TCP cutover tests retained the
qualified initial generation. All owned QA resources were removed.

`recovery_plan.py` also prepares fresh-epoch recovery overlays from independently
reviewed external history. It rejects missing/unreviewed history and reused or
invalid epochs, reserves a fresh random epoch in its output plan and gives both
forward/recovery images the same value. It creates a new local plan directory;
it does not overwrite the external source journal, start Docker or grant
production approval. Generated QA history/plans are fixtures, not production
epoch history. A reviewed incident journal must remain outside restored DB/Redis
history and be independently retained.

## Evidence

- **Six planner tests passed**, including missing history, epoch reuse, private
  transport and generation consistency through TCP opening/rollback.
- **249 lifecycle expectations passed**, including the earlier explicit unsafe
  PostgreSQL-restore negative control. Expected assertions passing does not mean
  the unsafe path became safe. Of these, **28 assertions** directly cover private
  forward/recovery acceptance.
- The old-cookie replay after stale PostgreSQL restore under an unchanged epoch
  remains 200 in the deliberate negative control. Fresh external epoch plus
  private admission denied those user/admin cookies and admitted fresh sessions.
- Generated private Compose overlays parsed successfully; their health checks
  use the Unix socket. Existing port mappings remain, but the application has no
  TCP listener while private. Opening TCP retains the existing proxy-header
  behavior and requires the same incident generation.
- The new health helper passed production **read-only preflight**: one old API,
  revision `c13a2026dream`, no production migration. Its private/post production
  modes were not run against production; the private transport/authentication
  behavior was tested by the synthetic isolated probe.

Forward image remains
`sha256:a1ce4ed34ac5b16e5e579b9af9220a6672f36731ce9cee3c3b2bcef897127637`;
recovery remains
`sha256:d0f434d8f0bda72e8095de2263752be18cc92e7529b1b632dcecbed63cf7489d`.
No application or schema-source changes, new images or production journal were
introduced by this continuation. The earlier 207-test evidence applies to the
pinned images, not automatically to today's working tree; it was not relabelled
as a new regression run here.

The final source/image verifier **failed**: local
`app/core/websocket_auth.py` differs from both qualified images. The local delta
adds pre-receive closed checks, adjusts cancellation cleanup and stops suppressing
RuntimeError on close. Its provenance was not established and this continuation
did not edit or overwrite it. The paused session may have left edits behind;
pausing work does not reconcile them. See `source-drift.json` for the full image
inventory comparison and selected-test drift. Review this delta with its tests
and either qualify it in both new pinned images or explicitly reconcile the
release source; never rebuild silently from the dirty workspace.

Despite this local source mismatch, the read-only closing check matched all 52
original production containers and found healthy API/Redis/read-only PostgreSQL.
The isolated proof in this report deliberately used the earlier exact pinned
image IDs; it does not qualify the newer local WebSocket edit.

## Remaining gates

The private-admission design is now demonstrated locally. It does **not** detect
an out-of-band PostgreSQL restore, authenticate an external journal's provenance
or stop an operator with Docker/database privileges from bypassing the runbook.
The image cannot distinguish old authoritative rows from newer authoritative
rows by itself. Same-generation stale database recovery remains forbidden.

Before production execution, review/install the controlled recovery executor
and independently retained epoch journal, qualify the actual operator-account
private acceptance procedure, and review the private-to-TCP cutover commands.
Refresh health/capacity/backup/RPO evidence: the 21 October backup remains a
historically verified restore, not a newly taken backup in this continuation.
Confirm the complete maintenance/event hold. Then obtain execution authorization
against that concrete, reviewed plan; the earlier execute-now request was not
acted on while NO-GO remained in force.

Source/image reconciliation is now an additional explicit gate. The failed
verifier must be resolved and rerun; it must not be bypassed merely because the
earlier image-only tests passed.

Commands and exact transport boundaries are documented in
`ops/auth-admission-recovery-20261022/COMMANDS.md`. Its production guard remains
NO_GO. Never substitute a stale database restore or an older authentication image
for the qualified image-only rollback.
