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
