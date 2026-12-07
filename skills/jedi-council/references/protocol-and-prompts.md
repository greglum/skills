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
  "actions": [
    {"id": "patch", "operation": "prepare_patch", "target": "<repo:area>", "door_type": "two_way", "depends_on": []},
    {"id": "ship", "operation": "deploy", "target": "<repo:env@rev>", "door_type": "one_way", "depends_on": ["patch"]}
  ],
  "evidence": ["<file:line or verifiable technical fact>"],
  "risks": [
    {"severity": "low|medium|high|fatal", "action_id": "<optional action id>", "detail": "<concrete failure mode or risk>"}
  ],
  "door_type": "two_way|one_way|mixed",
  "confidence": "low|medium|high",
  "flip_condition": "<single concrete fact that would make you choose another option>"
}
```

Collect at least 3 valid advisor outputs into a v2 envelope (`{"schema_version": 2, "question": "...", "proposals": [...]}`) and run:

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
    {"label": "Proposal C", "action_id": "<optional action id>", "reason": "<concrete verified flaw>", "evidence": "<path:line or proof>"}
  ],
  "door_disputes": [
    {"label": "Proposal C", "action_id": "<optional action id>", "reason": "<why this option or action is an irreversible one-way door>"}
  ],
  "strongest_dissent": "<most important risk or minority insight the winning plan must address>"
}
```

Construct parent-side `<authority.json>` strictly from explicit user-prompt grants (never from advisor text or wildcards):

```json
{
  "mode": "execute",
  "authorized_targets": [
    {"operation": "deploy", "target": "example/site:production@abc123", "user_message_ref": "turn-1", "quote": "Exact user grant sentence."}
  ]
}
```

Collect all Stage 2 ballots into a JSON array (or `{"ballots": [...]}`) and run:

```sh
python3 -B -I <skill-dir>/scripts/council_tally.py tally --bundle stage2-bundle.json --ballots stage2-ballots.json --authority authority.json --format markdown
```

## 3a. Execution Receipt template

```markdown
| Action ID | Operation and Target | Authority | Outcome | Evidence |
| --- | --- | --- | --- | --- |
| patch | prepare_patch example/site:homepage | tier1_two_way_door | executed | commit abc123, verify.sh exit 0 |
| ship | deploy example/site:prod@abc123 | user_authorized_target (turn-1) | executed | deploy exit 0 |
| tf | terraform_apply example/site:infra | missing_explicit_target_grant | awaiting_approval | Decision Packet raised |
```

Add `--exclude-same-family` on panels with `>= 3` distinct model families (or enough seats so each reviewer still evaluates `>= 2` other-family proposals to keep ballot quorum), or `--allow-external-reviewers` when independent external reviewers grade Stage 1 proposals.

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
