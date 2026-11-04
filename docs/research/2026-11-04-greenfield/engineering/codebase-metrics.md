### codebase-metrics

**rebuild**, P1, confidence medium. Local evidence: `skills/codebase-metrics/SKILL.md:15`, `skills/codebase-metrics/references/measurements.md:1`, `skills/codebase-metrics/references/scoring.md:7`, `skills/codebase-metrics/scripts/score.py:118`.

**Fresh design.** Rebuild the discovery contract around an evidence profile selected for the actual question. Input is a product or engineering scope, risks, existing analyzers and the decision the score supports. Output is a frozen obligation/evidence map, unknowns and raw measures, with a numeric view only when requested and meaningful. Preserve the offline scorer as an optional arithmetic/identity layer, or generalize its profile contract deliberately. Product quality, repository legibility and harness performance should be distinct named profiles with explicit interpretation.

**Reason and distinct value.** The current tool genuinely checks plan hashes, evidence files, statuses and weighted arithmetic. Those strengths should survive. Its fixed eight-dimension product profile makes the method cumbersome for non-product questions and encourages a numerical target to lead the investigation. Upstream alternatives demonstrate distinct domain models rather than a single latest universal score. The pending task/harness profile addresses part of this mismatch but remains another fixed eight-way view, not proof that any assessment deserves a score.

**Alternatives checked.** [OpenAI agentic-legibility](https://github.com/openai/build-hours/blob/6ada288c768249573c6770e1b7983de29690bcf5/24-api-codex/skills/agentic-legibility/SKILL.md): Runnable heuristic scanner scopes repository-visible developer/agent feedback. Seven legibility signals do not measure product correctness, security or actual app usability. [Trail of Bits code-maturity-assessor](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/building-secure-contracts/skills/code-maturity-assessor/SKILL.md): Nine-category evidence scorecard for smart-contract/blockchain maturity. Domain-specific criteria must not be treated as a universal engineering-quality standard.

**Strongest counterargument.** A fixed visible profile prevents conveniently omitted dimensions, and a generic configurable schema can make score gaming easier. Rebuilding is justified only if it retains critical obligations, denominators and immutable comparisons rather than adding arbitrary flexibility.

**Preserve.** Unknowns remain in denominator; Each applicable dimension and critical blocker visible; Evidence hash does not certify truth; Required gates remain outside scores.

**Acceptance trial.** Assess one product, one CLI and one harness change; Reject missing critical evidence despite a high average; Changing profile must preserve original baseline and disclose revised comparison.

**Next step.** Review pending profile work, then design a bounded profile-selection trial before modifying scorer semantics.

**Pending-work boundary.** Pending codebase-metrics adds an explicit task/harness profile and matching scorer changes. Do not duplicate it or claim the merged baseline already supports it.
