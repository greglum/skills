# Workflow composition and lifecycle

[Docs hub](README.md) · [Catalog](catalog.md) · [Workflows](workflows.md) · [greglum.com/learn/skills](https://greglum.com/learn/skills)

Guidance for combining skills from the [workflow map](workflows.md), feeding lessons back into the catalog, and managing PR and worker handoffs.

## Combine only the steps needed

Pass task inputs, source revisions, decisions, and open findings across stages without inferring extra authority ([portfolio example](examples/portfolio-improvement.md), [verification](verification.md)). Pair `web-app-design`, `fit-surface`, and `review-animations` for web work; keep `motion-film` and `thumbnail-production` separately verified for film and covers.

## Self-improving skill loop

Capture repeatable gaps via [learn-taste](../skills/learn-taste/SKILL.md) ([protocol](../skills/learn-taste/references/skill-refinement.md)): keep bundles portable, add planted-defect tests, route empirical agent regressions to [agent-evals](../skills/agent-evals/SKILL.md), run `sh scripts/verify.sh`, and run `/harden-skill` (Claude Code or Antigravity) or `$harden-skill` (Codex) on major edits.

## PR lifecycle

See [the PR lifecycle guide](pr-lifecycle.md) for push, watch, and merge handoffs across owners without granting implicit authority.

## Cross-harness specialized worker roles

Keep portable skills and their stdlib verification scripts as the single source of truth across Claude Code, Codex, Antigravity, and other Agent Skills runners instead of duplicating prompts in harness-specific configs.

| Worker role | Primary skill and deterministic check | Required completion receipt |
| --- | --- | --- |
| UI Bug Hunter | [ui-property-fuzz](../skills/ui-property-fuzz/SKILL.md) (`shrink_trace.py`) | Violated property, 1-minimal failing action trace, Markdown repro for `diagnosing-bugs`/`tdd` |
| Regression Tester | [diagnosing-bugs](../skills/diagnosing-bugs/SKILL.md) and [tdd](../skills/tdd/SKILL.md) | Before-patch failing and after-patch passing command, exit code, and output excerpt/path for PR |
| Code Guard | [encode-correction](../skills/encode-correction/SKILL.md) (`semgrep-rules.md` or native linter) | Rule/check path, planted-defect invalid/valid proof, and real CI gate wiring |
| Speed Auditor | [codebase-metrics](../skills/codebase-metrics/SKILL.md) (`measurements.md`) + [compare-experiments](../skills/compare-experiments/SKILL.md) | Matched URL/device/throttling profile, repeated runs (`>= 3`), representative median-run LCP delta, both report links |
| PR Review Brief | [monitor-pr](../skills/monitor-pr/SKILL.md) (`watch_pr.py --brief`) | Linked closing issues, diff stats, and pending/failing/passing checks with `<untrusted_pr_data>` framing in text output |
| Writing Bot | [deslop](../skills/deslop/SKILL.md) (`preserve.py`) + optional [distribution-draft](../skills/distribution-draft/SKILL.md) | Tightened prose plus `preserve.py` exit-0 diff check on numbers, URLs, code, and caveats |
| Tech Demos & Media | [motion-film](../skills/motion-film/SKILL.md) (`cli-demo.md`, `check_tape.py`) + [thumbnail-production](../skills/thumbnail-production/SKILL.md) (`export_aspects.py`) | Linted `.tape` rerun at HEAD (`ffprobe` + contact sheet) or stripped multi-aspect manifest with SHA-256 |

### Portable delegation brief template

Pass the same 5 fields to any harness or subagent worker:

1. **Skill:** exact skill name (and `SKILL.md` path if the runner does not auto-discover installed skills).
2. **Target and revision:** repository path, base SHA, and exact files/URLs in scope.
3. **Authority boundary:** read-only vs local edit scope; never grant push, merge, publish, or package-install authority implicitly.
4. **Deterministic check:** exact script or repository test command to execute.
5. **Receipt:** command, exit code, artifact path, and any unverified gaps.
