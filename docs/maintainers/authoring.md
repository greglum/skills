# Authoring skills

A skill supplies working knowledge a capable agent would otherwise lack. Start with the
[workflow map](../workflows.md) and extend an existing owner when it already handles the job.
Use [curation](curation.md) to assess sources and [verification](../verification.md) to run checks.
See [contributing](contributing.md) for private catalog submission rules, [local delivery](local-delivery.md)
for `local-ci` and merge guards, and [routine sync](routine-sync.md) plus the
[release ledger](releases.md) for public snapshots.
For a full audit and behavioral comparison, explicitly invoke `/harden-skill <path>` in
Claude Code or `$harden-skill <path>` in Codex.

## Choose the boundary

Keep one skill per coherent, independently requestable outcome. A neighboring pipeline stage
can deserve its own skill when its trigger, inputs, final artifact and proof differ, and it
can finish without loading the other stage. Shared subject matter alone does not settle ownership.
Use a conditional reference for a format, engine, stack or permission mode of the same job.
Do not split only because a file is long or because a workflow has several steps.

Before extracting, name the handoff and canonical owner. Move the procedure instead of copying
it, repair callers and discovery text, preserve invocation and action boundaries, and check
single-bundle installation. Added descriptions consume discovery context; a cleaner split
is not a measured speed, cost or selection improvement. Record the evidence and migration.

## Write the procedure

- Put the job and its distinct use cases in `description`, front-loading the core job in the
  opening ~60 characters so hosts that truncate long descriptions (such as Hermes) keep the
  trigger identity intact. Selection guidance hidden in the body arrives too late. Spend the
  remaining characters on the closest confusable sibling: say what the skill is not for and
  name that sibling. Wrong selection between near neighbors costs more than a longer listing.
  Keep descriptions within the catalog's 360-character automatic or 600-character
  explicit-only budget; passing the budget does not prove native selection.
- Use ordered steps, concrete decisions and a checkable finish. Preserve a material finding
  as soon as it is known; a staged output format must not delay its disclosure.
- Keep the execution path in `SKILL.md` and keep `SKILL.md` at or under 20,000 characters
  (enforced by `scripts/check.py`, because Claude Code truncates re-attached `SKILL.md` files
  at 20,000 characters after compaction). Load long rubrics, variants and schemas from linked
  `references/` only when needed, and keep single-bundle file counts compact (Claude Desktop
  enforces a 200-file ZIP upload cap). Put repeatable operations in `scripts/`.
- Ship what a capable model cannot regenerate on demand: a checker, a simulator, a fixture
  that must fail on the defect, or a fixed evaluator. A tour of a library's API is usually a
  no-op. Prove each script with a planted-defect fixture its tests catch.
- Keep version-specific facts (product names, function limits, library versions, rule
  values) in a dated reference with the observation date, the version checked and a recheck
  trigger, not in the `SKILL.md` body.
- A rule that must hold on every task belongs in a hook or always-loaded instructions, not a
  skill that may not be selected.
- Keep each rule in one owner. Move a skipped instruction to the step that needs it instead
  of duplicating it. Before adding a rule, confirm the skill loaded and the rule was reached.
- Use examples to explain the symptom and the evidence that exposes it. Keep incident history
  and project-specific commands with their project or research record.
- Write short sentences in plain English. Avoid em dashes and inflated claims. Cut text that
  would not change a decision, action or acceptance check.
- Preserve the user's task and repository rules. A skill does not authorize commits, pushes,
  merges, spending, provider calls, data deletion or test removal.

## Keep the bundle portable

Each `skills/<name>/` folder must work when installed alone. Keep linked resources inside that
folder. Load a reference at the step that uses it. State required tools and an honest fallback
for optional tools in `compatibility`, within its 500-character limit. Avoid hidden installs,
credential setup, hooks or permission grants.

Inherit the user's harness, model and effort settings. Global skills omit Claude Code's
`model` and `effort` overrides. Keep trigger text in `description`; Codex and Antigravity do not use Claude's
`when_to_use`. Describe required capabilities rather than named worker types or a second
provider. Report what remains unverified when a capability is unavailable.

Read the destination repository's instructions, versions, design system and required gates.
A portable method discovers local owners; it does not impose another project's stack, paths
or deployment process. Keep canonical project prompts and generated projections in their owner.
Validate an extracted project method on a different stack or fixture before enabling it broadly.

An explicit-only skill carries both:

- `disable-model-invocation: true` in `SKILL.md` for Claude Code.
- `policy.allow_implicit_invocation: false` in `agents/openai.yaml` for Codex.

The checker enforces that pair. Metadata controls selection, while task authority comes from
the user. Claude Code `allowed-tools` is a permission grant for the invocation turn, not an
exclusive allowlist or a read-only boundary. Omit tool grants when the skill does not need them.

Before adding a name, check project, installed, vendor and harness-bundled skills for collisions.
A personal skill may shadow a project skill. Use a distinct name or preserve the specialized
project owner. Treat renaming and removal as breaking changes; update callers, catalog entries
and [migration guidance](../migrations.md) together. A consumer may require the old name before
inference begins. Explicit-only workflows must remain explicitly invoked.

This catalog targets Claude Code, Codex, and Antigravity (via opt-in `install.py --harness antigravity`).
Antigravity documents only `name` and `description` frontmatter and has no explicit-only suppression key,
so keep Antigravity installs curated to skills you intend it to load. Other upload formats may accept fewer
frontmatter fields and may not preserve invocation controls. Validate a separately packaged copy against
its destination before distributing it; do not silently weaken an explicit-only contract.

Platform packaging notes (observed 2026-11-26; recheck before shipping marketplace or plugin manifests):
the Agent Skills open specification moved to the Agentic AI Foundation under LF Projects, LLC on
2026-11-04 (`agentskills/agentskills` `83021e2be457`); Codex reads `.claude-plugin/marketplace.json`
when packaging multi-skill marketplaces; ChatGPT Workspace Marketplace requires `interface.display_name`
and `interface.short_description` whenever `agents/openai.yaml` is present (if this catalog targets
ChatGPT Workspace distribution, add those fields to explicit-only bundles); and Antigravity plugin
distributions use `.antigravity-plugin/plugin.json` while loose skill folders still use `SKILL.md`.

## Compose skills

- Prefer several single-job skills to one broad skill, and prune near-duplicates before adding
  more. Do not mix an automatic mode and an explicit-only mode in one automatic skill.
- An orchestrator or router owns no evidence. It names its children by heading anchor, not
  step number, and never needs to invoke an explicit-only skill; it tells the user to run one.
- List companion skills in `packs.json` under `companions`. Each bundle still works installed
  alone: at the step that uses a companion, it checks that the companion is available, and
  otherwise names it and reports that step as not run.
- A handoff is two-sided: the sender names the receiving skill and the receiver names the
  input it accepts (source revision, artifact path, finding ID, evidence, unresolved items).
- Add every new skill to at least one pack in `packs.json`, so a device can install a subset.
- Register a file copied across bundles in the shared-copy test. The test also fails when two
  same-named files look like a copy that has drifted; make them match or rename one.

## Evaluating

Run `sh scripts/verify.sh`, then test the behavior the skill must preserve or prevent. Examples
include an audit that stays read-only, a review that follows the destination's rules, a
preserved modified file, or an export that matches its preview.

For a behavioral comparison, use fresh runs with and without the skill on the same input.
Keep the expected result and other runs' answers out of their prompts. A separate judge who
did not author the candidate grades end artifacts against stated assertions. If that judge
is unavailable, report the comparison as incomplete. Check the judge against known-good and
empty results. Rerun every comparison case after an edit, repeat uncertain cases and separate
skill defects from fixture defects. Include the intended smaller model when applicable and
authorized. A fixture that directly states the lesson cannot test whether the skill adds it.

Record the source revision, model, harness, input, assertions, results and unrun dimensions.
See [harness-trial-20261104.md](harness-trial-20261104.md) for the November 4 harness-trial record backing the verification doc.
A static pass establishes structure. A supplied-skill run establishes behavior on that case.
Automatic selection needs an invocation trace from the target harness. A good answer alone
proves neither selection nor a general quality, speed or cost improvement. Preserve guards,
scope words and quantifiers during a condensing edit, then recheck affected behavior.

### Close the loop after real runs

Real-repo runs across distinct stacks expose bundle edge cases (missing flags, path friction,
framework assumptions) that static fixtures miss. Keep cross-skill extraction methodology in one
owner ([learn-taste](../../skills/learn-taste/SKILL.md) and
[skill refinement](../../skills/learn-taste/references/skill-refinement.md)) rather than copying
capture checklists into every bundle. Complex multi-stack skills may add a one-line post-run
handoff to `learn-taste`, encode any deterministic checker gap as a script fix plus planted-defect
test, and require explicit authorization before editing installed catalog skills.

## Record sources

For adopted material, record the upstream URL, observation date, verified immutable revision,
license, adopted idea, local departure and recheck trigger. Preserve copyright and license
notices when adapting text or code. Public access alone does not permit redistribution.
Keep linked media, models and services under their own terms.

GitHub CLI and Vercel's global skill lock use `skillFolderHash`, the skill folder's Git tree
SHA. Several commits can share that tree. Vercel's project lock records `computedHash` for
the installed files and may also record the source commit.
Use the explicitly invoked `skill-research` workflow for a source assessment; it creates or
updates dated reports and indices in the development catalog. Keep reusable source notes
inside the affected bundle so a public install does not depend on that research archive.

## Skills that coordinate workers

Keep one parent responsible for scope, integration and verification. Give each worker an
independent question, original evidence and explicit file ownership. Treat worker claims as
leads until checked against the source. Do not turn agreement into proof.

Keep resumable progress in the task's existing record. Track source identity, unresolved
findings, decisions left open by the brief and the next action. Protect shared writes with a
stable key and the revision read. On conflict, reread and retry once; stop on a second conflict.
A progress record or generated plan never expands action authority.
