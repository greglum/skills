# Harness Tooling, Local Model Offload, and Catalog Strategy (2026-11-26)

Synthesis of independent November 2026 tooling benchmarks, local multi-slot workstation
architecture, and cross-repository engineering patterns feeding this catalog update.

## 1. CLI and Context-Efficiency Tooling Findings

Independent paired evaluations through November 2026 show that rewriting or compression shims
often miss advertised savings once prompt-cache invalidation, permission-classifier denials, and
retry overhead are counted:

| Tool category | Measured finding | Operational decision |
| --- | --- | --- |
| Shell output rewriters | Auto-rewriting `PreToolUse` mutations invalidate auto-mode classifier reviews across companion tool calls in the same turn and show flat-to-negative net billed cost across general commands. | Narrow hooks strictly to high-output single build/test/lint commands, or keep explicit invocation only. |
| Implementation minimalism guides | On-demand skill guidance that keeps solution diffs minimal reduced both code size and billed cost in independent paired tests when loaded lazily without SessionStart hooks. | Keep minimal-diff guidance on demand; keep rules concise. |
| Terseness proxies | Fixed-prosody proxies and extra wrapper skills show ~0% net cost change when they duplicate concise plain-English rules. | Retire redundant terseness proxies and wrappers. |
| Language servers (LSP) | Verified LSP diagnostics and references cut exploratory read/grep turns, provided server binaries (`typescript-language-server`, `pyright-langserver`, `jdtls`, `rust-analyzer`) exist on PATH. | Verify LSP binary presence directly in harness health checks. |
| Structural search (`ast-grep`) | Deterministic AST pattern queries answer structural refactors without index maintenance or model calls. | Prefer CLI plus targeted skill over heavy experimental MCP daemons. |
| Local code search (`Semble`, `CodeGraph`, `QMD`) | Local hybrid keyword+embedding search and updated AST graph indexes eliminate speculative multi-file reads; avoid unconditional prompt-submit injections. | Load graph/search tools explicitly on demand. |

## 2. Disk-First Local Model Offload Architecture

Supplied-text local worker tools fail on ROI when a cloud parent pays input and output tokens to
read files into its own context and serialize bounded snippets across MCP. Flipping the boundary
to disk-first read-only MCP workers keeps raw files, noisy logs, and full screenshots outside the
frontier context window:

1. **Deterministic pre-filter before inference:** Strip ANSI escapes, passing test chatter,
   duplicate stack frames, lockfiles, resolved review comments, and binaries at zero tokens.
2. **Parallel map, dense reduce, capped responses:** Run bounded parallel slots on fast local
   coding MoE weights (`qwen3.6`) and synthesize across files with a dense reviewer (`qwen3.8`),
   returning cited JSON packets capped around 1,500 tokens (`~6,000` chars) with `path:line`
   anchors and `missing_context`.
3. **Residency and leak governance:** Avoid double-loading identical weights across overlapping
   local daemons (`Ollama` + separate `llama-server` ports). Query live `/api/ps` VRAM usage
   against a hard working-set ceiling before loading large on-demand models, recycle dense MLX
   models on memory drift (`ollama/ollama#17875`), and persist metadata-only byte/token metrics
   without logging raw code or prompts.

## 3. Cross-Repository Failure Modes Folded Back into the Catalog

Reviewing recent multi-worktree engineering history surfaced four repeatable failure classes now
encoded into catalog skills:

- **Global hook clobbering (`core.hooksPath`):** Installing repository hook managers can overwrite
  a shared global `pre-commit` dispatcher, silently disabling staged file-size gates and breaking
  repo-local hook chaining. Encoded into `harness-health` and `agent-readiness`.
- **Async epoch and stream races:** Reopened UI tabs, interrupted model selections, reconnected VM
  watchers, and stale PR reply handlers need explicit generation/epoch fencing, superseded buffer
  pruning, and fresh authoritative state reads. Encoded into `state-machine-audit`.
- **Boundary validation on local origins and archives:** Dashboard proxies, update downloaders, and
  archive extractors need strict loopback origin pinning, protocol-relative (`//host`) rejection,
  streaming size/checksum caps, zip-header bounds, and `O_NOFOLLOW` descriptor checks. Encoded into
  `security-audit`.
- **Client surface parity & CI fixture isolation:** Mobile/web and CLI/desktop surfaces drift on
  search ranking, feature gates, keyboard shortcuts, and refresh state unless verified side by side;
  test suites creating temporary git repos fail in clean CI unless fixture git identities are passed
  explicitly. Encoded into `client-parity`, `local-offload`, `agent-readiness`, `create-pr`, and
  `land-pr`.
