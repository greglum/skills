# Greenfield review of all 51 skills

November 4, 2026. Status: assessment complete; recommendations are local, unimplemented
proposals. Source base `4fc370754e709518d3b2e32fe1395fa84d8642e4`, branch
`research/greenfield-catalog-20261104`. The parent integrated three independent research lanes,
three cross-lane reviews, a method review and a separate rebuild challenge.

## Result

Keep 15 owners, refine 30, and consider 6 bounded rebuild pilots. Do not delete, rename,
combine or split public skill entrypoints yet. A fresh catalog should preserve distinct user
outcomes, reuse working tools and native host capabilities, and implement missing repeatable
outputs before adding more procedural rules. Current evidence does not justify a universal
skill framework, a second shared runtime or wholesale replacement by another skills pack.

The complete [51-skill decision table](2026-11-04-greenfield/catalog.md) links individual
Markdown/JSON cards. Every card includes current implementation evidence, a tailored web
query, primary alternatives, a design from zero, a counterargument, preserved contracts and
acceptance checks. [The roadmap](2026-11-04-greenfield/roadmap.md) selects the smallest useful
trials. Counts classify design proposals, not measured skill quality or implementation status.

The six rebuild candidates are app-verifier, codebase-metrics, harden-skill,
extract-documents, motion-film and repurpose-long-video. Rebuild means test a bounded new
implementation path while preserving useful existing machinery. It does not mean replacing
those bundles now. History analysis was narrowed to an extension of its existing adapters;
polish-animations remains a focused coordinator until composition proves simpler and portable.

## Prior delivery is complete

The requested HyperFrames refinements were pushed and merged as
[private PR68](https://github.com/greglum/skills/pull/68). Reviewed head
`83d3d58cee7e46e79afd53c80f07ab2fa7d17b30` passed exact-head local CI and snapshot/commit
secret scans. The guarded squash merge checked base
`6e40beed135ede9497410295ffe57c605e162d87` and merge parent. Result:
`4fc370754e709518d3b2e32fe1395fa84d8642e4`, November 4, 22:24:33 UTC.
[Delivery receipt](2026-11-04-greenfield/delivery-receipt.json).

The old installed checkout retains unrelated unfinished work and was not overwritten or
fast-forwarded. This new evaluation uses an isolated worktree. No assessment commit, push,
public snapshot, installation, provider call, paid generation or destructive cleanup occurred.

## Coverage and method

Three read-only research workers covered 17 disjoint skills each. They inspected all 51
entrypoints, relevant references/tools and pending local patches. They performed 51 tailored
web searches and recorded 105 alternative comparisons against 56 lane source records from
41 distinct pinned GitHub repositories. Shared sources remain one provenance chain. Parent
platform/research references are additional, not independent replications of lane evidence.

Sources include current snapshots through November 4. Commit dates identify snapshots, not
the date every contained skill changed. Search breadth is bounded, not an exhaustive inventory
of every public skill. No claim of a universal latest or best implementation follows from
stars, recent commits, model reputation or apparent feature count. Implementation existence,
rights, runtime quality, native availability and measured effectiveness are distinct.

[Method](2026-11-04-greenfield/method.md), [frozen inventory](2026-11-04-greenfield/inventory.json),
[measurements](2026-11-04-greenfield/measurements.json),
[platform check](2026-11-04-greenfield/platform-and-evidence.md) and
[reviewed author registry](2026-11-04-greenfield-developers.md) preserve those boundaries.
Sources were read, not installed or executed. Unknown licenses and partial source inspection
remain explicit. No upstream code, skill text, media or default model/provider settings copied.

The catalog has 13 explicit-only owners, 19 bundles with non-test scripts and 17 with test
files. Entry documents total 320,573 UTF-8 bytes; tracked bundles total 1,539,875 bytes. Parsed
descriptions total 14,192 characters before host filtering/budgets. These are source inventory
measures, not effective context, use frequency, model tokens, ratings or savings.

## What current alternatives change

Native host capabilities now deserve a direct comparison. Current
[Claude skills documentation](https://code.claude.com/docs/en/skills) describes native
run/verify/recipe and evaluation routes. [Codex review](https://learn.chatgpt.com/docs/code-review?surface=cli)
covers pending, commit and branch scopes. Those overlaps favor smaller adapters, while safe
fixtures, cross-harness contracts, attribution, preserved source and verified end states remain
reasons for local ownership. None of the documented native capabilities was trialed here.

[Sketchy](https://github.com/ddkbs/sketchy/tree/0f45a92b2ee24ee50abb56f4343da479894a970e)
ships ELK-backed layout, while the local graph viewer uses a grid or supplied coordinates and
rejects bad routes. A layout trial could reduce manual repair without losing tracing and
comparison. [Anatomy](https://github.com/wheresryan22/anatomy/tree/1482e8469b0a9e0d8cc18ea2740a01423d29ae80)
has broader geometry/capture/audit machinery than our implemented mechanism example; selected
launcher code also needs adaptation to this Mac's browser policy. Neither source proves better
rendered quality on our tasks.

[Media-production](https://github.com/salomonMuriel/media-production-skills/tree/6ba42845c9d355776fb10091e47ee32e035509fc)
and [Clipify](https://github.com/hadimousavi79/clipify-skill/tree/621855bdc0ea67c40d872ffb8f216f5f10c7bc73)
show concrete QA, crop and caption machinery. The local film bundle has useful extraction and
export helpers, and long-to-short has a selector, but neither is a complete general production
pipeline. Clipify's selected analyzer assumes 30 fps; its crop expressions are not proof of a
general smooth tracker. A complete source-timed clip fixture is a stronger next step than more
prose or an automatic detector dependency.

[MarkItDown](https://github.com/microsoft/markitdown/tree/7482c092d9c0074a89803c9fdb63a969e7fe17fc)
and [Docling](https://github.com/docling-project/docling/tree/e3681a613e1be0dd3019bba61b4dc10b92e6e776)
supply real conversion paths. Their existence does not supply verified page/cell locators or
loss reconciliation. [Warp's review validator](https://github.com/warpdotdev/common-skills/tree/8792394ff1b655e0af451b8fabb68ef0cfcbd208)
shows useful structured-output machinery, but no current repeated consumer justifies building
a shared review engine for this catalog.

External simplicity can lose important contracts. The inspected
[official cleanup command](https://github.com/anthropics/claude-plugins-official/blob/fa4eb54397ee2faccb6940512a19c017cb1337f3/plugins/commit-commands/commands/clean_gone.md)
uses force removal/deletion from remote-gone status; the commit/PR command assumes origin.
Our recovery and exact-destination methods are worth retaining. Structural query templates
and repository-legibility scanners are useful optional collectors, not proof of security,
reachability, runtime readiness or general code quality.

## Greenfield ownership and sequence

Keep source audit, standards review, integration audit and PR/history review distinct. They
answer different questions and have different evidence and authority. Keep animation
construction, diagnosis and independent audit distinct as well. Sharpen conditional modes and
routing before adding more descriptions or making one giant skill with many permissions.

Reuse the existing project manifest, verification record, evaluation case model and source
ledger. Do not create parallel formats to make a new implementation seem complete. Preserve
stable names, explicit invocation, isolated installation, safe failure, original data/assets,
source identity and working tests during any later migration.

First pilots: complete clip export from supplied transcripts/manual crops; document manifest
reconciliation with one installed reader; portable verification records using a native launch
adapter. Later capability trials can test automatic graph layout, one film renderer/QA path,
structural search adapters and requested physical-figure tooling. The numeric-profile redesign
needs a concrete representational failure first. No public split or retirement has enough
selection, usage, caller or task-performance evidence to proceed now.

## Independent review and revisions

Different workers reviewed every lane. The parent checked 11 consequential claims, including
native documentation and primary implementation differences. The separate skeptical pass
challenged whether missing functions truly require a new architecture. Final synthesis reviews
approved the bounded roadmap. [Review resolutions](2026-11-04-greenfield/review-resolutions.md)
link their evidence and corrections.

The review changed history analysis from rebuild/P1 to refine/P2 because its format dispatch
already exists. It changed polish combination to refine now because packaging and maintenance
benefit were unproven. It corrected source-table formatting, five citation end ranges and
tracked-file wording. A supposed pending thumbnail deletion was refuted as base drift;
whole-file adoption would still risk losing newer merged checks.

## Validation and not done

The final [validation receipt](2026-11-04-greenfield/validation.json) records artifact integrity,
source/card/index checks and the catalog gate. Those checks establish packaging and consistency.
No skill code changed. The research proposals do not count as implemented improvements.

NOT RUN: upstream execution, installed/native skill selection, paired skill/no-skill task
experiments, usage-based retirement analysis, live data/provider trials and migration proof.
Existing deterministic tool tests and prior exact-head delivery do not establish incremental
agent benefit. Recheck the chosen release, source rights, host availability, dependency/data
scope and task contract before any pilot. A future implementation should freeze representative
inputs and acceptance before testing; it should retain the present design if replacement adds
cost without improving the requested outcome.

## Process lessons and upkeep

Named alternatives are not equivalent until their actual delivered outcome is traced. One
repository can contain old recipes beside a newer product, and search snippets can repeat
older paper figures. Source/download inventories overstate reading unless inspected sections
are recorded. Line ranges and final decision counts needed a mechanical consistency pass.

Old installed source and current remote main must not be compared as though all differences
were new pending edits. The independent source check caught that false lead. No new permanent
skill rule is added from this assessment; existing source-recheck and ownership rules already
cover it. Proposed procedural changes remain with their owners as cards rather than turning
research incidents into execution instructions.

The research source index and author registry link this report and all reviewed maintainers.
The new evidence stays under the existing private research archive, excluded from public
snapshots. README continues to link portable source notes rather than private records. No
assessment publication or installed-skill change is included in the prior merge authority.
