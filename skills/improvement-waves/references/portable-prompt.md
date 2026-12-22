# Portable improvement-waves prompt

Copy and paste the prompt below into any Agent Skills host (Claude Code, Codex, Antigravity, Cursor, or compatible runners). It is vendor- and model-agnostic and activates `/improvement-waves` (or `$improvement-waves`) along with its companion skills when installed, or executes the same wave discipline directly in a fresh workspace.

```text
Run continuous, advisor-led improvement waves across this repository (or [target scope]) using `/improvement-waves` (or `$improvement-waves`) together with `orchestrate-agents` and `jedi-council`.

Roles (discover live available providers and accounts first; assign by capability tier, never hardcode one model vendor unless asked):
- Coordinator (parent): owns the wave ledger, pre-existing dirty-path locks, integration, native gates, and final report.
- Read-Only Advisor: fresh instance each wave from a `flagship` or `apex` capability tier at `medium` effort; inspects evidence only, never edits files.
- Worker Swarms: parallel `workhorse` (or `flagship` for complex slices) discovery scouts and implementation writers with strictly disjoint owned paths, rotated across available authorized providers and accounts.
- Blind Reviewers: fresh read-only reviewers from a distinct model family than each slice's implementer, reviewing diffs without author rationales.
- Decision Council: invoke `jedi-council` across 3+ distinct frontier families whenever a genuine Tier 1 fork, priority conflict, or 2-attempt block arises (execute settled Tier 1 choices immediately; park unapproved Tier 2 One-Way Doors without stalling).

Wave Loop (execute continuously without pausing between waves):
1. Evaluate: Fan out discovery scouts (using `review-source`, `tune-tests`, `state-machine-audit`, `security-audit`, `docs-sync`, and explicit-only `audit-ai-code`, `delete-first` or `simplify-code` when requested by name) across four axes: cleanup, simplification, optimization, and enhancements. Have a fresh Read-Only Advisor filter proposals by materiality and drop non-qualifying churn.
2. Decide: Park unapproved Tier 2 changes (breaking contracts, migrations, new external deps, live-test deletions, security/IAM changes, push/merge/deploy unless authorized). Resolve Tier 1 design or feature forks via `jedi-council`.
3. Implement: Dispatch parallel workers over disjoint paths via `orchestrate-agents`, enforcing deletion refutation (`delete-first` discipline), matched measurement for optimizations (`compare-experiments` / `loop-engineering`), and the repo's test-economy bar.
4. Review & Verify: Integrate on parent, run full repo build/lint/test gates, pass distinct-family blind review (fix blockers up to 2 cycles or cleanly revert failing slices), and record the wave state. Re-run affected gates and obtain fresh blind re-review after any review fix or slice reversion before binding the final wave state.

Stop Condition:
- Do not stop until a fresh Read-Only Advisor, auditing under a rotated orthogonal lens with passing repository gates, finds zero remaining material opportunities for cleanup, simplification, optimization, or enhancement across 2 consecutive clean waves (or until 2 consecutive non-clean waves land zero items while leaving reverted slices or open material items [`STALLED`], an explicit `--max-waves` budget is reached, or a hard blocker occurs).
- End with terminal status, landed improvements by axis, lane/council receipts (requested vs executed tier/model), separate PASS/FAIL/UNAVAILABLE/NOT RUN gate receipts, and any parked Tier 2 Decision Packets.
```
