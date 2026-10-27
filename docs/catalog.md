# Skill catalog

Choose a job in the [workflow map](workflows.md), or browse every skill below.
Install individual bundles with `python3 scripts/install.py --only name`.

Automatic skills can be selected from their description. Explicit skills require
`/name` in Claude Code or `$name` in Codex. Five Git workflows are Codex-only;
[harnesses.json](../harnesses.json) owns that list. Each bundle includes the
references and tools it needs. Extra runtime tools are listed in its `compatibility` field.

| Skill | What it does | Runs |
|---|---|---|
| [`acp`](../skills/acp/SKILL.md) | Review task-owned changes, stage and commit them in cohesive groups, then push to the authorized Git destination. | By name, Codex only |
| [`agent-readiness`](../skills/agent-readiness/SKILL.md) | Analyze a repository, plan concrete improvements for agent work, and implement them with bounded parallel workers and verified gates. | Automatic |
| [`animate`](../skills/animate/SKILL.md) | Build web UI motion that earns its place: gate purpose and frequency, pick the cheapest tool, then set properties, timing, interruption, exit, and reduced motion from project tokens. | Automatic |
| [`app-verifier`](../skills/app-verifier/SKILL.md) | Set up a way for agents to run and check this app: create or update a project-owned skill or doc that records how to launch it, reach each feature without real credentials, and see the end state proving it works. | Automatic |
| [`codebase-metrics`](../skills/codebase-metrics/SKILL.md) | Assess codebase quality with source-grounded measures and a frozen local rubric. | Automatic |
| [`content-marketing`](../skills/content-marketing/SKILL.md) | Build source-backed website, YouTube and LinkedIn campaign briefs, referral links and matched-window performance reports from local exports. | Automatic |
| [`continue-pr`](../skills/continue-pr/SKILL.md) | Resume inherited work or reassess an old PR against current architecture, preserving intent and contributors. | Automatic |
| [`create-pr`](../skills/create-pr/SKILL.md) | Create a pull request from committed branch changes after verifying the head repository, push destination, and intended base. | By name, Codex only |
| [`deslop`](../skills/deslop/SKILL.md) | Remove AI tells from prose in docs, READMEs, and web UI copy (labels, messages, i18n strings). | Automatic |
| [`deslop-ui`](../skills/deslop-ui/SKILL.md) | Audit or fix a web UI that looks AI-generated: repeated visual, structural, and copy patterns. | Automatic |
| [`diagram-design`](../skills/diagram-design/SKILL.md) | Create static diagrams or standalone node maps with search, directional tracing, before/after comparison and PNG/SVG export. | Automatic |
| [`distribution-draft`](../skills/distribution-draft/SKILL.md) | Turn content you own into LinkedIn and X drafts, traced to the source and checked against a used-source ledger, held for your accept, edit, revise, or drop. Never posts. | By name |
| [`docs-sync`](../skills/docs-sync/SKILL.md) | Audit or update project documentation against current code and commands. | By name |
| [`encode-correction`](../skills/encode-correction/SKILL.md) | Prevent repeated agent mistakes by finding their source in history or user corrections, then changing the owning architecture, types, or checks. | Automatic |
| [`extract-documents`](../skills/extract-documents/SKILL.md) | Extract a mixed document corpus into text or Markdown with a per-source manifest of provenance, verified locators, and content loss. | Automatic |
| [`find-animation-opportunities`](../skills/find-animation-opportunities/SKILL.md) | Find where a web interface should gain motion and where it should not. | Automatic |
| [`find-bug-variants`](../skills/find-bug-variants/SKILL.md) | Find other instances of an already confirmed defect within a bounded codebase. | Automatic |
| [`find-docs`](../skills/find-docs/SKILL.md) | Retrieve current authoritative documentation when an answer depends on uncertain, version-specific, or exact API, configuration, migration, CLI, or library behavior. | Automatic |
| [`fit-surface`](../skills/fit-surface/SKILL.md) | Make one existing web surface fit every supported viewport width, chrome state, theme, and data state, measured in the running app. | Automatic |
| [`global-code-review`](../skills/global-code-review/SKILL.md) | Review a diff against a coding standards file the user names plus any standards the repo documents. | Automatic |
| [`guided-review`](../skills/guided-review/SKILL.md) | Create a human reading guide for a pull request or significant diff. | Automatic |
| [`harden-skill`](../skills/harden-skill/SKILL.md) | Audit, revise, and evidence-test one existing Agent Skill or the declared portfolio across Codex, Claude Code, GitHub Copilot, and compatible clients. | By name |
| [`monitor-pr`](../skills/monitor-pr/SKILL.md) | Watch a PR with resumable event notifications and verify CI/review readiness separately. | Automatic |
| [`motion-film`](../skills/motion-film/SKILL.md) | Create, edit, audit, or render films: product demos, explainers, data graphics, motion graphics, music-led typography, and character animation. | Automatic |
| [`polish-animations`](../skills/polish-animations/SKILL.md) | Run the whole animation loop on a web app with parallel subagents: find opportunities, build each with animate, then review and fix in bounded rounds until no Block findings remain, and verify in the running app. | By name |
| [`postgres-investigate`](../skills/postgres-investigate/SKILL.md) | Diagnose PostgreSQL query slowness, estimate errors, lock or connection bottlenecks, and row-security surprises. | Automatic |
| [`reconcile-metric`](../skills/reconcile-metric/SKILL.md) | Trace a disputed dashboard number or aggregate to its definition and source records, then reconcile it independently. | Automatic |
| [`refresh-worktrees`](../skills/refresh-worktrees/SKILL.md) | Assess Git worktrees against an identified base and refresh authorized clean worktrees without losing local work. | Automatic |
| [`repurpose-long-video`](../skills/repurpose-long-video/SKILL.md) | Cut short vertical clips from a long video you own or have licensed: sentence-snapped candidates, overlap suppression, context checks, reframing, and a per-clip edit list. | Automatic |
| [`review-animations`](../skills/review-animations/SKILL.md) | Review web animation and motion code, in a diff or a named surface, against a strict craft bar: purpose, frequency, timing, origin, interruption, cost, and reduced motion. | Automatic |
| [`review-integration`](../skills/review-integration/SKILL.md) | Review client-API integration for wire-contract mismatches, transformation costs, validation, and error handling. | By name |
| [`review-pending-changes`](../skills/review-pending-changes/SKILL.md) | Assess all requested uncommitted changes, including staged, unstaged, untracked, deleted, and renamed paths, for defects and over-engineering before committing. | By name, Codex only |
| [`review-pr`](../skills/review-pr/SKILL.md) | Review a pull request for code quality, bugs, over-engineering, and guideline compliance. | By name, Codex only |
| [`review-recent-commits`](../skills/review-recent-commits/SKILL.md) | Review recent or named Git commits against repository rules and current file state. | By name, Codex only |
| [`review-source`](../skills/review-source/SKILL.md) | Audit named current source, including unchanged code, with conditional runtime checks and evidence-based findings. Replaces review-java and review-react. | By name |
| [`security-audit`](../skills/security-audit/SKILL.md) | Audit a repository's security boundaries and verify suspected vulnerabilities; remediate confirmed findings when requested. | Automatic |
| [`simplify-code`](../skills/simplify-code/SKILL.md) | Simplify named code while preserving behavior; explicitly requested comment-only audits and cleanup preserve directives, rationale, and executable semantics. | Automatic |
| [`skill-research`](../skills/skill-research/SKILL.md) | Vet linked sources with independent web research and harvest supported lessons, or run a catalog-wide research round. | By name |
| [`social-research`](../skills/social-research/SKILL.md) | Research other accounts' public posts and comment threads: per-account outlier lift, sourced audience questions, and a dated evidence record. | Automatic |
| [`system-anatomy`](../skills/system-anatomy/SKILL.md) | Create a source-grounded interactive anatomy, cutaway, or isometric explainer of a system or mechanism. | Automatic |
| [`thumbnail-production`](../skills/thumbnail-production/SKILL.md) | Create YouTube thumbnails, LinkedIn video covers and social post images from a brief, script or video, using cleared photos or generated artwork. | Automatic |
| [`to-spec`](../skills/to-spec/SKILL.md) | Synthesize the current conversation into an implementation spec without another interview. | Automatic |
| [`tune-tests`](../skills/tune-tests/SKILL.md) | Audit, prune, or speed up an existing test suite without losing failure detection. | By name |
| [`ui-motion`](../skills/ui-motion/SKILL.md) | Fix or diagnose existing application motion: loading continuity, state handoffs, overlay lifecycles, interruptible gestures, or animations that stutter under load, with rendered checks. | Automatic |
| [`web-app-design`](../skills/web-app-design/SKILL.md) | Build or redesign a web app from researched references, or document its existing design language in DESIGN.md. | Automatic |

See [name migrations](migrations.md) before updating an older install.
