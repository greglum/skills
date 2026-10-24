# Agent cost controls: assess the leak before adding tools

Observed October 24, 2026. Status: focused assessment and local documentation harvest.
Base: `main`, `e1a7274fe3f0fec2629eb4864759472e4f1d5792`.
Window: this supplied post and current primary-source observations on October 24.
The researcher chose the local documentation edit under the invoked skill's default scope.

The useful principle is to avoid unnecessary model work and measure cost per accepted
outcome. The story about a Chinese student running 300 bots for under $0.02 each per week
is unverified. The post supplies no student identity, original experiment, workload,
billing export, acceptance results, or reproducible configuration. Its repository list
does not prove that the student used these projects or that combining them caused savings.

The arithmetic implies under $6 per week for 300 bots, compared with an asserted $4,500
baseline, a reduction greater than 750 times. That checks the implication of the numbers,
not their truth. Bot inventory and idle time are poor denominators for productive work.

## Method, scope, and inherited work

The complete supplied text was read. Its author, publication date, original URL and
promoted course URL were absent. Searches for `"300" "Grok" "16-year-old" bots`,
`"300" "bots" "$0.02" Grok`, `"Grok" "$4,500" bots week`, and narrower variants
found no usable original experiment. Unverified is not refuted. The course is UNAVAILABLE
because no link was supplied; no identity is inferred from older Grok research.

All 20 named repository destinations were resolved and their README feature sections
sampled. Truncated links were reconstructed from the supplied owner/project names; the
requests-cache and Semantic Router destinations were matched by project name. This is
bounded capability review, not complete source, security, installation or runtime review.
Further navigation, sponsor links and examples were not recursively crawled. Dependencies
needed to qualify claims were followed into official docs and original research below.
No upstream code or prompt was copied, installed or executed.

Read-only work covered three questions: what the tools do, what qualifies the headline,
and where any lesson belongs. These ran in the parent; no agent workers were needed for
this focused path. Context7 was not available in tool discovery. Official documentation
was used as fallback; no version-specific integration or API recipe is adopted.
Shell network retrieval failed DNS; web retrieval supplied the primary references.

The current catalog, authoring/curation guides, workflow map and prior
[Grok review](2026-10-23-grok-workflow-review.md) and
[pilot](2026-10-23-agent-team-pilot.md) were inspected. The inherited unresolved queue is
the baseline comparison, cross-harness runtime pilot and tool-specific acceptance checks.
They remain unrun. The later video-use report's editing trial is outside this scope.

Existing dirty work was preserved: README, research registry/index, `motion-film/SKILL.md`,
and its `references/genres.md` and `references/sources.md`. This round adds entries to the
three shared documentation files and does not alter those motion-film files. Baseline
diffs, hashes, scope and candidate state are saved in the session's temporary scratch space.

## Twenty-project source ledger

Each row is a living README observation dated October 24, 2026; commit SHA and revision
date are NOT PINNED. No code adaptation depends on these observations. Licenses and model
weight terms require a pinned check before any future reuse. Most license files were not
audited; specific visible qualifications below are leads, not a full rights assessment.
The post's reuse rights are unknown. All descriptions here are original prose.

| # | Maintainer and primary source | Inspected section and supported mechanism | Disposition and limit |
| --- | --- | --- | --- |
| 1 | [unclecode / Crawl4AI](https://github.com/unclecode/crawl4ai) | README, self-hosted versus cloud and Markdown output | Retain extraction principle; defer tool. Browser/hosting cost remains; extraction fidelity needs a trial. |
| 2 | [Firecrawl](https://github.com/firecrawl/firecrawl) | README, feature table and Scrape | Retain selective extraction; defer service. Markdown/JSON output does not prove preservation of every relevant fact. |
| 3 | [feyninc / Chonkie](https://github.com/feyninc/chonkie) | README, basic usage and pipeline | Retain bounded passages; defer ingestion stack. Chunking alone does not choose relevant evidence. |
| 4 | [FlagOpen / FlagEmbedding](https://github.com/FlagOpen/FlagEmbedding) | README toolkit overview; [official reranker definition](https://bge-model.com/Introduction/reranker.html) | Gap: evaluate only for an actual retrieval task. Reranking scores candidates; it cannot recover evidence absent from that set. |
| 5 | [Microsoft / LLMLingua](https://github.com/microsoft/LLMLingua) | README, TL;DR and linked research abstracts | Gap: task-specific compression trial. Token removal is not a guarantee of preserving all constraints. |
| 6 | [RTK maintainers](https://github.com/rtk-ai/rtk) | README, How It Works, supported tools and licensing notes | Retain existing shell filtering. Current docs advertise newer integrations; no local upgrade inferred. Optional engine/proxy components have separate licensing. |
| 7 | [Zilliz / GPTCache](https://github.com/zilliztech/GPTCache) | README, similarity evaluator and eviction limits | Gap: answer-cache trial only for a concrete workload. Similarity and eviction do not establish freshness or authorization. |
| 8 | [Portkey AI / Gateway](https://github.com/Portkey-AI/gateway) | README, request path, Cost Management and starred feature footnote | Retain configured API-path control. Semantic caching is marked hosted/enterprise; do not assume every advertised feature comes with the public gateway. |
| 9 | [Prefect](https://github.com/PrefectHQ/prefect) | README orchestration scope; [v3 caching concepts](https://docs.prefect.io/v3/concepts/caching) | Retain explicit result validity. Persistence is required and off by default; default keys also include a run ID, so cross-run reuse needs deliberate policy. |
| 10 | [Mem0](https://github.com/mem0ai/mem0) | README, self-hosted search/add flow and defaults | Retain selected memory; defer replacement. Extraction, embeddings and storage add work and possible provider transfers. |
| 11 | [Zep / Graphiti](https://github.com/getzep/graphiti) | README, temporal facts, requirements and graph backends | Retain dated evidence; defer graph. Ingestion needs models and a graph store; retrieval does not validate truth. |
| 12 | [requests-cache maintainers](https://github.com/requests-cache/requests-cache) | README, persistence, expiration and conditional requests | Retain HTTP-level reuse as a separate mechanism. Reduced fetching does not itself prevent repeated model analysis. |
| 13 | [Hishel / karpetrosyan](https://github.com/karpetrosyan/hishel) | README, RFC 9111 integration and policies | Retain conditional fetching. Respect HTTP cache semantics; no client integration was tested. |
| 14 | [Alex Gronholm / APScheduler](https://github.com/agronholm/apscheduler) | README, scheduler/queue role and release warning | Retain deterministic dispatch principle; defer dependency. Development v4 README warns against production use. Batching policy still belongs to the application. |
| 15 | [Celery maintainers](https://github.com/celery/celery) | README, brokers; stable 5.6 task docs | Retain queued dispatch and bounded recovery. Broker/worker cost, redelivery and idempotency remain concerns. |
| 16 | [Daniel Martins / PyBreaker](https://github.com/danielfm/pybreaker) | README, failure threshold, reset timeout and state | Retain dependency-failure control; defer dependency. A breaker can reopen for a probe; it is not a lifetime attempt budget. |
| 17 | [BerriAI / LiteLLM](https://github.com/BerriAI/litellm) | README gateway/SDK distinction; budgets documentation | Retain API-route accounting. Budget docs require a database and distinguish key/team scopes. Actual cap behavior was not runtime-tested. |
| 18 | [LMSYS / RouteLLM](https://github.com/lm-sys/RouteLLM) | README, calibration, model support and evaluation | Gap: routing trial. Thresholds depend on query distribution; some routers also need embedding API calls. No model choice adopted. |
| 19 | [Aurelio Labs / Semantic Router](https://github.com/aurelio-labs/semantic-router) | README encoder selection and calibrated rejection example | Retain predefined dispatch; defer router. Local encoders are possible, not required; unmatched inputs need rejection or fallback. |
| 20 | [Arize AI / Phoenix](https://github.com/Arize-ai/phoenix) | README, tracing, evaluations, experiments and license | Retain outcome-based measurement; defer platform. README states Elastic License 2.0 and patent notice. Trace capture/retention and evaluator calls need separate accounting. |

## Consequential claims and corroboration

| Claim from supplied post | Supporting and contrary primary evidence | Verdict and local consequence |
| --- | --- | --- |
| Student, 300 bots, under $0.02 per bot/week and $4,500 comparator | No identifiable experiment, billing or accepted-work dataset found in the searches above | Unverified. Reject as a savings forecast or adoption premise; no conclusion about fabrication. |
| These are the 20 tools he used | READMEs establish project capabilities, not the student's dependency graph | Unverified attribution. Keep as a discovery list only. |
| Smaller extracted inputs reduce model work without losing what matters | [LLMLingua-2, Pan et al., ACL 2024, abstract](https://aclanthology.org/2024.findings-acl.57/) reports evaluated compression; independent [Cao et al., ACL 2024, abstract](https://aclanthology.org/2024.acl-long.685/) identifies key-information loss at high ratios | Conditional. Selected benchmarks do not guarantee preservation in repository work; require unchanged acceptance criteria. These abstracts do not establish current-model effectiveness. |
| Reuse before regenerating | [RFC 9111, Fielding/Nottingham/Reschke, June 2022, sections 3.5 and 4.3](https://www.rfc-editor.org/rfc/rfc9111.html) defines authenticated caching and revalidation; Prefect v3 distinguishes keys, persistence and expiry | Supported mechanism, distinct layers. HTTP cache, task cache, answer cache and provider prefix cache are not interchangeable. A failed fetch is not unchanged content. |
| Let ordinary code handle waiting | Celery's broker delivery mechanism and APScheduler's scheduling role support this design | Supported as architecture, unmeasured as savings. Trigger freshness, failure detection and service operation costs remain application responsibilities. |
| Stop failing loops | [Celery 5.6.3 task docs, Retrying](https://docs.celeryq.dev/en/stable/userguide/tasks.html) distinguish bounded retries, backoff and an unlimited setting; PyBreaker documents reset probes | Supported with limits. Inference: nested retry layers can multiply attempts, so count the whole call path rather than each component alone. |
| Route easy calls to cheaper models without reducing quality | [Ong et al., RouteLLM v4, February 23, 2025, abstract](https://arxiv.org/abs/2406.18665v4) reports benchmark savings; its README calls for representative threshold calibration | Mixed as a general promise. Research authors overlap the project, so this is one evidence chain. Existing model/provider choices remain authoritative. |
| A gateway controls spending | Portkey quickstart routes API calls through its client; [LiteLLM budgets, setup and requirements](https://docs.litellm.ai/docs/proxy/users) specify budget scopes and database prerequisite | Conditional. Inference: controls cover participating paths; no evidence here establishes interception of internal hosted Grok Bot calls or a hard whole-account bill cap. |
| Measure completed work and all surrounding tools | Phoenix documents instrumented traces/experiments; the existing pilot already counts failures, review and tool costs | Retain. Traces and token estimates are inputs to measurement, not proof of savings or task quality. |

Living documentation above was observed October 24; publication dates were not supplied
unless stated. README rights were not comprehensively checked. No software text was adapted.
RFC reuse is governed by its IETF Trust notice; the report restates mechanisms in original
words. Paper figures are not reproduced. The official docs, project README and project
paper are not counted as independent experiments. The independent Cao paper qualifies
compression reliability; it does not benchmark this exact modern workflow.

## Candidate decisions and applied change

Candidate counts: **1 adopt, 5 retain, 3 gap, 2 reject**. Project rows above are coverage
decisions, not additional candidate counts.

- **Adopt:** extend the existing manual pilot's measurement section with a cost-focused
  checklist for model wakeups, cache validity, total attempts across layers and control-path
  coverage. Source: RFC 9111 cache rules, Prefect keys/persistence, Celery retry behavior and
  gateway request paths. Prevents confusing an installed component with an effective cost
  control. Expected benefit is a more checkable trial; measured benefit is unknown.
  Maintenance cost is one conditional block in the existing owner. Proof: local structural
  checks only; execution and outcome comparison are NOT RUN.
- **Retain (5):** bounded source reading (`extract-documents` and pilot); compact handoffs
  (pilot); revision-bound evidence reuse (pilot); checkpointed retries (pilot and global
  instructions); total-effort/quality accounting (pilot). No duplicated skill rules.
- **Gap (3):** retrieval/compression trial; generated-answer cache trial; calibrated routing
  trial. Each needs a real workload and baseline before choosing a library or owner change.
- **Reject (2):** the headline as evidence of achievable savings; installing a 20-tool swarm
  from this list. The first lacks a reproducible basis; the second lacks a demonstrated need.

A fresh design would put deterministic filtering, dispatch and validity checks before model
calls, using current owners and tools. The existing pilot can describe that without a new
skill, orchestration service, model router, hook or machine configuration. No skill behavior
changed. The pilot remains a proposal; the added checklist has no behavioral validation.

## Validation

| Check | Result |
| --- | --- |
| `python3 scripts/check.py` | PASS: 40 skills, zero errors |
| Catalog and bundled Python tests | PASS: 77 tests across five suites (14, 10, 3, 45, 5) |
| Task Markdown local links, plain-prose em-dash check | PASS |
| Existing dirty motion-film files compared with saved hashes | PASS: preserved |
| `git diff --check` | PASS |
| `gitleaks dir --no-banner --redact .` | PASS: no leaks found |

These are single local runs, not behavioral pass rates. No tests were added for this
documentation-only change. Runtime and baseline comparison are NOT RUN. No blind paired
evaluation, automatic selection, installation, schedule, provider change, commit, push,
pull request or publication was performed. The skill bodies and installed skills are unchanged.

## Process lessons and recheck triggers

Broad multi-source output exceeded the reading budget; narrower section reads were needed.
The prior video-use report records the same output-limit issue. Existing bounded-source
intake already owns the remedy, so no extra skill rule is added. Upstream READMEs often mix
public, hosted and enterprise capabilities; the Portkey feature footnote materially narrowed
the caching claim. No worker output was used or needed correction.

Recheck the headline when an original link, student identity, run log, bill, comparable
workload and acceptance data are available. Recheck each tool at a pinned revision and
license before a real integration. Check call-path coverage, access-scoped cache misses,
changed-source invalidation, failed checks, uncertain effects, and total retries in any later
trial. Keep the existing pilot's unrun work open. No user decision is required to retain
this report; installation, paid tests and publication need their own identified authority.
