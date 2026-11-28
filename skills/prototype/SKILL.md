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

Invocation guard: run this workflow only when explicitly invoked via `/prototype` or
`$prototype`. If selected implicitly without an explicit user invocation, stop without
editing files and ask the user to invoke `/prototype` or `$prototype`.

If invoked with no target or design question, ask what UI piece or logic question to
prototype instead of generating code.

A prototype is throwaway code built to answer a design question before investing in
production architecture. Pick the branch that matches the question.

## Pick the prototype shape

Choose one of two branches from the prompt and surrounding code:

- **Branch A: UI divergence** ("What should this look or feel like?"): explore 3 (up to 5)
  genuinely distinct UI directions for one focused component or surface behind a neutral
  instant switcher.
- **Branch B: Logic and state-model sandbox** ("Does this logic, workflow, or state machine
  feel right?"): build a single shareable zero-build HTML file with free-play controls,
  tabbed guided walkthroughs, and a live state inspector.

If the prompt is genuinely ambiguous between Branch A and Branch B:

- When the user is reachable in conversation, ask one brief question to confirm the branch
  before writing code.
- When the user cannot answer or asked you to proceed directly, default to the branch that
  matches surrounding code (a UI component or page route defaults to Branch A; backend logic,
  reducer, or state-machine code defaults to Branch B) and state that assumption at the top
  of the prototype and in your summary.

## Rules shared by both branches

1. **Isolate exploration from production.** Keep production code untouched until the user
   picks a direction or settles the logic question. Never import prototype files into
   production modules.
2. **Keep state in memory and skip premature polish.** Avoid databases, test suites, error
   frameworks, or abstraction layers beyond what makes the prototype run cleanly. If the
   question explicitly tests persistence, use clearly labeled scratch state rather than live
   user data.
3. **Expose differences immediately.** Branch A swaps full-size variants with zero transition
   delay; Branch B renders the complete relevant state after every action.
4. **Follow repository rules.** Never commit, push, merge, delete existing tests, or alter
   unrelated files without explicit authorization.

## Branch A: UI divergence

### 1. Scope to one focused component or surface

Handle one component or surface per run (for example, a pricing card, toast notification,
command palette, or hold-to-delete button). If the prompt spans a whole dashboard or multi-area
flow, narrow to the single highest-leverage piece, name why, and offer the remaining surfaces
as follow-up `/prototype` runs. Restate the brief in one sentence: what the piece is, where
it sits, and what it must do.

### 2. Recon project stack and tokens

Inspect the workspace before designing variants:

- **Stack:** framework, styling system (CSS variables, Tailwind, CSS modules, plain CSS),
  and motion library if present.
- **Tokens:** colors, typography, spacing, radii, borders, shadows, and timing curves so every
  variant feels native to the product.
- **Personality and context:** crisp utility tool versus expressive consumer surface, plus
  what sits behind and beside the component at real size.

If no UI project exists yet, build a standalone HTML file using a restrained neutral base
(neutral grays, one clear accent, system font stack).

### 3. Design 3 to 5 variants on named orthogonal axes

Default to **3 variants**; build **up to 5** when requested (`<description> x5`) or when the
design space genuinely covers more dimensions. Never exceed 5.

- Give each variant a descriptive direction name (`Quiet`, `Editorial`, `Dense`, `Tactile`,
  `Guided`), never generic labels (`Option A`, `Variant 1`).
- State each variant's **named orthogonal axis** before writing code (such as layout hierarchy,
  information density, interaction model, motion character, or visual restraint).
- Reject shallow color tints or copy tweaks: if two candidates share the same layout, density,
  and interaction model, replace one with a meaningfully different approach. If two variants
  converge while building, drop the redundant one and note why instead of padding.
- Hold every variant to a consistent craft bar: real product-shaped copy, plausible names and
  numbers (no lorem ipsum, no dead buttons), `ease-out` entrances (avoid `ease-in`), sub-300 ms
  routine control motion (larger overlays, sheets, and toasts excepted), clear
  `transform-origin`, `transform`/`opacity` over layout-thrashing properties, and
  `prefers-reduced-motion` support.

### 4. Build the isolated harness and neutral instant picker

Choose the harness form from the workspace:

- **Project with a dev server:** create an isolated route (`/prototypes/<slug>` or the
  project's routing convention) with one file per variant plus a small harness wrapper.
- **No project or static context:** create one self-contained HTML file with inline CSS and JS.

Render **one variant at a time at full size inside realistic surrounding context** (a toast
needs an app screen behind it, a card needs sibling cards, a button needs a form). Never render
side-by-side thumbnails that distort spacing and scale.

Load [the neutral variant picker](references/picker-and-sandbox.md#neutral-variant-picker) and
build its exact neutral chrome pill bar (`1`-`5` and Left/Right keyboard navigation,
`?v=<slug>` URL query sync, instant zero-animation switch). The picker chrome never adopts
project styling or competes with the variants.

### 5. Verify all variants and stop for choice

Flip through every variant in the running harness, exercise every control, and confirm
**zero console errors** across all variants. Capture screenshots if browser tooling is
available; do not judge motion or interactivity from screenshots alone. If browser tooling is
unavailable, run available static syntax or build checks and report live runtime and console
checks as unverified.

Present an honest tradeoff table without pre-picking a winner, followed by the prototype
location (URL or file path) and flip keys (`1`-`5`, Left/Right arrows, `?v=<slug>`):

| Variant | Axis | Best when | Cost |
| --- | --- | --- | --- |
| Quiet | Minimal motion, borders over shadows | Daily high-frequency utility screen | Least visually distinctive |
| Editorial | Generous whitespace, expressive type | Moment benefits from visual weight | Uses more vertical space |
| Dense | Compact single-row controls | Power users scanning many items | Tighter touch targets |

**Stop and wait for the user's choice.** Do not touch production files until selected.

### 6. Handle invocations and promotion

| Invocation | Behavior |
| --- | --- |
| `<description>` | Scope, recon, build 3 divergent variants behind picker, verify, stop for choice |
| `<description> x5` | Same workflow with up to 5 variants (capped at 5) |
| `riff <variant>` | Keep the harness and generate a fresh set diverging around that direction |
| `keep <variant>` | Integrate winner into production on project tokens, run checks, delete prototype |
| `keep <variant>, leave the picker` | Promote winner into production and keep the prototype surface |

When promoting, integrate cleanly into the production destination using repository conventions
and tokens, confirm project checks pass, verify nothing in production imports from the
prototype, and delete the prototype surface unless `leave the picker` was requested.

If the user later wants edge-case stress-testing on the promoted UI, point to `break-ui`. If
they later want a strict motion audit, point to `review-animations`.

## Branch B: Logic and state-model sandbox

### 1. Pin down the behavioral question

Name the specific question, rule, or state transitions that are hard to judge on paper (for
example, retry lockouts, out-of-order async events, undo/rollback, or permission rules).

### 2. Build one zero-build shareable HTML file

Load [the logic sandbox skeleton](references/picker-and-sandbox.md#logic-sandbox-skeleton) and
create a single self-contained `.html` file (inline CSS and JS, zero external network calls,
ready to open directly in any browser by developers or non-developers).

- Keep all state in memory with no test suite, backend, or unnecessary abstractions.
- Include **free-play controls** (buttons and inputs for valid actions, edge inputs, invalid
  moves, and `Reset`).
- Include **tabbed guided walkthroughs** covering key scenarios (`Step`, `Run tab`, `Reset`)
  with plain-English explanations per step.
- Include a **live full-state inspection panel** that prints derived invariants, full JSON
  state, and a transition log after every action.

### 3. Verify and hand off

Run through every walkthrough tab, free-play action, and reset in a browser, confirming zero
console errors and accurate state updates (or report browser checks unverified if unavailable).
Return the file path, the question tested, and the scenario tabs so the user can drive it.

### 4. Capture the validated decision and clear `main`

Once the user settles the design question:

- Fold the validated state rules and invariants into real production code (and record the
  question settled and verdict in the implementation issue or commit note).
- Remove or archive the throwaway `.html` sandbox off `main`: delete it once captured, or
  commit it only to an authorized throwaway branch with a pointer from the implementation issue.

## Provenance

Adapted from `emilkowalski/skills` (`https://github.com/emilkowalski/skills`, `prototype`,
commit `64eb3deb9a5f`, MIT License, observed 2026-11-27) and `mattpocock/skills`
(`https://github.com/mattpocock/skills`, `prototype`, commit `bbadaa631c37`, MIT License,
observed 2026-11-27). Original synthesis merging divergent UI variants behind a neutral
instant switcher with standalone zero-build state-model sandboxes under explicit-only
controls, omitting upstream persona preambles and unbundled skill references. Recheck when
either upstream `prototype` skill updates.
