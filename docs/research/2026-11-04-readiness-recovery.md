# Readiness recovery from a concurrent branch

November 4, 2026. Source commit `d5c213ea88dc614612358c71b0561672f9834ac6`,
branch `cc/toolkit-readiness-20261104`. Recovery base:
`7c4ca247af6efa21891f3e7f38338a8302135bf0`.
The source branch advanced after the cleanup inventory. Its owner checkout was preserved;
this recovery was prepared separately. Commit, push, installation and publication were not
part of this local recovery step.

## Adopted

- `scripts/check.py`: fail clearly before unsupported-Python imports and require agreement
  between catalog names and skill folders. This checks navigation consistency, not native
  skill selection. Current source has 52 names and 52 catalog rows.
- `scripts/test_check.py`: extend the existing validator suite for missing and orphan rows.
- `scripts/install.py`: point unknown-name errors to the catalog.
- `README.md`: explain link-based updates, explicit selection and stale-link handling; add
  troubleshooting. A conflict protects that particular copy, while other selected skills
  may already have changed. Python guidance is conditional on the actual installed version.
- `docs/verification.md`: state the new catalog-name gate's actual boundary.
- `docs/maintainers/releases.md` and `routine-sync.md`: keep a private, revision-bound delivery
  ledger with source-bound checks and explicit missing preview evidence.
- Diagram and fit-surface browser references: distinguish an authorized browser download
  from an already installed prerequisite.
- Animation discovery: give the exact by-name invocation for each harness.
- Repository cleanup: use the actual `refresh-worktrees` owner name.
- System anatomy: make externally available design skills optional; their absence does not
  block direct work. Newer main changes, including native Swift and fit-surface interaction
  continuity, are preserved.

## Claims retained as historical leads

The donor's proposed harness table reports four skills tried on a 51-skill snapshot using
Claude Code 2.1.312 and Codex 0.165.0. It also reports minimum-version runs, description-only
selection trials and a failed Chromium startup in a sandboxed Codex run. Original execution
receipts were not available to this recovery. These claims were not copied into public
verification guidance. They do not test the newer 52-skill source or establish a general
sandbox limitation. Recheck raw prompts, invocation traces, output artifacts, outside-script
assertions, versions, errors and source identities before accepting a dated trial record.

The donor also proposes public `greglum/agent-toolkit` PR 10, public head prefix `ef7613c`,
private source `f511a82` from `greglum/skills` PR 69, hosted-check success and an empty preview
of 354 files. The first live PR read failed. The integrator then supplied fresh GitHub metadata confirming
public merge `ef7613cab8f912ea09dd737ef654d844088c56ef`, private merge
`f511a82e13397e38c1d1d27701c7b8d1bbf147c5` and two successful Check runs on public PR head
`993fd75f1ad128a35b7b11ee24db0b47cdf11fd0`. Those IDs and check results are verified;
the source-to-public-snapshot mapping remains donor-reported, with source equivalence not
reverified. The ledger preserves that distinction and marks the original 354-file empty
preview NOT RECREATED. An exact-source/public-head preview remains unverified. Recheck original heads rather than relabeling a later release as the same
observation.

The donor's startup anecdote was omitted from the fit-surface core procedure and
getting-started example. Existing procedures already require explicit rendering blockers,
source-only limits and preservation of task authority. No additional runtime restriction
was inferred from one unverified failure.

## Validation and remaining proof

The focused validator tests and catalog check passed locally. The new name extractor matched
all 52 current skill names with no missing or orphan rows. Full final validation is bound
to the delivery receipt; this report does not substitute for its command exit statuses.
The old-Python entrypoint check, when available, tests the diagnostic only. No package or
runtime installation is needed for this recovery.

Harness trial reproduction, original trial-receipt review, browser startup reproduction,
public release verification, installation and blind no-skill comparison remain separate.
No claimed skill benefit or selection reliability was established by these source edits.
