---
name: loop-engineering
description: >-
  Run a bounded improve-review-verify loop for code, benchmark, or prompt/tool harness
  optimization with fixed metrics and stop rules. Not for advisor-led swarm waves
  (improvement-waves), target-image loops (match-visual-target), architecture/stats
  (converge-architecture, compare-experiments), or baselines/evals (codebase-metrics,
  agent-evals).
compatibility: Uses the repository's existing measurement and check tools. Independent reviewers are optional unless the repository requires them. Without execution access, return the loop contract and mark iterations and measured acceptance unrun. Installs no scheduler, framework or service.
---

# Loop engineering

Make each iteration earn the next. Reuse the repository's task record, checks and review
workflow; an improvement loop does not need another scheduler or agent framework. For
advisor-led multi-wave swarms covering cleanup, simplification, optimization, and enhancements
until consecutive clean waves, route to explicit `improvement-waves`; for a frozen
eight-dimension quality baseline or scored workshop, route to `codebase-metrics`; for
building binary rubrics, isolated blind trials, calibrated cross-model judges, or capability x
regression feature maps, route to `agent-evals`; for visual refinement loops converging toward
a locked target image or render with blind judges, route to `match-visual-target`; for auditing
and behavior-testing a catalog or local skill, direct the user to `harden-skill`.

## Freeze the contract

Read the repository's instructions, current evidence and authorized action boundary.
Name the result, baseline revision and dirty diff, observable acceptance conditions,
preservation checks, iteration or time budget, and stop conditions before editing. If the
requested objective lacks any observable acceptance condition or measurable baseline, stop
and obtain user agreement on one before starting iterations. Honor stronger repository
bounds. A single correction with a decisive check needs only one pass.

Separate deterministic checks from judgment. A rubric needs observable evidence for each
dimension and a fixed threshold. Unknown or unrun evidence stays unknown; an average or
a self-assigned score cannot substitute for a required dimension. Keep an independent
acceptance case when tuning against examples, and do not rewrite it to make a result pass.

For timed or stochastic outcomes, run the existing instrument on unchanged content to
estimate variation. Before trying a change, fix the sampling plan and a useful improvement
threshold. Compare baseline and candidate with matched workloads, cache state and execution
conditions; interleave runs when drift could bias the result. Preserve individual samples,
failed attempts and missing observations. A difference within the observed uncertainty is
inconclusive. When selecting among several candidates or combining accepted changes, reserve
fresh measurements to confirm the final result against the same contract.

When improving prompts, skills, tools or coordination around an agent, use
[contrastive harness trials](references/harness-trials.md) to separate candidate effects,
confirm their composition and bound transfer claims.

Before executing, identify the existing collector and command runner for each check, including
its input/output artifacts, side effects and failure status. Reuse the task record and native
runner; this procedure does not supply an executor. Leave an unavailable collector or runner
explicit rather than add a scheduler or fabricate an observation.

**Ready:** another reader can decide pass, fail or unknown from the contract and artifacts,
and every check has an identified collector or explicit unavailable status.

## Run a whole iteration

1. Observe the current result and record one concrete failure or uncertainty.
2. Choose a change at its responsible owner. State the expected observable difference.
3. Apply the complete change within scope. Preserve a way to recover the prior state.
4. Run the focused check and required preservation gates. A failed prerequisite stops
   dependent work; independent diagnosis can continue.
5. Review the actual artifact against the frozen conditions. Use fresh reviewers when
   required or authorized and useful. Give them original evidence and the current change,
   without the implementer's preferred verdict. Label self-review when that is all available.
6. Record the diff identity (the tree hash of a temporary index copy that holds HEAD, tracked
   changes and non-ignored untracked files, built without touching the user's index), result, check exit statuses, reviewer findings and next decision
   in the existing task record. Feedback becomes evidence only after source or runtime
   verification. Store accepted corrections with their owner and recheck trigger; generated
   answers fed back into the loop or task record remain attributed claims until independently
   verified.

**Ready:** the iteration has an inspectable result and evidence tied to its exact content.

## Stop or continue

Stop when acceptance and required checks pass. Continue only for a verified unmet condition
within the remaining bound. Rerun checks when changed content, dependencies or environment
invalidate them. Repeating an unchanged pass is not progress. Reuse a prior pass only when the
diff identity, the gate command and its configuration, and the scope all match; never match a
dirty tree against a commit record. Mark a file that cannot be read as unmeasured, not as
unchanged.

At the bound, on repeated failure without a new hypothesis, on a material authority change,
or when progress needs a user decision, stop dependent actions and return the exact blocker
and next step. Preserve stronger repository plateau rules. Never silently increase budgets,
loosen criteria, skip failing checks or promote a model's favorable review into a fact.

Deliver baseline versus final evidence, completed iterations, remaining failures/unknowns,
and action state. Claims about this skill's added value require a blind run and a no-skill control.
A successful project run proves only that run.

Read [provenance](references/sources.md) only when checking source scope, licenses, or
intentional departures.
