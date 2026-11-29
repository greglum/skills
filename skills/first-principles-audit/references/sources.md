# Sources and Provenance

Observed November 29, 2026. Original synthesis created for this catalog; no external code or prompt text is copied verbatim.

## Motivation and local departures

This workflow distills formal-methods and computational-minimality checklists (state minimization, expressiveness limits, operational/algebraic modeling, information cut bounds, rewrite confluence and fixed-point convergence, CEGAR concrete-vs-spurious refinement, hyperproperty self-composition, ranking/termination witnesses, lowering preservation, representation independence, and refinement obligations) into a bounded engineering audit.

Key departures from naive single-prompt checklists:

- **Cross-frontier prompt discipline:** Omits chain-of-thought filler ("think step by step") and redundant self-checks that conflict with native adaptive reasoning; uses positive behavioral framing, an explicit read-only stop contract, and an explicit null hypothesis ("already near-minimal" is valid) to prevent unsolicited rewrites.
- **Token-efficient flat swarm (`depth = 1`):** Prefers direct single-agent inspection on small repos, bounds monorepo discovery via deterministic Python recon (`scripts/recon_scan.py`), uses cache-aligned Wave 1 briefs with compressed synthesis returns, isolates test execution strictly to the coordinator, and enforces blind one-round Wave 2 CEGAR falsification in fresh contexts.
- **Grounded evidence hierarchy:** Ranks Hard Contracts above Declared Specs and Incidental Internals, separates executed existing checks from proposed discriminating experiments, and anchors notation strictly to concrete repository symbols.

## Recheck trigger

Recheck `scripts/recon_scan.py` defaults (`--small-files`, `--small-loc`) and multi-agent harness guidance if target clients change skill budget rules, automatic prefix-caching mechanics, or subagent depth/concurrency semantics.
