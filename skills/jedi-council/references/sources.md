# Research sources and provenance

Reviewed December 8, 2026. This bundle is original prose and deterministic Python tooling synthesized from empirical multi-agent deliberation research and production coding-agent council patterns. No upstream source code or text is copied verbatim.

## Primary sources

1. **Karpathy, A. (`karpathy/llm-council`, November 2025):** Introduced the practical 3-stage LLM Council pipeline: isolated Stage 1 independent responses, Stage 2 anonymized peer review and ranking, and Stage 3 Chairman synthesis.
2. **Verga, P. et al., "Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models" (`arXiv:2404.18796`, 2024):** Demonstrated that heterogeneous cross-family panels (PoLL) reduce intra-model self-bias, correlate better with human judgment than single heavyweight judges, and cut evaluation variance.
3. **Smit, A. et al., "Should We Be Going MAD? A Look at Multi-Agent Debate Strategies for LLMs" (ICML, 2024):** Showed that naive multi-agent debate does not automatically beat simpler voting or ensembling without structured protocols.
4. **Wynn, A., Satija, H., and Hadfield, G., "Talk Isn't Always Cheap: Understanding Failure Modes in Multi-Agent Debate" (2025):** Showed that unmanaged debate degrades performance via sycophancy and conformity, and that mixing weaker models into a strong panel drags down accuracy.
5. **"Debate or Vote: Which Yields Better Decisions in Multi-Agent Large Language Models?" (`arXiv`, August 2025):** Separated voting gains from free-form discussion gains, showing structured aggregation captures most reliability improvements without long debate loops.
6. **Chen et al., "When and Why Does Multi-Agent Debate Fail and Does It Really Underperform?" (`arXiv:2510.20963`, 2025/2026):** Identified debate hacking in both consensus-seeking (`CosMAD`) and zero-sum competitive (`CopMAD`) setups; proposed collaborative non-zero-sum protocols (`ColMAD`) rewarding informative, verifiable critique.
7. **Okawa et al., "Emergence of Biased Consensus in Multi-Agent LLM Debates" (`arXiv:2608.02827`, ICML 2026):** Modeled phase transitions into collective bias in homogeneous panels and showed cross-family heterogeneity suppresses groupthink lock-in.
8. **"What Does Multi-Agent Debate Actually Change?" (`arXiv:2609.08016`, September 2026):** Found that verbal disagreement tone varies with prompting while core selected options remain unchanged in over 90% of multi-turn comparisons, motivating single-round capped peer review.
9. **Anthropic Engineering, "Building Effective Agents" (December 2024) and "Multi-Agent Research System" (2025):** Documented orchestrator-worker, voting, and evaluator-optimizer patterns alongside the `4x` to `15x` token overhead of multi-agent loops, motivating Tier 0 intelligent triage.
10. **Production agentic governance and coding-council implementations (2025 to 2026):** Two-Way vs. One-Way Door autonomy tiering, single-threaded parent writes with read-only advisors, Condorcet plus Borda social-choice aggregation, CLI/MCP coding council patterns (`agents-council`, `llm-council` adapters), and comparative hardening lessons observed across public council skills (`boshu2/agentops` subject-digest staleness, echo-consensus weighting, and `caller_challenge` protection; `microsoft/vscode-team-kit` preliminary-orientation briefs; `affaan-m/ecc` untrusted-block prompt-injection boundaries; `t3dotgg/tstack` anti-scope-creep discipline; `isaac-scarrott/dev-files` ceremony-bloat postmortem and sole-owner specialist findings).
11. **Judge reliability and capability-band routing (`JudgeBench`, `CodeJudgeBench`, `AgentJudgeBench`, 2025 to 2026):** Documented the solving-vs-judging ceiling in coding (~77% to 82% on hard queries), showed that structured rubrics and cross-family diversity outperform raw reasoning-effort scaling on Stage 2 judging, and motivated decoupled capability-band panel selection (`workhorse`, `flagship`, `apex`) with band-preserving failover in [panel selection](panel-selection.md).

## Local departures

- **Deterministic split-door tallying (`scripts/council_tally.py`, `scripts/council_actions.py`):** Replaces ad-hoc LLM vote counting with pure-stdlib per-reviewer order rotation, self/family-vote exclusion with strict eligible quorum, Stage 1 fatal-risk carryover, Condorcet pairwise dominance and cycle detection, Borda count, and action-level Tier 1 / authorized Tier 2 / unapproved One-Way-Door disposition.
- **Execution-first standing approval with scoped safety doors:** Executes ready Tier 1 actions and exact parent-verified Tier 2 user grants immediately (`PROCEED_PARTIAL`, `PROCEED_AUTHORIZED_TARGETS`) with a mandatory Execution Receipt, while isolating unapproved One-Way Doors (`tier2_require_approval`) behind one Decision Packet.
- **Harness neutrality:** Works across T3 Code (`delegate_task`), native swarms/subagents, multi-CLI setups, and fresh isolated single-family fallback with `echo_consensus_warning` and explicit heterogeneity disclosure.

## Recheck trigger

Recheck when empirical consensus protocols or coding-agent harnesses add native blinded multi-model voting primitives, or when this catalog updates cross-provider delegation or authority conventions.
