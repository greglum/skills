# Skill collection landscape: bounded source assessment

Observed October 27, 2026. This is a read-only sample of five primary repositories,
not an industry census, popularity ranking, runtime trial or recommendation to build
more machinery. No setup, package install, hook, skill or upstream helper was executed.
No catalog, permission, workflow or product code was changed by this lane.

## Result

A focused skill repository is an established packaging pattern in this sample. It can
hold mostly instructions or include task-local scripts, examples and assets. A script
inside one skill does not by itself make the collection an agent platform.

The more useful boundary is ownership: can a person choose one task and understand its
inputs, prerequisites, effects and finish without adopting a repo-wide execution system?
Shared session policy, mandatory workflow stages, persistent runtime state, credentials,
background services and broad model/account integrations move a collection toward a
workflow system or runtime. These are separate dimensions, not a quality ladder.

## Current snapshots

Commit dates below are upstream committer dates. Counts are `SKILL.md` files in the Git
API's recursive tree, not installed skills, working features or a measure of quality.

| Source | Fixed revision | Commit date (UTC) | Entry-point files |
| --- | --- | --- | --- |
| mattpocock/skills | `5beb35b040e3de97e54fa9e386d7e42d15c295c2` | 2026-10-19 15:51 | 38, including in-progress and frozen misc material |
| emilkowalski/skills | `2d228630ba1446365f614a108cb8252f1feda202` | 2026-10-11 13:58 | 15 |
| vercel-labs/agent-skills | `6ec269328bc400712ee225a173a14b6b29128df7` | 2026-10-27 04:16 | 9 |
| anthropics/skills | `dbd4588f9e1033efb41dad4bef2f7947c8993d44` | 2026-10-09 18:45 | 19 bundles plus one template |
| obra/superpowers | `2ce8aa15d05bd57213e6f746f953aafb7ded7a8b` | 2026-10-21 21:00 | 15 |

Each repository's README and complete path tree were inspected. Selected install,
dependency and helper owners were read at that same revision. README coverage was
complete for the shorter collections and targeted to positioning, installation and
runtime boundaries for the larger ones. This does not audit every nested source file,
license or supported host. Recheck these facts when the pinned revision changes.

## Classification

| Collection | Observed shape | Tool and dependency boundary | Adoption and maintenance consequence |
| --- | --- | --- | --- |
| Matt Pocock | Curated, composable engineering/productivity skills with some shared project conventions | Root package is release-maintenance tooling; selected task scripts support a hook or bug-investigation loop, not a general daemon | Choose plugin delivery or editable copied skills; selected engineering flows expect the setup skill's tracker/domain conventions |
| Emil Kowalski | Focused design and motion task knowledge | Indexed tree has Markdown/reference material and no `scripts/`, package manifest or shared runtime; sampled skills direct the agent to implement in the target app | Skill content travels into the existing agent/toolchain; framework/library decisions still belong to the target application |
| Vercel | Vendor skill collection ranging from reference guidance to substantial task-local pipelines | Optimize has its own scripts/libs and authenticated Vercel CLI/platform prerequisites; deploy has external publication effects | A large operational skill can remain a bounded task bundle; installing the collection does not remove account, scope, billing or deployment decisions |
| Anthropic | Self-contained example and document task bundles | Some bundles are prose; others carry scripts, templates, schemas, temporary server helpers or document tooling | Optional task tooling is compatible with skill packaging, but actual helper execution can install dependencies, start processes or modify artifacts |
| Superpowers | Opinionated development workflow framework built from composable skills | SessionStart injects a skill-use policy; process skills sequence brainstorming, plans, implementation and review; visual brainstorming has a local server helper | Installing the framework intentionally changes session behavior. It is a broader commitment than selecting an independent task skill |

## Primary observations

### Matt Pocock: curated skills can have conventions without a runtime

The [README](https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/README.md)
positions the skills as small and composable, and distinguishes automatically updated
plugins from editable copies. The [scope policy](https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/SCOPE.md)
requires observed failures and fit, freezes misc material and rejects another entry point
when existing skills compose the behavior. Those are curation choices, not evidence that
the same restrictions suit every collection.

The [package manifest](https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/package.json)
contains Changesets/version-maintenance commands rather than a shared product server.
The [setup skill](https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/skills/engineering/setup-matt-pocock-skills/SKILL.md)
is a prompted configuration workflow for issue trackers, labels and domain documents.
Some skills therefore share project conventions even though they do not require a daemon.

The [linking script](https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/scripts/link-skills.sh)
labels itself maintainer-only and replaces some existing real destination directories.
It should not be read as a generally safe installer pattern. The examined Git guard is
another per-skill executable: it reads tool input and blocks matching commands. That is
a permission-affecting installation, not passive prose. No hook was installed here.

### Emil Kowalski: a focused knowledge collection

The [README](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/README.md)
provides one installation entry point and a task list for animation, design, performance,
prototyping and native interfaces. The sampled
[animate skill](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/animate/SKILL.md)
and [performance skill](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/animation-performance/SKILL.md)
route judgment and implementation through the agent and the consuming app's tooling.

The tree snapshot contains no per-skill scripts directory, package manifest or shared
runtime service. That supports a prose/reference packaging classification at this revision;
it does not prove that every instruction is correct or every recommended library is
appropriate. Styling and technical prescriptions still need the target project's context.

### Vercel: task-local operational pipelines still fit a collection

The [README](https://github.com/vercel-labs/agent-skills/blob/6ec269328bc400712ee225a173a14b6b29128df7/README.md)
defines optional scripts and references as part of a skill, and offers collection discovery
through per-skill artifacts. Its simple
[web-design-guidelines entry](https://github.com/vercel-labs/agent-skills/blob/6ec269328bc400712ee225a173a14b6b29128df7/skills/web-design-guidelines/SKILL.md)
fetches current guidelines and applies them to requested files.

By contrast, [vercel-optimize](https://github.com/vercel-labs/agent-skills/blob/6ec269328bc400712ee225a173a14b6b29128df7/skills/vercel-optimize/SKILL.md)
requires a linked, scoped project, authenticated CLI, Node and platform observability.
Its [collector](https://github.com/vercel-labs/agent-skills/blob/6ec269328bc400712ee225a173a14b6b29128df7/skills/vercel-optimize/scripts/collect-signals.mjs)
resolves project/account scope and gathers signals through bundle-local modules;
its [gate script](https://github.com/vercel-labs/agent-skills/blob/6ec269328bc400712ee225a173a14b6b29128df7/skills/vercel-optimize/scripts/gate-investigations.mjs)
turns a supplied signal file into bounded investigation candidates. These are tangible
executable mechanisms, but they are attached to one vendor-specific audit outcome.

The [deployment skill](https://github.com/vercel-labs/agent-skills/blob/6ec269328bc400712ee225a173a14b6b29128df7/skills/deploy-to-vercel/SKILL.md)
can link a project, upload or push and trigger deployment. Copying its prose is not
permission for those writes. This sample argues for clear task-local prerequisites and
effects, rather than assuming that all skills are read-only or dependency-free.

### Anthropic: self-contained does not mean prose-only or zero effects

The [README](https://github.com/anthropics/skills/blob/dbd4588f9e1033efb41dad4bef2f7947c8993d44/README.md)
defines skills as instructions, scripts and resources, with each skill in its own folder.
The [marketplace manifest](https://github.com/anthropics/skills/blob/dbd4588f9e1033efb41dad4bef2f7947c8993d44/.claude-plugin/marketplace.json)
groups examples and document bundles into separately installable plugins. This grouping
is a distribution choice, not a shared agent execution daemon.

The [webapp-testing helper](https://github.com/anthropics/skills/blob/dbd4588f9e1033efb41dad4bef2f7947c8993d44/skills/webapp-testing/scripts/with_server.py)
starts explicitly supplied server commands, polls ports, runs a command and terminates
owned process handles. It is task-local lifecycle machinery. The
[artifact initializer](https://github.com/anthropics/skills/blob/dbd4588f9e1033efb41dad4bef2f7947c8993d44/skills/web-artifacts-builder/scripts/init-artifact.sh)
can install a missing package manager and project dependencies. That is a concrete effect
of running that particular skill helper, not a property of merely reading its folder.

Rights also differ within this source: its README calls many examples Apache-2.0 and the
Word, PDF, slides and spreadsheet document skills source-available rather than open source.
Do not infer one blanket redistribution right from the collection's public visibility.
No material is proposed for copying in this assessment.

### Superpowers: workflow policy is the important extra commitment

The [README](https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/README.md)
describes a complete methodology, automatic skill selection and a staged development path.
The [hook manifest](https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/hooks/hooks.json)
and [session-start implementation](https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/hooks/session-start)
show how the skill-use policy is placed into session context. This is materially different
from simply making independently chosen task instructions discoverable.

The [using-superpowers skill](https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/skills/using-superpowers/SKILL.md)
sets a strong default to invoke process skills before work. Its brainstorming
[start-server helper](https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/skills/brainstorming/scripts/start-server.sh)
and server implementation add a session-scoped visual companion, with bind, token,
artifact and process-lifecycle responsibilities. This is not the same scope as gstack's
browser/CLI runtime, but it is more than a passive list of Markdown files.

Host-specific install and update paths add maintenance surfaces. The source inspection
does not establish which host adapter behaves best or whether the workflow improves any
particular model. No framework was installed or exercised.

## Boundary for this repository

The sample supports keeping this repository focused on independently requestable skills,
with clear descriptions, task inputs, expected artifacts, prerequisites and verification.
Existing per-skill code can be compatible with that focus when it is part of the stated
outcome. Its presence alone is not a reason to remove it or turn it into a shared runtime.

An assessment boundary for future decisions:

| Question | Focused task collection | Broader workflow/runtime ownership |
| --- | --- | --- |
| What is selected? | One named task or a small composition | Session-wide process and execution policy |
| What code is necessary? | Task-local transforms/checks using explicit inputs | Shared scheduler, daemon, state store or account bridge |
| What must be installed? | Chosen bundle and declared task prerequisites | Coupled service/process infrastructure |
| What persists? | Task artifacts with clear ownership and cleanup | Cross-session execution state and remote integrations |
| What can be claimed? | Method and evidence for the specific artifact | Runtime lifecycle, security and compatibility guarantees |

These are diagnostic questions, not a new enforced format or implementation plan. A helper
can stay entirely task-local; a prose skill can still impose a broad methodology. Evaluate
its actual ownership and effects rather than classifying by file extension or skill count.

The separate evidence product's parent-verified scope is issue capture, media/annotations,
privacy-safe evidence export, source-bound read-only browser checks and human accept/reject.
Its agent instructions reject a general agent runtime. This lane did not inspect its private
source and sent none of it to external services. If that confirmed ownership remains in
place, this skills repository can explain when to use that product without duplicating its
capture, evidence, review-state or browser-check implementation. That is a product-boundary
assessment, not a proposal to move files or expand either product.

Gstack remains a useful contrasting source because its pinned snapshot supplies browser,
model and persistent operational infrastructure as well as skills. That fact does not imply
this collection should acquire the same machinery. The earlier browser comparison's tool
opportunities are not implementation instructions under the current read-only task.

## Evidence limits and recheck triggers

- The five repositories were chosen for this bounded question; no statistical sample or
  industry-wide consensus was established. Stars were not used as a quality measure.
- Source presence shows packaging and implementation, not executed behavior, comparative
  performance, reliable cleanup, security certification or compatibility on every host.
- Downloaded source remained reference data. Its setup, process or permission instructions
  were not followed. A collection's suggested authority does not supersede this user's rules.
- Changes to a pin, dependency manifest, install owner, hook, service boundary or related
  product contract invalidate the affected observation and call for a fresh targeted check.
- Scope covered README/tree and the cited selected files. Full test corpora, nested licenses,
  every skill and transitive dependency implementation were not audited.
