# Ticket Templates and Provenance

## Local ticket template

```markdown
# <NN>: <Ticket title>

**Delivers:** <end-to-end observable behavior, not a layer-by-layer checklist>

**Blocked by:** <NN: Title, ... | None (ready to start)>

## Acceptance criteria

- [ ] <observable check or repository gate>
- [ ] <observable check or repository gate>

## Prototype contract notes (optional)

<Include only decision-critical schema or state excerpts from an approved prototype.>
```

## Issue body template

```markdown
## Parent

<Parent issue title and reference> (include when derived from an existing issue)

## Delivers

<end-to-end observable behavior, not a layer-by-layer checklist>

## Acceptance criteria

- [ ] <observable check or repository gate>
- [ ] <observable check or repository gate>

## Blocked by

<Prerequisite issue keys or URLs, or "None (ready to start)"; omit if set via native dependency links>
```

## Provenance

Conceptual workflow adapted from `mattpocock/skills` (`https://github.com/mattpocock/skills`, `to-tickets`, commit `bbadaa631c37`, MIT License, observed 2026-11-27). Recheck when upstream ticket-slicing guidance updates. This is an original portable synthesis that removes proprietary setup-skill dependencies, enforces explicit write and tracker confirmation rules, grounds slices in `GLOSSARY.md` and `docs/adr/`, and verifies created ticket paths or issue links on readback.
