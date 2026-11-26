# Wave and fleet playbook

Operational detail for multi-agent execution, proof hardening, size-cap discipline, and stacked
delivery across Wave 0 through Wave 4.

## Fleet topology and file-ownership rules

| Wave | Roles | Workspace | Ownership constraint |
|---|---|---|---|
| Wave 0 | Preflight (`preflight_housekeeping.py`) + 4 read-only analysts (`retro-guardrails`, `retro-verification`, `state-machine-audit`, `tune-tests`) | Read-only shared | Zero edits; `occupied_paths` locked out of Wave Plan |
| Wave 1 | `static-constraints` author (+ comment cleanup) | Disjoint branch off `<default>` | Owns schema/lint/token mirrors and constraint checks |
| Wave 2 | `state-machine` author (+ BFS models & regressions) | Disjoint branch or stacked on Wave 1 | Owns runtime state owners, model tests, and regressions |
| Wave 3 | `harness-e2e` author | Stacked on Wave 2 when testing Wave 2 fixes | Owns `.harness.*` helpers, hook tests, and E2E races |
| Wave 4 | Coordinator + 2 blind reviewers (`Correctness & Proof Integrity`, `Contracts, Rules & Boundaries` + `Security` on high-risk paths) | Coordinator-only git/PR ops; read-only reviewers | Reviewers ignore author rationales and report exact file:line findings |

Never let two write workers modify the same branch or overlapping file paths concurrently. When
Wave 2 and Wave 3 share test files (for example a BFS model file that Wave 3 migrates onto a shared
worker harness), keep edits minimal and rebase Wave 3 cleanly with explicit `--onto` after Wave 2
merges.

## Proof-integrity checklist

Every verification claim in Wave 1-3 must resist false-green loopholes:

### Wave 1 (Static constraints and cross-file parity)

- **AST over text scanning:** Use target language parsers rather than ad-hoc regexes for JSX/TSX/Python
  structures (`accept="image/*"` and regex literals trip naïve comment/string scanners).
- **Pre-strip comments and strings before block extraction:** Strip `/* */`, `//`, `#`, and `--`
  comments before matching `:root`, SQL `vector(...)`, or HCL `variable` blocks, and strip `"..."`
  descriptions inside HCL blocks so `description = "default = 512"` cannot mask `default = 1024`.
- **Anchor numbers and match expressions completely:** End numeric captures with explicit delimiter
  lookahead (`(?=\s*(?:[,}]|$))`) so `* 2`, `1e1`, or `1_000` fail loudly; normalize SQL types
  case-insensitively with optional whitespace (`vector\s*\(\s*(\d+)\s*\)`).
- **Compare structured routing rules end-to-end:** Check exact normalized `for_each` strings, array
  order, HTTP status codes, trailing-slash modes, and absence of extra stray route statements, not
  just substring presence.
- **Pin child-process runtimes and timeouts:** Never invoke bare `python3` on PATH when a repo pins
  a newer version; prefer project-pinned runners (`uv run --no-project --python <ver> -- ...`) with
  explicit `timeout` and surfaced `proc.error?.message || proc.stderr`.

### Wave 2 (Bounded models and async entry-point replays)

- **Uniform guard evaluation:** Never short-circuit violation assignment under `if (variant === 'pre-fix-...')`.
  Evaluate the modeled guard cleanly (`allows = variant === 'pre-fix' ? true : session === captured && !domOpen`)
  so deleting the guard in the fixed branch actually breaks the BFS invariant.
- **Deterministic async execution witnesses:** Dynamic `import()` chunks, `requestAnimationFrame`,
  and Promise chains settle across macrotasks, not one or two bare `Promise.resolve()` ticks. Stub
  and flush `rAF` across both callback orderings (before reopen and after reopen), and await a real
  invocation witness (`decodeStarted` promise, spy call, or callback gate) plus macrotask drain
  (`setTimeout(resolve, 0)`) before asserting canceled state remains clean.
- **Explicit Coverage Records:** Name covered production files, state bounds, stubbed platform
  assumptions (including UI-disabled transitions), and exact recheck triggers in a header comment.

### Wave 3 (Shared harnesses and isolated bug-injection proofs)

- **Pure harness boundaries:** Keep worker/network harnesses free of React/Preact/DOM imports so
  Node-environment unit tests can import them without pulling browser globals.
- **Isolated bug-injection proofs:** Stage baseline/mutated copies in OS temp space or an isolated
  scratch clone (never mutate a dirty live checkout). Prove targeted replacement tests pass on the
  fixed code and fail with the expected assertion diff when the specific guard or production fix is
  reverted or deleted. Clean up temporary directories reliably.
- **Matched-policy timing:** Record baseline vs post-change suite runtime under normal priority on
  a quiet host (`host_load.high_load == false`), or mark wall timings `UNAVAILABLE (high load)` and
  rerun once load clears.

## File shape, pre-commit caps, and serial delivery

- **Watch `near_cap_files` before editing:** Respect repository review flags (`450-500` lines),
  hard caps (`800` lines), and token-size pre-commit hooks (`20 KB` / `5,000` tokens). When a new
  constraint suite grows near cap, split independently changing checks (for example cross-file
  schema parity vs domain query parity) into dedicated test files rather than bloating one file.
- **Never commit, push, or switch branches mid-CI:** Local CI locks the worktree and invalidates a
  run if `HEAD` or working tree status changes. Wait for completion notifications before starting
  reviews or post-gate commits.
- **Stacked rebase after squash merge:** After Wave 2 squash-merges to `<default>`, rebase Wave 3
  using the exact Wave 2 commit that `<wave3-branch>` branched from (`merge-base` before Wave 2 was
  rebased or revised) so already-landed Wave 2 commits drop cleanly without conflict:
  ```sh
  git fetch origin <default>
  git rebase --onto origin/<default> <wave2-base-sha-under-wave3> <wave3-branch>
  ```
- **Retry-safe GitHub operations:** On transient network errors, wait and inspect before retrying;
  re-check `gh pr list --head <branch>` before creating a PR; pass `--match-head-commit <reviewed-sha>`
  when merging; and preserve separate `Local:`, `Hosted:`, and `Live:` lines in PR review receipts.
- **Clean termination:** Confirm all swarm workers are killed or idle, all background tasks are
  done, `<default>` is fast-forwarded cleanly, and avoid chaining forced cleanup (`git branch -D`,
  `git worktree remove --force`, `git clean`).
