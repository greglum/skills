# Capability x regression feature maps and eval lifecycle

Use this reference in Stage 5 to block silent regressions in CI, control token/latency spikes, and keep eval suites from saturating.

## 1. Why aggregate averages hide catastrophic breaks

An overall score can rise from 82% to 86% while a critical slice (such as edge-case refusal or tool-timeout recovery) drops 19 points. Always slice runs by:

- **Capability:** feature, tool family, or failure mode (for example `tool-routing`, `multi-file-edit`, `edge-refusal`, `multi-hop-rag`).
- **Lane:** `regression` vs. `capability`.
- **Operational budgets:** p50/p95 wall-clock latency, mean tokens, and mean USD cost per task.
- **Non-graded states:** `harness_error` and `unknown` counts shown alongside pass rates, never averaged away.

## 2. Two-lane architecture

| Lane | Typical baseline | Purpose | CI gate behavior |
| --- | --- | --- | --- |
| **`regression`** | Near 95% to 100% | Proven core behaviors and past production bugs | Hard gate: block merge on `>2%` slice drop (default `--max-slice-drop 0.02`) or `>20%` latency/cost spike (`--max-overhead 0.20`) |
| **`capability`** | 40% to 70% | Harder frontier tasks driving prompt/harness improvements | Track progress and flag slice drops without conflating unfinished headroom with core regressions |

## 3. Eval saturation and graduation

A capability slice sitting at 98% to 100% stops teaching you anything about model or harness improvements.

1. **Graduate saturated slices:** when a `capability` slice clears `--saturation-threshold` (default `0.95`) reliably across multi-trial `pass^k`, `scripts/eval_kit.py feature-map` tags it `SATURATED_GRADUATE_TO_REGRESSION`. Move those tasks into the `regression` CI gate.
2. **Feed production failures back in:** convert newly discovered user failures, PR review escapes (`retro-verification`), and tool-timeout incidents into fresh `capability` tasks weekly so the hard lane stays discriminative.

## 4. Running `feature-map`

Prepare `baseline-trials.json` and `candidate-trials.json` as JSON arrays where each item carries:

```json
{
  "trial_id": "cand-01",
  "task_id": "t-01",
  "capability": "edge-refusal",
  "lane": "regression",
  "status": "pass",
  "latency_s": 2.4,
  "cost_usd": 0.04,
  "tokens": 6200
}
```

Run:

```sh
python3 -B <skill-dir>/scripts/eval_kit.py feature-map \
  --baseline baseline-trials.json \
  --candidate candidate-trials.json \
  --markdown --gate
```

- Exit `0`: no slice regression, latency/cost spike, missing/ungraded slice, or incomplete regression trial exceeded the thresholds.
- Exit `1` (with `--gate`): one or more alerts fired (`SILENT_REGRESSION`, `SLICE_REGRESSION`, `LATENCY_SPIKE`, `COST_SPIKE`, `INCOMPLETE_REGRESSION_TRIALS`, `MISSING_CANDIDATE_SLICE`, `MISSING_BASELINE_SLICE`, or `UNGRADED_SLICE`). Inspect the flagged slices before merging or promoting a model/harness change.
- Exit `2`: schema or CLI error (fix malformed inputs rather than ignoring the gate).
