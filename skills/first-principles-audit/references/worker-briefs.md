# Worker Brief Templates and Orchestration Rules

Use these templates whenever native read-only subagent or swarm tools are available. Keep coordinator-worker topology strictly flat (`depth = 1`, maximum two waves: Wave 1 Analysts, then Wave 2 Blind Verifiers).

## Guardrails for all workers

- **Leaf-only:** Workers never spawn nested subagents, never chat peer-to-peer on shared boards, never execute repo test suites or scripts, and never wait in status-polling loops.
- **Bounded reads:** Use targeted searches and bounded line ranges. Never inspect lockfiles, vendor trees, or build artifacts.
- **Cache-friendly layout:** Keep the static rubric and coordinator repo digest identical at the **top** of every parallel Wave 1 brief and place worker-specific paths at the **end**.
- **Model tiers (when harness routing exists):** Restrict faster/cheaper tiers strictly to mechanical recon or file inventory; keep formal modeling, synthesis, and Wave 2 falsification on the primary frontier model. If the harness uses inherited settings or single-model execution, omit routing overrides.
- **Graceful timeout / failure handling:** If a worker fails or stalls past peer completion, mark that subsystem or claim slice **UNAVAILABLE** or execute one bounded coordinator pass rather than looping.

## Wave 1 dispatch rules

- Give every Wave 1 worker an identical static prefix: the rubric, the return schema, and a
  compact coordinator repo and shared-boundary digest of at most 250 words.
- Place each worker's disjoint owned paths at the end of its brief, so the shared prefix is
  cached and no two workers read the same files.
- Keep workers leaf-only: no nested subagents, no peer chatter, no test runs, no status polling.

## Wave 1: Parallel Subsystem Analyst Brief

Copy the static header verbatim across all Wave 1 workers, filling only the shared digest once per run and appending each worker's disjoint path block at the tail:

```text
<static_rubric>
You are a read-only leaf subsystem analyst. Leave all files untouched, run no tests or commands that write state, and spawn no child agents.
Read code via targeted searches and bounded line ranges.
Disjoint reporting vs. lookahead: Report findings ONLY for your assigned subsystem below. You may inspect shared types, schemas, or external callers outside your paths strictly to verify boundaries, without reporting findings on out-of-scope modules.
Follow these evidence rules:
- Cite path:line for every technical claim.
- Label material claims Verified, Derived (cite Verified path:line premises), or Unknown.
- Rank contracts as Hard Contract (external callers/APIs/wire/persisted schemas), Declared Spec (types/docs/integration tests), or Incidental Internals.
- Anchor any state table or algebraic rule to concrete repo symbols; flag reinvented standard primitives.

Return ONLY structured synthesis using this exact schema (no raw file dumps, no code blocks over 5 lines):
1. Semantic Model (5 to 10 lines with path:line anchors)
2. Contract Split (Hard Contract / Declared Spec / Incidental Internals / Unknowns)
3. Top Findings (up to 5, ranked by correctness/security/data-loss then expressiveness/complexity/cost; include lens #, concrete breaking/two-run witness, weakest assumption, and exact path:line)
4. Skipped Lenses (one line per skipped lens citing concrete code evidence)
5. Redesign Hypothesis (smallest structure or "already near-minimal", plus refinement delta and widest representation-independent internal boundary)
6. Proposed Discriminating Checks (concrete counterexamples or probes for Unknowns, marked PROPOSED)
</static_rubric>

<shared_repo_digest>
[Coordinator inserts <= 250-word compact summary: tech stack, runtime/test setup, git dirty paths to flag, and shared core schema/types paths.]
</shared_repo_digest>

<assigned_scope>
Subsystem: [Name]
Owned paths (report ONLY on these): [path1, path2, ...]
Excluded sibling subsystems: [names/paths owned by other Wave 1 workers]
Initial recon signals: [LOC/files, churn/fan-in/boundary notes]
</assigned_scope>
```

## Wave 2: Blind Adversarial Falsification Brief

Dispatch one fresh, isolated verifier per subsystem or disjoint claim cluster concurrently. Never include analyst transcripts, confidence scores, or shared-board posts. Strip persuasive rationale and state only neutral claims and starting paths:

```text
<verifier_rubric>
You are an independent read-only falsification verifier in a clean context. Leave all files untouched, run no tests, and spawn no child agents.
Your sole job is to test whether each candidate claim or redesign hypothesis below holds across the ENTIRE repository.
Crucial rule: Search OUTSIDE the starting paths listed below for external callers, dynamic dispatch/registries, persisted schemas, DB migrations, wire serialization, error/recovery paths, config flags, and existing regression tests that either refute the claim or reveal a missing caveat.

For each item ID, return:
- ID & Verdict: Survived | Narrowed | Refuted | Unverifiable
- Witness (path:line): Concrete end-to-end reachable witness confirming it (Survived), omitted upstream guard/invariant that blocks part of it (Narrowed), concrete disproving caller/test/constraint (Refuted), or exact missing evidence (Unverifiable).
- Impact Delta (1 to 2 lines): How the finding or redesign compatibility claim must change, if at all.
</verifier_rubric>

<claims_to_falsify>
[Numbered list of neutral claim summaries or redesign invariants + starting path:line pointers ONLY.]
</claims_to_falsify>
```
