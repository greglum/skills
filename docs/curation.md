# Curate the catalog

Keep one canonical skill per distinct job, with dated research explaining why it changed.
Use [the workflow map](workflows.md) to find an owner and [authoring](authoring.md) to edit it.
The catalog distributes procedures for Claude Code and Codex; it does not manage their
providers, permissions, accounts, or machines.

## Keep packaging stable and navigation flexible

The current flat `skills/<name>/` layout is an installation contract. The installer discovers
those folders, the checker validates their names and local resources, and installed symlinks
point into them. Each folder must work when installed alone. Group outcomes in documentation
without moving those folders or introducing cross-skill resource dependencies. For an
example that adds owners while preserving packaging, see the [PR lifecycle](pr-lifecycle.md).

| Location | Owns | Keep out |
| --- | --- | --- |
| `README.md` | Task entry points, installation and verification overview | Long assessments and duplicate procedures |
| `docs/catalog.md` | Complete alphabetical skill list and invocation modes | Rankings and untested performance claims |
| `docs/workflows.md` | Human navigation by outcome and stage | New execution policy or automatic invocation of explicit skills |
| `docs/authoring.md` | Shared writing, packaging, and evaluation rules | Project recipes and dated source claims |
| `docs/research/sources.md` | Index of dated assessments | A second copy of each assessment |
| `docs/research/developers.md` | Source maintainers, dispositions, and refresh triggers | Popularity rankings or implied endorsement |
| `docs/research/YYYY-MM-DD-topic.md` | Claims, source coverage, decisions, limits, and checks | Undated claims presented as current |
| `skills/<name>/SKILL.md` | Trigger, working procedure, completion condition | Research history and machine configuration |
| A skill's `references/`, `scripts/`, `assets/` | Conditional detail, repeatable operations, necessary output assets | Another skill's canonical implementation |

A fresh catalog would still use self-contained bundles, with navigation by outcome and
separate research history. The proportionate change is to add that navigation now. Physical
category folders would break discovery and links while doing little for selection.

Reconsider a generated index when maintaining the same metadata in several places causes
observed drift. Reconsider install profiles when users have repeated, distinct install sets.
Change the distribution layout only with a concrete consumer and an explicit migration plan.

## Turn a source into a bounded decision

Use the [source-intake procedure](../skills/skill-research/references/source-intake.md) for
link coverage, primary-source checks, and evidence limits. Record the question, observation
date, catalog revision, and unrelated local work before editing.
For blocked X posts or Articles, that reference owns the
[browser recovery sequence](../skills/skill-research/references/source-intake.md#x-post-and-article-recovery).

For each candidate, choose **adopt**, **retain**, **gap**, or **reject**. An adoption names
the owning file and the behavioral difference. A gap names a missing or partial capability,
its responsible owner, acceptance checks and next action. Retain and reject are useful outcomes.

Check licenses at the pinned revision before adapting text or code, and retain required
notices. A repository license does not license linked essays, videos, model weights, or media.
Update the owning procedure, dated report, and indices together. Run the repository's required
checks and report static validity, behavioral evidence, automatic selection, installed state,
and runtime results separately.

The explicit `skill-research` workflow accepts URLs for a focused assessment with independent
web research, or runs a full catalog round without URLs. Use `$skill-research <URLs>` in
Codex or `/skill-research <URLs>` in Claude Code. Add `assessment-only` to keep proposed
skill edits in the report. A focused assessment does not expand into every registry author
and platform. Other tasks can use the intake reference without invoking the explicit skill.

## Evaluate a tool separately from its ideas

Map the proposed tool's compute, development environment, harness, and coordination roles.
Identify what current component it would replace and the specific missing capability. Prefer
an existing extension point or a small owned change when that meets the need.
Use the research workflow's [capability comparison](../skills/skill-research/references/capability-comparison.md)
to distinguish runnable local machinery from guidance. Extend custom skills and bundled tools
when that is the user's goal. Functional advantages remain findings even without comparative
quality or speed measurements.

For a proposed local fork, keep its motivation, upstream commit, patch owner, checks, installed
artifact identity, update method, and rollback target together. An update candidate can be
built and checked separately; replacing the running tool is a distinct action. Do not schedule
upstream rebases or automatic replacements unless requested.

For synchronization or remote control, trace content leaving the machine, destinations,
credentials, retention/deletion, queued replay, and incoming commands. Analytics being off
does not establish that prompts, task files, or working-tree diffs stay local. Disabled capture,
logged-out state, and server-side revocation may have different effects. Record what source
supports and what still needs runtime verification.

Before running a scanner, review its own data transfers and execution boundary. A static
or no-model mode can still send dependency metadata to advisory services. Record the scanner
revision, enabled checks, exclusions and incomplete coverage; a clean result does not establish
runtime safety. Keep the tool revision, inspected configuration and transfer observations in the task record.

Any later pilot should start with synthetic fixtures and an isolated target. Define success,
cost, stop conditions, cleanup, and rollback before connecting a real repository. Compare
accepted outcomes and review burden with the existing workflow; task counts and source
availability alone do not establish value.

## Maintain and retire deliberately

Refresh when a relevant source, installed version, contract, or observed failure changes.
Recheck affected conclusions rather than stamping a new date on an old report. Keep history
dated and update the current owning procedure.

Before renaming or removing a skill, inventory README and workflow links, harness metadata,
references by name, installer behavior, installed symlinks, and any known required-skill
consumers. Explain the replacement and migration. Preserve unrelated installed copies and
local modifications. Never prune them merely to make the catalog look clean.

## Release only the reusable material

The development repository retains dated research and operational records. Source archives
exclude `docs/research/` and `docs/maintainers/` through `.gitattributes`. A Git clone still
contains tracked files and their history; archive exclusions are packaging, not access control.

Public releases keep the reusable skills, tools, examples, verification limits and bundled
source notes. Preserve third-party notices and the distinction between original procedure,
adapted text and linked material. Review the extracted archive before publishing it to a new
repository. Keep a private development repository private rather than changing its visibility
on the assumption that export rules conceal its history.
