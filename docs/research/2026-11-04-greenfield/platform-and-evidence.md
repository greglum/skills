# Platform changes and evidence limits

Observed November 4, 2026. This is a primary-documentation check, not a trial of the installed
Claude Code or Codex versions. Living pages can change; recheck before implementing adapters.
No harness, model, provider, settings or installed skills were changed.

## Native features change the build-versus-buy question

[Claude Code skills documentation](https://code.claude.com/docs/en/skills), sections Run and
verify your app, Find unused skills, and Evaluate and iterate, documents native app launch,
verification and project-recipe generation. It also describes skill-use reporting and two
evaluation routes with different formats. These are credible alternatives to duplicating
Claude-specific orchestration. They do not supply a portable Codex contract or prove local
availability. Preserve the catalog's authority, synthetic-data and verification boundaries.
A future app-verifier design should test the native route as an adapter before building a
second runner. A future harden-skill design should retain its protocol while considering
native execution adapters, rather than assuming its own executor is always needed.

[Official Codex review documentation](https://learn.chatgpt.com/docs/code-review?surface=cli)
and the [CLI overview](https://learn.chatgpt.com/docs/codex/cli) document native review against
uncommitted work, a commit or a base branch. That overlaps with scope-selection portions of
the three custom local review entrypoints. It does not establish parity for bot/thread
resolution, exact-head delivery, independent standards, contributor attribution or repeated
review history. The Greenfield question is which missing contracts justify custom wrappers.
The next experiment should compare both routes on the same dirty/committed/branch fixtures,
including untracked files and baseline defects, before consolidating anything.

## Packaging should follow actual invocation behavior

[OpenAI's current skills guide](https://developers.openai.com/codex/skills) describes metadata
first, body-on-selection loading, a budget for the initial list, and optional explicit-only
policy in openai.yaml. It recommends focused jobs and supports symlinked local skills.
[Claude's guide](https://code.claude.com/docs/en/skills) describes different listing and
explicit-invocation behavior. Do not infer an identical context cost or collision model across
the two harnesses. A 51-skill source inventory does not establish how much is loaded in this
session. Measure effective listings and task routing before changing budgets or retiring names.

The [Agent Skills specification](https://agentskills.io/specification), sections Progressive
disclosure and File references, supports focused entry documents and on-demand resources.
Those mechanisms already exist locally. File length alone is not a reason to introduce more
skills. A split earns an independent trigger, input, output and completion check; implementation
modules can remain within one installable bundle. Standalone installability is a catalog
contract, so a shared runtime/library would need a real consumer need and migration proof.
A core skill with sibling-only references would break the current installation model.

## Current papers point to task-level evaluation, not a universal ranking

[SkillsBench v4](https://arxiv.org/abs/2602.12670v4), revised June 14, 2026, reports aggregate
benefits from curated skills on its domain task set. [SWE-Skills-Bench v2](https://arxiv.org/abs/2603.15401v2),
revised October 27, reports mostly nonsignificant effects on its software-engineering skill
set, including harmful template anchoring. These are different tasks, agents, conditions and
analyses. Their abstracts do not establish which of our skills helps or how much. Read only
the current abstracts and version metadata for this synthesis; full experimental artifacts
and comparability were not audited. Older search snippets used different headline figures,
so no numerical result is imported into a local score or ranking.

The practical consequence is a test queue: use native/base-model controls on complete tasks,
then check added failure detection, output correctness, repair effort, time and token/usage
basis. Keep automatic selection separate from supplied-skill task performance. A new workflow
that only adds generic instructions can be a no-op; a shipped script can still fail to help.
No replacement is accepted on popularity, source size, a single sample, or worker consensus.

## Greenfield design constraints

Start from the user outcome and needed artifact. Preserve demonstrated tools while reconsidering
the instruction wrapper. For every proposed split or merge, trace exact inputs and authority
across handoffs. Keep a readable entry path even when internals become modular. Prefer a
narrow tested adapter to a universal skill framework, dependency graph, registry service or
code generator introduced solely to deduplicate prose. A migration is valuable only if the
result is easier to select, execute, verify or maintain on real tasks.

This round has no native selection trials, paired model experiments, usage-based retirement
proof, provider execution or upstream runtime validation. Structural recommendations remain
proposals with acceptance checks. Documentation existence and static implementation evidence
are recorded independently from measured effectiveness.
