# Design synthesis

Use this when translating references into a buildable direction. The repository decides
its own scales and primitives. The questions below sharpen choices within those owners.

## A brief an implementer can use

Keep this compact; omit fields that the current design owner already settles.

| Decision | Record |
|---|---|
| User and task | Who uses this, how often, and what they need to accomplish |
| Improvement | The concrete friction or opportunity the design addresses |
| Direction | A plain name and the few visual choices that make it distinct |
| References | Exact screen/page, observation date, what was actually visible, adopted idea, why it fits these users, evidence limits |
| Composition | Reading order, dominant content, primary action, grouping, density |
| Type and geometry | Existing font roles, type/spacing tokens, alignment, width, wrapping |
| Surfaces and color | Background hierarchy, boundaries, accent/semantic roles, focus |
| Interaction | State ownership, feedback, overlays, recovery, purposeful motion |
| Adaptation | What changes at supported widths and themes; what remains accessible |
| Proof | Relevant states and the rendered, accessibility, and source checks |

For example, a project triage surface might use a compact workbench direction: the next
action leads, a scannable project list carries the content, and detail opens in the existing
panel. One reference informs row hierarchy, another shows a filtering flow. The app's
current table, tokens, and focus behavior implement it. This is a reasoning example, not
a template to impose on every dashboard.

Say exactly what the reference teaches. "Dense rows separate identity from metadata through
type weight and alignment" is actionable. "Make it premium like that site" leaves the
agent to invent all the consequential choices.

Before building, ask whether the same brief for another product would yield the same
direction. If it would, the direction is generic; revise that part.

## Reference originality check

When designing from supplied reference pages, screenshots, or capture packs, separate common
visual grammar (ordinary grids, standard sans-serif type, conventional footers) from copied
identity or distinctive combinations:

- Compare shipped copy, names, URLs, numbers/prices, images/assets, section sequences, and
  distinctive signature effects against the supplied references.
- Inspect actual bytes and repository history rather than trusting renamed files.
- Replace copied copy, metrics, imagery, or signature combinations with this product's real
  material; cosmetic recoloring never resolves a copied layout or asset.
- When studying a reference page, keep any saved reference screenshot in one dedicated reference
  slot and gitignore it (`source.*`) so third-party imagery is never committed or cropped into
  shipped components. Separate CSS `@keyframes` actually bound to rendered elements from unused
  stylesheet rules, note when `<canvas>`, `<video>`, or `<iframe>` covers the first screen (DOM
  style extraction cannot read painted pixels inside them), state layout rules as proportions and
  relations rather than source pixel coordinates, and validate extracted rules by building one
  new element the reference does not contain.

For a redesign of an existing surface, inventory existing links, headings, form fields, and
handlers before editing and verify none were dropped afterward unless explicitly cut in scope.

## Arrival paths

For a public landing or detail page, record the known incoming link or visitor question,
the promise it makes, the first useful evidence on the destination, and the available next
step. Use verified content and working routes; keep acquisition goals in private planning
when the project requires it. If the incoming source is unknown, label that assumption.

Inspect the exact destination at a phone width, including its hash, query, and any first-visit
overlay. A matching headline is insufficient if the example, action, or section is hidden
behind an intro or several screens of repeated explanation. Keep supporting proof near the
claim it supports and preserve direct access to the promised task.

A campaign for one offer can prioritize one action. Let `Operate` and `Read` formats (dashboards,
consoles, docs, blogs, news, utility tools, resumes) open directly into live content rather than
pushing articles or controls below a `100vh` marketing banner. On hero-led `Persuade` or
`Experience` pages, let the hero bleed cleanly to `y = 0` behind a borderless header (adding clear
surface separation once scrolled), keep supporting hero copy concise, and avoid defaulting to a
`50/50` split hero padded with a 3-4 column KPI strip. A homepage, portfolio, or reference hub
may serve several legitimate intents; give them a clear hierarchy rather than forcing a
sales funnel, invented proof, or mandatory FAQ into the page. Validate reachability and
comprehension separately from any unmeasured conversion claim.

## Controlled comparison

Use alternatives to settle a real question, such as whether a dense list needs grouped rows
or a separate details pane. Keep the content, viewport, theme, and state constant; vary the
structural decision being tested. Include the current surface as the baseline. A sketch or
short comparison can settle an obvious choice; render candidates when geometry or interaction
is what remains uncertain. Do not generate variants for an already settled local correction.

For a portable screenshot comparison with human feedback, build the optional
offline review board (`references/variant-review.md`, linked from `SKILL.md`). It embeds
supplied images and capture/source identities; it does not capture screens, generate
variants, or validate their claims. For interaction or timing comparisons, use live comparison
(`references/live-comparison.md`, linked from `SKILL.md`) instead.

Judge each candidate by the task: what can the user find, compare, or act on without opening
another view or decoding a truncated label? Preserve required information and actions while
changing their emphasis. Record the chosen direction and its tradeoff in the existing brief,
then carry it through connected screens. Later feedback should refine that direction unless
it changes the brief. A self-review is design evidence, not a measured usability study.

## Component adoption check

Use this before copying a gallery component, running its registry installer, or adding an
effect runtime. Inspect the exact candidate and its dependencies, not just the showcase:

- **Rights:** identify the license for the component, demo, fonts, and assets separately.
  A repository's CLI license may not cover the components it distributes.
- **Fit:** check framework/version, styling and token ownership, primitive substrate,
  rendering environment, and transitive dependencies. Similar-looking APIs do not establish
  compatibility. Reimplement a small visual idea in the existing primitive when that is simpler.
- **Behavior:** trace keyboard, focus, dismissal, controlled state, and relevant failure paths.
  Determine which semantics belong to the host app and which the candidate actually supplies.
- **Cost:** inspect listeners, frame loops, cleanup, reduced motion, and fallback behavior.
  Keep important content and actions available if an optional effect cannot render.

For a component that depends on browser or GPU support, apply the browser support check below.
Finish with an explicit disposition: reuse the compatible component, adapt only the idea,
or reject it with a reason. An installer, screenshot, or accessibility claim is not proof
of those contracts. Keep source pins and detailed attribution in the research record.

## Browser support check

Find the project's supported browsers, versions, and embedded webviews in its policy.
Use the test matrix and build targets to see what the project exercises and compiles for.
Verify the exact browser feature or subfeature against the support policy using MDN
compatibility data. Baseline gives a starting point for its browser set. If the support
floor is unclear, preserve existing fallbacks and state the uncertainty.

Before removing a fallback, trace the behavior it preserves and where callers still use it.
When a target lacks the new capability, keep the existing path or use a simpler fallback.
Use feature detection where needed. For fallbacks, experimental features, and GPU effects,
exercise the affected journey with the capability available and unavailable. Check readable
content and usable controls in both cases. For experimental or GPU effects, also check
pointer and keyboard input after scrolling and zooming. Use ordinary browser settings for
support checks. Report any target or path you could not exercise.

Source notes observed November 11, 2026. The compatibility workflow draws on Philip
Walton's November 10 release article, licensed CC BY 4.0, and MDN's Baseline definition and
browser coverage limits. Recheck feature support when targets or the feature change.
[Chrome release article](https://developer.chrome.com/blog/modern-web-guidance-v1),
[MDN Baseline definition](https://developer.mozilla.org/en-US/docs/Glossary/Baseline/Compatibility).

## Craft that survives real content

Check these non-obvious failure traps when carrying the design direction across screens:

- **Tabular alignment and wrapping:** align comparable numbers with `font-variant-numeric: tabular-nums` on the body font instead of introducing a 3rd monospace font solely for prices, timers, or counts (reserve monospace for code, docs, or terminals); keep consecutive body paragraphs and bullet lists at one consistent body scale without `< 13px` text above the fold; verify long, missing, and translated strings rather than tuning only to a short English fixture.
- **Composited contrast on translucent surfaces:** inspect actual composited colors in both light and dark themes when translucent badges, pills, or banners overlap background layers (an opaque pair that clears 4.5:1 can drop below AA at a 10% to 25% tint); compose clean negative space behind hero photography rather than applying muddy full-screen dark scrims, never guess external image URLs or hardcode machine-local paths, and express statuses with text or labels as well as color.
- **Row and popover precision:** match control heights across a shared row, keep scroll boundaries inside their owner, anchor popovers to moving triggers, and verify hover, focus, active, disabled, and pending states on changed controls.
- **Input preservation on failure:** keep user input on save failure, focus the first invalid field, preserve scroll position on refresh, and drive completion states from actual operation state rather than a timer.
- **AI and agent state hierarchy:** skip spinners for sub-1s or optimistic updates; distinguish generic waiting labels from inspectable reasoning steps or known-layout skeletons; keep tool-call cards and human approval/permission prompts explicit instead of reusing generic alert dialogs; keep at most one live animated indicator per message or panel; prefer semantic tokens that flip under `.dark` over scattered raw `dark:` overrides; never commit paid component-registry tokens (such as `AFFECTUI_TOKEN`) to source.

## Fit the surface to its job

| Surface | Design around | References worth seeking | Verify beyond a tidy screenshot |
|---|---|---|---|
| App shell/navigation | Current location, frequent destinations, growing names | Active, collapsed, overflow and narrow navigation states | Keyboard order, focus, deep links, scroll and long labels |
| Dashboard | A question, comparison, exception or next action | Real product screens with similar data shapes | Missing/stale values, units, chart labels, readable tables and drill-down |
| List/table | Scanning, comparing, filtering, selecting and acting | Dense data interfaces and complete filtering flows | Long rows, empty filters, sort/selection state, pagination and row actions |
| Form/settings | Decisions and input in a sensible order | Complete validation, saving and recovery flows | Preserved input, inline errors, first invalid focus, pending and failed save |
| Detail/workbench | The object and its useful context | Master/detail, panels and long-content layouts | Back/context preservation, permissions, overflowing content and overlays |
| Chat/assistant | Reading, composing, responding, tool calls, and approvals | Real multi-turn conversations, reasoning traces, and artifact workflows | Drafts, streaming/cancel/error, waiting vs reasoning states, long code/tables, scroll position and input focus |
| Landing/pricing | Understand the offer, assess trust, choose a next step | Relevant website composition, pricing and CTA examples | Truthful claims, meaningful links, narrow layout, accessible motion and forms |
| Expressive experience | An explicitly requested brand or interactive story (route multi-plane 2.5D scroll stories to `parallax-story`) | Relevant motion/3D/shader references | Loading, reduced motion, keyboard, fallback and measured performance |

On working and reading surfaces, a reference contributes type, palette, density, and one
signature move, not its layout wholesale. Choose a pattern because it handles the content and
behavior. A familiar grid, sidebar, hero, gradient, or serif can be right when the brief calls
for it. Taste is the fit between those choices; a universal visual ban simply creates another
default.

## Deriving a design record

Use when asked to create or update `DESIGN.md` from an existing product. Documenting the
system alone authorizes no product restyling. Preserve its existing format and accepted
decisions; do not introduce a token schema or exporter merely to write the record.

Select the product first, especially in a monorepo. Trace its active design guidance,
imported tokens and themes, shared primitives, then representative rendered consumers.
Exclude unused packages, proposals, examples and legacy styles. For each proposed rule or
value, keep a source locator, product/theme scope, and whether it is explicit intent, a
shared implementation, or a rendered observation in the task's evidence record.

Repeated literals alone do not establish a token scale, brand intent, or prohibition.
Preserve existing semantic names and aliases. Keep local exceptions scoped; report conflicts
with governing guidance instead of silently turning the implementation into the rule.

With only a public URL, label the document a reconstructed draft. Exact values need computed
styles or loaded CSS connected to rendered elements; screenshots establish appearance. Require
observation, measurement or cross-sample recurrence, and concrete implementation consequence
before writing any URL-mode claim or token. Scope observations to inspected pages, viewports and
states. Do not infer private token names, component ownership or rationale. If rendering is
unavailable, report that limit and leave unsupported values out.

Finish with a document diff that preserves accepted decisions, source-linked evidence for
new rules, and the project's existing documentation checks. Run an installed schema/export
validator only when that format is already the project's contract (for example checking
`npx @google/design.md spec` before encoding alternate themes versus a documentation-only
`## Themes` fallback). Keep flat export-safe token keys (`^[a-zA-Z0-9][a-zA-Z0-9-]*$`) and
schema-shaped typography mappings (`fontFamily`, `fontSize`, `lineHeight`, `fontWeight`,
`letterSpacing`) rather than scalar entries or arbitrary source nesting. Check lint findings
separately from export success and confirm every populated frontmatter category actually emits
its expected output tokens (an exporter can exit 0 while silently dropping a malformed category).
Review the actual token changes and unresolved findings; unchanged finding counts do not prove
that accepted values were preserved. Export success does not establish source validity, visual
fidelity or design intent.

Provenance: original synthesis after reviewing Julien Thibeaut's MIT-licensed `ibelick/skills`
([`create-design-md`](https://github.com/ibelick/skills/blob/aa3806d9817883d1c9d7a0a31d14d22d2da06571/skills/create-design-md/SKILL.md)
and [`extract-taste`](https://github.com/ibelick/skills/blob/aa3806d9817883d1c9d7a0a31d14d22d2da06571/skills/extract-taste/SKILL.md),
pin `aa3806d98178`, observed December 6, 2026; superseded earlier `ibelick/ui-skills` pin
`59193a75432e` from October 25, 2026). No upstream text, schema or implementation is bundled.
Recheck when the project's documentation contract or selected source changes.

## Applying a design contract

Use this when implementing a `DESIGN.md` or brand spec in the product.

1. **Rules before values.** Skim the headings, then read the frontmatter and every rule
   section (do and don't lists, known gaps, iteration notes) in full; a stated rule beats your
   default.
2. **Inventory the contract.** Note its colors and their states, type families and scale with
   any named substitutes, geometry (radius, elevation, control heights), focus treatment, and
   every prohibition, before touching code.
3. **Map onto the existing owner.** Put each value in the repository's token source, wherever
   it lives (a CSS file, a theme module, runtime injection). A value without a slot gets a named
   token in that owner, never a literal at the call site. Restyle through component variants
   and keep their names. Note any derived value, such as a dark mode the contract omits.
4. **Name type styles outside the color namespace.** With Tailwind and `tailwind-merge`, an
   unknown `text-*` size can be merged away as a color next to `text-muted-foreground`; check
   the project's merge config or use a distinct utility name.
5. **Turn each prohibition into a check** and run it before finishing.
6. **Test the mapping with the named recipes.** Confirm each component recipe the contract names
   can be built from tokens and variants alone; one that needs a raw value exposes a gap.

Report the mapping and each deliberate deviation (substituted fonts, derived values, a hover
kept where the spec omits it), with the contrast results from `references/rendered-checks.md`
(linked from `SKILL.md`).

A design system page, when requested, proves the contract: foundations, then components,
then compositions. Show color as role pairs with measured contrast before the raw palette.
Open each component with its typical case in real content. Primitives get a variant by state
matrix; composed components get a typical example plus edge cases (long, empty, error,
loading). Render the easiest-to-break rules as do and don't pairs, and end with one realistic
screen built only from tokens and components. Exhaustive combinations belong in tests.

## A reusable request

Adapt this to the task rather than filling every blank by assumption:

> Use `/web-app-design` (Claude Code) or `$web-app-design` (Codex) on [surface] for [users and task].
> Preserve [design owners and behavior contracts]. Use [references, or research a small relevant set]
> to improve [concrete friction]. Explain the adopted choices, implement the requested states, and
> verify [viewport/theme/journey scope] in the running app. Report missing evidence.

The request specifies a result and boundaries. It does not require an external builder,
marketplace package, purchased prompt, or a new design system.

## Provenance

Observed November 25, 2026 (original synthesis; no upstream prose copied): surface modes
(`Persuade`, `Operate`, `Read`, `Experience`) and refinement-vs-redesign boundaries draw on
`pbakaus/impeccable` at `2fc5e1459e` (Apache-2.0); hero-first verification and before/after
preservation draw on `Nutlope/hallmark` at `04977e15f3` (MIT); originality evidence categories
draw on `MengTo/Skills` `audit-reference-originality` at `a5b1d3d28b` (MIT); AI/agent state
hierarchy and semantic-token notes draw on `flohoeller/affectui` at `f5cced0134` (MIT free
tier) and `BoardUI/boardui` at `c87984b6bb` (MIT free tier); opening-format fit, tabular-numerals
font discipline, and hero negative-space guidance informed by `google-gemini/demolab`
`gemini-frontend-design` (`482f4ef68d6f`, Apache-2.0, observed December 8, 2026).
