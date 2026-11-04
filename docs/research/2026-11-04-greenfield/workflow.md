# Greenfield workflow assessment

Observed November 4, 2026. Pinned catalog base `4fc370754e709518d3b2e32fe1395fa84d8642e4`.

All 17 assigned entrypoints were read completely. Relevant local references and executable paths were inspected in bounded sections. Every skill received a tailored live web query. Primary repositories were pinned, their license identities checked, and relevant entrypoints or implementation sections inspected as recorded below. No upstream execution, installation, history mining, provider call, command migration or source edit was performed. Recommendations remain hypotheses until their stated acceptance trials run.

## What a fresh design would change

Preserve focused request boundaries and the useful native tools. Prioritize missing repeatable output and evidence machinery over prose expansion. The strongest potential rebuilds are native skill-evaluation receipts and mixed-corpus manifest reconciliation. Selected history formats should extend the existing dispatch rather than replace it. Keep publication, continuation, monitoring and cleanup separate because they accept different authority and can finish independently.

For reviews, compare three designs:

1. Keep focused pending/PR/history entrypoints, slim their scope adapters and use native scope selection. This is the preferred first trial because their attribution and preservation contracts differ.
2. Combine them into one review-changes skill with modes and compatibility aliases. This may reduce discovery burden, but it requires migration, positive/near-miss trigger cases and proof that pending three-state and nonlinear-history scope are preserved. No measured need establishes it as better today.
3. Build a shared review engine or generator. Reject for now: no common runtime exists, no repeated structured-output consumer was established, and standalone installation forbids sibling-only references. A framework solely to deduplicate prose adds ownership and packaging cost. Standards, integration, source-wide audit and human guides remain distinct outcomes.

No skill is recommended for immediate removal. Lack of use evidence cannot establish irrelevance. Two rebuild recommendations are functional candidates, not a judgment that the current narrow contracts are broken.

## Per-skill decisions

| Skill | Recommendation | Priority | Confidence |
| --- | --- | --- | --- |
| [acp](workflow/acp.md) | refine | P2 | high |
| [analyze-agent-history](workflow/analyze-agent-history.md) | refine | P2 | medium |
| [continue-pr](workflow/continue-pr.md) | keep | P2 | high |
| [create-pr](workflow/create-pr.md) | refine | P2 | high |
| [docs-sync](workflow/docs-sync.md) | refine | P2 | medium |
| [global-code-review](workflow/global-code-review.md) | refine | P1 | high |
| [guided-review](workflow/guided-review.md) | refine | P2 | medium |
| [harden-skill](workflow/harden-skill.md) | rebuild | P1 | medium |
| [monitor-pr](workflow/monitor-pr.md) | keep | P2 | high |
| [plan-pr-stack](workflow/plan-pr-stack.md) | refine | P2 | high |
| [refresh-worktrees](workflow/refresh-worktrees.md) | keep | P2 | high |
| [repository-cleanup](workflow/repository-cleanup.md) | keep | P1 | high |
| [review-pending-changes](workflow/review-pending-changes.md) | refine | P1 | high |
| [review-pr](workflow/review-pr.md) | refine | P1 | high |
| [review-recent-commits](workflow/review-recent-commits.md) | refine | P1 | high |
| [skill-research](workflow/skill-research.md) | refine | P2 | high |
| [extract-documents](workflow/extract-documents.md) | rebuild | P1 | medium |

## Source ledger

Dates below are repository HEAD commit dates unless marked as living documentation. They bind inspected content, not each file's last change. No source text, code, prompts or assets were copied into catalog skills. A permissive core license never establishes rights for linked models, media or external services.

### official-plugins

[anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3)

Revision: `fa4eb54397ee2faccb6940512a19c017cb1337f3`. Date: 2026-11-04T02:41:16Z. Rights: Apache-2.0.

Inspected: commit.md, commit-push-pr.md, clean_gone.md; code-review command; session-report entrypoint and analyzer argument/deduplication sections; PR-review command retrieved but not deeply assessed.

Limits: Commands and source inspected statically; no execution. Plugin-specific model assumptions and automatic actions are not adopted.

### superpowers

[obra contributors](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7)

Revision: `22f0b463e7a5e579904dd6211a520321035526f7`. Date: 2026-11-03T22:17:07Z. Rights: MIT.

Inspected: finishing-a-development-branch steps1-5, using-git-worktrees entrypoint, requesting-code-review entrypoint.

Limits: Related lifecycle guidance rather than a drop-in continuation or cleanup implementation; no runtime trial.

### guides

[plannotator contributors](https://github.com/plannotator/guides/tree/3fc8c845ef66f0743ec472785aa5f9b7fcda9e21)

Revision: `3fc8c845ef66f0743ec472785aa5f9b7fcda9e21`. Date: 2026-10-22T16:08:34Z. Rights: Unestablished: no root license found in the inspected tree.

Inspected: README and guided-review sections for saved diff, chapters, output and coverage.

Limits: Guide CLI and HTML export are documented; renderer implementation not inspected or run. No code or prose may be reused without resolving rights.

### warp

[warpdotdev contributors](https://github.com/warpdotdev/common-skills/tree/8792394ff1b655e0af451b8fabb68ef0cfcbd208)

Revision: `8792394ff1b655e0af451b8fabb68ef0cfcbd208`. Date: 2026-10-20T21:07:08Z. Rights: MIT.

Inspected: review-pr entrypoint, validate_review_json.py diff maps/normalization, create-pr entrypoint, pr-walkthrough four-view contract, skill-doctor scope/collection, research entrypoint.

Limits: Bounded implementation review. Other repository-specific companions and review publishing machinery not audited or run.

### apm

[microsoft contributors](https://github.com/microsoft/apm/tree/2920043258932f0f67e6f01df7b9047eb42f358c)

Revision: `2920043258932f0f67e6f01df7b9047eb42f358c`. Date: 2026-10-23T13:37:12Z. Rights: MIT.

Inspected: docs-sync architecture/checklist, docs-impact-classifier L0-L2, docs-grounding-verifier architecture, extract-claims.py and retrieve-evidence.sh, classifier schema.

Limits: Classifier and claim-tool mechanisms inspected, not effectiveness. The advertised short-circuit fraction is unverified. Scope is APM-specific.

### history

[jlreyes contributors](https://github.com/jlreyes/agent-history-skills/tree/493c49665ade4762aed523451020101b662742e6)

Revision: `493c49665ade4762aed523451020101b662742e6`. Date: 2026-10-30T15:27:19Z. Rights: MIT.

Inspected: README, exploring-codex-sessions native-read and raw-export/schema recipes; Claude entrypoint retrieved as a lead.

Limits: Documentation/recipes, not a tested adapter for our parser. Claims about current host schemas need an actual supported-export fixture and official-source verification.

### ditto

[ohad6k contributors](https://github.com/ohad6k/ditto/tree/5b6745f0ecbb11027d5dfdc3c97778b0fbd273fe)

Revision: `5b6745f0ecbb11027d5dfdc3c97778b0fbd273fe`. Date: 2026-10-02T12:13:11Z. Rights: MIT.

Inspected: agent-profile-from-sessions entrypoint and README.

Limits: The skill delegates to emulo; emulo implementation was not audited. No model-mining or profile install ran.

### markitdown

[microsoft contributors](https://github.com/microsoft/markitdown/tree/7482c092d9c0074a89803c9fdb63a969e7fe17fc)

Revision: `7482c092d9c0074a89803c9fdb63a969e7fe17fc`. Date: 2026-10-22T22:31:47Z. Rights: MIT.

Inspected: package README, _markitdown.py conversion entrypoints and dispatch signatures.

Limits: Converter implementation exists; conversion fidelity, OCR, plugins and remote data handling were not exercised.

### research

[hec-ovi contributors](https://github.com/hec-ovi/research-skill/tree/109589751168ab42f929f3cd1741bd2946b4880b)

Revision: `109589751168ab42f929f3cd1741bd2946b4880b`. Date: 2026-07-23T19:50:39Z. Rights: MIT.

Inspected: research entrypoint retrieval/depth/contrarian/single-writer/storage workflow, bench README retrieved.

Limits: Procedure inspected. Reported benchmark results not independently replicated; no new memory store justified here.

### forge

[AlisinaDevelo contributors](https://github.com/AlisinaDevelo/md-files/tree/c38b6d25964295fe05395357f666957fdbe5bc87)

Revision: `c38b6d25964295fe05395357f666957fdbe5bc87`. Date: 2026-10-03T00:57:37Z. Rights: MIT.

Inspected: stacked-changes entrypoint; forge-stack.py manifest validation and Git inspection; merge adapter retrieved but not fully audited.

Limits: Planning engine implementation inspected; provider mutation/merge-async availability and runtime correctness unverified.

### cleanup

[peetwan contributors](https://github.com/peetwan/repo-cleanup-skill/tree/3ed80d4823a200cbbd24f88cf677b36d10a5ac8d)

Revision: `3ed80d4823a200cbbd24f88cf677b36d10a5ac8d`. Date: 2026-07-11T13:51:33Z. Rights: MIT.

Inspected: repo-cleanup SKILL scan/report/inbound links and worktree execution sections.

Limits: Procedure only; no equivalent recovery/inventory implementation observed in the inspected entrypoint.

### melodic

[melodic-software contributors](https://github.com/melodic-software/claude-code-plugins/tree/5d5574c4ba8f535a5162bf7e7ff85a0c3f3d6180)

Revision: `5d5574c4ba8f535a5162bf7e7ff85a0c3f3d6180`. Date: 2026-11-04T22:18:40Z. Rights: MIT.

Inspected: pull-request action/monitor/identity contracts, worktree lifecycle and ownership sections, babysit-prs tiers, audit-friction entrypoint; friction.py retrieved.

Limits: Broad plugin fleet with many dependencies; not independently installed or executed. Lower-level lifecycle helpers not fully inspected.

### skill-creator

[anthropics contributors](https://github.com/anthropics/skills/tree/ca45fc496a3436251f191354091d557da31c15b5)

Revision: `ca45fc496a3436251f191354091d557da31c15b5`. Date: 2026-10-28T19:20:38Z. Rights: Apache-2.0 for skills/skill-creator, not a blanket repository license.

Inspected: skill-creator entrypoint and comparison/grading/aggregation sections, aggregate_benchmark.py, viewer implementation retrieved.

Limits: Aggregator existence inspected; runner and viewer behavior not exercised. Native invocation accuracy is not inferred from generated answers.

### docling

[docling-project contributors](https://github.com/docling-project/docling/tree/e3681a613e1be0dd3019bba61b4dc10b92e6e776)

Revision: `e3681a613e1be0dd3019bba61b4dc10b92e6e776`. Date: 2026-11-04T14:30:38Z. Rights: MIT core, models and linked assets separate.

Inspected: README features and converter API/format dispatch signatures in docling/document_converter.py.

Limits: Parser code exists. Model downloads, OCR accuracy, preservation of page/cell locators and offline resource needs were not tested.

### github-cli

[GitHub CLI maintainers](https://cli.github.com/manual/gh_pr_checks)

Revision: `None`. Date: Observed 2026-11-04; living documentation. Rights: Living-page reuse rights unestablished.

Inspected: Official gh pr checks documentation; watch/required capability.

Limits: CLI-only check watching, not review threads, readiness or a durable agent wake-up guarantee.

## Query ledger

| Skill | Live query | Outcome |
| --- | --- | --- |
| acp | `Claude Code Codex skill commit push pull request commit-commands github` | Primary alternatives inspected: official-plugins, melodic. No independent superiority benchmark or automatic-selection evidence established. |
| analyze-agent-history | `Claude Code Codex skill analyze agent history transcripts corrections github` | Primary alternatives inspected: history, official-plugins, ditto. No independent superiority benchmark or automatic-selection evidence established. |
| continue-pr | `site:github.com "SKILL.md" "pull request" "resume"` | Primary alternatives inspected: superpowers, melodic. No independent superiority benchmark or automatic-selection evidence established. |
| create-pr | `site:github.com "SKILL.md" "create-pr" "fork"` | Primary alternatives inspected: official-plugins, warp. No independent superiority benchmark or automatic-selection evidence established. |
| docs-sync | `site:github.com "SKILL.md" "docs-sync"` | Primary alternatives inspected: apm, warp. No independent superiority benchmark or automatic-selection evidence established. |
| global-code-review | `site:github.com "SKILL.md" "global-code-review" standards` | Primary alternatives inspected: official-plugins, warp. No independent superiority benchmark or automatic-selection evidence established. |
| guided-review | `site:github.com "SKILL.md" "guided-review"` | Primary alternatives inspected: guides, warp. No independent superiority benchmark or automatic-selection evidence established. |
| harden-skill | `site:github.com "SKILL.md" "skill-creator" evals benchmark` | Primary alternatives inspected: skill-creator, warp. No independent superiority benchmark or automatic-selection evidence established. |
| monitor-pr | `site:github.com "SKILL.md" "monitor" "pull request" CI` | Primary alternatives inspected: melodic, github-cli. No independent superiority benchmark or automatic-selection evidence established. |
| plan-pr-stack | `site:github.com "SKILL.md" "stack" "dependencies" pull requests` | Primary alternatives inspected: forge, melodic. No independent superiority benchmark or automatic-selection evidence established. |
| refresh-worktrees | `site:github.com "SKILL.md" "worktrees" "refresh"` | Primary alternatives inspected: superpowers, melodic. No independent superiority benchmark or automatic-selection evidence established. |
| repository-cleanup | `site:github.com "SKILL.md" "cleanup" "worktrees"` | Primary alternatives inspected: official-plugins, cleanup, melodic. No independent superiority benchmark or automatic-selection evidence established. |
| review-pending-changes | `site:github.com "SKILL.md" "review" "uncommitted"` | Primary alternatives inspected: official-plugins, warp. No independent superiority benchmark or automatic-selection evidence established. |
| review-pr | `site:github.com "SKILL.md" "review-pr"` | Primary alternatives inspected: official-plugins, warp. No independent superiority benchmark or automatic-selection evidence established. |
| review-recent-commits | `site:github.com "SKILL.md" "review" "recent commits"` | Primary alternatives inspected: superpowers, official-plugins. No independent superiority benchmark or automatic-selection evidence established. |
| skill-research | `site:github.com Claude Codex skill research skills catalog evaluate alternatives` | Primary alternatives inspected: research, warp. No independent superiority benchmark or automatic-selection evidence established. |
| extract-documents | `site:github.com "SKILL.md" "extract" "MarkItDown"` | Primary alternatives inspected: markitdown, docling. No independent superiority benchmark or automatic-selection evidence established. |

Additional discovery searched commit/push commands, document extraction with Docling, and general research-source catalogs. Mirrored skill pages and community anecdotes were discovery leads only. No search result or install count was treated as primary capability proof. This is a bounded November 4 survey; it cannot establish a global latest/best ranking.

## Sources checked without wholesale adoption

All listed primary chains remain alternatives, not installed replacements. Official commit and cleanup macros are intentionally not adopted because their inspected defaults lose target/preservation contracts. Superpowers isolation/finish menus are not made universal. Warp's repository-specific validation and model choices are not imposed globally. APM's many-persona panel and claimed cost hit rate are not generalized. Guide export remains an optional artifact idea with unresolved reuse rights and renderer inspection. Research storage does not become a second project memory system. Converter libraries remain conditional, not required dependencies.

## Process lessons and unresolved evidence

Recent-looking search results can lead to repository-specific skills with incompatible authority or side effects. Inspecting actual commands exposed stronger reasons to retain local contracts than marketing or brevity would show. One current repository HEAD is not a date claim for every contained skill. Bulk retrieval was kept in scratch; only actual inspected sections count as review.

Pending checkout deltas already repair several recommendations, especially standards precedence, safe Git reads, tool grants, cache evidence and X recovery. Those need deliberate integration, not a second rewrite. No repeated process-rule change is proposed from this lane.

No usage-frequency evidence, native trigger trials, blinded comparisons, real-document conversions, schema-era playback or upstream executable tests were run. Old/no-skill/candidate comparisons need a selected task, the explicit hardening workflow when applicable, and authorized native execution. Hosted-agent transcript analysis must not be mislabeled local merely because input files sit on a local disk.

## Lane reconciliation

Assessed 17/17 assigned skills with 17 tailored queries and 15 primary source chains. Final decisions: keep 4, rebuild 2, refine 11. Parent verification and independent cross-review are complete at their recorded scope.

Parent resolution: cross-review CW1 narrowed history analysis from rebuild/P1 to refine/P2 after confirming its existing format dispatch. Five local citation end ranges were corrected without changing their start locators or meaning.
