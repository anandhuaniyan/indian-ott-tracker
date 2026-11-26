# Phase 9.5 — owner approval and executable acceptance checklist

24 October 2026, Asia/Singapore. **Phase 9.5 preparation complete; production unchanged by this task. Code-only deployment NO-GO. Full TV activation NO-GO. All holds preserved.**

Evidence: `ops/tv-series-phase9-5-20261024/`; prior Phase 9 evidence is reused, not overwritten. No application, authentication, migration, configuration, candidate or image changes.

## Owner record — not filled or approved here

- [ ] Choose A (OFF-code only) or B (public read-only) and exact exclusions.
- [ ] Name release operator and communication contact.
- [ ] Name rollback decision owner/operator and alternate/contact.
- [ ] Name database recovery/security reconciliation owner.
- [ ] Name monitoring owner and escalation channel.
- [ ] Explicit SGT maintenance date, start and end; rollback buffer and decision deadline.
- [ ] Obtain explicit Chess/Games, OTT corrections, Journey, Instagram, authentication and infrastructure hold-owner acknowledgements. No message or interruption has been sent on your behalf.
- [ ] Confirm external deployments/migrations/events and live matches immediately before window; old sidebar status or an empty room sample is not clearance.
- [ ] Bind exact approved source/config/registry image digests, migration chain, secure rollback, protected backups and acceptance thresholds.
- [ ] Review all applicable R01–R17 evidence and separate production authorization only when cleared. Selecting A/B alone authorizes nothing.

## Manual Safari/VoiceOver test — executable reviewer steps, NOT EXECUTED

Prerequisites: a qualified reviewer, macOS Safari plus an iOS Safari device/VoiceOver, documented OS/browser/AT versions, and an owner-approved reachable isolated QA origin with labelled synthetic fixtures and egress containment. No target device/reviewer/approved QA access was supplied. Do not expose a fixture server publicly, create a tunnel or use production sessions to make this checklist executable.

1. Record reviewer/date/device, QA origin/artifact identity, flags and full-keyboard setting; enable Safari's intended link-tabbing policy and record it rather than treating default headless WebKit as acceptance.
2. In OFF mode, navigate existing movie/site/game/account links without writes. Verify unchanged header order/names, brand link, visible focus and no TV request/navigation. Record shared-header 320px/large-text behavior.
3. In explicit QA ON mode, use keyboard only to open/close TV Series, visit Discover, Calendar and All Series, use Shift-Tab back, Escape where supported and follow deep links/back/forward. Check focus order, no trapped/obscured focus, and no dependence on pointer hover. Report native disclosure behavior, do not assume Escape is implemented.
4. With VoiceOver, read banner/main/navigation/headings, link/button/form labels, expanded/collapsed disclosure state, native season selection and Specials/episode hierarchy. Verify no redundant decorative image announcement.
5. Test catalogue query/filter/pagination, loading/empty/error/retry and slow response. Check current selection/readiness, focus retention and sensible announcements without repeated whole-list reading.
6. Repeat at mobile/tablet/desktop widths and 100/125/150/200% text/browser scaling. Check brand/full labels/native date/select segments, menu bounds, no clipped content or page-level overflow. Distinguish root text emulation from actual browser/device zoom.
7. Enable reduced motion in OS and repeat navigation/skeleton/controls; confirm no unnecessary animation/smooth scrolling, visible status/error indicators and non-colour-only state.
8. Test successful and failed poster requests with known fault evidence, and record any shared-context difference without assuming caching. Private routes must remain OFF/quarantined; do not use fake authority acceptance as manual security proof.
9. Record each step PASS/FAIL/BLOCKED/NOT TESTED with redacted evidence and actual reviewer sign-off. Any missing device/reviewer is BLOCKED, never an automated PASS.

## Backup, recovery and retention acceptance

- [ ] Protected current full backup: identity/checksum/time/retention/access/encryption/custodian, and independently protected recovery history. Never overwrite an old backup.
- [ ] Actual isolated full-data restore and exact-chain rehearsal; compare protected tables/rows/constraints/sequences and actual security history. Phase 9 schema-only plus synthetic records is insufficient.
- [ ] RPO maximum15min/preferred5min and zero lost acknowledged revocations proven for supported recovery; WAL continuity and trusted reference must survive relevant rollback domains.
- [ ] Verify retained forward/rollback registry images and old/new client assets with approved production configuration. A local image ID is not registry/retention approval.
- [ ] e95/f1 are already applied from current c13 and must not be rerun. If an older recovery path reaches e95, approve/verify independent archive export first; downgrade creates an empty archive only.
- [ ] If f1 fails after concurrent commits, capture revision, committed/invalid index catalog and stop. No blind retry/drop/stamp. A DB recovery owner must approve reconciliation against exact expected schema.
- [ ] If backend succeeds/frontend fails, retain compatible secure schema/backend and recover only qualified frontend/assets where possible. Never roll back to an older ungated API after security cutover.
- [ ] If schema succeeds/TV activation fails, keep flags OFF and retain schema/history/progress. No destructive series downgrade or stale whole-DB restore.
- [ ] If DB rollback becomes necessary, stop for separate disaster-recovery authority; quarantine auth until independent security history and later unrelated writes are reconciled. No zero-loss proof means no release.

## Monitoring, escalation and decision control

Before execution, owner must supply baseline window, observation duration, numerical API/DB/search/calendar/console error budgets, p95 latency/resource/lock thresholds and restart limits. None is invented from serial QA samples. Any security invariant breach, unexpected data/schema/service change or lost acknowledged revocation is an immediate stop regardless of performance budgets.

Monitoring owner stops progression on failed gate and informs named release/rollback/recovery owners. Preserve journal, receipts and protected state; reconcile unknown outcome before retrying. Rollback owner chooses only the previously qualified application/flag rollback; database recovery requires the separately named recovery/security authority. Current owners/window/thresholds remain BLOCKED. Reference the detailed Stage A–H procedure in PHASE-9-ROLLBACK-PLAN.md; no new production command is authorized here.
