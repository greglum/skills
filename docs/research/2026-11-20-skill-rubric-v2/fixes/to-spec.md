# Hardening fixes: to-spec

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.844` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/to-spec/SKILL.md:3`): Automatic skill description lacks a 'when NOT to use' boundary despite 166 unused characters and overlap with `docs-sync`.
- Fix: Append a negative boundary to description within 360 chars: 'Not for updating existing repo documentation or plans (use docs-sync) or running an open-ended requirements interview.'

### M02_sibling_boundaries: 7.0
- Deduct -3.0 (`skills/to-spec/SKILL.md:3`): P064 (docs-sync, to-spec, auto-auto): neither description nor body distinguishes turning a discussion into a new spec from updating project plans/docs in docs-sync.
- Fix: Add mutual exclusions in the descriptions of `to-spec` (new conversation-derived buildable spec) and `docs-sync` (auditing/updating existing repository docs and plans).

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/to-spec/SKILL.md:8`): Lines 8-12 carry maintainer-focused commentary explaining why `disable-model-invocation` is omitted rather than concise execution instructions.
- Fix: Replace lines 8-12 with one operational sentence: 'Reuse the user's explicit authority to publish to the identified tracker; invocation by another workflow supplies no publication authority.'

### M07_procedure: 9.5
- Deduct -0.5 (`skills/to-spec/SKILL.md:94`): Minor placement ambiguity: step 1 line 26 requires carrying exact source pointers and revisions into the spec, while `<spec-template>` forbids file paths in `Implementation Decisions` (line 94) without naming which section holds source pointers/revisions.
- Fix: Specify in `<spec-template>` under `Further Notes` (or a brief `Sources & Revisions` note) that verified source pointers and revisions from step 1 belong there rather than inside `Implementation Decisions`.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/to-spec/SKILL.md:59`): Minor reporting gap: step 5 separates 'failed and unrun checks' but omits `unavailable` as a distinct bucket (e.g., missing tracker CLI or unavailable independent reader).
- Fix: Update step 5 line 59 to report passed, failed, unavailable, and unrun checks separately.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/to-spec/SKILL.md:14`): Minor error-path gap: no explicit stop/refusal path when the conversation contains no substantive requirements or problem statement to synthesize.
- Fix: Add one sentence at line 14: if the conversation lacks enough context to state the problem and acceptance conditions without inventing requirements, stop and ask for the missing facts.

### M12_portability: 9.5
- Deduct -0.5 (`skills/to-spec/SKILL.md:9`): Minor harness-specific label in body prose: line 9 cites Claude Code's `disable-model-invocation` field directly.
- Fix: Remove the Claude-specific `disable-model-invocation` mention from body line 9 when trimming the maintainer blockquote.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/to-spec/SKILL.md:26`): Minor internal tension between step 1 requiring exact source pointers/revisions in the spec (line 26) and the template forbidding specific file paths in `Implementation Decisions` without a designated alternative slot.
- Fix: Align step 1 and `<spec-template>` so source pointers/revisions have an explicit home in `Further Notes`.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/to-spec/SKILL.md:8`): Lines 8-12 read as maintainer rationale ('This skill is deliberately *not* gated...') rather than direct operational prose.
- Fix: Condense lines 8-12 into direct imperative authority guidance.

### M15_freshness_provenance: 8.5
- Deduct -1.5 (`skills/to-spec/SOURCE.md:1`): Bundle `SOURCE.md` omits provenance (upstream URL, observation date, verified immutable commit SHA, and local departures) for the core adapted `mattpocock/skills` `to-spec` skill whose MIT `LICENSE` ships in `skills/to-spec/LICENSE:3` (and `THIRD_PARTY_NOTICES.md:15` notes exact upstream commit was not verified beyond a folder hash).
- Fix: Add a top section to `skills/to-spec/SOURCE.md` recording the upstream `mattpocock/skills` URL, verified immutable commit SHA (or explicitly verified closest commit with date), MIT license reference, and local departures, and remove the external reference to 'The dated catalog report' at line 40.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist for to-spec (acknowledged in skills/to-spec/SOURCE.md:39,53).
- Fix: Run a 5+ positive / 5+ near-miss negative trigger suite and a paired behavioral evaluation (ordinary feature spec, AI-system contract spec, and unauthorized tracker publish block) graded by a separate judge.
