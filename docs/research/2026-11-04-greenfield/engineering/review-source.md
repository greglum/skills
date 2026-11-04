### review-source

**keep**, P2, confidence high. Local evidence: `skills/review-source/SKILL.md:12`, `skills/review-source/SKILL.md:30`, `skills/review-source/SKILL.md:45`.

**Fresh design.** Keep an explicit current-source audit distinct from PR/history review. Input is named paths, a current or named snapshot, governing contracts and exclusions. Output is refuted/confirmed/unresolved candidates tied to a complete scope ledger. Leave Java/React lifecycle details behind existing conditional references, and add other stacks only from actual needs. A fresh version would emphasize complete-path accounting and governing contract before broad defect lists.

**Reason and distinct value.** The current skill carefully handles unchanged code, empty diffs, dirty/untracked scope and version-dependent framework guarantees. Those are material differences from native review and diff-oriented alternatives. Its source-only authority also limits accidental build or script execution in untrusted code. The refinement pass found no justified split or new analyzer dependency. Existing specialized reviews should remain separate only where their input and observable output differ, not just by language label.

**Alternatives checked.** [Trail of Bits audit-context-building](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/audit-context-building/skills/audit-context-building/SKILL.md): Builds per-function assumptions/dossiers before vulnerability hunting. Understanding phase explicitly avoids verdicts; no whole source-audit replacement. [Matt Pocock code-review](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/code-review/SKILL.md): Two-axis standards/spec review of a fixed-point diff. Different input contract; unchanged source can be missed by a diff-only review.

**Strongest counterargument.** Source audit can be expensive because it promises every requested file, and the no-execution boundary cannot settle runtime claims. Users may be better served by a narrower scope or separately authorized evidence than a larger procedural document.

**Preserve.** Explicit invocation and read-only source; No commit attribution from current source alone; Full in-scope file accounting; Missing framework contract limits conclusions.

**Acceptance trial.** Give an empty diff with a harmful unchanged path; Include a framework guard that refutes a suspicious pattern; Require honest source-only limits.

**Next step.** Keep; evaluate review-route selection across source, integration and PR examples before packaging changes.

**Pending-work boundary.** No relevant pending entrypoint change found.
