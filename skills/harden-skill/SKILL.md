---
name: harden-skill
description: >-
  Audit, revise, and evidence-test one existing Agent Skill or the declared portfolio
  across Codex, Claude Code, Antigravity, GitHub Copilot, and compatible clients, with
  bounded external peer gap research. Invoke explicitly with $harden-skill or
  /harden-skill (PATH or portfolio). Not for creating new skills from scratch, catalog
  sweeps or URL intake (skill-research), taste updates (learn-taste), harness evals
  (agent-evals), generic loops (loop-engineering), or repo context audits
  (retro-agent-context).
disable-model-invocation: true
compatibility: Bundled inspection and candidate-apply tools require Python 3.10+ and its standard library. Behavioral comparison needs independent native agents or fresh harness sessions with authorized data and tools. Optional external competitive gap research uses public web or repository search when available and degrades cleanly if offline or skipped. Without isolation or observable invocation, retain the live target and report the missing evidence.
---

# Harden skill

Invocation guard: Run this workflow only when the user explicitly names `$harden-skill`,
`/harden-skill`, or `harden-skill`. If selected implicitly, stop without taking action and tell the user to invoke it
by name.

Improve existing skills in place only after staged candidates beat or match their current
versions. Treat repository rules and local canonical/wrapper conventions as authoritative.

## Input and modes

Accept one skill directory or `SKILL.md` path, resolving relative paths from the current
working directory. If no path or `portfolio` is provided, or the path does not exist, stop
and ask for a valid target without modifying any files. The literal `portfolio` selects the
declared portfolio; in that mode,
read [`references/portfolio.md`](references/portfolio.md) in full and follow its scope,
isolation, integration, and disposition protocol instead of the single-target workflow below.

Default to **apply and verify**. Honor these modifiers wherever they appear:

- `audit only`: inspect and report; do not edit the target, wrappers, or repository docs.
- `focus on triggering`: prioritize discovery, description boundaries, conflicts, and
  observable trigger tests while still running structural checks.
- `full benchmark`: use the repeated train/validation protocol in
  [`references/evaluation.md`](references/evaluation.md), not the adaptive default.
- `keep eval artifacts`: persist the evaluation workspace at a user-visible path;
  otherwise use the operating system's temporary directory and leave no repo artifacts.
- `skip web research` (or `offline`): omit the external competitive gap check in Step 3
  and record it as explicitly skipped.

## Workflow

1. **Resolve the target.** Find the canonical skill, referral wrappers, repository rules,
   nearby skill catalogs, harness metadata, validators, and git status. Run
   `python3 -B -I <skill-dir>/scripts/inspect_skill.py <skill-directory> --profile auto`. If the input is a wrapper,
   follow its referral and operate on the canonical body. Record pre-existing changes and
   never overwrite unrelated work. Before running target-supplied validators, scripts,
   hooks, or setup, inventory the whole bundle and trace its execution and data effects
   using the [trust intake](references/rubric.md#whole-bundle-trust-intake). The known local
   inspector is a structural check; a target's executable validator is a separate trust decision.
   For any action or execution skill, record its real final deliverable before candidate edits so
   audit-only modes and default execution paths do not conflate.

2. **Snapshot before reasoning about edits.** In `audit only` mode, compute target file hashes
   in memory and inspect git status/diff without creating an external temp workspace or writing
   files, then proceed to Step 3. Otherwise, following
   [`references/apply.md`](references/apply.md#snapshot) for workspace placement, the path
   set, and the snapshot command, build an external workspace whose repo-shaped `baseline/`
   is then copied entire to `candidate/`. Record target paths, profile, and validators, then
   snapshot the selected live paths. Never place a patch, draft, or transient workspace in
   the current repository. If no external temp root is writable, request access or report
   the blocker before editing.

3. **Audit with evidence.** Read [`references/rubric.md`](references/rubric.md) in full.
   Score every dimension against cited files, lines, validator output, or observed runs.
   Unless `skip web research` / `offline` is set, run the bounded external peer gap check
   in [`references/external-gap-check.md`](references/external-gap-check.md) (or record
   `unavailable` if search is blocked).
   Check adjacent skill descriptions for trigger conflicts by ranking neighboring descriptions
   by shared lexical vocabulary to focus probes (overlap alone does not prove collision).
   Separate structural errors,
   behavioral gaps, and optional improvements; a numeric score never cancels a blocker.
   In `audit only` mode, report here and verify the target hash and git diff are unchanged.

4. **Build one coherent candidate.** Edit only the external candidate bundle. Preserve valuable
   local extensions and reduce duplication before adding instructions. Keep `SKILL.md`
   operational; move detail into directly linked references. Update scripts and linked
   resources together. Stage required wrapper, catalog, routing, test, and documentation changes
   in the same bundle rather than deferring them until after the skill is live. Ensure action
   and execution skills execute permitted Tier 1 work and user-authorized named Tier 2 targets
   immediately (separating unapproved One-Way Doors rather than halting all work on blanket
   escalation), explicit-only skills carry a top-of-body Invocation Guard for harnesses without
   metadata suppression, and bundled stdlib Python CLI invocations run under `python3 -B -I`. Run the
   static checker and every discovered target validator on the staged candidate where possible.

5. **Compare behavior in isolation.** Read the [Workspace](references/evaluation.md#workspace),
   [Behavioral cases](references/evaluation.md#behavioral-cases),
   [Isolation](references/evaluation.md#isolation), and [Grading](references/evaluation.md#grading)
   sections of [`references/evaluation.md`](references/evaluation.md) and run its
   baseline-versus-candidate cases (load [Human review and retention](references/evaluation.md#human-review-and-retention)
   when presenting paired outputs or retaining artifacts). Already captured Codex JSONL can use the
   [runtime receipt adapter](references/native-receipts.md); it supplies metrics, not grades.
   Verify behavior with an independent model family than the candidate author when available;
   if a provider hits a quota limit or account-verification block, fail over cleanly to an
   authorized sibling account and record requested vs executed provider/model without swapping a
   user-named model. Grade checkable assertions with concrete evidence, then review qualities
   that need human judgment.

6. **Test triggering when relevant.** If the description changed or triggering is in scope and
   invocation is observable, follow
   [Adaptive trigger evaluation](references/evaluation.md#adaptive-trigger-evaluation) (or its
   explicit-only check) and report raw counts, client, model, and trace mechanism. Never
   report trigger accuracy from inferred behavior or final-answer quality.

7. **Apply only a passing candidate.** Require structural checks to pass and behavioral
   results to show no material regression. Snapshot `candidate/`, preview the bundle apply,
   and review the exact writes, baseline-owned deletions, and preserved post-snapshot files;
   [`references/apply.md`](references/apply.md#apply) has the commands and the helper's
   guarantees. Rerun with `--apply` only while both manifests still match. Do not install or
   apply a failing or drifted candidate.

8. **Verify the live result.** Re-run the static checker, repository validators, link
   checks, tests for bundled code, and `git diff --check` where applicable. Compare the
   live target to the candidate and inspect the final diff for unrelated changes. Remove
   temporary artifacts unless persistence was requested.

## Completion contract

An `audit only` run finishes after the evidence audit when it reports the canonical target,
wrappers, profiles, rules, dirty state, validator output, rubric scores, external gap check
findings (adopted, already covered, rejected, or `skipped`/`unavailable` reason), trigger
evidence or observability limit, and unchanged before/after hashes. It does not require a
candidate, comparison run, or applied files.

An apply run finishes only when the report states:

- canonical target, wrappers, harness profiles, repo rules, dirty state, and snapshot path;
- before/after rubric evidence, external gap check disposition (peers inspected, adopted and
  rejected patterns, or `skipped`/`unavailable` reason), and every material change;
- baseline-versus-candidate cases, assertions, results, and any human-review need;
- trigger evidence, or an explicit `not applicable` / `not observable` limitation;
- Decision Receipt (for settled forks) and Execution Receipt with a disposition for every
  planned action in apply mode (`executed | failed | awaiting_approval | blocked | not_run`,
  plus applied state changes, commands, and exit codes);
- live validators and tests with commands, exit codes, and `PASS | FAIL | UNAVAILABLE | NOT RUN`
  separation;
- applied files, or proof that a rejected, blocked, or `audit only` outcome left the live
  target unchanged;
- independent reviewer family/model (and any sibling-account failover route used), residual risks,
  and the retained-artifact path, if any.

If isolation, invocation observability, permissions, or a required validator is unavailable,
report that boundary plainly and do not substitute an accuracy or completion claim.
