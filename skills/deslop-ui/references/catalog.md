# Pattern catalog

Named patterns, grouped by layer. Each names the tell, why it reads as generated, and the
decision that replaces it.

Sources and provenance:
- Anthropic's [frontend-design](https://github.com/anthropics/skills/blob/ca45fc496a3436251f191354091d557da31c15b5/skills/frontend-design/SKILL.md) skill (`ca45fc496a3436251f191354091d557da31c15b5`), Apache-2.0, observed 2026-10-28 (earlier local read `41bbe19` on 2026-10-07).
- Floor vs. Reflex gate tiering, heading italic-accent/fake-chrome/dead-form tells, and before/after wiring preservation informed by `Nutlope/hallmark` at `04977e15f3` (MIT, observed 2026-11-25) and stale-waiver auditing informed by `pbakaus/impeccable` at `2fc5e1459e` (Apache-2.0, observed 2026-11-25). No upstream prose or detector rules copied.
- Conceptual framing and tell categories informed by the Fountain Institute's seven tells (Humble), SmoothUI's "AI design slop" notes, Agrawal's design-anti-slop three-layer catalog, and GenDesigns' fifteen mistakes (read 2026-09-25; original URLs and licenses were not recorded at initial capture, and no upstream text is bundled).
- Source-scanner checks for inert controls, missing data-view state markers, and conflicting action labels were informed by UIZZE's `anti-ui-slop` v1.4.0 `count-finish.mjs` (Apache-2.0, observed 2026-11-25 at `https://uizze.com/.well-known/skills/anti-ui-slop/scripts/count-finish.mjs`), and hand-rolled widget role and chat scroll-follow tells (`S12`, `S13`) were informed by `vercel-labs/ui` (`e60608700278`, Apache-2.0, observed 2026-12-02) and `shadcn-ui/ui` (`4233ed1caded`, MIT, observed 2026-12-02); runtime-path tracing and pre-report falsification in `SKILL.md` were informed by `ibelick/skills` `improve-ui` (`aa3806d98178`, MIT, observed 2026-12-06); the automated scanner rules are implemented in original Perl/shell inside `scripts/ui-tells.sh` with no upstream code copied.
- Manual and rendered catalog prose leads for warm-beige/terracotta reflex (`V1`), non-interactive decorative chips and synthetic cues (`V15`), button-wall mode selectors (`S2`), mechanical split-hero KPI strips (`S6`), spec-first headings (`C1`), and atmospheric filler clichés (`C2`) were informed by `google-gemini/demolab` (`gemini-frontend-design` and `nano-banana-parallax`, `482f4ef68d6f`, Apache-2.0, observed 2026-12-08; original synthesis, no upstream prose copied); these are inspection leads in this catalog, not `scripts/ui-tells.sh` detectors.
- Local departures: all pattern tables and acceptance checks are original catalog prose; preserves the target repository's design system and tokens, rejects universal aesthetic bans, and treats justified brand choices as kept.
- Recheck trigger: recheck upstream `frontend-design` or re-verify public catalog sources if updating pattern classes or adding new automated scanner rules.

A page pops through hierarchy, one confident accent, real numbers, and purposeful space; it
looks generated through decoration.

## Visual

| Id | Tell | Why it reads as generated | Decision that replaces it |
|---|---|---|---|
| V1 | Purple, indigo, or violet-to-cyan gradients, or unrequested warm beige/cream + terracotta/rust defaults on buttons, headings, or backgrounds | Default category reflexes for "innovative" or "artisanal/craft" when unrequested | Palette derived from the product's real domain, or gradients only where the brand system defines one |
| V2 | Gradient-filled headline text (`bg-clip-text text-transparent`) | Marketing hero shorthand | Solid ink, hierarchy from size and weight |
| V3 | Radial glow, aurora, or `blur-3xl` blobs behind content | Learned as "premium dark mode" from gaming and crypto sites | A flat surface; depth from borders and one or two tonal steps |
| V4 | Glassmorphism (`backdrop-blur` cards, translucent borders, neon rims) | Photographs well, ranks well, means nothing | Opaque cards with the system's border and shadow scale |
| V5 | Neon or five-plus saturated colors with none in charge | High-chroma-on-dark overrepresented in "modern UI" data | A color budget: neutrals, one accent, semantic state colors only |
| V6 | Uniform `rounded-2xl`/`3xl` on every box | No cost function for radius | The system's two or three radius steps, larger only for the outermost container |
| V7 | Heavy `shadow-xl`/`2xl` on flat content | Shadow read as polish | Shadow only for things that float (menus, dialogs); content sits on borders |
| V8 | Emoji as icons, bullets, or section markers | Marketing copy's visual punctuation | One icon set at one stroke weight, or no icon |
| V9 | Sparkle or magic-wand icons on features that are not AI | "AI equals sparkle" | The icon that names the action, or none |
| V10 | Rainbow side tabs and colored left borders on every card | Active-state color applied everywhere with no budget | Color only where it encodes state; the rest neutral |
| V11 | A colored dot beside every status | "Status equals dot" pattern-matched from dev tools | A labelled pill or plain text; a dot only with a label and a single meaning |
| V12 | Bounce, pulse, scale, or glow on every hover | Motion read as delight | Motion only where it explains a change; reduced-motion honored |
| V13 | Icon stamps: an icon in a tinted rounded square before every heading | The generated feature-card default | Icon only when it disambiguates; otherwise the heading alone |
| V14 | Stock photography or 3D clay illustration with no relation to the data | Filler | Real content, a real chart, or space |
| V15 | Template chrome: an eyebrow label over every heading, non-interactive decorative chips/badges/tags, middle-dot meta strings, synthetic `"LIVE"`/`"SCROLL"` cues, rotated edge text, or an arrow appended to every link | Page-builder furniture repeated by habit | Plain typographic hierarchy; reserve pill/bordered shapes, labels, and arrows for interactive controls or real semantic status |
| V16 | Single italic word inside a roman heading, or hand-drawn macOS traffic-light window chrome around a card | Editorial-template and SaaS-mockup shorthand | Set the heading uniformly or break lines; use a real screenshot instead of fake window chrome |
| V17 | `transition: all` / `transition-all` or `100vw` widths (Floor hazard) | Unintended layout-property animation and scrollbar-triggered horizontal overflow | List explicit compositor properties (`transform`, `opacity`) and use `width: 100%` with `overflow-x: clip` |

## Structural

| Id | Tell | Why | Decision |
|---|---|---|---|
| S1 | Four KPI cards in a row on every dashboard whether or not four numbers matter | The generated dashboard opener | Only numbers that support a decision, in scan order, with context or drill-down where useful |
| S2 | Three-box feature grid, six identical cards each with icon/heading/two lines, or button-wall clusters for mode/size/filter choices | Symmetry without content or clickable clutter | Cards sized by content, lists for list items, and segmented toggles/tabs/radios/`<select>` for mode or filter selection |
| S3 | Cards inside cards inside cards | Container rule applied recursively | One container per group; sections separated by space or a rule |
| S4 | Uniform everything: every section the same height, gap, and shape | No hierarchy of importance | The primary task gets the height and width; secondary readings fold |
| S5 | Generic sidebar plus top bar that could belong to any SaaS | The layout mean | Navigation named in the product's vocabulary, grouped by the user's jobs |
| S6 | A hero band on a working screen, or a mechanical `50/50` split hero padded with a 3-4 column KPI strip | Marketing template reflex ignoring the surface's real job | A one-line masthead on working tools; full-width, centered, or depth-led composition when a hero is earned |
| S7 | Decorative charts: a sparkline or donut that answers no question | Chart as texture | Charts that answer a named question, with the axis and unit, or none |
| S8 | Bento grid for its own sake | Apple marketing shorthand | A grid that follows reading order and data relationships |
| S9 | Logo soup, fake testimonial carousels, "trusted by" rows | Landing-page filler | Remove, or one verifiable proof |
| S10 | Modal for everything | Easiest container to generate | Inline edit, a drawer for a record, a modal only for a decision |
| S11 | Numbered 01/02/03 markers on content that is not a sequence | Order implied for decoration | Numbers only for steps or real order |
| S12 | Hand-rolled ARIA widget roles (`div`/`span`/`button role="listbox"`, `"menu"`, `"dialog"`, `"tablist"`, `"tree"`, `"switch"`) outside primitives when a primitive library is installed | Reinvented keyboard, focus, and overlay edge cases | Compose the installed primitive library or its app-owned wrapper instead |
| S13 | Hand-rolled chat scroll-follow hooks (`useStickToBottom`, custom `ResizeObserver` `scrollTop` math) when chat primitives ship | Streaming anchor jumps and scroll-away regressions | Reuse the design system's scroll-anchoring chat primitive (such as `MessageScroller`) |

## Conceptual

| Id | Tell | Why | Decision |
|---|---|---|---|
| C1 | Aspirational-empty or raw spec-first headings ("Unlock your potential", "256 GB RAM Tier") | Says nothing about user benefit for this product | A benefit-first headline stating what the surface holds or enables |
| C2 | Verb and mood slop: empower, leverage, seamless, effortless, robust, supercharge, elevate, or repetitive filler (`quiet`, `quietly`, `unhurried`, `whisper`, `honest` when unrelated) | Marketing verbs and synthetic atmosphere in interface copy | Concrete domain details and plain verbs that name the action |
| C3 | Generic sections: "Features", "Insights", "Overview" as headings over unrelated content | Structure without a subject | Headings that name the content ("Overdue projects") |
| C4 | Fake specificity: numbers with no source, avatars with no people, quotes with no author | Placeholder shapes shipped as content | Real data, labelled fixtures, or nothing |
| C5 | No point of view: every option equal weight, no default, no recommendation | The page refuses to decide | A default, a primary action, an order |
| C6 | Missing functional states or inert controls: no empty, loading, error, or permission state; dead `href="#"`, empty handlers, or "Coming soon" buttons | The happy path is all the generator drew | Every reachable state with its next step, and working or omitted controls |
| C7 | Portability failure: the screen would work unchanged for any product | Sampled from the mean | Vocabulary, examples, and numbers that only this product has |
| C8 | Exclamation marks, "Welcome back!", "Oops!", "Awesome!" | Chat register in a tool | Statements: "Welcome, Cara", "Saved", "Upload failed because…" |
| C9 | Explaining the obvious ("Click the button below to continue") | Copy filling space | Remove |
| C10 | One action renamed across its flow ("Publish", then "Success!") | Each string written alone | One verb for the action, its pending label, and its confirmation |
| C11 | Fake form submission ("Thanks!", "You're on the list") with no wired endpoint or real request (Floor defect) | Static mockup pretending to submit user data | Wire to the real endpoint or label the control unwired without fabricating a success state |

## Acceptance bar

Apply these checks on every requested screen, theme, viewport, and state. The explicit brief
and existing design system govern acceptance. The catalog suggests inspection leads, not
universal aesthetic bans; preserve justified brand choices and explain exceptions. Mark
uninspected or source-only cells unverified.

1. Color follows the product's palette and communicates action, state, or approved brand intent.
2. Hierarchy is legible with color removed: size, weight, and position say what matters first.
3. Gradients, glow, blur, glass, and illustration serve a documented product or brand purpose.
4. Typography, radius, depth, and shadow use the existing token system consistently.
5. Icons follow the product's vocabulary and system, with a clear semantic or brand purpose.
6. Containers reflect real grouping or interaction; inspect needless nesting and wrappers.
7. Layout follows the user's task and reading order, not a template: the primary surface has
   useful space its task needs; KPI counts exist because a decision needs them, with context or
   drill-down where the underlying data and task support it.
8. Every chart answers a named question with truthful data and units, axes, or scales where
   its representation requires them.
9. Interface copy follows the product's voice and rules: specific nouns, plain verbs, and
   useful empty, error, and loading states. Use `deslop` if available; otherwise audit directly.
10. Vocabulary, numbers, and examples fit this product. Shared primitives and familiar
    interaction patterns are valid when they serve the task.
