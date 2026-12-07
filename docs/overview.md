# Example: an explorable diagram

[Docs hub](README.md) · [Catalog](catalog.md) · [Workflows](workflows.md) · [greglum.com/learn/skills](https://greglum.com/learn/skills)

Run the bundled `diagram-design` graph renderer without starting an agent session to turn an authored graph into an offline HTML viewer with search, component details, directional tracing, and SVG/PNG export.

## Generate the example

Requires Node.js 18+. From the clone's root:

```bash
node skills/diagram-design/scripts/draw-graph.mjs skills/diagram-design/examples/diagram-pipeline.json diagram-demo.html
```

Open `diagram-demo.html` in a browser. The input models the diagram pipeline itself; the command preserves an existing output file rather than overwriting it. Try searching, selecting nodes by keyboard, tracing upstream/downstream routes, and exporting SVG or PNG. See the [graph guide](../skills/diagram-design/references/interactive-graphs.md) for comparison, input contracts, and export checks.

## Use it for a real system

Invoke `diagram-design` in Claude Code, Codex, or Antigravity with a named subsystem and source revision. The agent inspects source, records supported relationships, and authors a graph with stable IDs. The renderer validates the graph model; it does not discover architecture or prove runtime behavior. Check labels and edges against source and inspect the rendered browser layout before sharing.

This split applies across the catalog: some bundles ship executable tools, others provide a method. See [verification](verification.md) for what each check covers, [getting-started examples](examples/getting-started.md) for a first agent task, and [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) for adapted-material credits.
