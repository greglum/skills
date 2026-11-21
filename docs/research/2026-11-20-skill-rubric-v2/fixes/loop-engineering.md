# Hardening fixes: loop-engineering

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.938` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/loop-engineering/SKILL.md:3`): Description does not hint at iterative benchmark/metric optimization or contrastive prompt/tool harness trials covered in the body and references/harness-trials.md.
- Fix: Add brief intent cues for iterative optimization and contrastive prompt/tool harness trials while excluding codebase-metrics within the 360-char budget.

### M02_sibling_boundaries: 7.0
- Deduct -3.0 (`skills/loop-engineering/SKILL.md:3`): P032 (codebase-metrics, auto-auto): neither description nor body distinguishes bounded engineering improvement loops from codebase-metrics's scored improvement workshop.
- Fix: Add a mutual boundary between loop-engineering and codebase-metrics in both descriptions (loop-engineering runs bounded iterative improve-review-verify loops; codebase-metrics scores codebase/harness profiles).

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/loop-engineering/references/sources.md:22`): references/sources.md carries a copy-pasted 23-line Graphify/GraphRAG block (including claims about a local evidence adapter) that is extraneous to loop-engineering.
- Fix: Trim references/sources.md to sources and departures that actually pertain to loop-engineering.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/loop-engineering/SKILL.md:38`): A pre-execution step ('Before executing, identify the existing collector and command runner...') appears after the 'Freeze the contract' Ready gate instead of before it.
- Fix: Move the collector/runner identification paragraph above the '**Ready:**' check at line 36.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/loop-engineering/SKILL.md:15`): No explicit stop/refusal rule when the requested objective lacks any observable acceptance criterion or measurable baseline.
- Fix: Add a stop rule in 'Freeze the contract' requiring user agreement on an observable acceptance condition before starting iterations.

### M13_consistency_composition: 8.0
- Deduct -2.0 (`skills/loop-engineering/references/sources.md:22`): Contradiction between SKILL.md and references/sources.md: references/sources.md describes a 'local evidence adapter' that does not exist in loop-engineering (copy-pasted from graph-engineering), and SKILL.md:56 retains a stray reference to 'answers fed back into a graph'.
- Fix: Remove the copy-pasted Graphify local-evidence-adapter paragraph from references/sources.md and replace 'fed back into a graph' in SKILL.md:56 with 'fed back into the loop or task record'.

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/loop-engineering/references/sources.md:22`): First section of references/sources.md carries graph-engineering's copied departure note ('The local evidence adapter validates authored snapshots...') instead of loop-engineering's actual departures.
- Fix: Rewrite the October 25, 2026 provenance departure in references/sources.md to describe loop-engineering's own scope and departures accurately.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger invocation trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite recorded at the current revision.
- Fix: Run and record native trigger traces and an independently judged paired with-vs-without-skill eval (noisy metric variance check + plateau stop) in docs/verification.md.
