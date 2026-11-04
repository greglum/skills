### tune-tests

**refine**, P1, confidence high. Local evidence: `skills/tune-tests/SKILL.md:17`, `skills/tune-tests/SKILL.md:44`, `skills/tune-tests/SKILL.md:75`, `skills/tune-tests/references/performance-evidence.md:1`.

**Fresh design.** Keep three distinct modes behind one entrypoint because the requested artifact and permission boundaries differ: audit ledger, assertion-preserving speedup, exact approved removals. Accept runner configuration and actual discovered cases as input. Output stable test IDs, unique failure detection and before/after work counts. Mutation evidence is an optional tool-specific adapter, not a mandatory campaign. A project-owned collector can gather durations/discovery only when repeated manual extraction is costly.

**Reason and distinct value.** The skill protects the exact risk created by pruning: removing the only meaningful detector. It already challenges vacuous success, equivalent mutants, flaky tests and timing noise. Tool-specific mutation packs add actual campaign guidance but cannot replace the approval ledger. Fresh design should emphasize preservation and explain that measuring an audit may produce ordinary runner artifacts. Pending text already fixes that ambiguity, and should be integrated rather than duplicated.

**Alternatives checked.** [Trail of Bits mutation-testing](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/mutation-testing/skills/mutation-testing/SKILL.md): Routes mewt/muton setup, results and equivalent-mutant analysis. Tool-specific campaign support, not a general test-removal or speed authority. [GroupCDG PiTest mutation skill](https://github.com/GroupCDG-Labs/mutation-skill/blob/51cd28697119f4288a49699f13488c29f219c182/skills/mutation/SKILL.md): Has Java/JUnit/PiTest setup and prioritizes actionable survivors. Java-specific supported-project checks and setup approval; README requires an Arcmutate Pro license. Root reuse license unverified.

**Strongest counterargument.** Audit, speed and prune could become separate explicit skills with simpler triggers. Yet they share test inventory and evidence, and splitting can lose stable approval IDs across stages. No selection or maintenance evidence currently outweighs that cost.

**Preserve.** No assertion weakening or skip/retry camouflage; Only selected approval IDs permit removal; Same meaningful work in speed comparisons; Mutation timeouts not automatically detector success.

**Acceptance trial.** Use a uniquely protective test, a proven duplicate and a fast vacuous test; A speed change must still fail under a planted defect; Change evidence after approval and require reassessment.

**Next step.** Integrate the pending audit-artifact clarification after review, then pilot existing-runner discovery/duration import.

**Pending-work boundary.** Pending tune-tests already distinguishes source preservation from ordinary measurement artifacts and inspects runner side effects.
