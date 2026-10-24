---
name: review-react
description: Review React source for correctness, state ownership, accessibility, performance, and maintenance problems with concrete impact. Read-only; use for a named component, feature, or codebase audit, not implementation or a PR verdict.
disable-model-invocation: true
arguments:
  - name: focus
    description: "Specific focus area: duplication, performance, architecture, state, accessibility, or all"
  - name: path
    description: "Specific directory or file to review (default: React source in this repository)"
---

# React review

Report evidenced problems in the requested React surface. Edit nothing. For a PR or
committed diff verdict, use the repository's review workflow; this skill audits source.

## 1. Establish the scope and rules

Read applicable repository instructions and the requested files. Identify the React
version, build environment, client/server boundaries, design authority, and installed
state and UI libraries from current source and package metadata. Follow repository
rules over generic preferences.

Inventory the complete requested scope, excluding generated files and dependencies.
For each feature, trace its callers, hooks, services, shared primitives, and tests.
Use bounded batches when needed. Record reviewed paths and remaining paths; an
unfinished sample is a partial review, not a clean codebase verdict.

## 2. Trace behavior before judging it

For each candidate finding, establish the user action, data or state flow, owning
layer, and failure. Check surrounding code and existing tests before recommending
a change. Keep working-tree facts separate from historical or PR attribution.

Review these boundaries:

| Area | Look for | Required evidence |
|---|---|---|
| Component identity | Nested component definitions, unstable keys, unintended remounts | A reachable path that resets state, focus, or effects |
| State ownership | Competing sources of truth, stale derived state, effect races | Inputs or event order that cause inconsistent behavior; intentional editable drafts remain valid |
| Async work | Stale responses, missing cancellation, misleading pending/error states | A reachable race or state transition and its visible result |
| Accessibility | Names, semantics, keyboard access, focus, contrast, reduced motion | Source evidence or observed browser behavior, labeled accurately |
| Performance | Expensive work, excessive subscriptions, repeated requests | Measurements when available; otherwise a concrete cost mechanism, labeled unmeasured |
| Contracts | Prop, service, and server/client mismatches | Both sides of the boundary and a failing input or state |
| Maintenance | Duplication, tangled ownership, unnecessary layers | A rule that can drift or a change that requires coordinated edits; line count alone is insufficient |

## 3. Respect valid design choices

- Do not impose a state library, server components, barrel policy, prop typing style,
  or arbitrary file-size threshold. Apply these only when the repository requires
  them or the current design causes an evidenced problem.
- Memoization, callbacks, refs, context, manual fetching, and class components may
  be appropriate. Verify their behavior rather than flagging their syntax.
- Deriving a value during render is useful when it has one source of truth. An
  editable draft or intentionally captured snapshot is a different contract.
- Similar components can represent different domain concepts. Recommend shared
  code only when it owns a shared invariant and reduces actual maintenance cost.
- Preserve security checks, error handling, accessibility, and existing tests.
  Simplicity does not justify removing them.

## 4. Report and finish

For each actionable finding, provide:

- location and applicable rule or invariant;
- trigger and concrete impact;
- evidence, including whether it is source-based, measured, or reproduced;
- smallest correction at the owning layer;
- priority and any missing evidence that affects confidence.

Separate defects from non-blocking judgment calls.

Finish with the scope covered, unresolved paths, and checks run, failed, unavailable,
or unrun. Do not run builds, tests, or browser actions that exceed the request's
authority; report validation needs separately. A source audit does not establish
rendering, runtime performance, CI success, or merge readiness.
