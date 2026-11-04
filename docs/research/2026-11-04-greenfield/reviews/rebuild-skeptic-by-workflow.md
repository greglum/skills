# Skeptical review of proposed rebuilds

November 4, 2026. Catalog base `4fc370754e709518d3b2e32fe1395fa84d8642e4`.

**Recommendation: seven bounded project pilots, one retain/refine. No wholesale catalog rebuild or removal is justified yet.** The gaps are often real, but a research card's `rebuild` label should mean a candidate to test, not an approved migration. A missing automation layer is different from a failed user outcome: a procedural skill may correctly compose tools the project already owns.

I reviewed the decisions, proposed designs and counterarguments across all 51 cards, the eight high-cost cards in detail, and relevant current owners. Source/implementation spot-checks are recorded in the earlier engineering and workflow reviews. No candidate runner, converter, renderer, native host comparison or migration was executed in this review.

Categories: **A** retain/refine the present owner; **B** bounded project pilot before catalog changes; **C** actual catalog rebuild now. None merits C on the current evidence. This does not dismiss real external functions or prohibit a small helper after a successful pilot.

## 1. app-verifier: B, portable recipe pilot

The current owner already creates a project-owned launch/feature record, names safe fixtures, observes in-page views, reruns from a fresh shell and detects source drift. These are its deliverable, not missing features (`skills/app-verifier/SKILL.md:24-75`). Native Claude recipe capture overlaps launching; the inspected external port helper is weaker than visible feature readiness. That comparison does not establish that our owner needs new internals.

Pilot one existing project record through the documented native route and Codex, retaining the current record shape. Add an adapter only for a demonstrated representation or execution gap. Reuse the project's browser rig; do not build a second verifier.

**Decisive missing evidence:** a cold task where the current record fails or is repeatedly reconstructed, and a native-adapted record that improves completion while preserving credentials, feature states, drift and process ownership. Native documentation is not installed-state or cross-harness proof.

## 2. codebase-metrics: B, decision/profile pilot

The fixed dimensions, original plan and denominator prevent convenient omission. The current scorer genuinely validates identity, evidence files and conservative arithmetic. The pending task/harness profile already addresses a concrete scope extension. Neither a seven-signal repository scanner nor a blockchain maturity rubric proves a general configurable profile engine is needed.

Review that pending work first. Use existing product/CLI/harness cases to compare the present plan, its justified N/A mechanism and the pending profile against a simple evidence-only assessment. Keep scores optional as presentation, not as a reason to change obligations. A discovery-copy refinement may be enough.

**Decisive missing evidence:** an actual decision the existing or pending profile cannot represent without distorting obligations, plus a bounded alternative that preserves critical blockers, unknown denominator and baseline comparison. A generic schema, plugin registry or custom profile language is not justified by conceptual flexibility.

## 3. analyze-agent-history: B, verified-export adapter pilot

The existing `history_records.py` and text-free aggregator are useful machinery. Unknown input becoming partial is correct, not a broken compatibility promise. Current alternatives document additional schema eras and Claude analysis, but this round supplied no representative current export to calibrate a replacement.

Keep current source exclusions and output unchanged. Select one real supported export need, then use authorized supplied material or a verified synthetic fixture to extend the closest format parser. Avoid a universal adapter registry, private-store discovery, semantic mining or automatic instruction edits.

**Decisive missing evidence:** the exact missing native shape, provenance that distinguishes human events from inherited/tool messages, and duplicate/fork cases that demonstrate the proposed parser preserves counts. Until those exist, the operational action is retain, not parse more permissively.

## 4. harden-skill: B, one native execution/receipt pilot

The owner already has evaluation layout, case metadata, transcripts, grading/timing artifacts and benchmark records (`skills/harden-skill/references/evaluation.md:15-40`), as well as safe manifest/application machinery. A proposal must not invent another evidence schema or snapshot system. The real gap is repeatable host execution and trustworthy result collection, not absent manifests.

On an explicitly invoked hardening task, first run one case through the existing protocol and keep its receipts. Then automate only repeated, error-prone collection using one supported native route. A viewer consumes those records; it does not define correctness or inferred invocation.

**Decisive missing evidence:** which current fields cannot be collected reliably, what the host exposes, and a demonstrated repeatability/error-detection benefit. Preserve independent judging and incomplete outcomes. A universal harness scheduler, provider abstraction or default model selection would be a different product.

## 5. extract-documents: B, existing-manifest reconciliation pilot

There is a real reusable-implementation gap: the owner specifies per-source accounting but ships no reconciler. It also explicitly says to use the project's existing manifest format (`skills/extract-documents/SKILL.md:59-68`). A new catalog-wide manifest cannot silently supersede that owner.

Select a mixed corpus and one installed reader. Produce the existing required artifact, retaining failed, empty and unsupported sources. Check whether a small validator catches actual count, collision or provenance errors. Prefer validating a declared project contract over building a new conversion framework.

**Decisive missing evidence:** representative input/output, the project's current manifest owner, verified locator mappings and a concrete repeated accounting failure. MarkItDown and Docling demonstrate converter capability; they do not establish our need to own their adapters, dependency setup, OCR or provider fallback.

## 6. motion-film: B, one existing-renderer production pilot

The gap is repeatable production orchestration, not more taste rules. Preserve the implemented extraction, probing and GLB helpers. The entrypoint already requires the shared storyboard or manifest (`skills/motion-film/SKILL.md:68`); the card's minimal project-owned manifest must mean that existing object, not a second timeline and asset ledger.

Use one selected renderer, a cleared short film and the project's launch/render commands. Compose the current helpers around that path. Keep narrative craft and specialized generation branches conditional. A catalog helper is worthwhile only for repeated behavior that survives a second project without imposing its renderer.

**Decisive missing evidence:** a complete original/editable/encoded handoff from the proposed path, injected failures that remain inspectable, and measured reduction in repeated setup or lost evidence. Another toolkit's stage gate does not prove a global film pipeline is appropriate.

## 7. repurpose-long-video: B, supplied-input export pilot

This is the strongest concrete vertical-slice opportunity. Local reusable code ends at selection, while inspected alternatives supply crop/caption helpers. Keep that advantage explicit. The existing selector, context checks and exact output rules should survive rather than be rewritten.

Pilot a source-bound supplied transcript, manual or supplied crop track, captions and one FFmpeg/probe route into new files. Use actual source timestamps, including a non-30fps fixture. Leave automatic transcription, tracking and model selection out until that slice works. Keep independent selection usable when export prerequisites are absent.

**Decisive missing evidence:** a real crop/edit-list contract, exact timing and lost-subject handling on the encoded artifact, plus listening/context review. This could later warrant catalog-owned helper code, but a complete project pilot should settle the interface before generalizing it.

## 8. polish-animations: A, retain/refine before combination

Do not add a dependency on loop-engineering merely to move repeated prose. The current explicit coordinator owns source-bound row states, bounded rounds, finding dispositions, independent review, rendered acceptance and no-commit completion. Its existing companions are declared with honest missing-phase behavior (`skills/polish-animations/SKILL.md:9-21`). Another implicit companion can make single-bundle use worse.

Keep the callable name and self-contained orchestration for now. Reconcile its already pending unique-run-state fix. Condense generic text locally if a comparison shows no lost state or recovery behavior. A task-owned plan can hold progress without a new shared engine.

**Decisive missing evidence:** at least two concrete orchestration consumers with the same changing contract, a meaningful maintenance reduction, and a packaging/migration design that preserves explicit invocation and standalone failure reporting. Command-table overlap and line count are insufficient. A thin alias that points into an uninstalled sibling is a regression.

## Roadmap implication

Call these **pilots**, not approved rebuild work. Begin with the supplied-input clip export or a selected mixed-document reconciliation because each can produce a complete, inspectable artifact with current tools. Review existing pending corrections first. Promote shared machinery only after real consumers establish its boundary. Preserve current names, source evidence and useful code until a candidate proves the same contracts with less repeated work.
