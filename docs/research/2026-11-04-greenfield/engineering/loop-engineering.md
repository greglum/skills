### loop-engineering

**refine**, P1, confidence medium. Local evidence: `skills/loop-engineering/SKILL.md:12`, `skills/loop-engineering/SKILL.md:34`, `skills/loop-engineering/SKILL.md:50`.

**Fresh design.** Retain a portable contract for bounded improvement and make collectors/executors explicit adapters. Inputs are objective, current evidence, authority, guard definitions and bound. Output is a content-bound iteration ledger with measured accept/fail/inconclusive outcomes. Use compare-experiments for supplied noisy samples, a repository runner for commands, and the host native task record for progress. Keep deterministic one-pass work cheap. A general scheduler or permanent swarm is outside this owner.

**Reason and distinct value.** Current prose is strong on frozen criteria, fresh confirmation and stopping but supplies no executor. Upstream has real scope checks and resume machinery, which is a gap only when unattended repeatability is requested. A bounded runner should be project-owned and mechanically preserve source, guards and budgets before any global wrapper. The strongest fresh design is a small shared iteration record with host adapters, not an instruction that repeats until a reviewer says yes.

**Alternatives checked.** [Trail of Bits code-improver](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/code-improver/skills/code-improver/SKILL.md): Names a reviewer and ships a documented scope/ledger workflow with escalation. The implementation was retrieved but not fully audited; requires a Workflow tool and named reviewer. [Claude Code autoresearch](https://github.com/sderosiaux/claudecode-autoresearch/blob/c5fca23f7beab20d4eed65d796747116e458c51c/skills/create/SKILL.md): Retained plugin recipe names benchmark lifecycle scripts and resumable experiments; root README now leads with a JVM-first preview workbench. Legacy recipe has hook, commit and indefinite-loop defaults. Preview workbench accounting is estimated and strict Claude billing caps are refused; neither route run.

**Strongest counterargument.** Another ledger format can become its own maintenance burden. Existing task records may already provide the necessary structure, and no measured project failure here proves a shared executor is worth owning.

**Preserve.** Fixed objective and bound; No acceptance edits to manufacture a win; Failures stop dependent delivery; No silent provider/hook change.

**Acceptance trial.** Run one deterministic repair and one noisy timing case; A failing guard, plateau and exhausted bound must stop; Review untrusted worker claims against actual artifacts.

**Next step.** Compare the existing manual contract with a small project runner on one real loop before building a catalog executor.

**Pending-work boundary.** Pending harness-trials reference already adds contrastive execution-mode work. Credit it separately; it does not supply a runner.
