# Creative and UI skills: Greenfield assessment

Observed November 4, 2026. Base `4fc370754e709518d3b2e32fe1395fa84d8642e4`. Scope:17 catalog skills. Assessment only. No source, metadata, installation or account changes.

The recommendation compares what each bundle actually supplies with current primary source snapshots. It does not establish that an alternative improves outcomes. Search recency and latest commit dates are distinct from model-specific task quality. No upstream code, prompts, images or media were copied. Source rights are recorded for review, not an adaptation grant for separately licensed assets.

## Coverage and method

Read each assigned local entrypoint completely and inspected consequential local reference/tool paths. Ran one tailored live web query per skill plus four shared discovery queries. Fourteen primary repositories were pinned by shallow no-checkout git reads after the unauthenticated GitHub API was rate-limited. Selected raw files were retrieved at those revisions and read at the sections listed below. No source launcher, build, model call, or installed browser ran.

The local installed checkout is older and dirty. Pending edits were compared read-only; they are not the assessment base. In particular, a full-file diff can show missing recently merged Scenario checks in thumbnail-production. That is base drift, not a pending deletion. Reconcile pending hunks against their own base and preserve current merged checks.

Decisions: 6 keep, 9 refine, 2 rebuild. No retirement or migration is executed. Priority is a proposed work order, not measured business value.

## Per-skill decisions

| Skill | Decision | Priority | Confidence |
| --- | --- | --- | --- |
| [animate](creative/animate.md) | keep | P2 | high |
| [content-marketing](creative/content-marketing.md) | refine | P2 | medium |
| [deslop](creative/deslop.md) | keep | P2 | high |
| [deslop-ui](creative/deslop-ui.md) | refine | P1 | medium |
| [diagram-design](creative/diagram-design.md) | refine | P1 | high |
| [distribution-draft](creative/distribution-draft.md) | refine | P2 | medium |
| [find-animation-opportunities](creative/find-animation-opportunities.md) | refine | P2 | high |
| [fit-surface](creative/fit-surface.md) | keep | P1 | high |
| [motion-film](creative/motion-film.md) | rebuild | P1 | medium |
| [polish-animations](creative/polish-animations.md) | refine | P2 | medium |
| [repurpose-long-video](creative/repurpose-long-video.md) | rebuild | P1 | high |
| [review-animations](creative/review-animations.md) | keep | P2 | high |
| [social-research](creative/social-research.md) | refine | P2 | high |
| [system-anatomy](creative/system-anatomy.md) | refine | P1 | high |
| [thumbnail-production](creative/thumbnail-production.md) | keep | P2 | high |
| [ui-motion](creative/ui-motion.md) | keep | P1 | high |
| [web-app-design](creative/web-app-design.md) | refine | P1 | medium |

The two rebuild candidates are motion-film production internals and a complete local long-to-short clip path. Both already have useful tools that must survive. Diagram-design and system-anatomy expose genuine layout/geometry toolkit gaps; start with one required capability rather than replace their truth and interaction contracts. The combine candidate is the generic orchestration inside polish-animations, preserving its explicit callable name until migration is tested.

Already-pending refinements are credited in their detailed entries. Do not replay those patches or overwrite recently merged work. No skill is proven valueless by this review, so there is no immediate retirement recommendation.

## Primary source ledger

| ID | Source, pinned revision and commit date | Rights | Inspected scope |
| --- | --- | --- | --- |
| socialpostai | [SocialPostAI](https://github.com/SocialPostAI/linkedin-founder-skills/tree/ed74650e97d4c440e371a37ba7b05d9e8b334149) `ed74650e97d4c440e371a37ba7b05d9e8b334149`; 2026-10-09T17:45:27+08:00 | MIT; linked assets/services separate | skills/founder-voice-profile/SKILL.md:scope and interview/sample/output routing; skills/linkedin-post-creator/SKILL.md:scope, voice and never-publish section routing; skills/content-repurposer/SKILL.md:scope, angles and adaptation routing; LICENSE:header |
| anthropics | [anthropics](https://github.com/anthropics/skills/tree/ca45fc496a3436251f191354091d557da31c15b5) `ca45fc496a3436251f191354091d557da31c15b5`; 2026-10-28T12:20:38-07:00 | Apache-2.0; linked assets/services separate | skills/frontend-design/SKILL.md:complete 71-line entrypoint; skills/frontend-design/LICENSE.txt:Apache-2.0 opening terms |
| blader | [blader](https://github.com/blader/humanizer/tree/0ef9fe5bc3572734fd3ae6c448fe00a30cd5dcf0) `0ef9fe5bc3572734fd3ae6c448fe00a30cd5dcf0`; 2026-10-28T00:17:33-07:00 | MIT; linked assets/services separate | SKILL.md:1-100; LICENSE:header |
| coreyhaines31 | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/88c79f6528a9347420e57ceb1fff9a60de651768) `88c79f6528a9347420e57ceb1fff9a60de651768`; 2026-10-30T23:28:36Z | MIT; linked assets/services separate | skills/content-strategy/SKILL.md:intake, section routing and output headings; skills/social/SKILL.md:intake, platform/repurposing/listening/analytics section routing; skills/analytics/SKILL.md:intake and decision-first principles; LICENSE:header |
| ddkbs | [ddkbs](https://github.com/ddkbs/sketchy/tree/0f45a92b2ee24ee50abb56f4343da479894a970e) `0f45a92b2ee24ee50abb56f4343da479894a970e`; 2026-11-04T12:40:18+01:00 | MIT; linked assets/services separate | skill/SKILL.md:1-90; skill/render.ts:complete validation/build/render path; src/layout/index.ts:1-90 ELK and geometry planning; LICENSE:header |
| emilkowalski | [emilkowalski](https://github.com/emilkowalski/skills/tree/c8a79627b59d72d764d6ab6f2c87c09a48169833) `c8a79627b59d72d764d6ab6f2c87c09a48169833`; 2026-11-04T16:04:38+01:00 | MIT; linked assets/services separate | skills/animate/SKILL.md:1-99; skills/animation-performance/SKILL.md:1-100; skills/find-animation-opportunities/SKILL.md:1-50; skills/improve-animations/SKILL.md:operating posture, plan and invocation sections; skills/review-animations/SKILL.md:standards and escalation sections; LICENSE:header |
| hadimousavi79 | [hadimousavi79](https://github.com/hadimousavi79/clipify-skill/tree/621855bdc0ea67c40d872ffb8f216f5f10c7bc73) `621855bdc0ea67c40d872ffb8f216f5f10c7bc73`; 2026-05-05T15:45:02+02:00 | MIT; linked assets/services separate | SKILL.md:1-105; scripts/analyze.py:1-75; scripts/build_pan.py:complete; LICENSE:header |
| oniani1 | [oniani1](https://github.com/oniani1/design-ref-skill/tree/e4455ffac102449c176875fe00a846a966d40d10) `e4455ffac102449c176875fe00a846a966d40d10`; 2026-03-10T17:07:37+04:00 | MIT; linked assets/services separate | skills/design-ref/SKILL.md:1-24 and six phase headings; LICENSE:header |
| pbakaus | [pbakaus](https://github.com/pbakaus/impeccable/tree/5af4319c4e7a7ee3e5e2b9fe899bcfb21c6190cb) `5af4319c4e7a7ee3e5e2b9fe899bcfb21c6190cb`; 2026-11-04T15:09:55Z | Apache-2.0; linked assets/services separate | .claude/skills/impeccable/SKILL.md:setup, modes and command routing; PRODUCT.md:capability/evidence sections; crates/detect/src/cli.rs:usage and engine dispatch declarations; crates/detect/src/engines.rs:1-80; skill/reference/animate.md:motion thesis, implementation and verification; skill/reference/adapt.md:1-70; skill/reference/optimize.md:1-60; LICENSE:header |
| rampstackco | [rampstackco](https://github.com/rampstackco/claude-skills/tree/9b90db257f7395fab76ff9bfcb808456709f6af3) `9b90db257f7395fab76ff9bfcb808456709f6af3`; 2026-10-19T01:48:11-06:00 | MIT; linked assets/services separate | skills/content-distribution/SKILL.md:scope, ownership boundaries and reference routing; skills/accessibility-audit/SKILL.md:scope, required inputs, methodology and report routing; LICENSE:header |
| salomonmuriel | [salomonMuriel](https://github.com/salomonMuriel/media-production-skills/tree/6ba42845c9d355776fb10091e47ee32e035509fc) `6ba42845c9d355776fb10091e47ee32e035509fc`; 2026-11-02T18:06:04-05:00 | MIT; linked assets/services separate | skills/video-director/SKILL.md:1-80; skills/video-director/scripts/qa_video.py:1-90; skills/video-director/scripts/_qa_video_motion.py:decode, classify and event-check functions; skills/video-director/assets/project-template/src/lib/clock.tsx:complete; skills/image-generation/SKILL.md:1-60; skills/image-generation/scripts/gen_image.py:1-70; LICENSE:header |
| sergebulaev | [sergebulaev](https://github.com/sergebulaev/youtube-skills/tree/73cd16a05b589d755bf2eef3e4ee9db9e2df5494) `73cd16a05b589d755bf2eef3e4ee9db9e2df5494`; 2026-10-27T07:19:44-04:00 | MIT; linked assets/services separate | skills/yt-audience-insights/SKILL.md:scope, setup and read-layer routing; skills/yt-thumbnail-brief/SKILL.md:scope, output and publishing handoff routing; skills/yt-repurposer/SKILL.md:scope and native-fit routing; LICENSE:header |
| unclejobs-ai | [unclejobs-ai](https://github.com/unclejobs-ai/motion-video-skill/tree/5fe3cca881eb1d5e397d415c7862cee73ee473c7) `5fe3cca881eb1d5e397d415c7862cee73ee473c7`; 2026-10-30T02:35:35+09:00 | MIT; linked assets/services separate | skills/motion-video-production/SKILL.md:workflow and harness table; skills/motion-video-production/harness/gate.py:stage signatures and g_final387-435; LICENSE:header |
| wheresryan22 | [wheresryan22](https://github.com/wheresryan22/anatomy/tree/1482e8469b0a9e0d8cc18ea2740a01423d29ae80) `1482e8469b0a9e0d8cc18ea2740a01423d29ae80`; 2026-10-18T22:20:24+02:00 | MIT; linked assets/services separate | SKILL.md:workflow, kit, geometric audit and capture sections; scripts/turn-check.mjs:1-55 audit mode declarations and browser candidates; LICENSE:header |

Every source above was observed November 4. Source inspection is bounded to the listed sections. The detailed JSON preserves individual alternatives, queries, counterarguments and acceptance conditions. Recheck the source revision, license and selected runtime before any adaptation.

## Query ledger

| Skill | Actual tailored query |
| --- | --- |
| animate | `github Claude Code skills animate animation design skill` |
| content-marketing | `github Claude Code content marketing skill campaign analytics` |
| deslop | `github Claude Code humanizer deslop writing skill` |
| deslop-ui | `github Claude Code frontend design anti slop UI skill` |
| diagram-design | `site:github.com Claude skills diagram design interactive system anatomy` |
| distribution-draft | `site:github.com Claude Code skill linkedin distribution social content marketing` |
| find-animation-opportunities | `site:github.com Claude skill find animation opportunities audit motion` |
| fit-surface | `site:github.com Claude Code responsive accessibility fit surface skill` |
| motion-film | `site:github.com Claude Code motion film video production skill Remotion` |
| polish-animations | `site:github.com Claude Code polish animations skill orchestrate review` |
| repurpose-long-video | `site:github.com Claude Code repurpose long video shorts skill clips` |
| review-animations | `site:github.com Claude Code review animations skill motion audit` |
| social-research | `site:github.com Claude Code social research competitor outlier audience skill` |
| system-anatomy | `site:github.com Claude Code system anatomy interactive explainer skill` |
| thumbnail-production | `site:github.com Claude Code thumbnail production YouTube skill` |
| ui-motion | `site:github.com Claude Code UI motion diagnose animation performance skill` |
| web-app-design | `site:github.com Claude Code web app design skill design system references` |

Additional discovery queries: `site:github.com pbakaus impeccable animate audit adapt critique skill`; `site:github.com coreyhaines31 marketingskills social-content content-strategy analytics`; `site:github.com emilkowalski skills review-animations animate`; `site:github.com humanizer blader SKILL.md`. Search mirrors and social popularity were leads only. No acceptable runtime benchmark comparing these local skills to the alternatives was established.

## No-change sources and rejected transfers

Keep the current animate, deslop, fit-surface, review-animations, thumbnail-production and ui-motion outcomes. Humanizer and Anthropic frontend-design provide useful prose/design direction, but do not replace repository preservation, source identity or rendered acceptance. Upstream source exists without proving a need to copy it.

Do not adopt mandatory provider/model choices, automatic publication, fixed initial interviews, arbitrary part-count requirements, one-rate transcript assumptions or task-independent timing grids. Clipify's speaker analyzer explicitly uses 30fps; its reusable crop machinery is useful evidence, while that clock is a boundary to fix before adapting. Anatomy's geometry/audit suite is substantial, but its launcher searches installed Chrome candidates, so it cannot be executed unchanged under this Mac's browser policy. Impeccable's launcher may download a binary; its availability is not task authority to install or run it.

## Process lessons

First API retrieval failed from a shared unauthenticated rate limit. A shallow no-checkout git route recovered source identity without running upstream software. Downloading files is not the same as reading them; the source ledger names actual read sections rather than treating a source tree or fetched file inventory as full review. A new commit date does not show that its skill changed or improved.

Comparing the old dirty installed checkout directly to newly merged main can falsely attribute absent merged content to pending deletions. Distinguish the pending patch from base drift. No new rule is promoted from this assessment alone.

## Validation and unresolved evidence

PASS: 17 assigned skills are present once each, every skill has a tailored web query, local evidence, alternatives, an explicit Greenfield outcome, counterargument, preservation contract and acceptance conditions. Fourteen source pins and license scopes are recorded. This is structural coverage, not correctness or usefulness proof. Parent source verification, cross-lane review and catalog validation remain separate.

NOT RUN: upstream runtime, alternate installation/selection, generated media, browser interaction, platform API reads, supplied-skill/no-skill control and independent outcome judging. A replacement, split or retirement needs those selected acceptance trials, current consumer/link inventory and a rollback/migration decision. The two rebuild recommendations are larger machinery projects, not work completed by this report.


Parent resolution: polish-animations is refine now. Combination remains a conditional option until a concrete repeated consumer and standalone migration proof justify it; no current name is removed.
