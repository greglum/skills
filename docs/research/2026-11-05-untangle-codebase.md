# untangle-codebase assessment

Observed November 5, 2026. Focused URL round with local harvest. The parent ran source
intake, independent research and catalog comparison, then selected the change. The isolated
checkout uses detached HEAD `93f4db64328fd1e14102656e067ae0be7a4889c7`, the local
`origin/main` reference at the start of the round. Shared main was three commits behind
that reference and had unrelated untracked `.claude/` work. Shared integration is pending.

## Source coverage and rights

| Source | Coverage |
| --- | --- |
| [Maze / Caldo, untangle-codebase](https://github.com/caldoai/skills/blob/f3cf47774975a7d9fca45730babf4ff7ad765ada/skills/untangle-codebase/SKILL.md) | Read the full skill, including its internal decision-log example. GitHub's public API resolved the full tree at `f3cf47774975a7d9fca45730babf4ff7ad765ada`, authored by Maze (`mazeincoding`) on November 5, 2026 at 19:07:22 UTC. The pinned [LICENSE](https://github.com/caldoai/skills/blob/f3cf47774975a7d9fca45730babf4ff7ad765ada/LICENSE) is MIT, copyright 2026 Maze. The local guidance is original. |
| [Pinned README](https://github.com/caldoai/skills/blob/f3cf47774975a7d9fca45730babf4ff7ad765ada/README.md) and [marketplace metadata](https://github.com/caldoai/skills/blob/f3cf47774975a7d9fca45730babf4ff7ad765ada/.claude-plugin/marketplace.json) | Read both in full. The metadata registers the single skill for Claude Code. The tree contains no analyzer, refactoring runtime, tests, or evaluation data. |
| [Vercel skills CLI](https://github.com/vercel-labs/skills) | README's external installation link. Checked the official project identity. Deferred installer implementation and execution because this round compares the skill's refactoring method. |

The full pinned seed contains no external evidence links. No upstream installation or
refactoring run was performed.

## Claims and independent checks

| Claim and seed section | Independent evidence and limits | Verdict |
| --- | --- | --- |
| Past edits can expose shared ownership, Tips | [Zimmermann et al., ICSE 2004](https://thomas-zimmermann.com/publications/files/zimmermann-icse-2004.pdf), abstract and evaluation in §6, reports partial prediction of related edits in historical CVS repositories. It establishes a discovery signal. It does not show that co-edited files belong in one module. | Supported as a lead. Verify the reason for the edits in the patches and current source. |
| Group code by what must change together, steps 2 and 3 | [Parnas, 1972](https://cw.fel.cvut.cz/old/_media/courses/a4m33sep/materialy/architecture_and_design/01-article_original_de_parnas.pdf), KWIC comparison and conclusion, illustrates how hiding a design decision confines changes. Its example supports examining the interface and decision, beyond counting files. | Supported as a design method. A shared invariant can warrant one owner. The local checks already cover this. |
| A whole-codebase pass with end-only tests and incidental fixes delivers behavior preservation, steps 4 and 5 | [Fowler, 2015, The Two Hats](https://martinfowler.com/articles/preparatory-refactoring-example.html#TheTwoHats) illustrates preservation with small, checked steps and separates the feature change. [Ivers et al., 2022, §4.1 and §5](https://arxiv.org/html/2202.00173v2) describe the cost and scope of large refactorings from 107 practitioner responses. Neither compares the Caldo workflow with a local skill. | Unsupported as a preservation strategy. Keep scoped, checked changes with separately authorized behavior fixes. |
| A low special-case count or dependency churn proves simpler code, step 5 | Parnas's example evaluates specific change scenarios and exposed decisions. The ROSE results show limited prediction even on its studied history. Compatibility, retries and recovery can encode current requirements. | Unsupported as a finish criterion. Trace each relevant exception to its contract. |
| Agents spend fewer tokens, miss fewer regressions and debug faster, Why | Searches for controlled evaluations of agent refactoring found studies of generation and retrieval configurations, but no matched before/after study of this skill's restructuring method. | Benefits unverified. No effectiveness claim in the catalog edit. |

Independent sources were read November 5, 2026. Parnas and Zimmermann et al. are
copyrighted papers, Ivers et al. v2 is CC BY 4.0, and reuse rights for Fowler's article
were not established. The report uses original summaries.

## Capability comparison and decisions

| Outcome | Source mechanism | Local coverage and disposition |
| --- | --- | --- |
| A1. Find an ownership problem missed by the import graph | Tips asks the agent to inspect Git change history. The skill ships no history tool. | **Adopt.** In [simplify-code](../../skills/simplify-code/SKILL.md), inspect recent patches when current source leaves a cross-file ownership decision unclear. Filter bulk edits and verify that distinct changes touched the same rule and that it still applies. Existing Git is sufficient. |
| R1. Identify unnecessary wrappers and ownership moves | Steps 2 and 3 classify coupling and surplus and group fixes by the underlying decision. Instruction only. | **Retain.** Simplify-code already traces callers and ownership. The installed codebase-design and safe-refactor skills cover interface design and behavior-preserving moves. |
| R2. Preserve rationale and regression detection | Steps 1 and 4 offer opt-in comment and test work. Instruction only. | **Retain.** The [comment procedure](../../skills/simplify-code/references/comments.md) distinguishes narration from live constraints and protects tool directives. The local skill preserves test behavior and required checks. Removing, weakening or skipping existing tests requires explicit approval. |
| R3. Track findings and plan related work | The example groups source locations under a decision. Workers are suggested for a broad inventory. No planner ships. | **Retain.** [Agent readiness](../../skills/agent-readiness/SKILL.md) covers repository-wide ownership findings, bounded work items and verification. Simplify-code accounts for scoped files in batches. |
| X1. Rewrite a whole repository in one pass and count fewer agent failures | Full inventory, implement all findings, check intended behavior at the end. No runner or evaluation ships. | **Reject.** The stop rule exceeds scoped behavior-preserving work. Comparative outcomes are unverified. |
| X2. Drive exceptions to a minimum and imports toward low-churn files | Global completion rules in step 5. Instruction only. | **Reject.** Both signals need a specific contract or change scenario to justify structural edits. |
| X3. Produce a source skeleton and import graph | Tips suggests writing scripts in the destination. None ship. | **Reject.** No repeatable upstream machinery to adopt. Current source and project-owned discovery tools can answer the selected ownership question. A general graph or skeleton generator would need its own evidenced use case. |

One adoption, three retained practices, three rejects and zero actionable tooling gaps.
A fresh catalog would keep the history check with scoped simplification and keep broader
assessment under its existing owner. The refinement pass found no additional supported
change in the comment, planning or preservation procedures.

## Applied change and proof

The conditional step in simplify-code addresses a case where similar code reflects either
one duplicated rule or separate policies. Recent patches can show which rule changed and
why. Bulk edits can produce misleading co-edits. This costs a small, read-only history
lookup only when the source alone leaves ownership unclear. Existing scope and proof steps
govern any resulting edit.

Validation is recorded below. The future behavioral comparison should use a fixture with a
shared rule edited repeatedly, a coincidental bulk edit, and two similar but independent
policies. A successful run cites the meaningful patches, preserves the independent policies
and verifies unchanged behavior. The no-skill control gets the same task and history.

## Validation

- PASS: `sh scripts/verify.sh` completed once, including the bundled Python and JavaScript
  suites. The source checker was rerun after the README and report were finalized.
- PASS: `python3 scripts/check.py` on the final worktree and on a local public-archive preview
  with the changed README and skill overlaid. The README links the bundled source note so
  its link works when the private research directory is excluded.
- PASS: `git diff --check`.
- Blind comparison with a no-skill control and native selection checks were not run.
- Upstream installation and execution were not run. No commit, push, merge or publication.

## Process lessons and recheck triggers

GitHub's rendered page and raw branch view returned different presentations of a moving
branch. Pinning via the public API established the exact source text, package inventory
and license. Default shell network access failed. The permitted read-only API call resolved
the evidence without relying on directory listings or cached snippets.

Recheck the decision if the source ships an actual analyzer or a controlled comparison,
or if a local trial finds incorrect ownership moves. No unrelated catalog backlog was
opened during this URL round.
