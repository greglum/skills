# Deep module design reference

Reference rules for designing interfaces, auditing shallow module boundaries, evaluating
testability, and rendering offline deepening reports.

## Canonical glossary

Keep these eight terms exact across design notes and audit reports:

| Term | Exact meaning | Avoid substituting |
| --- | --- | --- |
| `module` | Any unit pairing an interface with an implementation (function, class, file, package, or slice). | `unit`, `component`, `service` |
| `interface` | Every fact a caller must know: types, invariants, ordering rules, errors, config, and cost. | `API`, `signature` |
| `implementation` | The internal code behind an interface; use `adapter` when discussing the role at a seam. | `adapter` (when not about a seam) |
| `depth` | Capability and invariants hidden per unit of interface a caller or test must learn. | line-count ratio |
| `seam` | A location where behavior can vary or be swapped without changing caller code (Michael Feathers). | `boundary` |
| `adapter` | A concrete thing filling a slot at a seam to satisfy an interface. | `implementation` (when naming the seam role) |
| `leverage` | Caller benefit from depth: broad capability per unit of learned interface across `N` callers and `M` tests. | `reuse` |
| `locality` | Maintainer benefit from depth: rules, defects, edits, and verification live in one module instead of spreading across callers. | `colocation` |

Depth is not measured by `implementation_lines / interface_lines` because verbose code would score
higher than clean logic. Judge depth by how few assumptions, methods, and parameters callers need
relative to the domain work performed inside.

## Deep vs shallow evaluation criteria

```text
Deep module                              Shallow module
+-----------------------+                +---------------------------------------+
|   Narrow Interface    |                | Wide Interface (many methods, flags)  |
+-----------------------+                +---------------------------------------+
| Hidden state checks,  |                | Thin forwarding or glue logic         |
| ordering, retries,    |                +---------------------------------------+
| and domain invariants |
+-----------------------+
```

Flag a module or cluster of modules as shallow when any of these patterns appear:

- **Pass-through wrapper:** Methods accept the same inputs as an inner module and forward calls
  with minimal or zero invariant enforcement.
- **Parameter or config leakage:** Callers pass flags, intermediate IDs, caches, or partial states
  that the module could derive or own internally.
- **Hidden temporal coupling:** Callers must invoke methods in an undocumented order or reset state
  between calls.
- **Concept scatter:** Changing one rule forces synchronized edits across three or more tiny files
  or helper modules.
- **Test-induced extraction:** Pure helper functions were split into public exports solely so unit
  tests could call them while wiring and orchestration errors survive in callers.
- **Hypothetical seam:** An abstract interface or adapter exists with only one concrete
  implementation and no active testing or substitution boundary.

### The deletion test

To evaluate whether a module earns its interface:

1. Imagine deleting the module and inlining its body directly into every call site.
2. Check what happens to total complexity:
   - If the code becomes simpler or disappears because the module only renamed or forwarded calls,
     collapse or delete it.
   - If validation, error recovery, state invariants, or coordination logic would duplicate across
     `N` callers, the module earns its seam.

## Designing two distinct shapes

When designing a new feature or interface change before coding, avoid proposing cosmetic variants
that keep the same structure with different names. Force at least three axes to diverge between
Candidate A and Candidate B:

| Axis | Option direction 1 | Option direction 2 |
| --- | --- | --- |
| **Seam location** | Coarse workflow seam hiding steps and retries | Lower IO/store seam with explicit orchestration |
| **State ownership** | Module encapsulates and mutates/persists state | Caller passes immutable snapshot; module returns transitions |
| **Caller surface** | Single intent function with structured result | Narrow state machine or explicit step handles |

Compare candidates using a fixed matrix before picking a winner:

| Criterion | Candidate A | Candidate B |
| --- | --- | --- |
| Interface facts caller must learn | ... | ... |
| Single owner per state piece and canonical path per task | ... | ... |
| Locality for likely next change | ... | ... |
| Deletion test and leverage | ... | ... |
| Testability at external seam | ... | ... |

## Testability interface checks

Principle: **the interface is the test surface.** Callers and automated tests cross the same seam.
A module can split internal helpers privately inside its implementation, but tests should target the
external interface rather than bypassing it.

Check every proposed or audited interface against three rules:

1. **Accept dependencies rather than instantiating inline.**
   Pass external gateways, clocks, stores, or network clients through the seam so tests can supply
   real in-memory adapters without monkeypatching imports.

   ```ts
   // Good: seam accepts the external gateway
   function issueShipmentLabel(order: Order, carrier: CarrierClient): LabelResult {
     return carrier.createLabel(buildPayload(order));
   }

   // Hard to test: concrete client instantiated inside implementation
   function issueShipmentLabel(order: Order): LabelResult {
     const carrier = new HttpCarrierClient(process.env.CARRIER_URL);
     return carrier.createLabel(buildPayload(order));
   }
   ```

2. **Return explicit results instead of silent side effects where practical.**
   Compute and return structured outputs or state deltas rather than mutating passed inputs or hidden
   globals, except where the module itself is the explicit state-owning container.

   ```ts
   // Good: explicit output verified directly
   function computeTaxBreakdown(invoice: InvoiceDraft): TaxBreakdown {
     return { subtotalCents: invoice.subtotalCents, taxCents: calcTax(invoice) };
   }

   // Hard to test: caller must inspect mutated input fields
   function applyTax(invoice: InvoiceDraft): void {
     invoice.taxCents = calcTax(invoice);
   }
   ```

3. **Keep the surface area narrow.**
   Combine multi-step ceremonies (`prepare`, `validate`, `commit`) into one atomic call unless
   callers genuinely branch or persist between steps. Fewer methods and fewer optional flags reduce
   test setup permutations and eliminate illegal call orders.

## Deepening-audit ranking and ADR rules

Rate each deepening candidate by impact and risk:

- **Strong:** Located in a high-churn hot spot or repeated bug site; clearly collapses multiple
  shallow files or leaky wrappers into one deep owner; immediately simplifies seam testing.
- **Worth exploring:** Reduces concept scatter or simplifies callers, though migration touches
  several call sites or trades off explicitness for encapsulation.
- **Speculative:** Cleaner conceptually, but current churn is low or payoff depends on uncertain
  future requirements.

Surface existing ADRs (`docs/adr/`) conservatively:

- Skip listing theoretical refactors that an ADR already settled without pain.
- Raise an ADR conflict only when observed code churn or bugs show the decision's premise broke.
  State the ADR ID, the current friction, and why reopening it could pay off.

## Offline HTML and SVG report guidance

When producing an optional HTML deepening report, write strictly to the OS temp directory outside
the repository (`$TMPDIR` or fallback `/tmp`, e.g. `<tmpdir>/architect-modules-<timestamp>.html`).
Never embed external `<script>`, `<link>`, or `@import` URLs (zero Tailwind CDN, zero Mermaid CDN,
zero remote fonts).

Build a self-contained HTML5 document using:

- **Inline `<style>` block:** System font stack (`system-ui, -apple-system, sans-serif`), subtle card
  borders, clear hierarchy, high-contrast pills for `Strong` (green), `Worth exploring` (amber),
  and `Speculative` (slate), and a distinct left-bordered callout for genuine ADR conflicts.
- **Inline `<svg>` diagrams per candidate:** Draw side-by-side "Before (Shallow)" and "After (Deep)"
  diagrams inside each card using native SVG `<rect>`, `<line>`, `<path>`, and `<text>` elements
  with an explicit `viewBox` (such as `0 0 680 200`) and clear caller/seam/implementation labels.
  Visualizing a wide multi-box caller web collapsing into one narrow seam box makes depth gains
  obvious at a glance without JavaScript libraries.
- **Safe HTML encoding:** Escape `<`, `>`, `&`, `"`, and `'` in any file paths, symbol names, or
  commit messages interpolated into the HTML or SVG.
- **Top recommendation summary:** Close the HTML page with a highlighted summary panel naming the
  single highest-leverage candidate to review first and why.

## Source note

Original synthesis drawing conceptual ideas from:

- `mattpocock/skills` (`https://github.com/mattpocock/skills`, `improve-codebase-architecture` and `codebase-design`, commit
  `bbadaa631c37`, MIT License) and `cursor/plugins` (`https://github.com/cursor/plugins`, `pstack/skills/architect`, commit
  `9e278fe4d4ec`, MIT License), observed 2026-11-27. Recheck when upstream module-design or architecture guidance updates.

Local departures: unifies design-before-code sketching and deepening audits under one explicit-only
skill, adds explicit read-only gating before user selection, includes direct fallbacks when companion
skills (`graph-engineering`, `design-interview`, `domain-modeling`) are absent, and removes all
external CDN dependencies from optional HTML deepening reports in favor of self-contained inline CSS
and inline SVG diagrams for offline safety.
