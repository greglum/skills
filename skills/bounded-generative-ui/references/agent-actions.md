# Safe agent-operated UI action boundaries

Apply these checks when a model or browser agent can discover and invoke UI controls directly, rather than only rendering read-only output.

1. **Unique accessible control names.** Every interactive control an agent can reach needs a visible label or accessible name that uniquely identifies it in its context. Avoid substring collisions (`"Delete"` beside `"Delete project"`), keep modal control labels distinct from underlying page labels while both remain visible to the accessibility or agent tree, and name repeated row actions after their row (`"Actions for Atlas"`).
2. **Explicit human-confirmation, secret, and hidden boundaries.** Mark destructive, financial, external-send, or permission-changing controls so an unapproved agent invocation refuses instead of mutating state (for example, placing `data-agent-confirm` on the final confirming button inside a dialog rather than on the harmless opener trigger or the cancel action). Mark write-only sensitive fields as unreadable to agents, mark off-limits recovery or credential regions as hidden from agent snapshots, and enforce authorization and validation in server/handler logic rather than trusting client attributes alone.
3. **Timeout non-retry safety.** Slow asynchronous UI updates can settle after an agent bridge or tool timeout fires. Never auto-retry a state-changing write on timeout without reconciling whether the first attempt already committed.
4. **Refuse-then-approve test contract.** Prove agent action safety with a deterministic test that inspects every visible control for non-empty accessible names, drives an unapproved protected action and asserts it fails with zero state change, and then replays with explicit approval and verifies the expected end state.

## Provenance

Observed 2026-12-02 from [`vercel-labs/ui` `ui-sdk` `agent-ready.md`](https://github.com/vercel-labs/ui/blob/e60608700278/packages/core/skills/ui-sdk/references/agent-ready.md) (`Apache-2.0`, repo pin `aba5a0ef85cc`). Item 3 (timeout non-retry safety) is a local departure not present in `agent-ready.md` at that revision. Original prose only; no upstream text or code bundled. Recheck when `@ui-sdk/core` reaches `1.0` or when WebMCP (`document.modelContext`) stabilizes across target browsers.
