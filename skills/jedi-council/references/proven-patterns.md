# Proven council uses and empirical failure modes

This reference summarizes where multi-model councils consistently outperform single-model coding agents and which documented failure modes the `jedi-council` protocol is engineered to avoid (as of December 2026).

## 1. Proven high-leverage uses in coding agents

1. **Architecture and module-boundary forks (Two-Way Doors):** Choosing between competing module decompositions, state-management patterns, caching strategies, or persistence schemas on a feature branch. Cross-family panels catch blind spots (missing migration seams, hidden coupling, over-abstraction) before implementation locks them in.
2. **Unblocking stuck design or refactor loops:** When a primary agent fails twice on a concurrency design, migration strategy, or structural refactor, fanning out the exact constraints and trace to two other frontier families can surface an alternative angle that breaks single-model anchoring.
3. **Autonomous milestone direction and sequencing:** Replacing repetitive "Which step should I implement next?" pauses with a blinded 3-model triage that ranks candidate slices by leverage, reversibility, and blast radius, then executes immediately under standing approval.
4. **High-risk refactor and API tradeoff vetting:** Stress-testing contract changes, retry/idempotency designs, or concurrency protocols where a single model's confident monologue can hide subtle edge cases.
5. **Tier 2 One-Way Door Decision Packets:** For production migrations, destructive cleanups, or auth changes that require human sign-off, the council eliminates back-and-forth by delivering one pre-vetted recommendation, an explicit risk table, and preserved minority dissent.

## 2. Empirical failure modes and built-in mitigations

| Failure mode | Empirical finding (2024 to 2026) | Mitigation in `jedi-council` |
| --- | --- | --- |
| **Inter-agent sycophancy and premature consensus** | Consensus-seeking debate (`CosMAD`) causes models to abandon correct minority answers to preserve harmony (Chen et al., `arXiv:2510.20963`). | Stage 1 runs completely isolated; Stage 2 uses non-zero-sum `ColMAD` rubric scoring and requires concrete evidence to raise objections or shift ranks. |
| **Competitive debate hacking ("cheap talk")** | Assigning opposing "prove X vs. prove not-X" personas degrades into persuasive rhetoric over truth (`CopMAD`, `arXiv:2510.20963`). | Never assign opposing ideological stances; optional lenses are complementary analytical criteria (Simplicity, Failure Modes, Operations). |
| **Multi-round stagnation and token bloat** | Selected positions stay unchanged in `>90%` of comparisons across multi-turn debates (`arXiv:2609.08016`), while multi-agent loops burn `4x` to `15x` baseline tokens (Anthropic, 2025). | Hard cap of **1** blind peer-review round, Tier 0 triage (skip trivial choices), and fast-path unanimity on local (`<= 3` files) cross-family Tier 1 choices. |
| **Consensus collapse ("oracle gap")** | A correct insight generated in Round 1 gets voted down by a confident majority, discarding the only right answer. | `council_tally.py` preserves `fatal_objections` and `strongest_dissent` separately from the vote winner and checks objections across tied/cycle co-winners; Stage 3 requires source verification before execution. |
| **Self-enhancement (intra-model) bias** | Single judges disproportionately favor text written by their own model family (Verga et al., `arXiv:2404.18796`). | Heterogeneous cross-family panels (`3` distinct families preferred), anonymized Stage 2 packets, deterministic self-vote exclusion (`--exclude-same-family` optional), and normalized self-bias deltas. |
| **Position bias** | Evaluators systematically favor the first proposal shown (`Proposal A`). | `council_tally.py prepare` rotates proposal presentation order per reviewer using deterministic shuffling. |
| **Capability dilution** | Adding a weaker model to a panel of stronger models drags down panel accuracy through conformity (Wynn et al., 2025). | All council seats stay at frontier capability parity; never pad a frontier panel with small/weak models just to raise headcount. |
| **Phase transition to collective bias** | Homogeneous panels lock abruptly into shared bias when conformity exceeds noise (Okawa et al., `arXiv:2608.02827`). | Normalize provider aliases to canonical families, disable fast-path on single-family panels, and report `degraded_single_family` whenever cross-family routing is unavailable. |
| **Excessive agency on irreversible actions** | Prompt-only "be careful" guidance fails on production writes, destructive drops, or external side effects. | Required `door_type` on every proposal, peer `door_disputes` escalation, quorum checks, and explicit Tier 1 vs. Tier 2 escalation enforced by `council_tally.py` and the Chairman gate. |
| **Consensus mistaken for verification** | Multiple models sharing training data can make correlated hallucinations. | Chairman verifies winning claims and fatal objections against live repo files and runs native build, lint, and test gates after implementation. |
