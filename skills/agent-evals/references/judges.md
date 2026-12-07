# Layered grading and cross-model judge calibration

Use this reference in Stage 3 to combine deterministic code graders, cross-model binary judges, A/B position-swap checks, and human calibration.

## 1. Three-layer grader stack

Always run cheaper, more objective layers first:

| Layer | Examples | Purpose |
| --- | --- | --- |
| **Layer 1: Code** | Held-out `fail_to_pass` and `pass_to_pass` tests, type-checkers, linters, SAST/security checks, JSON schema validators, tool-call/diff boundary assertions | Fast, free, 100% deterministic. Filters hard failures before any judge call. |
| **Layer 2: Cross-model judge** | Frontier model from a **different model family** than the generator, grading blinded packets on one binary criterion per check | Catches nuance (groundedness, refusal quality, architectural fit) without self-preference bias. |
| **Layer 3: Human gold set** | Expert binary verdicts on a stratified gold sample (separate from few-shot examples used to tune the judge) | Grounds the judge to reality and tracks false passes and false failures. |

Grade **final environment outcomes first** (tests, files, API state). Add trajectory checks only when safety, authorization, cost-loop, or anti-cheating rules require inspecting tool calls (such as flagging `git log` peeks or forbidden shell commands).

## 2. Anti-bias rules for Layer 2 judges

1. **Cross-model family separation:** models systematically prefer their own phrasing and longer answers. If Claude generates, grade with Gemini or GPT (or vice versa). Never let a model family grade its own homework.
2. **Blinded packets:** strip arm names (`baseline`/`candidate`), model IDs, branch names, and commit SHAs via `scripts/eval_kit.py blind`. Keep `sealed-key.json` outside the judge's directory.
3. **Critique and evidence first:** require the judge to quote verbatim trace or diff evidence before emitting `"pass"`, `"fail"`, or `"unknown"`. Allow `"unknown"` whenever evidence is missing or truncated so the judge does not guess.
4. **Pairwise order swap:** for A/B preference comparisons, grade every pair twice (`(A, B)` and `(B, A)` from `pairwise-packets.json`). A judge that picks `"first"` in both orders exhibits position bias; count order flips explicitly and treat flipped pairs as inconclusive/human-review.

## 3. Calibrating the judge (TPR, TNR, kappa, Rogan-Gladen)

Never trust overall raw agreement alone. If 95% of traces pass, a broken judge that outputs `"pass"` on every case scores 95% raw agreement while catching 0% of failures.

Run `scripts/eval_kit.py calibrate-judge --gold gold.json --judge judge.json [--pairwise pairwise.json]`:

- **`pass_recall_tpr` (TPR):** fraction of human-passing cases the judge marks `"pass"`. Low TPR causes noisy false alarms.
- **`fail_recall_tnr` (TNR / specificity):** fraction of human-failing cases the judge marks `"fail"`. Low TNR lets broken agents slip through silently.
- **`cohens_kappa`:** chance-corrected agreement between judge and human gold labels (default bar `>= 0.70`).
- **`rogan_gladen_true_pass_rate`:** prevalence-adjusted true pass rate `(p_obs + TNR - 1) / (TPR + TNR - 1)` when `TPR + TNR > 1`, correcting an uncalibrated evaluation batch's raw judge pass rate supplied via `--observed-pass-rate <p_obs>` (omitting it returns `null` with `gold_true_pass_rate` reported separately).
- **`pairwise_swap.flip_rate`:** fraction of A/B pairs whose winner flipped when presentation order reversed (default bar `<= 0.10`).

### Calibration loop

1. Keep the gold calibration set strictly separate from any few-shot examples placed inside the judge prompt.
2. When `calibrate-judge` exits `1`, inspect every entry in `disagreements` (`false_pass` and `false_fail`) against raw traces.
3. Clarify the binary rubric wording, add targeted few-shot examples from the tuning split (never the gold calibration split), or push deterministic checks down to Layer 1 code.
4. Re-audit raw traces whenever an automated eval score jumps unexpectedly between runs.

## 4. Input schemas and the `blind -> unblind -> calibrate-judge / score` bridge

Only the orchestrator runs `unblind` after grading finishes, writing outputs strictly outside the blinded packets directory.

1. **Judge outputs on blinded packets** (bind every verdict batch to the canonical packet digest(s) returned by `blind` so repeated `case-001`/`pres-001` IDs from another run cannot be replayed):
   - `case-verdicts.json`:
     `{"packets_sha256": "<hex>", "verdicts": [{"case_id": "case-001", "verdict": "pass" | "fail" | "unknown", "evidence": "quoted line from trace/diff"}]}`
   - `pairwise-verdicts.json` (bind BOTH `packets_sha256` and `pairwise_sha256`, because changing outputs with the same seed/layout changes `packets.json` while leaving `pairwise-packets.json` unchanged):
     `{"packets_sha256": "<hex>", "pairwise_sha256": "<hex>", "verdicts": [{"presentation_id": "pres-001", "winner": "first" | "second" | "tie" | "unknown"}]}`
2. **Unblind with digest verification:**
   ```sh
   python3 -B <skill-dir>/scripts/eval_kit.py unblind \
     --key "$eval_dir/sealed-key.json" \
     --packets-dir "$eval_dir/blinded" \
     --case-verdicts "$eval_dir/case-verdicts.json" \
     --trials "$eval_dir/trials.json" \
     --cases-out "$eval_dir/scored-trials.json" \
     --pairwise-verdicts "$eval_dir/pairwise-verdicts.json" \
     --pairwise-out "$eval_dir/pairwise.json"
   ```
   `unblind` preserves authoritative `harness_error` and Layer 1 `fail` statuses on `trials.json`, rejects conflicting judge verdicts on `harness_error` trials, and maps positional winners unchanged onto `ab_winner`/`ba_winner` by sealed `order`.
3. **Inputs for `calibrate-judge`:**
   - `gold.json`: `[{"case_id": "case-001", "verdict": "pass" | "fail"}]`
   - `judge.json`: `[{"case_id": "case-001", "verdict": "pass" | "fail" | "unknown", "evidence": "quoted line from trace/diff"}]` (the `verdicts` array from `case-verdicts.json`)
   - `pairwise.json` (optional, emitted by `unblind --pairwise-out`): `[{"pair_id": "pair-001", "ab_winner": "first"|"second"|"tie"|"unknown", "ba_winner": "first"|"second"|"tie"|"unknown"}]`
