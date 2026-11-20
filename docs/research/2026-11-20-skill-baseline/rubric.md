# Skill scorecard rubric (frozen 2026-11-20)

This rubric scores one skill bundle on 16 metrics, each from 1 to 10. It was frozen
before any skill was scored. Change it only between scoring rounds, and rescore every
skill when it changes, so before and after numbers stay comparable.

## Sources

- Anthropic, [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices):
  concise bodies, third-person "what and when" descriptions, degrees of freedom, progressive
  disclosure, evaluation-first development. Read 2026-11-20.
- agentskills.io, [Best practices](https://agentskills.io/skill-creation/best-practices),
  [Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions),
  [Evaluating skills](https://agentskills.io/skill-creation/evaluating-skills) and the
  [specification](https://agentskills.io/specification): add what the agent lacks, aim for
  moderate detail, match specificity to fragility, tell the agent when to load each file,
  test triggering with should and should-not queries, grade with assertions. Read 2026-11-20.
- OpenAI, [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills):
  outcome, process, style and efficiency goals. Read 2026-11-20.
- Anthropic, [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
  and [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents):
  the smallest high-signal set of tokens; add complexity only when it improves outcomes.
- "Evaluating Skills, Not Just Agents" ([arXiv 2608.20614](https://arxiv.org/html/2608.20614)):
  static judge criteria for description clarity, instruction clarity, scope definition,
  trigger simulation and workflow completeness.
- SkillForgeBench ([arXiv 2610.14918](https://arxiv.org/html/2610.14918)) and SkillTester
  (survey, [EMNLP 2026 Findings](https://aclanthology.org/2026.findings-emnlp.1427.pdf)):
  completion rubrics, process rubrics and permission-boundary probes.
- This repository: [`harden-skill` rubric](../../../skills/harden-skill/references/rubric.md)
  and [authoring guide](../../maintainers/authoring.md). Where they are stricter than the
  outside sources, they win.

## Evidence rules

- Every score cites evidence: a file and line, a checker result, or a named absence
  ("no fixture exists under `scripts/`").
- This is a static audit. No metric here is a measured trigger rate or a measured pass rate.
  Metrics 1, 2 and 15 judge readiness from the text and the bundle; a high score means "ready
  to pass a behavioral eval", not "passed one".
- A blocker (unsafe action, contradiction, broken link, failing checker) caps the affected
  metric at 3, whatever else is good.
- Read the whole bundle: `SKILL.md`, every reference, script, test, asset and
  `agents/openai.yaml`.

## How to score

Score by deduction. Start each metric at 10 and subtract for each defect you can cite:

- minor, optional improvement: 0.5;
- material gap (changes what the agent does or what the user gets on a realistic task): 1.5 to 2;
- major gap: 3 to 4;
- blocker: cap the metric at 3.

Do not deduct twice for one defect: charge it to the metric it most affects. Do not deduct for
anything you cannot cite. Use half points only. Check the result against these anchors:

| Score | Meaning |
| --- | --- |
| 10 | Exemplary. A strict reviewer finds nothing to change. |
| 9 to 9.5 | Strong. One minor, optional improvement. |
| 7 to 8.5 | Good. One material gap or several minor ones. |
| 5 to 6.5 | Usable. Several material gaps; reliability is reduced. |
| 3 to 4.5 | Weak. A major gap, or a blocker present. |
| 1 to 2.5 | Missing or harmful. |

"Material" means it would change what the agent does or what the user gets on a realistic task.

## Metrics

### A. Discovery

1. **Trigger precision.** The `description` says what the skill does and when to use it, in
   user-intent words, front-loaded, within the catalog budget (360 characters automatic, 600
   explicit-only). It names the distinct use cases. 10: a cold reader can tell from the
   description alone which requests should and should not load it. Low: vague verbs,
   implementation detail, or triggers hidden in the body.
2. **Boundary and sibling clarity.** The description and body name what the skill is not for and
   route to the closest confusable sibling. No unresolved overlap with another catalog skill.
   Score against the confusable pairs in `evidence/overlap.json`, produced by one pass over all
   66 descriptions. Check each pair yourself before deducting. For each realistic pair, deduct
   1.5 when neither description resolves it, 1 when only the body does, 0.5 when only one
   description does, and nothing when both do. An explicit-only skill's pair with an automatic
   skill costs half, since the user picks it by name. Low: two skills would both fire on a
   common request with no tie-breaker.

### B. Value and simplicity

3. **Unique value.** The skill adds knowledge, a repeatable process, or deterministic tooling a
   capable agent lacks. Low: it restates generic competence ("be thorough", "write tests").
4. **Simplicity, not over-engineered.** The design uses the fewest moving parts that do the job:
   steps, modes, scripts, references, companions and rules. Every part earns its place. Low:
   speculative modes, layers or scripts that a simpler design would not need. Also low when
   the skill is too thin to do its stated job.
5. **Token economy.** Each sentence changes a decision, action or check. No no-op lines, repeated
   rules, generic education, war stories or stale examples. `SKILL.md` stays under the 5,000
   token and 500 line guidance. Judge density, not raw length.
6. **Progressive disclosure.** `SKILL.md` carries the execution path. Long rubrics, variants and
   schemas live in references that are linked one level deep and named at the step that needs
   them, with a load condition. Low: everything inline, or a body that is only pointers.

### C. Execution

7. **Procedural clarity.** Inputs, ordered steps, decision points and the output shape are
   explicit. An agent reading it cold could run it without hidden author knowledge.
8. **Calibrated freedom.** Specificity matches fragility: strict steps and scripts where an error
   is costly or the output must be exact; heuristics and reasons where judgment fits. Low:
   rigid scripts for judgment work, or vague prose for fragile operations.
9. **Completion and verification.** The skill names its single final artifact and a checkable
   finish. Each critical phase ends in an observable condition. The report must separate
   verified, failed and unverified items. Low: "review" or "validate" with no evidence named.
10. **Failure handling and fallbacks.** The skill covers missing tools, missing companions,
    unavailable data or permissions, script failure and partial results, and says what to report
    in each case. Low: happy path only.

### D. Safety and integrity

11. **Safety and authority boundaries.** Side effects are named. Destructive, outward-facing or
    costly actions require the user's authority, and read-only modes stay read-only. The skill
    never grants itself permission. Low: unscoped writes, pushes, deletions or provider calls.
12. **Resource integrity.** Every linked file resolves. Scripts are deterministic, state their
    dependencies, and have tests that include a planted defect. Assets are necessary. A bundle
    with no scripts scores on its links and assets; it is not penalized for having none when none
    are needed.
13. **Portability.** Works installed alone. Follows Agent Skills conventions, isolates Claude- or
    Codex-only features, states requirements and fallbacks in `compatibility`, and imposes no
    project's stack, paths or a named worker type. Explicit-only skills carry both suppression
    flags.

### E. Maintenance

14. **Currency and consistency.** Version-specific facts sit in dated references with a recheck
    trigger. The skill agrees with `docs/catalog.md`, `packs.json`, companion skills and repo
    docs. Each rule has one owner; no drifted copies.
15. **Evaluation readiness.** The bundle carries evidence that its behavior can be and has been
    checked: eval cases, fixtures, planted-defect tests, a recorded comparison, or named
    assertions a judge could grade. Low: no way to tell a regression from an improvement.
16. **Writing clarity.** Plain, direct English with short sentences and concrete verbs. Follows
    the house style: no em dashes, no inflated or sales language, no formulaic AI phrasing.

## Facts computed once

`evidence/facts.json` holds facts a script established for every skill: description length
and budget, invocation flags in both harnesses, packs, companions, catalog row, scripts, tests,
broken relative links, em dashes and inspector findings. `scripts/check.py` passed on all 66
skills. Scorers take these as given and do not recompute them. Inspector `harness-extension`
warnings are not defects; the catalog requires those fields. A missing Codex
`policy.allow_implicit_invocation` on an automatic skill is a 0.5 portability deduction at most,
since the default is implicit.

## Output per skill

One JSON object per skill. Each metric has a score, the deductions behind it, and, when the
score is below 10, the specific change that would remove each deduction:

```json
{
  "skill": "name",
  "metrics": {
    "trigger_precision": {
      "score": 8,
      "deductions": [{"points": 2, "evidence": "SKILL.md:3", "defect": "no 'not for' clause"}],
      "fix": "add 'Not for X; use Y' to the description"
    }
  },
  "blockers": ["only real blockers, with file:line"],
  "not_checked": ["anything the scorer could not confirm and where it looked"]
}
```

Metric keys, in order: `trigger_precision`, `boundary_clarity`, `unique_value`, `simplicity`,
`token_economy`, `progressive_disclosure`, `procedural_clarity`, `calibrated_freedom`,
`completion_verification`, `failure_handling`, `safety_authority`, `resource_integrity`,
`portability`, `currency_consistency`, `evaluation_readiness`, `writing_clarity`.

## Known issues

Found by an independent review on 2026-11-20, after the baseline ran. They do not change the
recorded scores; fix them before the next scoring round.

- The rubric was frozen after the pilot, not before any scoring: the boundary anchor was
  tightened between the pilot and the full run.
- "Half points only" conflicts with halving a pair's cost (half of 0.5 or 1.5). No 0.25 or 0.75
  deduction appears, so scorers rounded in an unstated way. Add a rule, such as rounding up to the
  next half point.
- Evidence rules accept a named absence, but the scorer prompt asks for a `path:line` on every
  deduction. Allow named absences in the prompt.
- The deduction steps name 0.5, 1.5 to 2 and 3 to 4. Scorers also used 1 point (165 times) and
  2.5 points (6 times). Define those steps or restrict scorers to the listed values.
- The text says 66 skills; the catalog has 69 since `b59c6a0`.
