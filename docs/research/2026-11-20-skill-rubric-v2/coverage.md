# Skill Coverage Matrix

Starting `origin/main` SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a` (69 skills).

| Skill | Mode | Primary | Secondary | Verifier | Trigger Eval | Mean | Min |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `acp` | explicit-only | scorer-1 | scorer-2 | verifier-1 | not-applicable | 9.062 | 3.0 |
| `agent-readiness` | automatic | scorer-2 | - | verifier-1 | not run | 8.500 | 1.0 |
| `analyze-agent-history` | automatic | scorer-3 | - | verifier-1 | not run | 8.812 | 2.5 |
| `animate` | automatic | scorer-4 | - | verifier-2 | 2/5 pos, 5/5 neg (Claude) | 8.500 | 2.5 |
| `app-verifier` | automatic | scorer-5 | - | verifier-2 | not run | 8.844 | 1.0 |
| `audit-ai-code` | automatic | scorer-6 | scorer-8 | verifier-2 | 5/5 pos, 5/5 neg (Claude) | 8.469 | 1.0 |
| `bounded-generative-ui` | automatic | scorer-7 | - | verifier-3 | not run | 8.594 | 1.0 |
| `codebase-metrics` | automatic | scorer-8 | - | verifier-3 | not run | 8.688 | 1.0 |
| `compare-experiments` | automatic | scorer-9 | - | verifier-3 | not run | 8.688 | 2.5 |
| `content-marketing` | automatic | scorer-1 | - | verifier-1 | not run | 8.719 | 2.5 |
| `continue-pr` | automatic | scorer-2 | scorer-5 | verifier-1 | 5/5 pos, 5/5 neg (Claude) | 8.594 | 1.0 |
| `create-pr` | explicit-only | scorer-3 | - | verifier-1 | not-applicable | 9.188 | 3.0 |
| `delete-first` | automatic | scorer-4 | - | verifier-2 | not run | 8.469 | 1.0 |
| `deslop` | automatic | scorer-5 | - | verifier-2 | 5/5 pos, 5/5 neg (Claude) | 8.531 | 3.0 |
| `deslop-ui` | automatic | scorer-6 | - | verifier-2 | not run | 8.719 | 2.5 |
| `diagram-design` | automatic | scorer-2 | scorer-7 | verifier-1 | not run | 8.844 | 2.5 |
| `distribution-draft` | explicit-only | scorer-8 | - | verifier-3 | not-applicable | 9.250 | 3.0 |
| `docs-sync` | automatic | scorer-9 | - | verifier-3 | 2/5 pos, 5/5 neg (Claude) | 8.469 | 1.0 |
| `encode-correction` | automatic | scorer-1 | - | verifier-1 | not run | 8.562 | 1.0 |
| `extract-documents` | automatic | scorer-2 | - | verifier-1 | not run | 9.250 | 2.5 |
| `find-animation-opportunities` | automatic | scorer-3 | scorer-8 | verifier-1 | not run | 9.000 | 1.0 |
| `find-bug-variants` | automatic | scorer-4 | - | verifier-2 | not run | 9.312 | 1.0 |
| `find-docs` | automatic | scorer-5 | - | verifier-2 | not run | 8.781 | 1.0 |
| `fit-surface` | automatic | scorer-6 | - | verifier-2 | not run | 8.875 | 2.5 |
| `global-code-review` | automatic | scorer-7 | - | verifier-3 | 4/5 pos, 5/5 neg (Claude) | 8.531 | 1.0 |
| `graph-engineering` | automatic | scorer-5 | scorer-8 | verifier-2 | not run | 8.781 | 2.5 |
| `guided-review` | automatic | scorer-9 | - | verifier-3 | not run | 9.438 | 4.0 |
| `harden-skill` | explicit-only | scorer-1 | - | verifier-1 | not-applicable | 9.125 | 4.5 |
| `land-pr` | explicit-only | scorer-2 | - | verifier-1 | not-applicable | 9.000 | 3.0 |
| `learn-domain` | automatic | scorer-3 | - | verifier-1 | not run | 8.781 | 2.5 |
| `learn-taste` | automatic | scorer-2 | scorer-4 | verifier-1 | 2/5 pos, 5/5 neg (Claude) | 8.312 | 1.0 |
| `loop-engineering` | automatic | scorer-5 | - | verifier-2 | not run | 8.938 | 1.0 |
| `map-data-source` | automatic | scorer-6 | - | verifier-2 | not run | 9.094 | 2.5 |
| `monitor-pr` | automatic | scorer-7 | - | verifier-3 | not run | 8.875 | 2.5 |
| `motion-film` | automatic | scorer-8 | - | verifier-3 | 5/5 pos, 5/5 neg (Claude) | 8.188 | 1.5 |
| `onboard-data` | explicit-only | scorer-8 | scorer-9 | verifier-3 | not-applicable | 9.281 | 3.0 |
| `plan-pr-stack` | automatic | scorer-1 | - | verifier-1 | not run | 9.000 | 2.5 |
| `polish-animations` | explicit-only | scorer-2 | - | verifier-1 | not-applicable | 9.156 | 3.0 |
| `postgres-investigate` | automatic | scorer-3 | - | verifier-1 | not run | 9.062 | 1.0 |
| `reconcile-metric` | automatic | scorer-4 | - | verifier-2 | not run | 8.906 | 2.0 |
| `refresh-worktrees` | automatic | scorer-5 | scorer-6 | verifier-2 | not run | 8.844 | 1.0 |
| `repository-cleanup` | automatic | scorer-6 | - | verifier-2 | not run | 9.062 | 2.5 |
| `repurpose-long-video` | automatic | scorer-7 | - | verifier-3 | not run | 8.656 | 2.5 |
| `retro` | automatic | scorer-8 | - | verifier-3 | not run | 8.719 | 1.0 |
| `retro-agent-context` | automatic | scorer-9 | - | verifier-3 | not run | 8.781 | 2.5 |
| `retro-agent-friction` | automatic | scorer-1 | scorer-3 | verifier-1 | not run | 8.438 | 1.0 |
| `retro-guardrails` | automatic | scorer-2 | - | verifier-1 | 5/5 pos, 5/5 neg (Claude) | 8.531 | 1.0 |
| `retro-verification` | automatic | scorer-3 | - | verifier-1 | not run | 8.719 | 1.0 |
| `review-animations` | automatic | scorer-4 | - | verifier-2 | not run | 8.656 | 1.0 |
| `review-integration` | explicit-only | scorer-5 | - | verifier-2 | not-applicable | 9.125 | 3.0 |
| `review-pending-changes` | explicit-only | scorer-6 | scorer-9 | verifier-2 | not-applicable | 8.938 | 3.0 |
| `review-pr` | explicit-only | scorer-7 | - | verifier-3 | not-applicable | 8.750 | 3.0 |
| `review-recent-commits` | explicit-only | scorer-8 | - | verifier-3 | not-applicable | 9.312 | 3.0 |
| `review-source` | automatic | scorer-9 | - | verifier-3 | not run | 8.719 | 1.0 |
| `security-audit` | automatic | scorer-1 | - | verifier-1 | not run | 9.031 | 2.5 |
| `simplify-code` | automatic | scorer-2 | scorer-6 | verifier-1 | not run | 8.781 | 1.0 |
| `skill-research` | explicit-only | scorer-3 | - | verifier-1 | not-applicable | 9.156 | 4.5 |
| `social-research` | automatic | scorer-4 | - | verifier-2 | not run | 9.344 | 2.5 |
| `state-machine-audit` | automatic | scorer-5 | - | verifier-2 | not run | 8.500 | 1.0 |
| `system-anatomy` | automatic | scorer-6 | - | verifier-2 | not run | 9.281 | 2.5 |
| `telemetry-anomalies` | automatic | scorer-3 | scorer-7 | verifier-1 | not run | 9.312 | 2.5 |
| `telemetry-contract` | automatic | scorer-8 | - | verifier-3 | not run | 9.344 | 2.5 |
| `temporal-validation` | automatic | scorer-9 | - | verifier-3 | not run | 9.094 | 2.5 |
| `thumbnail-production` | automatic | scorer-1 | - | verifier-1 | not run | 8.750 | 1.0 |
| `to-spec` | automatic | scorer-2 | - | verifier-1 | not run | 8.844 | 1.0 |
| `tune-tests` | automatic | scorer-3 | scorer-9 | verifier-1 | not run | 8.375 | 1.0 |
| `ui-motion` | automatic | scorer-4 | - | verifier-2 | not run | 8.562 | 1.0 |
| `web-app-design` | automatic | scorer-5 | - | verifier-2 | 4/5 pos, 5/5 neg (Claude) | 8.531 | 5.5 |
| `write-swift` | automatic | scorer-6 | - | verifier-2 | not run | 9.062 | 1.0 |
