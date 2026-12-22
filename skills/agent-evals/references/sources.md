# Sources and departures

Observed December 6, 2026. Original synthesis and standalone zero-dependency implementation; no external prompts, datasets, or code copied.

## Primary sources

- Rohit (`@rohit4verse`), 5-step agent eval stack (December 5, 2026, `x.com/rohit4verse/status/2129271149850952005`) and quoted article "how to make your agent time travel" (December 4, 2026, `x.com/rohit4verse/status/2128901552995959238`): binary rubrics from 20-50 failure traces, blind multi-trial isolation (`pass@k` vs. `pass^k`), layered cross-model judges with A/B swap and `unknown` verdict, single-variable hill climbing against a locked 70/30 holdout, capability x regression feature maps with ~95% saturation graduation, and Prophet Arena's time-gated search benchmark (66% Google `before:` leak rate, clock/network/archive controls, three-mode leakage diagnostic, verbatim tool replay).
- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) (January 9, 2026): agent eval anatomy (`Task + Graders + Outcome`), code/model/human grader hierarchy, `pass@k` vs. `pass^k` consistency tradeoffs, capability vs. regression suites, and transcript auditing.
- Hamel Husain and Shreya Shankar, AI Evals methodology (open coding -> axial coding -> failure taxonomy, LLM-judge TPR/TNR calibration over raw accuracy, Cohen's kappa, and Rogan-Gladen prevalence adjustment).
- NIST/CAISI, SWE-bench Verified/Pro, Poolside AI, and Berkeley RDI coding-agent evaluation audits: git-history (`git log`) future-commit leakage, held-out test tampering / reward hacking, outbound network air-gapping, and trajectory auditing.
- OpenAI, Eval-Driven Development and trace grading guidance (2025-2026): treating the full model + harness + tools stack as the evaluated unit and converting trace failure clusters into permanent automated evals.
- Promptfoo, Inspect AI (UK AISI), and Harbor evaluation harness patterns: sandboxed execution isolation, CI quality gates, and reproducible trial receipts.
- Anthropic, Claude Code [`/eval-builder`](https://code.claude.com/docs/en/eval-builder) (observed December 15, 2026): replaying bug-introducing and healthy past PRs through `/code-review`, per-bug recall by majority of trials, noise as comments per healthy-PR review, and `REVIEW.md` tuning with a held-out split.

## Intentional departures

- Ships a zero-dependency Python 3.10+ CLI (`scripts/eval_kit.py` and `scripts/eval_scoring.py`) rather than binding the skill to a specific hosted eval SaaS or search vendor.
- Requires explicit `unknown` verdicts and separates `harness_error` from `pass`/`fail` so infrastructure crashes never masquerade as agent regressions.
- Routes iterative optimization loops to `loop-engineering`, single-skill audits to `harden-skill`, instruction pruning to `prune-agent-context`, and offline paired sample tests to `compare-experiments` instead of duplicating their workflows.
- Grants no extra permissions, provider authority, model pinning, or autonomous deployment rights.

## Recheck triggers

Recheck when agent harness trace formats, cross-model judge calibration guidance, or coding/web sandbox isolation threats change, or when a controlled trial contradicts any threshold default.
