# Phase 14 — bill of materials and ceiling check

25 October 2026, Asia/Singapore. **No purchase, account creation or billable resource provisioning authorized or performed. SGD 235/month is provisional, not spending permission.**

`ops/tv-series-phase14/evidence/cost-bom.json` extends the unchanged Phase 13 arithmetic with explicit persistent volume and central audit-event allowances. Planning FX is USD 1 = SGD 1.35, with10%reserve. It is not a current exchange quote. Selected-region calculator, actual tax/account terms, usage/retention, resource size and supplier availability remain unverified. No free credits or existing-host retirement savings are assumed.

## Monthly USD inputs

- Linux8 GiB/4 vCPU budget example:48. Actual sustained capacity not qualified.
- Optional daily VM snapshot:14.40, corresponding to published30%of that VM example. The host request currently keeps backups=false pending explicit backup-plan selection; this item is not silently enabled.
- Separate20 GiB LUKS state volume:2. Provider block storage list is USD0.10/GiB/month. Actual required DB/media/Docker size remains unknown. [Official volume price](https://docs.digitalocean.com/products/volumes/details/pricing/).
- Database disk is included in the20 GiB example, not a managed database purchase. Managed relational DB incremental line is0only because PG16 is hosted on this VM, not because managed PG is free.
- DynamoDB head/events/reads/writes/PITR:3–10 provisional at Phase 13small workload; actual region and transaction consumption need pricing.
- Authority HTTPS/compute:3–10 provisional. No serving function/API has been created; code, traffic and existing deadline viability need independent qualification.
- Receipt storage/requests:2–8 provisional. Protected retention can remain billable past QA teardown. No single mutable head or unverified lifecycle expiry substitutes for retained evidence.
- Off-host base/WAL/data backups:5–20 provisional, Phase 13effective50 GiB retained assumption. Full media/change rate/retention may exceed this; no protected data was inspected to size it.
- Two-key planned custody/usage:2–5; one state key is defined now, signed-receipt key/integration still required. Not a claim that two keys were created.
- Central CloudTrail data-event/delivery/retention allowance:2–8 additional provisional. API/audit event rates can raise it substantially; create source-account trails delivering to independent audit custody, not an unfounded cross-account capture claim.
- Monitoring/alerts:0–10 incremental provisional; external outage alerts and measured delivery remain required even if shared tooling is used.
- Registry retention:5–10 provisional; exact signed registry manifests unavailable.
- Network beyond included quota:0–20 provisional; private-link, NAT, VPN, cross-region and paid load balancer are excluded and must be added if selected.

With optional VM snapshots: subtotal **USD86.40–165.40**, reserve/FX **SGD128.30–245.62**, rounded **SGD 130–250/month BEFORE TAX**. The upper case already exceeds235. Any applicable tax increases the total further; this is not an all-in budget approval.

Without optional VM snapshot, arithmetic becomes approximately **SGD106.92–224.24before tax**, rounded110–225. This is a comparison only, not permission to remove required backup controls to pass a ceiling. Mandatory off-host base/WAL/data restore and reproducible host recovery must actually qualify before choosing that option; tax/usage/retention could still exceed235. Current cloud-init/host templates do not provision those off-host backup services.

## Fit and owner decision

Compute/storage low-volume example may fit the ceiling; maximum complete scenario does not. Owner must choose a priced/qualified backup and retention profile, independent custody, region and tax assumptions, and approve exact spending/duration/caps or explicitly revise the provisional ceiling. Do not downsize memory or relax authentication/retention without capacity/security evidence.

Phase 13model assumes roughly1.1million authority calls/month. Fifty `allowed()` checks/second continuously require259.2million head calls/month before transitions/retries and invalidate this range. Full-history scanning/SDK calls, CloudTrail data events, WAL/media, cross-account reads and retained failed operations must be measured. No256/64qualification was run. Actual vendor quote and sustainable capacity remain blockers.

Setup/operational labor, existing electricity/internet/domain/Cloudflare bills, migration/transfer work and taxes are excluded. Phase 13hypothetical50–90engineering hours/4–8monthly operations estimates are not a vendor quotation or new spend authorization. Use the official [compute list](https://www.digitalocean.com/pricing/droplets), [snapshot rates](https://docs.digitalocean.com/products/backups/details/pricing/) and selected AWS regional calculator with account terms before approving any resources. No cloud CLI or pricing-account login occurred.
