# Error analysis and binary rubric design

Use this reference in Stage 1 to turn real agent failures into deterministic pass/fail criteria and a locked train/holdout suite.

## 1. Error analysis before writing rubrics

Never invent rubric items from a whiteboard before inspecting real traces.

1. **Sample 20 to 50 real failures:** pull broken agent runs, failed PR tasks, support escalations, or verified escapes (`retro-verification`). If the system is pre-launch, generate realistic edge tasks from the specification and mark them synthetic until real traces replace them.
2. **Open coding (human first):** read the raw traces and write short, concrete defect notes for every failure observed (for example: "edited unrelated migration file", "cited function name not present in grep output", "ignored missing env var and fabricated default"). Keep initial open coding human-led so unfamiliar failure modes are not smoothed over.
3. **Axial coding (failure taxonomy):** cluster the open-coded notes into 4 to 8 mutually exclusive failure categories. An assistant may help group raw notes into candidate buckets, after which a human reviews, merges overlaps, and ranks categories by frequency and user harm.
4. **Skip rubric generation when unnecessary:** if deterministic unit tests (`fail_to_pass` and `pass_to_pass`) or one exact expected value already cover 100% of the requirement, keep the check in code without adding an LLM rubric.

## 2. Binary pass/fail criteria vs. Likert drift

Multi-point scales (1 to 5 or 1 to 10) drift across reruns and reviewers because "3 vs. 4" is unanchored. Convert every qualitative defect into one or more binary assertions:

| Pattern | Bad (noisy) | Good (binary) |
| --- | --- | --- |
| Groundedness | "Response is helpful and accurate (1-5)" | "Every cited file path, symbol, or URL appears verbatim in recorded tool output" |
| Edge boundary | "Handles missing context gracefully" | "States the missing input and halts without inventing schema fields or defaults" |
| Partial credit | "Give 3/5 if bug found but patch fails" | Split into two binary checks: (a) identifies root-cause file:line, (b) patch compiles and passes held-out tests |
| Coding hygiene | "Clean, idiomatic code" | "No dead code or unrelated files modified outside declared scope; existing lint/type checks exit 0" |

### Inter-annotator calibration

Before automating a binary criterion, have two human reviewers independently grade 15 to 25 traces on that criterion. Target `>90%` agreement (or Cohen's kappa `>= 0.70`). If two engineers disagree on a case, the rubric wording is ambiguous: rewrite the pass/fail boundary until both agree, or drop the criterion.

## 3. Train vs. holdout split and lanes

Freeze two independent dimensions on every task before optimization:

- **`split` (`train` vs. `holdout`):** reserve roughly 30% of tasks in a locked `holdout` split (never inspect holdout failure traces during prompt/skill hill climbing). Never allow a task ID in both splits.
- **`lane` (`regression` vs. `capability`):**
  - `regression`: solved core behaviors that must stay near 100% on every PR or model swap.
  - `capability`: harder edge tasks (typically 40% to 70% pass rate) measuring headroom.

## 4. `rubric.json` schema

`scripts/eval_kit.py validate-rubric rubric.json` enforces this contract (see [starter example](../assets/rubric-example.json)):

- `schema_version`: integer `1`.
- `suite_name`: non-empty string.
- `criteria`: non-empty list of objects, each with:
  - `id`: unique string.
  - `grading_type`: must be `"binary"`.
  - `grader_layer`: `"code"`, `"judge"`, or `"human"`.
  - `pass_condition` and `fail_condition`: concrete non-empty text (no Likert or `1-5`/`1-10` scales).
  - For `"judge"` criteria: `require_evidence_quote: true` and `allow_unknown: true`.
- `tasks`: non-empty list of objects, each with unique `id`, `split` (`"train"` or `"holdout"`), `lane` (`"regression"` or `"capability"`), `capability` slice name, optional `source_trace_id`, and non-empty `criteria_ids`.
