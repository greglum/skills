### graph-engineering

**refine**, P1, confidence high. Local evidence: `skills/graph-engineering/SKILL.md:22`, `skills/graph-engineering/references/evidence-graphs.md:1`, `skills/graph-engineering/scripts/evidence-graph.mjs:28`, `skills/graph-engineering/scripts/evidence-graph.mjs:69`.

**Fresh design.** Keep code-impact reasoning separate from execution planning and diagram delivery. Input is one change question, source revision and an existing graph identity. Output is checked dependency paths, explicit unknown/off-graph consumers and the exact preservation checks those paths imply. Retain the small authored-evidence seal/check/impact tool as an optional evidence format. Adapter work should consume an already authorized extractor, not install another index.

**Reason and distinct value.** The tool actually hashes referenced files, validates graph locators and traverses reverse consumer edges. It does not extract imports, discover new consumers or prove runtime reachability. The skill states this accurately. A Greenfield owner should keep that distinction prominent and use an impact record only when it is reused across edits. Current alternatives show a functional extraction gap, but the task-DAG search result also demonstrates why a fashionable graph label is poor evidence of equivalence.

**Alternatives checked.** [Graph task execution](https://github.com/gwaghmar/graph/blob/b11e0d50cd5ec4c5609a94b19cc900d99f59bf72/templates/codex/skills/graph/SKILL.md): Provides task-node scheduling, cached outputs, retries and quality gates. A task DAG is not a code dependency graph; do not treat it as a replacement. [Graphify](https://github.com/Graphify-Labs/graphify/blob/59b5ab1151e031fb42e39cfc9a50bf96f2d57ae0/graphify/skill-vscode.md): Documents source extraction, persistent query/path outputs and structural analysis. Entrypoint and README inspected; extraction implementation/runtime not evaluated. Semantic extraction may use models.

**Strongest counterargument.** Most changes need direct source reading, and maintaining a second authored graph can cost more than it saves. A new graph adapter is justified only if repeated tasks already use an index and source validation remains affordable.

**Preserve.** Existing index first; no implicit install; Edge types/direction and provenance retained; Missing edges never prove absence; Dirty source invalidates snapshots.

**Acceptance trial.** Change an indexed file and an unindexed registry consumer; The first must invalidate sealed evidence and the second must remain an explicit search obligation; Verify reverse impact direction on a cycle.

**Next step.** Run one repeated cross-file change using the existing index; measure total discovery plus verification effort.

**Pending-work boundary.** No relevant pending entrypoint change found.
