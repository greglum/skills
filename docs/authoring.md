# Authoring skills

A skill holds the working knowledge a capable agent would otherwise lack: our process, our
constraints, and the mistakes worth avoiding. Aim for the same steps every run, not the same
output. Cut every line that would not change what the agent does. For a full audit and a before/after behavioral test, run `/harden-skill <path>` in Claude Code or `$harden-skill <path>` in Codex.

## Rules

Use [the workflow map](workflows.md) to find an existing owner before adding a skill.
[Curation](curation.md) defines source intake, knowledge ownership, and layout changes.

1. **The description triggers.** A harness uses the skill's name and description for initial
   selection. Front-load the job and its distinct use cases. Codex can shorten descriptions
   or omit entries within its metadata budget; a length pass does not prove full disclosure.
   Selection guidance hidden in the body arrives too late.
2. **Procedures, not essays.** Imperative steps and decision points. When the job has a fixed
   form, such as an interview or a staged review, write the workflow in that form.
3. **Every step ends on a checkable completion criterion**, exhaustive where it matters ("every
   changed caller accounted for", not "list the changes"). When a skill exists to deliver one
   final artifact, that artifact alone marks it finished.
4. **Order governs presentation, never disclosure.** A staged skill says so, or the agent sits
   on an early finding the user needs now.
5. **Progressive disclosure.** `SKILL.md` carries the execution path; long rubrics, variants,
   and schemas go in `references/`, loaded only when a step links to them. Fragile
   repeatable operations go in `scripts/`.
6. **Leading words.** One compact concept the model already knows (tracer bullet, fog of war,
   red) replaces a sentence of restatement and anchors the same behavior every run. A weak cue
   is fixed with a stronger word, not more sentences.
7. **Examples teach the problem.** Describe the symptom and how it was spotted, and stop. A
   prescribed fix ages quickly and gets reused where it does not belong.
8. **Separate a reusable method from a project recipe.** Judgment skills discover the current
   owners and conventions. A project recipe can name paths and commands when that stable
   local knowledge is its purpose. Keep incident history and source snapshots in dated
   evidence, not the execution path. `scripts/check.py` rejects machine-specific home paths.
9. **Skill text never widens authority.** A skill cannot authorize commits, pushes, merges,
   spending, other model providers, or deleting tests. It can say when to stop and ask.
10. **Plain English.** Short sentences, no em dashes in original prose, no inflated words.
    `scripts/check.py` enforces the em-dash rule and a description budget: 360 characters for
    a model-invoked skill, 600 for an explicit-only one. Every automatic description is paid
    for in every session's context.

## Choose the skill boundary

Keep one skill per coherent, independently requestable outcome. A neighboring pipeline stage
can deserve its own skill when its trigger, inputs, final artifact and proof differ, and it
can finish without loading the other stage. Shared subject matter alone does not settle ownership.
Use a conditional reference for a format, engine, stack or permission mode of the same job.
Do not split only because a file is long or because a workflow has several steps.

Before extracting, name the handoff and canonical owner. Move the procedure instead of copying
it, repair callers and discovery text, preserve invocation and action boundaries, and check
single-bundle installation. Added descriptions consume discovery context; a cleaner split
is not a measured speed, cost or selection improvement. Record the evidence and migration.

## Failure modes

Before adding a rule, ask whether it would exist without the case that prompted it. If not,
it is a war story; fix the general cause or leave it in dated evidence. A length pass keeps
"use X instead" routes to sibling skills: they are cheap, and removing them causes misrouting.

Before adding text to a misbehaving skill, confirm the skill loaded and the rule was reached.
Move a skipped rule to where it will be read instead of duplicating it.

When a skill misbehaves, name which of these it is before adding text: premature completion, stage
compression, several finish lines, embargo, lucky pass, duplication, sediment, war story,
implementation index, sprawl, and no-op lines. `harden-skill/references/rubric.md` defines
embargo, stage compression, several finish lines, war story, implementation index, and no-op
lines; its `evaluation.md` defines lucky pass. The rest:

- **Premature completion:** the agent reports done before the checkable criterion is met.
- **Duplication:** one rule lives in two places, in one skill or across skills, and drifts.
- **Sediment:** history, provenance, or a past incident sits in the execution path.
- **Sprawl:** a step grows too long to hold at once, or a skill absorbs a neighbor's job.

## Evaluating

Run the target skill blind: a fresh agent sees only the input, never the expected outcome or
why it is being tested. A separate judge grades the artifact against a bar stated as the
outcome plus the smells, not a parts list. Re-run borderline cases and report a pass rate.
Classify each failure as a skill defect or a bad case before editing, and re-run every case
after an edit. Where a skill will run on a smaller model, test it there.

Test the failure the skill must prevent: an audit that writes, an invented runtime claim,
a review that imposes another project's conventions, a destructive operation against an
unnamed target, or a render whose preview disagrees with export. A static pass proves structure.
A supplied-skill run proves behavior on that case. Automatic selection needs an invocation
trace from the target harness; a good answer alone does not prove the skill loaded. Record the
model, harness, source version, input, assertions, results, and unrun dimensions. A shorter skill
or a small fixture pass is not evidence of token savings or production quality.

Pair every case with a no-skill control on the same input. A judge grades end states, not
reports, after passing a known-good answer and failing an empty one. In twelve recorded
rounds, controls found the same
defects as skill runs. Skills earned their place on scope, preservation, safe destructive
actions, and delivering the requested artifact. When a control does something unprompted,
cut that text from the skill. Keep a rule only if a control missed it or a miss is a mandatory
failure. A condensing edit keeps every guard, scope word, and quantifier it touches. A fixture whose own rules state the skill's lesson cannot measure that lesson.

## Portable execution and distribution

- Inherit the user's harness, model, and effort settings. A global skill omits Claude Code's
  `model` and `effort` fields, which override the user's choice for that turn. Keep trigger
  text in `description`; Codex never sees Claude's `when_to_use`. Describe capabilities instead of
  requiring named agents or a second provider. Use the available equivalent for shell, file,
  browser, and task tools. If a capability is missing, report what remains unverified.
- Read the destination repository's instructions, version metadata, design system, and required
  gates before applying a general method. A global skill must not impose one product's stack, paths,
  style rules, or deployment process on another application.
- Keep linked resources inside the skill's own folder so a single-skill install is complete.
  Load references at the step that needs them. Document material prerequisites in the standard
  `compatibility` field; avoid hidden installs, credential setup, hooks, and permission grants.
  Keep compatibility within 500 characters and state an honest fallback for optional tools.
- An explicit-only skill carries `disable-model-invocation: true` for Claude Code and
  `policy.allow_implicit_invocation: false` in `agents/openai.yaml` for Codex. The catalog checker
  checks this pair. Metadata affects selection; task authority still comes from the user.
  Claude Code `allowed-tools` preapproves tools for that invocation turn; it is not an exclusive
  allowlist or a read-only boundary. `disallowed-tools` also lapses after that turn. Omit both
  when no specific permission grant is needed.
- Before adding a global name, check project skills and installed vendors for collisions. Claude
  Code personal skills can shadow project skills; Codex can expose both names. Retain a
  specialized project owner or use a distinct name instead of silently replacing it. Check the
  harness's bundled skills too: Claude Code ships names such as `code-review`, `review`,
  `verify`, `simplify`, `debug`, `loop`, `batch`, and `claude-api`. Refer to another review by
  what it does, not by a name that can resolve to a bundled skill.
- Treat renaming or removing a skill as a breaking change. Codex 0.162.0 and later let an
  environment list required skills, and a turn fails before inference when one is missing.
  Record the rename in the round report so installers and users can follow it.
- Claude Code accepts our extra frontmatter, but claude.ai uploads, the Skills API, and
  `package_skill.py` accept only `name`, `description`, `license`, `compatibility`,
  `metadata`, and `allowed-tools`; any other key, such as `disable-model-invocation`, fails
  the upload. An uploaded copy of an explicit-only skill needs those keys removed, and then
  only a body invocation guard, as in `harden-skill`, keeps it explicit.
- When one skill must run another, name the skill to invoke, one per call. Never route
  through an explicit-only skill; tell the user to invoke it.
- The `skill-research` skill runs a full research round. It keeps a registry of the authors
  we draw on and dated round reports in `docs/research/`; update the registry in the same
  change as a new review.
- Record upstream URLs, the observed date, an immutable source revision where verified,
  license, adopted idea, local departure, and recheck trigger. A `skillFolderHash` from a skills
  installer is the folder's Git tree hash, not a commit; find the commit whose
  `git rev-parse <commit>:<folder>` equals it. Public access alone grants no license
  to redistribute text or code. Preserve notices when adapting licensed material.

Harvest a project workflow by separating its reusable invariant from its local adapter. Keep
canonical project prompts and generated projections in their owner; a global extraction should
not create a second copy of that project's commands or authority. Validate the extraction on a
different stack or fixture before enabling it broadly. Reuse an installed skill when it already
owns the behavior instead of adding another catalog entry.

## Skills that orchestrate workers

- The parent binds scope, splits the work, and owns integration; workers do the domain work.
- Give each worker one self-contained question, the original source or problem text, and the
  files it owns. Never hand it another worker's answer or the parent's summary as evidence.
- A claimed result counts only after an independent recheck against the original evidence.
  A claim no verifier could check is unverified, not refuted.
- Decide verdicts and escalation by a stated rule or script, not by the parent's mood.
- Keep state in a file so an interrupted run can resume without repeating finished work.
- A write to shared state names the revision it read and carries a stable key, so a retry
  cannot apply twice. On a conflict, re-read and retry once; on a second, stop and ask.

## Artifacts our implementing skills produce

- **Choices ledger:** when an agent implements from a spec or issue, it reports every decision
  it made where the source was silent, each with a confidence, least confident first. This is
  a report for the human, never permission to adopt a provisional call.
- **Decision budget:** a spec or ticket names the freedoms it leaves to the implementer. Any
  choice outside that list means the spec is incomplete; raise it rather than settle it.
