# Comment Classification Rubric

Classify every non-directive comment into exactly one of four categories before deciding edits.
Never invent a fifth bucket. If a comment mixes categories, assign the highest-consequence category
(`Decision Record` > `Excuse` > `Stale` > `Tautology`).

## 1. Tautology

**Definition:** Repeats what identifiers, types, signatures, control flow, or assertions already
show.

**Examples:**
- `# increment counter` above `count += 1`
- `// loop through users` above `for (const user of users)`
- `# Arrange`, `# Act`, `# Assert` inside short unit tests
- Ornamental banners such as `# ---- Helpers ----` or `// === Exports ===`

**Action:** Delete the comment directly. No ADR or issue is needed.

## 2. Stale

**Definition:** Refers to removed code, old parameter names, retired behavior, fixed issues, or
claims that contradict the current implementation. Also includes commented-out dead code.

**Examples:**
- `// Fallback for IE11` when IE11 support was removed
- `# Returns None on timeout` when the function now raises `TimeoutError`
- `# old_v1_handler(req)` left commented out

**Action:** Verify against current source and Git history, then delete the comment (and the dead
commented-out code). If an active caller still depends on the behavior described, reclassify as
`Decision Record` or `Excuse`.

## 3. Excuse

**Definition:** Explains away a hack, fragile assumption, race condition, unfixed defect, missing
validation, or suppressed failure (`TODO`, `FIXME`, `HACK`, `XXX`, `WORKAROUND`).

**Examples:**
- `// Sleep 200ms so the DOM settles before clicking`
- `# Skip validation here because upstream sometimes sends strings`
- `# TODO: handle pagination when results exceed 100`

**Action:**
1. Delete the excuse comment from source.
2. Create a structured draft issue capturing the file/line, the fragile behavior, and a concrete
   remediation path.
3. File the issue in an external tracker (GitHub, Jira, Linear) only with explicit user
   authorization. Otherwise present the drafts in the final report or save them to the agreed
   scratch/backlog file.
4. Do not expand scope to refactor the underlying hack unless the user authorized code behavior
   changes.

## 4. Decision Record

**Definition:** Captures a non-obvious architectural, security, privacy, concurrency, protocol,
compatibility, or legal constraint that code alone cannot communicate and that a future reader
could accidentally break.

**Examples:**
- `# Constant-time compare prevents timing oracle on HMAC tags`
- `// Must drain stream before closing socket or kernel sends RST`
- `# Sorted insertion keeps binary search O(log n) in lookup_span`

**Action:**
1. Check the enclosing module docstring, function docstring, and companion documentation first; if
   those already capture the invariant, treat the comment as `Tautology` (or `Stale` if it
   drifted) instead of writing a duplicate ADR.
2. Extract remaining rationale into an ADR under `docs/adr/` (or the repository's existing ADR
   directory) before deleting the source comment.
3. Group closely related comments, including independent sibling scripts that enforce the same
   invariant, into one coherent ADR rather than creating one file per line.
4. Delete the source comment once the ADR is written and linked or indexed.

## Edge-case rules

- **Contiguous blocks and mixed headers:** Evaluate consecutive comment lines (including blank `#`
  spacer lines) as one logical block, and split mixed headers cleanly: remove usage banners as
  `Tautology` while routing legal or licensing blocks through the license check below.
- **License and attribution headers:** Never silently discard copyright lines, SPDX tags, or
  third-party attribution required by an open-source license. Check `LICENSE`,
  `THIRD_PARTY_NOTICES.md`, and whether the file ships as a standalone bundle. If attribution is
  already recorded centrally and the license allows omitting inline repeats in every distribution
  form, record it as a `Decision Record` reference; otherwise keep the required notice or obtain
  explicit approval before moving it.
- **Tool directives with trailing prose:** Bare tool directives (`# noqa: F401`,
  `# type: ignore[arg-type]`, `// eslint-disable-next-line`, `// @ts-expect-error`,
  `# shellcheck disable=SC2086`) are exempted by the scanner so build and lint gates remain green.
  Still audit any trailing prose attached to a directive (for example `# shellcheck disable=SC2016 # ...`).
  If the prose is an excuse (`-- legacy bug`), strip the excuse prose and draft an issue; if it
  states a real design constraint, move that rationale to an ADR and keep only the bare directive
  (or fix the root issue when authorized).
- **Intentional heuristics vs true excuses:** Separate documented simplicity caveats or design
  tradeoffs from real `Excuse` hacks such as workarounds that split strings to evade overbroad
  secret or leak scanners, suppress errors, or bypass validation.
- **Shared copies and templates:** Repositories often mirror helper scripts or configs across
  multiple directories or sync with an upstream template. Identify shared-copy pairs (for example,
  via parity tests or `diff`) before editing. Classify identical copies identically, edit the
  canonical owner first, propagate to synced copies, and rerun parity tests.
- **Test fixtures and string-embedded code:** Never delete comments inside string literals,
  heredocs, or fixture blobs used to test parsers, linters, or formatters. For real comments in
  test files, distinguish tautological setup narration (`# create user` -> delete) and misplaced
  post-refactor history (`Stale`) from non-obvious platform-emulation choices (such as file-mode
  emulation of sandbox failures -> `Decision Record`) and regression context (`# fails when payload > 64KB`
  -> fold into the test name, test docstring, or an ADR).
- **Public docstrings and API doc comments:** Python docstrings (`"""..."""`) are string tokens
  and are exempted automatically by `comment_audit.py`. JSDoc/TSDoc (`/** ... */`), Javadoc, and
  Rust doc comments (`///`, `//!`) use comment syntax, so `comment_audit.py` includes them in
  inventory and ratchet counts. When auditing a codebase that retains public API doc comments,
  keep verified public contracts that tooling or external callers read (either by keeping their
  ratchet ceilings or adding a doc-comment ignore rule in the repo linter), and delete redundant
  internal `/** ... */` blocks.
- **Newline and syntax preservation:** When deleting inline or block comments in JS/TS or shell,
  preserve line breaks where automatic semicolon insertion or token separation depends on them, and
  confirm with the project's parser, formatter, or test suite.

## Lightweight ADR template

Save as `docs/adr/NNNN-<slug>.md` (use the repository's existing numbering and naming scheme if
one exists).

```markdown
# NNNN. <Short decision title>

- Status: Accepted
- Date: YYYY-MM-DD
- Sources removed: `<path>:<line>`, `<path>:<line>`

## Context

What constraint, failure mode, or external requirement forced this design?

## Decision

What invariant, ordering, or boundary the code enforces today.

## Consequences

What maintainers must preserve when changing this area, and when to revisit the decision.
```

## Draft issue template (for Excuses)

```markdown
### [<slug>] <Short problem title>

- Locations: `<path>:<line>`, `<path>:<line>`
- Problem: What hacky assumption, suppressed check, or missing edge case exists today.
- Proposed fix: Narrowest clean remediation and how to verify it.
```
