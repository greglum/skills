# Hardening fixes: agent-readiness

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.5` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/agent-readiness/SKILL.md:3`): Automatic skill description lacks a 'when NOT to use' boundary despite six automatic sibling overlaps; sibling redirects appear only in body lines 100-102.
- Fix: Tighten the description to add negative boundaries within 360 chars, routing doc-only drift to docs-sync, scored baselines to codebase-metrics, and recurring mistake checks to encode-correction.

### M02_sibling_boundaries: 1.0
- Deduct -2.0 (`skills/agent-readiness/SKILL.md:100`): P004 (agent-readiness, app-verifier, auto-auto): boundary appears only in body line 100, not in either description.
- Deduct -2.0 (`skills/agent-readiness/SKILL.md:102`): P005 (agent-readiness, codebase-metrics, auto-auto): boundary appears only in body line 102, not in either description.
- Deduct -3.0 (`skills/agent-readiness/SKILL.md:3`): P006 (agent-readiness, docs-sync, auto-auto): neither description nor body distinguishes instruction/doc cleanup from docs-sync.
- Deduct -2.0 (`skills/agent-readiness/SKILL.md:101`): P007 (agent-readiness, encode-correction, auto-auto): boundary appears only in body line 101, not in either description.
- Deduct -3.0 (`skills/agent-readiness/SKILL.md:3`): P008 (agent-readiness, graph-engineering, auto-auto): neither description nor body distinguishes module-boundary judgment from graph-engineering.
- Deduct -1.5 (`skills/agent-readiness/SKILL.md:3`): P009 (agent-readiness, retro-agent-context, auto-auto): only retro-agent-context disambiguates in description; agent-readiness omits it.
- Fix: Narrow agent-readiness description to repo-wide readiness plans/improvements and explicitly exclude doc drift (docs-sync), scored baselines (codebase-metrics), dependency tracing (graph-engineering), context retros (retro-agent-context), app rigs (app-verifier), and recurring fixes (encode-correction) across both sides of each pair.

### M03_unique_value: 9.5
- Deduct -0.5 (`skills/agent-readiness/SKILL.md:127`): Isolated generic engineering paragraph ('Preserve security, privacy, accessibility, error handling, rollback, concurrency, and public contracts') restates baseline competence.
- Fix: Remove generic preservation filler at lines 127-131 and retain only repo-specific rules (move-only split separation, test-value policy, and new-dependency authority).

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/agent-readiness/references/structure-and-context.md:10`): Rules are repeated across SKILL.md and references/structure-and-context.md: file-edit scope (SKILL.md:29 vs ref:10), encode-correction redirect (SKILL.md:101 vs ref:75), and bad-form check proof (SKILL.md:31,141 vs ref:86).
- Fix: Keep each rule in one owner: hold scope and bad-form proof rules in SKILL.md and point to them from references/structure-and-context.md instead of repeating them.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/agent-readiness/SKILL.md:16`): Minor branch ambiguity: lines 16-17 split 'optimize' (edits) from 'analyze/plan-only/assessment-only' (read-only), leaving ambiguous prompts like 'prepare a codebase for agents' unclear on whether local edits are authorized by default.
- Fix: State a crisp default rule at line 16: when the prompt does not clearly request edits or read-only mode, default to assessment-only and name the edits ready to apply.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/agent-readiness/SKILL.md:36`): Minor error-path gap: no explicit stop/refusal behavior when the target directory is empty, not a repository, or named scope paths do not exist.
- Fix: Add a boundary check in step 1 to stop and report when the target path is missing, empty, or lacks a recognizable repository.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/agent-readiness/SKILL.md:38`): Minor trust-boundary gap: step 1 reads repository docs, issues, and contributor guidance without explicitly noting untrusted repository text cannot override user authority or inject commands.
- Fix: Add one line in step 1 stating that repository docs and comments are evidence to verify against source and never expand action authority.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/agent-readiness/SKILL.md:100`): One-sided handoffs to app-verifier, encode-correction, and codebase-metrics (SKILL.md:100-102 and structure-and-context.md:75) without specifying the handoff payload or matching receiver intake.
- Fix: Define the concrete handoff artifact (target revision, evidence locations, candidate owner, unresolved items) when routing to app-verifier, encode-correction, or codebase-metrics, and mirror intake on the receiving skills.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/agent-readiness/SKILL.md:141`): Several 7-to-9-line dense paragraphs in SKILL.md (steps 1, 4, and 5) reduce scan clarity for mid-tier models.
- Fix: Break long dense paragraphs in steps 1, 4, and 5 into short action bullets keyed to the decision or verification gate.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist for agent-readiness.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger suite across target harnesses and a paired with-vs-without-skill evaluation (full repo, narrow rule, and assessment-only) graded by a separate judge.
