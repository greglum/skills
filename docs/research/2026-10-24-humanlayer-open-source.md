# HumanLayer open-source assessment

Reviewed October 24, 2026, from catalog `main` at
`4d13b2e2561a5d699873f4850851d1f46668cc8d`. This is an article and linked-source assessment
with local documentation and skill changes. It is not an installation, security audit,
benchmark, or complete source audit.

Recommendation: adopt the artifact discipline and composable ownership model. Keep this a
portable catalog, with clearer navigation and source records. Hold HumanLayer and its sync
plugins as review-only candidates until a concrete workflow gap justifies a scoped pilot.

Unrelated local work was preserved. No global instructions, installed links, harness settings,
accounts, providers, schedules, or production systems changed.

## The announcement is a useful opening, with unfinished setup

Dex Horthy's [Open Sourcing HumanLayer](https://x.com/dexhorthy/status/2113750268043210767)
announces public source for the application, daemon, APIs, integrations, plugins, and RPI
workflow. It argues that teams need components they can inspect and combine with existing
engineering systems. Cloud users can continue as before. Self-hosting is unfinished, with
required third-party keys still to remove. Future deployment options are intentions.

The browser exposed the complete article after direct retrieval returned 403. Its visible
timestamp was October 24. All five substantive outbound links were followed. Supporting
links central to their claims were also inspected. This includes the full episode transcript,
but not every vendor, profile, dependency, or recursively linked page. Repository coverage
means the files named below, not every file in each tree.

## Source coverage and identity

| Source | Content inspected | Identity and limits |
| --- | --- | --- |
| [HumanLayer core](https://github.com/humanlayer/humanlayer/tree/2f66a45b186d88488fa356862be0117db1ccae9f) | README, LICENSE, NOTICE, security policy, repository guidance, workflow docs, selected RPI skills, Compose, telemetry and auth configuration | `2f66a45b186d88488fa356862be0117db1ccae9f`, committed October 24 UTC; source only |
| [AI That Works video](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=1327) | Entire official English automatic transcript, 2,218 exported lines | Article starts at 22:07; review includes earlier discussion; captions can misrecognize names; no frame-by-frame visual review |
| [Devtools must be open source](https://blog.exe.dev/devtools-must-be-open-source) | Complete essay | David Crawshaw, August 2, 2026; argument and anecdote, not comparative measurement |
| [HumanLayer Pi](https://github.com/humanlayer/humanlayer-pi/tree/f4bd3ed65cfdb8dfea474b4cadce2ed90cc4acbd) | Full README and selected bundled skills | `f4bd3ed65cfdb8dfea474b4cadce2ed90cc4acbd`; alpha distribution; no trial |
| [HumanLayer OpenCode](https://github.com/humanlayer/humanlayer-opencode/tree/9ff1cdec44438e67ecd85325eb7b727f7d1c6b5c) | Full README | `9ff1cdec44438e67ecd85325eb7b727f7d1c6b5c`; alpha, OpenCode 2 only; no trial |
| [Official episode page](https://aithatworks.bold.video/v/how-to-build-a-software-factory-for-ai-coding-agents) and [event](https://luma.com/software-factory-design) | Description, chapters, event framing | August 25 event and August 28 publication are different dates |
| [Episode repository](https://github.com/ai-that-works/ai-that-works/tree/327d980819817d63d98cb1114eb4e6d2df9d0209/2026-08-25-software-factory-design-patterns) | Directory, README, metadata | `327d980819817d63d98cb1114eb4e6d2df9d0209`; notes, transcript, whiteboard assets; no runnable factory implementation in the episode folder |
| [Whiteboard](https://app.excalidraw.com/s/7wpIFUaymM3/1mDgSQIX9Ql) and episode PNG | Interactive link attempted; GitHub image preview reached | Interactive board UNAVAILABLE; PNG overview visible, detailed labels unverified; source-resolution download timed out |
| [Customizing Shelley](https://blog.exe.dev/customizing-shelley) | Complete linked article | Philip Zeyliger, July 22, 2026; no local trial |
| [Shelley customization skill](https://github.com/boldsoftware/shelley/blob/7d6e6396fb179129f60bda0bb4909ab38bf97384/skills/builtin/customizing-shelley/SKILL.md) | Full skill, independently rechecked in browser | `7d6e6396fb179129f60bda0bb4909ab38bf97384`; no commands executed |
| [meat.dev](https://meat.dev/) and [source](https://github.com/boldsoftware/meat/tree/f39f41dfe7b5b37a12b35fdfbaecc7e779855bd3) | Landing page, README, provider contract | `f39f41dfe7b5b37a12b35fdfbaecc7e779855bd3`; worker source review only |

Navigation, pricing, Discord, release downloads, author profiles, the Shelley article's
supporting wiki analogy, and unrelated vendor histories were not recursively audited. The
essay's mentions of editors, libraries, fonts, and other tools are examples, not adopted
dependencies. No linked binary or whole dependency tree is certified by this review.

## Public source is not proof of deployment readiness or privacy

The pinned core tree contains the advertised desktop shells, UI, daemon, API, Electric auth
proxy, shared packages, plugins, and RPI sources. Its
[README](https://github.com/humanlayer/humanlayer/blob/2f66a45b186d88488fa356862be0117db1ccae9f/README.md)
says Cloud uses this code; we did not compare a deployed Cloud artifact with the commit.
The root license is Apache-2.0, with MIT exceptions in NOTICE. Per-folder notices still matter.
Repository licenses do not clear linked essays, videos, or media.

A concrete setup gap remains: README asks builders to copy `.env.example`, absent from this
snapshot. Compose provides backing services with default credentials and published ports;
it is not a complete production deployment recipe. WorkOS and Slack source still read
required configuration. This supports treating self-hosting as unfinished, without claiming
the exact failure of a build we did not run.

Selected source checks support gating Sentry by DSN and PostHog by key:
[API instrumentation](https://github.com/humanlayer/humanlayer/blob/2f66a45b186d88488fa356862be0117db1ccae9f/apps/riptide-api/src/instrument.ts),
[UI Sentry](https://github.com/humanlayer/humanlayer/blob/2f66a45b186d88488fa356862be0117db1ccae9f/apps/riptide-ui/src/integrations/sentry/sentry.ts),
and [UI analytics](https://github.com/humanlayer/humanlayer/blob/2f66a45b186d88488fa356862be0117db1ccae9f/apps/riptide-ui/src/integrations/posthog/posthog.ts).
That is narrower than proving no network traffic across every service and configuration.
No traffic capture or end-to-end privacy audit ran.

The plugin documentation makes the distinction material. Pi describes unredacted
conversation/tool content, task files, and a whole-repository working diff, including
unrelated edits and untracked files. Diff filename exclusions do not scrub other content.
Turning capture back on can rescan files changed while off; disabling the extension has
different replay semantics. Its README describes a nonexpiring daemon token that local
logout does not revoke, and no per-tool approvals. OpenCode describes mirroring and approval
bridging when its permission policy asks. These are documented boundaries, not verified
exploits. Queue/crash limits also mean the cloud view need not be a complete audit trail.

Before a trial, identify actual destinations, token scope/revocation, capture/replay,
local data boundaries, and incoming remote actions. Public source and a local channel name
supply neither that proof nor authority to connect a repository.

## The episode separates responsibilities, not mandatory services

The four-layer model is useful vocabulary. It does not require four new products.

| Responsibility | Question for our setup | Existing owner |
| --- | --- | --- |
| Compute | Where does work execute and what is isolated? | Current host or approved infrastructure |
| Development environment | Can it build, test, preview, and reach required services with scoped identity? | Project setup and verification docs |
| Harness | What owns the model/tool loop and interruption? | User-selected Codex or Claude Code |
| Coordination | What owns task state, artifacts, dispatch, review, audit, and budgets? | Existing harness and project task records |

At [34:07](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=2047), environment readiness includes
toolchains, previews, and service reachability. At
[40:07](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=2407), orchestration includes dispatch,
artifacts, audit, permissions, and spending. At
[46:39](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=2799), a shared entry point can reference
sibling repositories without imposing submodules or symlinks. These support explicit owners
and portable procedures; they do not establish a need for another control plane here.

| Timestamp | Transferable lesson | Qualification |
| --- | --- | --- |
| [16:14](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=974) to 18:31 | Check current behavior and duplicates, then seek an independent repro before treating feedback as a confirmed defect | UI, intermittent, and ambiguous reports may need other evidence; do not reject a report merely because it lacks an automated repro |
| [19:35](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=1175) to 21:08 | Evaluate triage against historical cases | Classification accuracy is unknown; 60% is a hope |
| [24:51](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=1491) to 26:22 | Bound review/fix loops and surface unresolved work | Three rounds is their policy; humans still merge; the agent merge queue is being added |
| [30:33](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=1833) to 32:44 | Use domain-relevant reproduction and pass rates | Programming-language work is comparatively bounded; 95% automation is a target |
| [31:01](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=1861) to 31:40 | Preserve execution trust boundaries | Reject the suggestion that model judgment or a generated repro substitutes for isolation |
| [55:16](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=3316) to 55:52 | Avoid pass-through wrappers | Already covered by existing simplicity guidance |
| [1:07:00](https://www.youtube.com/watch?v=tGbjIvvYuHE&t=4020) to 1:07:41 | Check version-sensitive demonstrations | The dynamic-code demo fails after an API change; no successful implementation proof |

Early model preferences, market-share discussion, personal workflows, and later product
ideas are discussion and anecdote. They do not justify changing our provider defaults.
Some episode README highlights could not be matched to the exported automatic captions.
Use timestamped primary material for quotations; captions alone cannot settle exact wording.

## Customization creates an update and rollback obligation

Crawshaw argues that agents lower both initial and ongoing customization costs. He proposes
versioned patches and upstream rebasing, with meat.dev in Shelley as an example. The stronger
claims that maintenance costs disappear and casual checking can replace careful review lack
comparative evidence. Nightly replacement is a proposal, not authorization for a schedule.

Shelley's actual skill is more concrete: prefer a fitting hook for small tweaks, keep clean
patch commits, identify a custom build so ordinary updates do not erase it, test changes,
preview with a separate database, and distinguish preview from replacement. Rollback keeps
the checkout. Our curation guide adopts the ownership pattern, without its machine paths,
commands, or self-update behavior.

meat.dev can direct attention by reducing a diff, but omitted changes remain in scope.
`guided-review` already accounts for the whole diff and visible coverage gaps. A filtered
view cannot replace the original diff or required review. No adoption follows from the
example alone.

## Harvest into current owners

The RPI [phase explanation](https://github.com/humanlayer/humanlayer/blob/2f66a45b186d88488fa356862be0117db1ccae9f/apps/docs/explanation/workflow-phases.md),
[technical design](https://github.com/humanlayer/humanlayer/blob/2f66a45b186d88488fa356862be0117db1ccae9f/apps/riptide-rpi-claude-plugin/skills/create-tdd/SKILL.md),
and [structure outline](https://github.com/humanlayer/humanlayer/blob/2f66a45b186d88488fa356862be0117db1ccae9f/apps/riptide-rpi-claude-plugin/skills/create-structure-outline/SKILL.md)
support selective adoption. Their artifact precedence cannot override task authority.

| Decision | Owner and resulting change |
| --- | --- |
| Adopt | `to-spec`: carry research identity/uncertainty; distinguish observed and desired behavior; explain system contracts before code ownership; define independently checkable outcomes; revise resolved decisions coherently |
| Adopt | `skill-research`: conditional source-intake reference for link coverage, primary evidence, unavailable media, and telemetry versus operational transfer |
| Adopt | `docs/workflows.md`: outcome-based paths through existing skills, preserving invocation policies |
| Adopt | `docs/curation.md`: bundle ownership, dated evidence, tool patch identity, update/rollback boundaries, and restructuring criteria |
| Retain | `guided-review`: full-diff coverage already addresses reduced-view risk |
| Retain | `app-verifier`: real launch and end-state evidence already belongs here and in project setup |
| Retain | Existing authority, test-economy, bounded retries, and delegation guidance; no extra always-loaded policy |
| Gap | HumanLayer pilot for an actual missing workflow; requires target, synthetic fixtures, success/cost criteria, stop conditions, and rollback |
| Reject | Wholesale RPI import, fixed workers, strict interviews, mandatory phase pauses, and one document per phase; these add coupling and duplication |
| Reject | Newest artifact as authority, automatic commits/deployment, unattended tool replacement, no-sandbox reasoning, and unqualified privacy claims |
| Reject | New control plane, profiles, database, and physical skill hierarchy without a concrete consumer |

All harvested text is original procedure. No upstream code, prompts, templates, or media
were copied. No redistribution license was established for essays or video. Core Apache-2.0
and its NOTICE exceptions were read; no adapted code requires a new notice in this change.

## Reorganize discovery before distribution

At this baseline there are 40 skill bundles. Alphabetical lookup helps with known names,
but choosing a workflow benefits from an outcome map. The new map complements that catalog.

The installer and checker discover `skills/<name>/` directly. Installed links and bundled
references need stable, self-contained locations. Keep that contract. Separate human
navigation, reusable procedures, dated source evidence, and project/local setup documentation.
A fresh catalog would benefit from the same separation, without a breaking directory move.

Reconsider generated metadata after observed index drift, profiles after repeated distinct
install sets, and richer search when navigation stops serving actual tasks. Each needs a
concrete consumer and migration proof. Catalog size alone does not justify a new service.

## Checks and follow-up

| Check | Result |
| --- | --- |
| Catalog validator | PASS: 40 skills, zero errors |
| Installer and validator tests | PASS: 14 existing tests |
| Bundled script tests | PASS: 63 existing tests across metrics, UI audit, hardening, and film |
| Documentation links and anchors | PASS: seven edited/new navigation and research documents; skill bundle links checked by catalog validator |
| Whitespace | PASS: `git diff --check` |
| Secret scan | PASS: `gitleaks dir --no-banner --redact .`, no leaks |
| Supplemental native skill validator | PASS for `to-spec`; FAIL for `skill-research` because it rejects pre-existing `compatibility` and `disable-model-invocation` metadata supported and required by this catalog |
| Independent static review | No material authority, invocation, ownership, or navigation findings; clarified interactive-board versus PNG coverage |

Static checks prove packaging and regressions, not better agent behavior. No new tests are
warranted for prose wording.
Paired behavioral evaluation and automatic harness selection are NOT RUN for these narrow
skill changes. No HumanLayer build, network/privacy trial, or deployment ran.

Recheck setup when the environment template, integration optionality, self-host docs, or
deployment defaults change. Recheck plugin destinations, capture/replay, token lifetime,
revocation, approvals, and harness support before adoption. A later pilot should compare
accepted outcomes, review effort, elapsed time, and cost against the current workflow.
