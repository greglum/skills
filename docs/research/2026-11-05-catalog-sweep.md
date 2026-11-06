# Catalog sweep and tool corrections

November 5, 2026. Private base `93f4db64328fd1e14102656e067ae0be7a4889c7`.
Public comparison base `95e68d1fbc2d663f79af9f9d97360ab17188d6f2`. The parent
selected and integrated changes on `research/catalog-sweep-20261105`.
Three read-only workers and the parent covered 52 catalog owners, with the
November 4 review as the prior baseline. The public main and the private source are
delivered separately. Shared and unrelated worktrees were preserved.

## Coverage and method

- [Creative, UI, and distribution](2026-11-05-catalog-sweep/creative.md), 15 owners.
- [Engineering](2026-11-05-catalog-sweep/engineering.md), 15 owners.
- [Git and review workflows](2026-11-05-catalog-sweep/workflow.md), 15 owners.
- [Remaining owners and platforms](2026-11-05-catalog-sweep/platform.md), seven owners.
- [Known-source pin triage](2026-11-05-catalog-sweep/known-sources.md), 41 default branches,
  seven changed pins, and four additional comparisons in the workflow ledger.
- [Caldo source intake and pin](2026-11-05-untangle-codebase.md), recovered from the
  previous task-owned checkout at the same base.

The per-owner ledgers record primary-source sections, access and rights, compared local
paths, and lane recommendations. The table below records final decisions. Dated source
checks focused on November 4 and 5, with older primary sources where relevant. The
default-branch pass inventories the pinned repositories in scope and does not enumerate
each historical author's other projects. Only original procedures and code entered the
catalog. The broader search and packaging checks do not establish skill benefit.

## Applied changes

| Owner | What changed and why |
| --- | --- |
| repository-cleanup | The native Git inventory checks filter configuration and tracked attributes before status. It withholds affected status, keeps independent evidence, excludes recursive submodule dirtiness from the parent command, and treats missing child evidence as incomplete. Git transports are disabled during the local scan. Tests reproduce direct and child filter execution in controls and check that a partial clone acquires no new packs. |
| global-code-review, guided-review, refresh-worktrees, review-pending-changes, review-pr, review-recent-commits | Gate worktree reads that can execute a configured filter. Prefer committed and index evidence or raw files when applicable. Committed PR and recent-commit review also account for lazy fetching. Remove the contradictory unconditional approval ban while retaining the coverage requirement. |
| extract-documents | Hash regular files only, and open the manifest through the same file guard. Unsupported pipes remain countable. Refuse duplicate JSON keys at parse time. Synthetic CLI tests cover both FIFO entry points and an ambiguous status. |
| app-verifier | Check actual startup and journey targets, including passthrough or fallback traffic. Apply the check to existing launch recipes as well as new ones. |
| postgres-investigate | Account for transaction snapshots, reporting lag, and resets when comparing cumulative statistics across an incident. |
| tune-tests | Attribute parallel wall time to actual worker/shard work, including serial files, setup and retries. |
| create-pr | Reconcile the PR tuple after a nonzero attachment outcome before retrying. Verify missing attachments separately. |
| simplify-code | Use recent history only when ownership is unclear. Confirm that recurring patches reflect the same rule in current code. |
| animate and review-animations | Exercise pause, stop or hide for applicable persistent automatic motion independently of reduced motion. |
| diagram-design | Supply a text equivalent for essential relationships or values that a static diagram summary omits. |
| thumbnail-production | Distinguish recommended export size, A/B downscaling and the separate Shorts upload control. Account eligibility stays unverified until checked. |
| distribution-draft | Refresh the X counting reference from the directly inspected source and keep the unconfirmed platform limits explicit. |
| social-research | Keep distinct platform count definitions and preserve the boundary between a historical cutoff and a later cumulative observation. |
| skill-research | Point exported README credits at a shipped resource. Keep detailed dated reports in the private index. |

20 owners changed and 32 retained their current workflow. The fresh design would still
separate outcomes by authority and deliverable. For example, review guides explain a
change while a PR review issues a verdict. A single release helper or cross-bundle
dependency would make standalone installs less useful. Keep conditional details in their
bundled references. No split, retirement, or installer change passed the adoption bar.

## Gaps and recheck triggers

- An interactive plan renderer and citation checker are observable upstream capabilities.
  Guided-review remains a Markdown reading guide. Revisit only for an actual shareable
  plan brief, a licensed implementation or an original fixture, and accessibility and
  provenance checks.
- An independent native skill comparison runner remains a possible extension to
  harden-skill. The existing receipt importer does not run a harness. Revisit with a
  public fixture, explicit runner and provider scope, and a blinded baseline.
- The earlier graph-layout, collection adapter, geometry and media-orchestration proposals
  remain deferred until a real consumer and acceptance contract exist. Blanket one-pass
  rewriting, global special-case quotas, and provider defaults were rejected.

## Validation and limits

The repository checker, focused cleanup and extraction fixtures, independent source
review and release gates are separate evidence. The focused tests exercised local
program-execution and file-accounting contracts with disposable fixtures. Native
automatic selection, blind skill/no-skill comparisons, live service or database behavior,
account-specific composer access, and destination UI rendering were not run.

The private release gate binds source checks and secret scans to the exact PR head.
The public release ledger owns the final hosted check, public merge and parity receipts.

## Process lessons

Git command flags alone did not prove that status and patch reads were inert. The initial
fixture changed file size and let Git identify dirtiness without hashing. Equal-length
content with a changed timestamp forced the intended filter path. Independent review then
found that looking up attributes could itself fetch an object. Both checks now have
disposable controls. Keeping the evidence separate exposed the failure without treating
every worktree as safe or disposable.

README links also needed checking against the exported file set. A private link passed
the private checker and would have been broken in the public snapshot. The workflow now
keeps those links in the private index and uses shipped provenance for the public reader.
