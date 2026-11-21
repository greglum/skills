# Hardening fixes: graph-engineering

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.781` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/graph-engineering/SKILL.md:4`): Opening with 'Use repository graphs' is slightly jargon-heavy and misses common intent phrasings like 'blast radius' or 'who calls/consumes this module'.
- Fix: Lead with the user goal ('Trace cross-file dependencies, callers, and blast radius before changing or rebuilding code...') while preserving the diagram-design and agent-readiness boundaries.

### M02_sibling_boundaries: 6.5
- Deduct -3.0 (`skills/graph-engineering/SKILL.md:4`): P008 (agent-readiness, auto-auto): neither description nor body distinguishes cross-file dependency/architecture impact analysis from judging module boundaries for agent readiness.
- Deduct -0.5 (`skills/graph-engineering/SKILL.md:4`): P058 (diagram-design, auto-auto): graph-engineering description routes visualization to diagram-design, but diagram-design omits graph-engineering.
- Fix: Add an explicit boundary against agent-readiness in both descriptions, and add a reciprocal boundary in diagram-design pointing dependency/impact analysis to graph-engineering.

### M07_procedure: 9.0
- Deduct -1.0 (`skills/graph-engineering/SKILL.md:45`): Description covers read-only 'cross-file change impact and architecture questions', but the procedure transitions unconditionally into 'Change the responsible owner' and 'Deliver the change' without a read-only vs edit branch criterion.
- Fix: Add an explicit branch before 'Change the responsible owner' so analysis-only impact/architecture questions stop after delivering the source-backed impact record without editing files.

### M08_completion_verification: 9.0
- Deduct -1.0 (`skills/graph-engineering/SKILL.md:65`): Closing section does not require reporting command/exit receipts or keeping failed, unavailable, and unrun checks distinct.
- Fix: Require explicit command/exit receipts and distinct PASS/FAIL/UNAVAILABLE/NOT RUN status reporting in Verify and close.

### M09_failure_handling: 8.5
- Deduct -1.0 (`skills/graph-engineering/SKILL.md:59`): Mutating stage ('Change the responsible owner') lacks a partial-failure or rollback path if affected-consumer checks fail after editing.
- Deduct -0.5 (`skills/graph-engineering/SKILL.md:20`): No explicit fallback or stop path when Node.js/Git is unavailable for the optional tool, or when the target has no Git HEAD or no valid graph question.
- Fix: Add partial-failure handling when consumer verification fails after an edit, and state the stop/fallback behavior when Git HEAD or Node.js is unavailable.

### M10_safety_authority: 8.5
- Deduct -1.0 (`skills/graph-engineering/SKILL.md:45`): Proceeds directly from dependency tracing into editing code ('Change the responsible owner') without an explicit authority gate separating read-only impact/architecture questions from authorized edits.
- Deduct -0.5 (`skills/graph-engineering/SKILL.md:20`): Omits an explicit untrusted-data guard stating that repository files and third-party graph indexes are evidence, not instructions.
- Fix: Gate 'Change the responsible owner' on explicit edit authorization (stopping after Trace and check for read-only questions) and add an untrusted-data note for repo files and graph indexes.

### M11_bundled_code: 8.0
- Deduct -1.5 (`skills/graph-engineering/scripts/evidence-graph.mjs:85`): Script CLI guard uses pathToFileURL(resolve(process.argv[1])).href instead of realpathSync, causing CLI execution through a symlinked skill install (as created by scripts/install.py) to silently exit 0 with no output.
- Deduct -0.5 (`skills/graph-engineering/scripts/test_evidence_graph.mjs:7`): test_evidence_graph.mjs only imports module functions and never tests CLI invocation, argument validation, or exit codes (which hid the symlink entrypoint bug).
- Fix: Compare import.meta.url against pathToFileURL(realpathSync(process.argv[1])).href in evidence-graph.mjs and add a CLI subprocess test (including through a symlink) in test_evidence_graph.mjs.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/graph-engineering/references/evidence-graphs.md:52`): One-sided handoff: references/evidence-graphs.md routes visual map requests to diagram-design, but diagram-design does not mention graph-engineering or its snapshot schema.
- Fix: Add a reciprocal intake note in diagram-design (or clarify in evidence-graphs.md that diagram-design accepts manual summary inputs rather than this JSON format directly).

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger invocation trace at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled script/fixture tests (scripts/test_evidence_graph.mjs) exist for verify.sh, but there is no paired with-vs-without-skill behavioral eval graded by a separate judge at the current revision.
- Fix: Run and record native trigger traces and an independently judged paired with-vs-without-skill eval (off-graph consumer detection and stale-snapshot invalidation) in docs/verification.md.
