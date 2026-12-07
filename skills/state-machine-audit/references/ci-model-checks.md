# CI model checks

Load this only when retaining a CI model check or running guard-mutation checks is authorized.

## Tier ladder

Prefer the lightest tier that answers the question:

- **Tier 1:** a zero-dependency bounded explicit-state BFS/DFS explorer inside the repository's
  existing test runner. It replays real historical bug counterexamples, checks invariant properties
  uniformly by evaluating the modeled guard directly across variants (never gating violations
  solely on a `pre-fix-*` flag), proves zero violations across bounded reachable states on the
  fixed logic, and carries an inline coverage record (covered files, bounds, assumptions, and
  recheck trigger). In real entry-point async replays, await an explicit execution witness
  (`requestAnimationFrame` flush, dynamic `import()`, timer, or macrotask drain) before asserting
  post-cancel or post-reopen invariants.
- **Tier 2:** a language-native verifier already present in the project toolchain.
- **Tier 3:** an external checker such as TLA+ or Quint, only when distributed or multi-node scope
  justifies adding the toolchain dependency.

## Guard-mutation checks

When feasible and authorized, run guard-mutation checks only in an isolated scratch copy or
worktree, never mutating a dirty working tree in place. Confirm the expected assertion fails,
rerun on the restored source, and guarantee cleanup of the scratch copy even if execution fails
mid-check. Record each run's command and exit code.
