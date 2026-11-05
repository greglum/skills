# Emil Kowalski skills refresh

Status: local harvest complete; shared integration pending. Observed November 4, 2026,
America/Los_Angeles. Base main: `74546b5d794d70d509650c6fb7f4a3d9899d1b4c`.
Branch: `research/emil-refresh-20261104`. Window: October 26 review to this observation.
Three read-only lanes covered motion, design/mobile, and remaining skills. The parent
selected and wrote the edits after primary-source and independent checks.

## Result and boundary

Three adoptions extend existing owners: group choreography, overlapping list removal when
appropriate, and safe retirement of animation-dependent lifecycle work. No new skill,
dependency, runtime, provider or installer was added. A fresh catalog would keep these jobs
under animate and ui-motion rather than add another overlapping motion entrypoint.

Three useful coverage gaps remain: native Expo motion, interactive variant replay, and Swift
specialization. Upstream supplies guidance and snippets, not tested applications for these.
No gap blocks this web-motion harvest.

The main checkout contained unrelated tracked and untracked work, including indices, checker
and motion skills. It was left untouched. Other worktrees were inventoried. This session owns
only its isolated worktree and named hunks; shared integration has no established owner for
this round and remains pending. The external state records base, excluded paths and decisions.

The previous Emil review is [October 26](2026-10-26-ten-design-refresh.md), following the
[October 25 assessment](2026-10-25-ten-design-skills.md). Their unrun behavioral comparison
and real-device checks remain unrun. The newest base report's
[evaluation and media limits](2026-10-29-evals-harness.md#not-done-and-recheck-triggers)
remain outside this focused URL round, as do unrelated earlier catalog gaps.

## Sources, coverage and rights

[Seed tree](https://github.com/emilkowalski/skills/tree/c8a79627b59d72d764d6ab6f2c87c09a48169833),
Emil Kowalski, verified HEAD `c8a79627b59d72d764d6ab6f2c87c09a48169833`, committed
November 4, 2026 at 16:04:38 +01:00. Root LICENSE is MIT, copyright 2026 Emil Kowalski.
The old reviewed pin was `2d228630ba1446365f614a108cb8252f1feda202`; old findings were
rechecked against current owners rather than treated as current proof.

Read README, LICENSE, both root cheatsheets, all 17 skill bodies and their nine supporting
Markdown files. Workers read disjoint source groups completely. The parent directly checked
choreograph, its relevant recipes, removal hazards, local owners and license before adoption.
No upstream installation command, recipe or demonstration was executed. The inspected tree
contains Markdown guidance/snippets and no package manifest, bundled runtime or test suite.
That establishes delivery form, not application reliability or comparative quality.

README's [7 Practical Animation Tips](https://emilkowal.ski/ui/7-practical-animation-tips)
and [Agents with Taste](https://emilkowal.ski/ui/agents-with-taste), plus the supporting
[You Don't Need Animations](https://emilkowal.ski/ui/you-dont-need-animations), were read as
living text. Demonstrations and media were not exercised. These are one author's evidence
chain, with course/newsletter incentives, not independent validation of skill effectiveness.
Living-page publication dates and reuse rights were not established. No prose, recipe or
media was copied. Existing MIT attribution remains in THIRD_PARTY_NOTICES; new bundle notes
pin the source and intentional departures.

### Outbound coverage ledger

All external URLs in pinned Markdown were inventoried. Internal references were read with
their owners. This boundary accounts for links without claiming recursive internet coverage.

| Link group | Coverage or reason deferred |
| --- | --- |
| Three author essays above | Text inspected; demonstrations unrun |
| [Expo keyboard](https://docs.expo.dev/guides/keyboard-handling/), [form sheet](https://docs.expo.dev/router/advanced/modals/#form-sheet-presentation), [Swipeable](https://docs.swmansion.com/react-native-gesture-handler/docs/components/reanimated_swipeable/) | Deferred to native gap G1; no native API adopted |
| pick-ui-library product URLs, listed at the end | Deferred: no dependency selection/API adoption proposed; preferred-list mandate rejected |
| Sonner homepage linked by README, ask-sonner and performance | API/demo inspection deferred; no toast-library or measured-performance claim adopted |
| easing.dev and easings.co | Optional galleries deferred; no curves imported |
| aiforui.dev/newsletter, skills.sh listing/badge, author homepage, GitHub attachment image | Promotion, listing, identity or media; outside procedural evidence; no reuse |
| example.com URL in break-ui catalog | Synthetic stress fixture; no retrieval target |
| Further essay links, including Linear demo, Paul Graham quotation and learning products | Illustration, attribution or promotion deferred; no adopted claim depends on them |

## Claims and independent checks

Searches beyond the seed covered presence modes and failures, reduced motion, repeated
animation cost, stagger effectiveness and missing completion events. Primary/official
sources informed decisions. Directory reviews were discovery leads only.

| Claim and source section | Independent evidence | Verdict and local consequence |
| --- | --- | --- |
| Group order should explain relationships; choreograph steps 1-3 | [NN/G, Animation for Attention and Comprehension](https://www.nngroup.com/articles/animation-usability/), Goal and Frequency, describes repetition problems in usability observations | Supports purpose and restraint, not any fixed timeline; A1 adds conditional planning |
| Row exits may overlap sibling reflow; choreograph Together | [Motion presence modes](https://motion.dev/docs/react-animate-presence#mode) distinguishes simultaneous, sequential and flow-removal behavior | Supported mechanism; A2 removes local sequential-only advice |
| Removing motion may strand semantic work; remove-animations Removal Hazards | [MDN transitionend](https://developer.mozilla.org/en-US/docs/Web/API/Element/transitionend_event) and [animationend](https://developer.mozilla.org/en-US/docs/Web/API/Element/animationend_event), event conditions | Supported cancellation/removal behavior; A3 checks completion without an animation event |
| Reduced motion removes nonessential movement; choreograph Reduced Motion | [W3C interaction-animation explanation](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions), Intent | Supports user control; removing group delays is local design synthesis, not a W3C timing mandate |
| Variable stagger/fixed bands always improve UI | No matched evidence established; [Chevalier et al. stagger study](https://visualthinking.psych.northwestern.edu/publications/ChevalierDragicevicFranconeri2014.pdf) found in contrary search, full fetch timed out | Unverified, not refuted; no uniform-stagger ban or universal benefit adopted |
| Skills transfer taste and improve results; README and Agents with Taste | Author examples are not a blind comparison; no independent matched evaluation inspected | Unverified effectiveness; reject guarantees and blanket import |

Living official pages were read November 4, 2026; publication dates and redistribution rights
were not established. Context7 resolved Motion and queried exact ID
`/motiondivision/motion/v13.2.0`; it returned issue plans, including layout-exit risks, rather
than a released API contract. Plans were not treated as executed proof or confirmed defects
in that release. Official presence docs establish alternatives only. No exact API snippet
or fixed Motion-version assertion enters the local procedure.

## Capability matrix and decisions

One disposition per ID. Procedural coverage does not imply executable capability.

| ID | Source outcome/mechanism | Local owner and delivery | Disposition |
| --- | --- | --- | --- |
| A1 | Group roles, relationships and timeline in choreograph | animate covers individual timing and limited group planning; no timeline runtime | Adopt conditional choreography reference, including reduced-motion delay handling |
| A2 | Concurrent row exit/reflow in choreograph | animate recipe always waited for fading before collapsing space | Adopt conditional overlap; retain geometry and lifecycle checks |
| A3 | Hidden-start and completion-dependency checks in remove-animations | ui-motion has no-motion correctness but lacks concrete removal dependencies | Adopt lifecycle retirement refinement |
| G1 | React Native/Expo recipes in animate-expo | animate is web-specific; no native owner/app harness | Gap: native procedural coverage absent |
| G2 | Live variants and replay in prototype PICKER | web-app-design review_variants.py ships screenshot boards only | Gap: live replay absent from shipped board |
| G3 | Swift concurrency/language guidance in write-swift | No dedicated Swift catalog owner found | Gap: specialization absent; version claims unverified |
| T1 | Cost diagnosis in animation-performance and root cheatsheet | ui-motion performance reference covers drivers, load, framework state and lifecycle | Retain after refinement pass; no measured-performance evidence added |
| T2 | Review and prioritization in review/improve/find skills | review-animations and find-animation-opportunities provide review and ledgers | Retain; source provides procedures, not a scanner/evaluator |
| T3 | Worst-case and mobile paths in break-ui/mobile-native | fit-surface references and collect-surface.mjs provide guidance plus actual collection | Retain stronger local evidence and input safeguards |
| T4 | Hierarchy, type and component choice in design skills | web-app-design synthesis and design_reference.py, existing dependency authority | Retain; no second framework or token set |
| R1 | Guaranteed quality/taste gain and blanket install | No controlled local comparison inspected | Reject guarantees and importing entire collection |
| R2 | Fixed library list and frozen Sonner API guidance | Target owns dependencies; no repeated Sonner need shown | Reject catalog API cache and universal preferred-library rule |
| R3 | Uniform-stagger ban, decorative readiness gate, universal crossfade rules | Local immediate-action and stale-completion safeguards are stronger | Reject categorical rules and imperative recipe copying |
| R4 | New glossary, glass defaults and extra preference checks | Existing reference-to-motion extracts behavior; preference applicability not checked | Reject duplication, imposed glass style and unverified preference additions this round |

Gap next actions and acceptance:

- G1: Bind a real React Native/Expo target and exact dependencies. Minimum native slice:
  one interaction with cancellation, reduced motion, keyboard/scroll and UI/JS ownership.
  Requires maintained native versions and release-device proof. No native tools installed.
- G2: web-app-design owns an isolated project-native comparison recipe, separate from the
  screenshot exporter. Minimum: live variants, replay/reset, narrow-screen and keyboard/focus
  controls, bounded URL selection. Accept after repeat interactions preserve state and the
  experiment stays out of production bundles. No live app target supplied.
- G3: Bind a Swift project/toolchain and verify official language/concurrency facts before
  designing an owner. Require a build and focused concurrency proof. Do not import unverified
  version claims or conflate throwing and nonthrowing task-group APIs.

## Applied changes and proof

- A1: `skills/animate/SKILL.md` routes groups to `references/choreography.md`. That reference
  adds relationships and whole-group timing. No new skill, runtime or forced fade.
- A2: `skills/animate/references/recipes.md` replaces sequential-only row removal and routes
  stagger planning to the same owner. Outgoing geometry and immediate semantic work remain.
- A3: `skills/ui-motion/SKILL.md` traces hidden initial styles, completion callbacks and timers
  when removing motion. Its source notes document preserving necessary work rather than
  blindly moving every exit callback to close time.

The changed path is reference routing and prose. Catalog checks and manual owner/link review
cover that path; no new executable helper requires runtime exercise. No wording tests added.
All three edits remain behaviorally untested. Blind skill/control comparison, independent
outcome grading, automatic selection, installation and app/device renders are NOT RUN.
Explicitly invoke `$harden-skill skills/animate` and `$harden-skill skills/ui-motion` for paired
evaluation. No explicit-only audit was invoked automatically.

## Validation

- PASS: `sh scripts/verify.sh`, exit 0. Catalog plus 184 Python tests across
  16 suites and 9 Node tests passed. Failure-looking lines in the log belong to
  expected negative test fixtures; they are not failed checks.
- PASS: final `python3 scripts/check.py`, 51 skills, zero errors.
- PASS: native skill-creator `quick_validate.py` for animate and ui-motion.
- PASS: `git diff --check` and Gitleaks directory scan, no findings.
- PASS: independent source/diff review after correcting the timeline arithmetic to use
  maximum finish time across all elements. This is review, not behavioral evaluation.
- UNAVAILABLE: full stagger-study PDF fetch timed out; no finding depends on it.
- NOT RUN: skill/control behavioral comparison, automatic selection, app/device rendering,
  installation, upstream runtime trial and publication. No effectiveness claim.

The suite covered final owner edits except the later prose-only arithmetic correction;
the catalog, whitespace and secret checks were refreshed after that correction and report
updates. Test logic and executable sources did not change.

## Process lessons

- The advanced source exposed a concrete local recipe defect despite broad existing coverage.
  Old provenance is a starting point, not current proof.
- Workers separated snippets from shipped tools; the parent checked the exact adoption lines,
  rights and independent mechanisms before writing.
- Large combined reads clipped output. Narrower reads recovered adoption-relevant text;
  workers' complete reads supply wider coverage. Keep later output bounded by file.
- Context7 issue plans require source-type scrutiny; an exact ID is not proof of a released
  API contract or executed regression test.
- Prior October 25/26 reports already require owner refinement. Existing rules cover these
  lessons; no new research-process rule is justified.

## Not done and recheck triggers

- Shared integration remains pending ownership and review of concurrent edits. Hand off hunks;
  never replace shared indices with stale whole files from this branch.
- Commit, push, PR, merge, installation and publication were not requested and not done.
- Recheck native gaps on a concrete target; choreography on contrary behavior or changes to
  source, geometry, lifecycle or motion policy. Recheck effectiveness with a blind comparison.
- Full paper retrieval was UNAVAILABLE. Demonstrations/media and deeper API crawling were
  NOT RUN or deferred above. No adoption relies on them. Static checks do not prove visual
  quality, smoothness, automatic selection, accessibility acceptance or productivity.

### Deferred library-link inventory

- [base-ui.com](https://base-ui.com)
- [cmdk.paco.me](https://cmdk.paco.me)
- [cobe.vercel.app](https://cobe.vercel.app)
- [cva.style](https://cva.style)
- [dndkit.com](https://dndkit.com)
- [github.com/benjitaylor/liveline](https://github.com/benjitaylor/liveline)
- [github.com/lukeed/clsx](https://github.com/lukeed/clsx)
- [github.com/pacocoursey/next-themes](https://github.com/pacocoursey/next-themes)
- [github.com/pmndrs/leva](https://github.com/pmndrs/leva)
- [github.com/vercel/satori](https://github.com/vercel/satori)
- [input-otp.rodz.dev](https://input-otp.rodz.dev)
- [joshpuckett.me/dialkit](https://joshpuckett.me/dialkit)
- [motion.dev](https://motion.dev)
- [number-flow.barvian.me](https://number-flow.barvian.me)
- [recharts.org](https://recharts.org)
- [shiki.style](https://shiki.style)
- [sonner.emilkowal.ski](https://sonner.emilkowal.ski)
- [torph.lochie.me/](https://torph.lochie.me/)
- [virtuoso.dev](https://virtuoso.dev)
- [zustand.docs.pmnd.rs](https://zustand.docs.pmnd.rs)

## Authorized delivery and gap follow-up

The user subsequently authorized review, revision, private push/merge, branch cleanup and
useful gap implementation with subagents. Delivery now uses current main f511a82 in a fresh
isolated checkout, preserving the newer research-index split and merged owner changes.

A recheck found that the installed prototype owner already supplies live UI variants and
URL/keyboard/development gating. G2's broad missing-owner inference is corrected: the catalog
screenshot exporter still does not execute variants, while available procedural coverage
exists elsewhere. Added a self-contained web-app-design live-comparison reference with
optional prototype routing, deterministic replay, baseline fallback and production exclusion.
No application runner, provider or second prototype skill was built. New native and Swift
work and current delivery evidence are recorded in the cleanup/gap follow-up report.
