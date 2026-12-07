---
name: client-parity
description: "Audit and align dual client surfaces (mobile vs web, desktop vs web, CLI vs GUI) on search ranking, feature gates, shortcuts, async races, and refresh state. Audits edit nothing. Not for iOS-only simulator UI checks (ios-ui-check), single-surface CSS fit (fit-surface), or design systems (web-app-design)."
compatibility: Needs repository access to both client surfaces and their test or type-check commands. Rendered web layout checks optionally use fit-surface when installed; without it or when a surface runner is missing, report that check as unavailable or not run.
---

# Client parity

Keep companion client surfaces consistent on shared product contracts while respecting each
platform's native controls and ergonomics. Respect the requested mode: **Audit** requests inspect
both surfaces and report parity gaps without modifying files; **Align/fix** requests edit only
authorized client or shared-contract files and never commit or push without explicit authority.

## 1. Bind the surfaces and contract

Identify the authoritative reference surface, the lagging or companion surface, shared packages or
API schemas, and the target commit or dirty working tree. Separate intentional platform differences
(touch targets, native pickers, safe areas) from unintentional parity bugs (missing filters,
divergent search ranking, un-gated toggles, stale local state).

## 2. Check the six parity axes

Inspect both surfaces side by side across these high-drift areas:

1. **Search, filtering, and ranking:** Query tokenization, multi-token matching, case/prefix
   scoring, invocable/eligibility filters, and empty-state behavior. Prefer sharing a single pure
   scorer or test fixture instead of maintaining two copies.
2. **Feature gates and capability flags:** Settings switches, provider capability flags, and secret
   or tool-source filters so unavailable options stay hidden or disabled consistently.
3. **Async races and interrupted actions:** Cancellation of in-flight commands, stale pull/reply
   responses overwriting newer state, epoch/generation guards on active selections, and frozen vs
   live timers on stop or failure.
4. **Refresh and navigation state:** Viewed marks, active issue/tab selections, scroll or filter
   state, and recovery cards after background refreshes or split-view switches.
5. **Input shortcuts and accessibility:** Keyboard focus shortcuts (such as search focus keys),
   uncontrolled input refs, accessible copy/action labels, and modal dismissal cleanup (stripping
   queued attachments or draft refs on exit).
6. **Worktree and environment scoping:** Explicitly passing active checkout or thread working
   directory paths rather than assuming a shared root default.

## 3. Align and verify

1. Extract pure shared logic (ranking, filtering, validation, formatting) into the common layer
   when two real callers need it; avoid speculative shared UI wrappers across incompatible frameworks.
2. When platform toolkits differ, mirror the shared contract through matching behavioral test cases
   rather than copy-pasting undocumented conditionals.
3. Run tests and type checks on both client surfaces. When web layout, responsive viewport fit,
   or focus changed, check whether companion `fit-surface` is installed and hand layout fit checks
   to it; if absent, name `fit-surface` and record that step as not run. Report unavailable
   surface checks separately.

## Completion

In **Align/fix** mode, finish only when every drifted behavior on the scoped checklist is fixed or
explicitly documented as an intentional platform difference with shared contract tests passing on
both surfaces. In **Audit** mode, write no files and report all gaps directly. Always list each
scoped axis (`PASS`, `FAIL`, `UNAVAILABLE`, or `NOT RUN`), documented intentional differences,
modified files (none in audit mode), and exact test/typecheck commands with exit codes for both
surfaces plus `fit-surface` status (`NOT RUN` or `UNAVAILABLE` if skipped or absent). Never claim
parity when a surface runner was unavailable.
