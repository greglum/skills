# Agent toolkit

A collection of skills and small tools for Claude Code and Codex, maintained by
Greg Lum. It covers work such as reviewing a change, investigating a metric,
checking a web page, and producing a diagram or film.

The units are independent. A skill describes the task, the decisions to make,
and the evidence needed to finish. Supporting references and scripts stay in the
same folder. The installer links selected folders into the agent harness;
it leaves model settings, providers and permissions alone.

## From a question to a checked result

Consider a developer trying to understand a subsystem before changing it.
The diagram workflow starts by finding the source that owns the behavior and
recording the relationships it actually supports. That becomes a graph with
stable node and edge identities.

The bundled renderer validates that graph and produces an offline HTML viewer.
A reader can search components, trace upstream and downstream relationships,
inspect one directed route, and compare two authored versions. SVG and PNG
exports let the same diagram travel into a document or presentation.

The renderer does not discover the architecture or establish runtime behavior.
Its output is only as accurate as the source model. Source review and browser
checks remain part of the job.

To generate the included synthetic example from the clone's root:

```bash
node skills/diagram-design/scripts/draw-graph.mjs skills/diagram-design/examples/diagram-pipeline.json diagram-demo.html
```

The command preserves an existing output rather than overwriting it. Open the
HTML in a browser. The [graph guide](../skills/diagram-design/references/interactive-graphs.md)
explains input, tracing, comparison, exports and verification.

## Procedures and tools have different limits

Some bundles include executable tools, such as graph rendering, clip selection
and film-export inspection. Others supply a method, such as independently
recalculating a dashboard metric or explaining a large diff.

A passing tool test does not prove a skill improves an agent on every task.
A layout check still needs the running page. A media check still needs playback
and listening. Each result should state what was observed and what remains
unverified. The [verification guide](verification.md) describes these boundaries.

## Try one part

Start with a task you can check yourself. The [getting-started examples](examples/getting-started.md)
cover a change review, a page audit and a diagram. The [catalog](catalog.md) lists
the remaining bundles and their invocation modes. You can install a single skill
without adopting a complete development setup.

The toolkit was developed with AI assistance. Source notes record external ideas,
while [third-party notices](../THIRD_PARTY_NOTICES.md) preserve credit for adapted
material. The repository's tests and the destination project's checks supply the
evidence for a particular change.
