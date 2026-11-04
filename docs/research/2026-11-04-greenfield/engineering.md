# Engineering skills: Greenfield assessment

Observed November 4, 2026. Merged source `4fc370754e709518d3b2e32fe1395fa84d8642e4`. Assessment only; parent verification and independent cross-review remain separate. No skill, script, runtime, account, dependency or Git state changed by this lane.

## Findings

The strongest rebuild candidates are app-verifier and codebase-metrics. The former now overlaps native Claude recipe capture, but still owns portable safe fixture and feature evidence. The latter ships useful arithmetic/provenance machinery, but should begin with the actual assessment question rather than a compulsory product score. These are design hypotheses, not measured improvement claims.

No engineering skill is recommended for immediate deletion. Most have a narrower user outcome or authority boundary than the external comparator. Real external machinery exposes conditional gaps in readiness collection, structural variant queries and repeatable loops; it does not authorize a new scanner, provider, index or scheduler.

## Per-skill decisions

- [agent-readiness](engineering/agent-readiness.md): refine, P1, confidence medium.

- [app-verifier](engineering/app-verifier.md): rebuild, P1, confidence high.

- [encode-correction](engineering/encode-correction.md): keep, P2, confidence high.

- [find-bug-variants](engineering/find-bug-variants.md): refine, P1, confidence medium.

- [find-docs](engineering/find-docs.md): keep, P2, confidence high.

- [graph-engineering](engineering/graph-engineering.md): refine, P1, confidence high.

- [loop-engineering](engineering/loop-engineering.md): refine, P1, confidence medium.

- [postgres-investigate](engineering/postgres-investigate.md): refine, P2, confidence high.

- [reconcile-metric](engineering/reconcile-metric.md): keep, P2, confidence high.

- [review-integration](engineering/review-integration.md): refine, P1, confidence medium.

- [review-source](engineering/review-source.md): keep, P2, confidence high.

- [security-audit](engineering/security-audit.md): refine, P1, confidence high.

- [simplify-code](engineering/simplify-code.md): refine, P2, confidence medium.

- [to-spec](engineering/to-spec.md): refine, P1, confidence high.

- [tune-tests](engineering/tune-tests.md): refine, P1, confidence high.

- [codebase-metrics](engineering/codebase-metrics.md): rebuild, P1, confidence medium.

- [compare-experiments](engineering/compare-experiments.md): keep, P2, confidence high.

## Source ledger

Every code link below pins the inspected repository revision. Dates are commit dates, not proof that each named skill changed on that day. Rights attach to the inspected material; no prose or code was copied. Living native documentation is dated by observation.

| ID | Primary source | Revision/date | Rights | Inspection and limits |
| --- | --- | --- | --- | --- |
| legibility | [OpenAI agentic-legibility](https://github.com/openai/build-hours/blob/6ada288c768249573c6770e1b7983de29690bcf5/24-api-codex/skills/agentic-legibility/SKILL.md) | `6ada288c768249573c6770e1b7983de29690bcf5`, 2026-07-24T03:19:27Z | MIT | Complete entrypoint; score_repo.py function/discovery excerpts. No execution; seven repository-visible heuristic metrics, not runtime quality. |
| webtest | [Anthropic webapp-testing](https://github.com/anthropics/skills/blob/ca45fc496a3436251f191354091d557da31c15b5/skills/webapp-testing/SKILL.md) | `ca45fc496a3436251f191354091d557da31c15b5`, 2026-10-28T19:20:38Z | Apache-2.0 | Complete entrypoint and with_server.py lifecycle code; no execution. Bundled port-polling server helper differs from visible feature readiness. |
| mattarch | [Matt Pocock architecture review](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/improve-codebase-architecture/SKILL.md) | `4ae2317ddb22b046e26455e4f9c9b3aaaf62212d`, 2026-10-31T14:23:30Z | MIT | Complete entrypoint; no HTML renderer or dependent skills executed. |
| mattretro | [Matt Pocock retro](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/retro/SKILL.md) | `4ae2317ddb22b046e26455e4f9c9b3aaaf62212d`, 2026-10-31T14:23:30Z | MIT | Complete entrypoint; history/environment proposals, no prevention engine exercised. |
| mattspec | [Matt Pocock to-spec](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/to-spec/SKILL.md) | `4ae2317ddb22b046e26455e4f9c9b3aaaf62212d`, 2026-10-31T14:23:30Z | MIT | Complete entrypoint; tracker publication and setup coupling not executed. |
| mattreview | [Matt Pocock code-review](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/code-review/SKILL.md) | `4ae2317ddb22b046e26455e4f9c9b3aaaf62212d`, 2026-10-31T14:23:30Z | MIT | Entrypoint retrieved; two-axis standards/spec workflow examined. Not a source-wide audit or runtime benchmark. |
| superdebug | [Superpowers systematic-debugging](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging/SKILL.md) | `22f0b463e7a5e579904dd6211a520321035526f7`, 2026-11-03T22:17:07Z | MIT | Root cause and phased workflow excerpts; no project trial. Adjacent diagnosis, not variant search or metric reconciliation. |
| superverify | [Superpowers verification-before-completion](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion/SKILL.md) | `22f0b463e7a5e579904dd6211a520321035526f7`, 2026-11-03T22:17:07Z | MIT | Complete entrypoint; procedural verification gate only, not a collector. |
| superreview | [Superpowers requesting-code-review](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/requesting-code-review/SKILL.md) | `22f0b463e7a5e579904dd6211a520321035526f7`, 2026-11-03T22:17:07Z | MIT | Entrypoint retrieved and review-dispatch contract inspected; no independent reviewer run. |
| context7 | [Context7 Codex skill](https://github.com/upstash/context7/blob/1496b428efb35acb7bd6a1da98e50fd1d3dccdcc/plugins/codex/context7/skills/context7-mcp/SKILL.md) | `1496b428efb35acb7bd6a1da98e50fd1d3dccdcc`, 2026-11-04T12:47:57Z | MIT | Complete entrypoint and root license; exact-ID resolve/query routing, no service call. Not proof of every library/version coverage. |
| postgres | [Supabase Postgres best practices](https://github.com/supabase/agent-skills/blob/c9be0e931b7930f7d02126d04774d904c381e7d7/skills/supabase-postgres-best-practices/SKILL.md) | `c9be0e931b7930f7d02126d04774d904c381e7d7`, 2026-10-02T12:34:48Z | MIT | Complete entrypoint/category routing and license; rule corpus and database execution not exhaustively reviewed. |
| variants | [Trail of Bits variant-analysis](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/variant-analysis/skills/variant-analysis/SKILL.md) | `470419e16f97e112d01fc32f4898aea1755015d9`, 2026-11-04T17:07:05Z | CC-BY-SA-4.0 | Complete entrypoint plus Python Semgrep template; references/workflow not exhaustively reviewed or run. Template requires calibration. |
| auditcontext | [Trail of Bits audit-context-building](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/audit-context-building/skills/audit-context-building/SKILL.md) | `470419e16f97e112d01fc32f4898aea1755015d9`, 2026-11-04T17:07:05Z | CC-BY-SA-4.0 | Complete entrypoint; declared per-function dossier/workflow, not an executed audit. |
| mutation | [Trail of Bits mutation-testing](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/mutation-testing/skills/mutation-testing/SKILL.md) | `470419e16f97e112d01fc32f4898aea1755015d9`, 2026-11-04T17:07:05Z | CC-BY-SA-4.0 | Routing, commands and result-state sections for mewt/muton; campaign engine not run. |
| maturity | [Trail of Bits code-maturity-assessor](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/building-secure-contracts/skills/code-maturity-assessor/SKILL.md) | `470419e16f97e112d01fc32f4898aea1755015d9`, 2026-11-04T17:07:05Z | CC-BY-SA-4.0 | Purpose, scoring and category sections; blockchain-specific rubric, no assessment run. |
| tobloop | [Trail of Bits code-improver](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/code-improver/skills/code-improver/SKILL.md) | `470419e16f97e112d01fc32f4898aea1755015d9`, 2026-11-04T17:07:05Z | CC-BY-SA-4.0 | Complete entrypoint; workflow implementation retrieved but not fully inspected. Scope/ledger guarantees are documented, runtime unverified. |
| sarif | [Trail of Bits SARIF parsing](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/static-analysis/skills/sarif-parsing/SKILL.md) | `470419e16f97e112d01fc32f4898aea1755015d9`, 2026-11-04T17:07:05Z | CC-BY-SA-4.0 | Entrypoint routing and supported-workflow excerpt; not a complete parser implementation review. |
| java-mut | [GroupCDG PiTest mutation skill](https://github.com/GroupCDG-Labs/mutation-skill/blob/51cd28697119f4288a49699f13488c29f219c182/skills/mutation/SKILL.md) | `51cd28697119f4288a49699f13488c29f219c182`, 2026-08-12T10:57:23Z | UNVERIFIED | README and supported-project/configuration/result-prioritization sections; README requires an Arcmutate Pro license. No root LICENSE was discovered in the queried tree; no reuse proposed. |
| graphify | [Graphify](https://github.com/Graphify-Labs/graphify/blob/59b5ab1151e031fb42e39cfc9a50bf96f2d57ae0/graphify/skill-vscode.md) | `59b5ab1151e031fb42e39cfc9a50bf96f2d57ae0`, 2026-11-03T22:34:27Z | Apache-2.0 | Entrypoint first 100 lines and README capability excerpts; no AST/semantic implementation or runtime evaluation. Distinguish documented extraction from authored evidence. |
| taskdag | [Graph task execution](https://github.com/gwaghmar/graph/blob/b11e0d50cd5ec4c5609a94b19cc900d99f59bf72/templates/codex/skills/graph/SKILL.md) | `b11e0d50cd5ec4c5609a94b19cc900d99f59bf72`, 2026-08-09T04:23:42Z | MIT | Complete Codex entrypoint and README excerpts; task dependency scheduling is distinct from a code dependency graph. Runtime unverified. |
| autoresearch | [Claude Code autoresearch](https://github.com/sderosiaux/claudecode-autoresearch/blob/c5fca23f7beab20d4eed65d796747116e458c51c/skills/create/SKILL.md) | `c5fca23f7beab20d4eed65d796747116e458c51c`, 2026-10-12T21:00:11Z | MIT | Retained create/plugin setup, guards, profiling and benchmark sections; root README now describes a JVM-first development-preview workbench with estimated accounting and refused strict Claude billing caps. Scripts not fully reviewed/executed. |
| skillopt | [Microsoft SkillOpt-Sleep](https://github.com/microsoft/SkillOpt/blob/01e41dbcdf9ea6e20d6428c152c14178bd1c80f3/plugins/codex/skills/skillopt-sleep/SKILL.md) | `01e41dbcdf9ea6e20d6428c152c14178bd1c80f3`, 2026-11-04T21:12:33Z | MIT | Codex entrypoint cycle, configuration, adoption, source and scheduling sections; held-out gate documented, engine/runtime not evaluated. |
| glrecon | [Anthropic GL reconciliation](https://github.com/anthropics/financial-services/blob/60565064557ca77b12f62aa7877f365d111c129d/plugins/agent-plugins/gl-reconciler/skills/gl-recon/SKILL.md) | `60565064557ca77b12f62aa7877f365d111c129d`, 2026-10-28T17:23:23Z | Apache-2.0 | Complete short procedure for normalize/match/classify; financial domain, no runnable connector/calculation verified. |
| apicontract | [SDLC API contract design](https://github.com/shafibabar/SDLC-Artifact-Factory/blob/53af4ce5a79c5fe9b255c5a6c4d26ebbfb29be9d/skills/api-contract-design/SKILL.md) | `53af4ce5a79c5fe9b255c5a6c4d26ebbfb29be9d`, 2026-11-01T19:39:13Z | AGPL-3.0 | Purpose/OpenAPI and contract-design sections; scaffold/validator names documented, implementation not inspected or run. |
| abtest | [Uxcel controlled experimentation](https://github.com/Uxcel-Lab/product-skills/blob/5007cd0241ccaa51ae2e4681f9618912dc10e239/pm/processes/experimentation-ab/SKILL.md) | `5007cd0241ccaa51ae2e4681f9618912dc10e239`, 2026-07-02T10:12:35Z | MIT | Prerequisites, core experiment method and context decision sections; product randomized experiments, not paired engineering timings. |
| metricdiag | [OpenAI metric-diagnostics](https://github.com/openai/plugins/blob/b767f8fa3be1a22b093127dd59956c91ecffca9d/plugins/data-analytics/skills/metric-diagnostics/SKILL.md) | `b767f8fa3be1a22b093127dd59956c91ecffca9d`, 2026-11-03T23:23:35Z | UNVERIFIED | Definition/source/driver/decomposition and reporting sections inspected. Root LICENSE route unavailable; do not redistribute. No connected sources queried. |
| claude-native | [Claude Code bundled run/verify/simplify](https://code.claude.com/docs/en/skills#run-and-verify-your-app) | `living page`, Observed 2026-11-04 | Living-page rights unestablished | Run/verify recipe and commit integration sections, lines 135-155 in fetched page; native installed state not tested. |

## Search ledger

At least one tailored live web query was issued per skill. Search results were leads; primary files above support the comparisons. Additional narrowing searches covered API contracts, codebase metrics, current Graphify and OpenAI metric diagnostics. Negative or irrelevant search results are not proof of absence.

- agent-readiness: `Claude Code Codex skill agent readiness repository audit AGENTS skills`. Follow-up primary candidates are named in that skill section.

- app-verifier: `Claude Code Codex skill app verification browser testing webapp testing`. Follow-up primary candidates are named in that skill section.

- encode-correction: `Claude Code skill encode correction learning repeated mistakes architecture`. Follow-up primary candidates are named in that skill section.

- find-bug-variants: `Claude Code skill variant analysis find bug variants trailofbits`. Follow-up primary candidates are named in that skill section.

- find-docs: `Claude Code Codex skill exact version documentation retrieval context7 find-docs github`. Follow-up primary candidates are named in that skill section.

- graph-engineering: `Claude Code Codex skill graph engineering dependency impact graph codegraph github`. Follow-up primary candidates are named in that skill section.

- loop-engineering: `Claude Code skill experiment improvement loop benchmark optimization github`. Follow-up primary candidates are named in that skill section.

- postgres-investigate: `Claude Code Codex PostgreSQL investigation query plan skill github`. Follow-up primary candidates are named in that skill section.

- reconcile-metric: `Claude Code Codex skill reconcile metric dashboard aggregate data quality github`. Follow-up primary candidates are named in that skill section.

- review-integration: `Claude Code skill API integration contract review frontend backend github`. Follow-up primary candidates are named in that skill section.

- review-source: `Claude Code Codex source code audit review skill github`. Follow-up primary candidates are named in that skill section.

- security-audit: `Claude Code Codex security audit threat modeling skills trailofbits github`. Follow-up primary candidates are named in that skill section.

- simplify-code: `site:github.com "SKILL.md" "simplify" "Claude"`. Follow-up primary candidates are named in that skill section.

- to-spec: `site:github.com "SKILL.md" "spec" "mattpocock"`. Follow-up primary candidates are named in that skill section.

- tune-tests: `site:github.com "skills" "test" "mutation" "Claude"`. Follow-up primary candidates are named in that skill section.

- codebase-metrics: `site:github.com "skill" "codebase" "quality" "rubric"`. Follow-up primary candidates are named in that skill section.

- compare-experiments: `site:github.com "skill" "paired" "experiment" "benchmark"`. Follow-up primary candidates are named in that skill section.


## Checked sources that did not justify adoption

Cloudflare skills was pinned during discovery, but its current tree targets platform services and performance rather than a general whole-system audit; it was not used as a security-audit replacement. The task-DAG graph source was retained as an explicit non-equivalent comparator. PiTest/mewt setup guidance does not justify replacing the general test-preservation ledger. Auto-installed hooks, unrestricted benchmark edits, mandatory providers and indefinite optimization from external tools were not adopted.

## Process lessons and limits

A broad four-query web batch returned substantial news and irrelevant aggregators. Narrow primary-repository queries found useful exact entrypoints. Repeated similar words hid different artifacts: code graph versus task DAG, score arithmetic versus measured product quality, metric movement versus reconciliation, and launching an app versus proving a safe feature state. The artifact comparison matters more than vocabulary overlap.

The source tree route for a generic Trail of Bits static-analysis SKILL.md returned 404. Its real codeql, semgrep and sarif-parsing entries were discovered in the pinned tree instead; SARIF routing was inspected. GroupCDG root reuse rights were unverified, and the OpenAI plugins root LICENSE route was unavailable. No reuse is proposed from either. External runtime and implementation guarantees remain documented claims unless specifically described as inspected code.

All 17 local entrypoints were read. Core references and code were inspected by relevance, not the complete external/local reference trees. Local evidence is current merged source; pending entrypoint changes were read separately. Parent must compare actual dirty changes against their original HEAD before classifying a difference as new work. No tests, native selection trials, browser sessions, scanners, database reads, model loops or blind controls were run by this lane. This report makes no current ranking, speedup, quality certification or deletion approval claim.

## Validation and recheck

PASS: assigned set contains 17 unique skills, with 17 source fingerprints, 17 tailored query records and two qualified comparators each. This validates report coverage only. NOT RUN: behavioral comparison, runtime/installed-state validation and parent catalog gate. Recheck named source, license and installed version before any implementation or reuse. Test proposed boundaries with actual selection and task outcomes before a split, merge or retirement.
