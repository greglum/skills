---
name: jedi-council
description: Convene a multi-model frontier council to settle ambiguous architecture, design tradeoff, or milestone direction choices, then implement reversible decisions under standing approval instead of pausing to ask. Not for coding swarms (orchestrate-agents), user interviews (design-interview), bug diagnosis (diagnosing-bugs), or surveys (deep-research).
compatibility: Requires Python 3.10+ stdlib (for scripts/council_tally.py) and authorized cross-provider delegation or read-only subagents when available. Without multi-provider delegation, runs isolated sequential passes and records degraded single-family heterogeneity. Installs no packages or hooks.
---

# Jedi Council

Convene a heterogeneous panel of frontier model advisors whenever an agent would otherwise pause to ask the user to choose among competing designs or directions within the requested task scope. Settle reversible decisions through blinded peer review and deterministic voting, then proceed directly into implementation under standing approval.

## Standing approval and door tiers

Classify every decision before convening the council. Standing approval applies only within the requested task scope and only across providers authorized by the user and repository:

| Tier | Door type | Examples | Rule |
| --- | --- | --- | --- |
| **Tier 0** | Trivial or unambiguous | Obvious single-file edit, explicit user instruction, style choice settled by repo rules | **Skip the council.** Decide directly and execute. Never spend multi-model tokens on trivial choices. |
| **Tier 1** | **Two-Way Door** (reversible, in-scope local or branch work) | Architecture forks, module boundaries, API or schema design on a dev branch, milestone sequencing, refactor approach, test strategy, stuck refactor/design loops (`>= 2` failed attempts) | **Standing approval active.** Run the council, verify winning claims against live source, and **immediately implement the settled decision without stopping to ask the user**. |
| **Tier 2** | **One-Way Door** (irreversible, external, or user-gated boundary) | Production writes or deploys, destructive data or DB drops, financial spend, force-pushing or merging protected branches, external messages or public publishing, weakening auth/IAM/security gates, bypassing host/repo permissions, **or any user, repo, or host request to review a plan, approve first, or stay in plan mode** | **Advisory Decision Packet.** Run the council so the user never faces a blank question. Present one concise Decision Packet (winning option, vote tally, verified risks, strongest minority dissent) for explicit approval, while continuing any independent Tier 1 work. |

Never weaken a repository gate, sandbox boundary, plan-mode checkpoint, or explicit user prohibition through council consensus. Consensus is a decision mechanism, never a verification substitute or security bypass.

## When to convene automatically

Invoke this workflow implicitly whenever you hit a genuine Tier 1 decision fork inside the requested scope and would otherwise stop to ask the user:

1. **Competing designs or tradeoffs:** Two or more plausible architectures, data shapes, libraries, or migration paths with real consequences.
2. **Milestone direction pause:** You finished discovery or a phase and would normally pause to ask which direction to take next.
3. **Stuck design or refactor loops:** Two or more failed attempts on an architectural or design approach without a decisive root cause (for isolated runtime bug root-causing, use `diagnosing-bugs` first).

Skip the council when the user asked for an interactive interview (`design-interview`), asked to review a plan before edits (Tier 2), or when private business facts outside the repo (credentials, pricing, external deadlines) are missing. For empirical questions about which prompt, model, skill, or harness performs better, route to `agent-evals` instead of voting when an existing eval suite or user-supplied failure traces exist (or when the user asked to measure); without them, settle reversible Tier 1 design choices by council and mark performance claims unmeasured.

## Panel composition and isolation

1. **Heterogeneous frontier parity:** Select **3 distinct authorized frontier model families** by default (for example Anthropic Claude, OpenAI Codex/GPT, Google Gemini, or xAI Grok). Scale to **5** only for high-blast-radius architecture decisions. Never pad a frontier council with a noticeably weaker model; see [proven patterns](references/proven-patterns.md).
2. **Enforce read-only advisor isolation:** Prompts alone do not enforce filesystem read-only access on shared checkouts. Dispatch advisors in isolated worktrees (discarded after collecting JSON) where supported, or record `git status --porcelain` before Stage 1 and after Stage 2 and abort/revert any unexpected file write before proceeding. Only the parent agent writes product code.
3. **Harness routing and fallback:** Follow `orchestrate-agents` for live provider discovery and authorized multi-account routing (`orchestrator_capabilities` + parallel `delegate_task` in T3 Code, model-pinned subagents in native swarms, or authorized read-only CLIs). If multi-provider delegation is unavailable, run 3 isolated sequential passes with distinct analytical lenses and report `heterogeneity: degraded_single_family`.

## Three-stage deliberation protocol

Resolve `<skill-dir>` from this `SKILL.md` path. Read [protocol and prompt templates](references/protocol-and-prompts.md) before drafting prompts for complex decisions.

### Stage 1: Isolated independent proposals

1. Build one self-contained **Decision Brief** containing: objective, exact decision question, constraints and repository rules, cited file paths or commit revision, candidate options (or open-ended prompt), and reversibility context. Omit the parent's preferred option to prevent anchoring, and keep secrets out of briefs.
2. Fan out the identical Decision Brief to all advisors in parallel with **zero visibility** into one another's outputs. Instruct advisors never to name their own model or provider inside proposal text.
3. Require each advisor to return structured JSON with mandatory `door_type` (`two_way` or `one_way`) and risk `severity` (`low`, `medium`, `high`, or `fatal`). If an advisor times out or returns invalid JSON, retry once or replace it with another authorized frontier advisor; do not proceed to `tally` with fewer than 3 valid proposals.
4. Run the deterministic preparer:
   ```sh
   python3 -B -I <skill-dir>/scripts/council_tally.py prepare --input <stage1.json> --output <stage2-bundle.json>
   ```
   The script reports heterogeneity across canonical model families, records `one_way` flags, strips advisor/provider/model metadata into neutral labels (`Proposal A`, `Proposal B`, ...), and rotates presentation order per reviewer to counter position bias.
5. **Fast-path unanimity check:** If `prepare` returns `fast_path_eligible: true` (all advisors independently chose the exact same normalized `option_id`, at least 2 distinct canonical families participated, `door_type` is `two_way`, and zero `fatal` risks exist) AND the change is local (`<= 3` files, no public/wire/DB/auth contract change), skip Stage 2 and move directly to Stage 3 Chairman verification. Otherwise run Stage 2.

### Stage 2: Blind peer review (capped at 1 critique round)

Do not run open-ended multi-round chat debates; cap peer review at **1** structured critique pass.

1. Dispatch fresh advisor runs (no Stage 1 identity memory) with each advisor's own rotated, anonymized packet from `<stage2-bundle.json>`.
2. Apply **collaborative non-zero-sum critique rules** (`ColMAD`):
   - Score every anonymized proposal on four rubric criteria (`1` to `5`): `correctness_evidence`, `simplicity`, `risk_reversibility`, and `execution_clarity`.
   - Submit a strict ordinal ranking (`1st`, `2nd`, `3rd`, ...).
   - List `fatal_objections` only for concrete, evidence-backed defects; list `door_disputes` if a proposal labeled `two_way` actually crosses a Tier 2 One-Way Door boundary.
3. Collect all ballots and run the deterministic aggregator:
   ```sh
   python3 -B -I <skill-dir>/scripts/council_tally.py tally --bundle <stage2-bundle.json> --ballots <stage2-ballots.json> --format markdown
   ```
   The aggregator enforces quorum (`ballots_counted >= panel_size`), validates exact advisor IDs, excludes self-votes by default (`--exclude-same-family` optional), computes pairwise Condorcet dominance/cycles and Borda count, checks fatal objections and one-way flags across the leader and any tied/cycle co-winners, and emits a Markdown receipt.

### Stage 3: Chairman verification, synthesis, and immediate execution

The parent agent (or a distinct frontier Chairman model) inspects the deterministic tally, original proposals, peer critiques, and every preserved minority dissent:

1. **Verify claims against source:** Consensus is not verification. Check every cited file path, symbol, API, or constraint in the winning proposal and in any `fatal_objection` against the live repository.
2. **Act on the verdict status:**
   - `PROCEED_UNANIMOUS` or `PROCEED_CONSENSUS`: adopt the winner, fold in verified risk mitigations, and proceed immediately to implementation.
   - `RECHECK_FATAL_OBJECTION`: verify each fatal objection against source. If confirmed, patch the winning plan to eliminate the defect or adopt the runner-up (record final disposition: `patched` or `runner_up_adopted`); if refuted with evidence, record the refutation and proceed.
   - `PROCEED_CHAIRMAN_TIEBREAK`: pick the option with lower total system complexity and cleaner reversibility, citing the deciding evidence, and proceed.
   - `ESCALATE_ONE_WAY_DOOR`: stop before the irreversible step, present one concise Decision Packet for explicit user confirmation, and continue any independent Tier 1 work.
   - `INSUFFICIENT_QUORUM`: replace missing ballots or ask the user; never execute under standing approval without quorum.
3. **Implement directly (Tier 1):** Post a one-line status update stating the council verdict and tally, then implement the settled plan immediately under standing approval and run the repository's native build, lint, type, and test gates. A council vote is not an empirical measurement; after a Tier 1 agent or harness decision, note `agent-evals` as the optional post-change regression check rather than a pre-implementation stall.

## Decision receipt contract

Include a compact **Council Decision Receipt** in your final summary (or ADR):

- Decision question, door tier (`Tier 1` or `Tier 2`), verdict status (`PROCEED_UNANIMOUS`, `PROCEED_CONSENSUS`, `PROCEED_CHAIRMAN_TIEBREAK`, `RECHECK_FATAL_OBJECTION` plus final disposition, `ESCALATE_ONE_WAY_DOOR`, or `INSUFFICIENT_QUORUM`).
- Panel roster: requested and executed `family/model` per advisor, quorum count, and heterogeneity (`full_cross_family`, `partial_cross_family`, or `degraded_single_family`).
- Deterministic tally: Condorcet winner (or cycle), self-excluded Borda scores, and normalized self-bias delta.
- Source verification notes, strongest minority dissent preserved, and repository gate results (or Decision Packet awaiting confirmation for Tier 2).

See [proven patterns and failure modes](references/proven-patterns.md) and [research sources](references/sources.md) for empirical provenance.
