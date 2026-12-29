# Review checklist

Load from [Multi-Perspective Review](../SKILL.md#step-4-multi-perspective-review) for the guideline, bug, and over-engineering questions and the confidence scale.

## Guideline compliance

If AGENTS.md or project-specific guidelines exist:
- Verify changes follow documented conventions
- Check naming patterns, file organization, import style
- Verify test requirements are met
- Only flag violations when the guideline **explicitly** addresses the issue

If no committed instructions apply, skip guideline compliance and note it.

## Bug detection

Attribute a regression only when the PR introduced it. Separately report an incomplete repair
of a requirement the PR promises to satisfy, even if the underlying defect predates it. Keep
unrelated pre-existing issues outside the PR verdict. Before reporting a suspected defect,
inspect unchanged callers, types, and neighboring code to check whether the triggering state
can occur in the affected workflow or supported environment; discard unreachable or contrived
scenarios. Flag missing error handling only when the failure has a real cost where the code
runs: a crash, a caller acting on a wrong result, or partial work a rerun will not repair.
Check multi-step state updates for partial or torn writes when an intermediate step fails.

For conflict markers in committed content, verify whether they are intentional text or an introduced defect; unresolved code conflicts block approval.

Check each suggested fix against the original problem so it does not reintroduce it, and apply
rules that fit the changed layer: backend, frontend, CI, and scripts have different constraints.

For a planner or evaluator that mirrors production, trace the same boundary inputs through both
owners. Compare acceptance and size limits with the payload actually emitted; a conservative
estimate or a matching happy path alone does not prove equivalence.

Treat scanner output as a candidate. Inspect the pinned dependency source and any local
patches whenever a diff relies on non-obvious library behavior, not only during scanner
triage; trace the user-visible impact in source by default, and treat live reproduction as
separately authorized evidence outside this read-only review. Verify that the proposed repair
improves that behavior rather than merely changing the warning.

Check that new or updated tests actually exercise the changed production paths rather than
stubbing out the modified logic or asserting only internal wiring.

## Over-engineering and architecture fit

- Check layer placement: flag feature-specific logic pushed into core or shared modules, or
  unneeded additions to public interfaces.
- Prefer structural simplification over workarounds: note when using the existing design
  would let whole branches, wrapper helpers, flags, or extra state be removed.
- Flag conditional decisions scattered across shared modules when a single owning module or
  state model should hold that behavior instead.
- Call out speculative guards, single-caller wrappers that lack a closed-door enforcement
  check, unused configuration knobs, and synthetic tests that pad coverage without checking
  real behavior. Base findings on real maintenance cost, never on arbitrary file line counts.

## Confidence scale

| Score | Meaning |
|-------|---------|
| 0-25 | Probably a false positive |
| 26-50 | Plausible, but important evidence is missing |
| 51-75 | Likely real, with some unresolved assumptions |
| 76-90 | Confident this is a real issue |
| 91-100 | Certain this is a real issue |

These bands describe confidence in the evidence. Assign impact and severity separately;
a low-confidence candidate can describe a serious failure.
