# Skills refinement and public sync, October 29, 2026

Private starting main: `8bdcf6f36e5339c94155b59eb5d6de7c30bbf640`.
Public starting main: `dd691be3671edd41700eaa342547c333cb50c055`.
The user requested a bounded continuous cleanup/refinement round, then a fresh sync to
`greglum/agent-toolkit`. A later instruction explicitly included reviewing, revising and
merging other open public PRs. PR #6 is preserved and reviewed separately before the new
snapshot PR; no branch takeover or history replacement is part of this batch.

## Scope and working contract

The parent integrates on one isolated maintenance branch. Three independent read-only
scouts examined catalog entry/routing, representative tools and public export/privacy.
Selected fixes get up to two independent review/fix rounds, with no quota of changes.
A fresh catalog would retain independent portable bundles and existing native gates;
no framework, scheduler, provider change or broad skill restructuring is justified here.

Acceptance: committed export rules cannot be changed by local Git attributes; missing
companions are handled before dependent acceptance; existing tests and rendered/media gates
remain intact. Required private gates precede public export; the final public tree must
match the reviewed source snapshot including executable modes and the public-only Check.
No website, installed-link, actual history-store, media/provider or branch-deletion work.

## Inventory and preservation

All 15 registered private worktrees were inventoried for HEAD, dirty/untracked state and
commits ahead of main; missing/prunable paths were recorded, not deleted. Active dirty
`evals-harness` and `magic-context` work stays in its original checkout. Old squash-merged
branch ancestry does not establish unique unfinished work. No original tree, branch, stash
or recovery resource is removed or reset. Draft private PR #41 remains an unadopted prototype.

Public main includes cleanup PRs #3, #4 and #5 since the previous snapshot. The three
repository-cleanup skill/tool/test files match private main byte-for-byte. Their catalog
and workflow entries already exist privately. No public fix needs a new source import.
Public PR #6 contains an earlier film/browser/docs batch; its other changed code mostly
matches private main, whose README/workflow/production guidance has since advanced. Review
its useful batch separately, then export the newer private source rather than overwriting
or force-updating its branch. Recheck open PRs and both main refs before final publication.

## Round 1: located evidence and decisions

- **R1, improve export isolation.** `git archive` reads source `.git/info/attributes` despite
  using committed tree attributes. A synthetic committed prototype exclusion was bypassed
  by an uncommitted override; the old helper then included the prototype. Explicit directory
  guards prevented research/maintainer export, but did not protect every excluded file.
  The helper now archives in a temporary bare shared clone, disables inherited Git config
  and attribute sources, and keeps the committed rules. The source store is never changed.
  A regression covers local info attributes, core attributes, global config and dirty tree rules.
- **R2, refine animate's standalone review path.** A mandatory undeclared companion review
  could block an individual install only after implementation. The skill now uses that
  review when available, otherwise labels its own review and the unavailable companion.
  Existing project gates and normal/repeat/reduced-motion/keyboard app checks remain required.
- **R3, declare clip-export acceptance dependency.** repurpose-long-video already relies on
  motion-film's captions/loudness/export checks. Compatibility and tool inventory now surface
  that requirement before dependent work. Missing guidance leaves selection work usable but
  final export acceptance blocked. No companion installation or weaker media acceptance.
- **Retain inspected tools.** Scout reruns of all 23 newer CLI tests, five installer tests,
  ten checker tests and synthetic paths found no new actionable defect. Graph/DOM collector
  source sampling found no confirmed issue. No speculative refactor or duplicate test added.

## Round 2 and final proof

Independent source/contract review approved R1 after four sync tests and probes for linked
worktrees, detached revisions, borrowed object stores and injected Git configuration. Skill
review approved the two missing-companion walkthroughs without changing the required runtime
checks. PASS: four focused sync tests, 51-skill catalog checker, complete verify.sh, whitespace
and snapshot secret scans. Private exact-head local-ci remains the committed-head gate. Public PRs require their exact-head hosted
checks, independent diff/privacy review and expected-head merge guards. Native selection and
broad skill/control effectiveness comparisons remain NOT RUN; these prose fixes do not
establish general behavioral gains. Media/browser/provider paths are unchanged and unrun.

The full worktree inventory, candidate dispositions, command statuses, PR links, frozen
source/public SHAs and final sync receipt stay in this batch's private task record. No
internal records or private Git history are part of the public snapshot.

## Existing public PR review

PR #6 was reviewed at `8a645514695887157468a6132f78e036ee0dfc13` against
`dd691be3671edd41700eaa342547c333cb50c055`. Independent review covered every changed path,
including both removed maintainer guides; no necessary revision remained. Its normal-priority
full suite, actionlint, whitespace and secret scan passed. Both hosted Check jobs passed on
the exact head, review-thread inventory was complete with zero unresolved threads, and author
and committer metadata used GitHub noreply addresses without assistant trailers.

The authorized guarded squash merge produced `7004422596da41c8bec1ac7ec64c3a7932d09221`,
whose first parent is the reviewed public base. The new snapshot will start from that public
main and preserve its public-only workflow. The original public release checkout stays on its
clean original branch rather than being reset or overwritten.
