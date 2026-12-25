# Pattern catalog

Named patterns, grouped by layer. Each names the tell, why it reads as generated, and the
decision that replaces it.

Sources and provenance:
- Conceptual framing and tell categories informed by the Fountain Institute's seven tells (Humble), SmoothUI's "AI design slop" notes, Agrawal's design-anti-slop three-layer catalog, and GenDesigns' fifteen mistakes (read 2026-09-25; original URLs and licenses were not recorded at initial capture, and no upstream text is bundled).
- Rows V10, V18, S10, S15, S16, C9, C12 and C13, and the delete pass, informed by gokhan's short film "How to unslop your UI, part 1" (https://x.com/gkurttech/status/2136014514784989589, posted 2026-12-24, frames read 2026-12-25, audio not checked, no license stated); no film text or images are bundled.
- Local departures: all pattern tables and acceptance checks are original catalog prose; preserves the target repository's design system and tokens, rejects universal aesthetic bans, and treats justified brand choices as kept.
- Recheck trigger: re-verify public catalog sources if updating pattern classes or adding new automated scanner rules.

A page pops through hierarchy, one confident accent, real numbers, and purposeful space; it
looks generated through decoration.

## Visual

| Id | Tell | Why it reads as generated | Decision that replaces it |
|---|---|---|---|
| V1 | Default palette reflexes: purple-indigo-to-cyan gradients OR default warm-beige/cream with rust/terracotta on every "warm/craft" brief | Overused tech-marketing dark neon and inverse editorial-cream templates | Draw palette and material contrast from the subject itself; neutrals plus one deliberate accent |
| V2 | Gradient-filled headline text (`bg-clip-text text-transparent`) | Marketing hero shorthand | Solid ink, hierarchy from size and weight |
| V3 | Radial glow, aurora, or `blur-3xl` blobs behind content | Learned as "premium dark mode" from gaming and crypto sites | A flat surface; depth from borders and one or two tonal steps |
| V4 | Glassmorphism (`backdrop-blur` cards, translucent borders, neon rims) | Photographs well, ranks well, means nothing | Opaque cards with the system's border and shadow scale |
| V5 | Neon or five-plus saturated colors with none in charge | High-chroma-on-dark overrepresented in "modern UI" data | A color budget: neutrals, one accent, semantic state colors only |
| V6 | Uniform `rounded-2xl`/`3xl` on every box | No cost function for radius | The system's two or three radius steps, larger only for the outermost container |
| V7 | Heavy `shadow-xl`/`2xl` on flat content | Shadow read as polish | Shadow only for things that float (menus, dialogs); content sits on borders |
| V8 | Emoji as icons, bullets, or section markers | Marketing copy's visual punctuation | One icon set at one stroke weight, or no icon |
| V9 | Sparkle or magic-wand icons on features that are not AI | "AI equals sparkle" | The icon that names the action, or none |
| V10 | Rainbow side tabs and colored left borders or bars on every card, row, or quote, including the brand color by token (`border-primary`) | Active-state color applied everywhere with no budget | Color only where it encodes state, such as the current item; the rest neutral, with hairlines between rows |
| V11 | A colored dot beside every status | "Status equals dot" pattern-matched from dev tools | A labelled pill or plain text; a dot only with a label and a single meaning |
| V12 | Bounce, pulse, scale, or glow on every hover | Motion read as delight | Motion only where it explains a change; reduced-motion honored |
| V13 | Repeated icon stamps before readable headings or menu labels | Each icon repeats text, adding scan work | Remove the marks that add no meaning; keep familiar action cues and status distinctions |
| V14 | Stock photography or 3D clay illustration with no relation to the data | Filler | Real content, a real chart, or space |
| V15 | Template chrome: eyebrow kickers, non-interactive chips/badges (pill or square-bordered), synthetic `"LIVE"`/`"SCROLL"` cues, rotated edge text, arrow-glued CTAs | Page-builder furniture repeated without interactivity or meaning | Start directly with `h1`/`h2`; use plain type hierarchy for metadata and reserve badges for status cells or live controls |
| V16 | Single italic word inside a roman heading, or hand-drawn macOS traffic-light window chrome around a card | Editorial-template and SaaS-mockup shorthand | Set the heading uniformly or break lines; use a real screenshot instead of fake window chrome |
| V17 | `transition: all` / `transition-all` or `100vw` widths (Floor hazard) | Unintended layout-property animation and scrollbar-triggered horizontal overflow | List explicit compositor properties (`transform`, `opacity`) and use `width: 100%` with `overflow-x: clip` |
| V18 | A badge on every row, or the same badge on most of them ("Active", "On time", "Automatic") | Each row generated alone, so the normal case looks like news | Badge only the exception ("Delayed"); the normal state is plain text or absent. Keep per-row tags when each value is a finding of its own |

## Structural

| Id | Tell | Why | Decision |
|---|---|---|---|
| S1 | Four KPI cards in a row on every dashboard whether or not four numbers matter | The generated dashboard opener | Only numbers that support a decision, in scan order, with context or drill-down where useful |
| S2 | Cookie-cutter symmetry: three-box feature grids, six identical cards, `50/50` split-hero-plus-KPI-strip, or button walls for mode/filter choices | Template repetition regardless of content or action type | Size cards to their content (or use a list when items form a list), break `50/50` hero splits when full-bleed scale fits, and use segmented controls, tabs, radios, or `<select>` for options |
| S3 | Cards inside cards inside cards | Container rule applied recursively | One container per group; sections separated by space or a rule |
| S4 | Uniform everything: every section the same height, gap, and shape | No hierarchy of importance | The primary task gets the height and width; secondary readings fold |
| S5 | Generic sidebar plus top bar that could belong to any SaaS | The layout mean | Navigation named in the product's vocabulary, grouped by the user's jobs |
| S6 | A `100vh` marketing hero band on a working screen | Marketing pattern blocking live work | Open directly in the workspace behind a one-line masthead with the actions the user came for |
| S7 | Decorative charts: a sparkline or donut that answers no question | Chart as texture | Charts that answer a named question, with the axis and unit, or none; run `refine-dataviz` for a full chart and KPI pass when it is installed |
| S8 | Bento grid for its own sake | Apple marketing shorthand | A grid that follows reading order and data relationships |
| S9 | Logo soup, fake testimonial carousels, "trusted by" rows | Landing-page filler | Remove, or one verifiable proof |
| S10 | Modal for everything, or a modal opened over a modal (a picker inside a form dialog, a global search shortcut over an open viewer) | Easiest container to generate; each opener ignores what is already open | Inline edit, a drawer for a record, a modal only for a decision; choose in place with a combobox or a second step, and have global shortcuts check for an open dialog |
| S11 | Numbered 01/02/03 markers on content that is not a sequence | Order implied for decoration | Numbers only for steps or real order |
| S12 | Hand-rolled ARIA widget roles (`div`/`span`/`button role="listbox"`, `"menu"`, `"dialog"`, `"tablist"`, `"tree"`, `"switch"`) outside primitives when a primitive library is installed | Reinvented keyboard, focus, and overlay edge cases | Compose the installed primitive library or its app-owned wrapper instead |
| S13 | Hand-rolled chat scroll-follow hooks (`useStickToBottom`, custom `ResizeObserver` `scrollTop` math) when chat primitives ship | Streaming anchor jumps and scroll-away regressions | Reuse the design system's scroll-anchoring chat primitive (such as `MessageScroller`) |
| S14 | Stacked switching layers (a tab strip under a tab strip, a third view switcher in one toolbar) or the same count repeated in a header, summary strip, and chart headline | Each component generated in isolation, never read as one screen | One switcher per level and each fact once per screen; run `declutter-ui` for the whole-screen pass when it is installed |
| S15 | A small "View" or name link as the only target in a row that leads to one place | The link was added after the row | Make the row the target: the title stays the link and its `::after` covers the row; other controls sit above it. Two equal destinations keep separate links |
| S16 | Content jumps while it loads: an image with no size, a late result pushing the page, a web font that rewraps headings | Only the loaded state was drawn | Reserve the space (`width`/`height` or `aspect-ratio`), and give web fonts a local fallback resized to match (`size-adjust`). Measure layout shift on a throttled load |

## Conceptual

| Id | Tell | Why | Decision |
|---|---|---|---|
| C1 | Aspirational-empty headlines ("Unlock your potential", "Work smarter") | Says nothing about this product | A headline that states what the page holds or does |
| C2 | Verb and mood slop (`empower`, `leverage`, `seamless`, `elevate`, `quietly`, `unhurried`, `whisper`, `honest`) plus spec-first headings over user benefits | AI filler verbs, repetitive "minimal" mood words, and raw numbers where a benefit belongs | Concrete plain verbs, product-specific nouns, and benefit-led headings (`"Lightweight shell"`, not `"2.6 kg Mass"`) |
| C3 | Generic sections: "Features", "Insights", "Overview" as headings over unrelated content | Structure without a subject | Headings that name the content ("Overdue projects") |
| C4 | Fake specificity: numbers with no source, avatars with no people, quotes with no author | Placeholder shapes shipped as content | Real data, labelled fixtures, or nothing |
| C5 | No point of view: every option equal weight, no default, no recommendation | The page refuses to decide | A default, a primary action, an order |
| C6 | Missing functional states or inert controls: no empty, loading, error, or permission state; dead `href="#"`, empty handlers, or "Coming soon" buttons | The happy path is all the generator drew | Every reachable state with its next step, and working or omitted controls |
| C7 | Portability failure: the screen would work unchanged for any product | Sampled from the mean | Vocabulary, examples, and numbers that only this product has |
| C8 | Exclamation marks, "Welcome back!", "Oops!", "Awesome!" | Chat register in a tool | Statements: "Welcome, Cara", "Saved", "Upload failed because…" |
| C9 | Explaining the obvious ("Click the button below to continue"), or a helper line that repeats its label, button, or heading | Copy filling space | Remove |
| C10 | One action renamed across its flow ("Publish", then "Success!") | Each string written alone | One verb for the action, its pending label, and its confirmation |
| C11 | Fake form submission ("Thanks!", "You're on the list") with no wired endpoint or real request (Floor defect) | Static mockup pretending to submit user data | Wire to the real endpoint or label the control unwired without fabricating a success state |
| C12 | Chained loading: one skeleton, then another shape, or "No messages yet" shown before the answer arrives | Each layer owns its own wait | One placeholder in the shape of the final content, then the content; an empty state only after the load has finished |
| C13 | A familiar screen designed from memory (checkout, settings, inbox), with its key action or total away from where people expect it | Sampled from the mean instead of a product that works | Open two or three shipping products with the same screen, note where the main action and total sit, and record what was taken |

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
11. Loaded content does not shift the layout on a throttled connection, and each wait shows one
    placeholder.
12. Each badge, helper line, tile, filter, and repeated row detail earns its place: removing it
    would cost the user a fact or a control they need.
