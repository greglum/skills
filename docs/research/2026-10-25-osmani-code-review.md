# Osmani: review convergence and reviewer evaluation

October 25, 2026, Pacific/Honolulu. Focused local harvest, chosen by the current research
session. Branch `research/osmani-code-review`, base `main` at
`6fc337321d052317b6d11385643e74e62379b2b2`. No dirty paths at intake. Work is in an isolated
local clone; other worktrees and the canonical checkout are untouched. No catalog-wide lanes.
The prior content-trend and local-closeout reports leave behavioral and runtime trials unrun;
those unrelated trials are outside this round.

## Method and source coverage

The supplied [X status](https://x.com/addyosmani/status/2114604912520921136?s=46)
returned 403 in the web reader. The in-app browser recovered the complete Article text,
from its title through its closing attribution, at the canonical status URL without share
parameters. Title: *How the Claude Code team does code review*. Displayed October 25, 2026,
8:27 PM; display timezone unknown. Replies and recommendations were excluded.

| Source | Coverage, identity and rights | Decision |
| --- | --- | --- |
| [Canonical X Article](https://x.com/addyosmani/status/2114604912520921136) | Full text, Addy Osmani; cover and six linked media figures not visually inspected. Living page, reuse rights unknown | Adopt bounded procedural ideas in our own words |
| [Original article](https://claude.dev/blog/solving-code-review-at-anthropic/) | Article body and convergence/evaluation sections; Addy Osmani, Morgan Westlee Lunt, Qing Wang; October 15, 2026. Living page, reuse rights unknown | Primary origin, same evidence chain as X |
| [Best practices](https://code.claude.com/docs/en/best-practices) | Verification section inspected; Anthropic, living documentation | Retain runnable-proof discipline |
| [Code Review](https://code.claude.com/docs/en/code-review) | Product overview inspected; Anthropic, living documentation | Distinguish hosted implementation from our procedural skills |
| [Source-control article](https://www.anthropic.com/research/redesigning-source-control) | Volume paragraph and system context inspected; Anthropic, living article | Context only, same organization |
| [Boris Cherny post](https://x.com/bcherny/status/2007179861115511237) | Deferred; numerical quality estimate is not needed for an adoption | No multiplier adopted |
| [CR-Bench v1](https://arxiv.org/html/2603.11078v1) | Abstract, methodology context, results table/discussion and reflection prompt inspected; Pereira, Sinha, Ghosh, Dutta; March 10, 2026; CC BY 4.0 | Independent evidence of recall/noise tradeoffs |
| [LLM review study v1](https://arxiv.org/abs/2505.20206v1) | Abstract only; Cihan, İçöz, Haratian, Tüzün; May 26, 2025; reuse license not checked | Limited corroboration, no adoption relies on full-paper review |
| [GitHub required reviews](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews) | Approval and stale-review rules inspected; GitHub, living documentation | Approval remains subject to repository policy |

All living sources observed October 25, 2026. No upstream text, prompts, code or media copied.
The X body's substantive external links are the original, best practices, product overview,
source-control article and Cherny post above. Its six remaining body links are Article figures
at media IDs 2114437588300054528, 2114438048771653632, 2114438993983270912,
2114439599011536896, 2114440057105047552 and 2114440468130086912. The cover image
has no body link. Six linked figure destinations and the cover were deferred: text supports
the procedural decisions; graph values and risk-table imagery are not asserted. The original
article's further launch, security-setup and CI-scaling links were deferred because no hosted
setup, product history or CI migration is proposed. This is bounded coverage, not a recursive
review or a media review.

## Claims and independent checks

The generalized superiority and replacement-approval rows test possible extrapolations;
they are not claims the article makes. Its reported observations remain attributed.

| Claim or proposed extrapolation and locator | Evidence and limits | Verdict and local consequence |
| --- | --- | --- |
| Review should converge; original, reviewer-improvement section | The team describes repeated findings and bounded re-review. CR-Bench results independently show recall/noise tradeoffs under iterative reflection | Supported as a failure mode; adopt evidence reuse and finding reconciliation, not a universal three-round limit |
| Evaluate reviewers against incidents and clean code; same section | CR-Bench measures spurious findings; the older HumanEval study also reports faulty judgments, on different models/tasks | Supported method, not current-model accuracy; refine review-skill evaluation |
| Reduced reverts and increased output demonstrate a generally superior process; opening and human-time sections | Organization-reported observations, no controlled causal comparison or inspectable raw operational data here | Unverified causal/general claim; reject numerical promises |
| Agents can replace required approvals; approval section | The source preserves required human review; GitHub documents conditional stale-review enforcement | Reject blanket relaxation; existing authority and final-head gates remain |
| More review comments establish better review; product-results section | CR-Bench separates discovery from spurious output; its reflection prompt also encourages extra findings | Reject comment counts as quality proof; benchmark limits prevent a universal anti-iteration claim |

Searches covered the exact post ID, original title, AI-review false positives/convergence,
and GitHub stale approvals. Initial broad results included secondary/vendor summaries; these
were not treated as independent corroboration. CR-Bench is separate Nutanix-affiliated
research, not an Anthropic replication. Its limited models, dataset construction and
finding-oriented reflection prompt constrain transfer. The initial exact-ID search found
no usable text; browser recovery supplied the primary body.

## Capability comparison and dispositions

| Capability | Source evidence | Local evidence and disposition |
| --- | --- | --- |
| Hosted multi-agent review and inline findings | Official product overview documents execution on Anthropic infrastructure | Gap: skills are instructions; there is no bundled PR review service. A named project owner must first specify repository, access, cost, stop conditions and acceptance: a sandbox PR produces verified deduplicated findings without granting merge authority |
| Evidence after fixes | Article's convergence procedure | Adopt: `review-pr` now routes repeated review to revision-bound reconciliation, including prior finding status and invalidated evidence |
| Review evaluation | Article's incident/clean-change method and independent noise evidence | Adopt: `harden-skill/references/evaluation.md` includes verified pre-fix/fixed cases, correct-code probes and harmful proposed fixes |
| Runnable verification and root-cause correction | Article's pre-PR layer | Retain: `encode-correction` already requires real bad/good proof and enforcement ownership; no supported refinement found there |
| Human understanding | Article's team-context section | Retain: workflow map already routes scoped explainers to `guided-review` and `diagram-design`; source-grounded output and checked artifacts are required |
| Blanket approval automation | Source retains required human approvals | Reject: no relaxation of repository approval gates |
| Fixed benefit or default review-loop quota | Organization-specific observations | Reject: no universal numerical guarantee or default round limit |

Totals: two adoptions, two retains, one functional gap, two rejects. The claim table explains
separate evidence questions; it does not add duplicate candidates to these totals.

## Applied changes and ownership

- `review-pr/SKILL.md`, `references/re-review.md`, and `references/report-format.md`:
  preserve full PR scope while reusing only documented inspection of identical blobs with
  unchanged relevant context. Verify fixes, carry unresolved findings, identify new evidence
  before reopening dismissed findings, and disclose reused coverage. Required freshness and
  check gates remain. The reference runs only for repeat review; initial review stays complete.
- `harden-skill/references/evaluation.md`: conditional review-domain cases add a false-alarm
  and harmful-fix bar to existing evaluation. Unexpected real findings still receive
  independent adjudication. This does not invoke the explicit-only hardening workflow.

A fresh catalog would use these same owners. No extra skill, service, schema, hook or provider
is needed for the procedural change. These edits implement guidance only; they do not close
the hosted-service gap. Maintenance is one small reference, one route and one evaluation
paragraph. Report-format routing makes the repeated-review record recoverable next time.

## Validation

PASS: catalog checker, 43 skills and zero errors; all nine bundled Python suites,
115 tests; whitespace check; Gitleaks directory scan with redacted output.
Changed Markdown links and size limits checked separately. No Node test files match the
workflow's `test_*.mjs` pattern. No new tests for prose. Behavioral comparison, automatic selection,
installed-state checks, live PR review and hosted execution are NOT RUN. To test the changed
procedures, explicitly invoke `/harden-skill skills/review-pr` and
`/harden-skill skills/harden-skill` in Claude Code, or the corresponding `$harden-skill`
invocations in Codex. No quality, speed or cost improvement is measured by this round.

## Process lessons

Browser recovery avoided treating the web reader's 403 as source absence, as in the
[Thorsten round](2026-10-25-thorsten-agent-workflow.md). The existing recovery owner already
covers it, so no duplicate intake rule was added. Early combined tool output was clipped;
required local instructions and adopted-source sections were recovered with bounded reads.
No worker claims needed correction. The initial convergence idea needed narrowing: this
read-only reviewer owns one verdict, not an automatic author/reviewer loop. Round budgets
therefore belong to an authorized surrounding workflow.

## Not done and recheck triggers

Recheck when review objects, governing rules or relevant contracts change. No evidence here
justifies weaker merge protection. Run the paired blind/control evaluation before claiming
better reviewer behavior; include changed-context invalidation and a genuinely fixed prior
finding. Revisit the service gap only for an identified project and authorized trial. Recheck
performance claims only when raw matched operational evidence becomes available. Media and
Cherny's estimate remain outside verified coverage. The initial harvest stopped uncommitted.
The user subsequently authorized review, refinement and merge into main; installation and
hosted trials remain outside scope. Delivery is recorded below.

## Delivery review

Self-review found a routing ambiguity: repeat review must work without prior remote threads.
The route now applies explicitly with or without threads, and complete-blob inspection remains
the default unless the reference's evidence conditions justify reuse. The assessment now
separates source claims from tested extrapolations and gives each rejected candidate its own
row. No required review, freshness, approval or test gate was relaxed.

Delivery requires the catalog checker, all bundled tests, staged secret scan, size and
whitespace checks, and review of the final diff. The delivery PR records the exact head,
check results and merge state. Behavioral evaluation remains NOT RUN.
