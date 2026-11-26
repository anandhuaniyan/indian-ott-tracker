# Dream Cast production deployment — SUCCESS

Completed **15/10/2026, 13:54:09 Singapore**. The user explicitly approved this production release. The guarded migration and only the exact approved API/frontend replacements completed. No rollback was required. Farm & Build was not upgraded. No unrelated application, production database volume, Redis, worker, beat, tunnel or Discord container was replaced/restarted by this release.

## Exact production state

- Compose project: **indian-ott-tracker**.
- API image: **sha256:2ed572318ced7da1d6677bdc9a2b1dc7511f7fb5cb7f02e3465b473c831e1f26**; container **7f06fc95b97aadf27e8eaa1c168ec8b835d969458a948d29be48628db8b5100a**; started 15/10/2026, 13:36:13 Singapore.
- Frontend image: **sha256:1442e3b52cd0bcaaa81a2cbebac521dcc6f0ab0dc785fede96b3b7fd395493fa**; container **5b76c053c52435f03cd9028397ef7925a48754cf2157cb7f4b204c98d66fed08**; started 15/10/2026, 13:36:47 Singapore.
- Database: **c12a2026merge → c13a2026dream**, five additive Dream Cast tables. Guarded transaction committed before candidate startup.
- Final data counts: 48,193 movies, 10 existing users, 1 existing community rating. Temporary negative-ID movie fixtures and all temporary accounts were removed.

## Preflight and execution — PASS

The approved commands.ps1 reran the complete corrected preflight immediately before migration. Seven healthy/running production services, expected labels and canonical project directory, exact current images/configuration/environment, network and volumes, c12 revision, no duplicate stack, preserved Discord integration and all-host resource isolation passed. All 79 environment key/value hashes remain equal after deployment; Compose reordered the environment array, without changing values. No secret values were printed or exported separately.

The four replaced media-app IDs and added Seerr container were reported as unrelated project `compose` activity. Their ports, mounts and network do not conflict with OTTTracker. The exact-state Discord/stopped-utility exceptions remained preserved. PostgreSQL, Redis, worker, beat and tunnel retain their pre-release container IDs, images, configuration, mounts and restart counts.

Executed exactly:

```powershell
Set-Location 'C:\Users\anadh\Development\indian-ott-tracker'
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Deploy -Approved
```

The script used the bound migration SQL, explicit revision lock/check, 3-second lock timeout and 60-second statement timeout; then API health/read/auth checks, followed by frontend startup and protected-infrastructure postflight. No build, pull, broad service update, schema downgrade or destructive Docker command ran.

## Verified recovery backup — retained

Archive: [production.dump](C:/Users/anadh/Development/indian-ott-tracker/backups/dream-cast-20261015T052227231Z/production.dump). **155,051,674 bytes**, SHA-256 **f47d81e263a52219085e0a0fdfc0d1b4638b3f3ace237374ef74ce841e642738**.

The fresh 15 October backup restored in an offline PostgreSQL 16 verifier with all **83 tables** matching counts/content fingerprints and semantic schema. Source ownership/ACL metadata remains in the archive; only isolated restore ownership/ACL remapping occurred. Private Windows ACLs and Git/Docker exclusion were verified. Prior backups remain retained. The successful retry/completion certificates are bound in the manifest; initial harness failure evidence is preserved.

Certification: backups/dream-cast-20261015T052227231Z/20261015T052408578Z-verified-backup-retry.json; completion: backups/dream-cast-20261015T052227231Z/20261015T052408578Z-completion-retry.json. The backup was approximately 14 minutes old at deployment, within its 24-hour limit.

## Dream Cast production verification — PASS

Actual HTTPS verification at **https://otttracker.in** passed 18 grouped checks:

- Production HTTPS movie page renders Dream Cast beside existing metadata.
- Verified synthetic users login and signed sessions work through production HTTPS.
- Suggestion creation and duplicate grouping keys; same-account duplicate rejected.
- Private no-store pagination, stable nonduplicated pages and nickname privacy.
- Real production actor autocomplete returns canonical people.
- Like, dislike, switch and remove preserve exact vote counts.
- Anonymous writes, self-votes, nonowner edits and nonadmin moderation denied.
- Actual frontend duplicate group, View More and Show Less work.
- Mobile form and actor autocomplete selection submit successfully.
- Owner edit/delete, reports, admin hide/restore and hidden suggestion denial.
- Hidden/internal movies and known suggestion IDs fail closed in production.
- Existing actual cast, crew, release information and source ratings unchanged.
- Existing home, search, games/leaderboards, ratings, OTT, support config and admin API reads pass.
- Existing normal/deep/live search, games, requests, donations, OTT and admin routes render.
- Chromium: 320/390/768/1440 layouts, controls, form, pagination, canonical and JSON-LD pass.
- WebKit: 320/390/768/1440 layouts, controls, form, pagination, canonical and JSON-LD pass.
- Production sitemap and robots remain available.
- Logout revokes synthetic signed sessions.

The security checks used newly created, clearly named verified synthetic USER/ADMIN accounts and two hidden/internal synthetic movies. They tested known suggestion IDs, ownership, anonymous writes, normal-user admin denial and fail-closed hidden/internal listing/mutations. Existing movies were never hidden or repurposed for these checks. Canonical people autocomplete and actual actor images rendered; public casting payloads omitted owner IDs/emails and used private/no-store cache headers.

Temporary suggestions, reactions, reports, profiles, accounts, hidden/internal movies, matching test moderation audit entries, known test cursor tokens and issued test sessions were removed. Only recorded fixture IDs/identifying reasons were targeted. Ordinary read snapshots follow the feature’s normal short expiry/cleanup policy; unrelated reader cursors were not broadly deleted.

Evidence: ops/dream-cast-release-20261015/production-verification/attempt-1792042887081/smoke-results.json, cleanup-results.json; ops/dream-cast-release-20261015/production-verification/all-attempt-session-cleanup.json.

## Existing functionality and data preservation — PASS with stated limits

Production homepage, local search, actual live-TMDB Deep Search API, search routes, movie details, Cast & Crew, release information/OTT, games (including reconciled chess and Sequence Finder), supported leaderboard, community-rating reads, request/donation forms, authenticated administrator dashboard, signed login/logout, canonical metadata, JSON-LD, robots and sitemap passed. No real payment, request-email delivery or notification broadcast was initiated.

Existing users, auth tokens, community ratings, game scores/chess ratings, support contributions/audit/profiles match their pre-release snapshot fingerprints. All **128 original game sessions** also match exactly. The live session count is 129 because one anonymous Farm & Build session was created at **13:27 Singapore, before this deployment**; it was preserved untouched. Existing canonical movie-1 cast, crew, release groups and source ratings matched before/after the casting checks. This was not a full-table rehash of the 1.6-million-row credits table on production; earlier isolated migration tests certified preservation of all 82 existing data tables and 1,808 schema objects.

Current exact image IDs and unchanged production bases preserve the prior reconciliation evidence: 214 existing frontend assets and 334 API files retained, no dependency upgrade. Earlier 318 backend, 1,047 frontend, nine PostgreSQL concurrency and isolated-browser checks remain prior qualification; they are not misrepresented as newly rerun full suites. The corrected gate’s 31 tests passed before approval.

Existing Redis/session settings and every authentication secret value remain equivalent, and Redis was not replaced. Synthetic signed sessions and logout were tested live. Existing users’ private session tokens were not extracted or impersonated.

Preservation evidence: ops/dream-cast-release-20261015/production-verification/preservation-results.json.

## Browser verification and screenshots

**Chromium and WebKit passed at 320, 390, 768 and 1440 px** with no horizontal overflow, clipped casting controls or JavaScript page errors. Voting touch targets were at least 44×44 px. Inline form open/cancel, mobile Chromium submission, autocomplete selection, View More/Show Less and metadata checks passed. The Dream Cast form is inline rather than a modal. Physical Android/iPhone devices were unavailable and were **not** tested.

- [Chromium mobile](C:/Users/anadh/Development/indian-ott-tracker/ops/dream-cast-release-20261015/production-verification/attempt-1792042887081/chromium-390.png)
- [WebKit mobile](C:/Users/anadh/Development/indian-ott-tracker/ops/dream-cast-release-20261015/production-verification/attempt-1792042887081/webkit-390.png)
- [Chromium tablet](C:/Users/anadh/Development/indian-ott-tracker/ops/dream-cast-release-20261015/production-verification/attempt-1792042887081/chromium-768.png)
- [WebKit desktop](C:/Users/anadh/Development/indian-ott-tracker/ops/dream-cast-release-20261015/production-verification/attempt-1792042887081/webkit-1440.png)

All eight width/engine screenshots are retained in the same evidence directory. Mobile screenshots were visually inspected; actor images, nickname attribution and controls rendered correctly.

## Monitoring — PASS

Monitored **15/10/2026, 13:43:26 to 15/10/2026, 13:54:01 Singapore**, **634.8 seconds** across **11 samples**, after successful smoke testing. Public HTTPS frontend, games and Dream Cast probes returned 200; database connectivity/revision, worker/beat health, tunnel connectivity and all resource guards passed. No unexpected restarts, HTTP 5xx, tracebacks, fatal/migration errors or logged invalid-password/cross-origin failures were observed in this monitoring window.

Discord’s exact container/configuration/network state remained unchanged and its existing listener is reachable from the API. Notification configuration remains `EXISTING_BOT`; stored history contains 317 successful delivery records. A generic GET /health returns 404 because that listener does not expose that route; it is not used as a positive health assertion. No live test notification was sent, so current channel delivery is not independently certified by a new message.

Monitoring evidence: ops/dream-cast-release-20261015/production-verification/monitor-1792043006412/result.json and samples.jsonl; Discord check: ops/dream-cast-release-20261015/production-verification/discord-readcheck.json.

## Warnings and retained harness failures

Browser request failures were not silently ignored: Google Fonts and third-party analytics/beacon requests were blocked by the existing CSP; the original retained HTML already requests those fonts, the nginx configuration is inherited unchanged, and every original frontend layer remains in the candidate. One canonical movie poster URL intermittently failed in the browser, then returned HTTP 200 in a separate public check. Dream Cast actor images rendered in both engines. These are existing-policy/external-resource warnings, not server 5xx or a casting regression; no unvalidated CSP change was deployed.

- fonts.googleapis.com — csp: 19 recorded browser request failures.
- static.cloudflareinsights.com — csp: 19 recorded browser request failures.
- image.tmdb.org — net::ERR_FAILED: 5 recorded browser request failures.
- www.googletagmanager.com — csp: 5 recorded browser request failures.

The final smoke file marks functional/security checks passed while retaining these network warnings. Earlier harness attempts failed on the existing detail response wrapper, an immediate assertion before Show Less finished, and an unsupported chess leaderboard URL. The supported leaderboard endpoint and real UI readiness were then tested; each attempt’s fixtures were cleaned. The first monitoring start used array-order equality instead of the already-qualified semantic environment comparison; all 79 values were equal. The monitor was restarted and completed a fresh full ten-minute window. No candidate or production configuration was changed to force a pass.

Snapshot-table growth and contextual nickname moderation remain operational follow-ups. Physical-device testing, payment/email delivery and a new Discord message remain outside the completed checks. No critical regression appeared requiring rollback.

## Rollback readiness — PASS; not executed

Compatible API rollback: **sha256:a61f6dfb1654e3aec727cc10a0d257d897c81545b3bfdd631f2cf2536a93ca39**. Original frontend: **sha256:8f3980e0102b69e2670fc18aea0231f94d33013ff93e8af53d5b8d1dd0c338ae**. Both remain available; the revised read-only rollback guard passed against the deployed c13 stack. Exact-image data/session-preserving rollback was previously rehearsed in the isolated production-data clone.

```powershell
Set-Location 'C:\Users\anadh\Development\indian-ott-tracker'
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Rollback -Approved
```

Rollback restores the original frontend first, then the compatible API; it retains c13 and all Dream Cast data. Never use the old c12-only launcher, restore an old backup over the active database, drop feature tables or remove volumes as application rollback. A database disaster restore requires a separate controlled recovery decision.

Machine-readable final receipt: ops/dream-cast-release-20261015/production-verification/deployment-receipt.json. **Actual release status: SUCCESS, with the warnings and verification limits above.**
