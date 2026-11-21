# Hardening fixes: delete-first

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.469` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/delete-first/SKILL.md:14`): Key trigger boundaries (do not run during ordinary feature/bug work; whole-repo sweeps require an explicit or scheduled request) are hidden in the body rather than stated in frontmatter description.
- Fix: State the touched-scope vs explicit-request whole-repo boundary and non-feature-work restriction directly in frontmatter description (or split whole-repo sweeps into an explicit-only skill).

### M02_sibling_boundaries: 1.0
- Deduct -3.0 (`skills/delete-first/SKILL.md:3`): Auto-auto overlap P022 with audit-ai-code: neither description nor body distinguishes overbuilt-layer/indirection audits between the two skills.
- Deduct -3.0 (`skills/delete-first/SKILL.md:3`): Auto-auto overlap P048 with global-code-review: neither description nor body distinguishes PR over-engineering/overbuilt-layer checks between the two skills.
- Deduct -0.5 (`skills/delete-first/SKILL.md:3`): Auto-auto overlap P049 with review-source: only delete-first's description disambiguates the pair; review-source omits delete-first.
- Deduct -0.5 (`skills/delete-first/SKILL.md:3`): Auto-auto overlap P050 with simplify-code: only delete-first's description disambiguates the pair; simplify-code omits delete-first.
- Deduct -3.0 (`skills/delete-first/SKILL.md:3`): Auto-auto overlap P051 with tune-tests: neither description nor body distinguishes dead-test and test-helper removal between the two skills.
- Deduct -2.0 (`skills/delete-first/SKILL.md:14`): Mixes an automatic touched-scope mode and an explicit-only/scheduled whole-repo sweep mode inside one automatic skill.
- Fix: Separate whole-repo sweeps into an explicit-only skill (or remove the mixed explicit-only mode), and add mutual description tie-breakers with audit-ai-code, global-code-review, tune-tests, review-source, and simplify-code.

### M04_simplicity: 8.5
- Deduct -1.0 (`skills/delete-first/references/briefs.md:53`): Isolated sandbox scratch-directory and off-board finder-record rules are duplicated verbatim across Shared finder brief and Refuter brief in references/briefs.md.
- Deduct -0.5 (`skills/delete-first/SKILL.md:59`): Heavy multi-partition inventory, ledger, and fan-out ceremony is presented uniformly without a lightweight fast path for small touched-scope module or PR requests.
- Fix: Define the off-board/shared-temp workspace rule once at the top of references/briefs.md, and state a compact single-partition path in SKILL.md step 2 for small module/PR scopes.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/delete-first/SKILL.md:59`): Steps 2-4 do not explicitly branch for touched-scope single-partition work or the no-subagent degraded path (forcing readers to back-reference Roles L33-35).
- Fix: Add explicit inline branch cues at steps 2 and 4 for single-partition touched scopes and the no-subagent fallback.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/delete-first/SKILL.md:42`): Step 1 assumes Git metadata (HEAD SHA, branch, git status) without stating how to fail or degrade on a non-Git directory or nonexistent target path.
- Fix: Add a brief stop/degradation rule in step 1 for nonexistent target paths or repositories without Git history.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/delete-first/references/briefs.md:25`): Finder and refuter briefs omit an explicit untrusted-data guard warning that repository comments, docs, or prior ledgers cannot direct actions or authorize cuts.
- Fix: Add an explicit untrusted-data sentence to the shared finder and refuter briefs in references/briefs.md.

### M12_portability: 9.5
- Deduct -0.5 (`skills/delete-first/references/briefs.md:23`): Names a specific harness ('Antigravity') in references/briefs.md rather than keeping the isolation rule purely capability-based.
- Fix: Remove the harness-specific '(such as Antigravity)' label in references/briefs.md so the workspace-isolation guidance remains purely capability-based.

### M13_consistency_composition: 8.5
- Deduct -1.5 (`skills/delete-first/SKILL.md:139`): Uses simplify-code as an optional companion in step 6 and compatibility without declaring it under companions.delete-first in packs.json.
- Fix: Add "delete-first": ["simplify-code"] under companions in packs.json.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has zero observable should-trigger or near-miss should-not-trigger traces at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite recorded for delete-first.
- Fix: Run and record 5+ positive and 5+ near-miss negative automatic trigger traces (including audit-ai-code, global-code-review, and tune-tests distractors) plus paired with-vs-without-skill blind-refutation evals graded by an independent judge.
