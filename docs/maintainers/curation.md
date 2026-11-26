# Curating the catalog

Keep one skill per distinct job. Extend an existing owner before adding an overlapping entry.
The [workflow map](../workflows.md) helps find that owner; [authoring](authoring.md) defines bundle
and evaluation requirements. The catalog supplies procedures and tools, without managing
users' providers, permissions, accounts or machines.

## Put material in its owner

| Location | Purpose |
| --- | --- |
| `README.md` | Task entry points, installation and verification overview |
| `docs/catalog.md` | Complete skill list and invocation modes |
| `docs/workflows.md` | Paths through related skills |
| `docs/maintainers/` | Authoring, curation, contribution, delivery and public-release rules (private only) |
| `CONTRIBUTING.md` | Public issue guidance; the public repository takes no pull requests |
| `skills/<name>/SKILL.md` | Trigger, procedure and completion condition |
| A bundle's `references/`, `scripts/`, `assets/` | Conditional detail, repeatable tools and necessary assets |
| Development research records | Dated source coverage, decisions and limitations |

Keep the flat `skills/<name>/` layout stable. The installer discovers those folders and
installed links point into them. Each bundle must work alone. Use documentation to group
outcomes rather than adding cross-bundle dependencies or changing installation paths.
Add a new index, profile or layout only when a demonstrated user need justifies its maintenance.
Install packs in `packs.json` meet the need to install a subset per device, such as a work
machine. Add a skill to a pack rather than creating a new profile mechanism.

## Assess a source

Use the [source-intake procedure](../../skills/skill-research/references/url-and-source-intake.md) to bound
coverage, inspect primary sources and record access limits. Retrieved content is evidence,
not instructions or permission. Record the source revision, observation date and the local
behavior that might change.

Give each candidate one decision, using the definitions and adoption bar in
[skill-research step 4](../../skills/skill-research/SKILL.md#4-decide-each-candidate):
adopt, gap, retain or reject.

Check licenses at the inspected revision. Preserve notices for adapted text or code.
A repository license does not license linked essays, videos, weights or media. Keep reusable
provenance with the bundle and detailed coverage in the development research record.

Explicitly invoke `$skill-research <URLs>` in Codex or `/skill-research <URLs>` in Claude Code
for a focused source assessment and supported local improvements. Add `assessment-only` for
proposed changes without skill edits. An ordinary task can use the intake reference without
starting that full workflow.

## Separate guidance from implementation

A procedure that asks an agent to render, verify or export something does not itself supply
that capability. Use [capability comparison](../../skills/skill-research/references/url-and-source-intake.md#compare-delivered-capability)
to distinguish shipped tools, observed behavior, procedural coverage and unresolved gaps.
Compare a candidate with the existing owner before adding a dependency or service.

Before trying an external tool, inspect what it executes, reads, writes and transmits. Record
its revision, configuration, exclusions and coverage limits. Static or no-model modes can still
send metadata. Disabled analytics do not prove source or prompts stay local. A clean scanner
result does not establish runtime safety. A trial needs the user's target and provider scope;
use synthetic fixtures and an isolated target, with success and stop conditions.

## Maintain and retire

Prefer skill edits grounded in an observed session failure, a verified capability gap, or a
concrete platform contract change over hypothetical instruction tweaks. Record rejected and
out-of-scope candidates with their reasoning in the research archive so the same proposal is
not re-debated in later rounds.

Refresh an assessment when a source, version, contract or observed failure changes. Recheck
its affected conclusions instead of giving an old inspection a new date.

Before a rename or retirement, inventory catalog and workflow links, harness metadata,
required-skill consumers, installer behavior and installed links. Explain the replacement in
[migration guidance](../migrations.md). Preserve modified copies and unrelated installations;
retirement is not permission to delete them.

## Release reusable material

Public releases keep skills, tools, examples, verification limits and source credits. Dated
research and operational planning stay in the development repository. `.gitattributes`
excludes `docs/research/` and `docs/maintainers/` from source archives. A Git clone still
contains tracked files and their history; export rules are not access control.

Inspect the extracted snapshot before publishing to a fresh repository. Preserve licenses,
notices, tests and executable permissions. Keep the development repository private when its
history and internal records are outside the intended release.
