# Ledger and direction brief

Fill these before judging. Keep them in the working notes or the report, not in the product.

## Chart ledger

One row per chart or KPI tile in scope.

| Screen | Item | Question it answers | Audience | Data job | Current form | Encoding (x, y, color, size) | States handled | Source (file:line, query) | Issues (rule IDs) | Verdict | Severity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Overview | Active users tile | Are we growing this week? | Team leads | Single value with comparison | Number only | n/a | loading only | `src/home/Kpi.tsx:40` | K2, K5 | Refine | P1 |

Data job is one of: magnitude, change over time, ranking, part-to-whole, deviation,
distribution, correlation, flow, spatial, single value.

States are: typical, dense, empty, zero, loading, refreshing, error, stale. Mark each
handled, missing, or not applicable.

## Workflow map

For each screen in scope, one line each: who opens it, what they decide there, which items on
the screen they need for that decision, and what they do next. Items that serve no decision are
candidates for Remove or a move lower on the screen.

## Direction brief

Write once, before edits, and keep every fix inside it.

- Chart library and theme source to keep:
- Surface colors (light, dark):
- Categorical order (up to eight, fixed to entities):
- Sequential ramp (one hue) and diverging ramp (two hues, neutral middle):
- Reserved status colors and their icons or words:
- Number formatter: significant digits, units, suffixes, percent and currency rules:
- KPI tile anatomy: value, comparison label, gap, optional sparkline with window, states:
- Gridline, tick, label, and legend policy:
- Motion policy:
- Lead screen and its top three items:
- Out of scope (new metrics, new libraries, new interactions):

## Acceptance criteria (write before reading results)

- Every item has a question in its ledger row and a verdict with evidence.
- No P0 remains; every P1 is fixed or carries an owner decision.
- The palette check passes per theme, or each failing pair has direct labels.
- Every chart reads without hover and has a text alternative.
- Empty, zero, error, and loading states are distinct where the data can produce them.
- Before and after captures exist for every changed item, light and dark, wide and narrow.
- The parity list passes; the project's checks pass; no new dependency without a yes.
