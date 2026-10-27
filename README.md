# Skills

Agent skills for [Claude Code](https://code.claude.com/docs/en/skills) and
[OpenAI Codex](https://github.com/openai/codex). Each skill is a folder under `skills/<name>/`
with a `SKILL.md` file and any references or helper scripts it needs. They cover UI design
and fit, interface motion, films, code and security review, writing cleanup, specs, tests,
diagrams, and debugging methods.

A skill is a set of instructions, not a program with its own permissions. Skills ask the agent
to run commands in your shell, so read a skill before you install it, and read the installer's
dry run before it changes anything.

## Skills

Use the [workflow map](docs/workflows.md) to choose skills by outcome. The table below is the
complete alphabetical catalog. See [curation](docs/curation.md) for source intake, ownership,
maintenance, and the repository's structure.

Updating an existing install? The [October 26 name migration](docs/research/2026-10-26-catalog-final-review.md#name-migration)
replaces `review-java` and `review-react` with `review-source`, and comment cleanup moves to
an explicitly requested comment-only scope in `simplify-code`.

For a worked workflow, see [improving a portfolio with skills and small swarms](docs/examples/portfolio-improvement.md).

"Automatic" skills can be picked by the agent from their description. "By name" skills run
only when you call them: `/name` in Claude Code, `$name` in Codex. Codex-only skills have
generic names that could shadow a project's own Claude Code skills, so the installer gives them
no Claude Code link.

| Skill | What it does | Runs |
|---|---|---|
| [`acp`](skills/acp/SKILL.md) | Review task-owned changes, stage and commit them in cohesive groups, then push to the authorized Git destination. | By name, Codex only |
| [`agent-readiness`](skills/agent-readiness/SKILL.md) | Analyze a repository, plan concrete improvements for agent work, and implement them with bounded parallel workers and verified gates. | Automatic |
| [`animate`](skills/animate/SKILL.md) | Build web UI motion that earns its place: gate purpose and frequency, pick the cheapest tool, then set properties, timing, interruption, exit, and reduced motion from project tokens. | Automatic |
| [`app-verifier`](skills/app-verifier/SKILL.md) | Set up a way for agents to run and check this app: create or update a project-owned skill or doc that records how to launch it, reach each feature without real credentials, and see the end state proving it works. | Automatic |
| [`codebase-metrics`](skills/codebase-metrics/SKILL.md) | Assess codebase quality with source-grounded measures and a frozen local rubric. | Automatic |
| [`content-marketing`](skills/content-marketing/SKILL.md) | Build source-backed website, YouTube and LinkedIn campaign briefs, referral links and matched-window performance reports from local exports. | Automatic |
| [`continue-pr`](skills/continue-pr/SKILL.md) | Resume inherited work or reassess an old PR against current architecture, preserving intent and contributors. | Automatic |
| [`create-pr`](skills/create-pr/SKILL.md) | Create a pull request from committed branch changes after verifying the head repository, push destination, and intended base. | By name, Codex only |
| [`deslop`](skills/deslop/SKILL.md) | Remove AI tells from prose in docs, READMEs, and web UI copy (labels, messages, i18n strings). | Automatic |
| [`deslop-ui`](skills/deslop-ui/SKILL.md) | Audit or fix a web UI that looks AI-generated: repeated visual, structural, and copy patterns. | Automatic |
| [`diagram-design`](skills/diagram-design/SKILL.md) | Create static diagrams or standalone node maps with search, directional tracing, before/after comparison and PNG/SVG export. | Automatic |
| [`distribution-draft`](skills/distribution-draft/SKILL.md) | Turn content you own into LinkedIn and X drafts, traced to the source and checked against a used-source ledger, held for your accept, edit, revise, or drop. Never posts. | By name |
| [`docs-sync`](skills/docs-sync/SKILL.md) | Audit or update project documentation against current code and commands. | By name |
| [`encode-correction`](skills/encode-correction/SKILL.md) | Prevent repeated agent mistakes by finding their source in history or user corrections, then changing the owning architecture, types, or checks. | Automatic |
| [`extract-documents`](skills/extract-documents/SKILL.md) | Extract a mixed document corpus into text or Markdown with a per-source manifest of provenance, verified locators, and content loss. | Automatic |
| [`find-animation-opportunities`](skills/find-animation-opportunities/SKILL.md) | Find where a web interface should gain motion and where it should not. | Automatic |
| [`find-bug-variants`](skills/find-bug-variants/SKILL.md) | Find other instances of an already confirmed defect within a bounded codebase. | Automatic |
| [`find-docs`](skills/find-docs/SKILL.md) | Retrieve current authoritative documentation when an answer depends on uncertain, version-specific, or exact API, configuration, migration, CLI, or library behavior. | Automatic |
| [`fit-surface`](skills/fit-surface/SKILL.md) | Make one existing web surface fit every supported viewport width, chrome state, theme, and data state, measured in the running app. | Automatic |
| [`global-code-review`](skills/global-code-review/SKILL.md) | Review a diff against a coding standards file the user names plus any standards the repo documents. | Automatic |
| [`guided-review`](skills/guided-review/SKILL.md) | Create a human reading guide for a pull request or significant diff. | Automatic |
| [`harden-skill`](skills/harden-skill/SKILL.md) | Audit, revise, and evidence-test one existing Agent Skill or the declared portfolio across Codex, Claude Code, GitHub Copilot, and compatible clients. | By name |
| [`monitor-pr`](skills/monitor-pr/SKILL.md) | Watch a PR with resumable event notifications and verify CI/review readiness separately. | Automatic |
| [`motion-film`](skills/motion-film/SKILL.md) | Create, edit, audit, or render films: product demos, explainers, data graphics, motion graphics, music-led typography, and character animation. | Automatic |
| [`polish-animations`](skills/polish-animations/SKILL.md) | Run the whole animation loop on a web app with parallel subagents: find opportunities, build each with animate, then review and fix in bounded rounds until no Block findings remain, and verify in the running app. | By name |
| [`postgres-investigate`](skills/postgres-investigate/SKILL.md) | Diagnose PostgreSQL query slowness, estimate errors, lock or connection bottlenecks, and row-security surprises. | Automatic |
| [`reconcile-metric`](skills/reconcile-metric/SKILL.md) | Trace a disputed dashboard number or aggregate to its definition and source records, then reconcile it independently. | Automatic |
| [`refresh-worktrees`](skills/refresh-worktrees/SKILL.md) | Assess Git worktrees against an identified base and refresh authorized clean worktrees without losing local work. | Automatic |
| [`repurpose-long-video`](skills/repurpose-long-video/SKILL.md) | Cut short vertical clips from a long video you own or have licensed: sentence-snapped candidates, overlap suppression, context checks, reframing, and a per-clip edit list. | Automatic |
| [`review-animations`](skills/review-animations/SKILL.md) | Review web animation and motion code, in a diff or a named surface, against a strict craft bar: purpose, frequency, timing, origin, interruption, cost, and reduced motion. | Automatic |
| [`review-integration`](skills/review-integration/SKILL.md) | Review client-API integration for wire-contract mismatches, transformation costs, validation, and error handling. | By name |
| [`review-pending-changes`](skills/review-pending-changes/SKILL.md) | Assess all requested uncommitted changes, including staged, unstaged, untracked, deleted, and renamed paths, for defects and over-engineering before committing. | By name, Codex only |
| [`review-pr`](skills/review-pr/SKILL.md) | Review a pull request for code quality, bugs, over-engineering, and guideline compliance. | By name, Codex only |
| [`review-recent-commits`](skills/review-recent-commits/SKILL.md) | Review recent or named Git commits against repository rules and current file state. | By name, Codex only |
| [`review-source`](skills/review-source/SKILL.md) | Audit named current source, including unchanged code, with conditional runtime checks and evidence-based findings. Replaces review-java and review-react. | By name |
| [`security-audit`](skills/security-audit/SKILL.md) | Audit a repository's security boundaries and verify suspected vulnerabilities; remediate confirmed findings when requested. | Automatic |
| [`simplify-code`](skills/simplify-code/SKILL.md) | Simplify named code while preserving behavior; explicitly requested comment-only audits and cleanup preserve directives, rationale, and executable semantics. | Automatic |
| [`skill-research`](skills/skill-research/SKILL.md) | Vet linked sources with independent web research and harvest supported lessons, or run a catalog-wide research round. | By name |
| [`social-research`](skills/social-research/SKILL.md) | Research other accounts' public posts and comment threads: per-account outlier lift, sourced audience questions, and a dated evidence record. | Automatic |
| [`system-anatomy`](skills/system-anatomy/SKILL.md) | Create a source-grounded interactive anatomy, cutaway, or isometric explainer of a system or mechanism. | Automatic |
| [`thumbnail-production`](skills/thumbnail-production/SKILL.md) | Create YouTube thumbnails, LinkedIn video covers and social post images from a brief, script or video, using cleared photos or generated artwork. | Automatic |
| [`to-spec`](skills/to-spec/SKILL.md) | Synthesize the current conversation into an implementation spec without another interview. | Automatic |
| [`tune-tests`](skills/tune-tests/SKILL.md) | Audit, prune, or speed up an existing test suite without losing failure detection. | By name |
| [`ui-motion`](skills/ui-motion/SKILL.md) | Fix or diagnose existing application motion: loading continuity, state handoffs, overlay lifecycles, interruptible gestures, or animations that stutter under load, with rendered checks. | Automatic |
| [`web-app-design`](skills/web-app-design/SKILL.md) | Build or redesign a web app from researched references, or document its existing design language in DESIGN.md. | Automatic |

## Research

Run `$skill-research <URL> [more URLs]` in Codex or `/skill-research <URL> [more URLs]`
in Claude Code to assess linked sources and apply justified local improvements. Add
`assessment-only` for a report with proposed edits. The workflow checks supporting and
contrary evidence and compares actual source/local capabilities. Useful gaps can lead to
custom skill code and assets, not only prose changes. It may conclude that nothing should be adopted.

Research rounds live in [docs/research](docs/research/sources.md), with an
[author registry](docs/research/developers.md).

- [2026-10-26: Catalog modularity review and all-skill decisions](docs/research/2026-10-26-skill-modularity.md)
- [2026-10-26: Thumbnail research, photo references and platform packaging](docs/research/2026-10-26-thumbnail-production.md)
- [2026-10-26: Motion verification follow-up and runnable pixel comparison](docs/research/2026-10-26-motion-verification-followup.md)
- [2026-10-26: Seven motion repos, renderer roles and imported animation clocks](docs/research/2026-10-26-seven-motion-repositories.md)

- [2026-10-26: ub-mode, analyzer evidence and mutation interpretation](docs/research/2026-10-26-ub-mode.md)
- [2026-10-26: Ten AI video repositories and generated-plate qualification](docs/research/2026-10-26-ai-video-stack.md)
- [2026-10-26: Minsky reliability, agent readiness and repository trial](docs/research/2026-10-26-agent-readiness.md)
- [2026-10-25: Oliver's UI repositories, browser fallbacks and design exports](docs/research/2026-10-25-oliver-ui-repositories.md)
- [2026-10-25: All nine tstack skills and PR lifecycle improvements](docs/research/2026-10-25-tstack.md)
- [2026-10-25: AI system design, context, harnesses and evaluation](docs/research/2026-10-25-ai-system-design.md)
- [2026-10-25: Osmani, review convergence and reviewer evaluation](docs/research/2026-10-25-osmani-code-review.md)
- [2026-10-25: Review and closeout of pending local work](docs/research/2026-10-25-local-closeout.md)
- [2026-10-25: Ten design skills, owner refinements and functional gaps](docs/research/2026-10-25-ten-design-skills.md)
- [2026-10-25: Jake Moran, speech editing and frame feedback](docs/research/2026-10-25-moran-hyperframes.md)
- [2026-10-25: Ticket-prompt lessons for tactile graphics and films](docs/research/2026-10-25-ticket-tear-graphics.md)
- [2026-10-25: Shorts Animator, painted materials and source limits](docs/research/2026-10-25-shorts-animator.md)
- [2026-10-25: Thorsten Ball agent workflow and X article recovery](docs/research/2026-10-25-thorsten-agent-workflow.md)
- [2026-10-25: Content skills: social research and long-video clips](docs/research/2026-10-25-content-skills.md)
- [2026-10-25: Twenty motion repos, simulation seeking and audio export](docs/research/2026-10-25-twenty-motion-repositories.md)
- [2026-10-25: Motion Video Kit and paginated film review sheets](docs/research/2026-10-25-motion-video-kit.md)
- [2026-10-25: Eight code-film repos, refinements and tooling gaps](docs/research/2026-10-25-eight-video-repositories.md)
- [2026-10-25: Native diagram tooling and functional-gap research](docs/research/2026-10-25-diagram-machinery.md)
- [2026-10-25: Owned content marketing workflow and pilot](docs/research/2026-10-25-content-marketing.md)
- [2026-10-25: Portlock outlier scoring, exports and capability gaps](docs/research/2026-10-25-portlock-youtube-ideas.md)
- [2026-10-25: KyzoroX dev-team stack and scanner boundaries](docs/research/2026-10-25-kyzorox-dev-team.md)
- [2026-10-25: Archify diagram fidelity and export checks](docs/research/2026-10-25-archify.md)
- [2026-10-25: Claude production studio and data-to-film checks](docs/research/2026-10-25-claude-production-studio.md)
- [2026-10-24: Ten cinematic repositories and their limits](docs/research/2026-10-24-cinematic-repositories.md)
- [2026-10-24: Roundtable five-skill assessment](docs/research/2026-10-24-roundtable-five-skills.md)

- [2026-10-24: Buzzoni's skills ecosystem list](docs/research/2026-10-24-buzzoni-skills-ecosystem.md)
- [2026-10-24: AI design bookmarks and claim checks](docs/research/2026-10-24-ai-design-bookmarks.md)
- [2026-10-24: Movez motion-studio course](docs/research/2026-10-24-movez-motion-studio.md)
- [2026-10-24: agent cost controls and the 20-tool claim](docs/research/2026-10-24-agent-cost-controls.md)
- [2026-10-24: video-use and recorded-footage editing](docs/research/2026-10-24-video-use.md)
- [2026-10-24: HumanLayer open source and catalog structure](docs/research/2026-10-24-humanlayer-open-source.md)
- [2026-10-24: UX sources and URL workflow trial](docs/research/2026-10-24-ux-source-harvest.md)
- [2026-10-23: Grok workflow research and manual pilot](docs/research/2026-10-23-grok-workflow-review.md)
- [2026-10-23: motion studios](docs/research/2026-10-23-motion-studios.md)
- [2026-10-23: content-factory repos](docs/research/2026-10-23-content-factory.md)

## Motion workflows

For motion work, use `find-animation-opportunities` to choose where motion helps, `animate`
to build it, `ui-motion` to fix existing behavior, and `review-animations` to review it, and
`motion-film` for rendered films. Use `thumbnail-production` for YouTube thumbnails and LinkedIn covers. Use `ui-motion` for application editor workflows and
`motion-film` for video editor workflows. Check the preview, saved files and final output
separately.

## Requirements

- Python 3.10 or later, for the installer and the validator.
- macOS or Linux. The installer creates symbolic links; on Windows that needs Developer Mode
  and is untested.
- Claude Code, Codex, or both.
- Some skills need extra tools. Each `SKILL.md` lists them in its `compatibility` field and
  says what to do when a tool is missing.

## Install

```bash
git clone https://github.com/greglum/skills.git
cd skills
python3 scripts/check.py
python3 scripts/install.py --dry-run --only ui-motion,motion-film
python3 scripts/install.py --only ui-motion,motion-film
```

Leave out `--only` to install every skill. Pick a harness with `--harness claude` or
`--harness codex` (default: both). Always read the dry run first.

What the installer does:

- It links `~/.agents/skills/<name>` to `skills/<name>` in your clone, and
  `~/.claude/skills/<name>` to `../../.agents/skills/<name>`. With `--harness claude`, the
  Claude Code link points straight at the clone and no `~/.agents` links are made.
- If a folder with the same name is already installed and its files match, it is moved to
  `~/.agents/skills-archive/pre-catalog-<stamp>/` before linking. If its files differ, or a
  link points somewhere else, it is reported as a conflict and left alone, and the installer
  exits nonzero. Nothing is deleted.
- Links into your clone for skills that no longer exist are reported as stale. Only
  `--prune-stale` removes them.
- It does not change harness settings, permissions, providers, or Git hooks.

The links point at your clone, so keep it in one place. If you move it, remove the old links
by hand and run the installer again. After installing, check that the skills appear in each
harness's skill list; if one is missing, restart the session.

A personal skill can shadow a project skill with the same name in Claude Code, and Codex can
list both. A repository's own skills and rules take precedence.

## Validate

```bash
python3 scripts/check.py
python3 -m unittest discover -s scripts -p 'test_*.py'
for d in skills/*/scripts; do
  ls "$d"/test_*.py >/dev/null 2>&1 && python3 -m unittest discover -s "$d" -p 'test_*.py'
done
```

The diagram contract suite also requires Node.js 18+. Its optional real-browser checker uses
an existing Playwright/Chrome installation; see [interactive graph checks](skills/diagram-design/references/interactive-graphs.md#export-and-prove).

`check.py` checks each skill's frontmatter, name, description length, invocation settings,
links that stay inside the skill folder, em dashes in prose, and machine-specific paths and
email addresses. If `~/.config/skills/private-names.txt` exists, it also flags any name listed
there, one per line. Keep that file outside the repository.

To run these checks and a [gitleaks](https://github.com/gitleaks/gitleaks) scan on each
commit, run `git config core.hooksPath .githooks`. The Check workflow in `.github/workflows`
runs the validator and tests on every push and pull request.

To write or change a skill, follow [docs/authoring.md](docs/authoring.md).

## License

[MIT](LICENSE), except where a skill folder or [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
names a different copyright holder. The skills are provided as is, without warranty.

## Acknowledgements

Many skills draw on other people's published work. Where a skill does, its
`references/sources.md`, `references/provenance.md`, or `SOURCE.md` file names the sources
and what was taken from each. [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) carries the
license notices for adapted text and values.
