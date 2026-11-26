# API exit-255 failure — read-only investigation, 16 October 2026

## Conclusion

**The exact cause of exit 255 remains UNCONFIRMED.** Retained daemon logs prove a failed replacement deployment and its repeated exits, but neither an application traceback nor the removed replacement's exact image/command/environment survives in the inspected evidence. No API, database, application image, migration or runtime configuration was changed by this investigation.

## Direct evidence

- Prior production API `7f06fc95b97a…` restarted after **exit 1 at 07:26:10.447 SGT**, immediately after Docker Desktop startup. This precedes the replacement failure and is a separate exit code.
- Host logs record creation/startup of replacement API `dcce6a14484f…` around 07:26:22. VM daemon records show **15 exits with code 255**, from **07:26:23.470 through 07:32:18.346 SGT**, with restart count increasing from 1 to 15 under `unless-stopped` and `manualRestart:false`.
- Compose deleted that failed container at **07:33:00.088 SGT**. Both that container and the preceding API's directories are absent under Docker's surviving `containers/` filesystem, so their JSON stdout/stderr logs and config files are unavailable there.
- A bounded Docker events query for the failed container during the incident returned no retained events; it did not recover the missing startup configuration. The daemon's rotating VM logs remain the evidence for exit codes.
- Startup-time daemon cleanup reports `layer not mounted`, including the prior API at 07:26:05.725. These cleanup messages do not identify why the application subsequently exited.

## Startup configuration comparison

The retained last-qualified pre-outage API image `sha256:2ed572318ced7da1d6677bdc9a2b1dc7511f7fb5cb7f02e3465b473c831e1f26` has default command `python release_start.py`, user `10001:10001`, no entrypoint. Its preserved release source/checkpoint (`ops/dream-cast-release-20261015/release_start.py`, also retained in the homepage qualification) performs a read-only DB revision check for `c13a2026dream`, then execs Uvicorn; it does not migrate. This is retained image metadata plus preserved qualified source, not a newly executed test of that image.

The root checkout's separate `release_start.py` expects **c12a2026merge**. That file differs from the qualified c13 launcher. It would fail its revision check if executed against the current c13 database, but there is **no evidence that the exit-255 container executed it**. An unhandled Python revision-check exception ordinarily yields exit 1; it cannot be equated with the observed 255 without the actual traceback/launcher chain.

Current rebuilt API image `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562` uses:

```text
sh -c 'alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*'
```

Current startup logs at 07:36:16 show Alembic context/transactional-DDL initialization, then application startup complete and Uvicorn at 07:36:17. No `Running upgrade` or failed migration appears in these retained current-startup lines. A file-only Alembic ScriptDirectory inspection finds sole head **c13a2026dream**, matching the read-only database revision. No `alembic upgrade`, `current` or migration execution was invoked by this investigation.

The current base Dockerfile installs dependencies, copies the dirty repository, builds frontend assets, sets user 10001 and defaults to the Alembic/Uvicorn shell chain. `.dockerignore` excludes production media/private uploads, backups and environment files. The earlier and current startup approaches differ; this establishes deployment drift, not the exact contents of the removed intermediate image.

## Assessment of candidate causes

- **Migrations:** not proven. The failed replacement's migration output is unavailable. The current image and DB agree at c13, and current startup succeeds. The October 4 TMDB-nullability failure must not be reused as this incident's explanation.
- **Application/configuration exception:** possible, not proven. The old original API's exit 1 and differing launchers warrant review, but no relevant traceback or removed-container environment is available. Current API/worker/beat selected secret-bearing settings agree in memory; that does not reconstruct historical values.
- **Resource exhaustion:** no matching OOM/kill evidence was found in retained VM log lines for 07:26–07:36 SGT. Current API has OOMKilled=false and no explicit container memory cap (`Memory=0`, `MemorySwap=0`); those facts cannot rule out a historical host/VM resource event affecting a deleted container. Exit 255 is not by itself proof of OOM.
- **Database startup ordering:** the qualified launcher connects immediately and has no retry loop. Docker daemon restart policies do not perform Compose health-gated orchestration. A transient DB-readiness failure is a plausible explanation for the original API's exit 1, but prior DB startup logs/exception are unavailable. Current PostgreSQL logs begin at 07:36:05 and cannot prove readiness at 07:26:10.
- **Deployment/startup interruption:** confirmed operational failure mode. Compose replaced the API and tunnel; the API repeatedly failed while its dependants could not complete startup. Later default-profile application replacement restored six services while excluding the optional tunnel. The exact invoking process/operator and failed API exception remain unresolved.

## Proposed next steps — no modification authorized

Preserve existing qualified images and the retained daemon evidence. Seek an existing terminal transcript, Docker Desktop diagnostic bundle or externally captured stdout/stderr from 07:26–07:33, and identify the exact image/Compose overrides used for `dcce6a14484f…`. Without that evidence, report the underlying exception as unknown rather than triggering a speculative migration or rollback.

For a separately approved future deployment, review immutable image selection and a c13-compatible no-migration startup command. Any readiness/retry correction should be tested in an isolated environment and separately approved. Do not execute the checkout's c12 launcher against production or run a broad rebuild as a diagnostic.

Evidence: `ops/outage-20261016/api-exits.json`, `daemon-mutations.json`, `followup/api-daemon-evidence.jsonl`, `api-retained-events.jsonl`, `oom-check.json`, `image-startup.txt`, current startup observations and the preserved release sources. Searches found no exact exception. No reproduction container was launched, no API was restarted, and no production migration/DDL/DML was run.
