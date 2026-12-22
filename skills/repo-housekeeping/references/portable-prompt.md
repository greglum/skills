# Portable housekeeping prompt

Copy and paste the prompt inside the block below into Antigravity, Codex, or Claude Code in any
repository workspace. It works both when this skills catalog is installed (routing to
`repo-housekeeping`, `preflight_housekeeping.py`, `retro-*`, `encode-correction`, `simplify-code`,
`state-machine-audit`, `tune-tests`, and explicit `delete-comment` or `land-pr`) and standalone
in a fresh repository.

```text
Perform thorough, evidence-backed housekeeping on this repository in verifiable PR-sized steps.

If the installed skills catalog is available, orchestrate with repo-housekeeping (or coordinate
retro-guardrails, retro-verification, encode-correction, simplify-code, state-machine-audit,
tune-tests, and learn-taste); only invoke explicit-only or confirmation-gated skills
(delete-comment, land-pr, land-dirty-work via /name, $name, or plain name, or dead-code removal via delete-first) if I ask,
or name their exact target for me to run. Never weaken or remove security, privacy, legal,
accessibility, or cost-bound checks, and never use --no-verify or AI Co-Authored-By trailers.

Wave 0: Preflight & parallel discovery fleet
- Run deterministic preflight first (preflight_housekeeping.py when installed, or read AGENTS.md,
  CLAUDE.md, REVIEW.md, docs/GATES.md, CI/workflow ownership, active branches, worktrees, open PRs,
  merge holds, dirty paths, and files near line/byte pre-commit caps). Stop on active git ops or
  merge holds, and lock all occupied paths as strictly excluded.
- Fan out parallel read-only analysts for (1) recurring mistakes (retro-guardrails),
  (2) verification escapes (retro-verification), (3) implicit state-machine races, and
  (4) misleading test mocks (tune-tests audit). Verify commit batches reach HEAD (narrow windows or
  raise limits if oldest-first batching caps early) and synthesize one disjoint Wave Plan.

Wave 1: Encode static constraints & clean comments (PR 1)
- Encode encodable constraint/workaround comments and recurring fixes in strict order: architecture
  (single source of truth) -> types/schema -> actionable AST/anchored check naming the fix ->
  behavior test. Keep prose only where mechanical enforcement cannot fit cleanly.
- Prefer language AST parsing over regexes; strip comments and strings before block scans, anchor
  numeric delimiters, match expressions completely, pin child runtimes with explicit timeouts, and
  split independent checks before hitting pre-commit byte/token caps.
- Delete tautological or stale comments while preserving unencoded constraint rationales (or stop and
  recommend delete-comment via /delete-comment, $delete-comment, or plain name if a repo-wide comment ratchet is wanted).
- Prove every new check rejects a real historical bad example and negative drift cases in isolation.

Wave 2: Model & fix concurrency, retry, and state-machine bugs (PR 2)
- Trace implicit state machines, async callbacks, cancellations, close/reopen races, timer/observer
  leaks, and retry/refcounting logic.
- Wire a CI-native model check into the existing test runner first (zero-dependency bounded explicit-
  state BFS/DFS explorer -> language-native verifier -> TLA+/Quint only for distributed scope).
- Evaluate modeled guards uniformly (never gate violations solely on pre-fix flags), await explicit
  execution witnesses (rAF flush, dynamic import, macrotask drain) in async replays, prove pre-fix
  counterexamples fail and bounded fixed states pass with zero violations, and document covered
  files, bounds, assumptions, and recheck triggers.

Wave 3: Audit tests & upgrade misleading mocks (PR 3)
- Replace duplicated or spec-violating stubs (such as synchronous dialog mocks hiding deferred native
  close events or synchronous module mocks masking race ordering) with pure shared harnesses and real
  integration or browser E2E race checks.
- Prove in an isolated scratch copy that every replacement fails when the real production bug is
  injected, and compare baseline vs post-change test timing under quiet host load.
- In authorized cleanup, trim or consolidate redundant tests under the applicable test policy.
  Preserve distinct regression and contract coverage and required checks. Keep uncertain cases.

Wave 4: Gates, blind two-reviewer swarm & serial delivery
- Keep one coherent group per branch/PR. Before merging any PR, run all native checks and local CI
  on the clean final head (never commit or checkout while local CI runs), plus two independent
  read-only reviewers (correctness/proof integrity + repo rules/contracts, and security for high-
  risk paths) ignoring author rationales, capping revisions cleanly.
- Rebase dependent waves cleanly (`git rebase --onto origin/<default> <old-wave-tip> <branch>`) after
  squash merges. Confirm before pushing, opening PRs, or merging, never chain forced branch cleanup,
  and report PR URLs, merge SHAs, proof metrics, separate gate/review receipts, excluded paths, and
  explicit-only next commands.
```
