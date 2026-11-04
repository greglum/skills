### find-bug-variants

**refine**, P1, confidence medium. Local evidence: `skills/find-bug-variants/SKILL.md:11`, `skills/find-bug-variants/SKILL.md:24`, `skills/find-bug-variants/SKILL.md:40`.

**Fresh design.** Keep a confirmed-seed hunt as a separate outcome. Input is the invariant, reachable trigger, seed revision and explicit search boundary. Output is a query/evidence ledger and adjudicated variants. Add a conditional adapter for an already installed structural search or scanner only when a real bug needs it; templates must first recover the seed. Hand confirmed fixes to the project owner rather than turning a search into remediation.

**Reason and distinct value.** The local method is sound and more conservative about scope than a perpetual expanding hunt. Fresh Trail of Bits has real query resources and an orchestrated search path, so our plain instructions do not equal its delivered capability. A bounded improvement would preserve a reusable query artifact and result locators where the tool supports it. Do not copy generic taint templates or declare coverage from a match count. Most value remains in calibration and refutation.

**Alternatives checked.** [Trail of Bits variant-analysis](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/variant-analysis/skills/variant-analysis/SKILL.md): Ships language-specific Semgrep/CodeQL query templates and a multi-axis workflow. Python template inspected; workflow and all languages not exhaustively reviewed. [Superpowers systematic-debugging](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging/SKILL.md): Builds a root-cause diagnosis before attempting changes. Adjacent prerequisite; it is not a calibrated variant-hunt implementation.

**Strongest counterargument.** The reusable pattern depends strongly on language and bug shape. Shipping stock patterns without a concrete use may produce false confidence, extra licenses and little benefit over existing Semgrep rules.

**Preserve.** Known confirmed seed required; Search does not authorize fixes; Safe lookalikes and unresolved cases remain distinct; No universal absence claim.

**Acceptance trial.** Calibrate one historical seed and its fixed current state; Include a reachable variant, guarded lookalike and unrelated issue; Return queries, exclusions and tool limits.

**Next step.** Select a real recurring bug and evaluate an existing structural query adapter; retain procedural fallback.

**Pending-work boundary.** Pending compatibility metadata already records missing-seed/search limits; do not recreate that change.
