# Sources and Provenance

## Primary Theory and Algorithms

- **Nam P. Suh, *The Principles of Design* (Oxford University Press, 1990) and *Axiomatic Design: Advances and Applications* (Oxford University Press, 2001):**
  - Axiom 1 (Independence Axiom): maintain the independence of functional requirements (`FRs`), satisfied when the design matrix `[A]` linking `FRs` and `DPs` is diagonal (uncoupled) or lower-triangular (decoupled).
  - Axiom 2 (Information Axiom): minimize the information content of the design among candidate designs that satisfy Axiom 1.
  - Theorem 1 (Coupling Due to Insufficient Number of DPs): when the number of `DPs` is less than the number of `FRs` (`n < m`), the design is either coupled or `FRs` cannot all be satisfied.
- **Hall's Marriage Theorem & Dulmage-Mendelsohn Decomposition (A. L. Dulmage & N. S. Mendelsohn, 1958; Kuhn's augmenting-path matching):**
  - Identifies maximum `FR <-> DP` matchings, exact structural deficiency witnesses when no bijection exists, and bipartite block structure.
- **R. E. Tarjan, "Depth-First Search and Linear Graph Algorithms" (*SIAM Journal on Computing*, 1972):**
  - Strongly connected component (SCC) decomposition used after degree-1 row/column peeling to isolate irreducible coupling cycles and produce topological orderings across non-coupled components.

## Local Departures and Operational Rules

- **Software coupling boundary:** Pure utility primitives (logging, math helpers, immutable standard types) are excluded unless they carry shared mutable state or business rules, preventing trivial dense matrices.
- **Uncertain cells (`?`) and worst-case bracketing:** Dynamic dispatch, reflection, or unverified external configuration is tracked as `?` rather than assumed independent (`.`), running both verified and worst-case structural checks.
- **Mandatory Matrix-Before-Refactor Gate:** Analysis must present named FRs, named DPs, filled matrices, shape verdict, and an explicit above-diagonal coupling ledger (naming coupled pairs, cycle links, source evidence, and observable effects when changing the coupled DP) before proposing any refactoring.

## Recheck Triggers

Recheck the schema or classifier behavior if the catalog adopts a shared AST/graph interchange format for automated cell discovery or changes the Python minimum version floor.
