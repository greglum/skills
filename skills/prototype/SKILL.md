---
name: prototype
description: >-
  Build throwaway UI variants or single-file logic sandboxes. Explicit-only
  (/prototype or $prototype): explores either 3 to 5 divergent UI variants behind
  a neutral instant picker, or a zero-build HTML state-model sandbox. Not for
  full web app design (web-app-design), requirements Q&A (design-interview), UI
  stress-testing (break-ui), motion builds (animate), or motion audits
  (review-animations).
disable-model-invocation: true
license: MIT
compatibility: >-
  Needs workspace read/write access to create an isolated prototype route or
  standalone HTML file. Branch A (UI divergence) uses the existing dev server and
  browser tooling when available to verify interactions and zero console errors,
  falling back to standalone HTML; without browser tooling, report live runtime
  and console checks as unverified. Branch B (logic sandbox) needs only a browser.
  Optional handoffs: break-ui, review-animations.
---

# Prototype

Run only when the user explicitly invokes `/prototype` or `$prototype`. If selected
implicitly, stop without editing files and ask the user to invoke it.

If invoked with no target or design question, ask what UI piece or logic question to
prototype instead of generating code.

## Pick the branch

- **Branch A: UI divergence** ("What should this look or feel like?"): 3 (up to 5) distinct
  directions for one component or surface behind a neutral instant switcher.
- **Branch B: Logic and state-model sandbox** ("Does this logic, workflow, or state machine
  feel right?"): one zero-build HTML file with free-play controls, guided walkthroughs, and a
  live state inspector.

If the branch is ambiguous, ask one brief question. When the user cannot answer or told you to
proceed, match the surrounding code (UI component or page route: A; backend, reducer, or
state-machine code: B) and state that assumption at the top of the prototype and in your summary.

## Rules shared by both branches

- Keep production code untouched until the user picks a direction or settles the question.
  Never import prototype files into production modules.
- Keep state in memory. Add no databases, test suites, error frameworks, or abstraction layers.
  If the question tests persistence, use clearly labeled scratch state, never live user data.
- Never commit, push, merge, delete existing tests, or alter unrelated files without explicit
  authorization.

## Branch A: UI divergence

### 1. Scope and recon

Handle one component or surface per run. If the prompt spans a whole dashboard or multi-area
flow, narrow to the single highest-leverage piece, name why, and offer the rest as follow-up
`/prototype` runs. Restate the brief in one sentence: what the piece is, where it sits, and
what it must do.

Read the project's framework, styling system, motion library, and tokens, plus what sits behind
and beside the component at real size, so every variant feels native. If no UI project exists,
build a standalone HTML file on a restrained neutral base (neutral grays, one accent, system
font stack).

### 2. Design 3 to 5 variants on named orthogonal axes

Default to **3 variants**; build **up to 5** when requested (`<description> x5`) or when the
design space genuinely covers more dimensions. Never exceed 5.

- Give each variant a descriptive direction name (`Quiet`, `Editorial`, `Dense`, `Tactile`,
  `Guided`), never generic labels (`Option A`, `Variant 1`).
- State each variant's **named orthogonal axis** before writing code (layout hierarchy,
  information density, interaction model, motion character, or visual restraint).
- If two candidates share the same layout, density, and interaction model, replace one. If two
  converge while building, drop the redundant one and note why instead of padding.
- Hold every variant to the same craft bar: real product-shaped copy and plausible numbers (no
  lorem ipsum, no dead buttons), `ease-out` entrances (avoid `ease-in`), sub-300 ms routine
  control motion (larger overlays, sheets, and toasts excepted), clear `transform-origin`,
  `transform`/`opacity` over layout-thrashing properties, and `prefers-reduced-motion` support.

### 3. Build the isolated harness and neutral instant picker

- **Project with a dev server:** an isolated route (`/prototypes/<slug>` or the project's
  routing convention) with one file per variant plus a small harness wrapper.
- **No project or static context:** one self-contained HTML file with inline CSS and JS.

Render **one variant at a time at full size inside realistic surrounding context** (a toast
needs an app screen behind it, a card needs sibling cards, a button needs a form), never
side-by-side thumbnails.

Load [the neutral variant picker](references/picker-and-sandbox.md#neutral-variant-picker) and
build its exact chrome (`1`-`5` and Left/Right keys, `?v=<slug>` URL sync, instant
zero-animation switch). The picker never adopts project styling.

### 4. Verify all variants and stop for choice

Flip through every variant in the running harness, exercise every control, and confirm
**zero console errors** across all variants. Do not judge motion or interactivity from
screenshots alone. Without browser tooling, run available static syntax or build checks and
report live runtime and console checks as unverified.

Present an honest tradeoff table without pre-picking a winner, shaped like the
[sample comparison table](references/picker-and-sandbox.md#sample-comparison-table), then the
prototype URL or file path and the flip keys.

**Stop and wait for the user's choice.** Do not touch production files until selected.

### 5. Handle invocations and promotion

| Invocation | Behavior |
| --- | --- |
| `<description>` | Build 3 divergent variants behind the picker, verify, stop for choice |
| `<description> x5` | Same workflow with up to 5 variants (capped at 5) |
| `riff <variant>` | Keep the harness and generate a fresh set diverging around that direction |
| `keep <variant>` | Integrate winner into production on project tokens, run checks, delete prototype |
| `keep <variant>, leave the picker` | Promote winner into production and keep the prototype surface |

When promoting, confirm project checks pass and nothing in production imports from the
prototype. For later edge-case stress-testing point to `break-ui`; for a strict motion audit,
`review-animations`.

## Branch B: Logic and state-model sandbox

1. **Pin down the question.** Name the specific rule or state transitions that are hard to judge
   on paper (for example, retry lockouts, out-of-order async events, undo/rollback, or
   permission rules).
2. **Build one file.** Load
   [the logic sandbox skeleton](references/picker-and-sandbox.md#logic-sandbox-skeleton) and
   create a single self-contained `.html` file (inline CSS and JS, zero external network calls)
   that a non-developer can open directly. Include:
   - **free-play controls** for valid actions, edge inputs, invalid moves, and `Reset`;
   - **tabbed guided walkthroughs** of key scenarios (`Step`, `Run tab`, `Reset`) with a
     plain-English explanation per step;
   - a **live full-state inspection panel** that prints derived invariants, full JSON state, and
     a transition log after every action.
3. **Verify and hand off.** Run every walkthrough tab, free-play action, and reset in a browser,
   confirming zero console errors and accurate state updates (or report browser checks
   unverified). Return the file path, the question tested, and the scenario tabs.
4. **Capture the decision and clear `main`.** Once the user settles the question, fold the
   validated rules and invariants into production code and record the question and verdict in the
   implementation issue or commit note. Then delete the `.html` sandbox, or commit it only to an
   authorized throwaway branch with a pointer from the implementation issue.

## Provenance

Adapted in part from the `prototype` skill in [emilkowalski/skills](https://github.com/emilkowalski/skills)
(commit `64eb3deb9a5f`, MIT License, Copyright (c) 2026 Emil Kowalski, observed 2026-11-27).
