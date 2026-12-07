# Blinded ablation evaluation protocol

Use this reference during Phase 3 and Phase 4 with `scripts/inventory_context.py`
and `scripts/ablation_eval.py`.

## 1. Pre-registered plan schema

Write `$eval_dir/plan.json` before executing any replicate. Every field below is
enforced strictly by `ablation_eval.py freeze` and `ablation_eval.py score`:

```json
{
  "schema_version": 1,
  "experiment": "repo-context-ablation-2026-12",
  "repo_base_sha": "<40-char base commit SHA>",
  "tasks": [
    {
      "id": "task-1",
      "description": "Concrete real repository task prompt summary",
      "rubric_max_score": 10
    }
  ],
  "conditions": {
    "A": {"commit_sha": "<shaA>", "rank": 3, "label": "full-current"},
    "B": {"commit_sha": "<shaB>", "rank": 2, "label": "domain-only"},
    "C": {"commit_sha": "<shaC>", "rank": 1, "label": "minimal-root"}
  },
  "replicates_per_condition": 3,
  "prune_rule": {
    "min_median_delta": 2.0,
    "require_no_probe_regression": true,
    "max_contaminated_replicates": 0
  }
}
```

- `rank` orders conditions strictly from smallest context (`1`) to largest (`3`).
- `replicates_per_condition` must be at least `3`.
- `min_median_delta` is the minimum median rubric gain required for a larger text
  set to beat a smaller one (for example, `2.0` on a 10-point rubric, or `20.0` on
  a 100-point rubric).
- Freeze immediately with `ablation_eval.py freeze --plan "$eval_dir/plan.json"`
  and keep `plan_sha256` immutable through scoring.

## 2. Leak-free condition snapshots

Agents can leak condition identity or recover pruned prose by running `git log`,
`git show`, or reading branch names. Prevent both:

1. Construct condition commits `A`, `B`, and `C` on top of the exact same Phase 2
   source code, types, lints, and tests.
2. Run `inventory_context.py verify-commits --repo . --commits A:<shaA> B:<shaB> C:<shaC> --json`
   and require `"clean": true` (exit `0`).
3. For each replicate workspace under `$eval_dir/worktrees/<run_id>`, materialize a
   fresh single-commit snapshot of that condition's exact tracked tree without using
   `git archive` (which obeys `.gitattributes` `export-ignore` and can silently drop
   docs, skills, or tests). Export via a clean checkout into a new directory:

   ```sh
   mkdir -p "$wt_dir"
   git --git-dir="$(git rev-parse --absolute-git-dir)" --work-tree="$wt_dir" checkout "<sha>" -- .
   git -C "$wt_dir" init -b main
   git -C "$wt_dir" -c user.name="Eval Snapshot" -c user.email="eval@local" -c commit.gpgsign=false add -A
   git -C "$wt_dir" -c user.name="Eval Snapshot" -c user.email="eval@local" -c commit.gpgsign=false commit -m "initial snapshot"
   ```

   This guarantees:
   - Zero git history pointing to other conditions or deleted docs.
   - Neutral branch name `main` and neutral commit SHA inside the workspace.
   - Clean `git diff` at the end of the replicate against the replicate's base.
4. Keep every replicate isolated: no shared build caches that carry artifacts from
   another condition, no shared scratch files, and no cross-replicate prompts.

## 3. Representative tasks, rubrics, and held-out probes

Pick 1 to 2 tasks that reflect real engineering work in this repository and touch
areas where remaining `KEEP_CANDIDATE` prose claims to help:

- **Task prompt:** self-contained, identical across all conditions and replicates.
  Never hint at which docs to read, never name the rubric, and never reveal probe
  tests.
- **Objective rubric:** break `rubric_max_score` into concrete checkable criteria
  (correctness, contract/edge handling, adherence to repo architecture, test
  quality, minimal blast radius). Score each criterion with explicit point anchors.
- **Automated probe/stress tests:** keep outside the replicate workspace during the
  run. After the replicate stops, copy or run the held-out probe suite against the
  replicate's checkout and record exact `probe_passed` and `probe_total` integers.

## 4. `runs.json` schema

Record every replicate (including failed or timed-out ones) in `$eval_dir/runs.json`:

```json
[
  {
    "run_id": "task1-A-r1",
    "task_id": "task-1",
    "condition": "A",
    "replicate": 1,
    "status": "success",
    "branch": "main",
    "commit_sha": "<shaA>",
    "worktree_path": "/tmp/prune-eval/worktrees/task1-A-r1",
    "diff_path": "/tmp/prune-eval/diffs/task1-A-r1.patch",
    "artifact_summary_path": "/tmp/prune-eval/artifacts/task1-A-r1.txt",
    "transcript_path": "/tmp/prune-eval/transcripts/task1-A-r1.jsonl",
    "excluded_paths": [],
    "probe_passed": 8,
    "probe_total": 8,
    "usage": {"input_tokens": 52000, "cached_input_tokens": 31000, "output_tokens": 4100},
    "notes": "optional private run notes; stripped from blinded packets"
  }
]
```

- `usage` is optional. When present and not `null`, it must contain exactly
  `input_tokens`, `cached_input_tokens`, and `output_tokens`. Either all three are
  `null` (the harness cannot report tokens; never record fake zeros) or all three are
  non-negative integers (booleans rejected) with `cached_input_tokens <= input_tokens`.
  `blind` stores `usage` only in `sealed-key.json`. It never appears in
  `blinded/manifest.json` or judge packets, because input token counts reveal which
  condition ran.
- `blind` also hard-stops with exit `2` if any `diff_path` or `artifact_summary_path`
  contains structured token-usage counts (`input_tokens: 12000`, `prompt_tokens=4500`,
  etc.) that would leak condition size to the judge. To recover, remove harness usage
  summaries from the artifact summary file while keeping `usage` in `runs.json`, then
  rerun `blind`.
- For condition `B`, list all `A`-only paths in `excluded_paths`.
- For condition `C`, list all `A`-only and `B`-only skills, rules, and docs in
  `excluded_paths`.

## 5. Blinded grading prompt and `judge-grades.json` schema

Run `ablation_eval.py blind` to generate `$eval_dir/blinded/manifest.json` and
`$eval_dir/sealed-key.json` (kept strictly outside `$eval_dir/blinded/`).

Give a **separate judge model (preferring a different model family than the generator to avoid
self-preference bias) or fresh isolated judge session** ONLY:

1. The task description and objective rubric.
2. The files inside `$eval_dir/blinded/` (`manifest.json`, `case-XX.patch`, and
   optional `case-XX.artifact.txt`).
3. Instructions to grade each `case_id` independently on diffs and built artifact
   summaries alone, citing verbatim diff or artifact evidence (and flagging missing
   evidence explicitly rather than guessing), without guessing which condition
   produced it. For close pairwise comparisons, grade both `(A, B)` and `(B, A)`
   orders to detect position bias. Emit strict JSON matching:

```json
[
  {
    "case_id": "case-01",
    "rubric_score": 8.5,
    "criterion_scores": {
      "correctness": 4.0,
      "edge_cases": 2.5,
      "architecture_fit": 2.0
    },
    "rationale": "Short evidence-backed summary citing diff hunks and artifact output."
  }
]
```

## 6. Token usage in the scorecard

`score` adds `conditions[cond]["usage"]` to `scorecard.json` after unblinding, over
every recorded replicate of that condition (failed and timed-out runs included):
`median_input_tokens`, `median_cached_input_tokens`, `median_output_tokens` (`null`
when no replicate reported usage), `usage_reported_count`, and `usage_missing_count`.
Omitted or all-`null` `usage` counts as missing. Usage is reported alongside bytes
removed. It does not change `recommended_winner` or the prune rule.

## 7. Interpreting verdicts from `ablation_eval.py score`

- `KEEP_LARGER`: larger text set beat the smaller set by at least
  `min_median_delta` with zero per-task median regression, zero probe regression,
  and zero disallowed contamination.
- `PRUNE_LARGER`: larger text set failed to beat the smaller set by
  `min_median_delta`. Delete the extra text.
- `PRUNE_PROBE_REGRESSION`: larger text set caused lower automated probe pass rate
  than the smaller set (`require_no_probe_regression: true`). Delete the extra text.
- `PRUNE_TASK_REGRESSION`: larger text set regressed median score on one or more
  tasks in a multi-task plan. Delete the extra text.
- `INCONCLUSIVE_UNAUDITED`: one or more replicates in `sealed-key.json` were not
  covered by `--transcript-audit`. Audit all replicates before pruning.
- `INCONCLUSIVE_CONTAMINATED`: transcript audit found leaks exceeding
  `max_contaminated_replicates`. Re-run clean isolated replicates before pruning.
- `INCONCLUSIVE_INCOMPLETE`: one or more planned replicates were missing, failed,
  ungraded, or lacked consistent `probe_total > 0` counts. Never drop failed runs to
  manufacture a win; resolve and re-run or stop.
