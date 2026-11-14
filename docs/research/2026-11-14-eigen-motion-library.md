# Motion references and reusable campaigns

November 14, 2026. Focused local harvest of eigen's November 13 roundup and its quoted
October 13 article. One parent research lane. Skills base
`33a46c9003841db0135297b4929d495924806d94`, confirmed against remote main.
Edited the isolated `research/eigen-motion-20261114` checkout so the primary skills
checkout stays intact. The subsequent release batch carries the independently reviewed
[November 13 Emil corrections](2026-11-13-emil-skill-corrections.md) from that checkout.
The design reference library's local and remote main were at
`18e11f9716fb37feb046e339933554b2ea0e7401`. Existing untracked cards were outside this round.
The design library's one new file is a link-only card. Both changes are local.

## Source coverage

- [November 13 post](https://x.com/e1genqq/status/2121340063254556890). Direct X fetch returned
  403. X oEmbed established identity and date but truncated the post. FxEmbed recovered the
  opening, all 18 links and ending, plus the quoted Article. The sandboxed helper had DNS
  failures. The approved retry retrieved both endpoints. Exact-ID and title searches found an
  index listing and a secondary Article mirror. No first-party full body was available through
  the direct reader. The full recovered post and Article text are secondary extraction.
- The [attached clip](https://x.com/e1genqq/status/2121340063254556890/video/1) was retrieved
  from the public media URL. Inspected ten stills spanning about 20 seconds. Columns of showreel
  cards change positions while the title stays fixed at the bottom. Frame samples establish
  composition and relative positions. Playback, audio, exact timing and interaction were unrun.
- [Quoted Article](https://x.com/i/article/2109996653650354178), October 13. Read the extracted
  outline and prose through the ending. Inspected entity types and link destinations, with
  the variant, typography and preflight sections read for adoption. Embedded examples
  2103273003555402193, 2105031774904766641, 2103340253570285823, 2103465246014746943,
  2103923805098070477, 2103703135902740699 and 2104014659615392078, attached Article media
  and its full code examples were deferred. Their creator-specific claims and example
  implementation are outside the adopted guidance. The substantive package links
  [Remotion](https://github.com/remotion-dev/remotion), [Remotion Skills](https://github.com/remotion-dev/skills)
  and [HyperFrames](https://github.com/heygen-com/hyperframes) were inspected.
- Repository landing pages and README descriptions were the coverage boundary for the 18
  direct links below. No execution, comparative benchmark, latest-version compatibility,
  full source audit or redistribution clearance is inferred from that inspection.
- The live Design Reference Library MCP returned interaction-motion cards, a synthetic
  storyboard preview, no global preferences and the scoped `greglum-calm-motion` preference.
  Its checked-in README defines project-first use, source links, previews and confirmed
  preference ownership. The preview illustrates open, drag and closed states.

## Source registry

The author of the post and quoted Article is eigen. Observation date for all rows is
November 14, 2026. Public material was read as evidence. Article and clip reuse rights
were unestablished. No external prompts, code or media were copied. Repository landing
pages are living references unless a pin is listed. Verify an exact asset and software
license before reusing either.

| Author or maintaining project | Evidence inspected and drawn on | Recheck when |
| --- | --- | --- |
| eigen | Post, sampled clip, Article sections 4, 6C and 8. Link-only visual reference and candidate film checks | Source changes or a specific motion sequence is adapted |
| [Remotion Skills](https://github.com/remotion-dev/skills) | An actual agent skill repository. Existing film guidance routes to maintained project skills | Project chooses a Remotion version |
| [Remotion](https://github.com/remotion-dev/remotion) | [v4.0.540 props docs](https://github.com/remotion-dev/remotion/blob/596c2ed0cd3b274065bc1ef76eb82241bd6dbf19/packages/docs/docs/passing-props.mdx), resolved with version-scoped Context7, and [license](https://www.remotion.dev/docs/license) | Renderer version or use changes |
| [HeyGen HyperFrames](https://github.com/heygen-com/hyperframes) | HTML timelines, readiness and seek in [runtime docs](https://github.com/heygen-com/hyperframes/tree/main/packages/core/src/runtime). Renderer and checks already maintained upstream | A project uses HyperFrames and needs a version-specific check |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | TypeScript explainer editor and renderer. [Video export](https://motioncanvas.io/docs/rendering/video/) needs the FFmpeg exporter for that path | A project needs its editor or sequence export |
| [Motion](https://github.com/motiondivision/motion), [Ola](https://github.com/franciscop/ola), [Anime.js](https://github.com/juliangarnier/anime), [Shifty](https://github.com/jeremyckahn/shifty), [TweenJS](https://github.com/CreateJS/TweenJS) | Live animation or interpolation primitives, with different styling and timeline scope. Existing UI owners cover selection and ownership | An installed runtime cannot meet a specific interaction contract |
| [Manim Community](https://github.com/ManimCommunity/manim), [Two.js](https://github.com/jonobr1/two.js), [Konva](https://github.com/konvajs/konva), [Lottie Web](https://github.com/airbnb/lottie-web) | Programmed math scenes, 2D drawing, canvas scene graph and vector playback respectively | A film needs the specific authoring or import path |
| [LUME](https://github.com/lume/lume), [Blender](https://github.com/blender/blender), [Three.js](https://github.com/mrdoob/three.js), [Godot](https://github.com/godotengine/godot), [Babylon.js](https://github.com/BabylonJS/Babylon.js), [Proton](https://github.com/drawcall/Proton) | HTML 3D, DCC authoring, web 3D, game/runtime engines and particles. The post establishes leads for named shots | A scene brief identifies a capability missing in its current runtime |
| [gifenc](https://github.com/mattdesl/gifenc) | GIF encoding. Existing film export probe reads encoded-output metadata and does not encode | GIF is a delivery requirement |
| W3C WAI | [WCAG 2.2 SC 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html) bounds use of automatically moving material alongside other page content | Destination or applicable accessibility contract changes |
| Design Reference Library | Local README and live MCP retrieval. Curated cards, optional stills and project-scoped confirmed preferences | Tool contract or project scope changes |

## Decisions and capability comparison

| Disposition | Evidence and local consequence |
| --- | --- |
| **Adopt** the showreel as a reference | The sampled clip supplies a useful composition example. Add `eigen-motion-studio-showreel` in the private library. Its scope is the showreel format. For a web adaptation, W3C documents user control requirements for qualifying automatic motion alongside other content. No preference is inferred. |
| **Adopt** optional library lookup | The local MCP already implements search, previews and scoped preferences. Route `web-app-design`, `animate`, `ui-motion` and `motion-film` through those capabilities when they face reference-led decisions. The destination project owns its standards. |
| **Adopt** reusable campaign preflight | The Article proposes data-driven input and ratio-specific layouts. Remotion's API independently shows how structured inputs affect composition and metadata. The production guidance now asks for checks of approved variant inputs, fonts, copy fit and label overlap before a batch, and records resolved inputs. Matching props at composition selection and render prevents drift between metadata and picture. |
| **Retain** frame-order and rendered review procedures | Remotion [flickering guidance](https://www.remotion.dev/docs/flickering) documents frame independence and asset readiness. HyperFrames documents an analogous seek/readiness contract. `motion-film` already owns random-access rendering, cut-boundary checks, aspect-ratio review and encoded playback. |
| **Retain** live interaction ownership | `animate` and `ui-motion` cover existing primitives, state, interruption and reduced motion. The clip is a recorded example. It cannot establish how a live control behaves. |
| **Gap** campaign execution | Remotion and HyperFrames provide render runtimes. The catalog provides guidance and an export-metadata probe. It has no generic campaign schema, batch renderer or asset validator. Start with one named film and its existing renderer. The first useful trial rejects missing assets and unapproved copy before rendering, produces two ratios from the same approved source, and traces both encoded outputs to their resolved input manifest. |
| **Reject** a uniform skill, model or rights claim | The direct links mix an agent skill bundle, libraries, encoders, editors and engines. Searches found no controlled evidence for a model requirement or whole-stack benefit. Remotion eligibility depends on its terms and use. The quoted Article's pricing is illustrative. |

Totals are three adopts, two retains, one gap and one reject. The catalog changes extend the
current owners and install no runtime. A fresh catalog would use the same boundaries of
project design standards, curated references, live UI motion, and film production.

## Process and recheck

The official embed was enough to verify attribution, but would have missed 16 seed links
and the quoted Article. Parsing the recovered fields separately made the related Article and
its media limits visible. The private library's working tree includes other untracked cards,
so MCP results reflect current local files. Inspect the project standard again if any scoped
preference conflicts with it. Before a campaign implementation, recheck the renderer version
and eligibility, pick an actual brief and test the first two requested variants.

## Validation

- PASS. `sh scripts/verify.sh` checked all 55 skills and passed the catalog and bundled suites.
- PASS. `npm test` in the reference library passed all four tests. A live MCP search for
  `showreel cards choreography` returned the new card, and `get_reference` returned its source
  and note. Scoped and global preference lookups also succeeded.
- PASS. `git diff --check` and `gitleaks dir . --redact --no-banner` in the skills checkout.
- FAIL. Optional Codex `quick_validate.py` rejected the existing `compatibility` metadata on
  `web-app-design` and `motion-film` on both the base and edited trees. It passed `animate`
  and `ui-motion`. The repository validator accepts the catalog's metadata.
- NOT RUN. Blind skill-versus-control and fresh-harness automatic selection. Use
  `harden-skill` explicitly for a behavioral comparison. No film render or UI implementation
  was part of this round.
