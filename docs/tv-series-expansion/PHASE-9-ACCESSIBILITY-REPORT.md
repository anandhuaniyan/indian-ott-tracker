# Phase 9 — accessibility qualification

24 October 2026, Asia/Singapore. **Production NO-GO. Read-only production inspection and isolated QA only; no production execution authorization. All existing holds preserved.**

Evidence directory: `ops/tv-series-phase9-20261024/`. PASS is scoped evidence, not permission. BLOCKED requires a missing dependency/approval; NOT TESTED is not a pass.

**Automated/current local reflow PASS; final accessibility BLOCKED.** UI/UX skill guidance applied while preserving existing components, native controls, typography and Phase 8 repair. No application UI source changed in Phase 9.

## New automated evidence

- **288 header cases:** frozen/current OFF/ON, Chromium/Edge and WebKit, synthetic guest/admin/user, 320/768/1440px and 100/125/150/200% root text. All **144 current cases pass**, zero current clipping/overflow; six frozen cases retain the old brand defect. Current cases include **1,656 visible-focus checks**. Thirty-six normal-size geometry/navigation comparisons remain unchanged.
- **216 text cases:** 192 current TV cases pass for content and whole-page overflow, plus 24 frozen controls. The one global failure is the frozen old WebKit header, not the current candidate. No experimental application CSS injection; only root text scaling (`text-zoom-results.json`). This is not physical pinch/browser zoom acceptance.
- **12 motion/semantics cases:** both engines, mobile/tablet/desktop, reduced and ordinary preference. Reduce matches the browser media query and disables TV transitions/animations/smooth scrolling; labels, one H1, named Series sections, focus rings and current overflow checks pass. Chromium section Tab order passes; WebKit full-link Tab is BLOCKED under native policy.
- Native TV disclosure opens/closes by Enter; section links are Discover / Calendar / All Series; close-on-navigation and focus styling pass. Header and DOM-derived accessibility-tree snapshots retained. The new harness initially expected “Discover”; source actually names the H1 “Discover TV series”. Corrected that test expectation only; no product heading changed.
- **48 actual loopback TV route/viewport cases** and **116 protected route/flag records** pass within fixtures. The final poster-failure case uses a separate fresh browser context, records actual aborted requests and observes the accessible fallback.

## Honest limitations and retained failure

Default installed WebKit skips native links in sequential Tab traversal even on a minimal native two-link/button page. This remains BLOCKED pending actual Safari/system full-keyboard policy qualification; programmatic focus+Enter is not full keyboard acceptance. No browser/system preference or tabindex override was used to force success.

**NOT TESTED:** real VoiceOver/NVDA or equivalent qualified manual review, spoken native-disclosure state, physical Safari/mobile devices, comprehensive contrast/axe/WCAG acceptance, and browser/pinch zoom. Screenshots were visually inspected (including current WebKit 320px/200% brand/menu); this is visual QA, not a human screen-reader session. Existing source contrast/focus tokens do not establish exhaustive contrast compliance.

An initial real-loopback WebKit poster-fault case timed out in a shared browser context. Its DOM/request evidence is retained in initial-browser-fault/. The exact shared-context differential was not proven to be caching or an application defect. The isolated-context rerun verifies real request failures plus fallback in both engines (`image-fault-qualified-*.json`); it does not retrospectively establish the first timeout's cause. Treat shared-context fault repeatability as an unresolved QA limitation, not an application fix or a suppressed failure.

## Required manual acceptance

Use qualified reviewers on target Safari/iOS and desktop AT with the actual intended keyboard setting. Check every header/TV-section/form/season/episode control, forward/reverse focus order, disclosure state, skip/main/landmark access, announcements of loading/error/status, retained focus on pagination/retry, 200% zoom/reflow, reduced-motion and contrast in real content. Record device/browser/AT versions, date, reviewer, exact outcomes and remediation. Do not certify this gate from automated snapshots. No owner/manual evidence was supplied during this phase; public release remains blocked.
