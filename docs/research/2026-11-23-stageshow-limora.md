# Stageshow and Limora Skills

November 23, 2026. Focused URL review and local harvest on
`research/2026-11-23-stageshow-limora`, based on `c278b905145022fb26bff8be0cc42b77480ec69f`
(verified against remote main). The review covers the November 22 post and November 23
retrieval, with older primary sources for corroboration. The research session chose the edits.

## Seed and source coverage

[Adrien Ninet's November 22 post](https://x.com/adrien_ninet/status/2124549512375279784)
recommended Stageshow and Limora Skills as sufficient design tools. It quoted
[luna's November 21 request](https://x.com/ImLunaHey/status/2124268903203270685) for help making
a website look more modern and less AI-generated. Ninet also [lists Limora as his own
product](https://adrien-ninet.com/), so his endorsement is first-party promotion.

| Route | Status and coverage |
| --- | --- |
| Direct X and exact-ID search | FAILED. Direct web reader returned a cache miss. The ID search found no copy. Ninet's site independently confirmed the product affiliation and his recommendation of Stageshow. |
| X oEmbed and FxEmbed | RETRIEVED for the post text after sandboxed DNS failed. Both responses agreed on the author, ID, date and two recommendations. The post is short, with no Article or attached image/video in the extraction. FxEmbed listed a Stageshow link preview and an embedded quote. The quote text matched a separate official oEmbed response. Replies and the preview image were outside the source claim. |
| Substantive links | RETRIEVED. [Stageshow shortlink](https://t.co/8PLSm3DKgf) and [Limora shortlink](https://t.co/K7FZeI6scx) matched the FxEmbed destination facets. The [third embed link](https://t.co/sWTlM2Iye7) redirected to the quoted post. Read Taylor's write-up and pinned source and Limora's public Skills tab, Terms and Privacy Policy. The direct Limora tab initially failed, then opened from the app's own link. |
| Browser and signed-in use | Browser recovery was unnecessary for the short post after the two retrieval routes agreed. Limora's signed-in authoring, execution, export, and connector flows were not exercised. |

## Source registry

| Author or maintainer | Source, evidence and reuse boundary | Recheck |
| --- | --- | --- |
| Adrien Ninet | [X post](https://x.com/adrien_ninet/status/2124549512375279784), November 22, and [author site](https://adrien-ninet.com/), observed November 23. Opinion and product affiliation. Reuse rights unverified. | Changed claims or affiliation |
| luna | [Quoted X post](https://x.com/ImLunaHey/status/2124268903203270685), November 21. Context for the recommendation. Reuse rights unverified. | No follow-up unless the request matters to a later review |
| Benji Taylor | [Stageshow write-up](https://benji.org/stageshow) and [skill source](https://github.com/benjitaylor/skills/tree/299140fafd08df55a9c234e610c3f64af3f45531/stageshow), commit `299140fafd08df55a9c234e610c3f64af3f45531` dated November 4 Pacific. Skill version 1.1.1. MIT source with separate notices for third-party assets. | Needed for a real project, or kit/host changes |
| Limora / Logiaweb | [Community Skills](https://limora.ai/app/community?tab=skills), [Terms](https://limora.ai/terms) dated October 29, and [Privacy Policy](https://limora.ai/privacy) dated May 9, observed November 23. Terms §10.2 grants use within Limora for published community skills. No broader redistribution rights established. | Specific trial, export support or new terms |
| Morningstar Design | [Product Illustration](https://design.morningstar.com/systems/marketing/product-illustration), Product Representation, Content Abstraction and Cropping, observed November 23. Independent design-system guidance supports focused crops, truthful depiction and simplifying incidental copy. All rights reserved. | New evidence from an applied design |
| Apple Developer | [App Review 2.3.3](https://developer.apple.com/help/app-review/guideline-reference/2-3-3-screenshots/), observed November 23. App Store submissions need a majority of screenshots showing the actual app in use per device size. This limits where a recreation can serve. Living guidance, reuse rights unverified. | Store submission or policy change |
| W3C WAI | [Images Tutorial](https://www.w3.org/WAI/tutorials/images/) and [Pause, Stop, Hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html), observed November 23. Independent accessibility guidance distinguishes informative and decorative imagery and sets conditions for controlling automatic motion. No text or examples copied. | Changed playback or accessibility requirements |

## Capability and disposition

| Candidate | Delivered capability and local evidence | Disposition |
| --- | --- | --- |
| Product illustration selection and framing | Taylor's stills and authored motion examples show how to isolate one feature while preserving context. Morningstar independently supports choosing a whole screen, focused panel or selected detail. `web-app-design` knew the difference between a mockup and a working app but gave no brief step for choosing or framing a marketing product visual. | **Adopt.** Add the Step 3 route and bundled guide. Check intended meaning, crop and text at the destination size, and match the fidelity to the claim. |
| Reusable still and cursor-scene kit | `kit/index.ts` and `kit/act.ts` implement frames, scripted cursor actions and scene state. The Vite playground includes stills, feature grids and moving scenes. `scripts/film.mjs` captures stills, sampled frames and sheets and checks rehearsal coverage, clipping and motion with Playwright. Its gate still calls for viewing the motion. The catalog and installed skills checked here have no equivalent ready-made kit. `web-app-design` scripts support variant boards and browser review. Installed `frontend-design` and `prototype` give design or prototype guidance. `motion-film` has review scripts for rendered files and frames. | **Gap.** The guide points to the upstream kit. Building a second renderer without a project constraint would duplicate shipped code. If needed, `web-app-design` owns evaluation. Compare one original feature card and one cursor scene using the project primitives and the pinned kit. Inspect desktop and narrow crops, rendered motion, reduced motion, focus, and captured outputs before adopting dependencies or assets. |
| Film verification | `motion-film` already grounds claims in current routes and state, verifies timing and reduced motion, and ships contact-sheet, frame comparison and export-probe scripts. Its app-film guide keeps a staged editing preview separate from saved records. | **Retain.** No change to film verification. A Stageshow rehearsal does not verify a real application journey. |
| Limora community skill import | Public pages show a hosted recipe flow where Vinci takes inputs and generates assets, with paths to save, edit and share recipes. Terms cover hosted processing, credit use, and within-service community rights. Catalog skills use portable folders and existing project or provider tooling. No reviewed primary evidence establishes a portable skill export, a reusable license outside the service, or equivalent results across runs. | **Reject** direct import or catalog dependency. Keep the public service description as evidence. No account, connector, credits or project assets were used. |
| Two-tool sufficiency | Stageshow addresses illustrated product UI and Limora addresses asset generation. The seed contains no comparative evaluation. Independent Apple and W3C guidance establishes additional obligations in relevant delivery contexts. | **Reject** as general design guidance. |

## Applied changes

`web-app-design` now routes marketing product visuals from the design brief into a bundled
guide. It covers the format choice, credible product claims, narrow placement, and accessible
equivalents. Stageshow is a pinned optional reference. The README points to the shipped guide.
No upstream text, code, examples, prompts or assets were copied.

## Process lessons

- A direct fetch and sandbox DNS failure closed two routes. An authorized request to the
  same public embed endpoints recovered the post. The existing recovery guide owns this rule.
- The official embed contained three shortlinks while FxEmbed reported two link facets. Resolving
  the third and checking the quote's own embed completed the ledger. The existing X recovery
  guide owns this rule.

## Validation and rechecks

- `sh scripts/verify.sh`: PASS (0). Catalog validator checked 75 skills. Comment check, maintainer tests and bundled suites passed.
- `python3 -m unittest discover -q -s skills/skill-research/scripts -p 'test_*.py'`: PASS (0), 10 recovery helper tests.
- `git diff --check` and `gitleaks dir . --redact --no-banner --no-color`: PASS (0).

The source inspection establishes shipped mechanisms and documented service boundaries.
Stageshow playback, Limora signed-in flows, and a blind comparison of the revised
`web-app-design` skill against a no-skill control were NOT RUN. Use a real marketing placement
to evaluate the artifact and invoke `$harden-skill` explicitly to test the skill behavior.
No publication authority was supplied. The unrelated data-onboarding checks from the prior
round were not reopened.
