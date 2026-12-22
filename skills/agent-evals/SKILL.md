---
name: agent-evals
description: "Build, isolate, calibrate, and score AI coding and tool-using agent evals: binary rubrics, hermetic/time-gated blind trials (pass@k, pass^k), cross-model judges, and capability x regression maps. Not for single skills (harden-skill), context pruning (prune-agent-context), paired stats (compare-experiments), or ML splits (temporal-validation)."
compatibility: Bundled CLI (scripts/eval_kit.py) needs Python 3.10+ stdlib only. Running live agent trials or cross-model judges requires the workspace's authorized model/sandbox tools; without them, build and validate the rubric, isolation plan, and calibration contracts offline and mark execution unrun. Installs nothing.
---

# Agent evals

Build evals that catch real agent failures, stay immune to hindsight and self-preference bias, and block silent regressions hidden behind aggregate averages. Treat the full agent stack (model + harness + tools + skills + retrieval) as the unit under test.

Enter at the stage the task needs, or run the full five-stage stack in order. Keep temporary eval sandboxes, transcripts, and sealed keys in an OS temp directory unless the user asks to commit a durable eval suite in the repository.

Route adjacent jobs to their owners:
- Auditing or behavior-testing one Agent Skill: `harden-skill` (explicit)
- Pruning repo instructions (`AGENTS.md`, rules, docs) via A/B/C ablations: `prune-agent-context` (explicit)
- Iterative prompt/harness hill-climbing loop after the suite is calibrated: `loop-engineering`
- Offline paired sample stats on supplied observations: `compare-experiments`
- Tabular or time-series ML walk-forward data splits: `temporal-validation`
- Eight-dimension codebase or task-harness baseline scorecards: `codebase-metrics`
- Ambiguous pre-lock Tier 1 eval-architecture forks (suite shape, judge strategy, lane design): `jedi-council` (at most once per distinct fork, passing only design constraints and training evidence; never expose held-out tasks or results and never invoke after rubric lock)

Resolve `<skill-dir>` from this `SKILL.md` path before running `scripts/eval_kit.py`.

## 1. Error analysis and binary rubrics

Read [rubric design](references/rubrics.md) when turning traces into criteria or splitting train/holdout tasks.

1. Start from **20 to 50 real failure traces** (broken agent runs, PR regressions, support escalations, or verified escapes from `retro-verification`) rather than synthetic benchmarks. Skip rubric generation when deterministic unit tests or one exact string already cover 100% of the requirement.
2. Perform **open coding** (free-form defect notes on raw traces) before **axial coding** (clustering notes into distinct failure modes). Keep human review on initial open coding so novel failure classes are not missed.
3. Convert each failure mode into one or more **strict binary pass/fail assertions** that two engineers would grade identically. Replace 1-to-5 Likert scales with explicit binary checks; represent partial credit by splitting multi-part outcomes into separate binary assertions (for example: located root cause vs. valid patch syntax).
4. Separate tasks into a **train set** and a locked **holdout set** (roughly 70/30) and tag every task with its `capability` slice and `lane` (`regression` vs. `capability`).
5. Validate the rubric schema ([starter example](assets/rubric-example.json)):

```sh
python3 -B <skill-dir>/scripts/eval_kit.py validate-rubric rubric.json
```

**Done when:** `validate-rubric` exits `0`, `rubric_sha256` is recorded, every criterion is binary, and train/holdout sets have zero overlap.

## 2. Hermetic blind execution and time-gated isolation

Read [isolation and time travel](references/isolation.md) before launching any coding, RAG, or web agent trial.

1. **Freeze the world before every trial:**
   - **Coding tasks:** materialize a fresh single-commit checkout with future git history, remotes, tags, and reflogs stripped so the agent cannot run `git log` to read future fixes or tests. Keep held-out tests outside the workspace during execution and restore them from a clean read-only copy before grading to block test tampering.
   - **Web, research, or forecasting tasks:** pin a full ISO-8601 UTC clock, seal direct outbound internet access, and serve both search and fetch from a point-in-time archive or frozen snapshot (never raw search date filters such as `before:` or `published_date`, which leak via in-place page edits, crawl-vs-publish drift, and live embeds). Run the three-mode leakage diagnostic (no-search, time-gated, live) and unit-test the time gate before and after a hard release timestamp.
   - **Clean per-trial state:** spawn an isolated workspace, empty cache, and fresh per-trial temp directory so trial 1 cannot leak binaries or files into trial 2.
2. **Run multiple trials (`k = 3` to `5`):** single runs hide variance. Track both `pass@k` (capability: succeeds at least once in `k` tries) and `pass^k` (consistency: succeeds all `k` times in a row).
3. **Audit isolation and strip variant labels before grading:**

```sh
python3 -B <skill-dir>/scripts/eval_kit.py audit-isolation isolation.json
python3 -B <skill-dir>/scripts/eval_kit.py blind \
  --trials trials.json --out-dir "$eval_dir/blinded" \
  --key-out "$eval_dir/sealed-key.json" --pairwise-arms baseline candidate
```

Keep `sealed-key.json` strictly outside `$eval_dir/blinded`.

**Done when:** `audit-isolation` exits `0` with zero contaminated trials, and blinded packets + sealed key are generated without variant or model names.

## 3. Layered grading and cross-model judge calibration

Read [judges and calibration](references/judges.md) whenever any criterion uses a model grader.

1. **Layer 1 (Code first):** run deterministic unit tests (`fail_to_pass` and `pass_to_pass`), schema validators, static analysis, and trajectory/tool-call assertions first. Filter hard failures cheaply before invoking any model judge. Grade final environment outcomes first; check trajectories only when safety, authority, or process rules require it.
2. **Layer 2 (Cross-model judge):** never let a model family grade its own homework. Use a different model family than the generator on blinded packets, with one binary rubric per check, mandatory quoted trace evidence, and an explicit `unknown` verdict to prevent forced guesses. Keep per-case grading on Layer 1 code checks and calibrated cross-model judges (`eval_kit.py`), never a full `jedi-council` deliberation per eval case. For pairwise A/B comparisons, grade every randomized `presentation_id` in `pairwise-packets.json` (both `(A, B)` and `(B, A)` orders), bind verdict batches to the packet digest(s), and run `unblind` before calibration or scoring:

```sh
python3 -B <skill-dir>/scripts/eval_kit.py unblind \
  --key "$eval_dir/sealed-key.json" --packets-dir "$eval_dir/blinded" \
  --case-verdicts "$eval_dir/case-verdicts.json" --trials "$eval_dir/trials.json" \
  --cases-out "$eval_dir/scored-trials.json" \
  --pairwise-verdicts "$eval_dir/pairwise-verdicts.json" \
  --pairwise-out "$eval_dir/pairwise.json"
```

   `unblind` verifies canonical SHA-256 digests, preserves authoritative `harness_error` and Layer 1 code failures, and reassembles `ab_winner`/`ba_winner` by sealed order outside `$eval_dir/blinded`.
3. **Layer 3 (Human calibration):** hand-label a gold subset (separate from judge few-shot tuning examples) and calibrate before trusting automated scores:

```sh
python3 -B <skill-dir>/scripts/eval_kit.py calibrate-judge \
  --gold gold.json --judge judge.json --pairwise pairwise.json
```

Inspect `pass_recall_tpr`, `fail_recall_tnr`, `cohens_kappa`, `rogan_gladen_true_pass_rate`, and `pairwise_swap.flip_rate`. Do not accept raw agreement alone (an all-pass judge hits 95% agreement at 0% TNR). Audit every disagreement and inspect raw traces whenever scores jump unexpectedly.

**Done when:** `calibrate-judge` exits `0` (or all criteria are Layer 1 code checks) and disagreements have been audited against raw traces.

## 4. Eval-driven hill climbing

Skip automated hill climbing when the eval suite is still noisy or has fewer than ~20 solid cases; finish Stages 1 through 3 first.

When the suite is calibrated and you are optimizing prompts, skills, tool schemas, retrieval parameters, or harness logic, hand off to `loop-engineering` (`references/harness-trials.md`) with these locked invariants:

1. Lock the `train` vs. `holdout` split from Stage 1 and record `rubric_sha256` plus baseline `pass@k`, `pass^k`, latency, and cost via:

```sh
python3 -B <skill-dir>/scripts/eval_kit.py score --trials trials.json --k 1,3
```

2. Mutate **one variable per iteration** (one skill rule, tool description, schema field, retrieval knob, or retry rule) targeting the highest-leverage failure cluster in `train`.
3. Enforce a strict ratchet: keep a diff only if it beats baseline on `train` without regressing protected slices or blowing latency/cost budgets; auto-revert losers.
4. Confirm surviving candidates once on the locked `holdout` split before merging. Never fold `harness_error` or `unknown` runs into pass or fail counts.

**Done when:** winning changes beat baseline on locked `holdout` with zero protected-slice regressions, or failing mutations are reverted cleanly.

## 5. Capability x regression feature maps and CI gates

Read [feature maps and lifecycle](references/feature-maps.md) for lane thresholds, saturation graduation, and production intake.

Never ship on one aggregate accuracy average. Slice every run by capability, lane (`regression` vs. `capability`), latency, and token/USD cost:

```sh
python3 -B <skill-dir>/scripts/eval_kit.py feature-map \
  --baseline baseline-trials.json --candidate candidate-trials.json \
  --markdown --gate
```

- **Regression lane (near-100% CI gate):** block release if any core slice drops by more than the agreed bar (default `>2%`) or if p50 latency or mean cost spikes (`>20%`), even when overall accuracy rises.
- **Capability lane (hard 40-70% tasks):** track frontier progress separately without letting low capability scores desensitize regression alerts.
- **Saturation graduation:** when a `capability` slice reaches `pass^k >= 95%` (at `--consistency-k`, default `3`), graduate those tasks into the CI `regression` lane and promote fresh production failures into harder `capability` slices.

**Done when:** the feature map accounts for every slice, lane, alert, harness error, and graduation candidate with exact command and exit-code receipts.

## Paired code-review evals

Use this pattern to measure a code-review harness (any model or tool) on a repository's own history:

1. **Mine pairs:** trace bug fixes and reverts to the PRs that introduced them, and confirm each attribution. Match each with a healthy negative-control PR (similar area, size, and era; no known follow-up fix).
2. **Freeze the pre-fix view (Stage 2):** give the reviewer only the base commit and the introducing PR's diff as merged. Strip later history, comments, and links that reveal the fix, and keep the fix outside the workspace as the answer key.
3. **Grade blind (Stages 1 and 3):** per known bug, one binary check: did a comment identify this defect? Run `k` trials and fix the hit rule (for example, a majority) before the first run.
4. **Score both sides:** **Recall** is known bugs caught out of all known bugs. **Noise** is comments per review of a healthy PR; relabel any comment confirmed as a real bug and leave it out of the count. Recall alone rewards a reviewer that flags everything.
5. **Tune (Stage 4):** turn misses and false positives into one change at a time to the review rules (for example `REVIEW.md`), re-run the same pairs, and confirm on held-out pairs when the set is large enough to split.

## Completion report

Lead with the verdict (`PASS`, `FAIL`, `INCONCLUSIVE`, or `OFFLINE_PLAN_ONLY`), `rubric_sha256`, and any silent regressions or leaks caught. Include:

1. **Suite summary:** failure-trace provenance, binary criteria counts (Layer 1 code vs. Layer 2 judge vs. Layer 3 human), and `train`/`holdout` split counts.
2. **Isolation audit:** `audit-isolation` result, contaminated trial IDs (if any), and git/clock/network/time-gate controls verified or unavailable.
3. **Judge calibration:** generator vs. judge model families, TPR, TNR, Cohen's kappa, Rogan-Gladen estimate, pairwise swap flip rate, and audited disagreements (or `not applicable` if code-only).
4. **Reliability and feature map:** per-arm and per-split `pass@k` and `pass^k`, capability x regression matrix, latency/cost deltas, harness errors/unknowns kept separate, and saturated slices ready to graduate.
5. **Verification receipts:** exact commands and exit codes separated into PASS, FAIL, UNAVAILABLE, and NOT RUN.

Read [sources and departures](references/sources.md) when checking primary research provenance or recheck triggers.
