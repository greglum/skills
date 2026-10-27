# Agent layers: modular skills, native harnesses and owned controls

Observed October 27, 2026. Read-only primary-source research for the long-term architecture
decision. The prototype remains a separate, unadopted experiment; this note authorizes no
implementation, installation, provider change or runtime migration. Proofline was not inspected
in this lane. Its actual ownership and interfaces need the parent's separate source assessment.

## Finding

The sources support a layered decision, not a choice between Markdown and a complete new
agent platform. Portable procedural knowledge can live in skills, deterministic operations can
live in small tools, project invariants need executable project controls, and the agent loop
can remain with an existing harness. Durable orchestration is a separate responsibility when
there is a demonstrated need for it. This is a synthesis of the evidence below, not a new
industry standard or proof that this architecture wins on every task.

The strongest current guidance is the two October 22 accounts: Anthropic argues for folding
fragmented domain agents into a shared loop when evaluation supports it, and OpenAI reports
retiring duplicated custom infrastructure. The standard still permits small executable skill
resources. The October 13 field experiment shows why the choice needs local measurement:
the same harness helped one model and imposed overhead without a pass-rate gain for another.
Together these support assessing one modular catalog alongside a separately owned runtime,
not an industry-consensus claim. Preserve the prototype; defer new code and restructuring
until the ownership decision and representative acceptance criteria are settled.

| Layer | Responsibility | Boundary to preserve |
| --- | --- | --- |
| Skill package | Task selection cues, reusable procedure, conditional references, examples and optional scripts/assets | It supplies expertise; it does not itself enforce permissions, schedule work or guarantee execution |
| Native agent harness | Model/tool loop, session/context management, tool dispatch, built-in approval and sandbox integration | Prefer its existing capabilities over duplicating them solely to package a workflow |
| Project-owned guides and gates | Local architecture, build/test commands, type/schema constraints, fixtures, observability and acceptance | A portable skill discovers and uses these owners; generic prose cannot replace their executable guarantees |
| External runtime orchestration | Explicitly owned durable jobs, scheduling, recovery, event/approval state, cross-process coordination or product integration | Add only for real product requirements and an accountable owner; use the parent's Proofline assessment to establish any overlap |

A standalone artifact utility is not automatically a harness. Conversely, giving code a
`skills/` path does not keep it simple if it begins owning services, model routing, shared
state, background jobs or global machine configuration.

## Chronology and primary guidance

### December 19, 2024: simple composition is an older principle

Anthropic's [Building effective agents][simple] distinguishes code-prescribed workflows from
model-directed agents, recommends simple composable patterns, and adds complexity when it
improves observed outcomes. It also discusses routing, parallelization, orchestrator-workers
and evaluator-optimizer patterns rather than prohibiting them. The current page explicitly
warns that its tooling landscape has changed since December 2024. It is useful historical
architectural guidance, not sufficient evidence for the best 2026 product setup.

### October 16, 2025: skills package expertise, including code

[Equipping agents for the real world with Agent Skills][equipping] presents dynamically loaded
folders of instructions, scripts and resources. It describes progressive disclosure from
metadata to working instructions and conditional files. This supports reusable specialization
without creating a separate custom agent per domain. It does not establish that executable
resources are forbidden or that instructions alone are enough for every deliverable.

### November 26, 2025: long-running work still needs recoverable state

[Effective harnesses for long-running agents][long-running] reports an initializer/coding-agent
approach with progress artifacts, incremental work and verification across sessions. The
example targets full-stack app construction and calls out compaction alone as insufficient.
It is a particular engineering experiment with unresolved generalization questions, including
single versus multi-agent design. It supports explicit recovery/handoff needs, not an automatic
requirement for every skill library to ship a durable orchestrator.

### January 22, 2026: shared generalist runtime, specialized packages

[Building agents with Skills][specialized] explains Anthropic's move from separate domain
agents toward a general-purpose agent using files, code and packaged expertise. Its argument
is that domain knowledge remains valuable even when the agent can perform general operations.
This is vendor engineering guidance; it is not a controlled comparison of all harness
architectures or evidence that a large skill collection is automatically effective.

### February 11, 2026: the project environment remains essential

OpenAI's [Harness engineering][openai-harness] describes one internal product experiment.
The team made applications bootable per worktree, exposed browser and observability evidence,
used a short instruction map into repository knowledge, and encoded architecture with linters
and structural tests. Its reported throughput and time estimates are not an independently
controlled benchmark. The important distinction for this decision is that a capable native
agent still benefited from project-specific executable feedback and legible source ownership.
The article does not imply copying that team's entire environment into a portable skills repo.

### March 11, 2026: skills and execution substrate are distinct

OpenAI's [computer-environment article][computer] separates orchestration, shell actions,
container runtime context, reusable skill logic and compaction. The article shows skill folders
being delivered into an environment and their scripts executed when needed. It is product
architecture documentation, not a claim that every developer needs that exact hosted stack.
It makes the skill-versus-runtime boundary concrete without making a skills-only claim.

### April 2, 2026, with an October author update: guides and sensors

Birgitta Boeckeler's [article on MartinFowler.com][fowler] distinguishes the built-in coding
harness from the controls users build around it. It classifies guidance and feedback separately,
then distinguishes deterministic checks from probabilistic judgment. It also warns about
versioning and drift in reusable harness templates. Her [October 2026 author-site update][fowler-update]
says the terminology is overloaded and suggests reserving harness engineering for harness
builders while calling much user-side work context engineering. The April article supersedes
her February 17 initial memo. These are conceptual and practitioner accounts, not universal
cost measurements or a mandate to add a second control plane.

### October 22, 2026: current advice favors consolidation when justified

Anthropic's [When to fold subagents into your main agent loop][fold] recommends considering
skills and deferred tools for overly fragmented domain-agent architectures. It retains
subagents for verification, parallel fresh-context work, modular permissions and measured
context/tool-selection problems. Domain procedure can move into skills while hard validation,
permissions and budgets remain in tools or the harness. It recommends an end-to-end evaluation,
changing one boundary at a time, checking actual failures as well as aggregate scores and
retaining a subagent when the folded design is worse. This is informed by enterprise examples;
the article does not release a general randomized study or say all subagents should disappear.

On the same date, Colin Jarvis's [OpenAI FDE account][fde] reports consolidating customer-specific
applications onto common Codex primitives with plugins and skills, retiring custom UIs/CLIs
and removing roughly 90% of custom code in those projects. It describes an example expansion
from an initial two-month deployment to a second team in one day. Those are vendor-reported
case outcomes, not a forecast for this repository. The relevant pattern is replacing custom
infrastructure once shared primitives adequately preserve the required result, not avoiding
customer-specific connectors, domain knowledge or fresh evaluation.

## Current specification and authoring guidance

The living [Agent Skills specification][spec], observed October 27, 2026, permits a directory
with `SKILL.md` plus optional scripts, references and assets. It defines required metadata and
progressive loading, recommends a main body below 500 lines, and encourages shallow references.
This is a format/discovery contract. It does not certify code, prescribe a service architecture,
make optional tool metadata an operating-system boundary, or establish native support in every
client. A self-contained single-bundle policy can be a useful local rule without being a
universal ban on declared dependencies.

Anthropic's living [authoring guidance][authoring] says to add missing knowledge rather than
repeat general capability, adjust procedural specificity to task fragility, and develop from
representative no-skill baselines and observed gaps. It explicitly allows scripts for fragile
repeatable work. Effectiveness depends on the models that will use the package. These are
maintenance and evaluation recommendations, not proof that shorter text or a particular module
count wins in every setting.

Current OpenAI [Agents API architecture][api-architecture] and [sandbox guidance][sandboxes],
observed October 27, distinguish the harness, execution environment and application server.
The sandbox page separates trusted orchestration/control-plane responsibilities from
model-directed compute. This supports keeping credentials, lifecycle and approval enforcement
out of ad hoc artifact scripts. These are current vendor interfaces, not a requirement to adopt
OpenAI-managed orchestration or a guarantee that all existing product boundaries map identically.

## Empirical evidence and counterevidence

### Small controlled field experiment: assistance can help or add overhead

Naresh Jain's [Are Harnesses Worth the Cost?][cost] was published October 13, 2026. It reports
10 paired runs per model on one detailed greenfield Java service with external acceptance
checks. GPT-6 Sol passed 10/10 in both conditions while the continuous harness raised time,
tokens and cost. GPT-6 Luna improved from 3/10 without the harness to 10/10 with it.
The author excludes authoring/maintenance and repair costs, cannot isolate guides from sensors,
and has not measured a final-gate-only condition. The narrow lesson is to measure model/task
interaction and feedback cadence. Neither a general cost saving nor universal long-run
reliability follows, and independent final acceptance is still required.

### SkillsBench: useful signal, with version and transfer boundaries

[SkillsBench v4][skillsbench] has submission dates February 13, 2026 and June 14, 2026 for the
inspected revision. Its abstract reports 87 tasks across eight domains and matched curated-skill
versus no-skill evaluation across 18 model-harness configurations. It reports an average lift
and favors focused over exhaustive packages in that setting. Older search snippets describe
a different 86-task/seven-configuration snapshot, so those numbers must not be mixed.
Only the versioned abstract and metadata were inspected in this lane; no trajectories or
verifiers were rerun. This is evidence that curation can matter and should be tested, not a
validation of our 45 skills, a universal three-module limit, or a harness architecture verdict.

### Progressive disclosure depends on the existing harness

The July 20, 2026 preprint [Is Progressive Disclosure All You Need for Long-Context Agents?][disclosure]
reports a controlled long-document QA study across three harnesses and three model families.
The abstract says benefits were small when the native harness already navigated well and
larger with corpus growth or weaker navigation; a second routing level did not help in its
experiments. The inspected evidence is the abstract, not a reproduced study. These are
InfiniteBench-style document tasks, so the result does not establish the correct architecture
for software delivery, multimedia tooling or durable jobs. It cautions against assuming that
another retrieval/router layer necessarily adds value.

## Decision questions for this repository

The following are assessment criteria, not authorization to implement anything:

1. What observed task failure or missing artifact would the addition resolve? A useful upstream
   feature is a lead; local overlap and native-tool capability need source checks.
2. Can an existing skill, native harness capability or project-owned check already deliver the
   result? State instructions-only, shipped machinery and actually verified behavior separately.
3. If code is necessary, is it a bounded deterministic transform with explicit inputs/outputs,
   or does it begin owning sessions, providers, state, scheduling, permissions and retries?
4. Who maintains its interfaces, dependencies, safety boundary and acceptance evidence? A new
   runtime responsibility needs an explicit product owner and demonstrated recurring need.
5. What representative end-to-end comparison would change the decision? Include valid and
   harmful-failure cases, actual artifacts, false assurances, required review effort and upkeep.
6. Can the experiment stay isolated and reversible until that evidence exists? Preserving a
   prototype is compatible with declining to adopt, extend or distribute it now.

The evidence supports retaining the existing native runtime and project gates while treating
the skill catalog as a portable expertise layer. It also leaves room for justified standalone
utilities and, where required by a separate product, external orchestration. None of the
sources establish that skills-only is always sufficient, that gstack's popularity is
architectural proof, or that an external runtime is always wasteful. Any Proofline separation
must be based on its current source and product contract, not this literature alone.

## Coverage and limits

- Primary standard and vendor documentation were read at the cited URLs on October 27, 2026.
  Living pages have observation dates, not invented publication dates.
- Full short articles and relevant architecture, guidance, method and limitations sections
  were inspected. Long API navigation, linked sample implementations, migration kits, videos,
  all recursive outbound references and complete SDK internals were not audited.
- The two papers are included at abstract/metadata depth only. No peer-review status, code
  correctness, causal generalization or replication is implied.
- First-party vendor experience and expert conceptual articles have different evidentiary
  weight from controlled comparisons. None directly tests this repository or its prototype.
- No code, prototype, skill, installer, harness settings, account, provider, repository state,
  or published material was changed. This note is the only file written by this lane.

[simple]: https://www.anthropic.com/research/building-effective-agents
[equipping]: https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills
[long-running]: https://www.anthropic.com/research/effective-harnesses-for-long-running-agents
[specialized]: https://claude.com/resources/articles/building-agents-with-skills-equipping-agents-for-specialized-work
[openai-harness]: https://openai.com/index/harness-engineering/
[computer]: https://openai.com/index/equip-responses-api-computer-environment/
[fowler]: https://martinfowler.com/articles/harness-engineering.html
[fowler-update]: https://birgitta.info/posts/harness-engineering.html
[fold]: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop
[fde]: https://openai.com/index/forward-deployed-engineering-means/
[spec]: https://agentskills.io/specification
[authoring]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[api-architecture]: https://developers.openai.com/api/docs/guides/agents-api/architecture
[sandboxes]: https://developers.openai.com/api/docs/guides/agents/sandboxes
[cost]: https://martinfowler.com/articles/are-harnesses-worth-the-cost.html
[skillsbench]: https://arxiv.org/abs/2602.12670v4
[disclosure]: https://arxiv.org/abs/2607.17598
