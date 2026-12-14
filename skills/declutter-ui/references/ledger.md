# Ledger templates

Fill these before any verdict. Keep them in a working file the project ignores or in the report,
so a later reviewer, and a goal evaluator that reads only the transcript, can see the evidence.

## Navigation map

One row per screen. List every switching layer from the outside in.

| Screen | Reached from | Destination control | View switcher(s) | Filters, menus, disclosures | Layers visible | Rules at risk |
| --- | --- | --- | --- | --- | --- | --- |
| Example: Orders list | Sidebar "Orders" | Sidebar | Table / Board | Status filter, Sort menu | 2 | none |

## Screen ledger

One block per screen, top edge to bottom.

| Band or region | Facts shown (value, source) | Actions | Labels | Notes |
| --- | --- | --- | --- | --- |
| Header | Total orders (orders query) | New order (primary) | "Orders" | |
| Summary strip | Total orders (orders query) | | | R1 candidate: repeats header |

For each repeated fact, action, or label, record: place, audience, content, data source, job,
and where it leads. That record is what a Keep or Consolidate verdict cites.

## Finding

| ID | Screen | Rule | Evidence | Severity | Smallest fix | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | Orders list | R1 | after/orders-wide.png; OrdersHeader.tsx:42 | P2 | Drop strip total | Consolidate |

Severity: P0 blocks the primary job, P1 slows it, P2 noise, P3 polish.

## Parity checklist

One row per capability touched by a Consolidate, Remove, or move.

| Capability | Roles | Before | After | Checked on render |
| --- | --- | --- | --- | --- |
| Export orders | All | Header button and summary strip | Header button | yes, after/orders-wide.png |
| Old link to the board view | All | separate page | redirects to list with view=board | yes |

## Report skeleton

1. Scope: screens, platforms, form factors, states; covered and uninspected cells.
2. Navigation map summary: layers per screen, before and after.
3. Findings by rule with evidence, severity, and verdict.
4. Parity checklist, every row checked.
5. Checks run with results; scanner lead counts before and after.
6. Owner decisions as short yes or no questions.
