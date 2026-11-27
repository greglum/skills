# Deduplication, systematic renaming, and simplicity floor

Use this reference when `simplify-code` consolidates duplicate logic or runs a
vocabulary-wide renaming pass across a module, PR, or directory.

## Intent-first deduplication

Compare implementations by intent rather than matching syntax. Two snippets that calculate the
same concept in different style or control flow are one cluster; two look-alikes enforcing
different business rules or external contracts are separate concepts.

Before merging copies automatically, confirm all five behavior dimensions match across every
branch:

1. **Boundaries, rounding, and units.**
2. **Empty, null, and invalid inputs.**
3. **Time zone, locale, and text formatting.**
4. **Errors thrown, wrapped, or swallowed.**
5. **Side effects, ordering, and logging.**

If any branch differs on any of the five dimensions, stop automatic consolidation and present
the copies, their exact differences, and the tradeoff (unify behavior vs. parameterize vs. leave
separate) for a user decision. When re-deriving a consolidated implementation from two similar
copies, re-derive boundary conditions from the domain contract rather than copying one branch
and editing it.

## High-stakes ask-gate

Never consolidate duplicate code automatically when any copy touches money or billing,
authentication or authorization, data migrations, or concurrency and locking, even when the
copies appear behaviorally identical. Report those candidates with file and line locations and
confirm with the user before merging them.

## Safe extraction order

When extracting a shared helper for identical non-trivial copies (two or more copies) or
repeated short expressions (three or more):

1. Write focused tests using examples drawn from each former call site (within the
   repository's test-value policy) before migrating callers so every caller nuance survives.
2. Place pure helpers in the nearest subject-named domain module (or create a subject-named
   module when none exists), never in generic `utils` or `helpers` files.
3. Move single-caller helpers about the shared module's subject into that module in a separate
   step or commit from the extraction, moving existing tests with them.
4. Migrate every call site and delete the old copies; re-run affected tests and gates.

## Systematic renaming and dictionaries

When a scope includes naming cleanup across files or concepts:

- **Vocabulary table first:** list each domain concept, its current names across the scope, and
  one chosen canonical term before editing.
- **Freeze external contracts:** never rename published exports, API routes or fields, database
  tables or columns, serialized keys, event names, environment variables, config keys, CLI
  flags, or framework-required names. Report bad external names instead of breaking callers.
- **Sync dictionaries in the same round:** update project glossaries, ubiquitous-language docs,
  or spell-check word lists (`GLOSSARY.md`, `cspell`, `codespell`) alongside the renames; keep
  historical records (ADRs, changelogs) untouched.
- **Rename before cleaning comments:** finish all renames in a clean passing round before
  auditing comments, because clearer names often render older explanatory comments redundant.

## Simplicity floor

Never remove any of the following in the name of simplification:

- input validation or sanitization at trust boundaries;
- error handling that prevents silent data loss or partial corruption;
- security checks (authorization, escaping, parameterized queries, secret hygiene);
- behavior the user explicitly asked to keep or add.

When an intentional rule exception must remain (for instance, keeping a wide parameter object
or duplicated contract), document the exception reason and a concrete revisit trigger.

## Provenance

- Marek Kirejczyk, [`dont-repeat-yourself`](https://github.com/marekkirejczyk/skills/blob/0d977fe33af334385d781767db0b1b5757ec3446/skills/dont-repeat-yourself/SKILL.md)
  and [`self-documented-code`](https://github.com/marekkirejczyk/skills/blob/0d977fe33af334385d781767db0b1b5757ec3446/skills/self-documented-code/SKILL.md),
  MIT, observed November 25, 2026: 5-point semantic-equivalence check, high-stakes ask-gate,
  caller-example tests before migrating callers, subject helper co-location, vocabulary tables,
  dictionary sync, external-contract freeze, and rename-before-comments ordering.
- [`guard-skills` `clean-code-guard`](https://github.com/amElnagdy/guard-skills/blob/95a54f2e366aafa0c2fd5fb7ee7e9c18e6779bee/skills/clean-code-guard/SKILL.md),
  MIT, observed November 25, 2026: simplicity floor, re-deriving rather than copy-modifying,
  and revisit triggers on rule exceptions.

Original prose only; no upstream text or code copied. Recheck when refactoring or naming policy
changes.
