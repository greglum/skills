# Glossary and ADR Formats

Use these portable formats when establishing or updating domain modeling artifacts. Preserve an existing repository's established ADR path, numbering scheme, or glossary conventions when one is already active.

## Multi-Context Map

Create root `GLOSSARY-MAP.md` only when a repository splits into two or more bounded contexts whose terms diverge. Keep each context's terms in its own `GLOSSARY.md` and note explicit translations at context boundaries.

```markdown
# Glossary Map

Routing map for bounded contexts in this repository. Keep system-wide architecture decisions in `docs/adr/`.

| Context | Glossary | Context ADRs | Owns | Boundary Notes |
| --- | --- | --- | --- | --- |
| Booking | `src/booking/GLOSSARY.md` | `src/booking/docs/adr/` | Slot, Hold, Commitment | Emits a confirmed **Commitment** when capacity is locked; never handles pricing or payouts. |
| Settlement | `src/settlement/GLOSSARY.md` | `src/settlement/docs/adr/` | Obligation, Ledger Entry, Reversal | Translates a confirmed **Commitment** from Booking into a billable **Obligation**; ignores expired **Holds**. |
```

## Domain Glossary

Create `GLOSSARY.md` when the first canonical term is agreed upon. Keep entries strictly free of implementation details: omit file paths, table or column names, endpoint routes, type names, and architecture rationale.

### Term entry template

```markdown
### <Canonical Term>

<Plain domain definition stating what the concept is and when it applies. Reference any other glossary term in **Bold** and state the relationship directly.>

- **Do not confuse with / Avoid:** <Near-neighbor domain concepts and how they differ>. Avoid: *<banned synonym 1>*, *<banned synonym 2>*.
- **Invariants:** <Domain rules that must always hold; write `None` if nothing applies beyond the definition.>
```

### Example glossary snippet

```markdown
# Domain Glossary

## Core Terms

### Slot

Bounded unit of schedulable capacity assigned to one resource and time window. Hosts zero or more **Holds** and at most its capacity limit in active **Commitments**.

- **Do not confuse with / Avoid:** **Hold** (a temporary claim against a Slot). Avoid: *bucket*, *window*, *pool*.
- **Invariants:** Total capacity allocated across unexpired **Holds** and active **Commitments** cannot exceed the Slot's limit.

### Hold

Temporary allocation of capacity inside a **Slot** prior to confirmation. Converts into a **Commitment** if confirmed before its deadline, or expires automatically without penalty.

- **Do not confuse with / Avoid:** **Commitment** (binding once accepted). Avoid: *soft booking*, *pending lock*, *tentative claim*.
- **Invariants:** A Hold applies to one **Slot**, carries a finite expiration instant, and cannot transition into a **Commitment** after expiration.

### Commitment

Binding claim against a **Slot** created from an unexpired **Hold** or an immediate direct grant. Remains active until fulfilled, partially trimmed via a **Release**, or permanently **Voided**.

- **Do not confuse with / Avoid:** **Hold** (non-binding and auto-expiring). Avoid: *reservation*, *confirmed hold*, *ticket*.
- **Invariants:** A Commitment belongs to one **Slot** and remains non-negative across any sequence of **Release** steps.

### Release

Reduction of remaining quantity on an active **Commitment** prior to fulfillment without terminating the remainder.

- **Do not confuse with / Avoid:** **Voided** (ends the entire **Commitment** permanently). Avoid: *partial void*, *amendment*, *adjustment*.
- **Invariants:** Total released quantity cannot exceed the original **Commitment** quantity, and a Release cannot occur after the **Commitment** is **Voided**.

### Voided

Terminal state of a **Commitment** ended prior to fulfillment, freeing remaining capacity while keeping the historical record intact.

- **Do not confuse with / Avoid:** Expired **Hold** (never became binding) or **Release** (reduces active quantity rather than ending the whole **Commitment**). Avoid: *deleted*, *removed*, *dropped*.
- **Invariants:** A Voided **Commitment** cannot return to active status and rejects further **Release** actions.
```

## Architecture Decision Record

Store ADRs at `docs/adr/NNNN-<slug>.md` (4-digit zero-padded sequence and lowercase kebab-case title), or at `<context>/docs/adr/NNNN-<slug>.md` for context-local decisions. Include `- Sources removed: <path>:<line>` when migrating inline rationale with `delete-comment`.

### ADR template

```markdown
# NNNN. <Short decision title>

- Status: Proposed | Accepted | Superseded by [NNNN](NNNN-slug.md)
- Date: YYYY-MM-DD
- Context: <Repository-wide | bounded context name>

## Context

Describe the domain constraint, reversal risk, operational requirement, or scale pressure that forces a structural choice, plus why the winning option may surprise future readers.

## Decision

State the exact boundary, representation, or protocol chosen and the invariant it upholds.

## Alternatives Considered

- **<Alternative 1>:** How it works and the concrete trade-off or failure mode that ruled it out.
- **<Alternative 2>:** How it works and why it lost to the chosen option.

## Consequences

List what becomes simpler, what ongoing costs or strict constraints maintainers must respect, and what trigger would justify revisiting this decision.
```

### Example ADR

```markdown
# 0001. Record terminal void entries instead of deleting commitments

- Status: Accepted
- Date: 2026-03-14
- Context: Booking

## Context

When a **Commitment** ends prior to fulfillment, operators still investigate disputed capacity changes weeks later, and downstream reconciliation depends on immutable historical totals. Removing or overwriting rows in place would erase audit trails and cause downstream **Obligation** tallies to drift whenever corrections arrive out of order.

## Decision

Model **Voided** as an explicit terminal state backed by an immutable append-only transition record rather than deleting or mutating earlier **Commitment** entries. Future changes must preserve the transition history and block any state transition out of **Voided**.

## Alternatives Considered

- **Hard-delete unfulfilled commitments:** Simplifies active queries, but permanently destroys audit evidence and breaks out-of-order downstream reconciliation.
- **Single mutable status flag without transition history:** Preserves the row, but loses when and why the transition happened and permits accidental resets back to active states.

## Consequences

- Downstream consumers and historical audits see a consistent timeline of capacity changes.
- Active-capacity queries must filter out **Voided** records explicitly or read from a derived active projection.
- Revisit only if legal retention rules require hard erasure of historical commitment identities, which would require separated anonymized tombstones.
```
