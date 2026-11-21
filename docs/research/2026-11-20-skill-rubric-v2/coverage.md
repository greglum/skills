# Skill Coverage Matrix

Starting `origin/main` SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a` (69 skills); 70th skill `delete-comment` added on `e6314e904a7a3915322e40e0f1a5ddcc9d87a22c` (PR #126). Combined post-hardening SHA: `7e41c9d98ebda25e41cd37cc58ab7670409c7fca`.

| Skill | Mode | Base Scorers | Post-Hardening Triggers / Eval | Base Mean | Final M01-M15 Mean | Final Mean | Final Min |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| `acp` | explicit-only | scorer-1 / scorer-2 | static/suppression only | 9.062 | 9.967 | 9.531 | 3.0 |
| `agent-readiness` | automatic | scorer-2 | Agy 5/5+5/5, C13-agent-readiness | 8.500 | 10.000 | 9.812 | 7.0 |
| `analyze-agent-history` | automatic | scorer-3 | tests PASS | 8.812 | 9.900 | 9.438 | 2.5 |
| `animate` | automatic | scorer-4 | Agy 5/5+5/5, C05-animate | 8.500 | 10.000 | 9.812 | 7.0 |
| `app-verifier` | automatic | scorer-5 | static/suppression only | 8.844 | 9.900 | 9.344 | 1.0 |
| `audit-ai-code` | automatic | scorer-6 / scorer-8 | Agy 5/5+5/5, C01-audit-ai-code | 8.469 | 10.000 | 9.750 | 6.0 |
| `bounded-generative-ui` | automatic | scorer-7 | C06-bounded-generative-ui | 8.594 | 9.933 | 9.562 | 4.0 |
| `codebase-metrics` | automatic | scorer-8 | Agy 5/5+5/5, tests PASS | 8.688 | 9.967 | 9.688 | 5.5 |
| `compare-experiments` | automatic | scorer-9 | Agy 5/5+5/5, tests PASS | 8.688 | 9.967 | 9.688 | 5.5 |
| `content-marketing` | automatic | scorer-1 | Agy 5/5+5/5, tests PASS, C10-content-marketing | 8.719 | 10.000 | 9.812 | 7.0 |
| `continue-pr` | automatic | scorer-2 / scorer-5 | Agy 5/5+5/5, C11-continue-pr | 8.594 | 9.900 | 9.625 | 5.5 |
| `create-pr` | explicit-only | scorer-3 | static/suppression only | 9.188 | 9.967 | 9.531 | 3.0 |
| `delete-comment` | explicit-only | rescore-dc-final-2 | tests PASS | N/A (PR #126) | 9.900 | 9.562 | 4.5 |
| `delete-first` | automatic | scorer-4 | Agy 5/5+5/5, C02-delete-first | 8.469 | 9.933 | 9.688 | 6.0 |
| `deslop` | automatic | scorer-5 | Agy 5/5+5/5, tests PASS | 8.531 | 9.933 | 9.656 | 5.5 |
| `deslop-ui` | automatic | scorer-6 | Agy 5/5+5/5, tests PASS | 8.719 | 9.967 | 9.688 | 5.5 |
| `diagram-design` | automatic | scorer-2 / scorer-7 | Agy 5/5+5/5, tests PASS | 8.844 | 10.000 | 9.719 | 5.5 |
| `distribution-draft` | explicit-only | scorer-8 | tests PASS | 9.250 | 9.967 | 9.625 | 4.5 |
| `docs-sync` | automatic | scorer-9 | Agy 5/5+5/5, C09-docs-sync | 8.469 | 10.000 | 9.812 | 7.0 |
| `encode-correction` | automatic | scorer-1 | Agy 5/5+5/5 | 8.562 | 10.000 | 9.625 | 4.0 |
| `extract-documents` | automatic | scorer-2 | tests PASS | 9.250 | 9.967 | 9.500 | 2.5 |
| `find-animation-opportunities` | automatic | scorer-3 / scorer-8 | static/suppression only | 9.000 | 10.000 | 9.438 | 1.0 |
| `find-bug-variants` | automatic | scorer-4 | static/suppression only | 9.312 | 10.000 | 9.438 | 1.0 |
| `find-docs` | automatic | scorer-5 | static/suppression only | 8.781 | 10.000 | 9.438 | 1.0 |
| `fit-surface` | automatic | scorer-6 | tests PASS | 8.875 | 9.967 | 9.500 | 2.5 |
| `global-code-review` | automatic | scorer-7 | Agy 5/5+5/5, C03-global-code-review | 8.531 | 10.000 | 9.750 | 6.0 |
| `graph-engineering` | automatic | scorer-5 / scorer-8 | Agy 5/5+5/5, tests PASS, C14-graph-engineering | 8.781 | 10.000 | 9.812 | 7.0 |
| `guided-review` | automatic | scorer-9 | Agy 5/5+5/5 | 9.438 | 10.000 | 9.719 | 5.5 |
| `harden-skill` | explicit-only | scorer-1 | tests PASS | 9.125 | 10.000 | 9.656 | 4.5 |
| `land-pr` | explicit-only | scorer-2 | static/suppression only | 9.000 | 9.967 | 9.531 | 3.0 |
| `learn-domain` | automatic | scorer-3 | tests PASS | 8.781 | 10.000 | 9.531 | 2.5 |
| `learn-taste` | automatic | scorer-2 / scorer-4 | Agy 5/5+5/5, C07-learn-taste | 8.312 | 10.000 | 9.812 | 7.0 |
| `loop-engineering` | automatic | scorer-5 | static/suppression only | 8.938 | 10.000 | 9.438 | 1.0 |
| `map-data-source` | automatic | scorer-6 | tests PASS | 9.094 | 9.933 | 9.469 | 2.5 |
| `monitor-pr` | automatic | scorer-7 | tests PASS | 8.875 | 10.000 | 9.531 | 2.5 |
| `motion-film` | automatic | scorer-8 | Agy 5/5+5/5, tests PASS | 8.188 | 9.767 | 9.500 | 5.5 |
| `onboard-data` | explicit-only | scorer-8 / scorer-9 | static/suppression only | 9.281 | 10.000 | 9.562 | 3.0 |
| `plan-pr-stack` | automatic | scorer-1 | tests PASS | 9.000 | 10.000 | 9.531 | 2.5 |
| `polish-animations` | explicit-only | scorer-2 | static/suppression only | 9.156 | 9.933 | 9.500 | 3.0 |
| `postgres-investigate` | automatic | scorer-3 | static/suppression only | 9.062 | 10.000 | 9.438 | 1.0 |
| `reconcile-metric` | automatic | scorer-4 | Agy 5/5+5/5 | 8.906 | 10.000 | 9.719 | 5.5 |
| `refresh-worktrees` | automatic | scorer-5 / scorer-6 | Agy 5/5+5/5, tests PASS | 8.844 | 10.000 | 9.719 | 5.5 |
| `repository-cleanup` | automatic | scorer-6 | Agy 5/5+5/5, tests PASS, C12-repository-cleanup | 9.062 | 10.000 | 9.812 | 7.0 |
| `repurpose-long-video` | automatic | scorer-7 | Agy 5/5+5/5, tests PASS | 8.656 | 9.967 | 9.688 | 5.5 |
| `retro` | automatic | scorer-8 | static/suppression only | 8.719 | 10.000 | 9.438 | 1.0 |
| `retro-agent-context` | automatic | scorer-9 | Agy 5/5+5/5, tests PASS, C08-retro-agent-context | 8.781 | 9.967 | 9.781 | 7.0 |
| `retro-agent-friction` | automatic | scorer-1 / scorer-3 | tests PASS | 8.438 | 10.000 | 9.531 | 2.5 |
| `retro-guardrails` | automatic | scorer-2 | Agy 5/5+5/5, tests PASS | 8.531 | 9.967 | 9.688 | 5.5 |
| `retro-verification` | automatic | scorer-3 | tests PASS | 8.719 | 9.967 | 9.500 | 2.5 |
| `review-animations` | automatic | scorer-4 | Agy 5/5+5/5 | 8.656 | 10.000 | 9.625 | 4.0 |
| `review-integration` | explicit-only | scorer-5 | static/suppression only | 9.125 | 9.933 | 9.500 | 3.0 |
| `review-pending-changes` | explicit-only | scorer-6 / scorer-9 | static/suppression only | 8.938 | 10.000 | 9.562 | 3.0 |
| `review-pr` | explicit-only | scorer-7 | static/suppression only | 8.750 | 10.000 | 9.562 | 3.0 |
| `review-recent-commits` | explicit-only | scorer-8 | static/suppression only | 9.312 | 10.000 | 9.562 | 3.0 |
| `review-source` | automatic | scorer-9 | Agy 5/5+5/5 | 8.719 | 10.000 | 9.625 | 4.0 |
| `security-audit` | automatic | scorer-1 | tests PASS, C04-security-audit | 9.031 | 9.967 | 9.531 | 3.0 |
| `simplify-code` | automatic | scorer-2 / scorer-6 | Agy 5/5+5/5 | 8.781 | 9.900 | 9.531 | 4.0 |
| `skill-research` | explicit-only | scorer-3 | tests PASS | 9.156 | 10.000 | 9.656 | 4.5 |
| `social-research` | automatic | scorer-4 | tests PASS | 9.344 | 10.000 | 9.531 | 2.5 |
| `state-machine-audit` | automatic | scorer-5 | static/suppression only | 8.500 | 9.967 | 9.406 | 1.0 |
| `system-anatomy` | automatic | scorer-6 | tests PASS | 9.281 | 10.000 | 9.531 | 2.5 |
| `telemetry-anomalies` | automatic | scorer-3 / scorer-7 | tests PASS, C16-telemetry-anomalies | 9.312 | 10.000 | 9.562 | 3.0 |
| `telemetry-contract` | automatic | scorer-8 | tests PASS | 9.344 | 10.000 | 9.531 | 2.5 |
| `temporal-validation` | automatic | scorer-9 | Agy 5/5+5/5, tests PASS, C15-temporal-validation | 9.094 | 9.967 | 9.781 | 7.0 |
| `thumbnail-production` | automatic | scorer-1 | Agy 5/5+5/5 | 8.750 | 10.000 | 9.625 | 4.0 |
| `to-spec` | automatic | scorer-2 | static/suppression only | 8.844 | 9.933 | 9.375 | 1.0 |
| `tune-tests` | automatic | scorer-3 / scorer-9 | Agy 5/5+5/5 | 8.375 | 9.967 | 9.594 | 4.0 |
| `ui-motion` | automatic | scorer-4 | Agy 4/5+5/5 | 8.562 | 9.900 | 9.531 | 4.0 |
| `web-app-design` | automatic | scorer-5 | tests PASS | 8.531 | 9.967 | 9.594 | 4.0 |
| `write-swift` | automatic | scorer-6 | static/suppression only | 9.062 | 9.933 | 9.375 | 1.0 |
