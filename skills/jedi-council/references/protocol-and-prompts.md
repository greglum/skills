# Deliberation protocol and prompt templates

Use these schemas and templates to keep Stage 1 independent, Stage 2 blinded and anti-sycophantic, and Stage 3 verifiable.

## 1. Decision brief template

Send the exact same brief to every advisor in Stage 1. Omit the parent's preferred answer so advisors do not anchor on it.

```markdown
## Council Decision Brief
- Objective: <what the task must achieve>
- Decision question: <exact choice or direction ambiguity to settle>
- Repository context: <repo root, base commit/branch, relevant path:line references>
- Constraints and repo rules: <language/runtime, file-size limits, test gates, forbidden actions>
- Candidate options (if known): <Option 1, Option 2, ... or "Open: propose the simplest sound option">
- Scope boundary: Read-only analysis only. Do not edit files or run mutating commands.
```

## 2. Stage 1 prompt and JSON schema

Prompt each advisor in parallel with zero cross-visibility:

```text
You are an independent read-only advisor on a multi-model engineering council.
Inspect only the evidence needed for the Decision Brief below. Do not edit files.
Do not mention your own model or provider name in your summary, steps, or risks.
Propose the best option, ground claims in real source paths or verifiable facts,
and explicitly name the strongest failure modes of your own proposal.

Return one JSON object matching this schema:
{
  "advisor_id": "<unique seat id, e.g. seat-1>",
  "provider": "<canonical provider family, e.g. anthropic | openai | google | xai>",
  "model": "<exact executed model id>",
  "option_id": "<short canonical slug, e.g. sqlite-wal or keep-single-service>",
  "summary": "<2-4 sentence recommendation>",
  "steps": ["<ordered concrete implementation step>"],
  "evidence": ["<file:line or verifiable technical fact>"],
  "risks": [
    {"severity": "low|medium|high|fatal", "detail": "<concrete failure mode or risk>"}
  ],
  "door_type": "two_way|one_way",
  "confidence": "low|medium|high",
  "flip_condition": "<single concrete fact that would make you choose another option>"
}
```

Collect at least 3 valid advisor outputs into a JSON array (or `{"question": "...", "proposals": [...]}`) and run:

```sh
python3 -B -I <skill-dir>/scripts/council_tally.py prepare --input stage1.json --output stage2-bundle.json
```

## 3. Stage 2 blind peer-review prompt and JSON schema

Give each advisor ONLY its own rotated entry from `stage2-bundle.json["reviewer_packets"][<advisor_id>]`. Proposals appear under neutral labels (`Proposal A`, `Proposal B`, ...) with all advisor, provider, family, and model metadata stripped and presentation order rotated per reviewer.

```text
You are conducting an anonymous blind peer review under non-zero-sum collaborative rules.
Goal: maximize decision correctness and surface verifiable flaws, not win an argument or flatter peers.

Rules:
1. Evaluate proposals strictly on technical merit, repo evidence, simplicity, and reversibility.
2. Ignore prose length and tone. Penalize unverified assumptions and unnecessary abstraction.
3. Raise a "fatal_objections" entry ONLY for concrete correctness, security, data-loss, or contract defects.
4. Raise a "door_disputes" entry if any proposal marked "two_way" actually crosses a Tier 2 One-Way Door.
5. Return strict rankings from best (index 0) to worst using every proposal label once.

Return one JSON object matching this schema:
{
  "reviewer_id": "<your exact advisor_id>",
  "ranking": ["Proposal B", "Proposal A", "Proposal C"],
  "rubric_scores": {
    "Proposal A": {"correctness_evidence": 4, "simplicity": 5, "risk_reversibility": 4, "execution_clarity": 4},
    "Proposal B": {"correctness_evidence": 5, "simplicity": 4, "risk_reversibility": 5, "execution_clarity": 5},
    "Proposal C": {"correctness_evidence": 3, "simplicity": 3, "risk_reversibility": 4, "execution_clarity": 3}
  },
  "fatal_objections": [
    {"label": "Proposal C", "reason": "<concrete verified flaw>", "evidence": "<path:line or proof>"}
  ],
  "door_disputes": [
    {"label": "Proposal C", "reason": "<why this option is an irreversible one-way door>"}
  ],
  "strongest_dissent": "<most important risk or minority insight the winning plan must address>"
}
```

Collect all Stage 2 ballots into a JSON array (or `{"ballots": [...]}`) and run:

```sh
python3 -B -I <skill-dir>/scripts/council_tally.py tally --bundle stage2-bundle.json --ballots stage2-ballots.json --format markdown
```

Add `--exclude-same-family` when two seats come from the same model family, or `--allow-external-reviewers` when independent external reviewers grade Stage 1 proposals.

## 4. Harness dispatch and read-only enforcement

Use `orchestrate-agents` for live provider discovery and authorized multi-account routing. Enforce read-only advisor isolation in one of two ways:

- **Isolated worktree (preferred when supported):** Dispatch Stage 1 and fresh Stage 2 `delegate_task` advisors with `isolation: "worktree"` and `role: "review"` so no advisor can touch the parent's working tree; discard advisor worktrees after collecting JSON.
- **Shared checkout guard (when worktree omits needed uncommitted edits):** Capture `git status --porcelain` before Stage 1 and after Stage 2; if any file changed unexpectedly, abort execution, inspect/revert the unrequested edit, and record the violation.
- **Single-model fallback:** Run 3 isolated sequential passes with separate analytical lenses and set the true provider/model on every proposal so `council_tally.py` reports `heterogeneity: degraded_single_family`.

## 5. Optional asymmetric lenses (Stage 1)

When candidate options are not yet clear, assign non-adversarial analytical lenses rather than forced "pro vs. con" stances (which trigger cheap-talk debate hacking):

1. **Simplicity and Contracts:** Favors minimal surface area, reversibility, and clean module seams.
2. **Failure Modes and Security:** Focuses on invariants, edge cases, rollback safety, and trust boundaries.
3. **Maintenance and Operations:** Focuses on long-term readability, debugging cost, and verification speed.
