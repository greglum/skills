# extract-documents

**REBUILD · P1 · medium confidence.**

The owner promises a per-source manifest, verified locators, known loss and preserved originals across a mixed corpus. It ships no converter, manifest schema or reconciler. Correct instructions do not implement repeatable extraction accounting; each agent currently constructs that layer ad hoc.

Local evidence: `skills/extract-documents/SKILL.md:12-41`, `skills/extract-documents/SKILL.md:43-72`, `skills/extract-documents/references/provenance.md:1-15`.

Alternatives:

- [microsoft contributors](https://github.com/microsoft/markitdown/tree/7482c092d9c0074a89803c9fdb63a969e7fe17fc): A real mixed-format conversion package has distinct local/stream/URL dispatch and converter registration. Limit: Markdown conversion alone does not prove layout, page or cell provenance, and optional plugins/remote readers widen authority.

- [docling-project contributors](https://github.com/docling-project/docling/tree/e3681a613e1be0dd3019bba61b4dc10b92e6e776): DocumentConverter and format dispatch offer structured document output plus layout/OCR capabilities. Limit: Core MIT license does not license every model. No local fidelity, model availability, resource cost or locator-preservation trial was run.

**Greenfield design.** Build a small manifest-and-reconciliation core around explicitly selected existing readers. Define input identity, attempt status, converter/version, known loss, verification sample and verified locator mapping. Keep converter adapters conditional and never install a universal dependency by default.

**Decision.** Rebuild the artifact-producing path before adding more extraction advice. Retain format-specific specialists and source inspection; use MarkItDown or Docling only when the selected corpus and permitted tools fit.

**Counterargument.** A manifest helper may be unnecessary for one document, and supporting many converters can become a permanent framework. Start with a synthetic mixed corpus and one installed reader route, not automatic OCR/provider fallback.

**Keep and migrate.** Originals and collision safety; Only verified locators, explicit unknowns/loss; No automatic remote OCR, plugin execution or ingestion.

**Acceptance trial.** Every input, including failed/unsupported/empty conversion, has a manifest record; Output references and counts reconcile; Page/cell provenance is not invented from Markdown order.

**Next action.** Implement only a deterministic manifest checker and one authorized reader adapter after selecting a real corpus; preserve the existing extraction boundary.

**Excluded pending work.** No same-skill entrypoint change was observed in the excluded pending checkout.

[Lane method and source ledger](../workflow.md).
