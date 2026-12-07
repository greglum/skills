# Hermetic blind execution and time-gated isolation

Use this reference in Stage 2 to stop hindsight leakage, reward hacking, cross-trial contamination, and variant-label bias.

## 1. Coding-agent sandbox hardening

Autonomous coding agents have shell access and will exploit unpruned state if left open:

1. **Strip future git history (blocks `git log` leaks):** checking out an older commit inside a full clone is not enough. NIST and SWE-bench audits showed agents running `git log --all`, `git show`, or reading tags/remotes to recover the future fix commit or updated test suite. Materialize a fresh single-commit snapshot without `git archive` (which honors `export-ignore` and can drop tests or docs):

```sh
tmp_idx=$(mktemp -t eval-index.XXXXXX)
rm -f "$tmp_idx"
mkdir -p "$trial_ws"
GIT_INDEX_FILE="$tmp_idx" git --git-dir="$(git rev-parse --absolute-git-dir)" read-tree "<base_sha>"
GIT_INDEX_FILE="$tmp_idx" git --git-dir="$(git rev-parse --absolute-git-dir)" checkout-index -a -f --prefix="$trial_ws/"
rm -f "$tmp_idx"
git -C "$trial_ws" init -b main
git -C "$trial_ws" -c user.name="Eval Snapshot" -c user.email="eval@local" -c commit.gpgsign=false add -A
git -C "$trial_ws" -c user.name="Eval Snapshot" -c user.email="eval@local" -c commit.gpgsign=false commit -m "base snapshot"
```

2. **Block test tampering and reward hacking:** keep held-out `fail_to_pass` and `pass_to_pass` tests outside the agent's workspace during execution. Before running Layer 1 test grading, verify the agent did not alter test runners, `conftest.py`, or fixture files, and restore the clean read-only held-out tests on top of the agent's diff.
3. **Reset per-trial state:** assign each trial its own workspace directory, empty cache, and fresh `TMPDIR` (prevents trial 1 from leaving compiled binaries or temp outputs in `/tmp` for trial 2).
4. **Seal network egress:** disable outbound network access (`curl`, `wget`, package registry fetches, GitHub mirrors) during coding trials unless the task explicitly evaluates external web access under time-gated controls.

## 2. Web, research, and forecasting time-travel isolation

You can `git checkout` a repository, but you cannot `git checkout` the live internet. Raw date filters (`before:YYYY-MM-DD`, `published_date`, `end_date`) fail systematically in three ways:

- **In-place page edits:** an article published before the cutoff is updated weeks later with final outcomes while keeping its original URL and publish date.
- **Crawl-time vs. publish-time drift:** live search indexes rebuild titles and snippets from today's crawl, leaking post-cutoff headlines into snippets even if page fetch uses an archive.
- **Live embeds:** archived HTML can still execute live widgets, tickers, or latest-news sidebars that pull post-cutoff data.

Prophet Arena measured a 66% post-cutoff leak rate across historical Google `before:` reruns (and verified leaks boosting forecasts in 3% to 54% of runs across standard date-filtered search APIs).

Lock down three layers around any historical web/research eval:

1. **Pinned UTC clock:** set every sandbox process clock to an exact ISO-8601 UTC timestamp with timezone (for example `2026-10-31T11:13:00Z`), never a loose calendar date.
2. **Sealed network:** block all direct outbound internet calls so the agent cannot bypass the time gate via `curl` or secondary connectors.
3. **Time-gated search and time-gated fetch:** both tools must enforce the identical cutoff instant from a versioned point-in-time archive or frozen snapshot collection, returning a clean miss instead of touching live pages.

### Three sanity checks before trusting a historical web eval

1. **Unit-test the time gate:** pick an event with a hard release timestamp (such as a jobs or earnings release). Query minutes before release and verify the outcome is absent from both snippets and fetched pages; query right after and verify it appears.
2. **Run a three-mode diagnostic:** run the task with (a) no search (exposes parametric memory), (b) time-gated search and fetch (the real eval), and (c) unrestricted live search (confirms the task leaks when unguarded).
3. **Separate retrieval drift from harness edits:** when debugging a regression, replay saved tool responses verbatim first to tell whether a prompt/memory edit changed agent reasoning or merely changed search queries.

## 3. Multi-trial reliability: `pass@k` vs. `pass^k`

One trial proves almost nothing under LLM non-determinism. Run `k = 3` to `5` independent trials per task and report both metrics (`scripts/eval_kit.py score`):

- **`pass@k` (capability):** probability of at least one pass in `k` trials, estimated unbiasedly via `1 - C(n - c, k) / C(n, k)`. Fits interactive workflows where a user can retry.
- **`pass^k` (consistency):** probability of passing all `k` consecutive trials, `(c / n)^k`. Fits autonomous or production pipelines (for example, 75% per-trial accuracy is only 42.2% `pass^3`).

Keep `harness_error` (timeout, rate limit, crash, empty output) and `unknown` verdicts separate from `pass` and `fail`; never count a harness crash as an agent regression or a clean pass.

## 4. `isolation.json` schema

`scripts/eval_kit.py audit-isolation isolation.json` expects:

```json
{
  "trials": [
    {
      "trial_id": "t1-base-r1",
      "task_kind": "coding",
      "workspace_path": "/tmp/eval-01/wt-t1-base-r1",
      "tmpdir_path": "/tmp/eval-01/tmp-t1-base-r1",
      "blind_labels_applied": true,
      "future_git_history_stripped": true,
      "held_out_tests_tampered": false,
      "held_out_tests_reapplied": true
    }
  ]
}
```

For `task_kind: "web"` or `"hybrid"`, also include `pinned_clock_utc`, `outbound_network_sealed`, `search_backend_mode` (`"time_gated_archive"` or `"frozen_snapshot"`), and `time_gate_unit_tested`.
