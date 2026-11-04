# diagram-design

Decision: **refine**. Priority P1; confidence high.

**Current owner and value.** The Node generator validates a graph model and ships search, reach tracing, route inspection, comparison and exports. Default positions are a simple three-column grid; collision and edge-crossing checks reject layouts requiring authored coordinates/via points. This is not automatic constraint-based layout. Local evidence: `skills/diagram-design/SKILL.md:13`; `skills/diagram-design/scripts/graph-model.mjs:32`; `skills/diagram-design/scripts/graph-svg.mjs:70`.

**Alternatives.** [Sketchy ELK layout](https://github.com/ddkbs/sketchy/blob/0f45a92b2ee24ee50abb56f4343da479894a970e/src/layout/index.ts) (ddkbs): Measured node/callout boxes enter ELK layered layout and orthogonal routing; render.ts validates a compact scene into standalone HTML. Static source inspection only; no local runtime or comparative quality trial. [Anatomy](https://github.com/wheresryan22/anatomy/blob/1482e8469b0a9e0d8cc18ea2740a01423d29ae80/SKILL.md) (wheresryan22): Spatial explanatory figures with a reusable geometry kit and audit/capture workflow, not an equivalent architecture graph explorer. Static source inspection only; no local runtime or comparative quality trial.

**Built today.** Keep a source-backed relationship model and interchangeable static/interactive render choice. Add automatic layout only for graph cases that currently need manual coordinate repair. Preserve existing authored coordinates as an intentional-layout path and retain tracing, guards and uncertainty. A different visual skin is not enough reason to replace the current explorer.

**Why and what could change the decision.** Sketchy demonstrates a concrete ergonomic advantage: the model specifies relationships instead of repeatedly repairing coordinates. Local graph provenance, stable identities, comparison and source-bound path behavior are valuable and should not be discarded to get layout. A bounded layout experiment could decide whether an installed or approved layout engine is worth its dependency cost. ELK adds a dependency and may still produce weak semantic grouping or unstable version comparisons. Our current strict rejection can be preferable to silently plausible routing. Preserve an explicit manual-layout escape hatch and judge real before/after artifacts.

**Preserve and test.** Source-bound nodes/edges and stable IDs; Inert authored labels; Standalone offline output; Existing trace/route/compare/export behavior. Acceptance: Use crowded graphs with labels, groups, cycles and guards; Compare manual repair effort and relationship errors on held-out inputs; Exports retain complete paths and uncertainty.

**Next move.** Prototype layout on a cleared graph fixture using an approved existing engine; do not replace the whole renderer. No relevant pending refinement established.

[Source ledger and coverage](../creative.md#primary-source-ledger).
