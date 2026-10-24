# Agent cost-control sources, October 24, 2026

[Assessment](2026-10-24-agent-cost-controls.md) records the precise sampled sections,
unverified attribution, rights limits and decisions. These are tool leads, not endorsements.

| Author or maintainer | Source | Disposition | Recheck trigger |
| --- | --- | --- | --- |
| Unidentified post author/student | Supplied text; original URL missing | Reject headline as savings evidence; attribution unverified | Original experiment, bills and workload become available |
| unclecode | [Crawl4AI](https://github.com/unclecode/crawl4ai) | Retain selective extraction; defer tool | Repeated extraction task with fidelity baseline |
| Firecrawl | [Firecrawl](https://github.com/firecrawl/firecrawl) | Retain selective extraction; defer service | Real workload and data-transfer scope |
| feyninc | [Chonkie](https://github.com/feyninc/chonkie) | Retain bounded passages; defer ingestion stack | Retrieval corpus and baseline |
| FlagOpen | [FlagEmbedding](https://github.com/FlagOpen/FlagEmbedding) | Gap: evaluated reranking | Candidate recall or ranking failure |
| Microsoft; Pan et al. | [LLMLingua](https://github.com/microsoft/LLMLingua), [ACL 2024](https://aclanthology.org/2024.findings-acl.57/) | Gap: compression with preserved acceptance | Representative task comparison |
| RTK maintainers | [RTK](https://github.com/rtk-ai/rtk) | Retain shell filtering; no setup change | Installed release or integration changes |
| Zilliz | [GPTCache](https://github.com/zilliztech/GPTCache) | Gap: safe generated-answer reuse | Repeated workload with access/freshness rules |
| Portkey AI | [Gateway](https://github.com/Portkey-AI/gateway) | Retain API-path checks; semantic feature has edition limits | Selected edition and routed-call evidence |
| Prefect | [Prefect](https://github.com/PrefectHQ/prefect), [v3 caching](https://docs.prefect.io/v3/concepts/caching) | Corroborate checklist's cache validity | Result persistence or cache policy changes |
| Mem0 | [Mem0](https://github.com/mem0ai/mem0) | Retain selected memory; defer platform | Measured recall gap and full ingestion cost |
| Zep | [Graphiti](https://github.com/getzep/graphiti) | Retain dated facts; defer graph | Concrete temporal-relationship retrieval need |
| requests-cache maintainers | [requests-cache](https://github.com/requests-cache/requests-cache) | Retain HTTP reuse as separate layer | Repeated fetch workload |
| karpetrosyan | [Hishel](https://github.com/karpetrosyan/hishel) | Retain conditional fetching | Selected client and cache contract |
| Alex Gronholm | [APScheduler](https://github.com/agronholm/apscheduler) | Retain deterministic dispatch; defer dependency | Actual scheduling need and stable version |
| Celery maintainers | [Celery](https://github.com/celery/celery), [5.6 tasks](https://docs.celeryq.dev/en/stable/userguide/tasks.html) | Corroborate total-retry checklist | Queue, retry or redelivery policy changes |
| Daniel Martins | [PyBreaker](https://github.com/danielfm/pybreaker) | Retain failure control; defer dependency | Repeated dependency outage with measured impact |
| BerriAI | [LiteLLM](https://github.com/BerriAI/litellm), [budgets](https://docs.litellm.ai/docs/proxy/users) | Retain participating-path accounting | Actual budget scope and cap proof |
| LMSYS; Ong et al. | [RouteLLM](https://github.com/lm-sys/RouteLLM), [paper v4](https://arxiv.org/abs/2406.18665v4) | Gap: calibrated routing, no model change | Task distribution or selected model pair changes |
| Aurelio Labs | [Semantic Router](https://github.com/aurelio-labs/semantic-router) | Retain predefined dispatch; defer tool | Repeated routing need with no-match cases |
| Arize AI | [Phoenix](https://github.com/Arize-ai/phoenix) | Retain outcome measurement; defer platform | Need for traces, reviewed retention and license |
| Fielding, Nottingham, Reschke / IETF | [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html) | Corroborate cache scope and revalidation | Applicable HTTP contract changes |
| Cao et al. | [ACL 2024 QGC](https://aclanthology.org/2024.acl-long.685/) | Independent qualification of compression guarantees | Relevant task-specific preservation evidence |
